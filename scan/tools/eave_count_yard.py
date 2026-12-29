#!/usr/bin/env python3
"""The made-up walls and lines of eave_count.py (docs/TWIN-TUNING.md 6.89 (8), and (9) step 2) and its self-test. Every number here is of made-up things.
    python -I scan/tools/eave_count.py --selftest [whole]      (whole: besides, the whole run on files, some minutes)"""
import json
import math
import os
import re
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_count as CT  # noqa: E402

FT = .3048
SAY_NOT = r"key-|raw-|\d{13}|\d\.\d{4}|nan|\[[-\d. ]+,"      # what no line of the log may hold


def turned(deg):
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


class Lot:
    """Walls 100 ft from one another, each with the lines that are put by it; ft"""

    def __init__(s):
        s.w, s.l, s.say, s.want = [], [], [], {}

    def wall(s, name, n, known=False, top=9.):
        """n ft of wall that faces -y; known: it has an edge today by a line right over it"""
        s.at = 100. * len(s.w); s.n = n; s.w.append(dict(Q=np.c_[np.arange(n) + .5, np.full(n, s.at)], top=top, n=n)); s.say.append((name, n)); return s

    def line(s, behind, kind=0, on=True, mine=True, up=.5, turn=0., along=0., feet=None):
        """A line so many ft behind the wall just made (before it: -), so high over its top; turn: degrees off its facing"""
        f = np.arange(s.n) if feet is None else np.array(list(feet)); N = turned(turn) @ [0., -1.]; s.l.append(dict(Q=np.c_[f + .5 + along, np.full(len(f), s.at + behind)], z=np.full(len(f), 9. + up), N=np.repeat(N[None], len(f), 0), kind=kind, on=on, mine=mine, n=len(f))); return s

    def state(s, deg=0., shift=(0., 0.), up=0., must=None):
        """What eave_carry.py hands itself, as much of it as the count reads, and eave_missed.py's words by foot"""
        A = turned(deg); at = lambda q: (q @ A.T + shift) * FT; n = [w["n"] for w in s.w]; m = sum(n); W = dict(Q=at(np.concatenate([w["Q"] for w in s.w])), T=np.repeat((A @ [1., 0.])[None], m, 0), N=np.repeat((A @ [0., -1.])[None], m, 0), top=(np.repeat([w["top"] for w in s.w], n) + up) * FT, low=np.full(m, up * FT), wall=np.repeat(np.arange(len(n)), n)); G = []  # noqa: E731
        for kind in range(3):
            q = [l_ for l_ in s.l if l_["kind"] == kind]; c = [l_["n"] for l_ in q]; cat = lambda f, d: np.concatenate([l_[f] for l_ in q]) if q else np.zeros(d); r = lambda f: np.repeat(np.array([l_[f] for l_ in q], bool), c)  # noqa: B023, E731
            G.append(dict(Q=at(cat("Q", (0, 2))), z=(cat("z", 0) + up) * FT, N=cat("N", (0, 2)) @ A.T, wall=np.repeat(np.arange(len(q)), c), roof=np.ones(sum(c), bool), on_=r("on"), mine=r("mine")))
        F, C, B = G; B.update(line=B["wall"] + 7, deck=np.zeros(len(B["z"]), bool), once=B["on_"]); on = lambda g, k: CT.Lies(W, np.arange(m), {n_: g[n_][k] for n_ in ("Q", "z", "N")}).edge().any(1)  # noqa: E731
        return dict(W=W, asked=np.ones(m, bool), F=F, C=C, FB=B, roof=F["roof"], one=F["on_"], my=F["mine"], c1=C["on_"], o0=on(F, F["on_"]), oA=on(C, C["on_"]), oB=on(B, B["once"]), must=must)


def seen_of(S):
    e = S["o0"] | S["oA"] | S["oB"]; return dict(k=np.arange(len(e)), stake=~e, hits=np.zeros(len(e), bool))


def ask(L, table, **kw):
    S = L.state(**kw); log = []; r = CT.counted(S, seen_of(S), table, log.append); s = "\n".join(log); assert not re.search(SAY_NOT, s) and all(len(v) < 890 for v in log), (re.search(SAY_NOT, s), s); return r, s


H, O, P = CT.HERE, CT.OVER, CT.PLAIN


def test_steps(say):
    """Walls whose answer is known, foot by foot"""
    L = Lot()                                    # (the stretches are numbered by length: 1 the longest)
    L.wall("two ft behind", 20).line(2.)                                                       # 1: a line by it
    L.wall("plain", 18)                                                                        # 2: nothing there
    L.wall("runs on", 16).line(9., up=6.)                                                      # 3: a higher roof far behind
    L.wall("another walk's", 14).line(-1.5, on=False, mine=False)                              # 4: in the window, not counted
    L.wall("turned", 12).line(2., turn=30.)                                                    # 5: does not face it
    L.wall("low", 10).line(2., up=-2.)                                                         # 6: under its top
    L.wall("behind, by names", 8).line(3.9, 2).line(6., 1)                                     # 7
    L.wall("beside", 6).line(.5, along=7.)                                                     # 8: past its end
    L.wall("before", 5).line(-4.)                                                              # 9
    L.wall("once", 4).line(-1., on=False)                                                      # 10
    L.wall("an edge", 30).line(-1.); L.wall("an edge, turned", 9).line(-1., turn=70.); L.wall("an edge, low", 7).line(-1., up=-1.5); L.wall("both", 5).line(0., up=-3., turn=-40.); L.wall("one each", 3).line(0., up=-3.).line(-1., turn=50.)
    T = {1: (H, 20), 2: (P, 18), 3: (O, 16), 4: (H, 14), 5: (H, 12), 6: (H, 10), 7: (H, 8), 8: (H, 6), 9: (H, 5), 10: (H, 4)}; r, s = ask(L, T); say("    " + s.replace("\n", "\n    "))
    assert r["edge"] == 54 and r["held"] == 167 and r["missed"] == r["stake"] == 113 and r["here"] == 79 and r["others"] == 34, r
    assert r["why"] == [20 + 12 + 10 + 8, 5, 6, 14, 4, 0] and (r["behind_all"], r["uncounted"], r["every"], r["every_here"], r["every_others"]) == (50, 18, 28, 28, 0) and "in the window at 18" in s, r
    assert (r["by"], r["by_here"], r["by_over"], r["by_plain"]) == (28, 28, 0, 0), r
    assert (r["edge_turned"], r["edge_low"], r["edge_both"], r["edge_split"]) == (9, 7, 5, 3), r
    # turned, moved and raised: the same
    for kw in (dict(deg=37., shift=(400., -90.), up=600.), dict(deg=-118., shift=(-30., 7.))):
        q, _ = ask(L, T, **kw); assert q == r, (kw, q, r)
    # the window's own sides: 6 in and 4 ft
    for behind, by, edge in ((.4, 0, 1), (.6, 1, 0), (3.95, 1, 0), (4.05, 0, 0), (-3.5, 0, 1), (-3.7, 0, 0)):
        q, _ = ask(Lot().wall("a", 10).line(behind), {}); assert (q["by"], q["edge"]) == (10 * by, 10 * edge), (behind, q)
    for turn, up, by in ((19., 0, 1), (21., 0, 0), (0, -.95, 1), (0, -1.05, 0), (180., 0, 0)):
        q, _ = ask(Lot().wall("a", 10).line(2., turn=turn, up=up), {}); assert q["by"] == 10 * by, (turn, up, q)
    # the lines moved: one 8 ft behind comes to 2 when moved out, one 3.5 before (an edge) stays an edge's foot; what is by it today does not stay
    q, _ = ask(Lot().wall("a", 10).line(8.).wall("b", 10).line(-4.).wall("c", 9).line(2.), {}); assert (q["by"], q["out"], q["inn"]) == (9, 10, 10), q
    # another walk's lines are read beside, and make no answer
    q, s = ask(Lot().wall("a", 10).line(2., mine=False, on=False), {}); assert q["by"] == 0 and q["every"] == 10 and "in no bar: 10 ft" in s, (q, s)
    # step 1 and step 2 ask the same lines: a line the count does not listen to, nearer than the counted one or alone, neither gives nor takes a reason of the counted (behind, by it; before; uncounted alone; the nearest of all behind; by all lines)
    for L, want in ((Lot().wall("a", 10).line(2.).line(-.3, on=False, mine=False), (10, 10, 0, 0, 0, 10)), (Lot().wall("a", 10).line(2.).line(-.3, on=False), (10, 10, 0, 0, 0, 10)), (Lot().wall("a", 10).line(-5.).line(1., on=False, mine=False), (0, 0, 10, 0, 10, 10)),
                    (Lot().wall("a", 10).line(2., on=False, mine=False), (0, 0, 0, 10, 10, 10)), (Lot().wall("a", 10).line(2., on=False), (0, 0, 0, 10, 10, 10)), (Lot().wall("a", 10).line(9.), (10, 0, 0, 0, 10, 0))):
        q, s = ask(L, {1: (H, 10)}); assert (q["behind"], q["by_here"], q["why"][1], q["uncounted"], q["behind_all"], q["every_here"]) == want, (want, q, s)
    # every line of a stretch is told, a line of the log each, and kept as numbers
    L = Lot().wall("a", 10); [L.line(1. + i, i % 3) for i in range(9)]; S = L.state(); log, kept = [], []; CT.counted(S, seen_of(S), {1: (H, 10)}, log.append, kept); s = "\n".join(log); assert len(kept) == 9 == s.count("facing 0 degrees off") and [v["out_ft"] for v in kept] == [-1. - i for i in range(9)] and all(v["stretch"] == 1 and v["by"] == 10 and v["counted"] and v["over_top_ft"] == .5 for v in kept) and "9 lines" in s and json.dumps(kept), (kept, s)
    # stretches that are not those the photos showed: no word
    for t in ({1: (H, 9)}, {3: (P, 10)}):
        q, s = ask(Lot().wall("a", 10).line(2.), t); assert q is None and "NO WORD" in s, s
    q, s = ask(Lot().wall("a", 10).line(2.).line(2.5, 2), {1: (H, 10)}); assert "measured: by 10 ft, 2.0 ft behind" in s and "by two walks' names: by 10 ft, 2.5 ft behind" in s and "facing 0 degrees off, 0.5 ft over the held top" in s, s
    S = Lot().wall("a", 10).state(); log = []; assert CT.counted(S, None, {}, log.append) is None and "NOTHING TO COUNT" in log[0]; say("  walls and lines whose answer is known: each foot's reason, the third answer at its sides, the same turned and moved, nothing dropped; other stretches, no word")


def test_table():
    """What the eye called them (6.88 (19)): 30, 56 and 37 ft"""
    v = [q for t in CT.TABLE.values() for q in t.values()]; assert [sum(ft for w, ft in v if w == n) for n in (H, O, P)] == [30, 56, 37] and [len([1 for w, _ in v if w == n]) for n in (H, O, P)] == [7, 9, 6]


def test_word(d):
    """6.89 (8)'s word, at its bars"""
    base = dict(held=100, edge=60, stake=40, missed=36, here=10, behind=7, why=[7, 0, 0, 0, 3, 0], by=12, by_stake=11, by_here=8, others=31, by_others=3, by_over=2, by_plain=1, out=1, inn=0, edge_turned=1, edge_low=2, edge_both=0, edge_split=0, behind_all=7, uncounted=3, every=14, every_here=10, every_others=3); R = lambda **k: [dict(base, **k), dict(base), dict(base)]  # noqa: E731
    assert CT.word_of(R())[0] == "PASSES" and CT.word_of(R(by_here=7))[0] == "DOES NOT PASS" and CT.word_of(R(by_others=4))[0] == "PASSES" and CT.word_of(R(by_others=5))[0] == "DOES NOT PASS"
    assert CT.word_of(R(out=2))[0] == "DOES NOT PASS" and CT.word_of(R(inn=4))[0] == "DOES NOT PASS" and CT.word_of(R(inn=3))[0] == "PASSES" and CT.word_of(R(behind=6))[0] == "PASSES" and CT.word_of(R(behind=5))[0] == "STEP 2 IS NOT BUILT"
    f = []
    for r in "abc":
        f.append(f"{d}/eave-count-{r}.json"); json.dump(dict(v=1, tool="count", run=r, of="x" + r, word="COUNTED", numbers=base), open(f[-1], "w"))
    log = []; assert CT.three(f, log.append) == "PASSES" and "of 30 ft" in log[0] and "by 9 run only" in log[0] and "30 of the 30" in log[2] and all(len(v) < 890 for v in log), log
    for bad in ([f[0], f[0], f[2]], f[:2]):
        try:
            CT.three(bad, log.append); raise SystemExit("three that are not the three were read")
        except AssertionError:
            pass
    json.dump(dict(v=1, tool="count", run="b", of="xb", word="NO WORD", numbers=None), open(f[1], "w")); log = []; assert CT.three(f, log.append) is None and "NO WORD" in log[0]


def test_depth(say):
    """A house whose siding is known, its walls held so many ft off: the depth says how many. Photos by the made-up yard of eave_edges.py"""
    import eave_carry as EC
    import eave_edges as EE
    Q, E = EE.house(-20, 0, 40, 28, 9., 1.5, 1., .45); Y = dict(Q=Q, E=E, T=np.zeros((0, 5))); G = []; g = np.random.default_rng(4)
    for i, x in enumerate(np.linspace(-14, 14, 16)):
        a, p = math.radians(g.normal(0, 4)), math.radians(4); f = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)]); r = np.array([math.cos(a), -math.sin(a), 0]); R = np.stack([r, np.cross(f, r), f], 1); C = np.array([x, -14., 4.8]) * FT; F, L = EE.cast(Y, C, R)[:2]; F = np.where((g.random(F.shape) < .3) & (F < EE.FAR), F, 0) * g.normal(1, .01, F.shape); G.append(dict(EE.photo(C, R, EE.LENS, EE.PW, EE.PH, F, L, float(i), f"k{i}"), L=L, deep=True, named=True, S=np.zeros((0, 4))))
    V = EC.Eyes(G, np.arange(16) % 2); n = 20; out = []
    for off in (0., 2., -1.):                    # (held so far before the siding)
        W = dict(Q=np.c_[np.arange(n) - 9.5, np.full(n, -off)] * FT, T=np.repeat([[1., 0.]], n, 0), N=np.repeat([[0., -1.]], n, 0), top=np.full(n, 9 * FT), low=np.zeros(n), wall=np.zeros(n, int)); log = []; S = dict(W=W, V=V, asked=np.ones(n, bool), must=1); D = CT.off_held(S, log.append); q = D["all walks' photos"]; assert q["four"] >= 18 and abs(q["p"][1] + 12 * off) < 2 and D["this walk's own"]["four"] >= 10 and not re.search(SAY_NOT, "".join(log)), (off, D, log); out.append(q["p"][1])
    for p in G:                                  # (the smoothed depth is not asked, nor a photo without any)
        p["smooth"] = True
    q = CT.off_held(S, log.append); assert q["all walks' photos"] == dict(some=0, four=0, p=None); say(f"  the depth off a wall held 0, 2 and -1 ft before its siding: {out[0]:+.0f}, {out[1]:+.0f} and {out[2]:+.0f} in; none by the smoothed depth")


def test_whole(d, say):
    """The run on the folder eave_edges.py's own test makes: the kept run's edges again, the same feet as eave_missed.py leaves missed, and its files as they were"""
    import eave_carry as EC
    import eave_edges as EE
    import eave_missed as MS
    import eave_why_yard as WYY
    import eaves as EV
    t0 = time.time(); kept, was = [], EE.main

    def catch(a, _):
        kept.append(a); raise WYY._Found
    EE.main = catch
    try:
        EE.on_files(d, lambda s: None)
    except WYY._Found:
        pass
    finally:
        EE.main = was
    a = kept[0]; k = f"{d}/eave-carry-k1.json"; EV.STANDS.clear(); EC.main([a[0], k, *a[2:]], lambda s: None); b = open(k, "rb").read(); table = CT.TABLE["a"]

    def go(kept_):
        EV.STANDS.clear(); log = []; CT.main([a[0], f"{d}/c.json", *a[2:], "--kept", kept_], log.append); s = "\n".join(log); assert not re.search(r"key-|raw-|\d\.\d{4}|nan", s), s; return json.load(open(f"{d}/c.json")), s
    J, s = go(k); assert J["run"] == "a" and J["word"] == "NO WORD" and J["numbers"] is None and "THE SAME SEARCH" in s and "NOT THE STRETCHES" in s and J["held_off_in"], s      # (a made-up yard has not the lot's stretches)
    try:
        CT.TABLE["a"] = {}; J, s = go(k); r = J["numbers"]; say("    " + s.replace("\n", "\n    ")); assert J["word"] == "COUNTED" and r["held"] >= r["edge"] > 0 and r["here"] == 0, s
        EV.STANDS.clear(); log = []; MS.main([a[0], f"{d}/m.json", *a[2:], "--kept", k], log.append); m = json.load(open(f"{d}/m.json"))["numbers"]["one"]; assert (m["held"], m["edge"], m["stake"], m["stake"] - m["new_stake"]) == (r["held"], r["edge"], r["stake"], r["missed"]), (m, r)
        q = dict(json.load(open(k)), edges=[]); json.dump(q, open(f"{d}/eave-carry-other.json", "w")); J, s = go(f"{d}/eave-carry-other.json"); assert J["numbers"] is None and "NO WORD IS GIVEN" in s, s
    finally:
        CT.TABLE["a"] = table
    assert open(k, "rb").read() == b and not os.path.exists(f"{d}/c.json.carry"); log = []
    try:
        CT.main([a[0], f"{d}/c2.json", f"{d}/no-such-map", *a[3:], "--kept", k], log.append); raise AssertionError("a map that is not there was read")
    except SystemExit:
        assert "IT FAILED: " in log[-1] and "no-such-map" not in log[-1], log[-1]
    say(f"  the whole run on files: the kept edges again, eave_missed.py's own feet; another run's file, no word; a failure by its class and lines ({time.time() - t0:.0f} s)")


def selftest(what="", say=print):
    t0 = time.time(); loud = say if what == "loud" else lambda s: None
    with tempfile.TemporaryDirectory(prefix="eave-count-") as d:
        test_table(); test_word(d); test_steps(say if what == "loud" else lambda s: None if s.startswith("    ") else say(s)); test_depth(say)
        if what in ("whole", "loud"):
            os.makedirs(f"{d}/whole"); test_whole(f"{d}/whole", loud if what == "loud" else lambda s: None if s.startswith("    ") else say(s))
    say(f"eave_count: ok ({time.time() - t0:.0f} s)")
