#!/usr/bin/env python3
"""
WHAT THE TWIN SAYS OF THE OPEN DECKS THAT step-tilt LETS GO OF (core session, 2026-12-31; docs/TWIN-TUNING.md 6.107). For the bench alone, called by walls_split.py for a map made with the study words `step-tilt` and `tops`. The twin judges here and is no input of a map.

  judge(a, b, tw, box, made, say)   as deck_own_judge.py's: a the map made without the word (or None), b the one with it, tw the twin without its lock box, box (a call that makes it) or None, made the folders of a and b -> {row: word}
  The numbers of the rows are 6.107 (4)'s, written before any run. Sizes, shares and heights are printed, no place.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_own as DO  # noqa: E402
import step_tilt as ST  # noqa: E402
from deck_own_judge import SAID, near, places, sh  # noqa: E402

O1_TOLD, O1_GO, SPREAD, EACH = 20, .5, 2, 5                        # false squares the word can reach that must be told, the share of them that must go; on how many floor planes and in how many places 8 m wide, with so many squares on each at the least
O2_ASKED, O2_BOARDS, O2_TOLD, O2_ANY, O2_RAISED = 4, 1, 10, .1, 2   # yes squares the word can reach at all, or nothing true was at stake; the twin's own boards lost at most; squares that go and are told; the share of those with a deck's boards at any height; "raised, no deck" lost before it must be looked at
O5_TOLD, O5_NONE, O5_LOST, O5_PLANES = 10, .8, 2, 2
many = lambda v: int((np.unique(v, return_counts=True)[1] >= EACH).sum())  # noqa: E731  (how many planes, or places, have EACH squares or more)


def words(o, board, reach, free, zone, plane):
    """The rows, from what the twin says of each open square of the map without the word: o (walls_split.py on_level), board: it has a deck's boards there at some height; reach, free; its place and its floor plane -> ({row: word}, the counts)"""
    yes, no, told = np.isin(o, (1, 3)), np.isin(o, (0, 2)), o >= 0; n = lambda m: int(m.sum()); r, g = no & reach, no & free; c = dict(false=n(no), left=n(no & ~free), yes=n(yes), kept=n(yes & ~free), reach=n(r), go=n(g), places=many(zone[g]), planes=many(plane[g]), yes_reach=n(yes & reach), boards=n(o == 1), boards_lost=n((o == 1) & free), raised=n(o == 3), raised_lost=n((o == 3) & free), gone=n(told & free), gone_boards=n(told & free & board), stake=n(told & reach & board))  # noqa: E731
    W = {"O1": "NOT TOLD" if c["reach"] < O1_TOLD else "HOLDS" if c["go"] >= O1_GO * c["reach"] and min(c["places"], c["planes"]) >= SPREAD else "FAILS"}
    W["O2"] = "FAILS" if c["boards_lost"] > O2_BOARDS or c["gone"] >= O2_TOLD and c["gone_boards"] > O2_ANY * c["gone"] else "NOT TOLD" if c["raised_lost"] > O2_RAISED or c["gone"] < O2_TOLD or c["yes_reach"] < O2_ASKED else "HOLDS"; return W, c


def judge(a, b, tw, box, made, say):
    import walls_split as WS
    D = np.load(os.path.join(made[1], "square-tops.npz")); L = {k[5:]: b.put(D[k]) if D[k].ndim == 2 and D[k].shape == b.shape else D[k] for k in D if k.startswith("tilt_")}; W = {}; f = lambda n: f"{int(n):,}"  # noqa: E731
    say(f"6.107, A SLOPE TAKEN FOR A STEP ({b.name}, made with step-tilt). A print of what the twin says; the squares it judges are the ones the matter was found on, NOT FRESH, but the lock box's.")
    if a is None:
        say("   O0 to O5: NOT TOLD, no map made without step-tilt stands beside it."); return dict.fromkeys(("O0", "O1", "O2", "O5"), "NOT TOLD")
    W["O0"], _, s = ST.against(made[0], made[1]); say("   " + s.split(" O3, of the first")[0]); W["M"] = str(L["m"]); T = L["table"]; say("   M, made-up boards on the walks' own open ground (fresh; from the map's own making): " + ST.m_said(T) + f": {W['M']}.")

    def count(T_):
        at = np.flatnonzero(a.today > 0); up = a.today.ravel()[at]; o = WS.on_level(T_, a, at, up); zone, inside = places(tw, a, at); return at, up, o, np.isfinite(near(T_, a, at, np.zeros(len(at)))), zone, inside, near(T_, a, at, up, (1, 2))
    at, up, o, board, zone, inside, off = count(tw); r = lambda k: np.asarray(L[k]).ravel()[at]; free, reach, word, mk = r("free").astype(bool), r("reach").astype(bool), r("word"), r("made"); seen = r("seen").astype(bool); pl = r("plane"); w, c = words(o, board, reach, free, zone, pl); W.update(w)
    for nm, m in (("LET GO OF", free), ("SPARED STILL, a step by the yard as it slopes", reach & ~free & (word == ST.STEP)), ("SPARED STILL, it cannot tell", reach & ~free & (word == ST.UNSURE)), ("SPARED STILL, cells of the walks' own", seen & ~reach), ("OPEN, never asked: the ground was not seen through, or boards lie flat there", ~seen)):
        if m.any():
            v = off[m & np.isfinite(off)]; say(f"   {nm}: {f(m.sum())} sq ft ({', '.join(f'{DO.MADE[q]} {f((m & (mk == q)).sum())}' for q in (3, 2, 1, 4) if (m & (mk == q)).any())}), {f((m & inside).sum())} of them in the lock box (counted, not told). The twin: " + ", ".join(f"{SAID[q]} {f((m & (o == q)).sum())}" for q in (1, 3, 2, 0)) + f", nothing {f((m & (o < 0) & ~inside).sum())}. Its nearest raised level less the map's height, 20/50/80%: {DO.at_(v, '{:+.1f}')} ft on {len(v)}.")
    say(f"   O1, FALSE BOARDS GO: of the {c['reach']} false squares told that the word can reach ({O1_TOLD} asked) {c['go']} go, {sh(c['go'], c['reach'])} ({100 * O1_GO:.0f}% asked), {EACH} or more on each of {c['planes']} planes and in each of {c['places']} places 8 m wide ({SPREAD} of both): {W['O1']}. Of all of today's, false {c['false']} -> {c['left']}, yes {c['yes']} -> {c['kept']}, so yes on {sh(c['yes'], c['yes'] + c['false'])} -> {sh(c['kept'], c['kept'] + c['left'])} of those told.")
    say(f"   O2, TRUE BOARDS STAY: the twin's own boards within a foot, {c['boards']} today, {c['boards_lost']} lost ({O2_BOARDS} at most); the word can reach {c['yes_reach']} of the {c['yes']} yes ({O2_ASKED} asked, or nothing true was at stake); of the {c['gone']} told that go ({O2_TOLD} asked) it has a deck's boards at whatever height on {c['gone_boards']} ({100 * O2_ANY:.0f}% at most; {c['stake']} such squares could have gone); raised and no deck, {c['raised']} today, {c['raised_lost']} lost ({O2_RAISED} at most, more is looked at first): {W['O2']}.")
    # what the word would have spared anew, had it been let to (told, in no rule)
    q = np.flatnonzero(np.asarray(L["new"]).ravel()); x = WS.on_level(tw, b, q, np.asarray(L["up"]).ravel()[q] * DO.FT) if len(q) else np.zeros(0, int); say(f"   TOLD, IN NO RULE: {f(len(q))} sq ft are taken off today that the yard as it slopes calls a step; the twin has there " + (", ".join(f"{SAID[k]} {int((x == k).sum())}" for k in (1, 3, 2, 0)) if len(q) else "-") + ".")
    if box is None:
        say("   O5, the lock box: shut (lockbox=yes opens it, once, when 6.107 (4) says it is earned)."); return end(W, say)
    if not (W["O0"] == W["O1"] == W["M"] == "HOLDS" and W["O2"] != "FAILS"):
        W["O5"] = "NOT OPENED"; say("   O5, the lock box: NOT OPENED: O0, O1 and M must hold in this run and O2 not fail."); return end(W, say)
    _, _, o, board, *_ = count(box()); yes, no = np.isin(o, (1, 3)), np.isin(o, (0, 2)); n, none, lost, np_ = int(((yes | no) & free).sum()), int((no & free & ~board).sum()), int((yes & free).sum()), len(np.unique(pl[(yes | no) & free])); W["O5"] = "FAILS" if lost > O5_LOST else "NOT TOLD" if n < O5_TOLD or np_ < O5_PLANES else "HOLDS" if none >= O5_NONE * n else "FAILS"
    say(f"   O5, THE LOCK BOX, opened, FRESH: {n} let go of and told ({O5_TOLD} asked) on {np_} planes ({O5_PLANES}), no deck or raised level within a foot of their height, and no deck's boards at another, on {none}, {sh(none, n)} ({100 * O5_NONE:.0f}% asked); yes lost {lost} ({O5_LOST} at most): {W['O5']}. There the map's open decks were yes on {int(yes.sum())}, false on {int(no.sum())}.")
    return end(W, say)


def end(W, say):
    say(f"   THE WORDS OF 6.107 HERE: {W}. O3 is the first lot's and O4 the light's. What each leads to is written there; none is moved by what it says."); return W


def selftest(say=print):
    """Each word on both sides of its number"""
    def w(false, go, boards=3, b_lost=0, raised=5, r_lost=0, gone_boards=0, zones=2, reach=None, planes=2, at_stake=True):
        o = np.r_[np.zeros(false, int), np.ones(boards, int), np.full(raised, 3)]; free = np.r_[np.arange(false) < go, np.arange(boards) < b_lost, np.arange(raised) < r_lost]; at_ = np.r_[np.arange(false) < (false if reach is None else reach), np.full(boards + raised, at_stake)]; board = np.r_[np.arange(false) < gone_boards, np.ones(boards, bool), np.zeros(raised, bool)]; r = words(o, board, at_, free, np.arange(len(o)) % zones, np.arange(len(o)) // 2 % planes)[0]; return r["O1"], r["O2"]
    assert w(40, 20) == ("HOLDS", "HOLDS") and w(40, 19)[0] == "FAILS" and w(19, 19)[0] == "NOT TOLD" and w(40, 30, zones=1)[0] == "FAILS" and w(106, 20, reach=40)[0] == "HOLDS" and w(40, 30, planes=1)[0] == "FAILS" and w(40, 20, zones=10)[0] == "FAILS" and w(40, 20, zones=4)[0] == "HOLDS"
    assert w(40, 20, b_lost=1)[1] == "HOLDS" and w(40, 20, b_lost=2)[1] == "FAILS" and w(40, 20, gone_boards=2)[1] == "HOLDS" and w(40, 20, gone_boards=3)[1] == "FAILS" and w(40, 20, r_lost=2)[1] == "HOLDS" and w(40, 20, r_lost=3)[1] == "NOT TOLD" and w(40, 9)[1] == "NOT TOLD" and w(40, 10)[1] == "HOLDS" and w(40, 20, at_stake=False)[1] == "NOT TOLD"
    say("  step_tilt_judge: each word on both sides of its number: ok")


if __name__ == "__main__":
    selftest()
