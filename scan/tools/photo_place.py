#!/usr/bin/env python3
"""A WALK THE MAP'S UPDATE WOULD LEAVE WITH NO PLACE, LOOKED FOR BY ITS PHOTOS AMONG THOSE OF THE WALKS THAT STAND (core session, 2026-12-26; docs/TWIN-TUNING.md 6.75; word photoplace, OFF).

Once a map has a reference, a walk with no agreeing roof corner gets no place in the update (6.74). Here each such walk, one at a time, is looked for by second_look.py's own look: the same picking, the
same matcher (photo_ties.py), the same bars, the same check by walks that stand, asked as if they did not. NOTHING THAT STANDS IS MOVED, nor any file of it written: their photos and paths are carried onto the map
through their own windows, moment by moment, and lie there still. One thing is written: the lost walk's own onref.json, by BY, or nothing. Then it goes through the usual laying (lay-walks.sh) as any walk does.

  photo_place.py place <work> --stands <raw> <photos> <grids | -> ... --lost <raw> <photos> <grids | -> ...
  photo_place.py later <plan> <work> --walk <raw> <photos> <grids | -> ... [--other <raw> <photos> <grids | -> ...] [--ask <walk>,<walk>.. ] [--minutes <n>] [--bars <50%>,<80%>,<a walk's middle>, inches] [--weights <dir>, for the word xfeat] [--shape <top>, for the word shape]
                 THE BENCH, LEAVE ONE OUT: <plan>/<walk>/onref.json is where a control's laying has each walk. Each in turn is asked for as if it were lost, its own placing not opened until it is judged (its folder
                 holds nothing of a corner, trail_start.py blind), with its own trail and with that hidden; and each walk of ANOTHER lot is asked of this one, its trail hidden: all must be refused. --ask: these alone are asked for, among the same others (a lot too long for one go)
  photo_place.py beside <folder of graph-<walk>.json> <the lost walk> <raw>...    two layings of the same walks set beside one another (tune-measure.sh lay lose=)
  photo_place.py aside <raw> <top>       for the word shape, BEFORE trail_start.py blind: what a walk's shape is asked by (its points, its track, when its start ends, whether it is kept out of the reference; no corner, no placing), in <top>/raw-<walk>
  photo_place.py --selftest [xfeat | shape]      (the part of that word alone)

THE PLACE IS FOR THE LAYING ALONE: lay-walks.sh takes it away again where the laying does not take the walk that night, so nothing else ever reads it (no wall, plant, ground, open sky, page or reference), and of a walk laid in part only that part has one (walk_graph.py as_today).
WHO STANDS: a walk placed by the reference or laid with the others. One that itself came by its photos, once it is laid: the laying had ties of its own for it (the owner: "each walk builds upon the others that came before it"). FEWER THAN THREE: nothing is done, for nothing can be checked.
NONE MAY CARRY IT ALONE: borne().
WHAT IS PLACED: a stretch between two losses of its place that passes every bar, and of it only what lies within REACH of walking from a photo tie that says so and by its own word within SURE. The rest says none:true: it has no place. Under SHARE of the walk: refused.
ITS SIZE. The walks that stand carry the size their corners gave them (3 to 4% on one real lot, 6.72 b), and the phone is the same phone: so the lost walk gets THEIRS, the middle one. It gets one of its own only where its ties tell it: over
45 ft of ground, to under 0.75%, whichever fifth of the time is left out, 3% or more from theirs and three times its own doubt; and the bars are then asked again at that size.
HOW FAR OUT IT MAY BE is said in its file (worstM, and sd at each window): how far its ties scatter, the size's own doubt times the distance from them, the phone's wander since the nearest. Never under a foot.
THE WORD bends (TUNE_NEW, with photoplace; OFF): a stretch, once it has passed every bar as one stiff piece, then bends by its ties as much as a phone wanders (path_bend.py; that is where the numbers are). What the solve leaves open is each window's word of doubt in place of the terms added by hand, held to
REACH and SURE as ever, and a window whose photo ties near in time all say another place, and none this one, has none. A stretch the vote or the check refuses is never bent; but one that passed them, and had too little within SURE to be placed as a stiff piece, may have enough when it is bent. The bench then gives both ways, by the same ties, in one run.
THE WORD notie (the bench alone; it places nothing and changes no verdict): why a spot has no photo tie, lines NO TIE (no_tie; the rule it is read by was written before it was built, 6.75). Alone, each walk is looked for one way and not two, and the run is half as long.
THE WORD xfeat (the bench alone; OFF; docs/TWIN-TUNING.md 6.79, its rule written before it was built): where a place has been named, and in the check by walks that stand the same, ALL the pairs of photos about it are asked and not 4,000, and those SIFT makes no standing tie of are put to a light matcher too (XFeat: match_trial.py's own, its weights by --weights;
nothing of it is loaded without the word). The look with no place known, every bar, and what is made of a tie are as they were. Lines XFEAT, one a walk and way: what was asked of it, what stands, how many of the agreeing ties are its, the minutes. Time runs out in the middle of a walk: that walk is not told.
  WHAT IT DOES NOT TELL, AND WHERE THE WORD DOES HARM (made-up yards, a stand-in for the matcher). Bar b: a walk of another lot that SIFT names no place for is never put to it, and the bar then says of SIFT alone; under the bar it is said how many were. One that shares a like thing 49 ft through or more, or 60 ft of like fence, with this lot, and that SIFT does name a place for, is placed
  some three times as often as without the word: 17 -> 52 of 256 askings stiff, 13 -> 46 bent; at 26 to 45 ft never, of 256. A thing moved about 3 ft while half of all else changed: 2 -> 17 of 291 placed wrong stiff, 0 -> 4 bent: SIFT alone was right to refuse those, and bar a says so where the control is right.
THE WORD trueother (OFF; docs/TWIN-TUNING.md 6.81; trail_start.py vote, which says what it is): every vote of the look has it, the first, the check's and the ones that stand. A stretch that only the word let through is put down BENT or not at all (put): without the word bends it gives a lost walk nothing. Here it adds the lines PUT DOWN AND NOT KEPT (not_kept), in the bench and in the update.
THE WORD shape (the bench alone; OFF; docs/TWIN-TUNING.md 6.91 (8) 6; it wants bends beside it): where put's FIRST guard would refuse a walk ("no trail of its own bears it out"), and there alone, its would-be placing is written to a scratch file and the shape of the OTHER walks, as the control's graph laid them, is asked of it by shape-witness.mjs (class Shape).
  BORNE OUT lets it through, and then only the stretches the witness keeps have a place. Anything else, and a tool that fails, is missing or runs out of time, refuses as ever. The look is over by then: the same ties in the same order with the word or without. Nothing let through stands for a later walk: who stands is read once from the control. Lines SHAPE.
Nothing reads a corner or the lidar. The log: counts, feet, inches, per cent; nothing of where, nor which way.
"""
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trail_start as TS  # noqa: E402  (first: it holds numpy to one thread a process)
import numpy as np  # noqa: E402
import path_bend as PB  # noqa: E402
import photo_ties as PT  # noqa: E402
import second_look as SL  # noqa: E402

WG, PL, spin, wrap, FT, IN, word = TS.WG, TS.PL, TS.spin, TS.wrap, TS.FT, TS.IN, TS.word
BY = "its photos, on the walks that stand"
STANDS = ("the reference", "the walks together")
LEAST = 3                       # walks that must stand (second_look.py proved: with fewer nothing can be asked as if it did not)
KNOWN = 30000                   # pairs of photos compared among the walks that stand, to know who bears whom out
REACH = 30.                     # m walked from a tie that agrees: farther, nothing says where the walk is
WORD = 1.                       # what it says of itself, of what its terms come to. Tried at .4 with REACH 60 (2026-12-26, chosen on the second lot, docs/TWIN-TUNING.md 6.75) and PUT BACK the same day: on the first lot that let 210 ft in a row of one walk through, 5 to 8 ft out
SHARE = .2                      # of the walk placed, or it is refused: the bar a walk placed by its own corners passes (twin-onref.mjs byCorners)
FLOOR = .31                     # m: the least a walk may say of itself: over surfaces.py's BUILT_FIT_M, 0.3
SURE = .914                     # m, 3 ft: what says more than this of itself has no place (the bench calls 3 ft wrong; the laying puts 4.6 ft right and leaves 5.5 ft out, 6.75)
OF_ONE, UNTOLD, SIZED = .005, .015, dict(sd=.0075, fifth=.015, times=3., least=.03, most=.06, spells=10)      # how much one walk's size may differ from another's of the same phone (trail_start.py settle's); how sure of theirs where its ties cannot tell; and what they
#                                 must show for a size of its own (least: standing walks all bent alike by a corner a foot out made one of 0.8 to 2.7% out of nothing, 8 in 105)
WANDER, WANDER_DEG = 2 * .65 / IN, 2 * .14      # the phone's drift by the root of the seconds, twice photo_ties.py jury's: real paths bend more than the made-up ones that was set on (6.72 b)
UNSAID = 15 / IN                # m an axis: how far out a walk that stands is taken to be where its file says nothing of it: one that stands by the reference, or that the laying left. Made-up yards (2026-12-27): a walk laid WHOLE on the very truth still stands 10.2, 14.7 and 20.5 in out an axis where paths bend 1, 1.7 and 2.5 times
#                                 (84 walks each), for what bends stays in it: the middle one. It is one error for the whole walk, and is owed whole however often the walk is asked (bending). The bent place alone reads it
TERMS, BENT_TERMS = ("its ties' scatter", "the size", "the turn", "the wander", "its turning"), ("its ties and the wander between them", "the size", "the walks that stand", "what one walk or one thing carries alone", "a window's own bow")      # what put's word of doubt is made of, stiff and bent
FREED = "only the word trueother let it through, and the stiff way does not take that"
CARRIED, BESIDE = 1 / 3, SL.SAME / 2            # so great a share of what speaks for the place with ONE walk that was not itself found again, and it must stand without that one, 1.5 ft from it at most


def say(s):
    print(s[:880], flush=True)


# ---------------------------------------------------------------- the walks that stand, held where they are

def stands(d):
    """The file that lays a walk, when it is one that others may be laid on"""
    o = TS.load(os.path.join(d, "onref.json")) or {}; return o if o.get("windows") and o.get("by") in STANDS else None


def placed(d, odo):
    """Where a walk's file has it at these metres walked -> (n,4) turn, shift, size, nan where nowhere; (n,) what it adds to its heights"""
    M = WG.today(dict(raw=d), odo) if len(odo) else np.zeros((0, 4)); up = WG.heights(dict(raw=d), odo) if len(odo) else None; return M, np.zeros(len(odo)) if up is None else up


class Held(SL.Photos):
    spent = 0, 0.                                           # (pairs SIFT was put to now and not served from `known`, and the seconds it took: the bench's line of minutes)

    """The photos of the walks, those that stand lying where the map has them, moment by moment. Two photos are compared as the phone took them (raw), so an answer serves whoever is lost (known);
    the ties are then carried. M: {walk: (its placing at each photo, height added)}; size: the map's metres to the phone's"""
    def __init__(s, P, raw, W, L, K, M, size, known, say=say):
        super().__init__(P, W, L, K, say); s.raw, s.M, s.size, s.known, s.alike, s.saw = raw, M, size, known, {}, set()      # (saw: the pairs of this look, whatever became of their ties: no_tie)

    def _raw(s, f, *a):
        W, s.W = s.W, s.raw
        try:
            return f(*a)
        finally:
            s.W = W

    def compare(s, pairs, fresh, most):
        return s._raw(super().compare, pairs, fresh, most)

    def named(s, pairs):
        return s._raw(super().named, pairs)

    def asked(s, todo):
        s.saw.update(todo); new = [j for j in todo if j not in s.known]; t0 = time.time(); s.known.update(zip(new, super().asked(new))); s.spent = s.spent[0] + len(new), s.spent[1] + time.time() - t0; return [s.known[j] for j in todo]

    def also(s, todo):                                      # (kept beside SIFT's under the matcher's name: a pair is matched once in the whole run, whoever is lost and whichever way)
        key = s.beside.key; new = [j for j in todo if (*j, key) not in s.known]; s.known.update(zip([(*j, key) for j in new], super().also(new))); return [s.known[(*j, key)] for j in todo]

    def order(s, Q, D):
        k = (tuple(Q), tuple(D))
        if k not in s.alike:
            s.alike[k] = super().order(Q, D)
        return s.alike[k]

    def ties(s):
        Z = super().ties()
        for e, way in (("a", -1), ("b", 1)):
            P, turn = Z["P" + e].copy(), Z["turn"].copy()
            for w, (M, up) in s.M.items():
                k = np.flatnonzero(Z["w" + e] == w)
                if len(k):
                    i = np.abs(s.raw[w]["t"][None] - Z["t" + e][k][:, None]).argmin(1); m = M[i]; P[k] = np.c_[spin(P[k, :2], m[:, 0]) * m[:, 3:4] + m[:, 1:3], P[k, 2] * m[:, 3] + up[i]] / s.size; turn[k] = wrap(turn[k] + way * m[:, 0])
            Z["P" + e], Z["turn"] = P, turn
        return Z


def lie(w, m, h, size):
    """A walk's photos where its placing has them, moment by moment (placed), in the phones' metres -> C, R"""
    c, z = np.cos(m[:, 0]), np.sin(m[:, 0]); R = np.einsum("nij,njk->nik", np.stack([c, -z, 0 * c, z, c, 0 * c, 0 * c, 0 * c, 1 + 0 * c], 1).reshape(-1, 3, 3), w["R"]); return np.c_[spin(w["C"][:, :2], m[:, 0]) * m[:, 3:4] + m[:, 1:3], w["C"][:, 2] * m[:, 3] + h] / size, R


def hold(P, W, L, S, where, lost, K, known, say=say):
    """P, W, L: all the walks as the phone has them (paths, photos, marks); S: their trails (trail_start.py by_trails). where: {walk's row: the folder whose onref.json lays it}; lost: the row of the one looked for. Any other is left out.
    -> dict: P, S, shots, at, how, T1 (what second_look.py search asks for), size (map metres to one of the phone's, the middle of those that stand), spread (how far apart they are in it)"""
    all_ = {}; P2, W2, L2, S2, M2 = list(P), [], [], list(S), {}
    for i, x in enumerate(P):
        if i in where:
            all_[i] = placed(where[i], x["odo"])
    s = np.array([np.nanmedian(M[:, 3]) for M, _ in all_.values() if np.isfinite(M[:, 3]).any()]); size = float(np.median(s)); spread = 1.4826 * float(np.median(np.abs(s - size))) / size; at = {}; first = TS.numbered(P)[0]
    for i, (x, w) in enumerate(zip(P, W)):
        n = len(w["t"]); none = dict(place=np.full((n, 3), np.nan), way=np.full((n, 3), np.nan), turn=np.full(n, np.nan), size=np.ones(n))
        if i not in all_:
            W2.append({**w, **none}); L2.append(L[i] if i == lost else [None] * len(L[i])); S2[i] = S2[i] if i == lost else None; continue
        M, up = all_[i]; k = np.isfinite(M).all(1); cs = (WG.by(M, np.c_[x["cs"], 0 * x["odo"]])[:, :2] / size)
        if S[i] is not None:                                # (where its trail has it, said of its path as it lies on the map)
            q = S[i][:, 0] - M[:, 0]; S2[i] = np.c_[q, WG.by(S[i], np.c_[x["cs"], 0 * x["odo"]])[:, :2] - spin(cs, q), np.ones(len(q))][k]
        P2[i] = {**x, "cs": cs[k], **{c: x[c][k] for c in ("t", "odo", "part", "C", "R")}}; at |= {int(first[i]) + j: (0., 0., 0., 1.) for j in range(x["n"]) if (P2[i]["part"] == j).sum() >= 10}
        m, h = placed(where[i], np.interp(w["t"], x["t"], x["odo"])); M2[i] = (m, h); W2.append({**w, **none}); L2.append([y if f else None for y, f in zip(L[i], np.isfinite(m).all(1))])
        if n:
            C, R = lie(w, m, h, size); W2[i].update(C=C, R=R, place=C, way=R[:, :, 2])
    raw = [{**w, "place": np.full((len(w["t"]), 3), np.nan), "way": np.full((len(w["t"]), 3), np.nan), "turn": np.full(len(w["t"]), np.nan), "size": np.ones(len(w["t"]))} for w in W]; shots = Held(P2, raw, W2, L2, K, M2, size, known, say)
    # (who among them bears whom out: photos that stand near one another and look the same way, as the usual laying picks them)
    shots.left = KNOWN; shots.compare(PT.pairs(W2, dict(K, own=0, most=KNOWN))[0], 0, KNOWN); T1 = TS.ties_of([shots.ties()], P2); shots.left = SL.MOST; shots.new()
    return dict(P=P2, S=S2, shots=shots, at=at, how={p: SL.speaks(T1, p, {q: m for q, m in at.items() if q != p}, at[p])[0] for p in at}, T1=T1, size=size, spread=spread, lost=lost, walks=len(all_), where=where)


# ---------------------------------------------------------------- the one that is lost

def ask(H, trail=True, say=say):
    """Looked for by second_look.py's whole look. trail: its own trail may speak (for the easier bars where it says the same, and against). -> {stretch: placing}, what was said of each, all ties, the walks found again"""
    P, i = H["P"], H["lost"]; first, walk, _ = TS.numbered(P); shots = H["shots"].new(); shots.left, shots.check, shots.say, shots.saw = SL.MOST, SL.CHECK, say, set(); shots.cut, shots.past, shots.given = 0, 0, frozenset()
    S = [s if trail or j != i else None for j, s in enumerate(H["S"])]; shots.picker(H["T1"], H["at"]); now, _, V, again = SL.search(P, H["at"], H["how"], H["T1"], shots, S, say); V = {p: v for p, v in V.items() if walk[p] == i or v.get("first")}
    if V:
        SL.told(P, S, V, say)
    got, T = {p: M for p, M in now.items() if walk[p] == i}, SL._join(H["T1"], TS.ties_of([shots.ties()], P)); return borne(H, got, V, T, again, say)


def borne(H, got, V, T, again, say):
    """ONE THAT STANDS FEET WRONG CARRIES THE LOST WALK ALONG where it holds most of its ties and the check, done with two found again, never asked it (1 placed wrong in 128 askings with one of four that stand 4 to 5 ft wrong). So each that holds
    CARRIED of what speaks for a place is asked by name; one that does not come back is left out, and the place must stand without it, BESIDE where it was: by every bar, or by the vote with STRICT bunches (which photos were asked at the
    place last is chance: 103 bunches with the others, 0 of them of the photos asked there, all of those with the one left out)"""
    P, at = H["P"], H["at"]; first, walk, _ = TS.numbered(P); V, again, before = dict(V), set(again), len(got)
    for w in sorted({x for p in got for x, n in V[p]["by"].items() if x != H["lost"] and n >= max(2, CARRIED * V[p]["n"])} - again):
        ok, more = SL.proved(P, at, H["how"], H["T1"], H["shots"], say, [w]); again |= more; rest = {q: m for q, m in at.items() if walk[q] != w}
        for p in [p for p in got if w not in more and V[p]["by"].get(w, 0) >= CARRIED * V[p]["n"]]:
            c, M = SL._middle(P, first, walk, p), got[p]; v = SL.judged(T, p, rest, M[3], lambda M, p=p: V[p].get("off"), (), walk, again); put = lambda m: spin(c, m[0]) * m[3] + np.array(m[1:3]); far = float(np.linalg.norm(put(v["M"]) - put(M))) if v["M"] else math.inf  # noqa: E731
            if not ok or far > BESIDE or v["why"] and (v["vote"] or v["n"] < SL.STRICT):
                V[p] = dict(V[p], why=f"{V[p]['by'][w]} of its {V[p]['n']} bunches are with one walk that " + ("was not found again where it stands, and without that one " + (f"it would lie {far * FT:.1f} ft off" if BESIDE < far < math.inf else v["why"]) if ok else "was found somewhere else than it stands")); got.pop(p)
            else:
                V[p] = dict(V[p], freed=True) if v.get("freed") else V[p]; say(f"  {V[p]['by'][w]} of the {V[p]['n']} bunches are with one walk that was not found again; without it the place stands, {far * FT:.1f} ft off.")
    for p in [p for p in got if V[p]["by"].get(H["lost"], 0) and len(got) < before]:      # (and what hung on a stretch of its own that is out now)
        v = SL.judged(T, p, at, got[p][3], lambda M, p=p: V[p].get("off"), (), walk, again)
        if v["why"]:
            V[p] = dict(V[p], why="it hangs on a stretch of its own that was refused after all"); got.pop(p)
    return got, V, T, again


def one_size(H, T, got):
    """WHAT ITS TIES TO THOSE THAT STAND SAY OF ITS SIZE, theirs being 1: each stretch laid by a turn and a shift of its own, one size for all of it. -> (size, how sure: left out a fifth of the time after another, or None: not told, why not)"""
    X = []
    for p, M in got.items():
        s = TS.sides(T, p, H["at"])
        if s is not None:
            m = TS.agrees(*s[:3], M[0], np.array(M[1:3]), TS.AGAINST - TS.TOL, 2.); X += [[p, *(v[m] for v in (s[0], s[1], s[3], s[4]))]] if m.sum() > 3 else []
    if not X:
        return 1., None, "no stretch of it is tied to them by itself"
    wide = max(float(np.subtract(*np.percentile(Y @ np.linalg.svd(Y, full_matrices=False)[2][0], (95, 5)))) for Y in (x[1] - np.median(x[1], 0) for x in X))

    def fit(out=()):
        k = 1.
        for _ in range(8):
            a = b = 0.
            for _, A, B, bunch, spell in X:
                m = ~np.isin(spell, out)
                if m.sum() < 4 or np.ptp(A[m], axis=0).max() < 2.:
                    continue
                w = 1 / np.unique(bunch[m], return_inverse=True, return_counts=True)[2][np.unique(bunch[m], return_inverse=True)[1].ravel()]; q, _, e = WG.rigid(A[m] * k, B[m], w, soft=.3); u = w / (1 + (e / max(.3, 1.5 * float(np.median(e)))) ** 2); r = spin(A[m], q); r = r - u @ r / u.sum(); y = B[m] - u @ B[m] / u.sum(); a += float((u * (r * y).sum(1)).sum()); b += float((u * (r ** 2).sum(1)).sum())
            if not b:
                return math.nan
            k = a / b
        return k
    t = np.unique(np.concatenate([x[4] for x in X])); k = fit(); each = np.array([fit(f) for f in np.array_split(t, 5)]) if len(t) >= SIZED["spells"] else np.full(5, math.nan); sd = math.sqrt(.8 * float(((each - each.mean()) ** 2).sum()))
    why = f"they are of {len(t)} spells" if len(t) < SIZED["spells"] else f"they lie over {wide * FT:.0f} ft" if wide < SL.WIDE else "they do not say one size" if not np.isfinite(sd) or sd > SIZED["sd"] or np.abs(each - k).max() > SIZED["fifth"] else ""
    return k, sd if np.isfinite(sd) else None, why


def unsure(H, p, t):
    """How far out a walk that stands is by its own file at these seconds of stretch p: an axis, in the phones' metres; and whether the file says it (else UNSAID)"""
    first, walk, _ = TS.numbered(H["P"]); i = walk[p]; o = TS.load(os.path.join(H["where"][i], "onref.json")); c = np.array([w["c"] for w in o["windows"]], float); sd = np.array([math.nan if w.get("sd") is None else w["sd"] for w in o["windows"]], float)
    sd = sd[np.abs(np.interp(t, H["P"][i]["t"], H["P"][i]["odo"])[:, None] - c).argmin(1)]; ok = np.isfinite(sd); return np.where(ok, sd, UNSAID) / H["size"], ok


def bending(H, T, M, V, doubt):
    """EACH STRETCH BENT (path_bend.py), the one with most ties first; held by its ties with the walks that stand and with its own stretches bent before it, each as unsure as it says it is at that moment. THE BARS IT PASSED AS A STIFF PIECE ARE ASKED AGAIN of the ties the bent path kept, for it lets in others and leaves
    some out: as many as the vote asks; more than one walk, where the vote had more (second_look.py LEAN); and more than one thing 45 ft through, the harder of the two bars there: a path that bends follows one thing easier. -> {stretch: Bent}, {stretch: why it has no place bent}"""
    P, i, at = H["P"], H["lost"], H["at"]; W = P[i]; first, walk, _ = TS.numbered(P); out, no = {}, {}
    for p in sorted(M, key=lambda p: -V[p]["n"]):
        a, b = TS.rows(T, p, {**at, **out}); n = np.r_[a, b]; mine = np.flatnonzero(W["part"] == p - first[i])
        if not len(n):
            no[p] = "it is tied to a stretch of its own alone, and that one has no place bent"; continue
        t, u, own, there, q = np.r_[T["ta"][a], T["tb"][b]], np.r_[T["tb"][a], T["ta"][b]], np.r_[T["Pa"][a], T["Pb"][b]], np.r_[T["Pb"][a], T["Pa"][b]], np.r_[T["turn"][a], -T["turn"][b]]; o = np.r_[T["pb"][a], T["pa"][b]]; G, sd = np.zeros((len(n), 4)), np.zeros(len(n)); owe = o * 100000 + np.floor(u / PB.SLOW).astype(int)
        for x in np.unique(o):
            k = o == x
            if x in out:                                    # (what one walk or thing carries there it carries here: half of that circle an axis)
                G[k] = np.c_[out[x].place(u[k]), np.full(k.sum(), M[x][3])]; sd[k] = np.sqrt(np.trace(out[x].unsure(u[k]), axis1=1, axis2=2) / 2 + (out[x].terms(u[k])[:, 3] / 2) ** 2)
            else:                                           # (where the file says nothing of it, nothing says it is another error a minute later: one for the walk, whole, however often it is asked)
                G[k], (sd[k], ok) = at[int(x)], unsure(H, int(x), u[k]); owe[k] = np.where(ok, owe[k], -1 - walk[int(x)])
        s = M[p][3]; B = PB.Bent(W["t"][mine], W["cs"][mine] * s, M[p], dict(t=t, P=own * s, X=spin(there, G[:, 0]) * G[:, 3:4] + G[:, 1:3], q=wrap(G[:, 0] + q), bunch=T["bunch"][n], own=T["sd"][n][:, [0, 2]], who=np.array([walk[int(x)] for x in o], int), owe=owe, sd=sd, fresh=T["fresh"][n]), doubt).grow()
        on, bunch, who = B.on, B.T["bunch"], B.T["who"]; count = lambda m: len(np.unique(bunch[m])); by = {int(w): count(on & (who == w)) for w in np.unique(who[on])}; most = max(by, key=by.get, default=None)  # noqa: E731
        if count(on) < TS.BUNCHES or len(np.unique(B.spell[on])) < TS.SPELLS:
            no[p] = "bent, it keeps too few of its ties"
        elif most != i and V[p].get("one") is None and count(on & (who != most)) < max(2, SL.LEAN * count(on)):
            no[p] = "bent, it hangs on one walk alone, and the ties of the others are out"
        elif not PB.wide(B.T["P"][on], bunch[on]):
            no[p] = f"bent, all that ties it lies within {PB.ACROSS * FT:.0f} ft: it may be one thing"
        else:
            out[p] = B
    return out, no


def bent_window(H, W, B, mine, c, a, b, s):
    """One window of a bent stretch: metres c walked, read from a to b. -> its placing (one stiff piece, as every window is), how sure (m, 95 in 100), its terms, whether its ties dispute it"""
    G, r = H["size"], mine[np.abs(W["odo"][mine] - c).argmin()]; k = np.r_[r, mine[(W["odo"][mine] >= a) & (W["odo"][mine] <= b)][::3]]; m = B.place(W["t"][k]); cs = W["cs"][k] * s; bow = float(np.linalg.norm(spin(cs, m[0, 0]) + m[0, 1:] - spin(cs, m[:, 0]) - m[:, 1:], axis=1).max())
    each = B.terms(W["t"][k]); e = G * (float(np.sqrt((each ** 2).sum(1)).max()) + bow); return (float(wrap(m[0, 0])), m[0, 1] * G, m[0, 2] * G, s * G), e, [*(G * each.max(0)), G * bow], bool(B.disputed(W["t"][r:r + 1])[0])


def put(H, got, V, T, again, size=None, aside=None, bends=False, told=None, shape=None):
    """THE FILE. size: None: theirs, or its own where its ties tell it; "theirs"; "phone": the phone's own (the bench). aside: a list, given every window of a stretch that was placed as it was BEFORE any was given no place, with what is
    said of it, term by term (the bench, reach). bends: each stretch then bent by its ties (a dict is filled with them). told: a list, given every window of a stretch the look placed: (stretch, metres walked, why it has no place or "", its word of doubt term by term or None) (not_kept).
    shape: the word shape, the bench alone (Shape): asked where the first guard would refuse. -> onref.json or None, what is to be said"""
    P, i, at = H["P"], H["lost"], H["at"]; W = P[i]; first, walk, _ = TS.numbered(P)
    if bends is False and any(V[p].get("freed") for p in got):
        # (WHAT ONLY THE WORD trueother LET THROUGH IS PUT DOWN BENT OR NOT AT ALL. Laid whole, a path that jumped 4 to 6 ft half way has its lesser part that far out, and says 2.9: the vote as it was refused such a path for its two halves, and the word frees some. Bent by its ties it is right. And what hangs on such a stretch of its own must stand without it, as in borne)
        got = {p: M for p, M in got.items() if not V[p].get("freed")}; got = {p: M for p, M in got.items() if not V[p]["by"].get(i) or not SL.judged(T, p, {**at, **{q: m for q, m in got.items() if q != p}}, M[3], lambda M, p=p: V[p].get("off"), (), walk, again)["why"]}
        if not got:
            return None, FREED
    if not got:
        why = max(((v["n"], v["why"]) for p, v in V.items() if walk[p] == i and v["why"]), default=(0, "it could not be checked by walks that stand, or none of its photos is tied to theirs"))[1]; return None, why
    own, sd, not_told = one_size(H, T, got); k, doubt, how = 1., math.hypot(H["spread"], UNTOLD if not_told else OF_ONE), "theirs"; others = lambda p: {**at, **{q: (*m[:3], m[3]) for q, m in got.items() if q != p}}; M = dict(got)  # noqa: E731
    if size == "phone":
        k, how = 1 / H["size"], "the phone's own"
    elif size is None and not not_told and abs(own - 1) > SIZED["times"] * sd:
        doubt = max(doubt, abs(own - 1))
        if abs(own - 1) > SIZED["most"]:
            return None, f"its ties would have it {100 * (own - 1):+.0f}% against the walks that stand: no phone is so far out"
        v = {p: SL.judged(T, p, at, own, lambda M, p=p: V[p].get("off"), (), walk, again) for p in got}
        if abs(own - 1) < SIZED["least"] or any(x["why"] for x in v.values()):      # (told, and not to be had: then it is a doubt, and said to be)
            how = "theirs, though its ties say another"
        else:
            M, k, doubt, how = {p: x["M"] for p, x in v.items()}, own, max(sd, OF_ONE), "its own, told by its ties"
    fit = {}
    for p in got:
        A, B, q, bunch, spell = TS.sides(T, p, others(p)); m = TS.agrees(A * M[p][3], B, q, M[p][0], np.array(M[p][1:3]))
        if k != M[p][3] and m.sum() > 1:                    # (another size: about its ties' own middle)
            w = 1 / np.unique(bunch[m], return_inverse=True, return_counts=True)[2][np.unique(bunch[m], return_inverse=True)[1].ravel()]; t, d, _ = WG.rigid(A[m] * k, B[m], w, soft=.15); M[p] = (t, *d, k)
        e = np.linalg.norm(spin(A[m] * k, M[p][0]) + M[p][1:3] - B[m], axis=1); e = np.array([np.median(e[bunch[m] == b]) for b in np.unique(bunch[m])]); a, b = TS.rows(T, p, others(p)); t = np.r_[T["ta"][a], T["tb"][b]][m]; mid = np.median(A[m], 0); r = float(np.sqrt(((A[m] - mid) ** 2).sum(1).mean()))
        near = float(np.percentile(e, 95)); fit[p] = dict(near=near, mid=mid, turn=near / 2 / max(r, 1.) / math.sqrt(max(1., len(np.unique(spell[m])) / 3)), t=t, odo=np.interp(t, W["t"], W["odo"]), P=A[m])
    G = H["size"]; key = lambda m: tuple(round(float(v), 5) for v in m); to_map = {p: (float(wrap(m[0])), m[1] * G, m[2] * G, m[3] * G) for p, m in M.items()}; of = {key(m): p for p, m in to_map.items()}; o = TS.windows(W, [to_map.get(int(first[i]) + j) for j in range(W["n"])], BY); far, on_, has = [], set(), {}  # noqa: E731
    note = (lambda *a: None) if told is None else (lambda *a: told.append(a)); FAR_, OUT_ = f"no photo tie that agrees lies within {REACH * FT:.0f} ft walked", f"by its own word it may be over {SURE * FT:.0f} ft out"      # noqa: E731
    B, shut = ({}, {}) if bends is False else bending(H, T, M, V, doubt); lost_, stiff = [], []; edge = np.array([w["c"] for w in o["windows"]]); edge = np.r_[-np.inf, (edge[1:] + edge[:-1]) / 2, np.inf]; bends.update(B) if isinstance(bends, dict) else None
    for i_, w in enumerate(o["windows"]):
        p = None if w.get("none") else of[tuple(w["M"][x] for x in ("theta", "tx", "ty", "s"))]; nowhere = dict(M=dict(theta=0., tx=0., ty=0., s=round(k * G, 5)), none=True)      # (its size all the same: the move casts the pictures by the middle one of all, twin-onref.mjs moveOnto)
        if p is None:
            w.update(nowhere); continue
        f = fit[p]; mine = np.flatnonzero(W["part"] == p - first[i]); r = mine[np.abs(W["odo"][mine] - w["c"]).argmin()]; j = int(np.abs(f["odo"] - w["c"]).argmin()); w["t"] = round(float(W["t"][r]), 2)
        d, g = float(np.linalg.norm(W["cs"][r] - f["mid"])), math.sqrt(float(np.abs(f["t"] - W["t"][r]).min())); e = WORD * G * math.hypot(f["near"], 2 * doubt * d, 2 * f["turn"] * d, 2 * WANDER * g, 2 * math.radians(WANDER_DEG) * g * float(np.linalg.norm(W["cs"][r] - f["P"][j])))
        if bends is not False:
            stiff += [w["c"]] if abs(f["odo"][j] - w["c"]) <= REACH and e <= SURE else []
            if p not in B:
                note(p, w["c"], shut[p], None); w.update(nowhere); continue
            b_ = B[p]; m, e, terms, no = bent_window(H, W, b_, mine, w["c"], edge[i_], edge[i_ + 1], k); at_ = float(np.abs(np.interp(b_.T["t"][b_.on], W["t"], W["odo"]) - w["c"]).min()); w["M"] = dict(zip(("theta", "tx", "ty", "s"), (round(float(v), 5) for v in m))); lost_.append(no)
            if aside is not None:
                aside.append(dict(c=w["c"], M=w["M"], far=at_, e=e, terms=terms, no=no))
            note(p, w["c"], "all its photo ties near in time say another place" if no else FAR_ if at_ > REACH else OUT_ if e > SURE else "", terms)
            if no or at_ > REACH or e > SURE:
                w.update(nowhere); continue
            far.append(e); on_.add(p); has[i_] = p, e; w["sd"] = round(e / 2, 3); continue
        if aside is not None or told is not None:
            terms = [WORD * G * v for v in (f["near"], 2 * doubt * d, 2 * f["turn"] * d, 2 * WANDER * g, 2 * math.radians(WANDER_DEG) * g * float(np.linalg.norm(W["cs"][r] - f["P"][j])))]; note(p, w["c"], FAR_ if abs(f["odo"][j] - w["c"]) > REACH else OUT_ if e > SURE else "", terms)
        if aside is not None:
            aside.append(dict(c=w["c"], M=w["M"], far=abs(float(f["odo"][j] - w["c"])), e=e, terms=terms))
        if abs(f["odo"][j] - w["c"]) > REACH or e > SURE:
            w.update(nowhere); continue
        far.append(e); on_.add(p); w["sd"] = round(e / 2, 3)
    ok = np.array([not w.get("none") for w in o["windows"]]); c = np.array([w["c"] for w in o["windows"]]); near = np.abs(W["odo"][:, None] - c).argmin(1); share = float(ok[near].mean()) if len(c) else 0.
    # (BENDING OPENS NO DOOR THE STIFF WAY HELD SHUT WHERE NOTHING BUT THE TIES SPEAKS: a stiff piece's doubt grows with the way from its ties, and that kept out a walk of another lot tied by one like thing 60 ft through; bent it had a place near the thing. So where no trail of its own bears it out, the stiff way must have had one too)
    if bends is not False and share >= SHARE and not any((V[p].get("off") or (math.inf, 0.))[0] <= TS.TRAIL_M and V[p]["off"][1] <= TS.TRAIL_DEG for p in on_) and float(np.isin(c, stiff)[near].mean()) < SHARE:
        why = f"no trail of its own bears it out, and as one stiff piece it would have a place for {100 * float(np.isin(c, stiff)[near].mean()):.0f}% of its walking"
        stay = shape(o, {j: p for j, (p, _) in has.items()}, why, [V[p].get("off") for p in on_]) if shape else None
        if stay is None:                                    # (as ever; with the word: the others' shape does not bear it out, or could not be asked)
            return None, why + (f"; {shape.why}" if shape else "")
        for j in set(has) - stay:                           # (ONLY THE STRETCHES THE SHAPE KEEPS HAVE A PLACE: one that says no, one it has elsewhere and one too thin to be told have none. All that is said of the walk below is then of those it keeps)
            o["windows"][j].update(dict(M=dict(theta=0., tx=0., ty=0., s=round(k * G, 5)), none=True)); o["windows"][j].pop("sd"); p, e = has.pop(j)
            if told is not None:
                i_ = next(n for n, x in enumerate(told) if x[:2] == (p, o["windows"][j]["c"]) and not x[2]); told[i_] = (*told[i_][:2], "the others' shape does not keep this stretch", told[i_][3])
        far, on_, ok = [e for _, e in has.values()], {p for p, _ in has.values()}, np.array([not w.get("none") for w in o["windows"]]); share = float(ok[near].mean())
        if share < SHARE:
            return None, f"{why}; the others' shape keeps a place for only {100 * share:.0f}% of its walking, {100 * SHARE:.0f} asked"
    if share < SHARE and shut and not B:
        return None, next(iter(shut.values()))
    if share < SHARE:
        return None, f"only {100 * share:.0f}% of its walking lies near enough to a photo tie that says where it is (within {REACH * FT:.0f} ft walked, and {SURE * FT:.0f} ft of doubt at 95 in 100)"
    on = {x for p in on_ for x in V[p]["by"] if x != i}; n = sum(V[p]["n"] for p in on_); fresh = sum(V[p]["fresh"] for p in on_); worst = max(FLOOR, float(np.percentile(far, 95)))
    bent = ""
    if bends is not False:                                  # (of the ties the bent path keeps, not of those the stiff piece had)
        N = {p: (lambda m, T_=B[p].T, on=B[p].on: len(np.unique(T_["bunch"][on & m]))) for p in on_}; on = {int(w) for p in on_ for w in np.unique(B[p].T["who"][B[p].on]) if w != i}; n = sum(N[p](True) for p in on_); fresh = sum(N[p](B[p].T["fresh"] > 0) for p in on_); not_ = {w for p in on_ for w in B[p].no}
        bent = f" Bent by its ties: {100 * float(np.mean(lost_)):.0f}% of its windows have only ties that say another place, and none. {sum(int(b.groups[1]) for b in B.values())} of {sum(b.groups[0] for b in B.values())} groups of ties say what no phone could have come to, and are out" + (f"; {len(not_)} of the walks that stand {'is' if len(not_) == 1 else 'are'} not believed there" if not_ else "")
    o.update(worstM=round(worst, 3), corners="not used", photos=dict(bunches=n, fresh=fresh, walks=len(on), stands=H["walks"], stretches=len(on_), share=round(share, 3), size=round(k, 5), sizeHow=how, sizeDoubt=round(doubt, 5), checked=len(again)))
    if bent:
        o["photos"]["bends"] = True
        if shape and shape.kept:
            o["photos"]["shape"] = shape.kept; bent += ". No trail bears it out; the others' shape does"
    return o, (f"{100 * share:.0f}% of its walking ({len(on_)} of {W['n']} stretches), by {n} bunches of ties, {o['photos']['fresh']} of them by photos asked there, with {len(on)} walks that stand. Its size is {how}: {100 * (k * G - 1):+.1f}% on the phone's, sure to {100 * doubt:.1f}%"
               + (f" (its ties: {not_told})" if not_told else f" (its ties say {100 * (own - 1):+.1f}% against theirs, sure to {100 * sd:.1f}%)") + f". It says of itself: within {worst * FT:.1f} ft at 95 in 100" + (bent and "." + bent))


def not_kept(H, got, V, told, why, terms=TERMS, say=say, how=""):
    """WHAT THE VOTE PUT DOWN AND THE MAP DOES NOT GET (2026-12-28, said under the word trueother alone: a stretch put down by 181 bunches had no place and no line said why): each stretch of the lost walk that the vote placed and that has no place, in whole or in part: how long, and which step took it out.
    That step is one of: a bar of the look after the vote (V's why: second_look.py judged, taken; borne here); or, window by window, put's own (told). why: what put said of the walk where it has no file, else nothing -> [(stretch, ft walked, ft with no place)]"""
    P, i = H["P"], H["lost"]; W = P[i]; first, walk, _ = TS.numbered(P); names, out = SL.names(P), []; ft = np.diff(W["odo"], append=W["odo"][-1:]) * FT
    for p in sorted(p for p, v in V.items() if walk[p] == i and v.get("vote") == "" and v["n"]):
        mine = np.flatnonzero(W["part"] == p - first[i]); all_ = float(ft[mine[:-1]].sum()); head = f"    PUT DOWN AND NOT KEPT, {names[p]}{how}: {V[p]['n']} bunches put it down, {all_:.0f} ft walked, {(W['t'][mine[-1]] - W['t'][mine[0]]) / 60:.1f} min; "; Z = [x for x in told if x[0] == p]
        if p not in got:
            say(head + f"REFUSED WHOLE by a bar after the vote: {V[p]['why']}."); out.append((p, all_, all_)); continue
        if not Z and V[p].get("freed"):
            say(head + f"not taken: {FREED}."); out.append((p, all_, all_)); continue
        if not Z:
            say(head + f"the walk was refused before any of it was asked: {why}."); out.append((p, all_, all_)); continue
        near = np.abs(W["odo"][mine][:, None] - np.array([x[1] for x in Z])).argmin(1); long_ = np.array([float(ft[mine[:-1]][near[:-1] == k].sum()) for k in range(len(Z))]); no = np.array([bool(x[2]) for x in Z])
        if no.any():
            by = {w: np.array([x[2] == w for x in Z]) for w in dict.fromkeys(x[2] for x in Z if x[2])}; what = []
            for w, m in sorted(by.items(), key=lambda v: -long_[v[1]].sum()):
                t = np.array([x[3] for x, k in zip(Z, m) if k and x[3] is not None]); what.append(f"{long_[m].sum():.0f} ft: {w}" + (f" ({np.median(np.linalg.norm(t, axis=1)) * FT:.1f} ft in the middle: " + ", ".join(f"{n} {v * FT:.1f}" for v, n in sorted(zip(np.median(t, 0), terms), reverse=True)) + ")" if len(t) and w.startswith("by its own word") else ""))
            say(head + ("ALL of it" if no.all() else f"{long_[no].sum():.0f} ft of it") + " has no place. " + "; ".join(what) + "." + (f" And the walk was refused: {why}." if why else ""))
            out.append((p, all_, float(long_[no].sum())))
    return out


# ---------------------------------------------------------------- the map's update

def read(walks, K, say=say):
    """-> P, W, L of the walks whose track can be read, in their order"""
    P = []
    for w in walks:
        p = TS.read(w[0]); P += [p] if p else []; say(f"  walk {TS.name(w[0])}: its track cannot be read: left out.") if p is None else None
    s = SL.read_photos(walks, P, K, say); return P, s.W, s.L


def trails(P, work):
    """Each walk's own trail, in one frame (trail_start.py start), made in folders of its own that hold the track and the trail alone: start writes where it is told, and nothing of the map's is"""
    top = os.path.join(work, "trails"); shutil.rmtree(top, ignore_errors=True); D = []
    for x in P:
        d = os.path.join(top, f"raw-{x['id']}"); os.makedirs(d); D.append(d); L = TS.load(os.path.join(x["dir"], "live.json")) or {}; json.dump(dict(geoTrail=L.get("geoTrail") or []), open(os.path.join(d, "live.json"), "w"))
        for f in os.listdir(x["dir"]):
            if f.startswith("track-"):
                os.symlink(os.path.realpath(os.path.join(x["dir"], f)), os.path.join(d, f))
    TS.start(os.path.join(top, "plan"), os.path.join(top, "frame.json"), D, say=lambda s: None); return TS.by_trails(P, os.path.join(top, "plan"))


def write(d, o):
    f = os.path.join(d, "onref.json")
    if os.path.exists(f):
        raise RuntimeError("it has a place already")
    json.dump(o, open(f + ".part", "w"), separators=(",", ":")); os.replace(f + ".part", f)


def place(work, still, lost, K=None, say=say, seen=None):
    """still, lost: [(raw, photos, grids)]. seen: P, W, L (the self-test). -> {walk: its file, or None}"""
    t0 = time.time(); K = K or dict(PT.KNOBS); still = [w for w in still if stands(w[0])]; os.makedirs(work, exist_ok=True); out = {}
    say(f"WALKS WITH NO PLACE, LOOKED FOR BY THEIR PHOTOS (word photoplace, new, off by default): {len(lost)}, among the photos of {len(still)} walks that stand, which stay where they are.")
    if word("xfeat"):
        say("  THE WORD xfeat IS NOT KNOWN HERE: it is the bench's alone (task later) until it is judged. SIFT alone is asked.")
    if word("shape"):
        say("  THE WORD shape IS NOT KNOWN HERE: it is the bench's alone (task later) until it is judged. A walk no trail bears out is refused, as ever.")
    if len(still) < LEAST:
        say(f"  under {LEAST} walks stand: nothing found could be checked. As before: no place."); return out
    P, W, L = seen or read(still + lost, K, say); say(f"  {sum(len(x['t']) for x in W):,} photos read, {time.time() - t0:.0f} s."); S = trails(P, work); at = {x["id"]: i for i, x in enumerate(P)}; where = {at[TS.name(w[0])]: w[0] for w in still if TS.name(w[0]) in at}; known = {}
    if len(where) < LEAST:
        say(f"  under {LEAST} of them can be read: nothing found could be checked. As before: no place."); return out
    for w in lost:
        x = TS.name(w[0]); out[x] = None
        if x not in at:
            continue
        try:
            H = hold(P, W, L, S, where, at[x], K, known, say); told = [] if word("trueother") else None; got = ask(H, say=say); o, why = put(H, *got, bends=word("bends"), told=told)
            if told is not None:
                not_kept(H, *got[:2], told, "" if o else why, BENT_TERMS if word("bends") else TERMS, say)
            if o:
                write(w[0], o); out[x] = o
            say(f"  walk {x}: " + (f"PLACED BY ITS PHOTOS: {why}." if o else f"REFUSED, no place, as before: {why}."))
        except Exception as e:                              # (one that fails has no place, as before, and the others go on)
            say(f"  walk {x}: NO PLACE, as before: the look failed ({type(e).__name__}).")
    say(f"BY THEIR PHOTOS: {sum(o is not None for o in out.values())} of {len(lost)} have a place now; {len(known):,} pairs of photos compared, {time.time() - t0:.0f} s."); return out


# ---------------------------------------------------------------- the word shape: borne out by the shape of the others (the bench alone)

SHAPE_S, SHAPE_ALL = 600., 1800.                # s: one walk asked of the shape may take so long, and all of a run so long (beside minutes=: the look's clock does not run then); the tool asks nothing new in the last minute, so that what it has is not lost with it. On real walks 13 to 62 s each, four cores (docs/TWIN-TUNING.md 6.91 (13))
HERE = os.path.dirname(os.path.abspath(__file__))
BREAKS = """const at = (f) => import(new URL(f, process.argv[1])), { trackBreaks } = await at('../lib/hold.js'), { trackRecs } = await at('./twin-onref.mjs'), { codeSum } = await at('./shape-witness.mjs');
console.log(JSON.stringify({ breaks: trackBreaks(trackRecs(process.argv[2])), code: codeSum() }));"""


def set_aside(d, top):
    """A walk's folder for the shape, made before its corners are hidden (trail_start.py blind): blind keeps the points, but takes away when the walk's start ends (start.json, view.json) and that a walk was kept out of the reference (live.json), and the shape is asked by both, as reference-laid.mjs laidWalk
    and shape-witness.mjs pointsOf read them. Of the corners and of any placing nothing is put there. -> the folder"""
    L, M = TS.load(os.path.join(d, "live.json")), TS.load(os.path.join(d, "meta.json")) or {}; F = [f for f in sorted(os.listdir(d)) if re.fullmatch(r"(track|cloud|labels)-\d+\.bin", f)]; to = os.path.join(top, f"raw-{TS.name(d)}")
    if not any(f.startswith("track") for f in F):
        raise SystemExit(f"{TS.name(d)}: not a walk's folder")
    if L is not None and set(L) == {"geoTrail"}:
        raise SystemExit(f"{TS.name(d)}: its corners are hidden already, and when its start ends with them: it is set aside before that or not at all")
    os.makedirs(to); [os.symlink(os.path.realpath(os.path.join(d, f)), os.path.join(to, f)) for f in F]; cut = max([0.] + [float((TS.load(os.path.join(d, f)) or {}).get("startCutS") or 0) for f in ("start.json", "view.json")])
    for f, o in (("meta.json", {k: M[k] for k in ("walk", "replayOf") if M.get(k)}), ("live.json", {k: True for k in ("heldOut", "recordOnly") if (L or {}).get(k)}), ("start.json", dict(startCutS=cut) if cut else None)):
        if o is not None:
            json.dump(o, open(os.path.join(to, f), "w"))
    return to


class Shape:
    """THE OTHERS' SHAPE ASKED OF A WOULD-BE PLACING (docs/TWIN-TUNING.md 6.91; the rule, its bars and the tool are its own and none is here). Who vouches: the lot's walks the control's graph LAID, where it has them, but the walk asked; no walk it did not lay, none kept out of the reference (reference-laid.mjs), no replay.
    Made as the task bears makes it: that graph's files beside the walks' points, then `reference-laid.mjs refs`, or for a walk of another lot `shape-witness.mjs whole`: once a run each, when first wanted. Then `shape-witness.mjs ask .. --told`: none of its nulls.
    Called by put with the would-be file and {window: stretch}: -> the windows that keep their place, or None: refused, and `why` says it. top: where set_aside put the walks. asks: what stands in for node (the self-test): (walk, the file) -> its answer, the metres where the phone lost its place"""
    node = "node"

    def __init__(s, top, plan, mine, far, work, say=say, asks=None):
        import tempfile
        s.top, s.mine, s.work, s.say, s.asks, s.tmp, s.had, s.refs = top, list(mine), work, say, asks, tempfile.mkdtemp(prefix="shape"), {}, {}; s.took, s.all, s.laid, s.none = 0., [], [], []; s.start()
        for x in s.mine:
            o, d = TS.load(os.path.join(plan, x, "onref.json")) or {}, s.raw(x)
            if o.get("by") != STANDS[1] or not os.path.isdir(d) or s.replays(x):
                s.none.append(x); continue
            to = os.path.join(s.tmp, "laid", f"raw-{x}"); os.makedirs(to); [os.symlink(os.path.realpath(os.path.join(d, f)), os.path.join(to, f)) for f in os.listdir(d)]; shutil.copy(os.path.join(plan, x, "onref.json"), os.path.join(to, "onref.json")); s.laid.append(x)
        lack = [x for x in [*s.mine, *far] if not os.path.isdir(s.raw(x))]
        say(f"WHERE NO TRAIL BEARS A WALK OUT, THE SHAPE OF THE OTHERS IS ASKED (the word shape, docs/TWIN-TUNING.md 6.91): {len(s.laid)} of the {len(s.mine)} walks stand as the graph laid them and may vouch, each for the others ({', '.join(s.laid) or 'none'}; one kept out of the reference is left out when it is made)" + (f"; not laid by it, or a replay, and vouching for nobody: {', '.join(s.none)}" if s.none else "")
            + (f". WITH NOTHING SET ASIDE, so no answer: {', '.join(lack)}" if lack else "") + ".")

    def raw(s, x):
        return os.path.join(s.top, f"raw-{x}")

    def replays(s, x):
        return str((TS.load(os.path.join(s.raw(x), "meta.json")) or {}).get("replayOf") or "")

    def start(s, x="", way="", arm=""):
        """The next walk and way; nothing said of it yet"""
        s.now, s.kept, s.word, s.why = (x, way, arm), None, "not asked", ""

    def run(s, until, *a):
        """node, ended when its time is up, with all that it started; the bench's own words are not for it (reference-laid.mjs reads TUNE_NEW, and the runs of 6.91 had none) -> what it printed"""
        env = {k: v for k, v in os.environ.items() if k not in ("TUNE_NEW", "TUNE_OLD")}; p = subprocess.Popen([s.node, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, start_new_session=True)
        try:
            out = p.communicate(timeout=max(1., until - time.time()))[0]
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL); p.communicate(); raise
        if p.returncode:
            raise RuntimeError(next((q for q in reversed(out.splitlines()) if q.startswith(("SHAPE WITNESS:", "Reference:"))), f"node ended with {p.returncode}"))
        return out

    def reference(s, x, until):
        """The others' shape for this walk -> its file"""
        far = x not in s.mine; key = "whole" if far else "left"; top, laid = os.path.join(s.tmp, key), [os.path.join(s.tmp, "laid", f"raw-{y}") for y in s.laid]
        if key not in s.refs:
            t0 = time.time(); os.makedirs(top, exist_ok=True)
            if far:
                s.run(until, "--max-old-space-size=6000", os.path.join(HERE, "shape-witness.mjs"), "whole", os.path.join(top, "ref.bin"), *laid)
            else:                                           # (the walk asked is left out of its own by its id; those not laid have no placing in their folder, and vouch for nothing)
                s.run(until, "--max-old-space-size=6000", os.path.join(HERE, "reference-laid.mjs"), "refs", top, *laid, *(s.raw(y) for y in s.none if os.path.isdir(s.raw(y))))
            s.refs[key] = time.time() - t0; s.say(f"    SHAPE: the {'shape of all of them, for the walks of another lot' if far else 'shape of the others, made for each walk'}: {s.refs[key]:.0f} s.")
        f = os.path.join(top, "ref.bin" if far else f"ref-{x}.bin")
        if not os.path.exists(f):
            raise RuntimeError("fewer than two others are laid, so there is no shape of theirs")
        return f

    def witness(s, x, f, until):
        """-> the tool's own answer, and the metres walked where the phone lost its place"""
        if not os.path.isdir(s.raw(x)):
            raise RuntimeError("nothing of it was set aside")
        if s.replays(x) and s.replays(x) in s.laid:
            raise RuntimeError("the capture it is a replay of is among the walks that vouch")
        ref = s.reference(x, until); to = os.path.join(os.path.dirname(f), "said.json"); s.run(until, "--max-old-space-size=4000", os.path.join(HERE, "shape-witness.mjs"), "ask", to, ref, s.raw(x), f, "--told", "--until", f"{until - 60:.0f}", "--cores", str(os.cpu_count() or 1))
        from pathlib import Path
        J = json.loads(s.run(until, "--input-type=module", "-e", BREAKS, Path(HERE, "photo_place.py").as_uri(), s.raw(x))); r = json.load(open(to)); r["code"] = J["code"]; return r, J["breaks"]

    def __call__(s, o, at, why, off=()):
        x, way, arm = s.now; t0 = time.time(); key = x, json.dumps(o["windows"]); d = os.path.join(s.work, "shape", f"{x}-{way}"); trail = [v for v in off if v and math.isfinite(v[0])]; r = None
        try:
            if key in s.had:                                # (the same place asked of twice, its trail heard and hidden: one answer)
                r, J = s.had[key]
            else:
                if s.took >= SHAPE_ALL:
                    raise TimeoutError
                os.makedirs(d, exist_ok=True); f = os.path.join(d, "onref.json"); json.dump(dict(o, photos=dict(bends=True, wouldBe=True)), open(f, "w")); r, J = (s.asks or s.witness)(*((x, f) if s.asks else (x, f, t0 + SHAPE_S)))
            if r.get("word") not in ("borne out", "no", "not told") or str(r.get("id")) != x or r.get("piece") or len(J) != r.get("jumps") or r["word"] == "borne out" and not r.get("stretches"):
                raise ValueError
            if r["word"] == "not told" and r.get("short"):
                raise TimeoutError
            s.had[key] = r, J; s.word = r["word"]; bad = ""
        except Exception as e:                              # (NO ANSWER REFUSES, as ever, and says why: node missing, a tool that fails, no time, an answer that is none)
            r, s.word = None, "no answer"; bad = "it ran out of time" if isinstance(e, (TimeoutError, subprocess.TimeoutExpired)) else "node is not here" if isinstance(e, FileNotFoundError) else str(e)[:200] if isinstance(e, RuntimeError) else f"what it gave is no answer ({type(e).__name__})"
        sec = time.time() - t0; s.took += sec; s.all.append((x, arm, s.word)); num = lambda v, f="{:.0f}%", by=100.: "-" if v is None else f.format(by * v)  # noqa: E731
        s.say(f"    SHAPE, {x}, {arm}: IN PLAIN REFUSED BY THE FIRST GUARD ({why})" + (f", its own trail {trail[0][0] * FT:.0f} ft and {trail[0][1]:.0f} degrees off" if trail else "") + ". "
              + (f"NO ANSWER OF THE OTHERS' SHAPE: {bad}. REFUSED, as without the word, and the arm SHAPE is not told of it" if r is None else f"ASKED OF THE SHAPE OF {r.get('others', '-')} OTHERS: {r['word'].upper()}" + (f" ({r['why']})" if r.get("why") else "")
                 + ("" if r.get("share") is None else f". The same thing in {r['yes']} of {r['yes'] + r['no']} squares, {num(r['share'])}; " + (f"its best other place {num(r['next'])}" if r.get("rivals") else "no other place was found") + f"; it moved {num(r['creptFt'], '{:.1f}', 1.)} ft when made good")) + f". {sec:.0f} s.")
        if r is None or r["word"] != "borne out":
            s.why = f"and the others' shape gave no answer ({bad})" if r is None else f"nor does the others' shape ({r['why'] or r['word']})"; return None
        import bisect
        L = r["stretches"]; good = {q["k"] for q in L if q["word"] == "kept"}; part = lambda j: bisect.bisect_right(J, o["windows"][j]["c"]); main = {}  # noqa: E731
        for p in set(at.values()):                          # (a window at the very end of a stretch may count to the next one, for the loss adds no metres: it keeps a place only if both do)
            k = [part(j) for j in at if at[j] == p]; main[p] = max(set(k), key=k.count)
        stay = {j for j, p in at.items() if part(j) in good and main[p] in good}; feet = {w: sum(q["ft"] for q in L if q["word"] == w) for w in ("kept", "too thin")}; all_ = sum(q["ft"] for q in L)
        s.kept = dict(share=round(r["share"], 3), next=None if r.get("next") is None else round(r["next"], 3), creptFt=round(r["creptFt"], 1), feet=round(all_), kept=round(feet["kept"])); s.why = "the others' shape bears it out"
        s.say(f"    SHAPE, {x}, {arm}: LET THROUGH. OF {all_:.0f} FT WITH A PLACE {feet['kept']:.0f} KEEP IT, {max(0., all_ - feet['kept'] - feet['too thin']):.0f} are refused and {feet['too thin']:.0f} too thin to be told: those have none. STRETCH BY STRETCH: " + "; ".join(f"{i + 1}: {q['ft']:.0f} ft, {num(q['share'])} of {q['n']} squares, moved {num(q['creptFt'], '{:.1f}', 1.)} ft: {q['word'].upper()}" for i, q in enumerate(L)) + ".")
        return stay

    def end(s):
        """The run's own line, and nothing of the scratch left"""
        shutil.rmtree(s.tmp, ignore_errors=True); of = lambda F, w: sum(b == w and F(x) for x, _, b in s.all); mine, far = (lambda x: x in s.mine), (lambda x: x not in s.mine)  # noqa: E731
        s.say(f"SHAPE, IN ALL: the first guard stopped {len(s.all)} askings of {len({x for x, _, _ in s.all})} walks. " + " ".join(f"{t}: {of(F, 'borne out')} borne out, {of(F, 'no')} not, {of(F, 'not told')} not told, {of(F, 'no answer')} with no answer." for t, F in (("Of this lot", mine), ("Of another lot", far)))
              + f" A walk the guard did not stop was not asked: its lines say so. {s.took:.0f} s for it all" + (f", {sum(s.refs.values()):.0f} of them for the others' shape" if s.refs else "") + "." + (" VOID WHERE THERE WAS NO ANSWER: those walks were refused as without the word, and what the arm SHAPE makes of them is NOT TOLD." if any(b == "no answer" for _, _, b in s.all) else ""))


# ---------------------------------------------------------------- the bench: each walk left out in turn

IN_A_ROW, YARDS, ALONG, PHOTOS = 5, 2, 10, 40      # spots 10 ft apart: so many one after another over 3 ft off are a piece laid wrong, so many over 8 ft too; so many the control moved, or a walk is not judged. And the photos with marks a walk of another lot needs, or its refusal tells nothing
BARS = dict(half=12., most=24., each=24.)       # in: where the control moved them, 50 and 80 in 100 of all the spots, and each walk's own middle (docs/TWIN-TUNING.md 6.75; the second lot's are 8, 15, 15)


def in_a_row(m):
    """The longest run of trues"""
    best = n = 0
    for x in m:
        n = n + 1 if x else 0; best = max(best, n)
    return best


def moved(raw, was):
    """How many spots 10 ft apart of a walk the control moved itself"""
    odo, X, _ = TS.moments(raw); return int((np.isfinite(PL.put(was, odo, X)).all(1) & ~PL.left_at(was, odo)).sum()) if os.path.exists(os.path.join(was, "onref.json")) else 0


def judge(raw, plan, o, was, say=say):
    """A placing against where the control has the walk, every 10 ft walked, IN THE ONE FRAME: no turn, shift or size is taken out. -> dict: off (in), one (its own size out), wrong (what stands over 3 ft off in the middle, or IN_A_ROW, or over 8 ft for YARDS; where the control
    left it as the corners had it: over 8 ft in the middle or IN_A_ROW), row (ft walked in a row over 3 ft off), over (the share that is), said (whether 95 in 100 lie within what it says of itself), told (the same where the control moved it alone, as the rule's bar 4 asks; None: under 5 such), true (that 95 of all), size (against the control's)"""
    os.makedirs(plan, exist_ok=True); json.dump(o, open(os.path.join(plan, "onref.json"), "w")); odo, X, _ = TS.moments(raw); A = PL.put(plan, odo, X); have = os.path.exists(os.path.join(was, "onref.json")); B = PL.put(was, odo, X) if have else np.full((len(X), 2), np.nan)
    left = PL.left_at(was, odo) if have else np.ones(len(X), bool); on = np.isfinite(A).all(1); k = on & np.isfinite(B).all(1); e = np.linalg.norm(A - B, axis=1); W = TS.path(raw); part = np.searchsorted(W["bounds"], np.interp(odo, W["odo"], W["t"])); wrong = []; G = dict(share=float(on.mean()), n=int(k.sum()), moved=int((k & ~left).sum()))
    if k.sum() < 5:
        return G | dict(off=np.zeros(0), one=np.zeros(0), wrong=[], said=None, told=None, size=None)
    for name, m in [("the whole walk", k), *((f"part {j + 1}", k & (part == j)) for j in np.unique(part[k]))]:
        for q, bar, of in ((m & ~left, TS.WRONG, ""), (m & left, TS.NO_SPOT, " from where the corners had it")):
            if q.sum() >= 5 and np.median(e[q]) > bar:
                wrong.append(f"{name} {np.median(e[q]) * FT:.1f} ft{of}")
    row = lambda m, bar: in_a_row(m & (np.nan_to_num(e) > bar)); m = k & ~left  # noqa: E731
    wrong += [f"{10 * row(q, bar)} ft of it in a row over {bar * FT:.0f} ft{of}" for q, bar, most, of in ((m, TS.WRONG, IN_A_ROW, ""), (m, TS.NO_SPOT, YARDS, ""), (k & left, TS.NO_SPOT, IN_A_ROW, " from where the corners had it")) if row(q, bar) >= most]
    a, b = A[k] - A[k].mean(0), B[k] - np.median(B[k] - A[k], 0) - A[k].mean(0); s = 1.
    for _ in range(8):                                      # (one size about its middle, and the shift that goes with it; no turn)
        r = b - a * s; r = r - np.median(r, 0); u = 1 / (1 + (np.linalg.norm(r, axis=1) / max(.15, 1.5 * float(np.median(np.linalg.norm(r, axis=1))))) ** 2); u /= u.sum(); y, z = a - u @ a, b - u @ b; s = float((u * (y * z).sum(1)).sum() / max(1e-9, (u * (y ** 2).sum(1)).sum()))
    r = b - a * s; r = np.linalg.norm(r - np.median(r, 0), axis=1); size = lambda d: float(np.nanmedian(WG.today(dict(raw=d), odo)[:, 3]))  # noqa: E731
    G |= dict(row=10 * row(m, TS.WRONG), over=float((e[m] > TS.WRONG).mean()) if m.any() else 0., mine=e[m] * IN, true=float(np.percentile(e[k], 95)), says=o["worstM"])
    return G | dict(off=e[k] * IN, one=r * IN, out=s - 1, left=left[k], wrong=wrong, said=bool(np.percentile(e[k], 95) <= o["worstM"]), told=bool(np.percentile(e[m], 95) <= o["worstM"]) if m.sum() >= 5 else None, size=size(plan) / size(was) - 1)


WORDS, SAYS = (2.5, 1.6, 1., .75), (0, 1, 2, 3, 4, 6, 99)


def reach(raw, plan, aside, was, rows, said=None):
    """WHAT THE TOOL GAVE NO PLACE, MEASURED (2026-12-26, 6.75: the second lot had every bar but reach): all the windows it left out for its own doubt or for want of a tie, with the place they would have had, against the control's, where the control moved it itself.
    Nothing is placed by it. Adds to rows: (said, terms.., walked from a tie, off), m, one a spot 10 ft apart; and to said how far off the spots stand that have no place because their ties dispute it (bends)"""
    if not aside or not os.path.exists(os.path.join(was, "onref.json")):
        return []
    os.makedirs(plan, exist_ok=True); json.dump(dict(v=1, by=BY, reachM=30, windows=[dict(c=w["c"], M=w["M"]) for w in aside], fallback=None, n=0, worstM=9., closing=None), open(os.path.join(plan, "onref.json"), "w")); odo, X, _ = TS.moments(raw); e = np.linalg.norm(PL.put(plan, odo, X) - PL.put(was, odo, X), axis=1)
    c = np.array([w["c"] for w in aside]); k = np.isfinite(e) & ~PL.left_at(was, odo) & (np.abs(odo[:, None] - c).min(1) < 6); n = np.abs(odo[k][:, None] - c).argmin(1); new = [(aside[i]["e"], *aside[i]["terms"], aside[i]["far"], float(v)) for i, v in zip(n, e[k]) if not aside[i].get("no")]; rows += [new]; said is None or said.extend(float(v) for i, v in zip(n, e[k]) if aside[i].get("no")); return new


def reached(rows, can, say=say, terms=TERMS):
    """What a smaller word would have placed, and how far out. rows: one list a walk; can: spots the control moved, all judged walks together"""
    A = [np.array(r) for r in rows if r]
    if not A:
        return
    Z = np.concatenate(A); say(f"WHAT WAS GIVEN NO PLACE, MEASURED ({len(A)} walks with a stretch placed, {len(Z)} spots of the {can} the control moved itself; no place is made by this). By what the tool says of a spot, how far it truly is, ft at 50 / 80 / 95%:")
    for a, b in zip(SAYS[:-1], SAYS[1:]):
        m = (Z[:, 0] * FT >= a) & (Z[:, 0] * FT < b)
        if m.any():
            q = np.percentile(Z[m, -1], (50, 80, 95)) * FT; t = np.median(Z[m, 1:6], 0) * FT; say(f"  says {a} to {b} ft: {m.sum()} spots, {q[0]:.1f} / {q[1]:.1f} / {q[2]:.1f}; more than it says at {100 * (Z[m, -1] > Z[m, 0]).mean():.0f}%. In the middle {', '.join(f'{x} {v:.1f}' for x, v in zip(terms, t))}")
    for f in WORDS:
        for far in (REACH / 2, REACH):
            on = [r[(r[:, 0] * f <= SURE) & (r[:, -2] <= far)] for r in A]; q = np.concatenate(on)
            if len(q):
                true = [np.percentile(r[:, -1], 95) / max(FLOOR, np.percentile(r[:, 0] * f, 95)) for r in on if len(r) >= 5]; p = np.percentile(q[:, -1], (50, 80, 95)) * IN; say(f"  were its word {f:.2f} of what it is, within {far * FT:.0f} ft walked: {100 * len(q) / max(1, can):.0f}% of that walking placed; {p[0]:.1f} / {p[1]:.1f} / {p[2]:.1f} in off; the longest in a row over 3 ft {10 * max(in_a_row(r[:, -1] > TS.WRONG) for r in on)} ft; true over said, walk by walk: {', '.join(f'{v:.1f}' for v in true)}")


NEAR_S, MIND = 15., 1.             # (along) s: a tie so near a spot in time speaks of it; m: bunches so near their own middle are of one mind


def along(H, got, T, raw, plan, was, marks, say=say, bent=None):
    """WHY A SPOT IS WRONG (2026-12-26, 6.75: 210 ft of one walk stood 5 to 8 ft out): each spot 10 ft apart of the stretches it could place, over 3 ft from the control's place or not: is there a photo tie near it in time that agrees with the placing, are there only
    ties that say ANOTHER place (thrown out by the vote), or none? And were it moved as those others say, all together, how far off would it then be? plan: where reach() left all the windows. bent: the stretches bent (put): asked of the bent path, moment by moment. Measures; nothing is placed by it"""
    P, i, at, G = H["P"], H["lost"], H["at"], H["size"]; W = P[i]; first, _, _ = TS.numbered(P); odo, X, _ = TS.moments(raw); A, B = PL.put(plan, odo, X), PL.put(was, odo, X); part = W["part"][np.abs(W["odo"][:, None] - odo).argmin(0)] + first[i]; now = np.interp(odo, W["odo"], W["t"]); near = lambda t, u: np.abs(np.asarray(t) - u) < NEAR_S  # noqa: E731
    D = {}; rows_ = []
    for p, M in got.items():
        q = TS.sides(T, p, at)
        if bent is not None:
            if p in bent:
                b = bent[p]; D[p] = (b.T["t"], b.misses()[0] * G, b.near, b.T["bunch"])
        elif q is not None:
            a, b = TS.rows(T, p, at); r = (q[1] - spin(q[0] * M[3], M[0]) - np.array(M[1:3])) * G; D[p] = (np.r_[T["ta"][a], T["tb"][b]], r, TS.agrees(q[0] * M[3], q[1], q[2], M[0], np.array(M[1:3])), q[3])
    k = np.isfinite(A).all(1) & np.isfinite(B).all(1) & ~PL.left_at(was, odo) & np.isin(part, list(D))
    for j in np.flatnonzero(k):
        t, r, ok, bunch = D[int(part[j])]; n = near(t, now[j]); d = B[j] - A[j]; mids = np.array([np.median(r[n & ~ok & (bunch == u)], 0) for u in np.unique(bunch[n & ~ok])]).reshape(-1, 2); one, left = 0., math.nan
        if len(mids):
            c = mids[np.linalg.norm(mids[:, None] - mids, axis=2).sum(1).argmin()]; one = float((np.linalg.norm(mids - c, axis=1) < MIND).mean()); left = float(np.linalg.norm(d - c))
        rows_.append((float(np.linalg.norm(d)), len(np.unique(bunch[n & ok])), len(mids), one, left, int(near(marks, now[j]).sum())))
    if not rows_:
        return []
    Z = np.array(rows_)
    for name, m in (("OVER 3 ft off", Z[:, 0] > TS.WRONG), ("within 3 ft", Z[:, 0] <= TS.WRONG)):
        if not m.any():
            continue
        yes, other = m & (Z[:, 1] > 0), m & (Z[:, 1] == 0) & (Z[:, 2] > 0); none = m & (Z[:, 1] == 0) & (Z[:, 2] == 0); q = other & (Z[:, 2] > 1) & (Z[:, 3] >= .6); f = lambda v: " / ".join(f"{x * FT:.1f}" for x in np.percentile(v, (50, 80)))  # noqa: E731
        say(f"    WHY, {W['id']}: {m.sum()} spots {name} ({f(Z[m, 0])} ft at 50 / 80%): {yes.sum()} have an agreeing photo tie within {NEAR_S:.0f} s ({np.median(Z[yes, 1]) if yes.any() else 0:.0f} bunches in the middle); {other.sum()} only ties that say another place ({np.median(Z[other, 2]) if other.any() else 0:.0f} bunches), {q.sum()} of those with two or more of one mind"
            + (f": moved as they say, {f(Z[q, 0])} ft off becomes {f(Z[q, 4])}" if q.any() else "") + f"; {none.sum()} have none. Photos with marks within {NEAR_S:.0f} s: {np.median(Z[m, 5]):.0f} in the middle, none at {100 * (Z[m, 5] == 0).mean():.0f}%.")
    return rows_


def partners(H, was, **bars):
    """THE PHOTOS OF THOSE THAT STAND WHICH SHOULD BE COMPARED WITH THE LOST WALK'S, that one lying WHERE THE CONTROL HAS IT: photo_ties.py pairs_of's own picking, six of each walk to a photo, asked from both sides as the usual laying asks. A photo with no marks, or of a stretch so short that nothing is laid on it (hold), can be compared with none, and is no partner. -> [(the lost walk's photo, a walk, its photo)]"""
    i, shots = H["lost"], H["shots"]; W, w = H["P"][i], shots.raw[i]; hide = lambda x, a: {**x, "place": np.where((np.array([m is not None for m in shots.L[a]], bool) & (a == i or np.isin(shots.part[a], list(H["at"]))))[:, None], x["place"], np.nan)} if len(x["t"]) else x  # noqa: E731
    if not len(w["t"]):
        return []
    C, R = lie(w, *placed(was, np.interp(w["t"], W["t"], W["odo"])), H["size"]); me = hide({**w, "place": C, "way": R[:, :, 2]}, i); return [(int(j), b, int(u)) for b in sorted(H["where"]) for _, j, _, u in PT.pairs_of([me, hide(shots.W[b], b)], {**shots.K, "own": 0, "wide": 0, **bars})]


def no_tie(H, got, T, raw, was, say=say, sets=False):
    """WHY A SPOT HAS NO TIE (the word notie; the rule was written before this, docs/TWIN-TUNING.md 6.75). Asked straight after ask(), of what was asked in that look alone (shots.saw). Judged are all the spots 10 ft apart the control moved itself, those in stretches with no place too, that have no agreeing tie within NEAR_S in their own stretch (as along: what
    lies beyond a loss of its place says nothing of this side of it). AGREEING is, in a stretch that has a place, with the place the look found for it, as a stiff piece; IN ONE THAT HAS NONE, WITH THE CONTROL'S, moment by moment. What would be tied were all asked, and the walking within REACH of a tie before and after, are by the control's place everywhere.
    Then its partners not asked yet are asked, and the same sieves let them through (doubt, depths, jury). Nothing stays of it: the look's ties, its purse and what it had asked are put back. Only the answers are kept (known), and an answer is of two photos as the phone took them, whoever asks: it saves time and changes none.
    SAID BESIDE THE RULE'S COUNTS, and not part of it: how many of those that would be tied had such a tie (one by the control's place) before anything more was asked, so that the place is what is off there and not the asking; how many lie in stretches with no place, which the cure the rule names does not ask; and what is left (mend). NOT ASKED is not only the purse
    running out (AT_PLACE): the look picks six from the lost photo's side alone and the rule from both, so of a stretch asked in full, at its right place, a spot in seven to one in three still falls under half (it then has 30 to 46% of its pairs, in made-up yards); hence the middle one's share, and how many have none. sets: which spots, and the pairs they should have had, nothing asked and nothing said (match_trial.py). -> counts, or None: nothing to judge"""
    t0 = time.time(); P, i, at, G, shots = H["P"], H["lost"], H["at"], H["size"], H["shots"]; W, w = P[i], shots.raw[i]; first, _, _ = TS.numbered(P); odo, X, _ = TS.moments(raw); have = os.path.exists(os.path.join(was, "onref.json"))
    k = np.isfinite(PL.put(was, odo, X)).all(1) & ~PL.left_at(was, odo) if have else np.zeros(len(odo), bool)
    if not k.any():
        say(f"    NO TIE, {W['id']}: the control moved nothing of it: not asked."); return None
    odo = odo[k]; now = np.interp(odo, W["odo"], W["t"]); part = W["part"][np.abs(W["odo"][:, None] - odo).argmin(0)] + first[i]

    def ties(T):
        """Its ties with those that stand: its stretch, s, metres walked, whether each agrees with the place (above), and with the control's; then for match_trial.py: fresh, the other's stretch and s, how far it says from the control's place (2, phones' metres) and turn, its bunch"""
        out = [np.zeros((0, 12))]
        for p in np.unique(W["part"]) + first[i]:
            q = TS.sides(T, p, at)
            if q is not None:                               # (they lie in the phones' metres, and the control's file in the map's)
                a, b = TS.rows(T, p, at); t = np.r_[T["ta"][a], T["tb"][b]]; o = np.interp(t, W["t"], W["odo"]); m = placed(was, o)[0]; his = TS.agrees(q[0] * m[:, 3:4] / G, q[1], q[2], m[:, 0], m[:, 1:3] / G); M = got.get(int(p)); out.append(np.c_[np.full(len(t), p), t, o, his if M is None else TS.agrees(q[0] * M[3], q[1], q[2], M[0], np.array(M[1:3])), his, np.r_[T["fresh"][a], T["fresh"][b]], np.r_[T["pb"][a], T["pa"][b]], np.r_[T["tb"][a], T["ta"][b]], q[1] - spin(q[0] * m[:, 3:4] / G, m[:, 0]) - m[:, 1:3] / G, wrap(q[2] - m[:, 0]), q[3]])
        return np.concatenate(out)
    tied = lambda Z: ((Z[:, 0] == part[:, None]) & (np.abs(Z[:, 1] - now[:, None]) < NEAR_S)).any(1); within = lambda Z: ((Z[:, 0] == part[:, None]) & (np.abs(Z[:, 2] - odo[:, None]) <= REACH)).any(1)  # noqa: E731
    old = ties(T); none = ~tied(old[old[:, 3] > 0]); near = (shots.part[i] == part[:, None]) & (np.abs(w["t"] - now[:, None]) < NEAR_S); of = lambda j: near @ np.bincount(np.array(j, int), minlength=len(w["t"]))      # noqa: E731  (of: how many of these pairs, by the lost walk's photo, each spot has)
    name = lambda j, b, u: (i, j, b, u) if (i, j) < (b, u) else (b, u, i, j); Q = {name(*q): q[0] for q in partners(H, was)}; also = shots.beside and shots.beside.key; made = lambda y: isinstance((shots.known.get(y) or (0, None))[1], dict) or bool(also) and (*y, also) in shots.done and isinstance((shots.known.get((*y, also)) or (0, None))[1], dict); asked = [y for y in Q if y in shots.saw]; new = sum(y not in shots.known for y in Q)  # noqa: E731
    all_, some, tie = of(list(Q.values())), of([Q[y] for y in asked]), of([Q[y] for y in asked if made(y)]); wide = of([j for j, _, _ in partners(H, was, near=2 * shots.K["near"], facing=75., each=1)]); other = of([y[1] if y[0] == i else y[3] for y in shots.saw if i in (y[0], y[2]) and y not in Q and made(y)])
    if sets:
        return dict(n=len(odo), none=none, alone=none & (all_ == 0), at=now, part=part, near=near, pairs=Q, old=old, ties=ties, tied=tied, within=within)
    alone = none & (all_ == 0); less = none & ~alone & (some < all_ / 2); thrown = none & ~alone & ~less & (tie > 0); not_ = none & ~alone & ~less & (tie == 0)
    keep = shots.Z, shots.done, shots.left, shots.saw; shots.done, shots.left, shots.saw = set(shots.done), len(Q) + 1, set()
    try:
        n = len(shots.known); len(Q) and (shots.named(list(Q)) if also else shots.compare(list(Q), 1, len(Q))); new = len(shots.known) - n if also else new; then = ties(TS.ties_of([shots.ties()], P))
    finally:
        shots.Z, shots.done, shots.left, shots.saw = keep
    has = np.isin(part, list(got)); would = none & tied(then[then[:, 4] > 0]); had = would & tied(old[old[:, 4] > 0]); before, after = (within(Z[Z[:, 4] > 0]) for Z in (old, then)); part_ = 100 * some[less] / all_[less]
    g = dict(none=none, alone=alone, still=alone & (wide == 0), less=less, not_=not_, thrown=thrown, would=would, had=had, bare=would & ~has, mend=would & has & ~had, before=before, after=after, placed=np.where(has, after, before)); r = dict(n=len(odo)) | {n: int(v.sum()) for n, v in g.items()}      # (placed: near a tie, were the stretches with a place asked and no other)
    say(f"    NO TIE, {W['id']}: {r['none']} of the {len(odo)} spots the control moved itself have no agreeing photo tie within {NEAR_S:.0f} s ({int((none & ~has).sum())} of them in stretches with no place): {r['alone']} ALONE ({r['still']} still so at twice the distance and 75 degrees; {int((alone & (near[:, [m is not None for m in shots.L[i]]].sum(1) == 0)).sum())} with no photo of its own there), {r['less']} NOT ASKED{f' ({int((part_ == 0).sum())} with none of its pairs asked, the middle one with {np.median(part_):.0f}%)' if len(part_) else ''}, "
        f"{r['not_']} ASKED, NO MATCH ({int((not_ & (other > 0)).sum())} with a tie from some other pair, put away), {r['thrown']} THROWN OUT.")
    say(f"    NO TIE, {W['id']}, ALL ITS PAIRS ASKED: {len(Q):,}, of which this look had asked {len(asked):,}. {r['would']} of the {r['none']} would have a tie within {TS.TOL * FT:.0f} ft of the control's place ({', '.join(f'{int((would & g[n]).sum())} of the {v}' for n, v in (('alone', 'ALONE'), ('less', 'NOT ASKED'), ('not_', 'NO MATCH'), ('thrown', 'THROWN OUT')))}); of these {r['had']} had one before more was asked, {r['bare']} are in stretches with no place, {r['mend']} neither. "
        f"Within {REACH * FT:.0f} ft walked of such a tie: {100 * r['before'] / len(odo):.0f}% of that walking as it was asked, {100 * r['after'] / len(odo):.0f}% then. ({new:,} pairs compared for this alone, {(time.time() - t0) / 60:.1f} min.)"); return r | dict(spots=g, at=now)


def no_ties(rows, missed=(), say=say):
    """The lot's word, all the walks' untied spots together, by the rule (docs/TWIN-TUNING.md 6.75). -> THE ASKING | ALONE | THE MATCHER | MIXED | None: nothing to tell by"""
    s = {n: sum(r[n] for r in rows) for n in ("n", "none", "alone", "still", "less", "not_", "thrown", "would", "had", "bare", "mend", "before", "after", "placed")}; part = f" NOT THE WHOLE LOT: not measured: {', '.join(missed)}." if missed else ""
    if not s["none"]:
        say(f"NO TIE, THE LOT: {s['n']} spots the control moved itself, none of them untied: NOT TOLD.{part}"); return None
    of = lambda n: 100 * s[n] / s["none"]; reach = 100 * s["after"] / s["n"]; end = "THE ASKING" if 2 * s["would"] >= s["none"] else "ALONE" if 2 * s["alone"] >= s["none"] else "THE MATCHER" if 2 * s["not_"] >= s["none"] else "MIXED"  # noqa: E731
    say(f"NO TIE, THE LOT ({len(rows)} walks; the rule: docs/TWIN-TUNING.md 6.75): {s['none']} of {s['n']} spots untied: ALONE {of('alone'):.0f}% ({of('still'):.0f}% still so at twice the distance), NOT ASKED {of('less'):.0f}%, ASKED, NO MATCH {of('not_'):.0f}%, THROWN OUT {of('thrown'):.0f}%. WOULD BE TIED IF ASKED: {of('would'):.0f}%. Within {REACH * FT:.0f} ft walked of a tie: {100 * s['before'] / s['n']:.0f}% of that walking, and {reach:.0f}% then. "
        + {"THE ASKING": "THE ASKING is the cause: half or more would be tied.", "ALONE": "ALONE: no photo of these walks can help half or more of them.", "THE MATCHER": "THE MATCHER: half or more were asked, and none matched.", "MIXED": f"MIXED: none of the three comes to half. The asking would {'' if reach >= 60 else 'NOT '}bring the lot to bar 1's 60% (of walking near a tie, which is the most it can place)."}[end] + part)
    say(f"NO TIE, THE LOT, WHAT ASKING A PLACED STRETCH AGAIN COULD MEND (beside the rule, whose word stands as it is): of the {s['would']} that would be tied {s['had']} had such a tie before more was asked (there it is not the asking that is wanting), {s['bare']} are in stretches with no place, which that cure does not ask; the {s['mend']} that are neither are, at the most, {of('mend'):.0f}% of the untied"
        f"{', UNDER HALF: the cure the word names is not the whole of it' if end == 'THE ASKING' and 2 * s['mend'] < s['none'] else ''}. Within {REACH * FT:.0f} ft walked of a tie, those stretches alone asked: {100 * s['placed'] / s['n']:.0f}% of that walking."); return end


def rule(arms, can, far, bars, void=(), say=say, cut=(), put_to=None):
    """THE PASS RULE OF 6.75, bar by bar, so that nobody has to read it off the lines above. arms: {name: {walk: None or judge's}}; can: {walk: moved()}; far: {walk of another lot: None refused, False refused and not told, else placed}. cut: those of the other lot there was no time for: bar b's to say, not bar 1's; put_to: {such a walk: (its pairs put to the other matcher, its ties of them that stand)} (both of the word xfeat alone) -> FAILS | NOT TOLD | STAYS OFF | PASSES"""
    all_ = []; word = lambda ok: "NOT TOLD" if ok is None else "pass" if ok else "NO"  # noqa: E731
    def bar(n, ok, what):                                   # noqa: E306
        all_.append((n, ok)); say(f"  {n}. {what}: {word(ok)}")
    say(f"THE PASS RULE (docs/TWIN-TUNING.md 6.75), bar by bar; bars in inches {bars['half']:.0f} / {bars['most']:.0f} and {bars['each']:.0f} a walk. Judged is a walk the control moved itself over {10 * ALONG} ft or more: {sum(n >= ALONG for n in can.values())} of {len(can)}.")
    for arm, r in arms.items():
        on = {x: r[x] for x in r if can.get(x, 0) >= ALONG}; got = {x: j for x, j in on.items() if j and j["n"] >= 5}; half = [x for x, j in got.items() if j["moved"] >= .5 * can[x]]; share = sum(j["moved"] for j in got.values()) / max(1, sum(can[x] for x in on)); mine = np.concatenate([np.zeros(0), *(j["mine"] for j in got.values())]); told = len(mine) >= 100 and sum(len(j["mine"]) > 0 for j in got.values()) > 2; size = [j["size"] for j in got.values()]
        bad = [x for x, j in r.items() if j and j["wrong"]]; q = np.percentile(mine, (50, 80)) if len(mine) else (0, 0); mid = max((float(np.median(j["mine"])) for j in got.values() if len(j["mine"])), default=0.); out = max((float(np.percentile(j["mine"], 95)) for j in got.values() if len(j["mine"])), default=0.); short = sum(j["told"] is False for j in r.values() if j and j["n"] >= 5); shorter = sum(not j["said"] for j in r.values() if j and j["n"] >= 5); full = len(on) > 2 and not void
        say(f" {arm}:"); bar("a", not bad if got or bad else None, f"walks with something over 3 ft wrong (over 8 where the control left it), of any that can be judged: {len(bad)}, asked: 0"); bar("1", None if not full else len(half) >= len(on) - 1 and share >= .6, f"judged walks placed for half or more of what the control moved: {len(half)} of {len(on)}, asked: all but one; {100 * share:.0f}% of that walking placed, asked: 60")
        bar("2", None if not told else bool(q[0] <= bars["half"] and q[1] <= bars["most"] and mid <= bars["each"] and out <= TS.WRONG * IN), f"{len(mine)} spots, asked: 100 of three walks; {q[0]:.1f} / {q[1]:.1f} in at 50 / 80%; the worst walk's own middle {mid:.1f}, its 95% {out:.1f}, asked: {TS.WRONG * IN:.0f}")
        bar("3", None if len(size) < 3 else bool(abs(np.median(size)) <= .01 and max(map(abs, size)) <= .02), "sizes against the control's: " + (f"{100 * float(np.median(size)):+.1f}% in the middle, asked: 1; the farthest {100 * max(map(abs, size)):.1f}, asked: 2" if size else "none")); bar("4", None if len(got) < 3 else short <= 1, f"walks that say too little of themselves (none may say over {SURE * FT:.0f} ft): {short}, asked: one at most (counted where the control left it too, which the rule keeps to bar a: {shorter})")
    placed_ = sum(v is not None and v is not False for v in far.values()); asked = sum(v is None for v in far.values()); say(" another lot:"); bar("b", False if placed_ else True if asked > 2 and not cut else None, f"walks of it placed: {placed_}, asked: 0; refused after a look in earnest: {asked} of {len(far)}, asked: 3 or more. (It counts for those alone that their own lot's run could place)" + (f"; NOT ASKED, for want of time or of walks that stand: {', '.join(cut)}" if cut else ""))
    if put_to:
        n = sum(v[0] > 0 for v in put_to.values()); say(f"     Of these {len(put_to)} walks {n} had a place named by SIFT and so were put to the other matcher: {sum(v[0] for v in put_to.values()):,} pairs of theirs, {sum(v[1] for v in put_to.values()):,} ties of its own that stand." + (" IT WAS PUT TO NONE OF THEM: BAR b SAYS NOTHING OF THE MATCHER, only that SIFT alone does not start on them." if not n else f" Of the other {len(put_to) - n} bar b says nothing of the matcher." if n < len(put_to) else ""))
    fails, no = any(ok is False and n in "ab" for n, ok in all_), [n for n, ok in all_ if ok is False]; end = "FAILS" if fails or any(n in "234" for n in no) else "STAYS OFF, for want of reach and not of right places" if no else "NOT TOLD" if any(ok is None for _, ok in all_) else "PASSES"; say(f"THE PASS RULE ON THIS LOT: {end}." + (" (Bar b is not told: not every walk of the other lot was asked.)" if cut and not placed_ else "")); return end.split(",")[0]


def whose(H, got, V, T, bent):
    """Of the ties that agree with the place of the lost walk's stretches (the one it was given, or else the one it was said to have): how many there are, and how many are the other matcher's (`fresh` 2, second_look.py named); and the same of the ties the bent path keeps"""
    n, i = np.zeros(4, int), H["lost"]; walk = TS.numbered(H["P"])[1]
    for p, v in V.items():
        M, q = got.get(p) or v.get("M"), TS.sides(T, p, H["at"]) if walk[p] == i else None
        if q is not None and M is not None:
            m = TS.agrees(q[0] * M[3], q[1], q[2], M[0], np.array(M[1:3])); n[:2] += m.sum(), (T["fresh"][np.concatenate(TS.rows(T, p, H["at"]))][m] == 2).sum()
    for b in bent.values():
        n[2:] += b.on.sum(), (b.T["fresh"][b.on] == 2).sum()
    return n


def later(plan, work, walks, others=(), K=None, say=say, seen=None, minutes=1e9, trail_too=True, only=(), bars=BARS, weights=None, other_matcher=None, shapes=None, asks=None):
    """THE BENCH (above). other_matcher: what stands in for XFeat (the self-test). shapes: where set_aside put the walks, for the word shape; asks: what stands in for its tool. -> {arm: {walk: None or judge's}}"""
    t0 = time.time(); K = K or dict(PT.KNOBS); beside = None
    if word("xfeat"):                                       # (torch, and all of match_trial.py, for this word alone; loaded before anything is read, so that what is lacking is said at once)
        if not (weights or other_matcher):
            raise SystemExit("the word xfeat wants its weights: --weights <dir> (match_trial.py fetch <dir>)")
        import match_trial as MT
        beside = other_matcher or MT.Net("xfeat", weights)
    if word("shape") and (not word("bends") or word("xfeat") or not shapes):      # (the guard is the bent way's alone; and the arm SHAPE is asked with SIFT alone, 6.91 (7))
        raise SystemExit("the word shape wants the word bends beside it, not xfeat, and the walks set aside before their corners were hidden: --shape <top> (photo_place.py aside)")
    os.makedirs(work, exist_ok=True); P, W, L = seen or read([*walks, *others], K, say); S = trails(P, work); at = {x["id"]: i for i, x in enumerate(P)}; ids = [TS.name(w[0]) for w in walks if TS.name(w[0]) in at]; far = [TS.name(w[0]) for w in others if TS.name(w[0]) in at]
    raw = {TS.name(w[0]): w[0] for w in [*walks, *others]}; where = {at[x]: os.path.join(plan, x) for x in ids if stands(os.path.join(plan, x))}; known, out, void, put_to, sift = {}, {}, [], {}, np.zeros(2)
    both, rows2, out2, no2 = word("bends"), [], {}, []              # (bends: both ways of putting it, by the same ties, each judged by itself; without the word not a line more)
    other_place = word("trueother"); why_not, untied, missed = word("notie"), [], []; once = why_not and not both       # (notie: the lines NO TIE, of the first way each walk is looked for; that word alone: the second way is not asked, so the pass rule is not told)
    if beside:
        beside = MT.Beside(beside, W, K, lambda: minutes * 60 - (time.time() - t0), say); say(f"BESIDE SIFT, WHERE A PLACE HAS BEEN NAMED AND SIFT MADE NOTHING OF A PAIR (the word xfeat, docs/TWIN-TUNING.md 6.79): {beside.arm.name}. All the pairs of such a place are asked, not {SL.AT_PLACE:,}.")
    if other_place:
        say("ANOTHER PLACE IS ONE THAT IS STILL ANOTHER WHEN IT HAS BEEN MADE GOOD (the word trueother, docs/TWIN-TUNING.md 6.81), or that is one where its ties themselves are: asked in every vote of this run. And of each stretch the vote put down that has no place, in whole or in part, a line says which step took it out.")
    shape = Shape(shapes, plan, ids, far, work, say, asks) if word("shape") else None; clock = lambda: time.time() - t0 - (shape.took if shape else 0.)      # noqa: E731  (what the shape takes is not the look's: minutes= ends the look where it would without the word)
    rows = []; marked = {x: sum(m is not None for m in L[at[x]]) for x in [*ids, *far]}; say("  photos with marks: " + ", ".join(f"{x} {n}" for x, n in marked.items()) + ".")
    say(f"EACH WALK LOOKED FOR AS IF IT WERE LOST, among the others where the control has them: {len(ids)} walks, {len(where)} with a place by the control; {len(far)} walks of another lot asked of this one. {sum(len(x['t']) for x in W):,} photos, {time.time() - t0:.0f} s.")
    for x in [x for x in [*ids, *far] if not only or x in only]:
        if clock() / 60 > minutes:
            void.append(x); continue                        # (with the word xfeat a walk of another lot not asked for want of time leaves bar b untold: they come last, and it is time that runs out)
        there = {i: d for i, d in where.items() if i != at[x]}; other = x in far
        if len(there) < LEAST:
            say(f"  {x}: under {LEAST} others stand: not asked."); void.append(x); continue
        t1 = time.time(); H = hold(P, W, L, S, there, at[x], K, known, lambda s: None); H["shots"].beside = beside; held = time.time() - t1, H["shots"].saw, H["shots"].spent; sift += held[2]
        ways = ("another lot",) if other else ("its trail may speak", "its trail hidden") if trail_too and H["S"][at[x]] is not None else ("its trail hidden",) if H["S"][at[x]] is not None else ("no trail kept",)
        for arm in ways[:1] if once else ways:
            log, was_, t1 = [], beside and (beside.pairs, beside.read + beside.matched, *H["shots"].spent), time.time()
            try:
                got = ask(H, arm == "its trail may speak", log.append)
            except SL.OutOfTime:                            # (of this look nothing is told: what was found so far stands on a part of its pairs)
                void.append(x); say(f"  {x}, {arm}: OUT OF TIME before {beside.arm.name} had been asked all its pairs: NOT TOLD."); break
            took = time.time() - t1; aside = []; told, told_ = ([], []) if other_place else (None, None); o, why = put(H, *got, aside=aside, told=told); r = out.setdefault(arm, {}); name = {"its trail may speak": "with", "another lot": "far"}.get(arm, "none")
            for s in [s for s in log if "THE CHECK" in s or "picking" in s or "round " in s or "NOTHING OF" in s or f" {x} part" in s or s.strip().startswith(x)] if arm != "its trail hidden" or o is None else []:
                say("      " + s.strip())
            bent, marks_ = {}, [t for t, m in zip(W[at[x]]["t"], L[at[x]]) if m is not None]
            if both:                                        # (the same ties, and the stretches bent by them)
                if shape:
                    shape.start(x, name, arm)
                aside_ = []; o_, why_ = put(H, *got, aside=aside_, bends=bent, told=told_, shape=shape)
                if shape and shape.word == "not asked":
                    say(f"    SHAPE, {x}, {arm}: not asked: " + ("it has a place without it, as in PLAIN." if o_ else "it was refused before the first guard, as in PLAIN: there is no place to ask of."))
            if other_place:
                not_kept(H, *got[:2], told, "" if o else why, TERMS, say, ", " + arm)
                if both:
                    not_kept(H, *got[:2], told_, "" if o_ else why_, BENT_TERMS, say, f", {arm}, BENT")
            if beside:
                sh, n = H["shots"], whose(H, *got[:3], bent); d = [b - a for a, b in zip(was_, (beside.pairs, beside.read + beside.matched, *sh.spent))]; mine = [y for y in sh.given if at[x] in (y[0], y[2])]; mine = len(mine), sum(MT.stands(known[(*y, beside.key)], K) for y in mine)      # (the lost walk's own pairs: the check asks of those that stand)
                if other:
                    put_to[x] = mine
                say(f"    XFEAT, {x}, {arm}: asked of {mine[0]:,} pairs where it was said to lie and SIFT had no tie that stands; {mine[1]:,} ties of its own stand, {int((got[2]['fresh'] == 2).sum()):,} past the jury; of the {n[0]:,} ties that agree with its place {n[1]:,} are its" + (f", of the {n[2]:,} its bent path keeps {n[3]:,}" if both else "")
                    + f". With the check's it was asked of {len(sh.given):,}; {d[0]:,} of them now, the rest known. SIFT was asked {sh.past:,} pairs beyond the {SL.AT_PLACE:,} a place; an empty purse kept {sh.cut:,} from being asked.")
                # (what this one walk costs: the clock alone would say nothing for a walk asked last, whose answers those before it have had already)
                sift += d[2:]; ms = lambda t, n: 1000 * t / max(1, n); k = len({y[q:q + 2] for y in sh.given for q in (0, 2)}); a, b = len(held[1] | sh.saw), len(sh.given); each = ms(sift[1], sift[0]), ms(beside.read, beside.photos), ms(beside.matched, beside.pairs); rest = max(0., held[0] + took - held[2][1] - d[3] - d[1])  # noqa: E731
                say(f"    THE MINUTES, {x}, {arm}: {(held[0] + took) / 60:.1f} by the clock, with what the walks before it had asked already served again. By itself about {(rest + (a * each[0] + k * each[1] + b * each[2]) / 1000) / 60:.1f}: {a:,} pairs by SIFT at {each[0]:.0f} ms, by {beside.arm.name} {k:,} photos' marks at {each[1]:.0f} ms and {b:,} pairs at {each[2]:.0f} ms, all else {rest / 60:.1f} min ({int(K['jobs'])} processes; SIFT's own marks not counted).")
            if arm != "its trail hidden" and not other:
                if reach(raw[x], os.path.join(work, "plan-reach", x), aside, os.path.join(plan, x), rows):
                    along(H, got[0], got[2], raw[x], os.path.join(work, "plan-reach", x), os.path.join(plan, x), marks_, say)
                if both and reach(raw[x], os.path.join(work, "plan-reach-bent", x), aside_, os.path.join(plan, x), rows2, no2):
                    along(H, got[0], got[2], raw[x], os.path.join(work, "plan-reach-bent", x), os.path.join(plan, x), marks_, lambda t: say(t.replace("WHY, ", "WHY, BENT, ")), bent)
            if why_not and not other and arm == ways[0]:
                try:
                    r_ = no_tie(H, got[0], got[2], raw[x], os.path.join(plan, x), say); untied += [r_] if r_ else []
                except Exception as e:                      # (a measure: it does not end the bench)
                    missed.append(x); say(f"    NO TIE, {x}: NOT MEASURED: it failed ({type(e).__name__}).")
            if both:                                        # (asked before the stiff way's own lines, which may end this walk's turn)
                r2 = out2.setdefault(arm, {}); seen2 = not other or marked[x] >= PHOTOS and any(TS.numbered(H["P"])[1][p] == at[x] for p in got[1])
                if o_ is None:                              # (refused; and where the shape was to be asked and gave no answer that is NOT TOLD, so that no reader takes it for the arm's own no)
                    r2[x] = None if seen2 and not (shape and shape.word == "no answer") else False; say(f"  {x}, {arm}, BENT: REFUSED: {why_}.")
                elif other:
                    r2[x] = {}; say(f"  {x}, {arm}, BENT: PLACED, {why_}. FAILS AT ONCE: a walk of another lot was given a place.")
                else:
                    j = r2[x] = judge(raw[x], os.path.join(work, f"plan-{name}-bent", x), o_, os.path.join(plan, x), say); say(f"  {x}, {arm}, BENT: PLACED: {why_}.")
                    if j["n"] >= 5:
                        say(f"    {x}, BENT, from the control's place, {j['n']} spots: {TS.pct_(j['off'])} in (50 / 80 / 95%). Over 3 ft off where the control moved it: {100 * j['over']:.0f}% of it, {j['row']} ft in a row at most. It says {o_['worstM'] * FT:.1f} ft of itself, and is {j['true'] * FT:.1f}: " + ("holds." if j["said"] else "TOO LITTLE.") + (f" FAILS AT ONCE, over 3 ft wrong: {'; '.join(j['wrong'])}." if j["wrong"] else ""))
            if o is None:
                seen_ = marked[x] >= PHOTOS and any(TS.numbered(H["P"])[1][p] == at[x] for p in got[1]); r[x] = None if seen_ or not other else False; say(f"  {x}, {arm}: REFUSED: {why}." + ("" if not other else " RIGHTLY." if seen_ else f" NOT TOLD: it has {marked[x]} photos with marks, or nothing could be checked, so it was not looked for in earnest.")); continue
            if other:
                r[x] = {}; say(f"  {x}, {arm}: PLACED, {why}. FAILS AT ONCE: a walk of another lot was given a place."); continue
            j = r[x] = judge(raw[x], os.path.join(work, f"plan-{name}", x), o, os.path.join(plan, x), say); say(f"  {x}, {arm}: PLACED: {why}.")
            if j["n"] < 5:
                say(f"    {x}: the control has no place for what was placed of it: NOT TOLD."); continue
            say(f"    {x} FROM THE CONTROL'S PLACE, {j['n']} spots 10 ft apart ({100 * (1 - j['left'].mean()):.0f}% where the control moved it itself), nothing taken out: {TS.pct_(j['off'])} in (50 / 80 / 95%); one size of its own taken out ({100 * j['out']:+.1f}%): {TS.pct_(j['one'])}. Its size {100 * j['size']:+.1f}% from the control's. Over 3 ft off where the control moved it: {100 * j['over']:.0f}% of it, {j['row']} ft in a row at most. "
                + f"It says {o['worstM'] * FT:.1f} ft of itself, and is {j['true'] * FT:.1f}: " + ("holds." if j["said"] else "TOO LITTLE.") + (f" FAILS AT ONCE, over 3 ft wrong: {'; '.join(j['wrong'])}." if j["wrong"] else ""))
            if arm != "its trail hidden":                   # (the other two ways of giving it a size, by the same ties)
                two = [(n, put(H, *got, size=n)[0]) for n in ("theirs", "phone")]; say(f"    {x}, had its size been " + "; ".join(f"{'the standing walks' + chr(39) if n == 'theirs' else 'the phone' + chr(39) + 's own'}: {TS.pct_(judge(raw[x], os.path.join(work, 'plan-size', x), q, os.path.join(plan, x), say)['off'])} in" for n, q in two if q) + ".")
    can = {x: moved(raw[x], os.path.join(plan, x)) if at[x] in where else 0 for x in ids}

    def ending(out, rows, terms=TERMS):
        other, no = out.pop("another lot", {}), out.pop("no trail kept", {}); arms = {a: {**r, **no} for a, r in (out or {"its trail hidden": {}}).items()}      # (a walk with no trail counts in both)
        for arm, r in arms.items():
            told = {x: j for x, j in r.items() if j and j["n"] >= 5}; off, stay = (np.concatenate([np.zeros(0), *(j["off"][j["left"] == v] for j in told.values())]) for v in (False, True))
            say(f"IN ALL, {arm}: {sum(bool(j) for j in r.values())} of {len(r)} placed{f' (among them {len(no)} with no trail)' if no else ''}, {len(told)} of them with something to judge by; where the control moved them itself, {len(off)} spots, {TS.pct_(off)} in from it, {100 * float((off > TS.WRONG * IN).mean() if len(off) else 0):.0f}% over 3 ft; where it left them as the corners had them, no yardstick for inches, {len(stay)} spots, {TS.pct_(stay)}; "
                f"what is true over what they say of themselves: {', '.join(format(j['true'] / j['says'], '.1f') for j in told.values()) or 'none'}.")
        reached(rows, sum(n for n in can.values() if n >= ALONG), say, terms)
        bad = sorted({x for r in arms.values() for x, j in r.items() if j and j["wrong"]} | {x for x, v in other.items() if v is not None and v is not False}); row = max((j["row"] for r in arms.values() for j in r.values() if j and j["n"] >= 5), default=0)
        if void:
            say(f"VOID IN PART: not asked, for want of time or of walks that stand: {', '.join(void)}.")
        say(f"FAILS AT ONCE: {', '.join(bad)}." if bad else f"No walk and no stretch that can be judged is over 3 ft wrong in its middle, and none of it for {10 * IN_A_ROW} ft walked in a row (the longest: {row} ft); " + ("no walk of another lot was asked: NOT TOLD whether one would be placed." if not other else f"none of the {len(other)} of another lot was placed."))
        out = {**arms, "another lot": other}; out["rule"] = rule(arms, can, other, bars, [x for x in void if x in ids] or ["some"] * bool(only or once or beside and beside.ill()), say, *([x for x in void if x in far], put_to) if beside else ()); return out
    # (what came of each, beside the plans and in no line: a walk the control has no place for is judged by another reader, replay_read.py; docs/TWIN-TUNING.md 6.92 (4) 3)
    state = lambda r: {a: {x: "refused" if j is None else "not told" if j is False else "placed" for x, j in v.items()} for a, v in r.items()}      # noqa: E731
    json.dump(dict(v=1, new=[w for w in re.split(r"[\s,]+", os.environ.get("TUNE_NEW", "")) if w and word(w)], stands=sorted(x for x in ids if at[x] in where), stiff=state(out), bent=state(out2), void=void, **(dict(shape=[dict(walk=x, way=a, word=b) for x, a, b in shape.all]) if shape else {})), open(os.path.join(work, "said.json"), "w"))
    out = ending(out, rows)
    if shape:
        shape.end()
    if both:
        say("THE SAME WALKS BY THE SAME TIES, EACH STRETCH BENT BY THEM (the word bends):"); out["bent"] = ending(out2, rows2, BENT_TERMS)
        q = np.array(no2); say("SPOTS GIVEN NONE BECAUSE THEIR TIES ALL SAY ANOTHER PLACE, bent: " + (f"{len(q)}, truly {' / '.join(f'{v * FT:.1f}' for v in np.percentile(q, (50, 80, 95)))} ft off (50 / 80 / 95%); {(q <= TS.WRONG).sum()} of them were within {TS.WRONG * FT:.0f} ft." if len(q) else "none."))
    if why_not:
        out["notie"] = no_ties(untied, [x for x in ids if x in void or x in missed or only and x not in only], say)
        if once:
            say("(new=notie alone: each walk was looked for one way, not two, so the pass rule above is not told by this run.)")
    say(f"{sum(len(y) == 4 for y in known):,} pairs of photos compared, {(time.time() - t0) / 60:.0f} min.")
    if beside:
        say(f"XFEAT, IN ALL: {beside.pairs - beside.lost:,} pairs compared in {beside.matched / 60:.1f} min ({1000 * beside.matched / max(1, beside.pairs - beside.lost):.0f} ms a pair on {int(K['jobs'])} processes), each once, and {beside.lost:,} not, for want of marks; the marks of {beside.photos:,} photos in {beside.read / 60:.1f} min ({1000 * beside.read / max(1, beside.photos):.0f} ms a photo), {beside.bare:,} of them without marks; {beside.failed:,} askings FAILED."
            + (f" WHAT THE MATCHER CAN DO IS NOT TOLD by this run: {beside.ill()}." if beside.ill() else ""))
    if both:
        say(f"THE PASS RULE, BOTH WAYS: laid stiff, {out['rule']}; BENT by its ties, {out['bent']['rule']}.")
    return out


def beside(was, lost, dirs, say=say):
    """Two layings of the same walks, one of them with a walk that had been given no place and came by its photos: how far each walk stands in this one (its folder) from where the other (<was>/graph-<walk>.json) has it. -> {walk: (50, 95 in 100, in)}"""
    import tempfile
    out = {}
    with tempfile.TemporaryDirectory() as D:
        for d in dirs:
            x = TS.name(d); odo, X, _ = TS.moments(d); f = os.path.join(was, f"graph-{x}.json"); at = []
            for k, src in enumerate((os.path.join(d, "onref.json"), f)):
                q = os.path.join(D, x, str(k)); os.makedirs(q); os.path.exists(src) and shutil.copy(src, os.path.join(q, "onref.json")); at.append(PL.put(q, odo, X) if os.path.exists(src) else np.full((len(X), 2), np.nan))
            e = np.linalg.norm(at[0] - at[1], axis=1) * IN; k = np.isfinite(e); o = TS.load(os.path.join(d, "onref.json")) or {}; by = o.get("by"); how = "which had lost its place" if x == lost else "which stood"
            if not k.any():
                say(f"  {x}, {how}: " + ("HAS NO PLACE" if not by else "is in one of the two only") + "."); continue
            out[x] = tuple(np.percentile(e[k], (50, 95))); say(f"  {x}, {how}: {out[x][0]:.1f} in the middle and {out[x][1]:.1f} in at 95% from where the other laying has it, {100 * k.mean():.0f}% of its walking" + (f"; it stands by {by}" + ("" if by in STANDS else ", NOT LAID") if x == lost else "") + ".")
    rest = [v[0] for x, v in out.items() if x != lost]; say(f"BESIDE THE SAME LAYING WITH ITS CORNERS: the lost walk is {'laid' if lost in out and (TS.load(os.path.join(next(d for d in dirs if TS.name(d) == lost), 'onref.json')) or {}).get('by') == STANDS[1] else 'NOT LAID'}; the others' middles moved {max(rest, default=0):.1f} in at most."); return out


# ---------------------------------------------------------------- the self-test

def selftest():
    """Made-up yards, marks and trails (trail_start.py _yard, second_look.py _shots): the real picking, matching, bars and files. The map is 4% larger than the phones' metres, as corners made one real lot.
    THE TERMS of what it says of itself are proved here whole (WORD 1, REACH 30, as they were made): WORD is a number measured on real walks, and these yards' paths wander more than the lot it was measured on: at the word that is live the first walk here says 1.6 ft and is 2.1 (2026-12-26). Said, not hidden: see "live" below"""
    import hashlib
    import tempfile
    global WORD, REACH, put
    in_use = WORD, REACH; WORD, REACH = 1., 30.
    t0 = time.time(); sec = lambda: f"{time.time() - t0:.0f} s"; size = 1.04; quiet = lambda s: None  # noqa: E731
    real, bent = put, []

    def both(*a, **k):                                      # (what the word bends would have made of the same look, kept beside; what is given is as without it)
        bent.append(real(*a, **dict(k, aside=None, told=None, bends=True))[0]); return real(*a, **k)
    words = {k: os.environ.pop(k, None) for k in ("TUNE_NEW", "TUNE_OLD")}; put = both
    with tempfile.TemporaryDirectory() as D:
        Y = TS._yard(D); P, six = Y.T, Y.six; w = lambda *i: [(f"{D}/raw-{six[k]}", f"{D}/raw-{six[k]}", "-") for k in i]; os.makedirs(f"{D}/map")  # noqa: E731
        for x in six:                                       # (where each truly was, on a map 4% too large)
            o = TS.load(f"{D}/plan-was/{x}/onref.json"); [a["M"].update(tx=a["M"]["tx"] * size, ty=a["M"]["ty"] * size, s=size) for a in o["windows"]]; os.makedirs(f"{D}/map/{x}"); json.dump(o, open(f"{D}/map/{x}/onref.json", "w"))
        here = lambda x: os.path.join(D, f"raw-{x}", "onref.json")  # noqa: E731
        def lay(*i):                                        # noqa: E306
            [os.path.exists(here(x)) and os.remove(here(x)) for x in six]; [shutil.copy(f"{D}/map/{six[k]}/onref.json", here(six[k])) for k in i]
        every = lambda: {f: hashlib.sha256(open(f, "rb").read()).hexdigest() for d in Y.raw for f in sorted(os.path.join(d, n) for n in os.listdir(d))}  # noqa: E731
        off = lambda x, o, n: judge(f"{D}/raw-{x}", f"{D}/said-{n}-{x}", o, f"{D}/map/{x}", quiet)  # noqa: E731
        # 1. FOUR STAND. One is lost whose corners (still in its folder) are marked 10 ft wrong; one has no trail and its phone's metres are 4% long, so that ITS size on this map is 8%
        sh = SL._shots(Y); lay(0, 1, 2, 5); L = TS.load(f"{D}/raw-5/live.json"); json.dump(dict(L, geoTrail=[]), open(f"{D}/raw-5/live.json", "w")); Q, W, M = list(P), list(sh.W), list(sh.L)
        Q[4] = {**P[4], "cs": P[4]["cs"] / size, "C": P[4]["C"] / size}; W[4] = {**W[4], "C": W[4]["C"] / size}; M[4] = [None if m is None else (m[0], m[1], m[2] / size, m[3]) for m in M[4]]; was = every(); said = []
        out = place(f"{D}/work", w(0, 1, 2, 5), w(3, 4), say=said.append, seen=(Q, W, M)); now = every(); a, b = out["4"], out["5"]; assert a and b, said
        assert {f for f in now if now[f] != was.get(f)} == {here("4"), here("5")} and set(was) <= set(now), "nothing of the walks that stand is touched"
        for x, o in out.items():
            assert TS.load(here(x)) == o and o["by"] == BY and o["n"] == 0 and o["worstM"] >= FLOOR and o["fallback"] is None and o["closing"] is None and all(v.get("none") or (v["sd"] > 0 and "up" not in v and "t" in v) for v in o["windows"]) and stands(f"{D}/raw-{x}") is None and TS.WG.onref(f"{D}/raw-{x}")["by"] not in STANDS
        d = f"{D}/laid-4"; os.makedirs(d); json.dump(dict(a, by=STANDS[1]), open(f"{d}/onref.json", "w")); assert stands(d), "once it is laid others may be laid on it"
        ja = off("4", a, 1); assert not ja["wrong"] and ja["said"] and a["photos"]["sizeHow"] == "theirs" and abs(ja["size"]) < .003 and np.percentile(ja["off"], 80) < 24, (ja, said)
        ba = bent[0]; assert ba["photos"].pop("bends") and "bends" not in a["photos"] and ba["windows"] != a["windows"] and len({v["M"]["s"] for v in ba["windows"]}) == 1; jc = off("4", ba, 7); assert not jc["wrong"] and jc["said"] and np.percentile(jc["off"], 80) < np.percentile(ja["off"], 80), (jc, ja)
        assert all(abs(v["M"]["s"] - a["windows"][0]["M"]["s"]) < 1e-6 for v in a["windows"]), "the pictures would be cast by another size than the points (twin-onref.mjs moveOnto)"
        H, got, V, T, back = looked(D, Y, sh, P); phone = off("4", put(H, got, V, T, back, size="phone")[0], 2); assert np.percentile(phone["off"], 80) > np.percentile(ja["off"], 80), "the phone's own size is the worse one here"
        # (WHY A SPOT IS WRONG, along: put where it is right, near no spot is over 3 ft and its ties agree; put 6.6 ft beside it, the ties there say another place, of one mind, and moved as they say it is right again)
        for by in (0., 2.):
            aside, told = [], []; put(H, got, V, T, back, aside=aside); aside = [dict(v, M=dict(v["M"], tx=v["M"]["tx"] + by * H["size"])) for v in aside]; d = f"{D}/why-{by:.0f}"; assert reach(f"{D}/raw-4", d, aside, f"{D}/map/4", []); z = np.array(along(H, {p: (m[0], m[1] + by, *m[2:]) for p, m in got.items()}, T, f"{D}/raw-4", d, f"{D}/map/4", [t for t, m in zip(sh.W[3]["t"], sh.L[3]) if m is not None], told.append))
            wrong = z[:, 0] > TS.WRONG; assert len(z) > 20 and told and (by or wrong.mean() < .2 and (z[:, 1] > 0).mean() > .5) and (not by or wrong.mean() > .8 and np.median(z[z[:, 2] > 1, 4]) < .6 and (z[:, 1] > 0).mean() < .3), told
        saw = told[0].strip(); b_, aside, told = {}, [], []; real(H, got, V, T, back, aside=aside, bends=b_); d = f"{D}/why-bent"; z = reach(f"{D}/raw-4", d, aside, f"{D}/map/4", []) and np.array(along(H, got, T, f"{D}/raw-4", d, f"{D}/map/4", [], told.append, b_)); assert len(b_) == len(got) and len(z) > 20 and (z[:, 0] > TS.WRONG).mean() < .1 and (z[:, 1] > 0).mean() > .5, told      # (and asked of the bent path)
        # (and where no file of theirs says how sure it is, each walk that stands is owed UNSAID once, however long it speaks: the bent path says more of itself, or is given no place, and is no farther off)
        sure_ = []
        for z_ in (0, 1):
            wh = {}
            for x, d_ in H["where"].items():
                o = TS.load(f"{d_}/onref.json"); [v.pop("sd", None) if z_ else v.update(sd=.05) for v in o["windows"]]; wh[x] = f"{D}/sd-{z_}-{x}"; os.makedirs(wh[x]); json.dump(o, open(f"{wh[x]}/onref.json", "w"))
            got_ = {}; H_ = dict(H, where=wh); real(H_, got, V, T, back, bends=got_); q = next(iter(H["at"])); m_, ok_ = unsure(H_, int(q), np.array([60., 200.])); assert ok_.all() == (not z_) and np.allclose(m_, (UNSAID if z_ else .05) / H["size"]); sure_.append(got_)
        for p, x in sure_[1].items():
            assert len(np.unique(x.T["owe"][x.T["who"] != 3])) == len(np.unique(x.T["who"][x.T["who"] != 3])) and np.median(x.radius(x.tn)) > np.median(sure_[0][p].radius(x.tn)) + .1, (p, np.median(x.radius(x.tn)))
        WORD, REACH = in_use; now_ = off("4", put(H, got, V, T, back)[0], 6); WORD, REACH = 1., 30.; assert not now_["wrong"] and now_["share"] >= ja["share"], now_      # live: placed no worse than 3 ft wrong at the word in use
        # (ONE THAT STANDS HOLDS ALL OF WHAT SPEAKS FOR IT, and does not come back when it is asked by name: refused, though a place stands that the others bear out as well; and one that comes back carries it)
        proved, walk = SL.proved, TS.numbered(H["P"])[1]; most = max({x for p in got for x in V[p]["by"]}, key=lambda x: sum(V[p]["by"].get(x, 0) for p in got)); V2 = {p: dict(V[p], by={most: V[p]["n"]}) for p in V}; T2 = TS.some(T, np.array([walk[int(u)] == most or walk[int(v)] == most for u, v in zip(T["pa"], T["pb"])]))
        try:
            SL.proved = lambda *a: (True, set()); r = [len(borne(H, got, V2, t, set(), quiet)[0]) for t in (T2, T)]; SL.proved = lambda *a: (True, {a[7][0]}); r += [len(borne(H, got, V2, T2, set(), quiet)[0])]; SL.proved = lambda *a: (False, set()); r += [len(borne(H, got, V2, T, set(), quiet)[0])]
        finally:
            SL.proved = proved
        assert r == [0, len(got), len(got), 0], r; _notie_selftest(D, H)
        k = b["windows"][0]["M"]["s"]; assert b["photos"]["sizeHow"].startswith("its own") and abs(k / size ** 2 - 1) < .012, (k, said)
        o = json.loads(json.dumps(b)); [v["M"].update(s=v["M"]["s"] / size) for v in o["windows"]]; jb = off("5", o, 1); assert not jb["wrong"] and jb["said"], (jb, said)      # (read by the judge in the path as it was before its metres were made long)
        json.dump(dict(L, geoTrail=L["geoTrail"]), open(f"{D}/raw-5/live.json", "w")); lay(0, 1, 2, 5); TS.blind(f"{D}/raw-4"); again = place(f"{D}/work", w(0, 1, 2, 5), w(3), say=quiet, seen=(P, sh.W, sh.L))["4"]; assert again == a, "its corners were read"
        bad = json.loads(json.dumps(a)); [v["M"].update(tx=v["M"]["tx"] + 1.5) for v in bad["windows"]]; j = off("4", bad, 3); assert j["wrong"] and not j["said"]
        try:
            write(f"{D}/raw-1", a); raise AssertionError("a walk with a place was written over")
        except RuntimeError:
            pass
        _rule_selftest(D, Y); os.makedirs(f"{D}/beside"); [shutil.copy(f"{D}/map/{x}/onref.json", f"{D}/beside/graph-{x}.json") for x in six]; m = beside(f"{D}/beside", "4", [f"{D}/raw-{x}" for x in six if x != "5"], quiet); assert m["1"] == (0., 0.) and 0 < m["4"][0] < 24 and "6" in m, m
        few = []; assert place(f"{D}/work", w(0, 1), w(3), say=few.append, seen=(P, sh.W, sh.L)) == {} and "could be checked" in few[-1]
        print(f"  1. a lost walk whose corners are 10 ft wrong: placed, {TS.pct_(ja['off'])} in off, not reading them (bent by its ties: {TS.pct_(jc['off'])}); with the phone's own size {TS.pct_(phone['off'])}; at the word in use {100 * now_['share']:.0f}% placed, {TS.pct_(now_['off'])}, says {now_['says'] * FT:.1f} ft and is {now_['true'] * FT:.1f}; one with no trail and 4% long in itself: its size found to {100 * abs(k / size ** 2 - 1):.1f}%, {TS.pct_(jb['off'])} in off; nothing that stands touched, to the byte; a place 5 ft wrong is caught; two that stand: nothing done; {sec()}", flush=True)
        # 2. THREE STAND. One lost walk has photos of its first half alone; one was taken on ANOTHER LOT where one thing 39 ft through is like one here, 40 ft along; one on another lot altogether
        [TS.blind(d) for d in Y.raw]; lay(0, 1, 2); sh = SL._shots(Y, 1, lot={4: (12.2, 12.), 5: (0., 0.)}); M = list(sh.L); M[3] = [m if t < 130 else None for m, t in zip(M[3], sh.W[3]["t"])]; said = []; bent.clear(); out = place(f"{D}/work", w(0, 1, 2), w(3, 4, 5), say=said.append, seen=(P, sh.W, M)); o = out["4"]; assert len(bent) == 3 and bent[1] is None and bent[2] is None and (not bent[0] or not off("4", bent[0], 9)["wrong"]), "bent, another lot is refused as ever"
        assert out["5"] is None and out["6"] is None and not os.path.exists(here("5")) and not os.path.exists(here("6")), said
        if o:
            j = off("4", o, 4); c = [v["c"] for v in o["windows"] if not v.get("none")]; assert not j["wrong"] and j["said"] and j["share"] < .9 and max(c) < np.interp(130, P[3]["t"], P[3]["odo"]) + REACH + 1 and o["windows"][-1]["none"], (j, said)
        print(f"  2. photos of its first half alone: {'placed for ' + format(100 * j['share'], '.0f') + '% of its walking and said to have no place for the rest, ' + TS.pct_(j['off']) + ' in off' if o else 'refused'}; a walk of another lot with one thing like one here, and one of another lot altogether: refused; {sec()}", flush=True)
        # 3. THE BENCH ITSELF, the last two among it as another lot's
        print("  1b. put 6.6 ft beside its place: " + saw[:600])
        said = []; put = real; os.environ["TUNE_NEW"] = "bends,notie"; r = later(f"{D}/map", f"{D}/later", w(0, 1, 2, 3), w(4, 5), say=said.append, seen=(P, sh.W, sh.L), trail_too=False); os.environ["TUNE_NEW"] = ""; put = both
        why = [s for s in said if "NO TIE" in s]; assert len(why) == 10 and "NO TIE, THE LOT (4 walks" in why[-2] and "COULD MEND" in why[-1] and r["notie"] in ("THE ASKING", "ALONE", "THE MATCHER", "MIXED") and not any("NOT MEASURED" in s for s in why), why; said = [s for s in said if "NO TIE" not in s]
        q = r["bent"]; assert list(q["another lot"].values()) == [None, None] and [bool(v) for v in q["its trail hidden"].values()] == [bool(v) for v in r["its trail hidden"].values()] and q["rule"] in ("NOT TOLD", "FAILS", "STAYS OFF") and sum("THE PASS RULE ON THIS LOT" in s for s in said) == 2, said      # (both ways in one run, each with its rule)
        i = next(n for n, s in enumerate(said) if s.startswith("THE SAME WALKS")); bends_ = next(s for s in said[i:] if s.startswith("IN ALL, its trail hidden"))[25:]; assert said[-1].startswith("THE PASS RULE, BOTH WAYS") and any(s.startswith("SPOTS GIVEN NONE") for s in said[i:]), said; said = [s for s in said[:i] + said[-2:-1] if "BENT" not in s]
        assert all(v is None for v in r["another lot"].values()) and len(r["its trail hidden"]) == 4 and not any("AT ONCE" in s for s in said) and r["rule"] in ("NOT TOLD", "FAILS", "STAYS OFF") and sum("RIGHTLY" in s for s in said) == 2 and sum(j is not None for j in r["its trail hidden"].values()) > 1, said
        assert not any(k in " ".join(said) for k in ("theta", "tx", "lng"))
        print("  3b. " + " ".join(why[-2:])); print(f"  3. each of four left out in turn: {next(s for s in said if s.startswith('IN ALL, its trail hidden'))[25:]} BENT by the same ties: {bends_} {sec()}", flush=True)
        # 4. IT SHARES MARKS WITH ONE WALK THAT STANDS AND NO OTHER: placed rightly, that one having been found again, or refused; and that one 5 ft wrong: never placed by it
        sh = SL._shots(Y, 2, season={0: (0,), 1: (0,), 2: (0,), 3: (0,), 4: (0, 1), 5: (1,)}); got = []
        for wrong in (0., 1.6):
            lay(0, 1, 2, 3, 4); o = TS.load(here("5")); [v["M"].update(tx=v["M"]["tx"] + wrong) for v in o["windows"]]; json.dump(o, open(here("5"), "w")); said = []; got.append(place(f"{D}/work", w(0, 1, 2, 3, 4), w(5), say=said.append, seen=(P, sh.W, sh.L))["6"])
        assert bent[-1] is None, "bent, it would have followed the one that stands wrong"
        j = off("6", got[0], 5) if got[0] else None; assert got[1] is None and (not j or (not j["wrong"] and j["said"] and got[0]["photos"]["walks"] == 1)), (j, said)
        print(f"  4. tied to one walk that stands alone: {'placed, ' + TS.pct_(j['off']) + ' in off' if j else 'refused'}; with that one 5 ft wrong: refused; {sec()}", flush=True)
    # 5. PATHS THAT BEND 2.5 TIMES AS MUCH (the word bends): by the same ties the bent way is nearer and has a place for no less; without the word, or turned back, the file is the stiff one to the byte
    with tempfile.TemporaryDirectory() as D:
        Y = TS._yard(D, 2.5); six = Y.six; w = lambda *i: [(f"{D}/raw-{six[k]}", f"{D}/raw-{six[k]}", "-") for k in i]; sh = SL._shots(Y); [shutil.copy(f"{D}/plan-was/{six[k]}/onref.json", f"{D}/raw-{six[k]}/onref.json") for k in (0, 1, 2, 5)]; files = []; bent.clear(); looks = []      # noqa: E731
        put = lambda *a, **k: (looks.append(a), both(*a, **k))[1]; one = place(f"{D}/work", w(0, 1, 2, 5), w(3, 4), say=quiet, seen=(Y.T, sh.W, sh.L)); put = both  # noqa: E731
        for new, old in (("", ""), ("photoplace, bends", "bends"), ("bends2", ""), ("photoplace,bends", "")):
            os.environ.update(TUNE_NEW=new, TUNE_OLD=old); files.append([json.dumps(real(*a, bends=word("bends"))[0]) for a in looks])
        assert files[0] == files[1] == files[2] == [json.dumps(one[x]) for x in ("4", "5")] and files[3] == [json.dumps(o) for o in bent] != files[0]
        J = [[judge(f"{D}/raw-{x}", f"{D}/said", o, f"{D}/plan-was/{x}", quiet) if o else None for x, o in zip(("4", "5"), f)] for f in ([one["4"], one["5"]], bent)]; f = lambda R: " and ".join(f"{100 * j['share']:.0f}% placed, {TS.pct_(j['off'])} in off, says {j['says'] * FT:.1f} ft and is {j['true'] * FT:.1f}" if j else "refused" for j in R)  # noqa: E731
        print(f"  5. two walks that bend 2.5 times as much: stiff {f(J[0])}; bent {f(J[1])}; {sec()}", flush=True)
        assert all(b and not b["wrong"] and b["said"] and (not a or np.percentile(b["off"], 80) < np.percentile(a["off"], 80) and b["share"] >= a["share"]) for a, b in zip(*J)), J
        # 6. WHAT THE VOTE PUT DOWN AND THE MAP DOES NOT GET (not_kept, the word trueother): asked for, it changes no file; it says all that has no place, by which step, and how long; and what is kept whole has no line
        for bend, terms in ((False, TERMS), (True, BENT_TERMS)):
            for a in looks:
                told, s = [], []; plain, why = real(*a, bends=bend); o = real(*a, bends=bend, told=told)[0]; assert json.dumps(o) == json.dumps(plain); H_, got_, V_ = a[:3]; r = not_kept(H_, got_, V_, told, "" if o else why, terms, s.append); n = len(told)
                assert n and len(s) == len(r) == len({x[0] for x in told if x[2]}) and all(0 < y <= x + 1e-6 for _, x, y in r), (s, r); assert plain is None or sum(bool(x[2]) for x in told) == sum(bool(v.get("none")) for v in plain["windows"]), (s, n)
        H_, got_, V_ = looks[0][:3]; p = next(p for p in got_ if TS.numbered(H_["P"])[1][p] == H_["lost"]); s = []; r = not_kept(H_, {q: m for q, m in got_.items() if q != p}, {**V_, p: dict(V_[p], why="a bar")}, [], "nothing", TERMS, s.append); assert "REFUSED WHOLE by a bar after the vote: a bar." in s[0] and r[0][1] == r[0][2] > 100, s
        kept, WORD = WORD, 9.; told, s = [], []; o, why = real(*looks[0], told=told); r = not_kept(H_, got_, V_, told, why, TERMS, s.append); WORD = kept; assert o is None and "ALL of it has no place" in s[0] and "it may be over 3 ft out" in s[0] and "And the walk was refused" in s[0] and r[0][1] == r[0][2], s
        # (what only the word let through: the stiff way leaves it out and says so, the bent way takes it as any other)
        for a in looks:
            H_, got_, V_ = a[:3]; free = {q: dict(v, freed=True) if q in got_ else v for q, v in V_.items()}; b, told, r = (H_, got_, free, *a[3:]), [], []; o, why = real(*b, told=told); assert (o, told) == (None, []) and (why == FREED or not got_); not_kept(H_, got_, free, told, why, TERMS, r.append); assert len(r) == len(got_) and all(FREED in x for x in r), r
            assert json.dumps(real(*b, bends=True)[0]) == json.dumps(real(*a, bends=True)[0])
        print(f"  6. put down and not kept, said and no file changed by the saying: {s[0].strip()[:330]}.. ; {sec()}", flush=True)
    put = real; [os.environ.pop(k, None) if v is None else os.environ.update({k: v}) for k, v in words.items()]
    WORD, REACH = in_use; print("photo_place: ok"); return 0


def looked(D, Y, sh, P):
    """(the self-test: the fourth walk looked for once more) -> the walks as they are held, and what ask() says"""
    S = trails(P, f"{D}/work-two"); H = hold(P, sh.W, sh.L, S, {i: f"{D}/map/{Y.six[i]}" for i in (0, 1, 2, 5)}, 3, dict(PT.KNOBS), {}, lambda s: None); return (H, *ask(H, say=lambda s: None))


def _rule_selftest(D, Y):
    """WHAT THE FIRST FORM OF THE RULE LET BY (2026-12-26, by one who tried to fool it), each on five walks put down by hand: it may pass none of them, and passes what is right"""
    ids = [x for x in Y.six if x != "2"]; quiet = lambda s: None; far = dict(a=None, b=None, c=None); bars = dict(half=8., most=15., each=15.)      # noqa: E731
    def lot(off, left=(), says=.5, none=1.):                # noqa: E306
        """off: {walk: ft out at a share of its way}, the rest 5 in; left: those the control left as the corners had them; none: from this share of the way on it has no place"""
        r, can = {}, {}
        for x in ids:
            o = TS.load(f"{D}/plan-was/{x}/onref.json"); was, n, raw = f"{D}/rule/was/{x}", len(o["windows"]), f"{D}/raw-{x}"; os.makedirs(was, exist_ok=True); json.dump(dict(o, windows=[{k: v for k, v in w.items() if k != "sd" or x not in left} for w in o["windows"]]), open(f"{was}/onref.json", "w"))
            for i, w in enumerate(o["windows"]):
                w["M"]["tx"] += off.get(x, lambda f: 5 / 12)(i / n) / FT; w.update(dict(none=True) if i / n > none else {})
            o.update(by=BY, worstM=says); r[x] = judge(raw, f"{D}/rule/said/{x}", o, was, quiet); can[x] = moved(raw, was)
        return dict(one=r), can
    say_ = lambda a, f=far, **k: rule(*lot(**a), f, bars, say=quiet, **k); one = lambda ft, to=2.: {ids[3]: lambda f: ft if f < to else 5 / 12}      # noqa: E731
    got = [say_(dict(off={})), say_(dict(off=one(34 / 12))), say_(dict(off=one(40., .4))), say_(dict(off={}, none=.21)), say_(dict(off={x: lambda f: 7.5 for x in ids[2:]}, left=ids[2:], says=2.5)), say_(dict(off={}, says=.05)), say_(dict(off={}), {}), say_(dict(off={}), dict(far, d={})), say_(dict(off={}), dict(a=False, b=False, c=None)), say_(dict(off={}), void=["9"]), say_(dict(off={x: lambda f: 3. for x in ids[3:]}, left=ids[3:]))]
    assert got == ["PASSES", "FAILS", "FAILS", "STAYS OFF", "NOT TOLD", "FAILS", "NOT TOLD", "FAILS", "NOT TOLD", "NOT TOLD", "PASSES"], got      # (the last: 3 ft from where the corners had it, where the control left it, is bar a's and not bar 4's: 2026-12-27)


def _notie_selftest(D, H):
    """WHY A SPOT HAS NO TIE, on a walk of whose every spell the reason is made: 50 s of it where no walk that stands took a photo (ALONE); 50 s whose photos lost all marks in common with theirs (asked, NO MATCH, and no tie however much is asked); the rest tied well enough, were it asked: but at its place, by the look's own near(), 40 pairs are asked and no more (NOT ASKED, and then tied)"""
    import copy
    i, x = H["lost"], H["P"][H["lost"]]; shots = copy.copy(H["shots"]); H = dict(H, shots=shots); w, was, raw = shots.raw[i], f"{D}/map/{x['id']}", x["dir"]; p = int(TS.numbered(H["P"])[0][i]); r = np.random.default_rng(7); see = lambda C, R: C[:, :2] + 3 * R[:, :2, 2]; A, B = (60., 110.), (180., 230.); inn = lambda t, s, by=0.: (t >= s[0] + by) & (t <= s[1] - by)  # noqa: E731
    C, R = lie(w, *placed(was, np.interp(w["t"], x["t"], x["odo"])), H["size"]); me = see(C, R); L = [list(m) for m in shots.L]; shots.known = {}; shots.L = L
    for b in H["where"]:                                    # (a little more than the 15 ft within which two photos are compared, and under twice that)
        for j in np.flatnonzero(np.linalg.norm(see(shots.W[b]["C"], shots.W[b]["R"])[:, None] - me[inn(w["t"], A)], axis=2).min(1) < 5):
            L[b][j] = None
    for j in np.flatnonzero(inn(w["t"], B)):
        L[i][j] = (L[i][j][0], np.clip(r.gamma(.5, 40, L[i][j][1].shape), 0, 255).astype(np.uint8), *L[i][j][2:])
    m = placed(was, x["odo"])[0]; q, d, _ = WG.rigid(x["cs"], (spin(x["cs"], m[:, 0]) * m[:, 3:4] + m[:, 1:3]) / H["size"], rounds=1); M = (float(q), *map(float, d), 1.); said, got = [], []

    def ask_(place):                                        # noqa: E306  (and the look's state is as it was, to the pair)
        T = SL._join(H["T1"], TS.ties_of([shots.ties()], H["P"])); was_ = (shots.Z, shots.done, shots.left, shots.saw, shots.check); held = {k: v.copy() for k, v in shots.Z.items()}, set(shots.done), set(shots.saw); g = no_tie(H, place, T, raw, was, said.append)
        assert all(u is v for u, v in zip(was_, (shots.Z, shots.done, shots.left, shots.saw, shots.check))) and (shots.done, shots.saw) == held[1:] and all(np.array_equal(v, shots.Z[k], equal_nan=True) for k, v in held[0].items()), "the look is not as it was"; got.append(g); return g
    shots.new(); shots.left, shots.saw, all_ = SL.MOST, set(), SL.AT_PLACE
    try:
        SL.AT_PLACE = 40; n = shots.near(p, M, H["at"])
    finally:
        SL.AT_PLACE = all_
    a = ask_({p: M}); g, t = a["spots"], a["at"]; a_, b_ = inn(t, A, NEAR_S), inn(t, B, NEAR_S); rest = ~(inn(t, A, -NEAR_S) | inn(t, B, -NEAR_S)); assert n == 40 and a_.sum() > 1 and b_.sum() > 1 and rest.sum() > 20 and shots.left == SL.MOST - 40, (a_.sum(), b_.sum(), rest.sum())
    def any_(m, turn):                                      # noqa: E306  (every photo against every other, the bars asked plainly)
        ok = np.zeros(len(w["t"]), bool)
        for b in H["where"]:
            k = [j for j, y in enumerate(L[b]) if y is not None]; y = shots.W[b]; ok |= ((np.linalg.norm(me[:, None] - see(y["C"], y["R"])[k], axis=2) < m) & (R[:, :, 2] @ y["R"][k][:, :, 2].T > math.cos(math.radians(turn)))).any(1)
        return ((np.abs(w["t"] - t[:, None]) < NEAR_S) & ok).any(1)
    assert np.array_equal(g["alone"], g["none"] & ~any_(4.5, 55)) and np.array_equal(g["still"], g["none"] & ~any_(9., 75)) and g["alone"][a_].all() and not g["still"].any() and not g["would"][g["alone"]].any(), said
    assert g["less"][b_].all() and not g["would"][b_].any() and (g["less"] | g["alone"] | ~g["none"])[rest].all() and g["would"][rest & g["less"]].mean() > .5 and a["before"] < a["after"] == a["placed"] and a["mend"] == a["would"] and not a["had"] and not a["bare"], said
    u = ask_({}); assert u["bare"] == u["would"] > 0 and not u["mend"] and u["placed"] == u["before"] < u["after"], said      # (the same look, but no place found: that cure asks none of them)
    shots.compare([(i, *v) for v in partners(H, was)], 1, 1e9); c = ask_({p: M}); g = c["spots"]; assert g["alone"][a_].all() and g["not_"][b_].all() and not c["less"] and not c["thrown"] and not c["would"] and c["before"] == c["after"] == a["after"] and no_ties([c], say=said.append), said
    assert ask_({})["not_"] == c["not_"], "with no place the control's is asked"
    e = ask_({p: (M[0], M[1] + 2., *M[2:])}); assert e["would"] == e["had"] and not e["mend"] and e["before"] == e["after"] == e["placed"], said      # (all its pairs asked: what "would be tied" was tied already, by the control's place)
    assert e["thrown"] > .5 * rest.sum() and e["would"] >= e["thrown"] and e["spots"]["not_"][b_].all(), said      # (put 6.6 ft aside: its ties were made, and thrown out)
    row = lambda **k: dict(dict.fromkeys(("alone", "still", "less", "not_", "thrown", "would", "had", "bare", "mend", "before", "placed"), 0), n=20, none=10, after=11, **k); words = [no_ties([row(**k), row(**k)], say=said.append) for k in (dict(less=5, alone=5, would=5), dict(alone=5, less=5, would=4), dict(not_=6, thrown=4, would=4), dict(alone=4, less=2, not_=4, would=2))] + [no_ties([], say=said.append)]      # noqa: E731
    assert words == ["THE ASKING", "ALONE", "THE MATCHER", "MIXED", None] and "would NOT bring" in said[-3] and [" 0% of the untied, UNDER HALF" in said[k] for k in (-8, -6, -4, -2)] == [True, False, False, False], words
    print(f"  1c. why a spot has no tie, made so: of {a['n']} spots {a['none']} untied, {a['alone']} ALONE, {a['less']} NOT ASKED of which {int((a['spots']['would'] & a['spots']['less']).sum())} would be tied; all asked, {c['alone']} ALONE and {c['not_']} NO MATCH; put 6.6 ft aside, {e['thrown']} THROWN OUT; the look left as it was", flush=True)


def _xfeat_selftest():
    """THE WORD xfeat (docs/TWIN-TUNING.md 6.79), with a stand-in for the matcher and without torch: four walks of a lot and two of another, one of which shares a thing 39 ft through with it. For 140 s of one lost walk what SIFT sees of its photos is spoiled; the stand-in sees them as they are. So the walk must gain just there what SIFT cannot give, by pairs SIFT made
    nothing of, each put to the stand-in once in the whole run; the walks of the other lot stay refused; turned back, not a line or a file is another; out of time, nothing is told"""
    import hashlib
    import tempfile
    import match_trial as MT
    t0 = time.time(); K = dict(PT.KNOBS); words = {k: os.environ.pop(k, None) for k in ("TUNE_NEW", "TUNE_OLD")}; real = globals()["ask"], MT.Beside.ask, SL.Photos.blind, SL.AT_PLACE, MT.Beside.__init__; put_to, seen_, blind_ = [], [], {}

    def spy(H, *a):                                         # (each look as it ends: a pair has one tie; the other matcher's are of pairs SIFT was asked and has no tie of that stands)
        g = real[0](H, *a); s = H["shots"]; key = {(w, t): i for w, x in enumerate(s.raw) for i, t in enumerate(x["t"].tolist())}; Z = s.Z or {k: np.zeros(0) for k in ("wa", "ta", "wb", "tb", "fresh")}; pairs = [(int(a), key[int(a), t], int(b), key[int(b), u]) for a, t, b, u in zip(Z["wa"], Z["ta"].tolist(), Z["wb"], Z["tb"].tolist())]
        mine = {y[:4] for y in s.done if len(y) == 5}; assert len(set(pairs)) == len(pairs) and mine <= s.done and not any(MT.stands(s.known[y], K) for y in mine) and {y for y, f in zip(pairs, Z["fresh"]) if f == 2} == {y for y in mine if MT.stands(s.known[(*y, "xfeat")], K)}, "a pair has two ties, or the other matcher was asked where SIFT had one"
        seen_.append(dict(asked=len(mine), stand=int((Z["fresh"] == 2).sum()), again=len(mine & blind_.get(id(s), set())), past=s.past, cut=s.cut, given=len(s.given))); return g

    def asked(s, todo):
        put_to.extend(todo); return real[1](s, todo)

    def blind(s, *a):
        n = real[2](s, *a); blind_.setdefault(id(s), set()).update(y for y in s.done if len(y) == 4); return n
    try:
        with tempfile.TemporaryDirectory() as D:
            Y = TS._yard(D); six = Y.six; sh = SL._shots(Y, 1, lot={4: (12.2, 12.), 5: (0., 0.)}); W = [{**w, "jobs": [(a, i) for i in range(len(w["t"]))]} for a, w in enumerate(sh.W)]; true = sh.L; L = [list(m) for m in true]; r = np.random.default_rng(5); A, B = 90., 230.
            for i in np.flatnonzero((W[3]["t"] >= A) & (W[3]["t"] <= B)):
                L[3][i] = (L[3][i][0], np.clip(r.gamma(.5, 40, L[3][i][1].shape), 0, 255).astype(np.uint8), *L[3][i][2:])
            stand = MT._Stand("xfeat", lambda a, i: true[a][i], K["ratio"]); w = lambda *i: [(f"{D}/raw-{six[k]}", f"{D}/raw-{six[k]}", "-") for k in i]  # noqa: E731
            def run(name, new, old="", **k):                # noqa: E306
                os.environ.update(TUNE_NEW=new, TUNE_OLD=old); said = []; d = f"{D}/go-{name}"; g = later(f"{D}/plan-was", d, w(0, 1, 2, 3), w(4, 5), say=said.append, seen=(Y.T, W, L), other_matcher=stand, **k)
                return g, said, {os.path.relpath(os.path.join(q, f), d): hashlib.sha256(open(os.path.join(q, f), "rb").read()).hexdigest() for q, _, F in os.walk(d) for f in F if "trails" not in q}
            globals()["ask"], MT.Beside.ask, SL.Photos.blind, SL.AT_PLACE = spy, asked, blind, 400; one = dict(only=[six[3]], trail_too=False)      # (400: so that these small yards show what a place asks beyond it)
            two = dict(one, only=[six[0], six[3]]); off, back = run("off", "bends", **two), run("back", "bends,xfeat", "xfeat", **two); clean = lambda s: [re.sub(r"\d+(\.\d+)? (s|min)\b", "", x) for x in s]  # noqa: E731
            assert clean(off[1]) == clean(back[1]) and off[2] == back[2] and off[2] and not put_to and not any("XFEAT" in s for s in off[1]) and not any(s["past"] or s["asked"] for s in seen_), "without the word something is another"
            seen_.clear(); blind_.clear(); on = run("on", "bends,xfeat", only=[six[k] for k in (0, 3, 4, 5)]); lines = [s for s in on[1] if s.startswith("    XFEAT, ")]; text = "\n".join(on[1])
            assert len(put_to) == len(set(put_to)) > 500 and sum(s["given"] for s in seen_) > 1.3 * len(put_to), "a pair was put to it twice, or no answer served again"
            minutes = [s for s in on[1] if s.startswith("    THE MINUTES, ")]; assert len(minutes) == len(lines) == len(seen_) and sum("     Of these 2 walks" in s for s in on[1]) == 2 and sum(s["stand"] for s in seen_) > 50 and sum(s["again"] for s in seen_) > 0 and sum(s["past"] for s in seen_) > 0 and "XFEAT, IN ALL" in on[1][-2] and all(len(s) <= 880 for s in on[1]) and not any(k in text for k in ("theta", "tx", "lng", D)), (seen_, text)
            assert list(on[0]["another lot"].values()) == [None, None] == list(on[0]["bent"]["another lot"].values()) and "match" not in PT.NOW, text
            J = [[(g[0]["bent"] if q else g[0])["its trail hidden"][six[3]] for g in (off, on)] for q in (False, True)]; f = lambda j: "refused" if not j else f"{100 * j['share']:.0f}% placed, {TS.pct_(j['off'])} in off"  # noqa: E731
            assert all(b and not b["wrong"] and b["said"] and b["share"] > (a["share"] if a else 0) + .1 for a, b in J), (J, text)
            # an empty purse: nothing is asked of either, and it is counted
            H = hold(Y.T, W, L, trails(Y.T, f"{D}/work-p"), {i: f"{D}/plan-was/{six[i]}" for i in (0, 1, 2)}, 3, K, {}, lambda s: None); s = H["shots"]; s.beside = MT.Beside(stand, W, K); s.left = 0; p = int(TS.numbered(H["P"])[0][3]); m = placed(f"{D}/plan-was/{six[3]}", H["P"][3]["odo"])[0]; q, d, _ = WG.rigid(H["P"][3]["cs"], spin(H["P"][3]["cs"], m[:, 0]) + m[:, 1:3], rounds=1); M = (float(q), *map(float, d), 1.); n = len(put_to)
            assert s.near(p, M, H["at"]) == 0 and s.cut > 400 and len(put_to) == n and not s.done; s.left = 1000; k = s.cut; assert s.near(p, M, H["at"]) == k and s.left == 600 and s.past == k - 400 and s.near(p, M, H["at"]) == 0 and len(put_to) == len(set(put_to[n:])) + n > n, (s.left, s.past)
            # out of time in the middle of a walk; and one that fails of itself
            MT.Beside.__init__ = lambda s, arm, W_, K_, left, say: (real[4](s, arm, W_, K_, left, say), setattr(s, "left", lambda: 1e9 if s.pairs < 200 else 0.))[0]; put_to.clear(); late = run("late", "bends,xfeat", **one); MT.Beside.__init__ = real[4]
            assert any("OUT OF TIME" in s for s in late[1]) and any(s.startswith("VOID IN PART") and six[3] in s for s in late[1]) and late[0]["rule"] == late[0]["bent"]["rule"] == "NOT TOLD" and not any(v for a, r_ in late[0].items() if a.startswith(("its", "no ")) for v in r_.values()) and "match" not in PT.NOW, late[1]
            def broken(a, i):                               # noqa: E306
                raise RuntimeError
            stand = MT._Stand("xfeat", broken, K["ratio"]); ill = run("ill", "xfeat", **one); assert "NOT TOLD by this run: MORE THAN ONE IN A HUNDRED FAILED" in ill[1][-1] and ill[0]["rule"] == "NOT TOLD", ill[1]
            # photos without marks are no answer: of one walk's, of every photo; and a few are nothing
            for see, word_ in ((lambda a, i: true[a][i], None), (lambda a, i: None, "PAIR IN 10"), (lambda a, i: broken(a, i) if a == 1 else true[a][i], f"walk {six[1]}"), (lambda a, i: None if (a, i) == (1, 3) else true[a][i], None)):
                s = MT.Beside(MT._Stand("xfeat", see, K["ratio"]), W, K); s.ask([(a, i, a + 1, i) for a in (0, 1, 2) for i in range(0, 60, 1 if a != 1 else 6)]); assert (word_ in s.ill()) if word_ else not s.ill(), (word_, s.ill(), s.lost, s.pairs)
            # a walk of the other lot not reached: bar b is not told, and what bar 1 measured stands; bar b says when nothing was put to the matcher
            j = {k: dict(n=20, moved=m, mine=np.full(40, 5.), size=0., wrong=[], told=True, said=True) for k, m in (("1", 5), ("2", 5), ("3", 5))}; q = lambda j=j, **k: (lambda s: (rule({"x": j}, dict.fromkeys(j, 20), {"7": None, "8": None, "9": None}, BARS, say=s.append, **k), "\n".join(s)))([])  # noqa: E731
            u, v, z = q(), q(cut=["6"], put_to={"7": (0, 0), "8": (0, 0)}), q({k: {**x, "moved": 18} for k, x in j.items()}, cut=["6"], put_to={"7": (9, 2), "8": (0, 0)}); assert u[0] == v[0] == "STAYS OFF" and z[0] == "NOT TOLD" and v[1].count("NOT TOLD") == 1 and "NONE OF THEM" in v[1] and "Of the other 1 " in z[1] and "matcher" not in u[1], (u, v, z)
            os.environ.update(TUNE_NEW="photoplace,xfeat"); s = []; place(f"{D}/no", [], [], say=s.append); assert "NOT KNOWN HERE" in s[1], s
        print(f"  6. the word xfeat, a stand-in for the matcher: 140 s of a lost walk spoiled for SIFT: {f(J[0][0])}; with the word {f(J[0][1])}; bent {f(J[1][0])}, and {f(J[1][1])}.", flush=True)
        print("     " + lines[2].strip()); print("     " + minutes[2].strip()); print(next(s for s in on[1] if "     Of these 2 walks" in s)); print("     " + on[1][-2]); print(f"     no pair put to it twice, nor one SIFT had a tie of; two walks of another lot refused; turned back every line and file the same; an empty purse, no time, one that fails, photos without marks, a walk of the other lot not reached: told; {time.time() - t0:.0f} s", flush=True)
    finally:
        globals()["ask"], MT.Beside.ask, SL.Photos.blind, SL.AT_PLACE, MT.Beside.__init__ = real; [os.environ.pop(k, None) if v is None else os.environ.update({k: v}) for k, v in words.items()]


def _shape_selftest():
    """THE WORD shape (docs/TWIN-TUNING.md 6.91 (8) 6): four walks of a made-up lot that stand and one, photographed there, that is taken for another lot's. What the phone says of itself is made so great (WORD) that no stiff piece has a place: every walk then meets the first guard by the guard's own code. ONCE THROUGH NODE as it runs: a walk whose
    second stretch has too few points is let through and only its first keeps a place; the other lot's, whose photos lie here and whose points were seen elsewhere, is refused by the shape. Then with a stand-in for the tool, by the same looks: each answer it can give, and each way it can give none"""
    import hashlib
    import tempfile
    global WORD, time, hold, ask, SHAPE_S
    t0 = time.time(); sec = lambda: f"{real[0].time() - t0:.0f} s"; words = {k: os.environ.pop(k, None) for k in ("TUNE_NEW", "TUNE_OLD")}; real = time, hold, ask, WORD, SHAPE_S; WORD = 9.; looks, held = {}, []  # noqa: E731

    def hold(P, W, L, S, where, lost, K, known, say=say):      # noqa: E306  (one look a walk, and every run below has that one: the word's whole work comes after it)
        held.append((P[lost]["id"], sorted(P[i]["id"] for i in where))); k = P[lost]["id"]; looks[k] = looks.get(k) or dict(H=real[1](P, W, L, S, where, lost, K, known, say)); return looks[k]["H"]

    def ask(H, trail=True, say=say):
        v = looks[H["P"][H["lost"]]["id"]]
        if "got" not in v:
            v["log"] = []; v["got"] = real[2](H, trail, v["log"].append); v["ties"] = hashlib.sha256(b"".join(np.ascontiguousarray(v["got"][2][k]).tobytes() for k in sorted(v["got"][2]))).hexdigest()
        [say(s) for s in v["log"]]; return v["got"]
    try:
        with tempfile.TemporaryDirectory() as D:
            Y = TS._yard(D); six, ids, far, two = Y.six[:5], Y.six[:4], Y.six[4], Y.six[1]; top, r = f"{D}/top", np.random.default_rng(3); w = lambda l: [(f"{D}/raw-{x}", f"{D}/raw-{x}", "-") for x in l]  # noqa: E731
            at = lambda i, t: (np.stack([np.interp(t, Y.truth[i][0], Y.truth[i][1][:, c]) for c in range(3)], 1), np.interp(t, Y.truth[i][0], np.broadcast_to(Y.truth[i][2], len(Y.truth[i][0]))))      # noqa: E731

            def points(i, a, cs, y, th, keep):              # noqa: E306  (what was seen at these moments from this path, put into walk i's own frame; and the ground's height at each, which _walk does not say)
                t = a[:, 0]; X, h = at(i, t); me = Y.T[i]; f = lambda v: np.interp(t, me["t"], v); P = X[:, :2] + spin(np.c_[a[:, 2], -a[:, 4]] - np.stack([np.interp(t, *v) for v in cs], 1), th); q = np.stack([f(me["cs"][:, 0]), f(me["cs"][:, 1])], 1) + spin(P - X[:, :2], -h); z = f(me["C"][:, 1])  # noqa: E731
                b = np.c_[t, f(me["odo"]), q[:, 0], a[:, 3] - np.interp(t, *y) + z, -q[:, 1], TS.WG._ground(*spin(P - [12., -7.], -.7).T) - X[:, 2] + z][keep(t)].astype("<f4"); b.tofile(f"{D}/raw-{six[i]}/cloud-0000.bin"); np.tile(np.array([3, 200, 200, 0], "u1"), (len(b), 1)).tofile(f"{D}/raw-{six[i]}/labels-0000.bin")
            read_ = lambda d, p: (np.fromfile(f"{d}/cloud-0000.bin", "<f4").reshape(-1, 6).astype(float), [(p["t"], p["cs"][:, c]) for c in (0, 1)], (p["t"], p["C"][:, 1]))      # noqa: E731
            for i, x in enumerate(six):                     # (the lot as its graph lays it, heights and all)
                a, cs, y = read_(f"{D}/raw-{x}", Y.T[i]); o = TS.load(f"{D}/plan-was/{x}/onref.json"); up = float(np.median(at(i, Y.T[i]["t"])[0][:, 2] - Y.T[i]["C"][:, 1])); [v.update(up=round(up, 3)) for v in o["windows"]]; os.makedirs(f"{D}/map/{x}"); json.dump(o, open(f"{D}/map/{x}/onref.json", "w"))
                points(i, a, cs, y, at(i, a[:, 0])[1], (lambda t: (t < 150) | (r.uniform(size=len(t)) < .08)) if x == two else (lambda t: r.uniform(size=len(t)) < 1.1))
            lot = TS.WG._lot(np.random.default_rng(77)); turn = lambda v: spin(v, 1.1) + [6., -5.]; lot[0][:, :2], lot[0][:, 2:4], lot[1][:, :2], lot[2][:, :2] = turn(lot[0][:, :2]), turn(lot[0][:, 2:4]), turn(lot[1][:, :2]), turn(lot[2][:, :2]); d = f"{D}/raw-other"; true = TS.WG._walk(d, lot, 54, lambda p: 0 * p, mins=5.); a, cs, y = read_(d, TS.path(d))      # noqa: E731
            assert np.array_equal(true[1], Y.truth[4][1]), "the same way walked, on another lot"; points(4, a, cs, y, np.interp(a[:, 0], true[0], np.broadcast_to(true[2], len(true[0]))), lambda t: r.uniform(size=len(t)) < .3)
            # 1. SET ASIDE before the corners are hidden: the others' shape is, to the byte, what the task bears makes of the folders as they came; made of the blinded ones it is another (when the walk's start ends is gone); and nothing of a corner or a placing is there
            node = lambda *a: subprocess.run(["node", *a], check=True, capture_output=True); refs = lambda n, L: (node(os.path.join(HERE, "reference-laid.mjs"), "refs", f"{D}/{n}", *L), [hashlib.sha256(open(f"{D}/{n}/ref-{x}.bin", "rb").read()).hexdigest() for x in ids])[1]      # noqa: E731
            [shutil.copy(f"{D}/map/{x}/onref.json", f"{D}/raw-{x}/onref.json") for x in ids]; came = refs("came", [f"{D}/raw-{x}" for x in ids]); [set_aside(f"{D}/raw-{x}", top) for x in six]
            assert {f for x in six for f in os.listdir(f"{top}/raw-{x}")} == {"track-0000.bin", "cloud-0000.bin", "labels-0000.bin", "meta.json", "live.json", "start.json"} and TS.load(f"{top}/raw-1/live.json") == {} and TS.load(f"{top}/raw-1/start.json") == dict(startCutS=60.)
            [TS.blind(f"{D}/raw-{x}") for x in six]; [shutil.copy(f"{D}/map/{x}/onref.json", f"{D}/raw-{x}/onref.json") for x in ids]; assert not set(refs("blind", [f"{D}/raw-{x}" for x in ids])) & set(came); [os.remove(f"{D}/raw-{x}/onref.json") for x in ids]
            try:
                set_aside(f"{D}/raw-1", f"{D}/late"); raise AssertionError("set aside after its corners were hidden")
            except SystemExit:
                pass
            sh = SL._shots(Y, 1)

            def run(name, new, old="", asks=None, only=(two, far), **k):      # noqa: E306
                os.environ.update(TUNE_NEW=new, TUNE_OLD=old); said = []; d = f"{D}/go-{name}"; g = later(f"{D}/map", d, w(ids), w([far]), say=said.append, seen=(Y.T, sh.W, sh.L), trail_too=False, only=only, shapes=top, asks=asks, **k); assert all(len(s) <= 880 for s in said) and not any(k_ in "\n".join(said) for k_ in ("theta", "tx", "lng", D)), said
                return g, said, {os.path.relpath(os.path.join(q, f), d): hashlib.sha256(open(os.path.join(q, f), "rb").read()).hexdigest() for q, _, F in os.walk(d) for f in F if "trails" not in q}, TS.load(f"{d}/said.json"), d
            way, clean = "its trail hidden", lambda s: [re.sub(r"[\d,]+(\.\d+)? (s|min|pairs)\b", "", x) for x in s]  # noqa: E731  (but the seconds, and the pairs compared: the looks are had once here)
            # 2. PLAIN, and the word turned back: line for line and file for file the same; the first guard refuses both walks, and says so
            off, back = run("off", "bends"), run("back", "bends,shape", "shape"); assert clean(off[1]) == clean(back[1]) and off[2] == back[2] and off[3]["new"] == ["bends"] and "shape" not in off[3] and not any("SHAPE" in s for s in off[1]), "without the word something is another"
            assert off[3]["bent"] == {way: {two: "refused"}, "another lot": {far: "refused"}} and sum("BENT: REFUSED: no trail of its own bears it out" in s for s in off[1]) == 2, off[1]
            print(f"  1. set aside before the corners are hidden: the others' shape to the byte as the task bears has it; without the word, or turned back, not a line or a file is another; {sec()}", flush=True)
            # 3. SHAPE, through node
            ties = {x: v["ties"] for x, v in looks.items()}; on = run("on", "bends,shape"); text = "\n".join(on[1]); o = TS.load(f"{on[4]}/plan-none-bent/{two}/onref.json"); be = TS.load(f"{on[4]}/shape/{two}-none/onref.json"); W = Y.T[1]; b = float(W["odo"][W["part"] == 0][-1]); on_ = lambda o: [v["c"] for v in o["windows"] if not v.get("none")]      # noqa: E731
            assert on[3]["new"] == ["bends", "shape"] and on[3]["stiff"] == off[3]["stiff"] and on[3]["bent"] == {way: {two: "placed"}, "another lot": {far: "refused"}} and [v["word"] for v in on[3]["shape"]] == ["borne out", "no"], text
            assert max(on_(be)) > b + 20 and max(on_(o)) <= b and on_(o) == [c for c in on_(be) if c < b] and [v for v in o["windows"] if not v.get("none")] == [v for v in be["windows"] if not v.get("none") and v["c"] < b] and all(set(v) <= {"c", "M", "none", "t"} for v in o["windows"] if v.get("none")), text
            assert o["photos"]["shape"]["kept"] < o["photos"]["shape"]["feet"] and o["photos"]["stretches"] == 1 and TS.load(f"{on[4]}/shape/{two}-none/said.json")["others"] == 3 and TS.load(f"{on[4]}/shape/{far}-far/said.json")["others"] == 4 and "TOO THIN" in text, (o["photos"], text)
            j = on[0]["bent"][way][two]; assert j and not j["wrong"] and j["said"] and off[0]["bent"][way][two] is None and "FAILS AT ONCE: a walk of another lot" not in text and not os.path.exists(f"{D}/raw-{two}/onref.json"), text
            assert {x: v["ties"] for x, v in looks.items()} == ties and held[:2] * 3 == held and [s for s in on[1] if "placed by" in s or "round " in s] == [s for s in off[1] if "placed by" in s or "round " in s], "the look is another"
            print("  2. through node: " + " ".join(s.strip() for s in on[1] if s.startswith("    SHAPE, "))[:700] + f".. ; {sec()}", flush=True)
            # 4. EACH ANSWER, by a stand-in
            J = [b]; one = lambda word, *k, id=None, **m: (lambda x, f: (dict(id=id or x, word=word, why=None if word == "borne out" else "so", others=3, jumps=1 if x == two else 0, yes=90, no=10, share=.9, next=.2, rivals=2, creptFt=.5, stretches=[dict(k=i, ft=100. + i, n=200, share=.9, creptFt=.4, word=v) for i, v in enumerate(k)], **m), J if x == two else []))      # noqa: E731
            state = lambda g: (g[3]["bent"][way][two], g[3]["bent"]["another lot"][far]); g = run("whole", "bends,shape", asks=one("borne out", "kept", "kept")); assert state(g) == ("placed", "placed") and TS.load(f"{g[4]}/plan-none-bent/{two}/onref.json")["windows"] == be["windows"] and any("FAILS AT ONCE: a walk of another lot was given a place" in s for s in g[1]), g[1]
            for bad in ("says no", "elsewhere", "too thin"):
                g = run(f"part-{bad[:3]}", "bends,shape", asks=one("borne out", bad, "kept")); c = on_(TS.load(f"{g[4]}/plan-none-bent/{two}/onref.json")); assert state(g)[0] == "placed" and c and min(c) > b and c == [v for v in on_(be) if v > b] and state(g)[1] == "refused", (c, g[1])      # (the other's one stretch is refused too: nothing of it is left)
            for n, (asks, said, how) in enumerate(((one("no"), "refused", "nor does the others' shape (so)"), (one("not told"), "refused", "nor does the others' shape (so)"), (one("not told", short=True), "not told", "it ran out of time"), (one("borne out"), "not told", "no answer"), (one("borne out", "kept", "kept", id="9"), "not told", "no answer"),
                                                   (lambda x, f: ({}, []), "not told", "no answer"), (lambda x, f: 1 / 0, "not told", "no answer"), (lambda x, f: (one("borne out", "kept", "kept")(x, f)[0], [1., 2., 3.]), "not told", "no answer"))):
                g = run(f"no-{n}", "bends,shape", asks=asks); assert state(g) == (said, said) and any("BENT: REFUSED: no trail" in s and how in s for s in g[1]) and any("VOID WHERE THERE WAS NO ANSWER" in s for s in g[1]) == (said == "not told") and not os.path.exists(f"{g[4]}/plan-none-bent"), (n, g[1])
            # 5. NO ANSWER, by the tool itself: no node, no time, nothing set aside, its own capture among those that vouch. A replay vouches for nobody, and one kept out of the reference neither
            os.environ.update(TUNE_NEW="bends,shape", TUNE_OLD=""); say_ = []; S = Shape(top, f"{D}/map", ids, [far], f"{D}/w", say_.append); H, got = looks[two]["H"], looks[two]["got"]; go = lambda x=two: (S.start(x, "none", way), S.had.clear(), put(H, *got, bends=True, shape=S), S.word, S.why)[2:]      # noqa: E731
            S.node = f"{D}/no-node"; assert go()[0][0] is None and "node is not here" in S.why and S.word == "no answer"; S.node = "node"; SHAPE_S = .1; go(); SHAPE_S = real[4]; assert "ran out of time" in S.why, S.why
            os.rename(f"{top}/raw-{two}", f"{top}/gone"); go(); os.rename(f"{top}/gone", f"{top}/raw-{two}"); assert "nothing of it was set aside" in S.why; m = f"{top}/raw-{two}/meta.json"; M = TS.load(m); json.dump(dict(M, replayOf=ids[0]), open(m, "w")); go(); assert "the capture it is a replay of" in S.why, S.why
            Q = Shape(top, f"{D}/map", ids, [], f"{D}/w", say_.append); assert Q.none == [two] and len(Q.laid) == 3 and "or a replay" in say_[-1]; json.dump(M, open(m, "w")); m = f"{top}/raw-{ids[0]}/live.json"; json.dump(dict(heldOut=True), open(m, "w")); Q = Shape(top, f"{D}/map", ids, [], f"{D}/w", say_.append); f = Q.reference(two, real[0].time() + 60)
            assert Q.refs and subprocess.run(["node", "--input-type=module", "-e", "const { decodeRef } = await import(process.argv[1]), { readFileSync } = await import('node:fs'); console.log(decodeRef(new Uint8Array(readFileSync(process.argv[2]))).walks)", "file://" + os.path.join(os.path.dirname(HERE), "lib", "walkref.js"), f], capture_output=True, text=True).stdout.strip() == "2"; json.dump({}, open(m, "w"))
            tmp = S.tmp, Q.tmp; S.end(); Q.end(); assert not any(map(os.path.exists, tmp))
            # (a trail that bears it out: the guard is not met, and the shape is not asked)
            S = Shape(top, f"{D}/map", ids, [far], f"{D}/w", quiet_ := (lambda s: None), lambda x, f: 1 / 0); V = {p: dict(v, off=(1., 1.)) for p, v in got[1].items()}; S.start(two, "none", way); o = put(H, got[0], V, *got[2:], bends=True, shape=S)[0]; assert o and S.word == "not asked" and "shape" not in o["photos"] and json.dumps(o) == json.dumps(put(H, got[0], V, *got[2:], bends=True)[0]); S.end()
            # (and what is said of each window agrees with the file: not_kept, the word trueother)
            S = Shape(top, f"{D}/map", ids, [far], f"{D}/w", quiet_, one("borne out", "kept", "says no")); S.start(two, "none", way); told = []; o = put(H, *got, bends=True, told=told, shape=S)[0]; assert o and sum(bool(v[2]) for v in told) == sum(bool(v.get("none")) for v in o["windows"]) and any("does not keep this stretch" in v[2] for v in told); S.end()
            # 6. ITS TIME IS NOT THE LOOK'S: an hour of the shape's leaves minutes= as it was, and has used up its own
            class Clock:
                now = 0.
                time = staticmethod(lambda: real[0].time() + Clock.now)
            def slow(x, f):                                 # noqa: E306
                Clock.now += 3600; return one("borne out", "kept", "kept")(x, f)
            time = Clock; g = run("slow", "bends,shape", asks=slow, minutes=30.); time = real[0]; assert not g[3]["void"] and state(g) == ("placed", "not told") and any("it ran out of time" in s and far in s for s in g[1]), g[1]
            # 7. WHO DOES NOT KNOW IT: the map's update; and later without what it wants
            os.environ.update(TUNE_NEW="photoplace,bends,shape", TUNE_OLD=""); s = []; place(f"{D}/no", [], [], say=s.append); assert "THE WORD shape IS NOT KNOWN HERE" in s[1], s
            for new, k in (("shape", {}), ("bends,shape,xfeat", dict(other_matcher=1)), ("bends,shape", dict(shapes=None))):
                os.environ.update(TUNE_NEW=new)
                try:
                    later(f"{D}/map", f"{D}/no", w(ids), **{**dict(say=s.append, seen=(Y.T, sh.W, sh.L), shapes=top), **k}); raise AssertionError(new)
                except SystemExit as e:
                    assert "the word shape wants" in str(e)
        print(f"  3. a stand-in for the tool: each stretch it refuses, or finds elsewhere or too thin, has no place and the other keeps its own; no, not told, failed, no node, no time: refused; {sec()}", flush=True)
    finally:
        time, hold, ask, WORD, SHAPE_S = real; [os.environ.pop(k, None) if v is None else os.environ.update({k: v}) for k, v in words.items()]


def main():
    a = sys.argv[1:]; three = lambda n: [tuple(a[i + 1:i + 4]) for i in range(len(a)) if a[i] == n and i + 3 < len(a)]  # noqa: E731
    if a == ["--selftest"]:
        return selftest()
    if a == ["--selftest", "xfeat"]:
        _xfeat_selftest(); print("photo_place, the word xfeat: ok"); return 0
    if a == ["--selftest", "shape"]:
        _shape_selftest(); print("photo_place, the word shape: ok"); return 0
    if len(a) == 3 and a[0] == "aside":
        set_aside(*a[1:]); return 0
    if len(a) > 5 and a[0] == "place" and three("--lost"):
        place(a[1], three("--stands"), three("--lost")); return 0
    if len(a) > 6 and a[0] == "later" and three("--walk"):
        word = lambda n, d: a[a.index(n) + 1] if n in a else d; later(a[1], a[2], three("--walk"), three("--other"), minutes=float(word("--minutes", 1e9)), bars=dict(zip(BARS, map(float, word("--bars", "12,24,24").split(",")))), only=[x for x in word("--ask", "").split(",") if x], weights=word("--weights", None), shapes=word("--shape", None)); return 0  # noqa: E731
    if len(a) > 3 and a[0] == "beside":
        beside(a[1], a[2], a[3:]); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
