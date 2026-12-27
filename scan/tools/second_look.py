#!/usr/bin/env python3
"""A SECOND LOOK FOR THE WALKS NO PHOTO HAS PLACED YET (core session, 2026-12-26; docs/TWIN-TUNING.md 6.72 b; the bench alone, word new=bytrail+secondlook).

trail_start.py places each walk whole by the photo ties found within 30 ft of its own trail. On the two lots three things then kept walks out: no trail at all,
so no photo of theirs was ever compared; a trail 30 ft wrong, so the wrong photos were; and stretches after a loss of tracking with too few ties. Once some walks
stand there is something to look the others up in. Here every photo of a stretch not placed is held against ALL the photos of those that stand, the likeliest picked
by their marks alone (likeness), nothing of where asked. Then the best place those ties name, AND the next best, are each tried on photos not compared before, picked
as that place would have them. What then stands is looked in for the next (a chain), ROUNDS times at most.

THIS IS A NEW RULE, written after both real lots had been looked at. Its numbers come from made-up yards, never from those lots.

  second_look.py look <second.npz> <starts plan> <ties.npz> --walk <raw> <photos> <grids | -> [--walk ...]      the ties of the second look, `fresh` or not. trail_start.py place and keptback take
                                                the file beside the first's (ties.npz,second.npz) and decide by the two files alone (taken): so ties kept back are kept from the decision too
  second_look.py --selftest

A STRETCH IS PLACED (judged) only when trail_start.py's own vote passes, and: FRESH bunches of the photos asked where it was said to lie, from FRESH_SPELLS spells, agree; no other place, nor
no place at all, has half as much to say, nor one 2.5 ft off within what the vote calls agreeing (minds); the ties that agree lie in TWO PLACES 30 ft apart: one thing that was moved, or one like it on another lot, cannot
do that; they are turned as their places say, and stand at one height; and the phone need not have leapt there from the stretch beside it. With no trail to bear it out, or one over 30 ft or 20 degrees off, or with nothing
but other stretches of this second look, or ONE WALK ALONE, to lie on: STRICT bunches, and the two places 45 ft apart. Over 66 ft or 40 degrees from its own trail neither is taken.
WHAT STOOD BEFORE IS NOT MOVED BY IT, but the new ties are asked of it too (taken): one half as many put elsewhere bears nothing out any more, one that more put elsewhere is refused.
AND A CHECK ON EVERY LOT, no corner needed (proved): walks that stand are asked as if they did not; one that comes back elsewhere, OR NONE AT ALL, and nothing here is taken. What hangs on one walk alone wants that one found again.
KNOWN TO FOOL IT: one like thing over some 50 ft through (35 where the walk's own trail leaves it possible), or a row alike in two places so far apart; a thing moved that is nearly all a walk's photos share with the others. WITH ANOTHER MATCHER BESIDE SIFT (named, below) a like thing starts to fool it at 49 ft and does so some three times as often, for its ties fill both ends of it. NOT HERE: a walk with no photo tie to any other; what lies just before and after a loss of tracking.
Nothing reads the lidar. The log: counts, feet, degrees between two placings.

FOR A MAP'S UPDATE LATER, a walk that could not be placed at all: search(P, at, how, T1, shots, trail) wants the walks as trail_start.path has them and `at`, where those that stand lie, each whole.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trail_start as TS  # noqa: E402  (first: it holds numpy to one thread a process)
import numpy as np  # noqa: E402
import photo_ties as PT  # noqa: E402

spin, wrap, FT = TS.spin, TS.wrap, TS.FT
FRESH, FRESH_SPELLS = 3, 2                      # so many bunches of photos asked at the place itself, from so many spells of 10 s of its own
STRICT = 6                                      # (it and FRESH are cautious guesses: on 16 made-up yards from 4 to 12 bunches, 0 to 5 fresh, all came out the same.) Bunches in all, where there is no trail that says the same, or it hangs on the second look alone (else trail_start.py's BUNCHES)
TWO, WIDE = 9.14, 13.7                          # m, 30 and 45 ft: two places so far apart must each hold two bunches; the wider where STRICT is asked. (One like thing, all its ties wrong alike, 60 made-up ones of a width: 20 ft through 34 passed at the vote's own 15 ft, none at 30; 39 ft through 33 at 30, none at 45; 59 ft through 33 at 45)
TURNED = 3.                                     # degrees, where STRICT is asked: each tie says by itself how the stretch is turned, and the middle one must say what their places say. (A big thing moved 6 ft and what had not moved were reconciled by
                                                # turning the walk 10 degrees, 53 bunches for it: 4 ft wrong. That one was 3.6 off, 216 right ones 2.9 at most)
RIVAL, RIVAL_DEG = 1.5, 9.                      # m, degrees: the ties that do not agree are asked too, and what they say is another place when it is so far off. (The vote asks from 6 ft on: a place 5.5 ft off with four ties in ten went by it on 9 made-up lots of 12)
SAME, SAME_DEG = .914, 7.                       # m, degrees: a walk that stands, asked as if it did not, must come back so near
BACK = 2                                        # so many of those that stand are to come back before the check stops asking (one must, or it says nothing)
# (THE SIX BELOW WERE ADDED THE SAME DAY, after two who tried to break it had: each on made-up yards, the measuring is in docs/TWIN-TUNING.md 6.72 b)
OUT_M, OUT_DEG = 2 * TS.HACC, 2 * TS.YAW         # 66 ft, 40 degrees: farther from its own trail than this and neither is taken. (The readings used are those the phone says are sure to 33 ft and 20 degrees or better, two times in three; twice that is
                                                # ninety-nine in a hundred of ONE reading, and a trail is ten at the least. A walk of another lot 300 ft away with one like thing 59 ft through had been taken, its trail "outvoted")
MIND, APART = .5, .76                           # m: 20 in and 2.5 ft, see minds
TURNED_EASY = 4.                                # degrees: the bar on turn where the walk's own trail bears the place out
RISE = .61                                      # m, 2 ft: a tie's spot stands so much higher or lower than one placing of the stretch allows
LEAN = .25                                      # what all other walks together must bear out of a place, or it hangs on one
PACE, LEAP, LEAP_OUT = 2., 3.05, 4.57           # m a second a walker does; 10 ft more than that while the phone was lost and STRICT is asked, 15 and it is refused. (Stretches of 144 made-up cuts, each laid whole on the truth: 2.9 ft apart at 95 in 100 and 5.8 at worst; on paths that bend 2.5 times as much 5.9 and 8.2)
ROUNDS = 3
CHECK = 100000                                  # pairs the check may ask, out of its own purse
PHOTOS_LEAST = 8                                # photos a stretch must have to be asked
BY_LOOKS, BY_LOT, ONE_WALK = 24, 6, 10          # photos a photo is held against with no place known: the likeliest, so many of one walk at most; and some by lot
AT_PLACE, MOST = 4000, 150000                   # pairs asked at one place in one round; and in all
WORDS, IN_WORD, NEAREST = (64, 4096), 430, 10   # kinds the marks are sorted into, about so many marks in each; a mark's nearest few in each of its three kinds have a say
THIN, THIN_DEG = .75, 20.                       # of the walks that stand, a photo each 30 in or so many degrees is enough


# ---------------------------------------------------------------- the decision: by the ties alone

def names(P):
    first, walk, _ = TS.numbered(P); return {p: f"{P[i]['id']} part {p - first[i] + 1}" for p, i in walk.items()}


def off_trail(P, S, p, M, move):
    """How far a placing of stretch p lies from where its own trail has it, the lot moved on to the trails -> (m, degrees), or None: it has none"""
    first, walk, _ = TS.numbered(P); W, s = P[walk[p]], S[walk[p]] if S else None; k = np.flatnonzero(W["part"] == p - first[walk[p]])
    if s is None or not np.isfinite(s[k]).all(1).any():
        return None
    q, d = move; k = k[np.isfinite(s[k]).all(1)][::25]; X = spin(spin(W["cs"][k], M[0]) * M[3] + np.array(M[1:3]), q) + d
    return float(np.median(np.linalg.norm(X - TS.WG.by(s[k], np.c_[W["cs"][k], 0 * k])[:, :2], axis=1))), float(np.median(np.abs(np.degrees(wrap(M[0] + q - s[k, 0])))))


def trails(P, S, V, q, d):
    """{walk: how far the second look puts it from its trail, the farthest of its stretches}"""
    walk = TS.numbered(P)[1]; out = {}
    for p, v in V.items():
        f = off_trail(P, S, p, v["M"], (q, d)) if not v["why"] and not v.get("first") else None
        if f:
            out[walk[p]] = max(out.get(walk[p], (0., 0.)), f)
    return out


def minds(e, bunch):
    """TWO PLACES INSIDE THE ONE THE VOTE GAVE (2026-12-26). A tie agrees within 4 ft, so what a thing moved 3 to 4.6 ft says and what stood still says are counted as one mind, and the place lies on either or between.
    e: how far each tie has its spot from where the place has it (n,2). Each bunch one say, in a circle MIND: the fullest, and the fullest of what lies APART from it. A path that bends strews them, and seldom so -> bunches of the one, of the other, m apart"""
    u = np.unique(bunch); r = np.array([np.median(e[bunch == x], 0) for x in u]).reshape(-1, 2)
    if len(r) < 2:
        return len(r), 0, 0.
    D = np.linalg.norm(r[:, None] - r[None], axis=2) < MIND; c = np.median(r[D[D.sum(1).argmax()]], 0); one = np.linalg.norm(r - c, axis=1) < MIND; two = D & ~one & (np.linalg.norm(r - c, axis=1) >= APART)[:, None]; k = int(two.sum(1).argmax()); n = int(two[k].sum())
    return int(one.sum()), n, float(np.linalg.norm(np.median(r[two[k]], 0) - c)) if n else 0.


def leapt(P, p, M, at):
    """WHERE THE PHONE WOULD HAVE GONE WHILE IT WAS LOST: from the end of the stretch before (or to the beginning of the one after) that stands -> m beyond what a walker does in that time, or 0"""
    first, walk, _ = TS.numbered(P); W = P[walk[p]]; far = 0.
    for q in (p - 1, p + 1):
        if q in at and walk.get(q) == walk[p]:
            a, b = (np.flatnonzero(W["part"] == x - first[walk[p]]) for x in sorted((p, q)))
            if len(a) and len(b):
                put = lambda k, m: spin(W["cs"][k], m[0]) * m[3] + np.array(m[1:3]); Ma, Mb = (M, at[q]) if p < q else (at[q], M); far = max(far, float(np.linalg.norm(put(a[-1], Ma) - put(b[0], Mb))) - PACE * float(W["t"][b[0]] - W["t"][a[-1]]))  # noqa: E731
    return far


def judged(T, p, at, size=1., far=lambda M: None, chained=(), walk=None, checked=None, leap=lambda M: 0.):
    """WHERE A STRETCH'S TIES TO THOSE THAT STAND PUT IT, and whether that is to be believed. walk: {stretch: its walk}; checked: the walks that stand and were found again there (None: not asked yet)
    -> dict: M, n bunches for it, why not or "", fresh, other (another place, to be asked too, or None), by ({walk: bunches}), one (the walk of the first look it hangs on alone, or None)"""
    s = TS.sides(T, p, at)
    if s is None:
        return dict(M=None, n=0, why="no tie to any walk that is down", fresh=0, other=None, by={}, one=None)
    P, X, q, bunch, spell = (s[0] * size, *s[1:]); a, b = TS.rows(T, p, at); i = np.r_[a, b]; new = T["fresh"][i] > 0; to = np.r_[T["pb"][a], T["pa"][b]]; up = np.r_[T["up"][a], -T["up"][b]]; count = lambda m: len(np.unique(bunch[m]))  # noqa: E731
    v = TS.vote((P, X, q, bunch, spell)); th, d = v["M"][0], np.array(v["M"][1:3]); m = TS.agrees(P, X, q, th, d); n, fresh = count(m), count(m & new); other, n2, fresh2 = None, 0, 0; r = ~m
    if r.sum() > 1:                                         # (what the rest of them say, by themselves)
        w = TS.vote((P[r], X[r], q[r], bunch[r], spell[r])); M2 = w["M"]; k = TS.agrees(P, X, q, M2[0], np.array(M2[1:3])) & r
        if k.any() and (np.median(np.linalg.norm(spin(P[k], th) + d - spin(P[k], M2[0]) - M2[1:3], axis=1)) > RIVAL or abs(math.degrees(wrap(M2[0] - th))) > RIVAL_DEG):
            other, n2, fresh2 = (*M2[:3], size), count(k), count(k & new)
    M = (th, *d, size); f, jump = far(M), leap(M); lone = m.any() and np.isin(to[m], list(chained)).all(); whose = np.array([(walk or {}).get(int(x), int(x)) for x in to]); by = {int(x): count(m & (whose == x)) for x in np.unique(whose[m])}; most = max(by, key=lambda x: (by[x], -x)) if by else None
    # (its ties with every other walk together are under two bunches, or under one in four: where that one is wrong this is too, and little or nothing says so)
    one = most if m.any() and not lone and count(m & (whose != most)) < max(2, LEAN * n) and not np.isin(to[m & (whose == most)], list(chained)).any() else None
    hard = lone or one is not None or f is None or f[0] > TS.TRAIL_M or f[1] > TS.TRAIL_DEG or jump > LEAP; need, apart = (STRICT, WIDE) if hard else (TS.BUNCHES, TWO)
    Y = P[m] - np.median(P[m], 0) if m.any() else P[m]; two = 0
    if len(Y) > 1:                                          # (along the way they lie farthest apart: the best cut, so many feet of it left out)
        u = Y @ np.linalg.svd(Y, full_matrices=False)[2][0]; two = max(min(count(np.flatnonzero(m)[u <= c]), count(np.flatnonzero(m)[u >= c + apart])) for c in u)
    turned = abs(math.degrees(np.median(wrap(q[m] - th)))) if m.any() else 0.; against = count(~TS.agrees(P, X, q, th, d, TS.AGAINST - TS.TOL, 2.)); e = X - spin(P, th) - d; near = TS.agrees(P, X, q, th, d, TS.AGAINST - TS.TOL, 2.); na, nb, gap = minds(e[near], bunch[near])
    # (one placing has one height over each stretch it is tied to)
    rise = np.zeros(len(up)); [rise.__setitem__(to == x, up[to == x] - np.median(up[m & (to == x)])) for x in np.unique(to[m])]; tall = count(m & (np.abs(rise) > RISE)); level = count(m & (np.abs(rise) <= RISE)); high = float(np.percentile(np.abs(rise[m]), 80)) if m.any() else 0.
    # (that so many ties speak for one place that is not to be believed all the same)
    no = (f"{f[0] * FT:.0f} ft and {f[1]:.0f} degrees from where its own trail has it, farther than a trail is wrong: neither is taken" if f and (f[0] > OUT_M or f[1] > OUT_DEG) else f"the phone would have gone {jump * FT:.0f} ft farther than a walker does while it was lost" if jump > LEAP_OUT else
          f"{nb} bunches say a place {gap * FT:.1f} ft from the one {na} say" if nb >= TS.OTHER * na else f"{tall} bunches say it stands over {RISE * FT:.0f} ft higher or lower than the {level} do" if tall >= TS.OTHER * level else
          "it hangs on one walk alone, and that one was not found again where it stands" if one is not None and checked is not None and one not in checked else "")
    why = v["why"] or (f"only {n} bunches of ties say one thing, and {'it hangs on the second look alone' if lone else 'it hangs on one walk alone' if one is not None else 'the phone leaps to it from the stretch beside it' if jump > LEAP else 'no trail of its own bears it out'}" if n < need else f"{n2} bunches say another place and {n} this" if n2 >= TS.OTHER * n else
                       "more of its ties speak against the place than for it" if against > n else no or (f"all that ties it lies within {apart * FT:.0f} ft: it may be one thing" if two < 2 else
                       f"its ties are turned {turned:.0f} degrees from what their places say" if turned > (TURNED if hard else TURNED_EASY) else
                       f"only {fresh} bunches of the photos asked there bear it out" if fresh < FRESH or len(np.unique(spell[m & new])) < FRESH_SPELLS else f"asked at both, another place has {fresh2} bunches and this {fresh}" if fresh2 >= TS.OTHER * fresh else ""))
    return dict(M=M, n=n, why=why, fresh=fresh, other=other if n2 > 1 else None, off=f, hard=hard, by=by, one=one, jump=jump, high=high, turned=turned, minds=(na, nb, gap), vote=v["why"])


def speaks(T, p, at, M, size=1.):
    """Of a stretch that stands at M: how many bunches of its ties to those in at have it there, the most that have it at one other place, 5 ft or 9 degrees off or more, and how many of those each stretch says"""
    s = TS.sides(T, p, at)
    if s is None:
        return 0, 0, {}
    P, X, q, bunch, spell = (s[0] * size, *s[1:]); m = TS.agrees(P, X, q, M[0], np.array(M[1:3])); r = ~m
    if r.sum() < 2:
        return len(np.unique(bunch[m])), 0, {}
    w = TS.vote((P[r], X[r], q[r], bunch[r], spell[r])); M2 = w["M"]; k = TS.agrees(P, X, q, M2[0], np.array(M2[1:3])) & r; off = k.any() and (np.median(np.linalg.norm(spin(P[k], M[0]) + M[1:3] - spin(P[k], M2[0]) - M2[1:3], axis=1)) > RIVAL or abs(math.degrees(wrap(M2[0] - M[0]))) > RIVAL_DEG)
    a, b = TS.rows(T, p, at); to = np.r_[T["pb"][a], T["pa"][b]]; return len(np.unique(bunch[m])), len(np.unique(bunch[k])) if off else 0, {int(x): len(np.unique(bunch[k & (to == x)])) for x in np.unique(to[k])} if off else {}


def taken(P, S, T, at, how, checked=None):
    """THE WHOLE DECISION, by the ties of both looks and nothing else. at, how: what the first look placed. That is not MOVED; but the new ties are asked of it too, for an error of the first look is handed on to all that hangs on it (a walk the
    first look had 5 ft wrong, 10 bunches for it: one hung on it alone came out 5 ft wrong, 13 for it, and the ties of a third said so). One that half as many bunches put somewhere else as have it here (the vote's own bar) bears nothing out any
    more; one that MORE put somewhere else is REFUSED, as the vote refuses. AND WHERE IT IS THE NEW ONES THAT SAY SO, and those that stood before do not say it by themselves, the new ones that do are refused too: which of the two is wrong nobody can tell (three walks that
    saw one thing 4 ft along spoke a right one down, and without its word came out 4.4 ft wrong and not 2.8). -> at, how, {stretch: judged}: those asked, and those refused after all (`first`), and what is said of one that bears nothing (`doubt`)"""
    first, walk, _ = TS.numbered(P); size = {p: next((at[q][3] for q in at if walk[q] == walk[p]), 1.) for p in walk}; shaky, shut = {}, {}
    while True:
        base = {p: M for p, M in at.items() if p not in shaky}; now, h, V = _laid(P, S, T, base, how, checked, walk, first, size, shaky, shut); worst = None
        for p in base:                                      # (what hangs mostly on its walk is no witness for it)
            hang = {x for x in now if x not in at and V[x]["by"].get(walk[p], 0) > .5 * V[x]["n"]}; n, n2, who = speaks(T, p, {x: M for x, M in now.items() if x != p and x not in hang}, at[p], at[p][3])
            if n2 >= max(2, TS.OTHER * n) and (worst is None or n2 / max(n, .5) > worst[0]):
                worst = (n2 / max(n, .5), p, n, n2, {x for x, k in who.items() if x not in at and k > 1} if sum(k for x, k in who.items() if x in at) < max(2, TS.OTHER * n) else ())
        if worst is None:
            break
        shaky[worst[1]] = worst[2:4]; shut |= {x: f"it puts walk {P[walk[worst[1]]]['id']}, which stood before it, somewhere else, and which of the two is wrong nobody can tell" for x in worst[4]}
    out = {p for p, (n, n2) in shaky.items() if n2 > n}; V = {p: v for p, v in V.items() if p not in shaky}
    for p, (n, n2) in shaky.items():
        V[p] = dict(first=True, n=n, why=f"placed by the first look, but with the others down {n2} bunches put it somewhere else and {n} here" if p in out else "", doubt=(n, n2))
    return {p: M for p, M in at.items() if p not in out} | {p: M for p, M in now.items() if p not in at}, {p: x for p, x in how.items() if p not in out} | {p: x for p, x in h.items() if p not in at}, V


def _laid(P, S, T, at, how, checked, walk, first, size, but=(), no={}):
    """One stretch after another, the best borne out first, is laid on those that stand; then each is asked of ALL the others, those that came after it too: one that no longer passes is shut out and all of it done again without it. but: stretches of the first look not asked, for they are not moved. no: {stretch: why it is not to be laid}"""
    lost = [p for p in walk if p not in at and p not in but]; shut = dict(no); move = None
    if S:
        old = {p: M for p, M in at.items() if S[walk[p]] is not None}; move = TS.on_trails(P, S, first, walk, old)[:2] if old else None
    ask = lambda p, at_, new: judged(T, p, at_, size[p], (lambda M: off_trail(P, S, p, M, move)) if move else (lambda M: None), new, walk, checked, lambda M: leapt(P, p, M, at_))  # noqa: E731
    while True:
        now, V = dict(at), {p: ask(p, at, ()) for p in lost}; order = []
        while True:
            ok = [p for p in lost if p not in now and p not in shut and not V[p]["why"]]
            if not ok:
                break
            # (its neighbour across a loss of place may have come down with no tie between them)
            p = max(ok, key=lambda p: (V[p]["n"], -p)); now[p] = V[p]["M"]; order.append(p); V |= {x: ask(x, now, order) for x in lost if x not in now and (sum(map(len, TS.rows(T, x, [p]))) or walk[x] == walk[p])}
        bad, fine = {}, {}
        for p in order:
            v = ask(p, {x: M for x, M in now.items() if x != p}, [x for x in order if x != p])
            if v["why"] or np.linalg.norm(np.array(v["M"][1:3]) - V[p]["M"][1:3] + spin(_middle(P, first, walk, p) * size[p], v["M"][0]) - spin(_middle(P, first, walk, p) * size[p], V[p]["M"][0])) > SAME:
                bad[p] = v["why"] or "with the others down its ties put it elsewhere"
            fine[p] = v
        if not bad:                                         # (each where ALL its ties have it, those to what came after it among them)
            return now | {p: v["M"] for p, v in fine.items()}, how | {p: v["n"] for p, v in fine.items()}, V | fine | {p: dict(V[p], why=w) for p, w in shut.items()}
        p = max(bad, key=lambda p: (order.index(p), p)); shut[p] = bad[p]


def _middle(P, first, walk, p):
    W = P[walk[p]]; return W["cs"][W["part"] == p - first[walk[p]]].mean(0)


def told(P, S, V, say=TS.say):
    """The log: every stretch asked, its reason. Counts and feet alone"""
    n = names(P); secs = TS.numbered(P)[2]; old, V = {p: v for p, v in V.items() if v.get("first")}, {p: v for p, v in V.items() if not v.get("first")}; ok = [p for p in V if not V[p]["why"]]; say(f"THE SECOND LOOK: {len(ok)} of the {len(V)} stretches the first left out are placed, {sum(secs[p] for p in ok) / 60:.1f} of their {sum(secs[p] for p in V) / 60:.1f} minutes.")
    for p, v in sorted(old.items()):
        say(f"  {n[p]} ({secs[p] / 60:.1f} min), WHICH THE FIRST LOOK PLACED: with these down {v['doubt'][1]} bunches put it somewhere else and {v['doubt'][0]} where it stands: " + ("REFUSED after all." if v["why"] else "it is left there, and nothing may hang on it."))
    for p, v in sorted(V.items()):
        if secs[p] >= 20:
            f = v.get("off"); lean = ("; IT HANGS ON ONE WALK ALONE" if v.get("one") is not None else "") + (f"; the phone goes {v['jump'] * FT:.0f} ft farther than a walker does while it was lost" if v.get("jump", 0) > 1 else "") + f"; heights within {v.get('high', 0) * FT:.1f} ft, turned {v.get('turned', 0):.1f} degrees from their places"; say(f"  {n[p]} ({secs[p] / 60:.1f} min): " + (f"placed by {v['n']} bunches, {v['fresh']} of them by photos asked there" + (f"; {f[0] * FT:.0f} ft and {f[1]:.0f} degrees from where its trail had it{', which is outvoted' if v['hard'] and (f[0] > TS.TRAIL_M or f[1] > TS.TRAIL_DEG) else ''}" if f else "; it has no trail") + lean if not v["why"] else f"not placed: {v['why']}") + ".")


# ---------------------------------------------------------------- which photos look alike, no place known

HELD = {}                       # what the processes start from (fork)


def _kinds(j):
    Q, C, n = HELD["Q"][j[0]:j[1]], HELD["C"], j[2]; s = PT.root(Q) @ C.T; return np.argpartition(-s, n - 1, axis=1)[:, :n] if n > 1 else s.argmax(1)[:, None]


def _say(cells):
    V = np.zeros((HELD["nq"], HELD["ns"]), np.float32)
    for c in cells:
        q, s = (HELD[k + "i"][HELD[k + "at"][c]:HELD[k + "at"][c + 1]] for k in "qs")
        if not len(q) or len(s) < 2:
            continue
        for a in range(0, len(q), 4000):
            r = q[a:a + 4000]; D = PT.root(HELD["qd"][r]) @ PT.root(HELD["sd"][s]).T; n = min(NEAREST, len(s) - 1); k = np.argpartition(-D, n, axis=1)[:, :n + 1]; w = np.take_along_axis(D, k, 1); w = w - w.min(1, keepdims=True)
            np.add.at(V, (np.repeat(HELD["qp"][r], n + 1), HELD["sp"][s[k]].ravel()), w.ravel())
    return V


def likeness(Q, S, jobs=4):
    """HOW MUCH EACH PHOTO OF Q LOOKS LIKE EACH OF S, by their marks alone (lists of (n,128) bytes). Of 2,500 marks a true pair shares 30 or 40, so counting kinds of marks tells nothing: each mark of Q finds its nearest few among
    ALL the marks of S, and gives each one's photo what it is nearer than the last of them: grass and bark, like a hundred others, give next to nothing"""
    from scipy.ndimage import convolve
    qd, sd = np.concatenate(Q), np.concatenate(S); lot = np.random.default_rng(0); nw = int(np.clip(len(sd) // IN_WORD, *WORDS)); sub = PT.root(sd[lot.choice(len(sd), min(len(sd), 50 * nw, 200000), replace=False)]); C = sub[lot.choice(len(sub), nw, replace=len(sub) < nw)]
    for _ in range(3):
        k = np.concatenate([(sub[a:a + 20000] @ C.T).argmax(1) for a in range(0, len(sub), 20000)]); A = np.zeros_like(C); np.add.at(A, k, sub); n = np.linalg.norm(A, axis=1, keepdims=True); C = np.where(n > 0, A / np.maximum(n, 1e-9), C)
    HELD.clear(); HELD.update(C=C, nq=len(Q), ns=len(S), qd=qd, sd=sd, qp=np.repeat(np.arange(len(Q)), [len(x) for x in Q]), sp=np.repeat(np.arange(len(S)), [len(x) for x in S]))
    for e, x, n in (("s", sd, 1), ("q", qd, 3)):
        HELD["Q"] = x; w = np.concatenate(PT.shared(_kinds, [(a, a + 10000, n) for a in range(0, len(x), 10000)], jobs, 1)); o = np.argsort(w.ravel(), kind="stable"); HELD[e + "i"] = o // n; HELD[e + "at"] = np.searchsorted(w.ravel()[o], np.arange(nw + 1))
    V = sum(PT.shared(_say, [np.arange(a, nw, 32) for a in range(32)], jobs, 1)); HELD.clear(); V = V / np.sqrt([max(1, len(x)) for x in S]); V = V - np.median(V, 1, keepdims=True); V = V - np.median(V, 0, keepdims=True)
    return convolve(V, np.ones((3, 3), np.float32), mode="nearest")     # (photos taken one after another see one place: they speak together)


# ---------------------------------------------------------------- the photos

class OutOfTime(Exception):
    """The other matcher (Photos.beside) could not be asked all that this look wanted of it: the look is not told, and never judged on a part"""


class Photos:
    """The walks' photos, their marks held, and the ties found so far. P: the walks (trail_start.path), W: the same as photo_ties.read_walk has them, L: the marks of each photo"""
    beside = None                                           # (another matcher, asked where a place has been named and of nothing else: photo_place.py's bench alone, its word xfeat; see named)
    cut, past, given = 0, 0, frozenset()                    # (pairs a purse kept from being asked; asked beyond what a purse pays for; which were put to the other matcher, the check's too: the log of that word alone)

    def __init__(s, P, W, L, K, say=TS.say):
        s.P, s.W, s.L, s.K, s.say = P, W, L, K, say; first = TS.numbered(P)[0]; s.part = [first[i] + np.searchsorted(P[i]["bounds"], x["t"]) for i, x in enumerate(W)]; s.new(); s.left, s.check = MOST, CHECK
        s.tip = [np.degrees(np.arcsin(np.clip(x["R"][:, 2, 2], -1, 1))) if len(x["t"]) else np.zeros(0) for x in W]; s.lot = None

    def new(s):
        s.Z, s.done = None, set(); return s

    def of(s, parts):
        """[(walk, photo)] of these stretches, those with marks, in order"""
        return [(a, int(i)) for a in range(len(s.W)) for i in np.flatnonzero(np.isin(s.part[a], list(parts))) if s.L[a][i] is not None]

    def asked(s, todo):
        """What photo_ties.py says of each pair (photo_place.py keeps the answers here)"""
        return PT.shared(PT.one, todo, int(s.K["jobs"]), 32)

    def compare(s, pairs, fresh, most):
        """Two photos at a time, photo_ties.py's own way, none twice. What is not sure to 4 in, or its two depths speak against, goes at once -> how many were asked"""
        todo = sorted({(a, i, b, j) if (a, i) < (b, j) else (b, j, a, i) for a, i, b, j in pairs} - s.done); most = int(min(most, s.left)); n = len(todo); todo = todo if len(todo) <= most else [todo[k] for k in np.unique(np.linspace(0, len(todo) - 1, most).astype(int))] if most > 0 else []
        s.done |= set(todo); s.left -= len(todo); s.cut += n - len(todo); PT.NOW.update(W=s.W, L=s.L, K=s.K); s.let_by(todo, s.asked(todo), fresh); return len(todo)

    def let_by(s, todo, got, fresh):
        """What stands of these answers is added to the ties"""
        Z = PT.table(s.W, todo, got); Z["fresh"] = np.full(len(Z["wa"]), int(fresh))
        ok = (Z["sd"][:, 0] * PT.IN < s.K["loose"]) & ~((Z["cells"] >= 60) & (Z["fit"] < s.K["fit"])); Z = {k: v[ok] for k, v in Z.items()}; s.Z = Z if s.Z is None else {k: np.concatenate([s.Z[k], Z[k]]) for k in Z}

    def also(s, todo):
        """What the other matcher says of each pair (photo_place.py keeps the answers here too)"""
        return s.beside.ask(todo)

    def named(s, pairs):
        """THE PAIRS OF A PLACE THAT HAS BEEN NAMED, SIFT FIRST AND THEN THE OTHER MATCHER (2026-12-27, docs/TWIN-TUNING.md 6.79; photo_place.py's word xfeat), all of them: no limit of AT_PLACE. The other is asked only of a pair SIFT was asked and made no tie of THAT STANDS (let_by), in this look or in its blind one, so a pair has one
        tie at the most; a pair put to it is in done under its name, and is not put to it again. Its ties are `fresh` 2, which all that decides reads as 1 (over nought) and the log alone as its own.
        THE PURSE pays for what it paid for before, AT_PLACE a place at the most, so that it ends no check and no round sooner than it did; what is asked beyond that is counted (past). Where it is empty nothing is asked, as before, and that is counted too (cut) -> how many were asked of SIFT"""
        todo = {(a, i, b, j) if (a, i) < (b, j) else (b, j, a, i) for a, i, b, j in pairs}; left, n = s.left, 0
        if left > 0:
            s.left = len(todo) + 1; n = s.compare(todo, 1, len(todo)); s.left = left - min(n, AT_PLACE, left); s.past += n - min(n, AT_PLACE, left)
        else:
            s.cut += len(todo - s.done)
        t = lambda a, i: float(s.W[a]["t"][i]); tied = set(zip(*(s.Z[k].tolist() for k in ("wa", "ta", "wb", "tb")))) if s.Z is not None else set(); more = sorted(y for y in todo if y in s.done and (*y, s.beside.key) not in s.done and (y[0], t(*y[:2]), y[2], t(*y[2:])) not in tied)      # noqa: E731
        s.done |= {(*y, s.beside.key) for y in more}; s.given |= set(more); s.let_by(more, s.also(more), 2); return n

    def ties(s):
        """All that stands of them once the jury has asked each of the others near by"""
        Z = s.Z if s.Z is not None else dict(PT.table(s.W, [], []), fresh=np.zeros(0, int)); first = TS.numbered(s.P)[0]; part = [np.array([first[w] + np.searchsorted(s.P[w]["bounds"], t) for w, t in zip(Z["w" + e], Z["t" + e])], int) for e in "ab"]
        ok = PT.jury(Z, part, s.K)[0] & (part[0] != part[1]); return {k: v[ok] for k, v in Z.items()} | dict(walks=np.array([x["id"] for x in s.W], str))

    def few(s, of):
        """Of photos in order, one each THIN m or THIN_DEG"""
        out = []
        for a, i in of:
            if not out or out[-1][0] != a or np.linalg.norm(s.W[a]["C"][i] - s.W[a]["C"][out[-1][1]]) > THIN or s.W[a]["R"][i][:, 2] @ s.W[a]["R"][out[-1][1]][:, 2] < math.cos(math.radians(THIN_DEG)):
                out.append((a, i))
        return out

    def order(s, Q, D):
        """How alike, photo by photo; two cameras tipped 45 degrees apart cannot see the same marks (down is known in every walk)"""
        V = likeness([s.L[a][i][1] for a, i in Q], [s.L[b][j][1] for b, j in D], int(s.K["jobs"])); tip = lambda x: np.array([s.tip[a][i] for a, i in x])  # noqa: E731
        return np.where(np.abs(tip(Q)[:, None] - tip(D)[None]) > 45, -np.inf, V)

    def picker(s, T, at):
        """IS THE PICKING ANY BETTER THAN BY LOT? Asked of what is known: photos of walks that stand, which are tied already. Under twice what the lot finds: the lot it is, and it is said"""
        D = s.few(s.of(at)); walk = TS.numbered(s.P)[1]; Q, want = {}, []; row = {}
        for x, y, tx, ty in (("a", "b", "ta", "tb"), ("b", "a", "tb", "ta")):
            for p, q, t, u in zip(T["p" + x], T["p" + y], T[tx], T[ty]):
                if p in at and q in at and walk[p] != walk[q] and len(s.W[walk[p]]["t"]):
                    a, b = walk[p], walk[q]; i = int(np.abs(s.W[a]["t"] - t).argmin())
                    if s.L[a][i] is not None:
                        want.append((Q.setdefault((a, i), len(Q)), b, u))
        if len(want) < 20 or len(D) < 3 * BY_LOOKS:
            s.lot = False; s.say(f"  the picking by likeness: too few known ties to try it on ({len(want)}): taken on trust."); return
        keep = set(np.random.default_rng(0).choice(len(Q), min(len(Q), 150), replace=False).tolist()); row = {x: k for k, x in enumerate(x for x, n in Q.items() if n in keep)}; V = s.order(list(row), D); ids = {n: x for x, n in Q.items()}; walks = np.array([b for b, _ in D]); times = np.array([s.W[b]["t"][j] for b, j in D]); hit = by = n = 0
        for k, b, u in want:
            if k in keep:
                v = np.where(walks == ids[k][0], -np.inf, V[row[ids[k]]]); top = np.argsort(-v)[:BY_LOOKS]; right = (walks == b) & (np.abs(times - u) < 2.5); hit += right[top].any(); m = int((walks != ids[k][0]).sum()); by += 1 - (1 - right.sum() / max(1, m)) ** BY_LOOKS; n += 1
        s.lot = bool(hit < 2 * by); s.say(f"  the picking by likeness, tried on {n} known ties: the photo is among the {BY_LOOKS} likeliest for {100 * hit / n:.0f}%, by lot for {100 * by / n:.0f}%" + (": NO BETTER THAN THE LOT, which picks instead." if s.lot else "."))

    def blind(s, lost, down, seed=0):
        """Each photo of the stretches `lost` against the likeliest of those of `down` -> how many pairs"""
        D, r = s.few(s.of(down)), np.random.default_rng([seed, 7]); Q = [x for p in lost for x in s.of([p])]; out = []
        if not D or not Q:
            return 0
        V = s.order(Q, D) if not s.lot else r.uniform(size=(len(Q), len(D))).astype(np.float32)
        for k, (a, i) in enumerate(Q):
            took, n = [], {}
            for j in np.argsort(-V[k]):
                b, x = D[j]
                if len(took) >= BY_LOOKS or not np.isfinite(V[k, j]):
                    break
                if n.get(b, 0) < ONE_WALK and all(b != c or abs(s.W[b]["t"][x] - s.W[c]["t"][y]) > 2 for c, y in took):
                    took.append((b, x)); n[b] = n.get(b, 0) + 1
            out += [(a, i, b, x) for b, x in took + [D[j] for j in r.integers(0, len(D), BY_LOT)]]
        return s.compare(out, 0, s.left / 2)                # (half of what is left at the most: the places have to be asked too)

    def near(s, p, M, at):
        """Photos of stretch p, put down by M, with those of the others that then stand near and look the same way, as the usual laying picks them -> how many pairs"""
        from scipy.spatial import cKDTree
        K = s.K; put = lambda a, i, m: (spin(s.W[a]["C"][i, :2], m[0]) * m[3] + np.array(m[1:3]), np.c_[spin(s.W[a]["R"][i][:, :2, 2], m[0]), s.W[a]["R"][i][:, 2, 2]]); i = np.array([x[1] for x in s.of([p])], int); out = []  # noqa: E731
        if not len(i):
            return 0
        a = s.of([p])[0][0]; X, F = put(a, i, M)
        for b in range(len(s.W)):
            D = [(q, np.array([x[1] for x in s.of([q])], int)) for q in at if q != p and q in s.part[b]]; D = [(q, j) for q, j in D if len(j)]
            if not D:
                continue
            j = np.concatenate([j for _, j in D]); Y, G = (np.concatenate(v) for v in zip(*(put(b, j_, at[q]) for q, j_ in D))); tree = cKDTree(Y + 3 * G[:, :2])
            for k, c in enumerate(tree.query_ball_point(X + 3 * F[:, :2], K["near"])):
                c = np.array(c, int); w = G[c] @ F[k] if len(c) else np.zeros(0); c, w = c[w > math.cos(math.radians(K["facing"]))], w[w > math.cos(math.radians(K["facing"]))]; took = []
                for z in c[np.argsort(np.linalg.norm(Y[c] - X[k], axis=1) / 1.5 + np.degrees(np.arccos(np.clip(w, -1, 1))) / 20)]:
                    if all(abs(s.W[b]["t"][j[z]] - s.W[b]["t"][q]) > 2 for q in took):
                        took.append(int(j[z]))
                    if len(took) >= K["each"]:
                        break
                out += [(a, int(i[k]), b, q) for q in took]
        return s.compare(out, 1, AT_PLACE) if s.beside is None else s.named(out)


def read_photos(walks, P, K, say=TS.say):
    """[(raw, photos, grids)], a walk each, in the order of P -> Photos, every photo's marks read"""
    by = {os.path.basename(os.path.normpath(w[0])).replace("raw-", ""): w for w in walks}; W, L = [], []
    for p in P:
        try:
            x = PT.read_walk(*by[p["id"]], K)
        except Exception as e:                              # (one walk that cannot be read does not lose the others)
            say(f"  walk {p['id']}: its photos cannot be read ({type(e).__name__})."); x = dict(id=p["id"], t=np.zeros(0))
        W.append(x); L.append(PT.shared(PT.look, x["jobs"], int(K["jobs"])) if len(x["t"]) else [])
    return Photos(P, W, L, K, say)


# ---------------------------------------------------------------- the look itself

def seek(P, at, how, T1, shots, S=None, lost=None, say=TS.say, rounds=ROUNDS):
    """Ask for every stretch not in `at` (or only for `lost`), round after round. at: {stretch: (theta, tx, ty, size)}, not moved. T1: the ties there are already (ties_of's). shots: Photos, or what the self-test puts in its place.
    -> at, how, what was said of each. The ties found are in shots; taken() over them and T1 says the same again"""
    walk = TS.numbered(P)[1]; new, now, V = list(at), dict(at), {}; lost = [p for p in walk if p not in at and len(shots.of([p])) >= PHOTOS_LEAST] if lost is None else lost
    both = lambda: _join(T1, TS.ties_of([shots.ties()], P))  # noqa: E731
    for r in range(rounds):
        want = [p for p in lost if p not in now]
        if not want or not new:
            break
        n = shots.blind(want, new, r); T = both(); m = 0; V = taken(P, S, T, at, how)[2]
        for p in want:                                      # the best place, and the next best, asked the same number of photos
            v = V.get(p) or {}
            for M in (v.get("M"), v.get("other")):
                if M is not None and (v["n"] > 1):
                    m += shots.near(p, M, {q: x for q, x in now.items() if q != p})
        was = now; now, h, V = taken(P, S, both(), at, how); new = [p for p in now if p not in was]
        say(f"  round {r + 1}: {len(want)} stretches asked, {n:,} pairs of photos with no place known and {m:,} where they were then said to lie; {len(new)} more stand.")
    return now, how if not V else h, V


def _join(*T):
    out = {k: np.concatenate([t[k] for t in T]) for k in T[0] if k != "bunch"}
    out["bunch"] = np.unique(np.stack([out["pa"], out["pb"], np.floor(out["ta"] / 10), np.floor(out["tb"] / 10)], 1), axis=0, return_inverse=True)[1].ravel() if len(out["pa"]) else np.zeros(0, int); return out


def proved(P, at, how, T1, shots, say=TS.say, only=None):
    """A CHECK THAT NEEDS NO CORNER: walks that stand are asked one at a time as if they did not, by the second look alone: the best tied, the LEAST tied (the likeliest to be wrong), then the rest, till BACK of them have come back where they stand.
    One refused says nothing, and is said to. only: these walks and no others (what hangs on one alone wants that very one asked). The ties found so far are kept.
    ELSEWHERE counts only by all the bars. BACK, where the vote alone puts it there and FRESH bunches of the photos asked there agree, will do too: those bars refuse one right walk in several (it was refused with 18 bunches, 0.4 ft from its place), and what is asked here is
    whether this can find a walk at all. What hangs on a walk alone wants it back by all the bars.
    -> True: one at least came back, and none elsewhere; False: one came back somewhere else, or none at all: NOT CHECKED (with `only`: only the former); and the walks that came back by all the bars"""
    first, walk, _ = TS.numbered(P); n = {}; ok, again, near = True, set(), set()
    for p in at:
        n[walk[p]] = n.get(walk[p], 0) + how.get(p, 0)
    if len(n) < 3:
        say("  THE CHECK by walks that stand: fewer than three do, so none can be asked of the others: NOT CHECKED."); return False, again
    best = sorted(n, key=lambda i: (-n[i], i)); kept, left = (shots.Z, shots.done), shots.left; shots.left = shots.check
    for i in (best[:1] + best[-1:] + best[1:-1]) if only is None else only:
        if shots.left < CHECK / 10:
            say("  THE CHECK: no more photos may be compared for it."); break
        rest = {p: M for p, M in at.items() if walk[p] != i}; mine = [p for p in at if walk[p] == i]; shots.new(); none = {k: v[:0] for k, v in T1.items()}; V = seek(P, rest, {p: how[p] for p in rest}, none, shots, None, mine, lambda s: None, 1)[2]; far = []
        for p in mine:
            v = V.get(p)
            if v and v["M"] and (not v["why"] or (not v["vote"] and v["fresh"] >= FRESH)):
                c = _middle(P, first, walk, p); e = np.linalg.norm(spin(c, v["M"][0]) * v["M"][3] + v["M"][1:3] - spin(c, at[p][0]) * at[p][3] - at[p][1:3]); far.append((float(e), abs(math.degrees(wrap(v["M"][0] - at[p][0]))), not v["why"]))
        right = [e < SAME and a < SAME_DEG for e, a, _ in far]; ok &= all(g for g, x in zip(right, far) if x[2]); near |= {i} if far and all(right) else set(); again |= {i} if any(x[2] for x in far) and all(right) else set()
        say(f"  THE CHECK: walk {P[i]['id']}, which stands, asked as if it did not: " + ("refused, which says nothing." if not far else "; ".join(f"{e * FT:.1f} ft and {a:.1f} degrees from where it stands" + ("" if x else " by the vote, though not by all the bars") for e, a, x in far) + "."))
        if not ok or (only is None and len(near) >= BACK):
            break
    shots.check, shots.left, (shots.Z, shots.done) = shots.left, left, kept
    if only is None and ok:
        say(f"  THE CHECK: {len(near)} walks came back where they stand, {len(again)} of them by all the bars." if near else "  THE CHECK SAYS NOTHING: not one walk that stands was found again at all. NOT CHECKED."); ok = bool(near)
    return ok, again


def search(P, at, how, T1, shots, S=None, say=TS.say):
    """THE WHOLE LOOK: the check, the asking, the check of any walk that something hangs on alone, and the decision with all of it known -> at, how, what was said of each, the walks found again. Nothing taken: at, how, {}, and shots left with no tie"""
    ok, again = proved(P, at, how, T1, shots, say)
    if ok:
        V = seek(P, at, how, T1, shots, S, say=say)[2]; hung = {v["one"] for v in V.values() if v.get("one") is not None and not v["why"]} - again
        if hung:
            ok, more = proved(P, at, how, T1, shots, say, sorted(hung)); again |= more
    if not ok:
        shots.new(); say("NOTHING OF THE SECOND LOOK IS TAKEN ON THIS LOT: a walk that stands was found again somewhere else, or none was found again at all."); return dict(at), how, {}, set()
    return *taken(P, S, _join(T1, TS.ties_of([shots.ties()], P)), at, how, again), again


def found_again(files, P):
    """The walks the check found again where they stand, as second.npz has them (none, if it does not say)"""
    ids = {x for f in files if "checked" in f for x in str(f["checked"]).split(",")}; return {i for i, W in enumerate(P) if W["id"] in ids}


def look(out, starts, ties, walks, say=TS.say, K=None):
    """-> second.npz, or None: nothing placed to look in"""
    t0 = time.time(); K = K or dict(PT.KNOBS); P = [p for p in (TS.read(w[0]) for w in walks) if p]; first, walk, secs = TS.numbered(P); S = TS.by_trails(P, starts); T = TS.ties_of([ties], P); at, how, *_ = TS.first_look(P, T, S, first, walk, secs); again = set()
    say(f"A SECOND LOOK (NEW RULE of 2026-12-26, off by default) for the {len(walk) - len(at)} of {len(walk)} stretches the first left out, {sum(v for p, v in secs.items() if p not in at) / 60:.0f} of {sum(secs.values()) / 60:.0f} minutes:")
    shots = read_photos(walks, P, K, say); say(f"  {sum(len(x['t']) for x in shots.W):,} photos read again, {time.time() - t0:.0f} s.")
    if at:
        shots.picker(T, at); V, again = search(P, at, how, T, shots, S, say)[2:]; told(P, S, V, say) if V else None
    else:
        say("Nothing stands to look in.")
    Z = shots.ties(); tmp = f"{out}.part.npz"; np.savez_compressed(tmp, wild=0., asked=0, checked=np.array(",".join(P[i]["id"] for i in sorted(again))), **Z); os.replace(tmp, out)
    say(f"THE SECOND LOOK'S TIES: {len(Z['wa']):,}, {int(Z['fresh'].sum()):,} of them by photos asked at a place, of {MOST - shots.left:,} pairs, and {CHECK - shots.check:,} more for the check; {time.time() - t0:.0f} s."); return Z


# ---------------------------------------------------------------- the self-test

def _shots(Y, seed=0, lot=None, moved=None, every=2., season=None, say=lambda s: None):
    """What photo_ties.py would read of the made-up walks (trail_start._yard), WITH THE MARKS THEMSELVES made up: a lot strewn with marks, each looking its own way from each of eight sides, seen through every walk's own camera where it truly
    stood, under as many again of a few hundred kinds that are all alike (grass, bark). So the picking, the matching and the places are the real ones. lot: {walk: (metres it is moved, how wide)}: that walk was taken on ANOTHER lot, but for one
    thing so wide through that is the same. moved: {walk: (metres, how wide)}: a thing so wide had been moved before that walk. season: {walk: kinds it sees}: two walks with no kind in common share no mark (each of the two kinds is as thick as all of it otherwise)"""
    r = np.random.default_rng(900 + seed); X = np.concatenate([t[1][::20] for t in Y.truth]); lo, hi = X[:, :2].min(0) - 7, X[:, :2].max(0) + 7; m = int(np.prod(hi - lo) * (10 if season else 5)); g = np.c_[r.uniform(lo, hi, (m, 2)), np.where(r.uniform(size=m) < .35, 0, r.uniform(0, 2.6, m))]
    there = Y.truth[4][1][:, :2]; k0 = len(there) // 2; far = [v[0] for v in (lot or {}).values() if v[1]]; here = Y.truth[0][1][:, :2]; j = int(np.abs(np.linalg.norm(here - there[k0], axis=1) - far[0]).argmin()) if far else 0
    go = lambda X, i: math.atan2(*(X[min(i + 40, len(X) - 1)] - X[max(i - 40, 0)])[::-1])  # noqa: E731
    spot, wide = here[j] if far else there[k0], max([v[1] for v in {**(lot or {}), **(moved or {})}.values()] + [0])
    if wide:                                                # (the thing itself is thick with marks, so it ties well: a shed, not a patch of grass)
        q, a = wide / 2 * np.sqrt(r.uniform(size=int(20 * wide ** 2))), r.uniform(0, 2 * np.pi, int(20 * wide ** 2)); g = np.r_[g, np.c_[spot + np.c_[q * np.cos(a), q * np.sin(a)], r.uniform(0, 2.6, len(q))]]; m = len(g)
    g[:, 2] += TS.WG._ground(g[:, 0], g[:, 1])
    look = lambda n: r.gamma(.5, 40, (n, 128)).astype(np.float32); own, strange = look(8 * m).reshape(m, 8, 128), look(8 * m).reshape(m, 8, 128); kind = r.integers(0, 2, m); grass = look(300); lens = np.array([450., 450, 240, 320]); K = dict(PT.KNOBS); W, L = [], []  # noqa: E731
    for i, p in enumerate(Y.T):
        t = np.arange(p["t"][0] + 2, p["t"][-1] - 2, every); k = np.unique(np.searchsorted(p["t"], t)); at = np.stack([np.interp(p["t"][k], Y.truth[i][0], Y.truth[i][1][:, c]) for c in range(3)], 1); th = np.interp(p["t"][k], Y.truth[i][0], np.broadcast_to(Y.truth[i][2], len(Y.truth[i][0]))); G, D, rot = g.copy(), own, 0.
        near = np.linalg.norm(g[:, :2] - spot, axis=1)
        if lot and i in lot:                               # (all of its own lot is strange but the one thing, which stands on this walk's way there, and so far off, turned as the way turns, on the first walk's here)
            d, wide = lot[i]; q = near < wide / 2; D = np.where(q[:, None, None], own, strange); rot = np.where(q, go(there, k0) - go(here, j), 0.); G[q, :2] = spin(g[q, :2] - spot, rot[q]) + there[k0]
        if moved and i in moved:
            d, wide = moved[i]; G[near < wide / 2, 0] += d
        C, R, marks = np.c_[p["cs"][k], p["C"][k, 1]], PT.AX @ p["R"][k] @ np.diag([1., -1, -1]), []
        for c in range(len(k)):
            v = np.c_[spin(G[:, :2] - at[c, :2], -th[c]), G[:, 2] - at[c, 2]]; q = v @ R[c]; z = np.maximum(q[:, 2], .1); uv = np.stack([q[:, 0] / z * 450 + 240, q[:, 1] / z * 450 + 320], 1); h = np.linalg.norm(v, axis=1)
            see = np.flatnonzero((q[:, 2] > .5) & (h < 6.5) & (uv > 0).all(1) & (uv < [480, 640]).all(1) & (r.uniform(size=m) < .6) & np.isin(kind, list(season.get(i, (0, 1)) if season else (0, 1)))); side = np.floor(((np.arctan2(*(G[see, :2] - at[c, :2]).T[::-1]) - (rot[see] if np.ndim(rot) else 0.)) % (2 * np.pi)) / (2 * np.pi) * 8).astype(int) % 8; n = len(see)
            d = np.concatenate([D[see, side] * np.exp(r.normal(0, .35, (n, 128))), grass[r.integers(0, 300, 150)] * np.exp(r.normal(0, .25, (150, 128)))]); d = np.clip(np.round(512 * d / np.linalg.norm(d, axis=1, keepdims=True)), 0, 255).astype(np.uint8)
            zz = h[see] * (1 + r.normal(0, .01)) * (1 + r.normal(0, .02, n)); zz[r.uniform(size=n) < .5] = np.nan; marks.append((np.r_[uv[see] + r.normal(0, .8, (n, 2)), r.uniform(0, [480, 640], (150, 2))].astype(np.float32), d, np.r_[zz, np.where(r.uniform(size=150) < .5, r.uniform(1, 6, 150), np.nan)].astype(np.float32), None))
        W.append(dict(id=p["id"], t=p["t"][k], C=C, R=R, lens=np.tile(lens, (len(k), 1)), wh=np.tile([480., 640.], (len(k), 1)), bounds=p["bounds"], place=np.zeros((len(k), 3)), way=np.zeros((len(k), 3)), turn=np.zeros(len(k)), size=np.ones(len(k)))); L.append(marks)
    return Photos(Y.T, W, L, K, say)


def selftest():
    import json
    import shutil
    import tempfile
    t0 = time.time(); quiet = lambda s: None; r = np.random.default_rng(3); sec = lambda: f"{time.time() - t0:.0f} s"  # noqa: E731
    # 1. THE DECISION BY ITSELF: a stretch 60 ft long, 24 bunches of it tied to one that stands. Right; and all it must say no to
    def ties(at=lambda P, k: 0 * P, n=24, long=9., fresh=.5, far=lambda M: (1., 2.), turn=0., up=lambda k: 0. * k, alone=False, **more):  # noqa: E306
        k = np.repeat(np.arange(n), 3); P = np.c_[(k / max(1, n - 1) * 2 - 1) * long, r.uniform(-1, 1, len(k))]; X = spin(P, .5) + [3., 4.] + r.normal(0, .05, P.shape) + at(P, k); new = k % 2 < 2 * fresh
        T = dict(pa=np.ones(len(k), int), pb=0 * k if alone else 2 * (k // 3 % 2), ta=10. * k + 1, tb=10. * k + 1, Pa=P, Pb=X, turn=.5 + math.radians(turn) + r.normal(0, .01, len(k)), sd=np.zeros((len(k), 3)), up=up(k) + r.normal(0, .05, len(k)), fresh=new.astype(int)); return judged(_join(T), 1, {0: (0., 0., 0., 1.), 2: (0., 0., 0., 1.)}, 1., far, **more)
    v = ties(); assert not v["why"] and np.linalg.norm(np.array(v["M"][1:3]) - [3, 4]) < .1 and abs(v["M"][0] - .5) < .02 and v["n"] == 24 and v["other"] is None, v
    half = lambda d: lambda P, k: np.where((k % 5 < 2)[:, None], [d, 0.], 0.)  # noqa: E731  (two bunches in five say a place so far off, all along)
    no = dict(five=ties(half(1.65)), six=ties(half(1.83)), forty=ties(half(12.2)), one=ties(long=3.), asked=ties(fresh=0.), few=ties(n=3), lone=ties(n=5, long=12., far=lambda M: None), off=ties(n=5, long=12., far=lambda M: (12.2, 3.)), turned=ties(n=5, long=12., far=lambda M: (3., 28.)), wide=ties(long=6.5, far=lambda M: None), bent=ties(lambda P, k: spin(P, .59) - spin(P, .5), long=12., far=lambda M: None),
              three=ties(half(1.05)), four=ties(half(1.3)), lot=ties(n=8, long=12., far=lambda M: (91., 3.)), round=ties(n=8, long=12., far=lambda M: (9., 170.)), twist=ties(turn=5.5), high=ties(up=lambda k: 1.83 * (k % 2)), leap=ties(leap=lambda M: 7.), hung=ties(alone=True, checked={5}))
    for k, s in (("five", "another place"), ("three", "ft from the one"), ("four", "ft from the one"), ("lot", "neither is taken"), ("round", "neither is taken"), ("twist", "are turned"), ("high", "higher or lower"), ("leap", "while it was lost"), ("hung", "on one walk alone"), ("six", "somewhere else"), ("forty", "somewhere else"), ("one", "one thing"), ("asked", "photos asked there"), ("few", "say one thing"), ("lone", "no trail"), ("off", "no trail"), ("turned", "no trail"), ("wide", "within 45 ft"), ("bent", "are turned 5 degrees")):
        assert s in no[k]["why"], (k, no[k])
    assert not ties(n=5, long=12.)["why"] and not ties(n=8, long=12., far=lambda M: None)["why"] and not ties(long=6.5)["why"] and no["forty"]["other"] is not None and not ties(alone=True, checked={0})["why"] and not ties(up=lambda k: .3 * (k % 2), leap=lambda M: 2.)["why"]
    print(f"  1. the decision: a place borne out is taken; 3.4, 4.3, 5.4, 6 and 40 ft off with two bunches in five, 300 ft or half a turn from its trail, half its ties 6 ft higher, a leap of 23 ft while the phone was lost, hung on one walk the check has not found again, one thing, no photo asked there, too few, no trail or one far off, 40 ft of it with no trail, ties turned otherwise than their places say: refused; {sec()}", flush=True)
    with tempfile.TemporaryDirectory() as D:
        Y = TS._yard(D); P, six = Y.T, Y.six; first, walk, secs = TS.numbered(P); of = lambda i: [p for p in walk if walk[p] == i]; [TS.blind(d) for d in Y.raw]; TS.start(f"{D}/plan-trail", f"{D}/frame.json", Y.raw, say=quiet); os.remove(f"{D}/plan-trail/4/onref.json"); S = TS.by_trails(P, f"{D}/plan-trail")  # noqa: E731
        # 1b. AN ERROR OF THE FIRST LOOK IS NOT HANDED ON (ties as they would be found; the truth known): the third walk stands 5 ft wrong, two in three of its ties to the first two saying so (a thing moved); the fourth is tied to it alone; the fifth to all, rightly
        F = Y.found("was", 4.5, 55, 99, .3, wild=0., seed=7); F["fresh"] = np.ones(len(F["wa"]), int); F = TS.some(F, np.maximum(F["wa"], F["wb"]) < 5); F = TS.some(F, ~((F["wa"] == 3) | (F["wb"] == 3)) | (F["wa"] == 2) | (F["wb"] == 2)); true = {}
        for p, i in walk.items():
            k = np.flatnonzero(P[i]["part"] == p - first[i]); q, d, _ = TS.WG.rigid(P[i]["cs"][k], np.stack([np.interp(P[i]["t"][k], Y.truth[i][0], Y.truth[i][1][:, c]) for c in (0, 1)], 1), soft=.3); true[p] = (q, *d, 1.)
        p3, p4 = of(2)[0], of(3)[0]; stand = {p: M for p, M in true.items() if walk[p] < 3}; right = taken(P, None, TS.ties_of([F], P), stand, {p: 9 for p in stand}); wrong = {k: np.array(v) for k, v in F.items()}; to = lambda i, t: np.interp(t, Y.truth[i][0], np.broadcast_to(Y.truth[i][2], len(Y.truth[i][0])))  # noqa: E731
        for m in np.flatnonzero((F["wb"] == 2) & (F["wa"] < 2)):
            if int(F["tb"][m] / 10) % 3:
                wrong["Pb"][m, :2] -= spin(np.array([1.6, 0.]), -to(2, F["tb"][m]))
        stand[p3] = (true[p3][0], true[p3][1] + 1.6, *true[p3][2:]); bad = taken(P, None, TS.ties_of([wrong], P), stand, {p: 9 for p in stand}); here = lambda now, p: float(np.linalg.norm(spin(_middle(P, first, walk, p), now[p][0]) + now[p][1:3] - spin(_middle(P, first, walk, p), true[p][0]) - true[p][1:3]))  # noqa: E731
        blind = _laid(P, None, TS.ties_of([wrong], P), stand, {p: 9 for p in stand}, None, walk, first, {p: 1. for p in walk}); assert not right[2][p4]["why"] and here(right[0], p4) < .6 and "doubt" not in str(right[2]), right[2]
        assert here(blind[0], p4) > 1.2 and p4 not in bad[0] and bad[0][p3] == stand[p3] and bad[2][p3]["first"] and of(4)[0] in bad[0] and here(bad[0], of(4)[0]) < .6, (bad[2], here(blind[0], p4))
        assert taken(P, None, TS.ties_of([F], P), {p: M for p, M in true.items() if walk[p] < 3}, {p: 9 for p in stand}, {0, 1})[2][p4]["why"].startswith("it hangs on one walk alone") and right[2][p4]["one"] == 2
        # (and the other way round: the fifth saw one thing 5 ft along in the first two and not in the third, which stands rightly and has little else to say so: neither may be taken against the other)
        odd = {k: np.array(v) for k, v in TS.some(F, (np.maximum(F["wa"], F["wb"]) != 3) & ~((F["wa"] < 2) & (F["wb"] == 2) & (F["ta"] // 10 % 8 > 0)) & ~((F["wa"] == 2) & (F["wb"] == 4) & (F["ta"] // 10 % 4 > 0))).items()}; stand[p3], p5 = true[p3], of(4)[0]
        for m in np.flatnonzero((odd["wb"] == 4) & (odd["wa"] < 2)):
            i = odd["wa"][m]; odd["Pa"][m, :2] += spin(np.array([1.6, 0.]), -to(i, odd["ta"][m]))
        odd = TS.ties_of([odd], P); fooled = _laid(P, None, odd, stand, {p: 9 for p in stand}, None, walk, first, {p: 1. for p in walk}); both = taken(P, None, odd, stand, {p: 9 for p in stand}); assert here(fooled[0], p5) > 1.2 and p5 not in both[0] and "nobody can tell" in both[2][p5]["why"] and both[2][p3]["first"], (fooled[2], both[2])
        class Mute:                                         # (photos no two of which share a mark: snow, lawn)
            Z = None; done = set(); left = MOST; check = CHECK; new = blind = near = lambda s, *a: 0; of = lambda s, p: [0] * 99; ties = lambda s: dict(PT.table([], [], []), fresh=np.zeros(0, int), walks=np.array(six))  # noqa: E702,E731
        said = []; assert proved(P, true, {p: 9 for p in true}, TS.ties_of([F], P), Mute(), said.append) == (False, set()) and "SAYS NOTHING" in said[-1] and len(said) == 7 and search(P, true, {p: 9 for p in true}, TS.ties_of([F], P), Mute(), say=said.append)[2] == {}, said
        print(f"  1b. a walk the first look had 5 ft wrong, {bad[2][p3]['doubt'][1]} bunches against it and {bad[2][p3]['doubt'][0]} for: nothing may hang on it, and the one that hung on it alone is refused (without this {here(blind[0], p4) * FT:.1f} ft wrong); a new one {here(fooled[0], p5) * FT:.1f} ft wrong that speaks a right one down is refused with it; nothing found of any walk that stands: NOT CHECKED, nothing taken; {sec()}", flush=True)
        # 2. A CHAIN, WITH THE MARKS THEMSELVES: the fourth walk kept no trail; the fifth has three ties for a start; the sixth's trail is 40 ft out, and it shares marks with those two alone. The first look says of none of them where it is
        Z = Y.found("trail", 10, 40, 99, .10); two = np.flatnonzero((Z["wa"] == 4) | (Z["wb"] == 4))[3:]; k = np.ones(len(Z["wa"]), bool); k[two] = False; k &= (Z["wa"] != 5) & (Z["wb"] != 5); Z = TS.some(Z, k); np.savez(f"{D}/wide.npz", **Z)
        T = TS.ties_of([Z], P); at, how, _, out, *_ = TS.first_look(P, T, S, first, walk, secs); assert {walk[p] for p in at} == {0, 1, 2} and out == {3: "no start of its own"}, (at, out)
        said = []; shots = _shots(Y, season={0: (0,), 1: (0,), 2: (0,), 5: (1,)}, say=said.append); read = globals()["read_photos"]
        try:
            globals()["read_photos"] = lambda *a: shots; look(f"{D}/second.npz", f"{D}/plan-trail", f"{D}/wide.npz", [(d, d, "-") for d in Y.raw], said.append)
        finally:
            globals()["read_photos"] = read
        now = taken(P, S, TS.ties_of([Z, f"{D}/second.npz"], P), at, how, found_again([np.load(f"{D}/second.npz")], P))[0]; assert shots.lot is False and sum("asked as if it did not" in x and "refused" not in x for x in said) >= 2 and len(found_again([np.load(f"{D}/second.npz")], P)) >= 2, said
        n = TS.place(f"{D}/plan-placed", f"{D}/plan-trail", [f"{D}/wide.npz", f"{D}/second.npz"], Y.raw, say=said.append); G = TS.judge(D, "was", ["placed"], six, say=said.append, stretches=True)["placed"]; rounds = [s for s in said if s.startswith("  round")]
        assert n == 6 and not G["wrong"] and not G["wrong_parts"] and np.percentile(G["off"], 80) < 24 and "2 more stand" in rounds[0] and "1 more stand" in rounds[1] and any("which is outvoted" in s for s in said) and all(now[p] == at[p] for p in at), said
        # (and a stretch put 5 ft wrong is not hidden by the rest of its walk)
        o = TS.load(f"{D}/plan-placed/2/onref.json"); [w["M"].update(tx=w["M"]["tx"] + 1.5) for w in o["windows"] if w["c"] > np.interp(150, P[1]["t"], P[1]["odo"])]; os.makedirs(f"{D}/plan-off/2"); json.dump(o, open(f"{D}/plan-off/2/onref.json", "w")); [os.makedirs(f"{D}/plan-off/{x}") or open(f"{D}/plan-off/{x}/onref.json", "w").write(open(f"{D}/plan-placed/{x}/onref.json").read()) for x in six if x != "2"]
        w = TS.judge(D, "was", ["off"], six, say=said.append, stretches=True)["off"]["wrong_parts"]; assert len(w) == 1 and w[0].startswith("2 part 2 ") and "FAILS AT ONCE" in said[-1], (w, said[-1])
        # (AND WHAT THE CONTROL SAYS LITTLE OR NOTHING OF IS NOT PASSED OVER: it left the second walk's second stretch as the corners had it, and never placed the sixth. The stretch 20 ft wrong fails, 5 ft wrong it does not and no pass is told for it; nor for the sixth)
        os.rename(f"{D}/plan-was", f"{D}/plan-true"); os.makedirs(f"{D}/plan-was"); b2 = np.interp(150, P[1]["t"], P[1]["odo"])
        for x in six[:5]:
            o = TS.load(f"{D}/plan-true/{x}/onref.json"); [w.update(sd=None) for w in o["windows"] if x == "2" and w["c"] > b2]; os.makedirs(f"{D}/plan-was/{x}"); json.dump(o, open(f"{D}/plan-was/{x}/onref.json", "w"))
        got = []
        for far in (1.5, 6.1):
            o = TS.load(f"{D}/plan-placed/2/onref.json"); [w["M"].update(tx=w["M"]["tx"] + far) for w in o["windows"] if w["c"] > b2]; json.dump(o, open(f"{D}/plan-off/2/onref.json", "w")); g = TS.judge(D, "was", ["off"], six, say=said.append, stretches=True)["off"]; got.append((len(g["wrong_parts"]), g["untold_parts"], said[-1]))
        assert got[0][:2] == (0, ["2 part 2", "6 part 1"]) and "NO PASS IS TOLD FOR: 2 part 2, 6 part 1" in got[0][2] and got[1][0] == 1 and "FAILS AT ONCE" in got[1][2] and g["of"][:2] == (5, 5) and any("HAS NO PLACE FOR: 6 part 1 (4" in x for x in said), (got, g["of"], said[-4:])
        shutil.rmtree(f"{D}/plan-was"); os.rename(f"{D}/plan-true", f"{D}/plan-was")
        # WHAT CAME BY THEM GOES WITH THEM (the three tied well to one another, and to nothing that stands); and the first look alone places what it did
        x = TS.some(dict(np.load(f"{D}/second.npz")), (lambda z: (z["wa"] > 2) & (z["wb"] > 2))(np.load(f"{D}/second.npz"))); assert {walk[p] for p in taken(P, S, TS.ties_of([TS.some(Z, (Z["wa"] < 3) & (Z["wb"] < 3)), x], P), at, how)[0]} == {0, 1, 2} and len(x["wa"]) > 9, len(x["wa"])
        assert TS.place(f"{D}/plan-one", f"{D}/plan-trail", [f"{D}/wide.npz"], Y.raw, say=quiet) == 3
        print(f"  2. a walk with no trail, one with three ties, one 40 ft off its trail that shares marks with these two alone: {', '.join(s.strip()[:7] + s.split(';')[-1][:2] for s in rounds)} stand; {TS.pct_(G['off'])} in off; tied to one another alone, all three go; {sec()}", flush=True)
        # 3. WHAT IS KEPT BACK TO JUDGE BY NEITHER LOOK KEEPS: a control's ties in some spots; every tie of either file near one of them is out of the decision
        W = {x: P[i] for i, x in enumerate(six)}; C = Y.found("was", 4.5, 55, 2.5, .2, wild=0., seed=9); C = TS.some(C, np.linalg.norm(C["Pa"][:, :2] - np.median(C["Pa"][:, :2], 0), axis=1) < 6); np.savez(f"{D}/c.npz", **C); F = Y.found("placed", 4.5, 55, 2.5, .2, wild=0., seed=5); [np.savez(f"{D}/{q}.npz", **F) for q in ("found", "back")]; seen = []; real = TS.place
        try:
            TS.place = lambda plan, starts, files, dirs, say: seen.append(files) or real(plan, starts, files, dirs, say); TS.kept_back(f"{D}/found.npz", f"{D}/back.npz", f"{D}/plan-kept", f"{D}/plan-trail", [f"{D}/wide.npz", f"{D}/second.npz"], f"{D}/c.npz", Y.raw, say=said.append)
        finally:
            TS.place = real
        was = [int(TS.near_kept(np.load(f"{D}/{q}.npz"), C, W).sum()) for q in ("wide", "second")]; assert len(seen[0]) == 2 and min(was) > 0 and not any(TS.near_kept(z, C, W)[z["wa"] != z["wb"]].any() for z in seen[0]) and "fresh" in seen[0][1], was
        print(f"  3. of the spots kept back to judge by, {was[0]} ties of the first look and {was[1]} of the second go, and none is left in either; {sec()}", flush=True)
        # 4. WHAT MUST BE REFUSED: the fifth walk was taken on ANOTHER LOT, where one thing 39 ft through is the same as here and stands 40 ft along; the sixth on another altogether; for the fourth a thing 20 ft through had been moved 6 ft
        Z = Y.found("trail", 10, 40, 99, .10); Z = TS.some(Z, (Z["wa"] < 3) & (Z["wb"] < 3)); T = TS.ties_of([Z], P); at, how, *_ = TS.first_look(P, T, S, first, walk, secs); assert {walk[p] for p in at} == {0, 1, 2}
        shots = _shots(Y, 1, lot={4: (12.2, 12.), 5: (0., 0.)}, moved={3: (1.83, 6.)}); now, h, V = seek(P, at, how, T, shots, S, say=said.append); got = {walk[p] for p in now}; assert 4 not in got and 5 not in got and V[of(4)[0]]["n"] >= STRICT, {p: v["why"] for p, v in V.items()}
        np.savez(f"{D}/wide.npz", **Z); np.savez(f"{D}/second.npz", **shots.ties()); TS.place(f"{D}/plan-no", f"{D}/plan-trail", [f"{D}/wide.npz", f"{D}/second.npz"], Y.raw, say=quiet); G = TS.judge(D, "was", ["no"], six, say=quiet, stretches=True)["no"]; assert not G["wrong"] and not G["wrong_parts"], G
        print(f"  4. a walk of another lot with one thing 39 ft through like one here, 40 ft along: refused with {V[of(4)[0]]['n']} bunches for it ({V[of(4)[0]]['why']}); one of another lot altogether: refused; a thing moved 6 ft: the walk that saw it so is {'placed right' if 3 in got else 'refused'}; {sec()}", flush=True)
        # 5. THE CHECK BY WALKS THAT STAND (passed in 2): one of them put 5 ft wrong is caught, whoever is asked
        shots = _shots(Y, 2); two = sorted({walk[p] for p in at}, key=lambda i: -sum(how[p] for p in of(i)))[0]; assert not proved(P, {p: (M[0], M[1] + 1.5, *M[2:]) if walk[p] == two else M for p, M in at.items()}, how, T, shots, said.append)[0], said[-3:]
        print(f"  5. two walks that stand, asked as if they did not, came back where they stand (2); with one put 5 ft wrong it is said; {sec()}", flush=True)
    # 6. THE LAYING FROM THERE (walk_graph.py by_vote). Most of the upright things taken away, as on the real lots, the usual stiff solve: without the word it stands down, with it the walks are laid, nearer the truth; half of what a walk saw 4 ft along: stands down; one walk of the map not there by the vote: as without the word, to the last figure. Then paths that bend as
    # the first lot's do, the usual loose solve: what is not sure is put down with the rest, and says so by its file
    old, real = os.environ.get("TUNE_NEW"), TS.WG.read_walk

    def bare(*a, **k):
        x = real(*a, **k); S = x["S"]; m = ~S["up"] | (np.random.default_rng(4).uniform(size=len(S["t"])) < few); return dict(x, S={n: v[m] for n, v in S.items()})

    def lay(D, Y, on, word, F, name="laid"):
        os.environ["TUNE_NEW"] = word; np.savez(f"{D}/ties.npz", **F); g = f"{D}/g-{name}"; TS.WG.run(g, [(f"{D}/raw-{x}", None) for x in on], dict(TS.WG.KNOBS, votes=1., today=15., **knobs), say=quiet, ties=f"{D}/ties.npz")
        for x in on:
            os.makedirs(f"{D}/plan-{name}/{x}"); open(f"{D}/plan-{name}/{x}/onref.json", "w").write(open(f"{g}/graph-{x}.json").read())
        o = {x: TS.load(f"{g}/graph-{x}.json") for x in on}; G = TS.judge(D, "was", ["placed", name], Y.six, say=quiet); return TS.load(f"{g}/graph.json"), o, G["placed"]["off"], G[name]["off"], G[name]["wrong"]
    try:
        TS.WG.read_walk = bare
        for what, few, knobs, yard in (("down", .12, dict(bend=3., wander=.4, turn=.1), (1., (502, 402, 1201, 1202, 1203, 1206, 1207, 1208))), ("part", 1., dict(bend=0., wander=.65, turn=.14), (2.5,))):
            with tempfile.TemporaryDirectory() as D:
                Y = TS._yard(D, *yard); [TS.blind(d) for d in Y.raw]; TS.start(f"{D}/plan-trail", f"{D}/frame.json", Y.raw, say=quiet); TS.place(f"{D}/plan-placed", f"{D}/plan-trail", [Y.found("trail", 10, 40, 99, .10)], Y.raw, say=quiet)
                on = [x for x in Y.six if os.path.exists(f"{D}/plan-placed/{x}/onref.json")]; F = Y.found("placed", 4.5, 55, 2.5, .35, wild=.03, seed=5); f0, o0, p, a0, _ = lay(D, Y, on, "", F, "old"); f1, o1, p, a1, wrong = lay(D, Y, on, "secondlook", F, "new")
                laid = [x for x in on if o1[x]["by"] == TS.LAID]; still = [x for x in on if o1[x]["by"] == TS.PHOTOS]; assert f1["believe"] and not wrong and np.percentile(a1, 50) < .8 * np.percentile(p, 50) and np.percentile(a1, 80) <= np.percentile(a0, 80) + .5, (f1["why"], TS.pct_(p), TS.pct_(a0), TS.pct_(a1))
                assert all(w["sd"] is None for x in still for w in o1[x]["windows"]) and all(any(w["sd"] is not None for w in o1[x]["windows"]) for x in laid) and not any(o1[x].get("out") or o1[x].get("refused") for x in on)
                if what == "part":
                    assert len(still) > 1 and len(laid) > 1 and f1["sure_in"] < 1; print(f"  6. {TS.pct_(p)} in off by the vote, {TS.pct_(a0)} laid without the word, {TS.pct_(a1)} with it; {len(laid)} walks called laid, {len(still)} put down and not called so; {sec()}", flush=True); continue
                assert not f0["believe"] and laid == on; m = np.flatnonzero((F["wa"] != F["wb"]) & ((F["wa"] == 1) | (F["wb"] == 1))); m = m[F["Pa"][m, 0] < np.median(F["Pa"][m, 0])]; L = {k: np.array(v) for k, v in F.items()}; L["Pb"][m, 0] += 1.2 * np.where(F["wb"][m] == 1, 1, -1); fl = lay(D, Y, on, "secondlook", L, "lie")[0]; assert not fl["believe"], fl["why"]
                q = f"{D}/raw-{on[0]}/onref.json"; o = TS.load(q); json.dump(dict(o, by="corners"), open(q, "w")); (fa, oa, *_), (fb, ob, *_) = (lay(D, Y, on, w, F, n) for w, n in (("", "mixa"), ("secondlook", "mixb"))); [f.pop("seconds", None) for f in (fa, fb)]; assert fa == fb and oa == ob  # noqa: E702
                print(f"  6. {TS.pct_(p)} in off by the vote; without the word the laying stands down, with it {TS.pct_(a1)}; half of what one walk saw 4 ft along: stands down; one walk not there by the vote: the word changes nothing; {sec()}", flush=True)
    finally:
        TS.WG.read_walk = real; os.environ.pop("TUNE_NEW", None) if old is None else os.environ.update(TUNE_NEW=old)
    print("second_look: ok"); return 0


def main():
    a = sys.argv[1:]
    if a == ["--selftest"]:
        return selftest()
    if len(a) > 4 and a[0] == "look":
        w = [tuple(a[i + 1:i + 4]) for i in range(len(a)) if a[i] == "--walk"]
        if w and len(a) == 4 + 4 * len(w):
            look(a[1], a[2], a[3], w); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
