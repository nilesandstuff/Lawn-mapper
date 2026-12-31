#!/usr/bin/env python3
"""WHAT THE OWNER SAID, AND THE MAPS BESIDE IT (core session, 2026-12-31; docs/SCAN-PLAN.md, the last section). The owner answers on /ask.html what lies inside an outline on a photo; the answers are private (eyes/<lot>/answers.json).

    python -I scan/tools/owner_truth.py beside <answers.json> <graph> <name>=<made map's folder> [..]      a print: the first map named is the one the others are held against
    python -I scan/tools/owner_truth.py --selftest

WHAT COUNTS. "Deck or boards" is a yes; paving, lawn, dirt and "something standing there" are a no. "Steps", "part one, part another", "either is fine", "can't tell" and an outline on the wrong spot are OUT OF THE COUNT both ways, and so is the outermost foot of a place over 20 sq ft: an outline drawn on a photo is not true to a foot. The newest word on a square stands.
WHAT IT IS NOT. It is not the video twin's word and is never mixed into a rule that was written on the twin's. The places were chosen where maps part, so its shares are not shares of the whole yard. Answers a rule was tuned on do not judge it: the run and the day stand in each.
An answer belongs to the laying of the walks it was asked on (graph): on another laying the squares lie elsewhere. Those of other layings are left out and counted, and when there are no others that is refused.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

YES, NO, OUT = 1, 0, -1
WORD = dict(deck=YES, paving=NO, lawn=NO, loose=NO, thing=NO)      # (every other word is OUT)
WHOLE = 20                                  # a place over this many sq ft loses its outermost foot


def standing(J):
    """The answers that stand: none taken back, and only the last word on each place asked"""
    A = J.get("answers", []); gone = {x["undo"] for x in A if x.get("undo")}; last = {}
    for x in A:
        if not x.get("undo") and x["id"] not in gone and x.get("sq"):
            last.pop(x["ask"], None); last[x["ask"]] = x
    return list(last.values())


def words_of(J, graph, i0, j0, w, h):
    """The owner's word by square of the frame: YES, NO, OUT; -9 nobody was asked -> grid, places"""
    out = np.full((h, w), -9, np.int8); A = standing(J); other = sorted({x["graph"] for x in A} - {graph}); A = [x for x in A if x["graph"] == graph]
    if other and not A:
        raise SystemExit(f"these answers are of another laying of the walks ({', '.join(other)}), not {graph}: refused, the squares do not lie where they lay")
    for x in A:
        S = set(map(tuple, x["sq"])); v = WORD.get(x["say"], OUT)
        for i, j in S:
            r, c = j - j0, i - i0
            if 0 <= r < h and 0 <= c < w:
                rim = len(S) > WHOLE and any((i + a, j + b) not in S for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); out[r, c] = OUT if rim else v
    return out, A


def beside(J, graph, M, say=print):
    """M: eyes_ask.Maps -> the counts by map"""
    W, A = words_of(J, graph, M.i0, M.j0, M.w, M.h); y, n = W == YES, W == NO; base = M.deck[0]; res = {}
    n_ = {k: sum(x["say"] == k for x in A) for k in sorted({x["say"] for x in A})}; o_ = len(standing(J)) - len(A)
    say(f"THE OWNER'S WORD: {len(A)} places answered ({', '.join(f'{v} {k}' for k, v in n_.items())}{f'; {o_} more on another laying are left out' if o_ else ''}); {int(y.sum())} sq ft are deck, {int(n.sum())} are not, {int((W == OUT).sum())} are out of the count (the edges of places, steps, mixed, either, not to be told).")
    for i, name in enumerate(M.names):
        d = M.deck[i]; v = dict(yes=int((d & y).sum()), no=int((d & n).sum())); s = f"  {name}: of the deck {v['yes']} sq ft called deck; of what is none, {v['no']} called deck"
        if i:
            v.update(won=int((d & ~base & y).sum() + (~d & base & n).sum()), lost=int((~d & base & y).sum() + (d & ~base & n).sum()), untold=int(((d != base) & (W < 0)).sum())); s += f"; beside {M.names[0]}: won {v['won']} (deck found {int((d & ~base & y).sum())}, false deck gone {int((~d & base & n).sum())}), lost {v['lost']} (deck gone {int((~d & base & y).sum())}, false deck new {int((d & ~base & n).sum())}); they differ on {v['untold']} sq ft the owner has given no word on"
        res[name] = v; say(s + ".")
    return res


def selftest(say=print):
    import tempfile

    import eyes_ask as EA
    sq = lambda a, b, c, d: [[i, j] for j in range(b, d) for i in range(a, c)]; one = lambda n, k, say_, s, **m: dict(dict(id=str(n), ask=k, say=say_, sq=s, graph="g1", run="r"), **m)  # noqa: E731
    with tempfile.TemporaryDirectory(prefix="truth-") as d:
        M = EA.Maps([EA.folder(d, "a", [(0, 0, 10, 8), (20, 0, 24, 4)]), EA.folder(d, "b", [(0, 0, 9, 8), (30, 0, 34, 4), (0, 12, 4, 16)])])
        J = dict(answers=[one(1, "p", "deck", sq(0, 0, 10, 8)), one(2, "q", "lawn", sq(20, 0, 24, 4)), one(3, "r", "deck", sq(30, 0, 34, 4)), one(4, "s", "either", sq(0, 12, 4, 16))]); r = beside(J, "g1", M, lambda s: None)
        assert r == dict(a=dict(yes=48, no=16), b=dict(yes=48 + 16, no=0, won=32, lost=0, untold=8 + 16)), r
        J["answers"] += [one(5, "r", "lawn", sq(30, 0, 34, 4)), one(6, "q", "deck", sq(20, 0, 24, 4)), dict(id="7", undo="6")]; r = beside(J, "g1", M, lambda s: None); assert (r["b"]["won"], r["b"]["lost"]) == (16, 16), r      # (the last word stands, and one taken back is as if it had never been said)
        for k in ("either", "cant", "mixed", "steps", "outline"):
            assert beside(dict(answers=[one(1, "q", k, sq(20, 0, 24, 4))]), "g1", M, lambda s: None)["b"]["won"] == 0, k
        try:
            beside(J, "g2", M, lambda s: None); raise AssertionError("answers of another laying were read")
        except SystemExit as e:
            assert "another laying" in str(e)
        L = []; r = beside(dict(answers=[one(1, "p", "deck", sq(0, 0, 10, 8)), one(2, "q", "lawn", sq(20, 0, 24, 4), graph="g0")]), "g1", M, L.append); assert r["b"]["won"] == 0 and r["a"]["no"] == 0 and "1 more on another laying" in L[0], (r, L)
    say("owner_truth: ok; won and lost by hand, the last word stands, what is out moves no number, another laying is refused")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if len(a) < 4 or a[0] != "beside":
        raise SystemExit(__doc__)
    import eyes_ask as EA
    beside(json.load(open(a[1])), a[2], EA.Maps([m.split("=", 1) for m in a[3:]]))


if __name__ == "__main__":
    main(sys.argv[1:])
