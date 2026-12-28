#!/usr/bin/env python3
"""
TWO QUESTIONS OF WHOLE ROOF EDGES, AND A SMALL THIRD (core session, 2026-12-28; docs/TWIN-TUNING.md 6.85 (14), which says before any run what each answer means). A bench diagnostic: it judges nothing, and no edge, rule or number of 6.85 is changed by it.
  1. WHAT THE CARRIED FEET ARE that stand far from the lidar's roof edge: every line that was carried, foot by foot, beside every edge the lidar has within 20 ft; and whether the 59 in are a distance at all.
  2. WHERE THE EDGE OF THE REST OF THE HELD WALL IS LOST: for every foot of building wall without an edge over it, the first thing that stops it.
  3. THE HEIGHT between walks: by pair, the signed middle and the spread, so that a walk out of place shows apart from scatter.

    python -I scan/tools/eave_why.py run <out.json> <made map's folder> <eave_carry.py's own words> [--kept <eave-carry-<run>.json>]
    python -I scan/tools/eave_why.py --selftest [loud]
It runs eave_carry.py's search again with the same words, for the kept file holds neither the photos nor the walls, and says whether what comes out is what that run kept.
The lidar is told beside, as a loose check: were it ten years old and wrong, nothing would be lost by this. The twin is only handed on. The log: counts, feet and inches, kinds, walks by number; no place. The out file holds places: private.
"""
import base64
import json
import math
import os
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_edges as EE  # noqa: E402

FT, IN, W_, H_, FAR = EC.FT, EC.IN, EC.W_, EC.H_, EC.FAR
# 1 (6.85 (14), written before any run)
LOOK, STEP = 20 * FT, 3 * FT                    # so far in and out the lidar's edges are looked for; a roof that drops so much from one square to the next has an edge there
HAS, HIGH, WITH, TALL = 10 * FT, 6 * FT, 24 * IN, 36 * IN      # "the lidar has an edge along it": within so much out and high. "It runs with it": the middle within 2 ft out and 3 ft high
SQUARE = .5                                     # the lidar roof's own square, m: a change of no more than that says nothing
WALL, BY = 6 * FT, 6 * FT                       # a held wall, another line, looked for so far beside
# 2
LOW, TOP, FOUR, APART = 6.5 * FT, 22 * FT, 4, 3 * FT           # the place of an edge over the ground and the photos it wants, as 6.85 (3) has them
LOOKS = ("not from outside within 60 ft", "the wall is not in the picture, or only what is over it", "in the picture only under 6.5 ft", "building to the picture's end: cut off", "another name stands there", "building goes on to 22 ft and past", "no clear end", "the name ends there")
CAUSES = ("under four laid photos from outside within 60 ft", "photos from there, and the wall is in the picture of under four", "in the picture, but nothing over 6.5 ft of it (nobody looked up)", "seen, and the picture ends while building still goes on (cut off at the top)", "another thing is named where the wall and its edge should be", "building goes on to 22 ft: a higher wall, a roof behind, or another building before it (NOT KNOWN which)", "seen, and no clear end of the name", "the name ends, but all looks are too low (under 1 in 2)",
          "no walk by itself has four such looks", "one walk alone has four such looks", "a piece of wall under 3 ft, never asked", "two walks looked, and neither has a line in its looks", "two walks looked, and the best line is 4 ft (5 asked)", "one walk alone has a line", "two walks have lines that do not agree", "two walks agree, told elsewhere or as a deck's foot")
SHORT = ("nobody outside it", "not in any picture", "nobody looked up", "cut off", "another thing named", "building to 22 ft", "no clear end", "looks too low", "too few by any one walk", "one walk alone", "a piece under 3 ft", "no line", "a line of 4 ft", "one walk's line alone", "lines disagree", "told elsewhere")
say, pc = EE.say, EE.pc
med = lambda v: float(np.median(v)) if len(v) else float("nan")  # noqa: E731
runs = lambda v: ", ".join(f"{k} {n}" for k, n in v if n) or "none"  # noqa: E731


# ---------------------------------------------------------------- 1. the lidar's roofs, beside a line

def heights(roof, q):
    """The lidar's roof over these places (.., 2), nan none: its own half-metre squares, as edges.py beside_roof reads them"""
    T, x0, n1, de, dn = roof; c, r = np.round((q[..., 0] - x0) / de).astype(int), np.round((n1 - q[..., 1]) / dn).astype(int); ok = (c >= 0) & (r >= 0) & (c < T.shape[1]) & (r < T.shape[0]); return np.where(ok, T[np.clip(r, 0, T.shape[0] - 1), np.clip(c, 0, T.shape[1] - 1)], np.nan)


def as_told(roof, P, n):
    """The measure of 6.84 and 6.85 again, foot by foot and SIGNED: straight across the line from 5 ft in to 5 ft out, the OUTERMOST roof square there is -> m the line lies out from it (nan none), and whether that square is the last one looked at: then the roof goes on past 5 ft, and the 59 in are where the looking stopped"""
    s = np.arange(-1.5, 1.51, .1); v = np.isfinite(heights(roof, P[:, None, :2] + s[None, :, None] * n[None, None, :2])); some = v.any(1); k = len(s) - 1 - v[:, ::-1].argmax(1); return np.where(some, -s[k], np.nan), some & (k == len(s) - 1)


def across(roof, P, n):
    """Straight across a line at each of its feet: of all places within 20 ft in or out where the lidar's roof ENDS, or drops by 3 ft and more, going outward (as an edge that faces the way this one does must), the nearest in place and height together -> by foot (m the line lies OUT from it, m it lies OVER it), nan none"""
    s = np.arange(-LOOK, LOOK + .01, .1); v = heights(roof, P[:, None, :2] + s[None, :, None] * n[None, None, :2]); a, b = v[:, :-1], v[:, 1:]; k = np.isfinite(a) & (~np.isfinite(b) | (np.nan_to_num(a) - np.nan_to_num(b) > STEP)); O = np.full((len(P), 2), np.nan)
    for i in range(len(P)):
        j = np.flatnonzero(k[i])
        if len(j):
            o, h = -(s[j] + .05), P[i, 2] - a[i, j]; m = np.hypot(o, h).argmin(); O[i] = o[m], h[m]
    return O


class Rim:
    """Every place where the lidar's roof ends or drops by 3 ft, whichever way it runs: to say whether the nearest one runs along a line or across it"""

    def __init__(s, roof):
        from scipy.spatial import cKDTree
        T, x0, n1, de, dn = roof; big = np.pad(T, 1, constant_values=np.nan); O = []
        for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            b = big[1 + dr:1 + dr + T.shape[0], 1 + dc:1 + dc + T.shape[1]]; r, c = np.nonzero(np.isfinite(T) & (~np.isfinite(b) | (np.nan_to_num(T) - np.nan_to_num(b) > STEP))); O.append(np.c_[x0 + (c + dc / 2) * de, n1 - (r + dr / 2) * dn, T[r, c]])
        s.p = np.concatenate(O); s.tree = cKDTree(s.p) if len(s.p) else None

    def by(s, P, d):
        """-> how far off (m, level) the nearest lies, and the degrees between its run (its own points within 5 ft) and the line's; nan none within 20 ft"""
        O = np.full((len(P), 2), np.nan)
        for i, x in enumerate(P if s.tree is not None else ()):
            r, k = s.tree.query(x)
            if r > LOOK:
                continue
            q = s.p[s.tree.query_ball_point(s.p[k], 5 * FT)][:, :2]; O[i, 0] = np.linalg.norm(s.p[k, :2] - x[:2])
            if len(np.unique(q, axis=0)) >= 3:
                t = np.linalg.svd(q - q.mean(0), full_matrices=False)[2][0]; O[i, 1] = math.degrees(math.acos(min(1., abs(t @ d[:2]) / np.linalg.norm(d[:2]))))
        return O


def smooth(v):
    """A running middle over 3 ft, for the lidar's squares are half a metre"""
    v = np.asarray(v, float); return np.array([np.nanmedian(v[max(0, i - 1):i + 2]) if np.isfinite(v[max(0, i - 1):i + 2]).any() else np.nan for i in range(len(v))])


def arm_word(known, arm):
    """What a carried stretch is beside the lidar's edges. known, arm: by foot (out, over), m, the arm's from the known part on -> the word (the numbers: 6.85 (14))"""
    has = np.isfinite(arm[:, 0]) & (np.abs(arm[:, 0]) <= HAS) & (np.abs(arm[:, 1]) <= HIGH)
    if has.sum() * 2 <= len(arm):
        return "the lidar has no edge along it"
    a, k = arm[has], known[np.isfinite(known[:, 0]) & (np.abs(known[:, 0]) <= HAS) & (np.abs(known[:, 1]) <= HIGH)]; o, h = med(a[:, 0]), med(a[:, 1]); k0 = med(k[:, 0])
    if abs(o) <= WITH:
        return "it runs with the lidar's edge" if abs(h) <= TALL else "it runs over or under the lidar's edge"
    if not len(k):
        return "the lidar has an edge beside it, and none by its known part"
    if abs(o - k0) <= (WITH if abs(k0) > WITH else SQUARE):
        return "beside the lidar's edge from its start (another edge)"
    v = np.r_[k0, smooth(np.where(has, arm[:, 0], np.nan))]; v = v[np.isfinite(v)]; step = np.abs(v[2:] - v[:-2]).max() if len(v) > 2 else abs(v[-1] - v[0]); return "it leaves the lidar's edge at a step" if step * 2 > np.abs(v - k0).max() else "it leaves the lidar's edge little by little"


FEET = ("on the lidar's edge", "over or under it", "beside it, over 24 in off", "the lidar has no edge by it")


def foot_word(a):
    """Each carried foot by itself, by the same numbers -> FEET's number"""
    o, h = np.abs(a).T; ok = np.isfinite(o); return np.where(ok & (o <= WITH), np.where(h <= TALL, 0, 1), np.where(ok & (o <= HAS) & (h <= HIGH), 2, 3))


def beside_line(P, n, d, y, feet):
    """Places against another line over these feet of it -> by place (m it lies out, over), nan where it does not run by within 6 ft and 10 ft high"""
    u = (P - y["a"]) @ y["d"]; q = y["a"] + u[:, None] * y["d"] - P; o = q @ n; k = (u >= min(feet) * FT) & (u < (max(feet) + 1) * FT) & (np.abs(o) < BY) & (np.abs(q[:, 2]) < 10 * FT) & (abs(y["d"] @ d) > .7); return np.where(k[:, None], np.c_[o, q[:, 2]], np.nan)


def stretches(L):
    """Which lines are one edge seen again: 3 ft and more of one within 2.5 ft of the other -> a number each. L: [(line, all its feet)]"""
    g = list(range(len(L)))
    for i, (x, f) in enumerate(L):
        for j in range(i):
            q = beside_line(EC.points(x, f), x["n"], x["d"], *L[j])
            if (np.abs(q) < 2.5 * FT).all(1).sum() >= 3:
                a, b = g[i], g[j]; g = [min(a, b) if v in (a, b) else v for v in g]
    return g


def past_corner(x, f, L):
    """How many other lines END at this one (within a foot of it and 2 ft of their own end, 20 degrees and more apart, as 6.85 step 8) at a place where this one goes on by more than 2 ft both ways"""
    n = 0; lo, hi = min(f) + 2, max(f) - 1
    for y, g in L:
        c = x["d"] @ y["d"]
        if y is x or abs(c) > math.cos(math.radians(20)):
            continue
        w = x["a"] - y["a"]; s = (c * (y["d"] @ w) - x["d"] @ w) / (1 - c * c); t = y["d"] @ w + c * s; p, q = x["a"] + s * x["d"], y["a"] + t * y["d"]; s, t = s / FT, t / FT; n += np.linalg.norm(p - q) <= FT and min(abs(t - min(g)), abs(t - max(g) - 1)) <= 2 and lo < s < hi
    return int(n)


def over(v):
    """The middle of what is known of these heights, in words"""
    v = v[np.isfinite(v)]; return f"{abs(med(v)) / IN:.0f} in {'over' if med(v) >= 0 else 'under'} it" if len(v) else "its height not told"


def inches(v):
    return "-" if not np.isfinite(v) else f"{abs(v) / IN:.0f} in {'out' if v >= 0 else 'IN'}"


def question_1(S, roof, cut):
    """Every borne line that was carried, one by one, and what the far feet are"""
    J = [(m, w, x, y) for m, ((w, x), y) in enumerate(zip(S["K"], S["R"])) if y["f"]]; cut("QUESTION 1: WHAT THE CARRIED FEET ARE. \"Out\" and \"IN\" are of the lidar's own edge, a loose check whose squares are half a metre; a line's two ways are \"one way\" and \"the other\".")
    if not J:
        cut("   No line was carried: nothing to ask."); return []
    L = [(x, sorted({*x["feet"], *y["f"]})) for _, _, x, y in J]; g = stretches(L); g = [sorted(set(g)).index(v) + 1 for v in g]; W, FB = S["W"], S["FB"]; rim = Rim(roof) if roof is not None else None; O = []; at = 0
    on = W["word"] == 1 if W is not None and len(W["Q"]) else np.zeros(0, bool); c1, beyond = S["c1"], np.array(S["beyond"], int)

    def ground(q):
        v = S["every"](q) if S["every"] else np.full(len(q), np.nan); return np.where(np.isfinite(v), v, S["lidar"](*q.T)) if S["lidar"] else v
    for i, (m, w, x, y) in enumerate(J):
        z, n, d, f = y["z"], x["n"], x["d"], np.array(y["f"]); P, Pk = EC.points(x, f), EC.points(x, x["feet"]); one = c1[at:at + len(f)]; past = beyond[at:at + len(f)]; at += len(f); j = f - z.fs[0]; nam, pie, gap = (y["sup"][:, j] & ~y["pieces"][:, j]).any(0), y["pieces"][:, j].any(0), np.isin(f, y["gaps"]); mine, F_, N_ = y["mine"][j], y["F"][j], y["N"][j]
        k_, a_ = (across(roof, q, n) if roof is not None else np.full((len(q), 2), np.nan) for q in (Pk, P)); told, end = as_told(roof, P, n) if roof is not None else (np.full(len(f), np.nan), np.zeros(len(f), bool)); r_ = rim.by(P, d) if rim else np.full((len(f), 2), np.nan); here = heights(roof, P[:, :2] + 5 * FT * n[:2]) if roof is not None else np.full(len(f), np.nan); hg = lambda q: med(q[:, 2] - ground(q[:, :2])) / FT  # noqa: E731
        cut(f"LINE {i + 1}, of walk {w + 1}, stretch {g[i]}: known {len(x['feet'])} ft, carried {sum(f > max(x['feet']))} and {sum(f < min(x['feet']))} ft; it rises {12 * abs(d[2]) / math.hypot(*d[:2]):.1f} in 12; its known part {hg(Pk):.1f} ft over the ground, " + (f"{inches(med(k_[np.isfinite(k_[:, 0]), 0]))} from the lidar's edge and {over(k_[:, 1])}" if np.isfinite(k_[:, 0]).any() else "no edge of the lidar's within 20 ft of it") + f"; past it stands {EE.NAMES[x['past']]}; other lines that end on it where it goes on (a corner passed): {past_corner(x, L[i][1], [q for q in L])}.")
        for way, (s, how) in enumerate(((f > max(x["feet"]), y["ends"][0]), (f < min(x["feet"]), y["ends"][1]))):
            s = np.flatnonzero(s)
            if not len(s):
                continue
            s = s if way == 0 else s[::-1]; A = a_[s]; word = arm_word(k_, A) if roof is not None else "the lidar's roofs are not here"; prof = [med(A[q:q + 3, 0][np.isfinite(A[q:q + 3, 0])]) for q in range(0, len(s), 3)]; wd = wt = None; v = []
            for p in P[s]:                       # (a wall that faces as the line does, straight in or out from this foot: how far IN it stands)
                r = W["Q"][on] - p[:2] if on.any() else np.zeros((0, 2)); k = np.flatnonzero((np.abs(r @ d[:2] / np.hypot(*d[:2])) < .75 * FT) & (W["N"][on] @ n[:2] > .5) & (np.abs(r @ n[:2]) < WALL)) if len(r) else []; b = k[np.abs(r[k] @ n[:2]).argmin()] if len(k) else None; v.append((-(r[b] @ n[:2]), W["top"][on][b] - p[2]) if b is not None else (np.nan, np.nan))
            v = np.array(v); has = np.isfinite(v[:, 0]); wd, wt = med(v[has, 0]), med(v[has, 1]); near = []
            for w2, y2, f2, c in [(a, b, b["feet"], "measured") for a, b in S["others"] if b is not x and a != w] + [(a, b, r["f"], "carried") for (a, b), r in zip(S["K"], S["R"]) if r["f"] and a != w]:
                near.append((c, beside_line(P[s], n, d, y2, f2)))
            if FB is not None and len(FB["Q"]):
                r = FB["Q"][None] - P[s][:, None, :2]; k = (np.abs(r @ d[:2] / np.hypot(*d[:2])) < .6 * FT) & (np.abs(r @ n[:2]) < BY) & (FB["N"] @ n[:2] > .5)[None]; h = FB["z"][None] - P[s][:, 2][:, None]; k &= np.abs(h) < 10 * FT; q = np.where(k, np.hypot(r @ n[:2], h), np.inf); b = q.argmin(1); near.append(("by names alone", np.where(np.isfinite(q.min(1))[:, None], np.c_[(r @ n[:2])[np.arange(len(s)), b], h[np.arange(len(s)), b]], np.nan)))
            best = [min(((np.hypot(*q[e]), c, *q[e]) for c, q in near if np.isfinite(q[e, 0])), default=None) for e in range(len(s))]; best = [b for b in best if b]; cls = [b[1] for b in best]
            O.append(dict(line=i + 1, known_line=m, walk=int(w), stretch=g[i], ft=len(s), once=int(one[s].sum()), end=int((end[s] & one[s]).sum()), word=word, off=A.tolist(), by_foot=[int(((foot_word(A) == c) & one[s]).sum()) for c in range(4)], ends=EC.points(x, f[s][[0, -1]]).round(3).tolist(), high=abs(med(A[np.isfinite(A[:, 1]), 1])), roof=med((P[s, 2] - here[s])[np.isfinite(here[s])]), past=past[s].tolist()))
            sure = np.isfinite(r_[s, 1]); up = P[s, 2] - here[s]; up = up[np.isfinite(up)]
            cut(f"   {('one way', 'the other')[way]}, {len(s)} ft ({int(one[s].sum())} told by no line before it), {hg(P[s[-1:]]):.1f} ft over the ground at its end: {word.upper()}{'' if roof is None else f" (over 24 in off it, or with none by it, at {int((foot_word(A) > 1).sum())} ft)"}. Off it every 3 ft: {', '.join(inches(q) for q in prof)}; {over(A[:, 1])}. As (13) measured it: " + ((f"{med(np.abs(told[s][np.isfinite(told[s])])) / IN:.0f} in" if np.isfinite(told[s]).any() else "nothing") + f", the looking ran out at {int(end[s].sum())} ft of it, none at {int((~np.isfinite(told[s])).sum())}" if roof is not None else "-") + f". The lidar's nearest edge of any way: {med(r_[s, 0][np.isfinite(r_[s, 0])]) / FT:.1f} ft off, " + (f"it runs {'along' if med(r_[s, 1][sure]) < 45 else 'ACROSS'} ({med(r_[s, 1][sure]):.0f} degrees)" if sure.any() else "its way not known") + (f"; 5 ft out from it the lidar still has a roof at {len(up)} ft of it, {abs(med(up)) / FT:.1f} ft {'under' if med(up) >= 0 else 'OVER'} the line." if len(up) else "; 5 ft out from it the lidar has no roof."))
            cut(f"      by names {int((nam[s] & ~pie[s]).sum())}, pieces {int((pie[s] & ~nam[s]).sum())}, both {int((nam[s] & pie[s]).sum())}, bridged {int(gap[s].sum())} ft; heard: its own walk alone {int(((mine[s] > 0) & (F_[s] == 1)).sum())}, others alone {int(((mine[s] <= 0) & (F_[s] > 0)).sum())}, both {int(((mine[s] > 0) & (F_[s] > 1)).sum())}, spoken against by a walk {int((N_[s] > 0).sum())}; " + (f"a held building wall by {int(has.sum())} ft of it, {abs(wd) / FT:.1f} ft {'in under it' if wd >= 0 else 'OUT before it'}, held to {abs(wt) / FT:.1f} ft {'under' if wt < 0 else 'over'} it" if has.any() else "no held building wall within 6 ft of it") + "; " + (f"another line by {len(best)} ft of it ({runs([(c, cls.count(c)) for c in ('measured', 'carried', 'by names alone')])}), {np.median([abs(b[2]) for b in best]) / IN:.0f} in out or in and {np.median([abs(b[3]) for b in best]) / IN:.0f} high off" if best else "no other walk's line within 6 ft") + f"; past it: {runs([(EE.NAMES[q], int((past[s] == q).sum())) for q in np.unique(past[s])])}; it stopped: {dict(end='it ends here', aside='it steps aside', dark='nobody can tell', reach='ran all 45 ft').get(how, how)}.")
    return O


def answer_1(S, roof, O, cut):
    """The far feet, told plainly"""
    if not O or roof is None:
        cut("1. NOT TOLD: " + ("no line was carried." if not O else "the lidar's roofs are not here.")); return {}
    P, n, k = np.c_[S["C"]["Q"], S["C"]["z"]], S["C"]["N"], np.flatnonzero(S["c1"]); q = [as_told(roof, P[i][None], n[i]) for i in k]; v, e = np.array([a[0] for a, _ in q]), np.array([b[0] for _, b in q], bool); t = np.abs(v[np.isfinite(v)]) / IN; half = lambda p: float(np.percentile(t, p)) if len(t) else float("nan"); tot = sum(o["once"] for o in O); r = dict(feet=len(k), end=int(e.sum()), told=[half(50), half(80)], inner=int((v > 1.45).sum())); whole = sum(np.isfinite(heights(roof, P[i, :2] + np.arange(0, 1.51, .1)[:, None] * n[i])).all() for i, b in zip(k, e) if b)  # noqa: E731
    cut(f"1. THE MEASURE ITSELF. (13)'s number again: " + (f"{half(50):.0f} / {half(80):.0f} in (50 / 80%) over {len(t)} ft" if len(t) else "no roof within 5 ft of any foot") + f". It looks straight across the line from 5 ft in to 5 ft out and takes the OUTERMOST roof square, whatever its height. At {r['end']} of the {len(k)} ft that square is the last one looked at" + (f": the lidar has a roof there, the same without a break at {whole} of them, and the 59 in say only where the looking stopped, not how far off an edge is" if r["end"] else "") + f"; at {r['inner']} ft the roof ends 5 ft in. {'SO THE 59 IS MADE BY THE MEASURE. ' if r['end'] * 2 >= max(1, len(t)) else 'SO THE MEASURE MAKES A PART OF IT, not its middle. ' if r['end'] else 'SO THE MEASURE MAKES NONE OF IT. '}" + (f"Without those {r['end']} ft: " + (EE.two(v[np.isfinite(v) & ~e], 1 / IN) + " in." if (np.isfinite(v) & ~e).any() else "none left.") if r["end"] else ""))
    F = [o for o in O if o["end"]]; far = sum(o["end"] for o in F)
    if far:
        by = {s: sum(o["end"] for o in F if o["stretch"] == s) for s in {o["stretch"] for o in F}}; hi = [o["roof"] for o in F for _ in range(o["end"]) if np.isfinite(o["roof"])]; a, b = sum(h > FT for h in hi), sum(h < -FT for h in hi); r.update(stretches=len(by), largest=max(by.values()))
        cut(f"   Those {far} ft are {len(F)} carried part{'s' * (len(F) != 1)} of {len({o['line'] for o in F})} line{'s' * (len({o['line'] for o in F}) != 1)} of {len({o['walk'] for o in F})} walk{'s' * (len({o['walk'] for o in F}) != 1)}, on {len(by)} edge{'s' * (len(by) != 1)} of its own, the longest {max(by.values())} ft: {'ONE LONG STRETCH' if max(by.values()) * 2 > far else 'MANY'}. There the line stands more than a foot OVER the roof that goes on past it on {a} ft (an upper eave over a lower roof looks so), more than a foot UNDER it on {b} (a lower edge under a bigger roof, or none of the roof's), level with it on {len(hi) - a - b}.")
    words = {w: (sum(o["once"] for o in O if o["word"] == w), sum(o["end"] for o in O if o["word"] == w), sum(o["word"] == w for o in O)) for w in dict.fromkeys(o["word"] for o in O)}; r["words"] = words; cut("   BESIDE THE EDGE IT BELONGS TO, looked for 20 ft in and out and by height too, ft carried (of them where the 5 ft ran out; carried parts): " + "; ".join(f"{w.upper()} {a} ({b}; {c})" for w, (a, b, c) in sorted(words.items(), key=lambda q: -q[1][0])) + f". Of {tot} ft."); b = np.sum([o["by_foot"] for o in O], 0); r["by_foot"] = b.tolist(); cut(f"   FOOT BY FOOT, whatever its part is called (a part's word is by its middle): " + "; ".join(f"{w.upper()} {q}" for w, q in zip(FEET, b)) + "."); return r


# ---------------------------------------------------------------- 2. the walls with no edge

@njit(parallel=True, cache=False)
def _looks(Q, N, low, C, R, l, L, code, name, climb, ends):  # noqa: E741
    """Every photo at every foot of wall: up the wall's own upright from 2 to 22 ft, by the names on its picture every 2 px -> what it has there (LOOKS' numbers), the name of what stands there instead, or past the end, how steeply it looks at that end, and how high over the ground that end lies on the wall's own upright (m)"""
    for i in prange(len(Q)):
        B = np.zeros(1400, np.int64); Z = np.zeros(1400); cnt = np.zeros(8, np.int64)
        for p in range(len(C)):
            x, y = Q[i, 0] - C[p, 0], Q[i, 1] - C[p, 1]; h = -(x * N[i, 0] + y * N[i, 1]); r = R[p]; code[i, p] = 0; z6 = low[i] + LOW - C[p, 2]
            if h < .6 * FT or x * x + y * y + z6 * z6 > FAR * FAR:
                continue
            m = 0; z = low[i] + 2 * FT - C[p, 2]; top = low[i] + TOP - C[p, 2]; left = False
            while z < top and m < 1400:
                a, b, c = x * r[0, 0] + y * r[1, 0] + z * r[2, 0], x * r[0, 1] + y * r[1, 1] + z * r[2, 1], x * r[0, 2] + y * r[1, 2] + z * r[2, 2]
                if c > .3:
                    u, v = a / c * l[p, 0] + l[p, 2], b / c * l[p, 1] + l[p, 3]
                    if 3 < u < W_ - 3 and 16 < v < H_ - 16:
                        B[m] = L[p, int(v / H_ * 128), int(u / W_ * 72)]; Z[m] = z; m += 1
                    elif m:
                        left = True; break
                elif m:
                    left = True; break
                z += 2 * max(c, 1.) / l[p, 1]
            code[i, p] = 1
            if m == 0:
                continue
            code[i, p] = 2; k0 = 0
            while k0 < m and Z[k0] < z6:
                k0 += 1
            if m - k0 < 5:
                continue
            if k0 == 0 and Z[0] > z6 + .5 * FT and B[0] != 1 and B[1] != 1 and B[2] != 1:      # (tipped so far, or so far to the side, that the picture begins over the edge: the wall is not in it)
                code[i, p] = 1; continue
            end = -1
            for t in range(max(4, k0), m - 5):
                if B[t] == 1 and B[t + 1] != 1:
                    g = q = 0
                    for k in range(t - 4, t + 1):
                        g += B[k] == 1
                    for k in range(t + 1, t + 6):
                        q += B[k] != 1
                    if g >= 4 and q >= 4:
                        end = t; break
            cnt[:] = 0
            for k in range(end + 1, end + 6) if end >= 0 else range(k0, m):
                if B[k] < 8:
                    cnt[B[k]] += 1
            b_ = cnt[1]; cnt[1] = 0; name[i, p] = int(np.argmax(cnt))
            if end >= 0:
                code[i, p] = 7; climb[i, p] = Z[end] / h; ends[i, p] = Z[end] + C[p, 2] - low[i]; continue
            last = 0
            for k in range(max(0, m - 8), m):
                last += B[k] == 1
            code[i, p] = (3 if left else 5) if last >= 5 else 4 if 2 * b_ < m - k0 else 6


def enough(on, C):
    """Four photos, not all from within 3 ft"""
    return on.sum() >= FOUR and EE.spread(C[on] if on.sum() <= 300 else C[on][::int(on.sum() // 300 + 1)]) > APART


def lines_over(Vs, walls, W, at):
    """Every walk's own lines over every piece of wall, B's search once more, its 4 ft ones let in too -> by foot of `at`: whether it lies in a piece that was asked, and [(walk, m out, height, ft of the line)]"""
    was = EC.LEAST; EC.LEAST = 4; O = [[] for _ in at]; asked = np.zeros(len(at), bool)
    try:
        for W0, T, N, xs in walls:
            r = W["Q"][at] - W0[:2]; u = r @ T; k = np.abs(u[:, None] - xs[None]).argmin(1); on = np.flatnonzero((np.abs(r @ N) < .02) & (np.abs(u - xs[k]) < .1 * FT) & (W["N"][at] @ N > .99)); asked[on] = True
            for w, V in enumerate(Vs) if len(on) else ():
                for q, st in EC.wall_lines(V, W0, T, N, xs):
                    for i in on:
                        if st[k[i]]:
                            O[i].append((w, q[0], W0[2] + q[1] + q[2] * xs[k[i]], int(st.sum())))
    finally:
        EC.LEAST = was
    return asked, O


def first_stop(code, climb, walk, mine, C, inpiece, lines, must, high):
    """One foot of wall: the first thing after which fewer than four photos (not all from within 3 ft) are left, in the order a look passes the tool -> its number in CAUSES, how many photos were left there, and for lines that disagree how far (m out, high)"""
    for c, on in ((0, code > 0), (1, code > 1), (2, code > 2), (3, (code > 2) & (code != 3)), (4, (code > 4)), (5, code > 5), (6, code == 7), (7, (code == 7) & (climb >= EC.STEEP))):
        if not enough(on & mine, C):
            return c, int((on & mine).sum()), None
    w = [k for k in np.unique(walk) if enough(on & (walk == k), C)]
    if not w or must is not None and must not in w:
        return 8, 0, None
    if len(w) < 2:
        return 9, 0, None
    if not inpiece:
        return 10, 0, None
    long = [q for q in lines if q[3] >= EC.LEAST]; n = len({q[0] for q in long})
    if n == 0:
        return (12 if lines else 11), 0, None
    if n == 1:
        return 13, 0, None
    best = min(((abs(a[1] - b[1]), abs(a[2] - b[2])) for a in long for b in long if a[0] != b[0] and (must is None or must in (a[0], b[0]))), key=lambda q: max(q[0] / (18 * IN), q[1] / high), default=None)
    return (13, 0, None) if best is None else (15 if best[0] < 18 * IN and best[1] < high else 14, 0, best)


def told_twice(W, k):
    """Of these feet of wall, those that are the same wall held once more: within 2.5 ft and facing the other way, or 2.5 to 5 ft off and facing the same way. The longest wall is the one that counts"""
    O = np.zeros(len(k), bool); had = []
    for w in sorted(np.unique(W["wall"][k]), key=lambda w: -(W["wall"][k] == w).sum()):
        i = np.flatnonzero(W["wall"][k] == w)
        if had:
            o = k[np.array(had)]; r = W["Q"][o][None] - W["Q"][k[i]][:, None]; a, b = np.abs((r * W["T"][k[i]][:, None]).sum(-1)), np.abs((r * W["N"][k[i]][:, None]).sum(-1)); c = W["N"][k[i]] @ W["N"][o].T; O[i] = ((a < .6 * FT) & ((c < -.5) & (b <= 2.5 * FT) | (c > .5) & (b > 2.5 * FT) & (b <= 5 * FT))).any(1)
        had += list(i)
    return O


def solid_of(made):
    """The made map's solid squares -> whether a place stands on one"""
    J = json.load(open(os.path.join(made, "structures.json"))); cm = J.get("cellM") or .3048; K = np.frombuffer(zlib.decompress(base64.b64decode(J["kinds"])), np.uint8).reshape(J["h"], J["w"]) == 4

    def at(q):
        y = np.floor(np.asarray(q) / cm).astype(int) - [J["i0"], J["j0"]]; ok = ((y >= 0) & (y < [J["w"], J["h"]])).all(1); v = np.zeros(len(y), bool); v[ok] = K[y[ok, 1], y[ok, 0]]; return v
    return at


def question_2(S, solid, cut):
    """Every foot of held building wall: has it an edge over it, and if not, what stops it first"""
    cut("QUESTION 2: WHERE THE EDGE OF THE REST OF THE HELD WALL IS LOST. A foot goes to the first step after which fewer than four photos, or only photos from within 3 ft of one another, are left."); W = S["W"]
    if W is None or not S["asked"].any():
        cut("   No building wall is held: nothing to ask."); return {}
    k = np.flatnonzero(S["asked"]); edge = np.asarray(S["o0"] | S["oA"] | S["oB"], bool); V, must = S["V"], S["must"]; code, name, climb = np.zeros((len(k), len(V.C)), np.int8), np.zeros((len(k), len(V.C)), np.int8), np.zeros((len(k), len(V.C))); ends = np.zeros((len(k), len(V.C))); _looks(W["Q"][k], W["N"][k], W["low"][k], V.C, V.R, V.l, V.L, code, name, climb, ends)
    mine = np.ones(len(V.C), bool) if must is None else V.walk == must; order = [w for w, _ in S["all_"]]; at = order.index(must) if must in order else None; twice = told_twice(W, k); N3 = W["N"][k]; inside = solid(W["Q"][k] + 3 * FT * N3) & solid(W["Q"][k] + 5 * FT * N3) if solid else np.zeros(len(k), bool)
    walls = S["walls"]; inp, lines = lines_over(S["Vs"], walls, W, k[~edge]) if walls else (np.zeros(int((~edge).sum()), bool), [[] for _ in range(int((~edge).sum()))]); why = np.full(len(k), -1); left = np.zeros(len(k), int); apart = []; high = (12 if S["first"] else 8) * IN; pos = {w: i for i, w in enumerate(order)}; wk = np.array([pos[w] for w in V.walk])
    for i, a, b in zip(np.flatnonzero(~edge), inp, lines):
        why[i], left[i], o = first_stop(code[i], climb[i], wk, mine, V.C, a, b, at, high); apart += [o] if o and why[i] == 14 else []
    lost = why >= 0; extra = twice | inside; n = len(k); cut(f"   {n} ft of building wall held, {int(edge.sum())} with an edge over them, {int(lost.sum())} without" + (f"; the photos asked first are walk {must + 1}'s own" if must is not None else "") + "."); cut(f"   HELD TWICE (the same wall as another piece, facing the other way within 2.5 ft, or 2.5 to 5 ft off): {int(twice.sum())} ft, {int((twice & edge).sum())} of them with an edge. INSIDE ANOTHER OUTLINE (the made map's solid stands 3 and 5 ft out before it): {int((inside & ~twice).sum())} ft more, {int((inside & ~twice & edge).sum())} with an edge. THE REST: {int((~extra).sum())} ft, {int((~extra & edge).sum())} with an edge. Whether a wall of the first two kinds has an edge of its own is NOT KNOWN (those with one do), and none is taken out below.")
    for c in range(len(CAUSES)):
        q = why == c
        if not q.any():
            continue
        t = ""
        if c == 4 or c > 6:                # (what is named there, or past the end, over all looks of these feet that say it)
            g = np.bincount(name[q][:, mine][(code[q][:, mine] == (4 if c == 4 else 7))], minlength=8); t = "; named " + ("there" if c == 4 else "past the end") + ": " + ", ".join(f"{EE.NAMES[j]} {pc(g[j], g.sum())}" for j in np.argsort(-g)[:3] if g[j])
            if c > 6:                            # (a name that ends lower than the wall itself is held is no roof's edge: something stands before it, or is named so)
                e = (code[q] == 7) & mine; under = e & (ends[q] < (W["top"][k[q]] - W["low"][k[q]] - FT)[:, None]); t += f"; in {pc(under.sum(), e.sum())} of those looks it ends over a foot UNDER the wall's own held top"
        if c == 5:
            D = [p for _, G in S["all_"] for p in G if p.get("deep") and not p.get("smooth")]
            if D:
                f = np.flatnonzero(q); v = EE.Asker(D)(np.c_[W["Q"][k[f]], W["top"][k[f]]])[1]; on = (v == 2).sum(1); t = f"; by depth the wall itself stands on 2 to 7 ft over its held top at {int(((on >= 3) & (on > .3 * (v > 0).sum(1))).sum())} ft of them"
        if c == 14 and apart:
            t += "; the nearest two part by {:.0f} in out and {:.0f} high in the middle".format(*np.median(np.array(apart), 0) / IN)
        if c == 0:
            t = f"; at {sum(enough((np.linalg.norm(V.C[:, :2] - W['Q'][j], axis=1) < FAR) & ((V.C[:, :2] - W['Q'][j]) @ W['N'][j] < -.6 * FT), V.C) for j in k[q])} of them photos stood on the wall's OTHER side, so its open side may be told wrong"
        cut(f"   {int(q.sum())} ft: {CAUSES[c]}" + (f" (no photo left at {int((left[q] == 0).sum())}, too few or from one place at {int((left[q] > 0).sum())})" if c < 8 else "") + f"; {int((q & extra).sum())} of them held twice or inside" + t + ".")
    m = (code[:, mine] > 2).sum(1); tall = (W["top"][k] - W["low"][k]) / FT; head = lambda q: runs([(SHORT[c], int((why[q] == c).sum())) for c in np.argsort(-np.bincount(why[q & lost], minlength=len(CAUSES)))[:3]]) if (q & lost).any() else "none"  # noqa: E731
    for what, v, B in (("HOW HIGH THE WALL IS HELD, ft", tall, (8, 10, 13, 1e9)), ("PHOTOS WHOSE PICTURE HOLDS THE PLACE OVER IT", m, (0, 3, 15, 50, 1e9))):
        b = np.searchsorted(B, v); cut(f"   BY {what}, ft held / with an edge / lost first to: " + "; ".join(f"{'none' if hi == 0 else f'over {B[j - 1]:.0f}' if hi > 1e8 else f'up to {hi:.0f}'}: {int((b == j).sum())} / {int(((b == j) & edge).sum())} / {head(b == j)}" for j, hi in enumerate(B) if (b == j).any()) + ".")
    z = code[:, mine]; big = np.stack([(z == j).sum(1) for j in (2, 3, 4, 5, 6)] + [((z == 7) & (climb[:, mine] < EC.STEEP)).sum(1), ((z == 7) & (climb[:, mine] >= EC.STEEP)).sum(1)], 1); most = np.where(big.sum(1) >= FOUR, big.argmax(1), 7); names = (*SHORT[2:8], "a good look (the name ends, from 1 in 2 or steeper)", "under four photos of it at all"); cut("   WITHOUT THE ORDER: at the feet without an edge, what most of the photos with the wall in their picture have there: " + runs([(names[j], int((most[lost] == j).sum())) for j in np.argsort(-np.bincount(most[lost], minlength=8))]) + ".")
    g = np.bincount(code[lost][:, mine].ravel(), minlength=8); cut(f"   ALL LOOKS at the feet without an edge, from outside within 60 ft ({int(g[1:].sum()):,}): " + ", ".join(f"{LOOKS[j]} {pc(g[j], g[1:].sum())}" for j in range(1, 8) if g[j]) + ".")
    run_on = {}
    for (w, x), y in zip(S["K"], S["R"]):        # (a line that ran toward the foot and stopped before it)
        e = [*x["feet"], *y["f"]]
        for way, end, how in ((1, max(e), y["ends"][0]), (-1, min(e), y["ends"][1])):
            q = EC.points(x, end + way * np.arange(1, EC.REACH + 1)); r = q[:, None, :2] - W["Q"][k][None]; on = (np.abs((r * W["T"][k]).sum(-1)) < .75 * FT) & (np.abs((r * W["N"][k]).sum(-1) - 1.55 * FT) < 2.05 * FT)
            for i in np.flatnonzero(on.any(0) & lost & (W["N"][k] @ x["n"][:2] > .5)):
                run_on.setdefault(i, how)
    v = list(run_on.values()); cut(f"   IN LINE WITH A KNOWN EDGE, past where it stopped (within {EC.REACH} ft): {len(v)} of the {int(lost.sum())} ft: " + runs([(a, v.count(b)) for a, b in (("the photos ended it", "end"), ("it stepped aside", "aside"), ("nobody could tell", "dark"), ("not borne", "not borne"))]) + ".")
    return dict(held=n, edge=int(edge.sum()), twice=int(twice.sum()), inside=int((inside & ~twice).sum()), own=int((~extra).sum()), own_edge=int((~extra & edge).sum()), why={CAUSES[c]: int((why == c).sum()) for c in range(len(CAUSES)) if (why == c).any()}, by_foot=dict(q=W["Q"][k].round(3).tolist(), n=W["N"][k].round(4).tolist(), low=W["low"][k].round(3).tolist(), top=W["top"][k].round(3).tolist(), why=why.tolist(), left=left.tolist(), twice=twice.tolist(), inside=inside.tolist()))


def answer_2(r, cut):
    if not r:
        cut("2. NOT TOLD: no building wall is held."); return
    w = sorted(r["why"].items(), key=lambda q: -q[1]); n = r["held"] - r["edge"]; cut(f"2. OF {r['held']} FT OF HELD WALL {r['edge']} have an edge; {r['twice']} are held twice and {r['inside']} more stand inside another outline (whether those have one of their own is NOT KNOWN); of the {r['own']} ft that are neither, {r['own_edge']} have one. The {n} ft without one are lost first to: " + "; ".join(f"{a} {b} ft ({pc(b, n)})" for a, b in w[:5]) + ". " + ("" if not w else f"BY THE ORDER, {w[0][0].split(',')[0].split(':')[0].upper()} IS THE MOST OF IT." if w[0][1] * 2 >= n else "NO ONE STEP TAKES HALF OF IT."))
    g = [sum(r["why"].get(c, 0) for c in CAUSES[a:b]) for a, b in ((0, 4), (4, 7), (7, 8), (8, 16))]; cut(f"   BY KIND: how it was looked at (steps 1 to 4) {g[0]} ft, what the names say there (5 to 7) {g[1]}, looks too low (8) {g[2]}, and AT {g[3]} FT THERE WERE FOUR GOOD LOOKS AND NO EDGE CAME OF THEM (9 to 16: the rule and the search).")


# ---------------------------------------------------------------- 3. the height between walks

def pairs_of(S):
    """Every foot of a line (known or carried) with another walk's measured line within 3 ft -> [(this walk, that walk, the two lines, ft past the known part, m the other lies out, over, whether that line runs across this one: a corner)]. Two lines that are both known by each other are asked from one side only"""
    O, had = [], {id(x) for _, x in S["K"]}
    for (w, x), y in zip(S["K"], S["R"]):
        f = [*x["feet"], *y["f"]]; P = EC.points(x, f); lo, hi = min(x["feet"]), max(x["feet"])
        for v, z in S["others"]:
            O += [(w, v, (id(x), id(z)), q, a, b, abs(x["d"] @ z["d"]) <= .7) for i, a, b in EC.off_lines(P, x["n"], [z]) if (q := max(0, lo - f[i], f[i] - hi)) or v > w or id(z) not in had] if v != w else []
    return O


def question_3(S, cut):
    O = pairs_of(S); show = lambda v: f"{np.percentile(np.abs(v), 50) / IN:.1f} / {np.percentile(np.abs(v), 80) / IN:.1f} in" if len(v) else "none"  # noqa: E731
    cut("QUESTION 3: HEIGHT AGAINST ANOTHER WALK'S MEASURED LINE. The walks by number: " + ", ".join(f"{i + 1} is {n}" for i, n in enumerate(S["ids"])) + ".")
    if not O:
        cut("   No line has another walk's within 3 ft: nothing to ask."); return {}
    H, D = np.array([o[5] for o in O]), np.array([o[3] for o in O]); X = np.array([o[6] for o in O], bool); cut(f"   THE CARRIED FEET, as (13) has them: {show(H[D > 0])} high. " + (f"Of all below, at {int(X.sum())} ft ({int((X & (D > 0)).sum())} carried) the other line runs ACROSS this one, a corner and no height between walks: {show(H[X])} high; they are left out of what follows, and the carried feet are then {show(H[~X & (D > 0)])}." if X.any() else "None of them is by a line that runs across it.")); O = [o for o in O if not o[6]]
    if not O:
        return {}
    H = np.array([o[5] for o in O]); D = np.array([o[3] for o in O]); A = [tuple(sorted(o[:2])) for o in O]; sg = np.array([1 if o[0] < o[1] else -1 for o in O]); L = [o[2] for o in O]
    cut("   BY HOW FAR PAST THE KNOWN PART (50 / 80%, high): " + "; ".join(f"{n} {show(H[k])} at {int(k.sum())} ft" for n, k in (("known feet themselves", D == 0), ("1 to 5 ft", (D > 0) & (D <= 5)), ("6 to 10 ft", (D > 5) & (D <= 10)), ("over 10 ft", D > 10)) if k.any()) + ".")
    edge = {v: v for l in L for v in l}; of = {id(x): x for _, x in (*S["K"], *S["others"]) if id(x) in edge}; on = lambda a, b: (np.linalg.norm(np.cross(EC.points(of[a], of[a]["feet"]) - of[b]["a"], of[b]["d"]), axis=1) < 2.5 * FT).all()  # noqa: E731
    for a, b in {*L, *((a, b) for a in edge for b in edge if a != b and on(a, b))}:      # (lines by one another, or in one line with one another, are one edge, whoever saw it: such pairs may not judge each other)
        i, j = edge[a], edge[b]; edge = {q: min(i, j) if e in (i, j) else e for q, e in edge.items()}
    for p in sorted(set(A)):
        k = np.array([a == p for a in A]); v = H[k] * sg[k] / IN; o = np.array([o[4] for o, j in zip(O, k) if j]) / IN; cut(f"   walk {p[1] + 1} over walk {p[0] + 1}: middle {np.median(v):+.1f} in, spread {(np.percentile(v, 84) - np.percentile(v, 16)) / 2:.1f} (half of its middle 68%), {int(k.sum())} ft of {len({frozenset(l) for l, j in zip(L, k) if j})} pairs of lines on {len({edge[l[0]] for l, j in zip(L, k) if j})} edge(s); out or in {np.median(np.abs(o)):.1f}.")
    # each walk's own height, from the pairs of lines; and what is left where each pair is told by the others alone (a pair that made the heights cannot judge them, nor can one on the same edge: a gutter one walk sees and a soffit the other sees is no walk's height)
    E = [(l, L.index(l)) for l in dict.fromkeys(L)]; E = [(O[j][0], O[j][1], float(np.median(H[[q == l for q in L]])), sum(q == l for q in L), l) for l, j in E]; ws = sorted({v for e in E for v in e[:2]})

    def heights_by(E):
        M = np.array([[(w == e[1]) - (w == e[0]) for w in ws] for e in E], float) * np.sqrt([[e[3]] for e in E]); return np.linalg.lstsq(M, np.array([e[2] * math.sqrt(e[3]) for e in E]), rcond=None)[0]

    def joined(E, a, b):                         # (are the two walks tied through these pairs at all?)
        g = {a}
        for _ in ws:
            g |= {v for e in E if g & set(e[:2]) for v in e[:2]}
        return b in g
    z = heights_by(E); was, now, far = [], [], []
    for e in E:
        rest = [q for q in E if edge[q[4][0]] != edge[e[4][0]]]
        if rest and joined(rest, *e[:2]):
            h = heights_by(rest); k = np.array([q == e[4] for q in L]); g = H[k]; was += list(g); far += list(D[k] > 0); now += list(g - (h[ws.index(e[1])] - h[ws.index(e[0])]))
    r = dict(feet=len(O), pairs=len(E), told=len(was), heights={int(w): float(v / IN) for w, v in zip(ws, z)}); cut("   EACH WALK'S OWN HEIGHT over their middle, by these pairs: " + ", ".join(f"walk {w + 1} {v / IN:+.1f} in" for w, v in zip(ws, z)) + ".")
    word = lambda a, b: "WALKS OUT OF PLACE IN HEIGHT" if b <= .5 * max(.1, a) else "SCATTER, not a walk's height" if b > .75 * max(.1, a) else "SOME OF EACH"  # noqa: E731
    if len(was) >= 15:
        two = lambda v: [float(np.percentile(np.abs(v), p) / IN) for p in (50, 80)]; far = np.array(far); r["was"], r["now"], r["carried"] = two(was), two(now), [int(far.sum()), *two(np.array(was)[far]), *two(np.array(now)[far])] if far.any() else None; r["word"] = word(r["was"][0], r["now"][0]); r["carried_word"] = word(r["carried"][1], r["carried"][3]) if r["carried"] and r["carried"][0] >= 15 else "NOT TOLD by themselves (under 15 ft)"
    else:
        r["word"] = f"NOT TOLD: only {len(was)} ft (15 asked) whose two walks are tied by lines on another edge too"
    return r


def answer_3(r, cut):
    cut("3. THE HEIGHT BETWEEN WALKS: " + (r["word"] + (f". Off one another {r['was'][0]:.1f} / {r['was'][1]:.1f} in (50 / 80%); with each walk's height taken out as lines on OTHER edges tell it, {r['now'][0]:.1f} / {r['now'][1]:.1f}, over {r['told']} ft" + ("; of these the carried feet alone, {} ft: {:.1f} / {:.1f}, then {:.1f} / {:.1f}: ".format(*r["carried"]) + r["carried_word"] if r["carried"] else "") if "now" in r else "") if r else "NOT TOLD: no line has another walk's within 3 ft beside it") + ".")


# ---------------------------------------------------------------- the files

def same_as(kept, now, cut):
    """Whether the search found again what that run kept"""
    if not kept:
        cut("NOT HELD AGAINST A KEPT RUN (no --kept)."); return None
    A, B = json.load(open(kept)), json.load(open(now)); feet = lambda J, k: sum(round(np.linalg.norm(np.subtract(*e["ends"])) / FT) for e in J.get("edges", []) if e["kind"] == k)  # noqa: E731
    if A.get("walks") == B.get("walks") and A.get("edges") == B.get("edges") and A.get("stops") == B.get("stops"):
        cut(f"THE SAME SEARCH: every one of the {len(A['edges'])} pieces of edge that run kept has come out again, place for place."); return True
    a, b = A.get("edges") or [], B.get("edges") or []
    if A.get("walks") == B.get("walks") and len(a) == len(b) and all(x["kind"] == y["kind"] and x["walk"] == y["walk"] and np.abs(np.subtract(x["ends"], y["ends"])).max() <= IN for x, y in zip(a, b)):
        cut(f"THE SAME SEARCH: every one of the {len(a)} pieces of edge that run kept has come out again, within an inch."); return True      # (another machine's last figures)
    cut("NOT THE SAME AS THAT RUN KEPT: " + ("other walks, " if A.get("walks") != B.get("walks") else "") + "; ".join(f"{n} {feet(A, k)} ft then, {feet(B, k)} now" for k, n in (("depth", "measured"), ("carried", "carried"), ("between", "bridged"), ("names", "by names alone"))) + ". What follows is of what came out NOW; were the words the same?"); return False


def asked(S, roof, solid, cut):
    """The three questions of a run's own state -> what is kept"""
    a = question_1(S, roof, cut); b = question_2(S, solid, cut); c = question_3(S, cut); cut("=== IN SHORT (docs/TWIN-TUNING.md 6.85 (14) says what each would mean; nothing is judged here) ==="); r = answer_1(S, roof, a, cut); answer_2(b, cut); answer_3(c, cut); return dict(carried=a, one=r, walls=b, heights=c)


def run(out, made, walks, roofs=None, twin=None, stands=None, first=False, jobs=4, kept=None, say=say):
    import eaves as EV
    t0 = time.time(); cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); held = []; log = []; tmp = out + ".carry"  # noqa: E731
    cut("TWO QUESTIONS OF THE WHOLE ROOF EDGES (docs/TWIN-TUNING.md 6.85 (14)): a diagnostic. eave_carry.py's search once more, the same words; no edge, rule or number is changed.")
    try:
        w = EC.run(tmp, made, walks, roofs, twin, stands, first, jobs, log.append, tell=held.append)
        if not held:
            cut("VOID: that search had nothing to say, and it is no answer. Its last words:"); [cut("   " + s) for s in log[-3:]]; json.dump(dict(v=1, tool="why", word="VOID"), open(out, "w")); return None
        S = held[0]; r, b = S["r"], S["b"]; cut(f"[{time.time() - t0:4.0f} s] 6.85 again: A {w[0]}, B {w[1]}; {len(S['K'])} known lines of {r['known']} ft, {r['carried']} ft carried ({r['put']} put down), {b['agreed']} by names alone; {len(S['V'].C):,} photos of {len(S['all_'])} walks."); same = same_as(kept, tmp, cut)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    roof = EV.roof_at(*roofs) if roofs else None; O = asked(S, roof, solid_of(made) if S["W"] is not None else None, cut); json.dump(dict(v=1, tool="why", word="TOLD", same=same, walks=S["ids"], **O), open(out + ".part", "w"), default=lambda v: v.item()); os.replace(out + ".part", out); cut(f"[{time.time() - t0:4.0f} s] done."); return O


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eave_why_yard
        return eave_why_yard.selftest(*a[1:])
    p = argparse.ArgumentParser(prog="eave_why.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands"); p.add_argument("--first", action="store_true"); p.add_argument("--jobs", type=int, default=4); p.add_argument("--kept"); o = p.parse_args(a)
    run(o.out, o.made, o.walk, o.roofs, o.twin, o.stands, o.first, o.jobs, o.kept, say)


if __name__ == "__main__":
    main(sys.argv[1:])
