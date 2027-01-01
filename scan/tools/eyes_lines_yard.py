#!/usr/bin/env python3
"""THE SELF-TEST OF eyes_lines.py ON A MADE-UP HOUSE (core session, 2027-01-01; docs/TWIN-TUNING.md 6.121). Run by `eyes_lines.py --selftest`; no number of a lot is here."""
import json
import math
import os
import re
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eyes_eaves as RE  # noqa: E402
import eyes_lines as EL  # noqa: E402

FT, IN = RE.FT, RE.IN


def run_(cls, a, b, **m):
    return {"cls": cls, "from": a, "to": b, "photos": 9, "walks": 1, "past": "sky", "wall_in": .45 if cls == "depth" else None, "beside": None, **m}


def line(e, u, v, runs, id, top=0., more=None):  # noqa: A002
    """A line of the map's file along a true edge (a, b, _, out) from foot u to foot v"""
    d = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]); a, b = (e[0] + d * q * FT + [0, 0, top] for q in (u, v))
    return dict(dict(id=id, walk=id.split(":")[0], laid=True, borne=True, a=a.tolist(), b=b.tolist(), over=[float(e[0][2]), float(e[1][2])], out=list(map(float, e[3])), slope=0., ends=["ends", "reach"], doubt_in=[4., 3.], runs=runs), **(more or {}))


def apart(S):
    """No real place asked about lies on the line over the one put wrong on purpose"""
    for w in (x for x in S if x["cls"] == "planted"):
        assert not any(RE.one_place(x, w["eave"]) for x in S if x is not w), [(x["cls"], x["foot"]) for x in S]


def selftest(say=RE.say):
    import eave_edges as EE
    import eave_missed as MS
    t0 = time.time(); quiet = lambda s: None; g = lambda n=0: np.random.default_rng(n); Y = EE.yard(5); G = EE.walked(Y, 105); RE.EA.ready(G, "1000000000001", np.full(len(G), 1e5)); [p.update(turn=10.) for p in G]; eave = [e for e in Y["E"] if e[2] == "eave"]  # noqa: E731
    a = line(eave[0], 10, 30, [run_("depth", 0, 4), run_("depth", 4, 8, past="plant"), run_("between", 8, 9), run_("carried", 9, 20)], "1000000000001:1"); short = line(eave[1], 20, 26, [run_("depth", 0, 2), run_("carried", 2, 6)], "1000000000001:2")
    others = [line(eave[1], 2, 8, [run_("depth", 0, 6)], i, more=m) for i, m in ((f"{RE.KEPT}:1", {}), ("1000000000003:1", dict(laid=False)), ("1000000000004:1", dict(earlier="2026-12-29")))]; ties = line(eave[1], 10, 14, [run_("carried", 0, 4)], "1000000000005:1", more=dict(laid=False, stands="ties"))
    L, n = EL.sorted_out(dict(lines=[*others, a, short, ties])); assert [x["id"] for x in L] == [a["id"], short["id"], ties["id"]] and n == {"": dict(depth=8, carried=19), "bridged": dict(between=1), "in stretches under 3 ft": dict(depth=2), "of the walk kept unread": dict(depth=6), "grey, their walk's place not sure": dict(depth=6), "of an earlier update": dict(depth=6)}, n; assert [q[:3] for q in EL.stretches(a)] == [("depth", 0, 8), ("between", 8, 9), ("carried", 9, 20)], "runs that touch and are alike are one stretch"
    # the inches: of a carried place W7's own sum at its two ends, over the line's measured feet; of a measured one the map's own word, high and out
    K = EL.measured([a])[a["id"]]; assert K == set(range(8)); s = EL.piece(a, "carried", 9, 20, 19, K); assert s["foot"][1:] == (15, 20) and s["ft"] == 5 and s["both"][0][0] == s["both"][0][1] and np.allclose([e[0] for e in s["both"]], [math.sqrt(4 + (math.sqrt(12) / 8 * (f + .5 - 4)) ** 2) for f in (15, 19)]) and s["high"] == s["both"][1][0]; m = EL.piece(a, "depth", 0, 8, 0, K); assert m["foot"][1:] == (0, 5) and m["both"] == [[3., 4.]] * 2 and min(MS.doubt([0], [0, 1])) >= 2; u = (eave[0][1] - eave[0][0]) / np.linalg.norm(eave[0][1] - eave[0][0]); assert np.allclose(s["a"], eave[0][0] + u * 25 * FT) and np.allclose(s["b"], eave[0][0] + u * 30 * FT)
    # one fitted line that the file has as two (6.88 (4): all its known runs count), written to the mm and numbered apart; not another walk's, nor one an inch over it, nor one that runs on at another slope
    w = [line(eave[0], *q, r, i, top=t) for q, r, i, t in (((2, 14), [run_("depth", 0, 4), run_("carried", 4, 12)], "1:1", 0), ((16, 38), [run_("depth", 0, 22)], "1:2", 0), ((16, 38), [run_("depth", 0, 22)], "2:1", 0), ((16, 38), [run_("depth", 0, 22)], "1:3", IN))]
    for x in w:
        x.update(a=[round(v, 3) for v in x["a"]], b=[round(v, 3) for v in x["b"]])
    tilt = dict(w[1], id="1:4", b=[*w[1]["b"][:2], w[1]["b"][2] + .01]); K = EL.measured([*w, tilt]); assert K["1:1"] == {*range(4), *range(14, 36)} and K["1:2"] == {*range(-14, -10), *range(22)} and K["2:1"] == K["1:3"] == K["1:4"] == set(range(22)), K
    one, two = (max(EL.piece(w[0], "carried", 4, 12, 9, k)["both"])[0] for k in (range(4), K["1:1"])); assert one > 5 and two < 2.5, (one, two)
    # BY LOT: a stretch twice as long is drawn twice as often, wherever on it, and however few photos bear it; the same seed draws the same
    was = RE.photos_of; RE.photos_of = lambda G, s: ([dict(ft=9.)], "")
    try:
        two = [line(eave[0], 0, 20, [run_("carried", 0, 12, photos=1), run_("depth", 12, 20)], "1000000000001:1"), line(eave[1], 0, 20, [run_("carried", 0, 6, photos=99), run_("depth", 6, 20)], "1000000000001:2")]; d = [EL.drawn(two, "carried", [dict(walk="1000000000001")], g(i), 1, [])[0][0] for i in range(1500)]; of = np.mean([s["of"][-1] == "1" for s in d]); at = np.bincount([s["foot"][1] for s in d if s["of"][-1] == "1"]); assert abs(of - 2 / 3) < .04 and at.min() > .07 * at.sum() and len(at) == 8, (of, at); assert EL.drawn(two, "carried", [dict(walk="1000000000001")], g(3), 2, [])[0] == EL.drawn(two, "carried", [dict(walk="1000000000001")], g(3), 2, [])[0]
        # two walks' lines of one eave are one place, and what photo is no good is counted
        twin = dict(two[0], id="1000000000002:1", walk="1000000000002"); s, no = EL.drawn([two[0], twin], "carried", [dict(walk="1")], g(1), 9, []); no = EL.counted(no, s); assert no == {"by a place drawn already": 24 - sum(q["ft"] for q in s)} and len(s) <= 3, (len(s), no); RE.photos_of = lambda G, s: ([], RE.NOT[0]); s, no = EL.drawn(two, "carried", [dict(walk="1")], g(1), 2, []); assert s == [] and EL.counted(no) == {RE.NOT[0]: 18}, "a foot passed over is counted once"
    finally:
        RE.photos_of = was
    # THE LINE PUT WRONG ON PURPOSE lies on the wall, 3 ft under, where its photos see wall over and under it; and the same asked ON the true edge, or over it, is seen through by every photo
    by = {a["id"]: a}; both = [[5., 5.], [7., 7.]]; put = EL.under([a], by, both); s = EL.piece(a, "depth", 0, 8, 4, K); q = put(s, EL.stretches(a)[0][3]); assert q["cls"] == "planted" and q["both"] == both and abs(q["a"][2] - s["a"][2] + 3 * FT) < 1e-9 and abs((np.array(q["a"]) - s["a"])[:2] @ np.array(s["n"]) + .45) < 1e-9
    good = [p for p in G if EL.bare(p, q)]; assert len(good) >= 5 and RE.photos_of(good, dict(q))[0], len(good); near = [p for p in G if EL.bare(p, dict(q, a=(np.array(s["a"]) + [0, 0, .5 * FT]).tolist(), b=(np.array(s["b"]) + [0, 0, .5 * FT]).tolist())) or EL.bare(p, dict(q, a=s["a"], b=s["b"]))]; assert not near, f"{len(near)} photos take the true edge for bare wall"
    low = line(eave[0], 0, 30, [run_("carried", 0, 30)], f"{RE.KEPT}:9", top=-2.5 * FT); assert EL.under([a, low], by, both)(s, EL.stretches(a)[0][3]) is None, "a line of the map near it, whoever's: not there"; assert EL.under([a], by, both, [s])(s, EL.stretches(a)[0][3]) is None
    for bad in (dict(over=[2., 2.]), dict(over=[None, 2.6]), dict(borne=False), dict(runs=[run_("depth", 0, 8, wall_in=None)]), dict(runs=[run_("depth", 0, 8, wallOver=True)])):
        x = dict(a, **bad); assert EL.under([x], {a["id"]: x}, both)(s, EL.stretches(x)[0][3]) is None, bad
    # THE WHOLE CHOICE: four places a lot, two of them carried; with no carried line the measured take the taps; nothing to draw from: none
    far = line(eave[1], 2, 36, [run_("depth", 0, 10), run_("carried", 10, 34)], "1000000000001:3"); log = []; S, w = EL.choose(dict(lines=[*others, a, far]), G, "second", log.append); k = sorted(x["cls"] for x in S); assert k == ["carried", "carried", "depth", "planted"] and w == 1, (k, log); assert all(len(x["doubts"]) == 2 and x["doubts"][0] >= 2 for x in S); again = EL.choose(dict(lines=[far, a, *others]), G, "second", quiet)[0]; assert [x["foot"] for x in again] == [x["foot"] for x in S], "the order of the file changes nothing"
    S, w = EL.choose(dict(lines=[line(eave[0], 0, 38, [run_("depth", 0, 38)], "1000000000001:1")]), G, "first", quiet); assert {x["cls"] for x in S} == {"depth", "planted"} and 3 <= len(S) <= 4; apart(S)
    was, n = EL.SEED, 0
    try:                                          # (a tap nothing filled never goes to the line over the one put wrong)
        for EL.SEED in range(12):
            S, w = EL.choose(dict(lines=[line(eave[0], 2, 36, [run_("depth", 0, 30), run_("carried", 30, 34)], "1000000000001:1")]), G, "second", quiet); apart(S); n += w and len(S) > 3
    finally:
        EL.SEED = was
    assert n >= 3, n; assert EL.choose(dict(lines=others), G, "first", quiet) == ([], 0)
    # a dash that opens to one end is drawn so
    s = [x for x in again if x["cls"] == "carried"][0]; v = s["shown"][0]["band"]; h = [abs(v[0][1] - v[3][1]), abs(v[1][1] - v[2][1])]; assert s["doubts"][0] != s["doubts"][1] and (np.diff(h)[0] > 0) == (np.diff(s["doubts"])[0] > 0) or abs(np.diff(s["doubts"])[0]) < 1, (s["doubts"], h)
    with tempfile.TemporaryDirectory(prefix="lines-") as d:
        on_files(d, say)
    say(f"eyes_lines: ok ({time.time() - t0:.0f} s)")


def on_files(d, say=RE.say):
    """The whole command on files as the store leaves them, for the first of two made-up walks (the other is not laid) -> the questions"""
    import eave_edges as EE
    made, W = RE.stored(d); e = [x for x in EE.yard(5)["E"] if x[2] == "eave"]; J = lambda n, v: (json.dump(v, open(f"{d}/{n}", "w")), f"{d}/{n}")[1]; log = []  # noqa: E731
    D = dict(v=1, at="2027-01-01T00:00:00Z", lines=[line(e[0], 1, 38, [run_("depth", 0, 12), run_("carried", 12, 37)], "1000000000001:1", 200.), line(e[1], 1, 38, [run_("depth", 0, 12), run_("carried", 12, 37)], "1000000000001:2", 200.), line(e[1], 1, 30, [run_("depth", 0, 29)], f"{RE.KEPT}:1", 200.), line(e[0], 1, 30, [run_("carried", 0, 29)], "1000000000002:1", 200., dict(laid=False))])
    go = lambda out, D, w=W, more=(), lot="second": EL.main(["ask", f"{d}/{out}", "--lot", lot, "--run", "q1", "--live", J("roof-edges.json", D), "--made", made, *[x for q in w for x in ("--walk", *q)], *more], log.append)  # noqa: E731
    go("lines.json", D); Q = json.load(open(f"{d}/lines.json")); s = "\n".join(log); k = sorted(a["cls"] for a in Q["asks"]); assert k.count("carried") >= 1 and len(k) >= 3 and all(a["kind"] == "line" and a["of"].startswith("1000000000001") and a["after"] == "" and len(a["doubts"]) == 2 for a in Q["asks"]), (k, log); assert all(os.path.exists(f"{d}/raw-{p['walk']}/{p['key']}") and p["walk"] == "1000000000001" for a in Q["asks"] for p in a["photos"])
    assert Q["walks"] == ["1000000000001", "1000000000002", RE.KEPT] and Q["open"] == ["1000000000001"]; sizes = re.search(r"at their two ends\): (.*?)\. The best", s)[1]; assert sizes.count(" ft ") == len(k) and not re.search("measured|carried", sizes), sizes      # (no size is told by kind: one on the page and not in the log would be the one on purpose)
    assert not re.search(r"key-|raw-|/tmp|\d\.\d{4}|planted", s) and all(len(v) < 890 for v in log), log; [say("    " + v) for v in log]
    # the real lines lie on the true eave where the photo truly was; the one on purpose does not
    for a in Q["asks"]:
        x = min(e, key=lambda x: np.linalg.norm(np.cross(x[1] - x[0], np.array(a["line"]["a"]) - [0, 0, 200] - x[0]))); far = float(np.linalg.norm(np.cross((x[1] - x[0]) / np.linalg.norm(x[1] - x[0]), np.array(a["line"]["a"]) - [0, 0, 200] - x[0]))); assert (far < .01) == (a["cls"] != "planted"), (a["cls"], far)
    # refused: lines drawn when the walks stood otherwise; nothing to tell where they stand by; the walk kept unread; a batch with answers. No line that may be asked about: a file that says so
    for D2, w, more, why in ((dict(D, lines=[dict(x, over=[v + .2 for v in x["over"]]) for x in D["lines"]]), W, (), "do not stand where"), (dict(D, lines=D["lines"][2:]), W, (), "do not stand where"), (D, [[f"{d}/raw-{RE.KEPT}", *W[0][1:]]], (), "kept unread"), (dict(lines=None), W, (), "could not be read"),
                             (D, W, ("--answers", J("said.json", dict(answers=[dict(id="1", ask="x", say="here", line={})]))), None), (D, W, ("--answers", J("said2.json", dict(answers=[dict(id="1", ask="x", say="here", line=dict(a=[0]))]))), "6.121 (4)")):
        try:
            go("no.json", D2, w, more); got = ""
        except SystemExit as x:
            got = str(x)
        assert (why is None and got == "") or (why and why in got), (why, got)
    go("none.json", dict(D, lines=[dict(D["lines"][0], runs=[run_("depth", 0, 2)])])); assert json.load(open(f"{d}/none.json"))["asks"] == [] and "Nothing to ask" in log[-1]
    # a walk each: one that stands off is not hidden by another that does not
    import sky_open as SO
    was = SO.own_ground
    try:
        g = np.meshgrid(np.arange(0, 12.), np.arange(0, 12.)); SO.own_ground = lambda raw: (g[0].ravel(), g[1].ravel(), np.zeros(144)); far = lambda w, n, up: [dict(walk=w, laid=True, a=[3., 3., 2.5 + up], b=[6., 3., 2.5 + up], over=[2.5, 2.5])] * n  # noqa: E731
        M = EL.moved([*far("1", 6, 0), *far("2", 4, 24 * IN)], {"1": ("", 0.), "2": ("", 0.), "3": ("", 0.)}); assert [n for _, n in M] == [8, 12] and abs(M[0][0] - 24) < .1 and abs(M[1][0]) < .1, M; assert EL.moved(far("1", 1, 0), {"3": ("", 0.)}) == []
    finally:
        SO.own_ground = was
    # what was asked earlier comes first
    os.makedirs(f"{d}/a"); q = lambda *i: dict(asks=[dict(id=v, photos=[1]) for v in i] + [dict(id="z", photos=[])]); J("a/questions.json", q("1", "2")); J("a/answers.json", dict(answers=[dict(id="p", ask="1", say="deck", sq=[[1, 2]])])); J("a/eaves.json", q("3")); assert EL.left([f"{d}/a", f"{d}/nobody"], log.append) == 2 and "floor 1, new roof edges 1" in log[-1]  # noqa: E731
    try:
        EL.main(["left", f"{d}/a"], log.append); raise AssertionError("not refused")
    except SystemExit as x:
        assert "come after those" in str(x)
    J("a/answers.json", dict(answers=[dict(id=f"p{i}", ask=i, say="cant", sq=[[1, 2]]) for i in "12"])); J("a/eaves-said.json", dict(answers=[dict(id="r", ask="3", say="off", line=dict(a=[0]))])); EL.main(["left", f"{d}/a"], log.append); assert log[-1].endswith("floor 0, new roof edges 0."); return Q
