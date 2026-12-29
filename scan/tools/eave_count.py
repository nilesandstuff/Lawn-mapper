#!/usr/bin/env python3
"""
THE COUNT OF "A WALL WITH AN EDGE", ASKED AGAIN (core session, 2026-12-29; docs/TWIN-TUNING.md 6.89 (8), whose rule is frozen: no number of it is a word here). No finder: it finds no edge and gives none.
Today a foot of held wall has an edge when a line passes within 9 in along it, from 6 in behind it to 3.6 ft before it. The photos of the missed feet showed 30 ft over which a line lies on the true edge and the count did not give it to the wall.
  STEP 1, printed: at those feet, each line against the held wall: in or out, along, facing, height; and by which of the window's sides it fell out. Asked of the lines the count listens to, the same that step 2 asks; a foot by which only another line runs (another walk's, or one told once already) has a reason of its own.
  STEP 2, a third answer beside "edge" and "missed": A LINE BY IT, THE WALL'S PLACE NOT KNOWN. No edge and no missed foot. The window of "edge" is not widened. And of the feet that have an edge today, how many by a line that does not face the wall, or lies under its held top.
  6.89 (9) STEP 2, printed, no word: how far the wall's own depth cells lie off the held line, foot by foot.

    python -I scan/tools/eave_count.py run <out.json> <made map's folder> <eave_carry.py's own words> --kept <eave-carry-<run>.json>
    python -I scan/tools/eave_count.py three <eave-count-<run>.json> <..> <..>      (6.89 (8)'s word: it is asked of the three runs together and of none by itself)
    python -I scan/tools/eave_count.py --selftest [whole]
It runs eave_carry.py's search again with the kept run's own words, hands it to eave_missed.py and takes the feet still missed from its ear, as eave_show.py does; neither file is changed. Another search than the kept one, or other stretches than the photos showed: NO WORD.
Neither the lidar nor the twin has a part in it; no live step reads this. The log and the kept file: counts, feet, inches, stretches by number.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT = .3048
# what the eye called each stretch (6.88 (19)), by run and by eave_show.py's own numbers: a the new walk's run, b the second lot's five walks, c the first lot. The feet are there to see that the numbers are still those stretches'
HERE, OVER, PLAIN = "LINE THERE ALREADY", "RUNS ON OVER IT", "PLAIN EAVE"
TABLE = {"a": {6: (HERE, 5), 9: (HERE, 4), 10: (HERE, 4), 1: (OVER, 11), 2: (OVER, 10), 5: (OVER, 6), 13: (OVER, 3), 3: (PLAIN, 8), 4: (PLAIN, 7), 7: (PLAIN, 4), 8: (PLAIN, 4)},
         "b": {2: (OVER, 11), 3: (OVER, 5), 1: (PLAIN, 11), 5: (PLAIN, 3)},
         "c": {2: (HERE, 6), 3: (HERE, 4), 4: (HERE, 4), 10: (HERE, 3), 5: (OVER, 4), 7: (OVER, 3), 9: (OVER, 3)}}
ALONG, BEHIND, BEFORE = .75, .5, 3.6                 # ft: the count's own window (eave_carry.py `over`, eave_missed.py `over`)
FACES, REACH, UNDER, MOVED = 20., 4., 1., 6.         # step 2: degrees off the wall's facing; ft behind the held line; ft under its held top; ft the lines are moved
WHY = 20                                             # step 1: of the 30 ft so many must fail by lying behind, or the held wall is not why
PASS = dict(here=24, others=10, null=.1)             # step 2's three bars
SEEN = 10.                                           # ft either way of the held line: the lines step 1 looks at (step 2 has its own 4; how many of those behind lie past it is printed)
CELLS, WIDE, PHOTOS, UP, OFF, FLAT = 8, 3., 4, (2., 6.5), (2., 45.), math.sin(math.radians(9))      # 6.89 (3): cells that make a wall, ft either side of the foot, photos; ft up the wall (its step 9); ft before the wall; no flatter along it
KIND, OTHER = ("measured", "carried on", "by two walks' names"), ", another walk's"


def say(s):
    print(s, flush=True)


# ---------------------------------------------------------------- the lines, and how each lies to a foot of wall

def lines_of(S):
    """A run's own state (eave_carry.py's ear) -> its lines by foot: Q, z, N, kind, line, on (the count takes this foot), mine (of a walk the count listens to)"""
    F, C, B = S["F"], S["C"], S["FB"]; own = lambda G: np.ones(len(G["Q"]), bool); all_ = [(0, F, S["roof"], S["one"], S["my"]), (1, C, C["roof"], S["c1"], own(C))]; out = []  # noqa: E731
    if B is not None:                            # (a deck's foot is told apart there, and is no edge)
        all_.append((2, B, ~B["deck"], B["once"], own(B)))
    for kind, G, at, on, mine in all_:
        k = np.flatnonzero(np.asarray(at, bool) | np.asarray(on, bool))
        line = np.unique(np.c_[G["wall"][k], G["line"][k]] if "line" in G else G["wall"][k][:, None], axis=0, return_inverse=True)[1].ravel() if len(k) else np.zeros(0, int)
        out.append(dict(Q=G["Q"][k], z=G["z"][k], N=G["N"][k], kind=np.full(len(k), kind), line=line + 1000 * kind, on=np.asarray(on, bool)[k], mine=np.asarray(mine, bool)[k]))
    return {n: np.concatenate([o[n] for o in out]) for n in out[0]}


class Lies:
    """Every foot of wall (rows k of W) against every foot of line, ft: a along it, o before the held line (behind: -), h over the held top; deg: how far the line's facing is off the wall's"""

    def __init__(s, W, k, L, out=0.):
        q = (L["Q"] + out * FT * L["N"])[None] - W["Q"][k][:, None]; s.a = np.abs((q * W["T"][k][:, None]).sum(-1)) / FT; s.o = (q * W["N"][k][:, None]).sum(-1) / FT; s.h = (L["z"][None] - W["top"][k][:, None]) / FT
        n = L["N"] / np.maximum(np.linalg.norm(L["N"], axis=1, keepdims=True), 1e-9); s.deg = np.degrees(np.arccos(np.clip(W["N"][k] @ n.T, -1, 1)))

    def edge(s):
        """The count as it is: neither facing nor height is asked"""
        mid = (BEFORE - BEHIND) / 2; return (s.a < ALONG) & (np.abs(s.o - mid) < (BEFORE + BEHIND) / 2)

    def by_it(s):
        """Step 2: a line by the wall, the wall's own place not known"""
        return (s.a < ALONG) & (s.o <= -BEHIND) & (s.o >= -REACH) & (s.deg <= FACES) & (s.h >= -UNDER)


REASONS = ("over 6 in behind the held line", "over 3.6 ft before it", "over 9 in beside the foot", "only a line of another walk runs by it, which this run does not count", "only a line told once already runs by it, whose other lies elsewhere", "no line within 10 ft")


def nearest(X, i, k):
    """Of the lines k that run by foot i, 10 ft before or behind it at most (the far side of the house is no line of this wall), the nearest across, those that face its way (20 degrees) before the rest"""
    f = k & (X.deg[i] <= FACES); j = np.flatnonzero(f if f.any() else k); return int(j[np.argmin(np.abs(X.o[i][j]))])


def reason(X, L, i):
    """Why the count did not give foot i a line -> which of REASONS, and the line foot looked at (nearest). The lines the count listens to come first, for step 2 asks no others; only where none of them runs by the foot, the rest"""
    by = (X.a[i] < ALONG) & (np.abs(X.o[i]) <= SEEN); on = by & L["on"]
    if on.any():                                 # (it lies outside the window, or the foot had an edge)
        j = nearest(X, i, on); return (0 if X.o[i][j] < (BEFORE - BEHIND) / 2 else 1), j
    if by.any():
        j = nearest(X, i, by); return (4 if L["mine"][j] else 3), j
    d = np.hypot(X.a[i], X.o[i]); return (2, int(np.argmin(d))) if (d <= SEEN).any() else (5, -1)


# ---------------------------------------------------------------- the two steps

def counted(S, seen, table, cut, lines=None):
    """-> the numbers the three runs' word is read from; None when the stretches are not those the photos showed. lines: a list that is given step 1's lines one by one, as numbers. seen: eave_missed.py part_1's own words by foot (None: it had nothing to ask)"""
    import eave_show as SH
    W, k = S["W"], np.flatnonzero(S["asked"]) if S["W"] is not None else np.zeros(0, int); L = lines_of(S); on = {n: v[L["on"]] for n, v in L.items()}
    if not len(k) or seen is None:
        cut("NOTHING TO COUNT: no building wall is held, or none could be asked."); return None
    edge = np.asarray(S["o0"] | S["oA"] | S["oB"], bool); assert np.array_equal(edge, Lies(W, k, on).edge().any(1)), "this is not the count of eave_carry.py"
    miss = np.flatnonzero(seen["stake"] & ~seen["hits"]); assert np.array_equal(seen["k"], k); M = SH.stretches(W["Q"][k[miss]], W["T"][k[miss]], W["N"][k[miss]]) if len(miss) else []
    off = [n for n, (_, ft) in table.items() if n > len(M) or len(M[n - 1]) != ft]; cut(f"THE FEET STILL MISSED: {len(miss)} ft in {len(M)} stretches, as eave_show.py numbers them, ft of each: " + (", ".join(f"{i + 1}: {len(m)}" for i, m in enumerate(M)) or "none") + ".")
    if off:
        cut(f"THESE ARE NOT THE STRETCHES THE PHOTOS SHOWED (6.88 (19)): number {', '.join(map(str, sorted(off)))} has another length, or is not there. What the eye called them cannot be laid on these: NO WORD."); return None
    word = np.full(len(k), "", object)
    for n, (w, _) in table.items():
        word[miss[M[n - 1]]] = w
    here = word == HERE; assert not edge[here].any(); X = Lies(W, k, L); why = np.array([reason(X, L, i) for i in np.flatnonzero(here)], int).reshape(-1, 2)

    # STEP 1
    cut(f"STEP 1, THE {int(here.sum())} FT OF {HERE}: each line that runs by them (within 9 in along, {SEEN:.0f} ft either way), against the held wall; the middle of its feet there.")
    for n in sorted(n for n, (w, _) in table.items() if w == HERE):
        f = miss[M[n - 1]]; near = (X.a[f] < ALONG) & (np.abs(X.o[f]) <= SEEN); O = []      # (all of them, a line of the log each: nothing else holds them but the private file)
        for l_ in dict.fromkeys(L["line"][near.any(0)].tolist()):
            i, j = np.nonzero(near & (L["line"] == l_)); m = lambda v: float(np.median(v[f][i, j])); of = np.unique(j)  # noqa: B023, E731
            q = dict(stretch=n, by=len(np.unique(i)), out_ft=round(m(X.o), 1), along_in=round(12 * m(X.a)), facing=round(m(X.deg)), over_top_ft=round(m(X.h), 1), kind=KIND[L["kind"][j[0]]], mine=bool(L["mine"][of].all()), counted=bool(L["on"][of].any()))
            O.append((-q["by"], abs(m(X.o)), len(O), q, f"{KIND[L['kind'][j[0]]]}{'' if L['mine'][of].all() else OTHER}{'' if L['on'][of].any() else ', not counted'}: by {len(np.unique(i))} ft, {abs(m(X.o)):.1f} ft {'before' if m(X.o) > 0 else 'behind'}, {12 * m(X.a):.0f} in along, facing {m(X.deg):.0f} degrees off, {abs(m(X.h)):.1f} ft {'over' if m(X.h) >= 0 else 'under'} the held top"))
        cut(f"   stretch {n}, {len(f)} ft: " + (f"{len(O)} line{'s' * (len(O) > 1)}." if O else "NO LINE runs by it."))
        for *_, q, s in sorted(O, key=lambda o: o[:3]):
            cut(f"      {s}."); lines.append(q) if lines is not None else None
    n_why = [int((why[:, 0] == r).sum()) for r in range(len(REASONS))]; j = why[why[:, 0] == 0, 1]; far = X.o[np.flatnonzero(here)[why[:, 0] == 0], j]; near = (X.a < ALONG) & (np.abs(X.o) <= SEEN); all_ = sum(X.o[i][nearest(X, i, near[i])] <= -BEHIND for i in np.flatnonzero(here & near.any(1)))
    j = why[np.isin(why[:, 0], (3, 4))]; rest = X.o[np.flatnonzero(here)[np.isin(why[:, 0], (3, 4))], j[:, 1]]
    cut(f"   WHY THE COUNT GAVE THEM NO LINE, by the nearest line it listens to, ft: " + "; ".join(f"{r} {n}" for r, n in zip(REASONS, n_why) if n or r == REASONS[0]) + "." + (f" Of those behind, {int((far >= -REACH).sum())} to 4 ft and {int((far < -REACH).sum())} farther." if len(far) else "") + (f" Of the {len(rest)} by which only a line it does not count runs, that one lies behind at {int((rest <= -BEHIND).sum())}, in the window at {int(((rest > -BEHIND) & (rest < BEFORE)).sum())}, before it at {int((rest >= BEFORE).sum())}." if len(rest) else "") + f" In no rule: by the nearest of ALL lines, counted or not, {all_} would lie behind.")

    # STEP 2
    Y = Lies(W, k, on); by = Y.by_it().any(1) & ~edge; stake = np.asarray(seen["stake"], bool); null = [int((Lies(W, k, on, o).by_it().any(1) & ~edge).sum()) for o in (MOVED, -MOVED)]; every = X.by_it().any(1) & ~edge; q = lambda v, *w: int((v & np.isin(word, w)).sum())  # noqa: E731
    r = dict(held=len(k), edge=int(edge.sum()), stake=int(stake.sum()), missed=len(miss), here=int(here.sum()), behind=n_why[0], why=n_why, by=int(by.sum()), by_stake=int((by & stake).sum()), by_here=q(by, HERE), others=q(word != "", OVER, PLAIN), by_others=q(by, OVER, PLAIN), by_over=q(by, OVER), by_plain=q(by, PLAIN), out=null[0], inn=null[1], behind_all=int(all_), uncounted=len(rest), every=int(every.sum()), every_here=q(every, HERE), every_others=q(every, OVER, PLAIN))
    cut(f"STEP 2, A LINE BY IT, THE WALL'S PLACE NOT KNOWN: of {r['held']} ft held, {r['edge']} have an edge as counted today, and stay so; of the other {r['held'] - r['edge']}, {r['by']} FT HAVE A LINE BY THEM ({r['by_stake']} of the {r['stake']} at stake, which leaves {r['stake'] - r['by_stake']}). It is no edge, and no missed foot.")
    cut(f"   BY WHAT THE EYE SAW: of {r['here']} ft of {HERE} {r['by_here']}; of {q(word == OVER, OVER)} of {OVER} {r['by_over']}, of {q(word == PLAIN, PLAIN)} of {PLAIN} {r['by_plain']}. THE SAME LINES MOVED 6 FT: out {r['out']} ft, in {r['inn']}. The bars are read of the lines the count listens to. Were ALL LINES asked, other walks' and taken-out twins too, in no bar: {r['every']} ft, {r['every_here']} of the {r['here']}, {r['every_others']} of the {r['others']}.")
    E = Lies(W, k[edge], on); w = E.edge(); f, h = (w & (E.deg <= FACES)), (w & (E.h >= -UNDER)); a, b, c = f.any(1), h.any(1), (f & h).any(1); r.update(edge_turned=int((~a & b).sum()), edge_low=int((a & ~b).sum()), edge_both=int((~a & ~b).sum()), edge_split=int((a & b & ~c).sum()))
    cut(f"   OF THE {r['edge']} FT THAT HAVE AN EDGE TODAY, by lines that were never that wall's edge: {r['edge_turned']} whose line does not face the wall (20 degrees), {r['edge_low']} whose line lies over a foot under its held top, {r['edge_both']} both, {r['edge_split']} where one line fails the one and another the other. Told, and nothing is taken out."); return r


# ---------------------------------------------------------------- 6.89 (9) step 2: the wall's cells off the held line

def off_held(S, cut):
    """How far the building's own depth cells lie off the held line, foot by foot (6.89 (9) step 2). A photo's word on a foot is the middle of its cells there; a foot's is the middle of its photos'"""
    import eave_edges as EE
    import eave_show as SH
    W, V, k = S["W"], S["V"], np.flatnonzero(S["asked"]); G = [dict(p, f=np.where(p["f"] <= EE.FAR, p["f"], 0)) if p.get("deep", True) else p for p in V.G]; use = np.array([bool(p.get("deep", True)) and not p["smooth"] for p in G], bool) if len(G) else np.zeros(0, bool); D = np.full((len(k), len(G)), np.nan, np.float32); C = np.array([p["C"][:2] for p in G]).reshape(-1, 2)
    for w in np.unique(W["wall"][k]):
        r = np.flatnonzero(W["wall"][k] == w); f = k[r]; T, N = W["T"][f[0]], W["N"][f[0]]; q = W["Q"][f].mean(0); at = (W["Q"][f] - q) @ T / FT; d = C - q; o, u = d @ N / FT, d @ T / FT
        for p in np.flatnonzero(use & (o > OFF[0]) & (o < OFF[1]) & (u > at.min() - 100) & (u < at.max() + 100)):
            far = np.hypot(o[p], u[p] - at); see = o[p] >= FLAT * far
            if not see.any():
                continue
            a, z, b = SH.on_wall(G[p], q, T, N)
            for i in np.flatnonzero(see):
                m = (np.abs(a - at[i]) < WIDE) & (z > W["low"][f[i]] + UP[0] * FT) & (z < W["low"][f[i]] + UP[1] * FT)
                if m.sum() >= CELLS:
                    D[r[i], p] = np.median(b[m])
    out = {}
    for name, who in (("all walks' photos", np.ones(len(G), bool)),) + ((("this walk's own", V.walk == S["must"]),) if S["must"] is not None else ()):
        n = np.isfinite(D[:, who]).sum(1) if len(G) else np.zeros(len(k), int); v = np.array([np.nanmedian(D[i, who]) for i in np.flatnonzero(n >= PHOTOS)]); out[name] = dict(some=int((n > 0).sum()), four=len(v), p=[round(12 * float(x), 1) for x in np.percentile(v, (20, 50, 80))] if len(v) else None)
        t = out[name]; cut(f"WHERE THE HELD WALLS STAND BY THE DEPTH (6.89 (9) step 2, no word), {name}: of {len(k)} ft held {t['some']} have a photo with {CELLS} cells of building on them (2 to 6.5 ft up, 3 ft either side), {t['four']} have {PHOTOS}" + ("; at these the wall's cells lie off the held line, in, before it +: {:+.0f} / {:+.0f} / {:+.0f} (20 / 50 / 80%); 9 in or more behind it (held too far out) at {} ft, 9 in or more before it at {}".format(*t["p"], int((v <= -.75).sum()), int((v >= .75).sum())) if t["p"] else "") + ".")
    cut("   It takes in whatever stands before or behind there, and cannot tell a wall held wrong from an overhang, nor a deck's rail from siding; a window's glass is folded into building here and may read too deep."); return out


# ---------------------------------------------------------------- the three together

def word_of(R):
    """6.89 (8)'s word for the three runs' numbers together -> (word, why, the sums)"""
    t = {n: sum(r[n] for r in R) for n in R[0] if n != "why"}
    if t["behind"] < WHY:
        return "STEP 2 IS NOT BUILT", [f"only {t['behind']} of the {t['here']} ft fail by lying more than 6 in behind the held line, {WHY} were asked: the held wall is not why"], t
    bad = [s for s, b in ((f"{t['by_here']} of the {t['here']} ft of {HERE} come out as a line by it, {PASS['here']} were asked", t["by_here"] < PASS["here"]), (f"{t['by_others']} of the {t['others']} ft of {OVER} and {PLAIN} come out so too, {PASS['others']} at most", t["by_others"] > PASS["others"]), (f"the same lines moved 6 ft give {t['out']} ft out and {t['inn']} in of the {t['by']}, 1 in 10 at most", max(t["out"], t["inn"]) > PASS["null"] * t["by"])) if b]
    return ("DOES NOT PASS" if bad else "PASSES"), bad, t


def three(files, say=say):
    J = [json.load(open(f)) for f in files]; assert len(J) == 3 and all(j.get("v") == 1 and j.get("tool") == "count" for j in J), "three kept files of count=yes are asked for"; assert sorted(j["run"] for j in J) == ["a", "b", "c"], "the three are not the new walk's run, the second lot's and the first lot's"
    if any(j["numbers"] is None for j in J):
        say("THE THREE TOGETHER: NO WORD. " + ", ".join(j["of"] for j in J if j["numbers"] is None) + " gave none by itself: run it again."); return None
    w, why, t = word_of([j["numbers"] for j in J]); say(f"THE THREE TOGETHER: {t['held']} ft of building wall held, {t['edge']} with an edge today, {t['stake']} at stake, {t['missed']} still missed. STEP 1: of {t['here']} ft of {HERE} {t['behind']} fail by lying more than 6 in behind the held line; by {t['uncounted']} run only lines the count does not listen to (by the nearest of all lines, in no rule, {t['behind_all']} would lie behind).")
    say(f"STEP 2: a line by it at {t['by']} ft; {t['by_here']} of the {t['here']} of {HERE}, {t['by_over']} of {OVER} and {t['by_plain']} of {PLAIN} (of {t['others']} together); the lines moved 6 ft out {t['out']}, in {t['inn']}; at stake {t['stake']} -> {t['stake'] - t['by_stake']}. Of the {t['edge']} ft with an edge: a line that does not face the wall {t['edge_turned']}, one over a foot under its top {t['edge_low']}, both {t['edge_both']}, one each {t['edge_split']}.")
    say(f"   ALL LINES ASKED, other walks' and taken-out twins too, in no bar: a line by it at {t['every']} ft; {t['every_here']} of the {t['here']} of {HERE}, {t['every_others']} of the {t['others']} others." + (" The bar of the first is missed by lines the count does not listen to, not for want of a line." if t["by_here"] < PASS["here"] <= t["every_here"] else ""))
    say(f"THE COUNT OF A WALL WITH AN EDGE (6.89 (8)): {w}" + (f" ({'; '.join(why)})" if why else "") + "." + (" The third answer may stand beside \"edge\" and \"missed\"." if w == "PASSES" else " THE COUNT STAYS as it is, and the ft are said beside it.") + " It gives no new edge, it was judged on the feet it was made from, and row 1's 186 ft are counted without it."); return w


# ---------------------------------------------------------------- the run

def run(out, made, walks, roofs=None, twin=None, stands=None, first=False, jobs=4, kept=None, say=say):
    import eave_carry as EC
    import eave_missed as MS
    import eave_why as WY
    t0 = time.time(); cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); held, log, seen, tmp = [], [], [], out + ".carry"; run_ = "c" if first else "a" if stands else "b"; head = dict(v=1, tool="count", run=run_, of=os.path.basename(kept or "").replace("eave-carry-", "").replace(".json", ""))  # noqa: E731
    cut("THE COUNT OF A WALL WITH AN EDGE (docs/TWIN-TUNING.md 6.89 (8)): that run's search once more, the same words. No edge, line or wall is made, moved or dropped.")
    try:
        EC.run(tmp, made, walks, roofs, twin, stands, first, jobs, log.append, tell=held.append)
        if not held:
            cut("VOID: that search had nothing to say. Its last words:"); [cut("   " + s) for s in log[-3:]]; json.dump(dict(head, word="VOID", numbers=None), open(out, "w")); return None
        same = WY.same_as(kept, tmp, cut)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    S = held[0]; r = None; lines = []
    if same:                                         # (eave_missed.py's own three parts, unheard: its ear hands over which feet are still missed)
        MS.judged(S, None, lambda s: None, seen.append); r = counted(S, seen[0], TABLE[run_], cut, lines)
    else:
        cut(f"THAT RUN'S EDGES DID NOT COME OUT AGAIN{'' if kept else ' (NO KEPT FILE WAS GIVEN)'}: NO WORD IS GIVEN.")
    depth = off_held(S, cut) if S["W"] is not None and S["asked"].any() else None; json.dump(dict(head, word="NO WORD" if r is None else "COUNTED", numbers=r, lines=lines, held_off_in=depth), open(out + ".part", "w")); os.replace(out + ".part", out)
    say("--------------------------------------------------------------")
    if r:
        cut(f"THIS RUN: {r['behind']} of its {r['here']} ft of {HERE} fail by lying behind the held line; a line by it at {r['by_here']} of them, at {r['by_others']} of the {r['others']} ft of {OVER} and {PLAIN}; {r['by']} ft in all, moved {r['out']} out, {r['inn']} in. The word is the three runs' together (together=), and none is this one's.")
    cut(f"[{time.time() - t0:4.0f} s] done."); return r


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eave_count_yard
        return eave_count_yard.selftest(*a[1:], say=say)
    if a[:1] == ["three"]:
        if three(a[1:], say) is None:
            raise SystemExit(1)
        return None
    p = argparse.ArgumentParser(prog="eave_count.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands"); p.add_argument("--first", action="store_true"); p.add_argument("--jobs", type=int, default=4); p.add_argument("--kept"); o = p.parse_args(a)
    import eave_show
    eave_show.quietly(lambda: run(o.out, o.made, o.walk, o.roofs, o.twin, o.stands, o.first, o.jobs, o.kept, say), say)      # (a failure says its class and its lines: its words could hold a photo's name)


if __name__ == "__main__":
    main(sys.argv[1:])
