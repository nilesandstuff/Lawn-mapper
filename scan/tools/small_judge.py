#!/usr/bin/env python3
"""
WHAT THE TWIN SAYS OF THE WALKS' SMALL SOLIDS (core session, 2026-12-31; docs/TWIN-TUNING.md 6.110). For the bench alone, called by walls_split.py for a map made with small-why or small-seen and `tops`. The twin judges here and is no input of a map.

  judge(a, b, tw, box, made, say)     a: the map beside it (walls_split.py Made, or None), b: the map asked, tw: the twin without its lock box, box: (a call that makes it) or None, made: the folders of a and b -> {row: word}
  python scan/tools/small_judge.py table <log> ...     S1, S2 and S3 of 6.110 and D1's pairs and D3 of 6.111, out of the logs of the runs of 6.110 and 6.111 and, for today's map at the other grids, those of 6.109
  python scan/tools/small_judge.py --selftest

The numbers of the rules are 6.110 (6)'s and 6.111 (6)'s, written before any run. Counts, sizes and heights are printed, no place.
"""
import os
import re
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import small_seen as SS  # noqa: E402

FT, S8, DRAWS = .3048, np.ones((3, 3), bool), 400
LOW, STEP, NEAR = .6, .25, 1.                       # m over the twin's ground the asking starts at, and goes up by; ft beside a square in which something built is its own
THIRD, HALF = 1 / 3, .5                             # of the told squares built: RIGHT; of the piece's squares empty or plant, none built: FALSE
BESIDE = 3                                          # ft: the twin's cells are half a metre wide, so within this of what the map has solid anyhow something built may be that thing's own: no such square speaks for a piece
KNOWN, KNOWN_TOLD = .6, 5                           # today's own kept pieces: the share right, of so many told
ASIDE, ASIDE_MOST = 8, .5                           # and the same pieces laid so many ft aside, eight ways: right at most this share as often, or the judge calls anything right
S1_TOLD, S1_PLACES, S1_FALSE = 5, 3, .25
S3_MOST, D3_LOST = 22, 25
S4_TOLD, S5_TOLD, S6_TOLD = 10, 10, 3
TWO, SHARES = SS.ARMS.index("two walks"), (("to 2%", -1, .02), ("to 5", .02, .05), ("to 10", .05, .1), ("to 20", .1, .2), ("over, which the rule leaves out", .2, 2.))
GRIDS = ("at00", "at26", "at44", "at62")
TALL, WIDE = ((0, 3, "under 3 ft"), (3, 5, "3 to 5"), (5, 99, "over 5")), ((0, 4, "to 4 sq ft"), (4, 8, "4 to 8"), (8, 1e9, "8 or more"))
NO, RIGHT, EMPTY, BUSH, BOXED, NEXT = 0, 1, 2, 3, 4, 5      # what the twin says of a piece: nothing told; built; empty; a plant; in the lock box; built, but beside something solid, which may be all the twin sees
word = lambda x: "HOLDS" if x else "FAILS"  # noqa: E731
n_ = lambda x: f"{int(np.sum(x)):,}"  # noqa: E731


def squares(tw, m, at, top):
    """Of these squares (top: m over the ground): 1 the twin has something built within NEAR ft between LOW and top; else 2 empty, 3 a plant over the square itself; 0 nothing told. And whether the lock box has it"""
    import tune_shapes as TS
    E, N = np.c_[at % m.W + m.frame[0] + .5, at // m.W + m.frame[1] + .5].T * FT; built, empty, plant = np.zeros(len(at), bool), np.zeros(len(at), int), np.zeros(len(at), int); top = np.maximum(np.asarray(top, float), LOW + STEP / 2)
    for h in np.arange(LOW, max(float(top.max(initial=0)), LOW) + 1e-6, STEP):
        on = h <= top + 1e-9
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                v = tw.verdict(tw.cell(E + a * NEAR * FT, N + b * NEAR * FT, np.full(len(at), h))[0]); built |= on & (v == TS.BUILT)
                if not (a or b):
                    empty += on & (v == TS.EMPTY); plant += on & (v == TS.PLANT)
    q = tw.square(E, N); return np.where(built, RIGHT, np.where((empty > 0) & (empty >= plant), EMPTY, np.where(plant > 0, BUSH, NO))), (q >= 0) & ~np.asarray(tw.mine)[np.maximum(q, 0)]


def neighbours(m, on):
    """What the map has solid but for these squares (a ceiling of ARCore's is none: nothing stands under it), BESIDE ft about it"""
    o = (m.open() if hasattr(m, "open") else m.solid) & ~on; return ndimage.binary_dilation(o, S8, iterations=BESIDE) if o.any() else o


def verdict(of, n, say, box, near):
    """of: whose each square is, say: what the twin says of it, near: beside something solid -> of each piece what it is told, and whether it is beside something. A piece half of whose squares or more are clear is told by those alone"""
    c = lambda x: np.bincount(of, x, n); size, clear = c(None), c(~near); by = (clear < .5 * size); ask = ~near | by[of]; size, (told, right, emp, bush) = c(ask), (c(ask & (say == k) if k else ask & (say > 0)) for k in (NO, RIGHT, EMPTY, BUSH)); good = (right >= THIRD * told) & (right > 0)  # noqa: E731
    return np.where(c(box) > 0, BOXED, np.where(good, np.where(by, NEXT, RIGHT), np.where(emp + bush >= HALF * np.maximum(size, 1), np.where(bush > emp, BUSH, EMPTY), NO))), by


def pieces(tw, m, on, top):
    """The pieces of a mask -> of each: its squares, what the twin says of it, whether it is beside something solid, how high it stands (ft), which place 8 m wide it lies in, and `at`, its first square, by which the map's own piece is found"""
    import own_ground_judge as OJ
    lab, n = ndimage.label(on, S8); at = np.flatnonzero(on); of = lab.ravel()[at] - 1; P = dict(size=np.bincount(of, minlength=n), says=np.zeros(n, int), beside=np.zeros(n, bool), tall=np.zeros(n), place=np.zeros(n, np.int64), at=np.zeros(n, np.int64))
    if n:
        say, box = squares(tw, m, at, top.ravel()[at]); P["says"], P["beside"] = verdict(of, n, say, box, neighbours(m, on).ravel()[at]); P["at"] = at[np.unique(of, return_index=True)[1]]; P["tall"] = np.array([top.ravel()[at[of == i]].max() for i in range(n)]) / FT
        E = np.c_[P["at"] % m.W + m.frame[0] + .5, P["at"] // m.W + m.frame[1] + .5].T * FT; P["place"] = OJ.places(tw.zone)[np.maximum(tw.square(*E), 0)]
    return P


def aside(tw, m, on, top):
    """These pieces laid ASIDE ft off, eight ways, where the map has nothing solid -> how many are told, how many of those right. A judge that says right there as often as in their own place says nothing"""
    lab, n = ndimage.label(on, S8); at = np.flatnonzero(on); of = lab.ravel()[at] - 1; y, x = at // m.W, at % m.W; near = neighbours(m, on & False).ravel(); t = r = 0
    for a in (-ASIDE, 0, ASIDE):
        for b in (-ASIDE, 0, ASIDE):
            k = (y + a >= 0) & (y + a < m.H) & (x + b >= 0) & (x + b < m.W) if a or b else np.zeros(len(at), bool)
            if k.any():
                q = (y + a)[k] * m.W + (x + b)[k]; say, box = squares(tw, m, q, top.ravel()[at][k]); v, by = verdict(of[k], n, say, box, near[q]); v = v[~by]; t += int(np.isin(v, (RIGHT, EMPTY, BUSH)).sum()); r += int((v == RIGHT).sum())
    return t, r


def cut(P, k):
    return {x: v[k] for x, v in P.items()}


def tally(P):
    """-> pieces told right, empty, a plant, not told, in the lock box, built but beside something solid; sq ft right, false"""
    s, z = P["says"], P["size"]; return [int((s == k).sum()) for k in (RIGHT, EMPTY, BUSH, NO, BOXED, NEXT)] + [int(z[s == RIGHT].sum()), int(z[(s == EMPTY) | (s == BUSH)].sum())]


def told(P):
    r, e, b, no, box, by, sr, sf = tally(P); return f"{len(P['size'])} pieces, {n_(P['size'])} sq ft: right {r}, FALSE {e + b} ({e} empty, {b} a plant), built but beside something solid {by} (counted for nothing), not told {no}, in the lock box {box} (counted, not told); sq ft right {sr}, false {sf}"


def bands(P):
    out = []
    for key, B in (("tall", TALL), ("size", WIDE)):
        for lo, hi, nm in B:
            k = (P[key] >= lo) & (P[key] < hi) if key == "tall" else (P[key] > lo) & (P[key] <= hi)
            if k.any():
                r, e, b = tally(cut(P, k))[:3]; out.append(f"{nm} {r}/{e + b}/{int(k.sum()) - r - e - b}")
    return ", ".join(out) or "none"


def null(P, new, r):
    """S5: of the pieces today drops (P; new: those the rule takes), as many sq ft at random -> the rule's own share right, the 95th of the draws, or None where there is nothing to tell apart"""
    s, z = P["says"], P["size"].astype(float); t = np.isin(s, (RIGHT, EMPTY, BUSH)); false = z[(s == EMPTY) | (s == BUSH)].sum(); share = lambda k: (z[k & (s == RIGHT)].sum() / z[k & t].sum()) if z[k & t].sum() else np.nan  # noqa: E731
    if false < S5_TOLD or not (new & t).any():
        return None, false
    want, x = z[new].sum(), []
    for _ in range(DRAWS):
        o = r.permutation(len(z)); k = np.zeros(len(z), bool); k[o[:int(np.searchsorted(np.cumsum(z[o]), want - 1e-9)) + 1]] = True; x.append(share(k))
    return (share(new), float(np.nanpercentile(x, 95))), false


def layers(b, d):
    """The dump's small_* on the frame of the maps, or {}"""
    f = os.path.join(d, "square-tops.npz"); D = np.load(f) if b.dump and os.path.exists(f) else {}
    return {**{k[6:]: b.put(D[k]) if D[k].ndim == 2 and D[k].shape == b.shape else D[k] for k in D.files if k.startswith("small_")}, "grid": str(D["gund_arm"]) if "gund_arm" in D else "at00"} if "small_acts" in D else {}


def judge(a, b, tw, box, made, say):
    L = layers(b, made[1])
    if not L:
        return None
    acts, W = bool(L["acts"]), {}; st = L["state"]; U = (st & SS.ASKED > 0) & (st & SS.ANYHOW == 0); old, rule = U & (st & SS.KEEPS > 0), U & (st & SS.TAKES > 0); new = rule & ~old & (b.solid if acts else ~b.solid); gone = U & ~rule; top = np.r_[0., L["t_top"]][L["piece"]]
    say(f"6.110, SMALL SOLIDS THE WALKS ALONE HOLD ({b.name}, made with {'small-seen' if acts else 'small-why'}, grid {L['grid']}). A piece is RIGHT where the twin has something built within 1 ft of a third of its told squares, else FALSE where half of it or more is empty or a plant; within {BESIDE} ft of what else is solid nothing built speaks for it. The rules are 6.110 (6)'s.")
    P = {k: pieces(tw, b, m, top) for k, m in (("kept", old), ("new", new), ("gone", gone))}
    for k, nm in (("kept", "TODAY KEEPS"), ("new", "ADDED BY TWO WALKS" if acts else "TWO WALKS WOULD ADD"), ("gone", "STILL DROPPED")):
        say(f"   {nm}: {told(P[k])}. Right/false/not told (the lock box among them), by height and size: {bands(P[k])}.")
    low = pieces(tw, b, L["low"].astype(bool), np.full(U.shape, 1.)); say(f"   GONE BEFORE ANY LOOK (cut a., low and lone), a print: {told(low)}.")
    clear = {k: cut(v, ~v["beside"]) for k, v in P.items()}; r, e, p, *_ = tally(clear["kept"]); t = r + e + p; t8, r8 = aside(tw, b, old, top); luck = r8 / t8 if t8 else np.nan; W["known"] = "NOT TOLD" if t < KNOWN_TOLD or t8 < KNOWN_TOLD else word(r >= KNOWN * t and luck <= ASIDE_MOST * r / t)
    say(f"   KNOWN ANSWERS FIRST: of today's own kept pieces, those clear of what else is solid, right {r} of {t} told ({100 * KNOWN:.0f}% asked, {KNOWN_TOLD} told); the same pieces laid {ASIDE} ft aside, eight ways: right {r8} of {t8} ({ASIDE_MOST:.1f} of their own share at most): {W['known']}." + ({"HOLDS": "", "FAILS": " THE JUDGE CAN NOT TELL SMALL THINGS HERE: ALL BELOW IS VOID.", "NOT TOLD": " Whether the judge can tell small things is not known: what is below is read with that."}[W["known"]]))
    if a is not None:
        x = SS.against(made[0], made[1]); W["S0"] = x[0] if x else "NOT TOLD"; say("   " + (x[1] if x else "S0: NOT TOLD here, the map beside it stands on another grid or this one was made with no word that says so: it is read under the first map of its own run."))
    N = clear["new"]; r, e, p, *_ = tally(N); k = np.isin(N["says"], (RIGHT, EMPTY, BUSH)); pl = len(np.unique(N["place"][k])); t = r + e + p; f = e + p; _, _, _, no, bx, _, sr, sf = tally(P["new"]); X = tally(cut(P["new"], P["new"]["beside"])); br, bf = X[5], X[1] + X[2]
    W["S1 here"] = "VOID" if W["known"] == "FAILS" else s1(np.array([t]), np.array([f]), np.array([pl]), np.array([br]), np.array([bf]))
    say(f"   S1 AT THIS GRID: {t} told clear of what else is solid, in {pl} places 8 m wide ({S1_TOLD} and {S1_PLACES} asked), false {f}; beside something solid {br + bf} told, false {bf}; {100 * S1_FALSE:.0f}% false at most of either ({S1_TOLD} told, for those beside): {W['S1 here']}. The four grids are read together by small_judge.py table."); say(f"   SMALL-PAIR grid {L['grid']} map {b.name}: added pieces told {t} right {r} false {f} places {pl}; beside right {br} false {bf}; sq ft right {sr} false {sf}; known {W['known']}; not told {no} lock box {bx}.")
    A = pieces(tw, b, U & ~old, top); A = cut(A, ~A["beside"]); share = [rule.ravel()[i] for i in A["at"]]; x, f = null(A, np.array(share, bool), np.random.default_rng(6110)); W["S5"] = "NO WORD" if x is None else "VOID" if W["known"] == "FAILS" else word(x[0] > x[1])
    say(f"   S5, THE NULL: of what today drops {f:.0f} sq ft are told false ({S5_TOLD} asked)" + (": nothing to tell apart here, no word." if x is None else f"; right of what is told, by two walks {100 * x[0]:.0f}%, by as many sq ft at random {100 * x[1]:.0f}% at the 95th of {DRAWS}: {W['S5']}."))
    arms(b, L, U, top, tw, say)
    if "t_share" in L:      # (the bar of a fifth is a guess: the bushes it lets by read 2 to 16% on made-up yards, 6.110 (7))
        sh, two = np.r_[1., L["t_share"]][L["piece"]], U & ~old & (L["arms"] >> TWO & 1).astype(bool); say("   BY HOW MUCH OF IT IS CALLED A PLANT, a print of all that two walks saw and today drops, pieces right/false/not told: " + "; ".join(f"{nm} {'/'.join(str(x) for x in (lambda q: (q[0], q[1] + q[2], q[3] + q[4] + q[5]))(tally(pieces(tw, b, two & (sh > lo) & (sh <= hi), top))))}" for nm, lo, hi in SHARES) + ".")
    if a is not None:
        rival(a, b, L, acts, top, tw, made, W, say)
    if box is not None:
        if W.get("S0") != "HOLDS" or W["S1 here"] == "FAILS" or W["known"] == "FAILS" or not acts:
            W["S6"] = "NOT OPENED"; say("   S6, the lock box: NOT OPENED: the map must be made with small-seen, S0 hold, and neither the known answers nor S1 at this grid fail.")
        else:
            q = pieces(box(), b, new, top); q = cut(q, ~q["beside"]); r, e, p, *_ = tally(q); W["S6"] = "NOT TOLD" if r + e + p < S6_TOLD else word(r > e + p); say(f"   S6, THE LOCK BOX, opened, FRESH: added there: right {r}, false {e + p}, not told {tally(q)[3]} ({S6_TOLD} told asked): {W['S6']}.")
    say(f"   THE WORDS OF 6.110 HERE: {W}. S2 and S3 are the table's."); return W


def s1(t, f, pl, br, bf):
    """S1, of one grid or of four: so many told, clear of what else is solid, in so many places at one of them; a quarter false at most, and of those beside something solid too where five are told"""
    if not ((t >= S1_TOLD) & (pl >= S1_PLACES)).any():
        return "NOT TOLD"
    n = br.sum() + bf.sum(); return word(f.sum() <= S1_FALSE * t.sum() and (n < S1_TOLD or bf.sum() <= S1_FALSE * n))


def arms(b, L, U, top, tw, say):
    out = []
    for i, nm in enumerate(SS.ARMS):
        m = U & (L["arms"] >> i & 1).astype(bool); *_, sr, sf = tally(pieces(tw, b, m, top)); out.append(f"{nm} {n_(m)} sq ft, {sr}/{sf}")
    say("   EACH ARM, from this one making, a print: sq ft kept, and of them right/false: " + "; ".join(out) + ".")


def rival(a, b, L, acts, top, tw, made, W, say):
    """S4, where the map beside it was made with another bar (new=walkonly=8) and its own dump says so"""
    M = layers(a, made[0])
    if not M or float(M["bar"]) == float(L["bar"]):
        return
    if not acts:
        W["S4"] = "NOT TOLD"; say("   S4: NOT TOLD, the map asked was not made with small-seen."); return
    # by the SQUARE: the rival's fill joins its pieces and what lies between them into one
    R, near = [], neighbours(b, b.solid & ~a.solid).ravel()      # (b.solid & ~a.solid taken out: what both have)
    for x, y in ((b, a), (a, b)):
        at = np.flatnonzero(x.solid & ~y.solid); q, bx = squares(tw, x, at, np.maximum(x.top.ravel()[at] * FT, LOW)); q = np.where((q == RIGHT) & near[at], NEXT, q)[~bx]; R.append((len(at), int((q == RIGHT).sum()), int(np.isin(q, (EMPTY, BUSH)).sum())))
    d = [r - f for _, r, f in R]; W["S4"] = "VOID" if W["known"] == "FAILS" else "NOT TOLD" if sum(r + f for _, r, f in R) < S4_TOLD else word(d[0] > d[1])
    say(f"   S4, THE RIVAL ({a.name}, a bar of {float(M['bar']):.0f} sq ft), by the square: clear of what both have solid ({S4_TOLD} told asked): solid here alone {R[0][0]} sq ft, right {R[0][1]}, false {R[0][2]}; solid in the rival alone {R[1][0]}, right {R[1][1]}, false {R[1][2]}. Right less false {d[0]:+d} against {d[1]:+d}: {W['S4']}.")


# ---------------------------------------------------------------- the four grids and the fused model, out of the logs

SMALL = re.compile(r"SMALL-PAIR grid (at\d\d) map (\w+): added pieces told (\d+) right (\d+) false (\d+) places (\d+); beside right (\d+) false (\d+); sq ft right (\d+) false (\d+); known (\w+(?: \w+)?);")
LEVEL = re.compile(r"LEVEL-PAIR grid (at\d\d) map (\w+): at 80, in: today ([\d.]+) level ([\d.]+) one ([\d.]+) against ([\d.]+); squares (\d+) planes (\d+)")


def table(logs, say=print):
    import own_heights_judge as HJ
    W = {}; text = "\n".join(logs); V, S, _, odd = HJ.gather(logs); say("THE FOUR GRIDS AND THE FUSED MODEL (docs/TWIN-TUNING.md 6.110 and 6.111), out of the bench's own logs.")

    def by_grid(rx, nm):
        G = {}
        for m in rx.finditer(text):
            G.setdefault(m[1], []).append((m[2], m.groups()[2:]))
        bad = [f"{g} WANTING" for g in GRIDS if g not in G] + [f"{g} told twice and not alike ({', '.join(x[0] for x in G[g])})" for g in G if len({x[1] for x in G[g]}) > 1]
        say(f"  {nm}: " + "; ".join(f"{g} {G[g][0][0]}" for g in GRIDS if g in G) + ("" if not bad else ". " + "; ".join(bad) + ": NOT TOLD")); return None if bad else [G[g][0][1] for g in GRIDS]
    if q := by_grid(SMALL, "6.110, what two walks add"):
        t, right, false, pl, br, bf, sr, sf = np.array([[float(x) for x in g[:8]] for g in q]).T; void = any(g[8] == "FAILS" for g in q); d, c, w = HJ.pairs(sr - sf, True); W["S1"], W["S2"] = ("VOID", "VOID") if void else (s1(t, false, pl, br, bf), w); j = lambda v, p="{:.0f}": "/".join(p.format(x) for x in v)  # noqa: E731
        say(f"    S1: told clear of what else is solid {j(t)} in {j(pl)} places ({S1_TOLD} in {S1_PLACES} at one grid at least), false {j(false)}, {100 * false.sum() / max(1, t.sum()):.0f}% of all four together; beside something solid told {j(br + bf)}, false {j(bf)} ({100 * S1_FALSE:.0f}% at most of either): {W['S1']}. S2: right less false sq ft {j(sr - sf, '{:+.0f}')}, mean {d:+.1f}, chance alone {c:.1f}: {W['S2']}." + (" THE JUDGE'S KNOWN ANSWERS FAIL at one grid or more: VOID." if void else ""))
    if q := by_grid(LEVEL, "6.111, a floor's level at 80"):
        x = np.array(q, float); d, c, w = HJ.pairs(x[:, 1] - x[:, 0]); W["D1 pairs"] = w; say(f"    D1, the pairs, in: today {'/'.join(f'{v:.1f}' for v in x[:, 0])}, level {'/'.join(f'{v:.1f}' for v in x[:, 1])}, nearer by {d:.2f}, chance alone {c:.2f}: {w}. Squares {'/'.join(f'{v:.0f}' for v in x[:, 4])}, planes {'/'.join(f'{v:.0f}' for v in x[:, 5])}. (=one is one number a plane as today is, and reads as today here whatever it says.)")
    # S3 AND D3: NEW LESS TODAY'S OWN MAP AT THE SAME GRID. The words keep the grid and every dot, so C, the chance between grids, is no part of the difference (6.109 (5) d) and is told beside
    trial = {m[1] for m in re.finditer(r"== ([a-z0-9]{1,20})\n(?:\S+Z )?MADE WITH: turned back \[.*?\], on trial \[(?!nothing\])", text)}; plain = {}
    for k, (g, w, _) in S.items():
        if g and k not in trial and "fused false" in V.get(k, {}) and not any(x.split("=")[0] in ("small-seen", "deck-level", "small-why") for x in w):
            plain.setdefault(g, []).append(k)
    twice = [g for g, k in plain.items() if len({(V[x]["fused false"], V[x]["fused right"]) for x in k}) > 1]; pair, acts = {}, {}
    if twice:
        say(f"  THE FUSED MODEL: today's map at {', '.join(twice)} is told twice and not alike ({', '.join(x for g in twice for x in plain[g])}): S3 and D3 VOID there.")
    for k in V:
        g, w = S.get(k, (None, ()))[:2]; act = " ".join(x for x in w if x == "small-seen" or x.startswith("deck-level") and x != "deck-level=why")
        if act and "fused false" in V[k]:
            if g not in plain or g in twice:
                say(f"    {k} ({act}): no score of today's map at its grid ({g}) in these logs: NOT TOLD."); continue
            t = V[plain[g][0]]; pair.setdefault(act, {})[g] = (V[k]["fused false"] - t["fused false"], V[k]["fused right"] - t["fused right"]); acts.setdefault(act, []).append(f"{k} less {plain[g][0]}")
    for act, G in pair.items():
        f, r = (np.array([v[i] for v in G.values()]) for i in (0, 1)); y = lambda bad: "NOT TOLD" if "at00" not in G else word(bad <= 0)  # noqa: E731
        W[act] = (y(max(f.mean(), G.get("at00", (0, 0))[0]) - S3_MOST), y(-min(r.mean(), G.get("at00", (0, 0))[1]) - D3_LOST)); say(f"  THE FUSED MODEL, {act} ({', '.join(acts[act])}): FALSE cells {'/'.join(f'{x:+.0f}' for x in f)} ({S3_MOST} more at most, at grid 0 and in the mean): {W[act][0]}; right {'/'.join(f'{x:+.0f}' for x in r)} ({D3_LOST} fewer at most, the same): {W[act][1]}.")
    if all(g in plain for g in HJ.DRAWS):
        F, R = (HJ.chance([V[plain[g][0]][c] for g in HJ.DRAWS]) for c in ("fused false", "fused right")); say(f"  BESIDE IT, in no rule: today's eight draws: false m {F[0]:.1f}, C {F[2]:.1f}; right m {R[0]:.1f}, C {R[2]:.1f}: what another grid alone does.")
    if odd:
        say("  ODD in the logs: " + "; ".join(odd)[:500] + ".")
    return W


# ---------------------------------------------------------------- self-test

class Flat:
    """A made-up twin of fused squares half a metre wide over a yard of 80 by 60 ft, its places TWO numbers a row, as the clean twin's are. The lock box: its east end"""

    def __init__(self, things=(), box=False):
        import tune_shapes as TS
        self.w, self.h, self.nz = 50, 38, 12; self.G = dict(w=50, h=38, nz=12, z0=-.5, dz=.5); y, x = np.indices((38, 50)); self.x, self.y = ((x.ravel() + .5) * .5 / FT, (y.ravel() + .5) * .5 / FT); self.g = np.zeros(1900); self.v = np.full((1900, 12), TS.EMPTY, np.uint8); self.v[:, 0] = TS.NONE; inn = self.x > 68; self.mine = inn if box else ~inn; self.zone = np.c_[np.floor(self.x / 20), np.floor(self.y / 20)].astype(np.int64); self.box = box
        for (x0, x1, y0, y1, tall), v in things:
            k = (self.x > x0 - .8) & (self.x < x1 + .8) & (self.y > y0 - .8) & (self.y < y1 + .8); self.v[np.ix_(k, (np.arange(12) - 1) * .5 < tall * FT)] = v

    def square(self, e, n):
        c, r = np.floor(np.asarray(e) / .5).astype(int), np.floor(np.asarray(n) / .5).astype(int); ok = (c >= 0) & (r >= 0) & (c < self.w) & (r < self.h); return np.where(ok, r * self.w + c, -1)

    def cell(self, e, n, h):
        s = self.square(e, n); l = np.floor((h + .5) / .5).astype(int); ok = (s >= 0) & self.mine[np.maximum(s, 0)] & (l >= 0) & (l < self.nz); return np.where(ok, s * self.nz + l, -1), np.where(ok, s, -1)

    def verdict(self, i):
        import tune_shapes as TS
        return np.where(i >= 0, self.v.ravel()[np.maximum(i, 0)], TS.NONE)


class Map:
    def __init__(self, name, solid, top):
        self.name, self.solid, self.top, self.dump, self.shape = name, solid, top, True, solid.shape; self.H, self.W = solid.shape; self.frame = (0, 0, self.W, self.H)

    def put(self, a):
        return a


def selftest(say=print):
    import tempfile

    import own_heights_judge as HJ
    import tune_shapes as TS
    H, W = 60, 80; m = lambda b: (lambda z: (z.__setitem__((slice(b[2], b[3]), slice(b[0], b[1])), True), z)[1])(np.zeros((H, W), bool)); kept = [(3 + 9 * i, 7 + 9 * i, 5, 6) for i in range(6)]; walls = [(3 + 9 * i, 9 + 9 * i, 30, 31) for i in range(6)]; bush, air, far = (4, 7, 45, 48), (30, 33, 45, 48), (72, 78, 30, 31); say0 = lambda *_: None  # noqa: E731
    base = np.zeros((H, W), bool); base[52:58, 5:60] = True; K, N, D = (np.any([m(b) for b in x], 0) for x in (kept, [*walls, bush, far], [air])); lab = ndimage.label(K | N | D, S8)[0]; n = lab.max(); tops = np.where(np.isin(np.arange(1, n + 1), np.unique(lab[K])), 4.5 * FT, 2.6 * FT); low = m((60, 62, 20, 22))
    st = (K | N | D) * SS.ASKED + K * SS.KEEPS + (K | N) * SS.TAKES; bits = np.where(K, 511, np.where(N, 1 << 7 | 1 << 3, 1 << 3)).astype(np.uint16)
    with tempfile.TemporaryDirectory() as t:
        def put(nm, acts, bar=16., state=st, solid=None, grid=None):
            d = f"{t}/{nm}"; os.makedirs(d, exist_ok=True); np.savez(f"{d}/square-tops.npz", small_acts=acts, small_bar=bar, small_piece=lab, small_state=state.astype(np.uint8), small_arms=bits, small_low=low, small_t_top=tops, small_t_walks=np.full(n, 3), **({"gund_arm": grid} if grid else {})); s = base | K | (N if acts else base) if solid is None else solid; return Map(nm, s, np.where(s, np.where(lab > 0, np.r_[0., tops][lab] / FT, 20.), 0.)), d
        things = [((b[0], b[1], b[2], b[3], 4.5), TS.BUILT) for b in kept] + [((b[0], b[1], b[2], b[3], 2.6), TS.BUILT) for b in walls] + [((*bush, 3.), TS.PLANT), ((*far, 2.6), TS.BUILT)]; tw = Flat(things); boxed = lambda: Flat(things, True); was = SS.against; SS.against = lambda a, b: ("HOLDS", "S0: HOLDS")  # noqa: E731
        try:
            a, b, r8 = put("aa", False), put("bb", True), put("rr", False, 8., solid=base | K | m((3, 60, 28, 34))); out = []; w = judge(a[0], b[0], tw, None, (a[1], b[1]), out.append)
            # six low walls right, a bush false (a plant), one wall in the lock box; what stands in air is still dropped
            line = next(x for x in out if "SMALL-PAIR" in x); assert SMALL.search(line) and list(SMALL.search(line).groups()[2:]) == ["7", "6", "1", "4", "0", "0", "36", "9", "HOLDS"], line
            assert w == {"known": "HOLDS", "S0": "HOLDS", "S1 here": "HOLDS", "S5": "FAILS"} and "not told 0, in the lock box 1" in out[2] and "told; the same pieces laid 8 ft aside, eight ways: right 0 of" in "".join(out).replace("told (", "told; (").replace("asked, 5 told);", "told;") and "FALSE 1 (1 empty, 0 a plant)" in out[3] and all(len(x) < 890 for x in out), (w, out)
            x = judge(r8[0], b[0], tw, boxed, (r8[1], b[1]), out.append); assert x["S4"] == "HOLDS" and x["S6"] == "NOT TOLD" and "right 1, false 0" in out[-2], (x, out[-3:])
            # the rival right where it alone is solid: S4 fails; a judge that sees nothing small: VOID is said; S1 on both sides of a quarter
            tw2 = Flat(things + [((3, 60, 26, 36, 9), TS.BUILT)]); assert judge(r8[0], b[0], tw2, None, (r8[1], b[1]), say0)["S4"] == "FAILS"; w = judge(a[0], b[0], Flat(things[6:]), boxed, (a[1], b[1]), out.append); assert w["known"] == "FAILS" and w["S6"] == "NOT OPENED" and any("VOID" in x for x in out[-9:])
            all_ = Flat([((0, 80, 0, 60, 9), TS.BUILT)]); w = judge(a[0], b[0], all_, boxed, (a[1], b[1]), out.append); assert (w["known"], w["S1 here"], w["S6"]) == ("FAILS", "VOID", "NOT OPENED"), w      # (a judge that calls everything right)
            for bad, want in ((0, "HOLDS"), (1, "FAILS")):      # (7 told: 1 false of 7; 2 of 7 is over a quarter)
                assert judge(a[0], b[0], Flat(things[bad:6] + things[6 + bad:]), None, (a[1], b[1]), say0)["S1 here"] == want
            assert judge(a[0], a[0], tw, None, (a[1], a[1]), out.append)["S1 here"] == "HOLDS" and "WOULD ADD" in out[-10]
        finally:
            SS.against = was
        # S5 by hand: the rule's share over the draws, and not
        P = dict(says=np.array([1] * 6 + [2] * 6), size=np.full(12, 5)); q = np.arange(12) < 6; r = np.random.default_rng(0); (x, y), f = null(P, q, r); assert f == 30 and x == 1 and y < 1 and (lambda v: v[0] < v[1])(null(P, np.arange(12) % 2 == 0, r)[0]) and null(dict(says=np.array([1, 1, 2]), size=np.array([5, 5, 5])), np.array([1, 1, 0], bool), r)[0] is None
        # the four grids and the fused model
        g8 = [2450 + i for i in (0, 4, -3, 2, 5, -6, 1, -2)]; f8 = [740 + i for i in (0, 3, -2, 1, 2, -3, 1, -1)]; made_ = lambda nm, w: f"== {nm}\nMADE WITH: turned back [nothing], on trial [nothing], grids mended [yes], study words [default asked-share tops{w}], 7 walks\n"; score = lambda nm, r, f: f"== {nm}\n  THE FUSED MODEL, everything it holds but roofs: 522,522 cells, 1.1% seen by the twin (in 47 zones, 10% of those there): right {r:,}, FALSE {f:,} = 13% give or take 5\n"  # noqa: E731
        logs = ["".join(made_(f"nk{i}", f" ground-under={d}" if i else "") for i, d in enumerate(HJ.DRAWS)), "".join(score(f"nk{i}", r, f) for i, (r, f) in enumerate(zip(g8, f8))), made_("ss2", " small-seen") + made_("ss4", " deck-level") + made_("ss1", " small-why deck-level=why"), score("ss2", 2460, 745) + score("ss4", 2400, 780)]
        pair = lambda g, sr, sf, t=8, f=1, now=4., br=0, bf=0, kn="HOLDS": f"   SMALL-PAIR grid {g} map q{g}: added pieces told {t} right {t - f} false {f} places 4; beside right {br} false {bf}; sq ft right {sr} false {sf}; known {kn}; not told 3 lock box 1.\n   LEVEL-PAIR grid {g} map q{g}: at 80, in: today 8.0 level {now} one 8.1 against 12.0; squares 90 planes 6.\n"  # noqa: E731
        four = lambda **k: "".join(pair(g, sr, 4, now=x, **k) for g, sr, x in zip(GRIDS, (30, 33, 28, 31), (4., 4.3, 3.9, 4.1)))  # noqa: E731
        good = four(); out = []; w = table(logs + [good], out.append); assert w == {"S1": "HOLDS", "S2": "HOLDS", "D1 pairs": "HOLDS", "small-seen": ("HOLDS", "HOLDS"), "deck-level": ("FAILS", "FAILS")}, (w, out)
        w = table(["".join(pair(g, 9, 4, f=3) for g in GRIDS[:3])], out.append); assert w == {} and "WANTING" in out[-2] and "WANTING" in out[-1]; w = table([good + pair("at26", 99, 0)], out.append); assert "told twice" in "".join(out[-3:]) and "S1" not in w
        for k, want in ((dict(t=4, f=0), "NOT TOLD"), (dict(f=3), "FAILS"), (dict(f=2), "HOLDS"), (dict(br=0, bf=1), "HOLDS"), (dict(br=3, bf=2), "FAILS"), (dict(kn="NOT TOLD"), "HOLDS"), (dict(kn="FAILS"), "VOID")):      # (four grids, one false piece each beside something solid: four told, too few to speak)
            assert table([four(**k)], say0)["S1"] == want, (k, want)
        # S3 and D3 are asked of today's map at the SAME grid: a map at grid 2 is held to nk2, told twice and not alike is VOID, with no map of today's at its grid nothing is told
        w = table(logs + [made_("ss8", " small-seen ground-under=at26"), score("ss8", 2447, 765)], out.append); assert w["small-seen"] == ("HOLDS", "HOLDS") and "+5/+27" in out[-3], out[-4:]; assert table([made_("ss2", " small-seen"), score("ss2", 9, 9)], say0) == {} and table(logs + [made_("ss0", ""), score("ss0", 2450, 741)], say0).get("small-seen") is None
    # beside a wall the map has, the twin's wall speaks for no piece; one built square in ten is no wall
    P, by = verdict(np.repeat(np.arange(4), 10), 4, np.r_[[RIGHT] * 10, [RIGHT] * 10, [RIGHT] + [EMPTY] * 9, [EMPTY] * 3 + [RIGHT] * 7], np.zeros(40, bool), np.r_[[False] * 10, [True] * 10, [False] * 10, [False] * 3 + [True] * 7]); assert P.tolist() == [RIGHT, NEXT, EMPTY, NEXT] and by.tolist() == [False, True, False, True], (P, by)
    say("small_judge selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif sys.argv[1:2] == ["table"] and len(sys.argv) > 2:
        table([open(f, errors="replace").read() for f in sys.argv[2:]])
    else:
        raise SystemExit(__doc__)
