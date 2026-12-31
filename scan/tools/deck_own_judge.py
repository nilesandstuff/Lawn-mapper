#!/usr/bin/env python3
"""
WHAT THE TWIN SAYS OF THE OPEN DECKS, BY WHO MADE THEM (core session, 2026-12-31; docs/TWIN-TUNING.md 6.106). For the bench alone, called by walls_split.py for a map made with the study words `deck-why` or `deck-own` and `tops`. The twin judges here and is no input of a map.

  judge(a, b, tw, box, made, say)   a: the map made without deck-own (walls_split.py Made, or None), b: the map asked, tw: the twin without its lock box, box: (a call that makes it) or None, made: the folders of a and b -> {row: word}
  The numbers of the rows are 6.106 (4)'s, written before any run. Sizes, shares and heights are printed, no place.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_own as DO  # noqa: E402

FT = .3048
C_TOLD, C1, C2, SPREAD = 40, .8, .6, 3                             # the causes: false squares told; by a plane alone; of those the walks' own cells do not bear; on so many planes and in so many places 8 m wide
O1_MOST, O1_REST, O2_LOST, O2_TOLD, O2_YES, O5_TOLD, O5_NONE, O5_LOST = 53, .75, 1, 20, .15, 10, .8, 2
O2_ASKED, O2_BOARDS, O5_PLANES = 4, .1, 2                          # yes squares the word can touch at all (made by a plane alone), or O2 has nothing to say; of what goes and is told, the share where the twin has a deck's BOARDS at any height; planes the lock box must hear of
SAID = {1: "a deck's boards", 3: "a raised level and no deck", 2: "a deck or a raised level at another height", 0: "only ground", -1: "no level"}
OVER = ("open in the map", "a ceiling, with the boards in the layer of 6.104", "a roof over open air", "solid, a ceiling of ARCore's", "solid by the walks' own walls", "solid by a lidar shape, a fill or a step not told", "a pool", "turf", "paving", "porous ground", "a plant", "nothing said of it", "never looked at")
sh = lambda n, d: f"{100 * n / d:.0f}%" if d else "-"  # noqa: E731


def layers(b, d):
    """The dump's why_* on the frame of the maps, or {}"""
    f = os.path.join(d, "square-tops.npz"); D = np.load(f) if b.dump and os.path.exists(f) else {}
    return {k[4:]: b.put(D[k]) if D[k].ndim == 2 and D[k].shape == b.shape else D[k] for k in D if k.startswith("why_")} if "why_made" in D else {}


def places(tw, m, at):
    """Which 8 m place of the twin each square lies in, and whether the lock box holds it"""
    q = tw.square(*(np.c_[at % m.W + m.frame[0] + .5, at // m.W + m.frame[1] + .5] * FT).T); return np.asarray(tw.zone)[np.maximum(q, 0)], (q >= 0) & ~np.asarray(tw.mine)[np.maximum(q, 0)]


def near(tw, m, at, up, kinds=(1,)):
    """The twin's levels of these kinds within 9 in of each square's middle -> how much higher the nearest in height lies than `up`, ft; nan where there is none"""
    from scipy.spatial import cKDTree
    out = np.full(len(at), np.nan); d = tw.of("ground", "level_height"); k = np.isin(d["kind"], kinds)
    if not k.any() or not len(at):
        return out
    P = tw.to_map(np.c_[(d["ix"][k] + .5) * FT, d["y"][k], (d["iz"][k] + .5) * FT]); E = np.c_[at % m.W + m.frame[0] + .5, at // m.W + m.frame[1] + .5] * FT; g = tw.g[np.maximum(tw.square(*E.T), 0)]
    for i, j in enumerate(cKDTree(P[:, :2]).query_ball_point(E, .75 * FT)):
        if j and np.isfinite(g[i]):
            v = P[j, 2] - g[i] - up[i]; out[i] = v[np.argmin(np.abs(v))] / FT
    return out


def judge(a, b, tw, box, made, say):
    import walls_split as WS
    L = layers(b, made[1])
    if not L:
        return None
    acts = str(L["acts"]) == "deck-own"; W = {}; f = lambda n: f"{int(n):,}"; r = lambda m: m.ravel(); tag = "deck-own" if acts else "deck-why"  # noqa: E731
    say(f"6.106, OPEN DECKS BY AN OUTLINE OF ARCORE'S ({b.name}, made with {tag}). A print of what the twin says; the squares it judges are the ones the matter was found on, NOT FRESH, but the lock box's.")

    def told(m, L_, T, where):
        """(who made them, what the twin says, the place, the plane, let go or not) of a map's open squares, and those let go of"""
        at = np.flatnonzero(where); up = np.where(r(m.today)[at] > 0, r(m.today)[at], r(L_["high"])[at] if L_ else 0.); return at, up, WS.on_level(T, m, at, up)
    here = b.today > 0; gone = (L["state"] == DO.LET) if acts else np.zeros_like(here); at, up, o = told(b, L, tw, here | gone); mk, st, let, pl, zone = r(L["made"])[at], r(gone)[at], r(L["let"])[at].astype(bool), r(L["plane"])[at], places(tw, b, at)[0]; yes, no = np.isin(o, (1, 3)), np.isin(o, (0, 2)); off = near(tw, b, at, up, (1, 2)); inside = places(tw, b, at)[1]
    for k, nm in [(k, DO.MADE[k]) for k in (3, 2, 1, 4)] + [(0, "all of them")]:
        for s, w in ((~st, "in the map"), (st, "LET GO OF")):
            m = s & ((mk == k) | (k == 0))
            if m.any():
                v = off[m & np.isfinite(off)]; say(f"   (i) {nm.upper()}, {w}: {f(m.sum())} sq ft, {f((m & inside).sum())} of them in the lock box (counted, not told). The twin: " + ", ".join(f"{SAID[q]} {f((m & (o == q)).sum())}" for q in (1, 3, 2, 0)) + f", nothing {f((m & (o < 0) & ~inside).sum())}. So yes on {sh((m & yes).sum(), (m & (yes | no)).sum())} of {f((m & (yes | no)).sum())} told; the nearest level of its own less the map's height, 20/50/80%: {DO.at_(v, '{:+.1f}')} ft on {len(v)}.")
    if a is None and not acts:
        W["O0"] = "NOT TOLD"; say("   O0: NOT TOLD, no other map stands beside it.")
    elif not acts:
        d = [q for i, nm in ((0, ""), (1, "surfaces-map ")) for k in sorted((set(a.raw[i]) | set(b.raw[i])) - {"at", "made", "ms"}) for q in WS.differ(a.raw[i], b.raw[i], k, nm)]; W["SAME"] = "YES" if not d else "NO"; say(f"   THE FIRST CHECK, deck-why moves nothing, against {a.name}: " + ("every layer of both files is the same." if not d else "NOT THE SAME: " + ", ".join(d) + ". STOP: the runs are not to be read further."))
    # THE CAUSES (of the squares in the map without deck-own: those of this one and those it let go of)
    F = no; n = int(F.sum()); alone = F & (mk == DO.PLANE); bare = alone & ~r((L["flags"] & DO.HOLDS) > 0)[at]; np_, nz = len(np.unique(pl[bare])), len(np.unique(zone[bare]))
    x = [alone.sum() / n if n else 0, bare.sum() / alone.sum() if alone.any() else 0]; W["C1"], W["C2"], W["C3"] = ("NOT TOLD",) * 3 if n < C_TOLD else ("HOLDS" if x[0] >= C1 else "FAILS", "HOLDS" if x[1] >= C2 else "FAILS", "HOLDS" if np_ >= SPREAD and nz >= SPREAD else "FAILS")
    say(f"   THE CAUSES, of {n} false squares told ({C_TOLD} asked). C1, a plane ALONE made them: {f(alone.sum())}, {100 * x[0]:.0f}% ({100 * C1:.0f} asked): {W['C1']}. C2, the walks' own cells do not bear it within 3 ft, or it lies under 1 ft over its own walk's ground: {f(bare.sum())}, {100 * x[1]:.0f}% of those ({100 * C2:.0f} asked): {W['C2']}. C3, no one outline's fault: {np_} planes, {nz} places 8 m wide ({SPREAD} of each asked): {W['C3']}." + ("" if acts else f" deck-own would let go of {f((F & let).sum())} of the false and {f((yes & let).sum())} of the {f(yes.sum())} yes."))
    # (ii) WHERE THE TWIN HAS A DECK, WHAT HAS THE MAP
    t = np.arange(b.H * b.W); d = near(tw, b, t, np.zeros(len(t)), (1,)); on = np.isfinite(d); K, S = b.put(WS.un(b.raw[1], "kinds") + 1).astype(int) - 1, b.put(WS.un(b.raw[0], "kinds")); step = np.where(b.solid, b.step, -1); own = np.isin(step, (WS.OWNC, WS.BOTH, WS.PLANE, WS.HOT)); roofed = b.air > 0 if b.air is not None else here & False; layer = b.deck > 0 if b.deck is not None else here & False
    c = np.select([here, layer, roofed | (K == 7) & ~b.solid, b.ceil, b.solid & own, b.solid, K == 6, np.isin(K, (1, 9)), np.isin(K, (2, 10)), K == 3, K == 8, S != 255], range(12), 12).ravel(); cells = r(L["cells"]) >= DO.CELLS; J = json.load(open(os.path.join(made[1], "lidar-built.json"))); lk = np.zeros((b.H, b.W), np.uint8); q = WS.un(J, "kinds"); y, z = np.nonzero(q); v = q[y, z]; y, z = y + int(J["j0"]) - b.frame[1], z + int(J["i0"]) - b.frame[0]; k = (y >= 0) & (z >= 0) & (y < b.H) & (z < b.W); lk[y[k], z[k]] = v[k]; lk = lk.ravel()
    solid = on & np.isin(c, (3, 4, 5)); W["ii"] = int(solid.sum()); say(f"   (ii) WHERE THE TWIN HAS A DECK'S BOARDS outside the lock box, {f(on.sum())} sq ft ({DO.at_(d[on])} ft up), the map has: " + "; ".join(f"{nm} {f((on & (c == i)).sum())} (the walks' built cells on {f((on & (c == i) & cells).sum())}, a building or a structure of the lidar's on {f((on & (c == i) & np.isin(lk, (1, 4))).sum())})" for i, nm in enumerate(OVER) if (on & (c == i)).any()) + f". Solid in all {f(solid.sum())}: " + ("50 or more, a section of its own on what is said solid over boards." if solid.sum() >= 50 else "under 50, no matter of its own."))
    if acts:
        rule(a, b, L, tw, box, made, told, W, say)
    say(f"   THE WORDS OF 6.106 HERE: {W}. What each leads to is written there; none is moved by what it says."); return W


def rule(a, b, L, tw, box, made, told, W, say):
    if a is None:
        W.update(O0="NOT TOLD", O1="NOT TOLD", O2="NOT TOLD", O5="NOT TOLD"); say("   O0 to O2: NOT TOLD, no map made without deck-own stands beside it."); return
    W["O0"], _, s = DO.against(made[0], made[1]); say("   " + s.split(" O3, of the first")[0])
    from walls_split import on_level

    def count(T):
        was = np.flatnonzero(a.today > 0); x = on_level(T, a, was, a.today.ravel()[was]); now = b.today.ravel()[was] > 0; new = np.flatnonzero((b.today > 0) & ~(a.today > 0)); return was, x, now, len(new)
    was, x, now, new = count(tw); yes, no = np.isin(x, (1, 3)), np.isin(x, (0, 2)); go = ~now; pl, zone = L["plane"].ravel()[was], places(tw, a, was)[0]; made_by = L["made"].ravel()[was]; board = np.isfinite(near(tw, a, was, np.zeros(len(was)))); m = no & go; P, Z = np.unique(pl[m]), np.unique(zone[m]); most = max((int((m & (pl == p)).sum()) for p in P), default=0); n0, n1 = int(no.sum()), int((no & now).sum())
    good = n1 <= O1_MOST and len(P) >= SPREAD and len(Z) >= SPREAD and n1 + most <= O1_REST * n0; W["O1"] = "NOT TOLD" if n0 < C_TOLD else "HOLDS" if good else "FAILS"
    say(f"   O1, FALSE BOARDS GO: told false {n0} -> {n1} ({O1_MOST} at most), what goes lies on {len(P)} planes in {len(Z)} places ({SPREAD} of each asked); without the plane that gives most, {most}, {n0} -> {n1 + most} (a quarter down asked): {W['O1']}.")
    y0, y1 = int(yes.sum()), int((yes & now).sum()); kept = y1 + n1; share = y1 / kept if kept else 0; can = int((yes & (made_by == DO.PLANE)).sum()); gone = int(((yes | no) & go).sum()); b_ = int(((yes | no) & go & board).sum()); W["O2 share"] = "NOT TOLD" if kept < O2_TOLD else "HOLDS" if share >= O2_YES else "FAILS"; W["O2"] = "FAILS" if y0 - y1 > O2_LOST or W["O2 share"] == "FAILS" or b_ > O2_BOARDS * gone else "NOT TOLD" if can < O2_ASKED else "HOLDS"
    say(f"   O2, TRUE BOARDS STAY: yes {y0} -> {y1} ({O2_LOST} lost at most); {can} of the {y0} are by a plane ALONE, which is all this word can take ({O2_ASKED} asked, or nothing true was at stake), in {len(np.unique(zone[yes & (made_by == DO.PLANE)]))} places; of the {gone} told that go, the twin has a deck's BOARDS, at whatever height, on {b_} ({100 * O2_BOARDS:.0f}% at most); of the {kept} kept and told {100 * share:.0f}% yes (was {sh(y0, y0 + n0)}; {100 * O2_YES:.0f} asked where {O2_TOLD} are told: {W['O2 share']}): {W['O2']}.")
    low = a.today.ravel()[was] < .3048; say(f"   TOLD, IN NO RULE: of the boards 1 ft up or more alone, false {int((no & ~low).sum())} -> {int((no & now & ~low).sum())}, yes {int((yes & ~low).sum())} -> {int((yes & now & ~low).sum())}; {new} squares newly open.")
    earned = W["O0"] == W["O1"] == "HOLDS" and W["O2"] != "FAILS"
    if box is None:
        say("   O5, the lock box: shut (lockbox=yes opens it, once, when 6.106 (4) says it is earned)."); return
    if not earned:
        W["O5"] = "NOT OPENED"; say("   O5, the lock box: NOT OPENED: O0 and O1 must hold in this run and O2 not fail."); return
    T = box(); was, x, now, _ = count(T); board = np.isfinite(near(T, a, was, np.zeros(len(was)))); pl = L["plane"].ravel()[was]; yes, no = np.isin(x, (1, 3)), np.isin(x, (0, 2)); go = ~now; n = int(((yes | no) & go).sum()); none = int((no & go & ~board).sum()); lost = int((yes & go).sum()); np_ = len(np.unique(pl[(yes | no) & go])); W["O5"] = "FAILS" if lost > O5_LOST else "NOT TOLD" if n < O5_TOLD or np_ < O5_PLANES else "HOLDS" if none >= O5_NONE * n else "FAILS"
    say(f"   O5, THE LOCK BOX, opened, FRESH: {n} let go of and told ({O5_TOLD} asked) on {np_} planes ({O5_PLANES}), no deck or raised level within a foot of their height, and no deck's boards at another, on {none}, {sh(none, n)} ({100 * O5_NONE:.0f} asked); yes lost {lost} ({O5_LOST} at most): {W['O5']}. There the map's open decks were yes on {int(yes.sum())}, false on {int(no.sum())}.")
