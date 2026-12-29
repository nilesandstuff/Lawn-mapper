#!/usr/bin/env python3
"""The self-test of eave_pooled.py (docs/TWIN-TUNING.md 6.89 (7)): the made-up yards of 6.89 (2), seeds 71 and 72, where the true edge is known; the rule's numbers; and the whole run on files.
    python -I scan/tools/eave_pooled.py --selftest          (one yard, the rule and the small parts: under a minute)
    python -I scan/tools/eave_pooled.py --selftest whole    (all of 6.89 (7)'s SELF-TEST; its parts run beside each other as programs of their own, as many as half the cores)"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_edges as EE  # noqa: E402
import eave_pooled as PL  # noqa: E402

FT = EE.FT
WORSE = dict(holes=.93, rough=.04, bare=.6, smear=1, pose=3., lab_off=2.)      # 6.84's WORST made worse: 93% of the cells missing, 4% noise in small blobs, 60% of the trim with no depth, names 2 cells off
CASES = dict(eaves=dict(), tall=dict(stor=2), flat=dict(what="box"))
YARDS = [f"{c}:{s}" for s in (71, 72) for c in CASES]
SAY_NOT = r"key-|raw-|\d\.\d{4}|/tmp"


def yard(case, seed):
    """Its photos, with 4% more noise in wide blobs, and how high its true edge stands"""
    from scipy.ndimage import gaussian_filter as gf
    y = CASES[case]; G = EE.walked(EE.yard(seed, y.get("stor", 1), y.get("what", "house"), False), seed + 100, **WORSE)
    for i, p in enumerate(G):
        q = gf(np.random.default_rng([seed, i, 9]).standard_normal(p["f"].shape), 8.); p["f"] = np.where(p["f"] > 0, p["f"] * (1 + .04 * q / q.std()), p["f"]).astype(np.float32)
    return G, 18.2 if case == "tall" else 9.


def walls(seed, high):
    """The two level sides, 34 ft of each, held 0 to 2.5 ft out of place"""
    g = np.random.default_rng(seed); u = np.arange(3.5, 37, 1.); O = []
    for w, (y, n) in enumerate(((0., -1.), (28., 1.))):
        O.append(dict(Q=np.c_[-20 + u, np.full(len(u), y + n * float(g.uniform(0, 2.5)))] * FT, T=np.repeat([[1., 0]], len(u), 0), N=np.repeat([[0, n]], len(u), 0), top=np.full(len(u), (high - .6) * FT), low=np.zeros(len(u)), wall=np.full(len(u), w), word=np.ones(len(u), int)))
    return {k: np.concatenate([o[k] for o in O]) for k in O[0]}


def asked(G, W, high, null=True):
    """-> ft told, within 9 in of the true height, 1.5 ft off or more, by another photo's distances, on the bare face, and how many of that could be told"""
    k = np.arange(len(W["Q"])); w = np.zeros(len(G), int); C = PL.Cells(G); A = PL.asked(W, k, C, w, [0], C.given(PL.handed_on(G, w)) if null else None, np.full(len(k), high)); t = A["told"]["told"]; e = (A["H"]["told"] - high)[t]
    return dict(told=int(t.sum()), could=int(A["could"].sum()), near=int((np.abs(e) < .75).sum()), off=int((np.abs(e) >= 1.5).sum()), null=int(A["told"]["null"].sum()) if null else 0, bare=int(A["told"]["bare"].sum()), bare_can=int(A["could_bare"].sum()), null_can=int(A["could_null"].sum())), A


def test_yard(name, say):
    t0 = time.time(); case, seed = name.split(":"); G, high = yard(case, int(seed)); W = walls(int(seed), high); built = time.time() - t0; r, A = asked(G, W, high); O = {name: r}; took = time.time() - t0 - built
    if case == "eaves":
        O["over:" + seed] = asked([dict(p, l=np.where(np.isin(p["l"], (2, 4)), 1, p["l"])) for p in G], W, high)[0]
        for what, H in (("no depth", [dict(p, f=np.minimum(p["f"], 0)) for p in G]), ("windows alone", [dict(p, l=np.where(p["l"] == 1, PL.WINDOW, p["l"])) for p in G])):
            q = asked(H, W, high, False)[0]; assert q["told"] == q["could"] == 0, (what, q)
    for k, v in O.items():
        say(f"  {k:9s} {len(W['Q'])} ft asked: could be told {v['could']}, told {v['told']} ({v['near']} within 9 in high, {v['off']} 1.5 ft off or more); another photo's distances {v['null']} ({v['null_can']} could be); bare face {v['bare']} of {v['bare_can']}")
    say(f"NUMBERS {json.dumps(O)}"); say(f"  {name}: the yard {built:.0f} s, one asking with its null and its bare face {took:.1f} s"); return O


def all_met(O, seeds=(71, 72)):
    """6.89 (7)'s SELF-TEST"""
    s = lambda c, k: sum(O[f"{c}:{n}"][k] for n in seeds)  # noqa: E731
    want = [("eaves 9 ft up: 40 ft told or more", s("eaves", "told"), s("eaves", "told") >= 40), ("none of them 1.5 ft off", s("eaves", "off"), s("eaves", "off") == 0), ("names running on over them: 25 or more", s("over", "told"), s("over", "told") >= 25), ("the flat top: 6 at most", s("flat", "told"), s("flat", "told") <= 6), ("the tall wall's bare face: 0", s("tall", "bare"), s("tall", "bare") == 0 and s("tall", "bare_can") >= 40), ("distances of another photo: 1 in 10 at most of what is told", s("eaves", "null"), s("eaves", "null") <= .1 * s("eaves", "told"))]
    return want


# ---------------------------------------------------------------- small parts, by hand

def test_rows():
    W = dict(Q=np.c_[[0, 1, 2, 3, 4, 7, 8, 9, 0, 1, 2], [0.] * 8 + [5.] * 3] * FT, T=np.repeat([[1., 0]], 11, 0), wall=np.array([0] * 8 + [1] * 3)); n = np.nan; o = np.random.default_rng(1).permutation(11)
    for h, want in (([9, 9.5, 10, 12, 12, 12, 12, n, 9, 9, 9], [1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1]), ([9, 9.8, 10, 10.1, n, 9, 9, 9, 9, n, 9], [0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0])):
        k = np.arange(11); assert PL.rows(W, k, np.array(h, float)).astype(int).tolist() == want; assert PL.rows(W, o, np.array(h, float)[o])[np.argsort(o)].astype(int).tolist() == want      # (whatever their order)
    assert PL.in_row(np.array([0, 1, 1, 1, 1, 0], bool), 4) and not PL.in_row(np.array([1, 1, 1, 0, 1, 1], bool), 4) and not PL.in_row(np.zeros(5, bool), 4)
    # seen from 10 ft before the wall and 5 up, a thing 2 ft out and 9 up lies on the wall's rungs at 10; one 2 ft behind the held line lower
    q = lambda o: PL.on_plane(np.array([[0, -10, 5.]]) * FT, np.zeros(2), np.array([0., -1.]), 0., o, 9.)[0]; assert abs(q(2.) - 10) < 1e-6 and abs(q(0.) - 9) < 1e-6 and q(-2.) < 9 and np.isnan(q(9.8))  # noqa: E731


def one_photo(out=1.5, over="sky", x=0., y=-12., deep=1.):
    """A photo by hand, 12 ft before a wall along x whose band from 8 to 9 ft hangs `out`; over it: sky (by its name), behind (building 5 ft back), on (the same wall)"""
    az, els = np.radians(np.arange(-20, 20.1, 1.)), np.radians(np.arange(-20, 60, 1.)); A, E = np.meshgrid(az, els, indexing="ij"); C = np.array([x, y, 5.]) * FT; f, l = np.zeros(A.shape, np.float32), np.full(A.shape, 4, np.uint8)  # noqa: E741
    for o, z0, z1 in ((-5. if over == "behind" else 0., 9., 14.), (0., 1., 9.), (out, 8., 9.)):
        if over == "sky" and z0 == 9.:
            continue
        r = (-y - o) * FT / np.cos(A); z = C[2] + r * np.tan(E); k = (z >= z0 * FT) & (z < z1 * FT); f[k] = (r / np.cos(E))[k] * deep; l[k] = 1
    return dict(C=C, az=az, els=els, f=f, l=l, t=x, smooth=False)


def test_pick():
    """Photos by hand of a known band: how far out, how high, its place off a wall held wrong; four photos and not from one place; a wall that goes on; a window; two walks"""
    N, T, z = np.array([0., -1.]), np.array([1., 0.]), np.zeros(2); go = lambda G, held=0., **k: PL.pick(PL.Cells(G).at(z + N * held * FT, T, N, 0.), **k)  # noqa: E731
    G = [one_photo(x=x) for x in (-3, -1, 1, 3)]
    for held in (0., 1.5, -1.):
        b, can = go(G, held); assert b and abs(b["out"] - 1.5) < .1 and abs(b["off"] - (1.5 - held)) < .1 and 8.6 < b["h"] < 9.05 and b["n"] == 4 and (b["bare"] or held) and PL.in_row(can, 4) and abs(b["back"]) < .1, (held, b)
    assert go(G[:3]) [0] is None and go([one_photo(x=x) for x in (0, .5, 1, 1.5)])[0] is None and go([one_photo(x=x, over="on") for x in (-3, -1, 1, 3)])[0] is None and go(G, on=np.array([1, 1, 1, 0], bool))[0] is None and go(G, top=6.)[0] is None
    b, _ = go([one_photo(x=x, over="behind") for x in (-3, -1, 1, 3)]); assert b and not b["bare"], "building farther back over it is no end by depth"
    b, _ = go([one_photo(out=.3, x=x) for x in (-3, -1, 1, 3)]); assert b is None, "4 in out is told as an edge"
    b, _ = go([one_photo(out=4.5, x=x) for x in (-3, -1, 1, 3)]); assert b is None or b["out"] <= PL.HI, b
    assert go([dict(p, l=np.where(p["l"] == 1, PL.WINDOW, p["l"])) for p in G]) [0] is None, "a window speaks"
    W = dict(Q=np.c_[np.arange(5.) - 2, np.zeros(5)] * FT, T=np.repeat([T], 5, 0), N=np.repeat([N], 5, 0), top=np.full(5, 8.5 * FT), low=np.zeros(5), wall=np.zeros(5, int)); H = G + [one_photo(out=.2, over="on", x=x) for x in (-3, -2, 1, 2, 3)]; w = np.array([0] * 4 + [1] * 5); A = PL.asked(W, np.arange(5), PL.Cells(H), w, [0], None); assert A["told"]["told"].all() and A["told"]["by", 0].all() and not A["told"]["by", 1].any() and not A["told"]["all"].any() and A["could"].all(), "each walk by itself, or all together, is not what it is"
    A = PL.asked(W, np.arange(5), PL.Cells(H), w, [0, 1], None, None, [1]); assert not A["told"]["told"].any() and A["told"]["out", 1].all() and all(h["depth"] == 9 and h["wall"] == 9 for h in A["hold"])
    # the distances of the photo so many on, in its own walk and by its time
    g = [dict(p, t=t, f=np.full((3, 4), float(i + 1), np.float32)) for i, (p, t) in enumerate(zip(H[:6], (2, 0, 1, 5, 4, 3)))]; F = PL.handed_on(g, np.array([0, 0, 0, 1, 1, 1]), 1).reshape(6, -1)[:, 0]; assert F.tolist() == [2, 3, 1, 6, 4, 5], F      # (walk 0 in time: 2, 3, 1; walk 1: 6, 5, 4)
    p, q = dict(f=np.array([[-1, 1, 1, 1, -1]] * 3, np.float32)), np.array([[5, 0, -1]], np.float32); assert PL.dealt(p, q).tolist() == [[-1, 0, 0, 0, -1], [-1, 5, 0, 0, -1], [-1, 0, 0, 0, -1]]


def test_rules():
    A = dict(can=10, stake=60, new=[5], by_line=3, bare=2, bare_can=40, told=30, null=3, level=10, level_can=30, high=[9.] * 11 + [15.] * 9, high_walls=3); W = lambda ch, n=None: [v[0] for v in PL.word_rows(A | ch, PL.BARS[n or "one"])]; g = "GO"; assert W({}) == [g] * 6 and PL.word_of(PL.word_rows(A, PL.BARS["one"])) == "WAITS FOR ROW 7"  # noqa: E731
    for ch, i, w in ((dict(can=9), 0, "BETWEEN"), (dict(can=5), 0, "BETWEEN"), (dict(can=4), 0, "STOP"), (dict(new=[4]), 1, "BETWEEN"), (dict(new=[2]), 1, "BETWEEN"), (dict(new=[1]), 1, "STOP"), (dict(bare_can=39), 2, "NOT TOLD"), (dict(bare=3), 2, "BETWEEN"), (dict(bare=4), 2, "BETWEEN"), (dict(bare=5), 2, "STOP"), (dict(null=4), 3, "BETWEEN"), (dict(null=10), 3, "STOP"), (dict(told=0, null=0), 3, "NOT TOLD"), (dict(level=9), 4, "BETWEEN"), (dict(level=4), 4, "STOP"), (dict(level_can=29), 4, "NOT TOLD"), (dict(high=[9.1] * 20), 5, "BETWEEN"), (dict(high=[1.] * 15 + [16.] * 5), 5, "BETWEEN"), (dict(high=[15.1] * 20), 5, "STOP"), (dict(high=[1.] * 19), 5, "NOT TOLD"), (dict(high_walls=2), 5, "NOT TOLD")):
        q = W(ch); assert q[i] == w and all(v == g for j, v in enumerate(q) if j != i), (ch, q)
    T = dict(can=40, new=[5, 5, 5]); assert W(T, "three")[:2] == [g, g] and W(dict(T, can=39), "three")[0] == "BETWEEN" and W(dict(T, can=24), "three")[0] == "STOP" and W(dict(T, new=[15, 0, 0]), "three")[1] == "BETWEEN" and W(dict(T, new=[4, 1, 0]), "three")[1] == "STOP" and W(dict(T, new=[6, 0, 0]), "three")[1] == "BETWEEN"
    w = lambda ch, s=None: PL.word_of(PL.word_rows(A | ch, PL.BARS["one"]), s); assert w({}, g) == g and w({}, "NOT TOLD") == "BETWEEN" and w({}, "STOP") == "STOP" and w(dict(bare_can=39)) == "BETWEEN" and w(dict(level_can=29), g) == g and w(dict(high_walls=2), g) == g and w(dict(can=4), g) == "STOP"  # noqa: E731
    log = []; PL.tell_rule(A | dict(can=4), PL.BARS["one"], "this walk", log.append); assert "THE FIRST ROW STOPS" in log[0] and "row 2: not read" in log[2] and "row 7: WAITS" in log[-1]


# ---------------------------------------------------------------- the whole run on files

def test_files(say):
    """The folder eave_edges.py's own test makes: eave_carry.py run on it and kept; then this, with the lidar and the twin and without; another run's file; no depth; the three together; windows read apart"""
    import eave_carry as EC
    import eave_why_yard as WYY
    import eaves as EV
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="pooled-") as d:
        kept, was = [], EE.main

        def catch(a, _):
            kept.append(a); raise WYY._Found
        EE.main = catch
        try:
            EE.on_files(d, lambda s: None)
        except WYY._Found:
            pass
        finally:
            EE.main = was
        a = kept[0]; i = a.index("--stands"); lot = a[:i] + a[i + 2:]

        def go(o, a, k):
            EV.STANDS.clear(); log = []
            try:
                PL.main([a[0], o, *a[2:], *(["--kept", k] if k else [])], log.append)
            except SystemExit as e:
                raise AssertionError(log[-1:]) from e
            EV.STANDS.clear(); s = "\n".join(log); assert not re.search(SAY_NOT, s) and all(len(v) < 890 and not v.endswith(" ...") for v in log) and not os.path.exists(o + ".carry") and not os.path.exists(o + ".part"), [v for v in log if re.search(SAY_NOT, v) or len(v) >= 885]; return json.load(open(o)), s
        less = lambda a: [v for j, v in enumerate(a) if not any(a[j - b] in ("--roofs", "--twin") for b in range(min(3, j + 1)))]; J = {}  # noqa: E731
        for name, b in (("k1", a), ("k2", lot)):
            EV.STANDS.clear(); k = f"{d}/eave-carry-{name}.json"; EC.main([b[0], k, *b[2:]], lambda s: None); was = open(k, "rb").read(); J[name], s = go(f"{d}/eave-pooled-{name}.json", b, k); q, s2 = go(f"{d}/bare.json", less(b), k); assert q["feet"] == J[name]["feet"] and q["word"] == J[name]["word"] and "THE LIDAR'S ROOF EDGE" in s and "THE LIDAR'S ROOF EDGE" not in s2 and open(k, "rb").read() == was, "without the lidar and the twin other feet are told"
            assert all(v in s for v in ("THE SAME SEARCH", "at stake", "WHY SILENT", "THE EDGE'S BAND", "BARE FACE", "ANOTHER PHOTO'S DISTANCES", "KNOWN LEVEL EDGES", "THE FEET AT STAKE BY STRETCH", "NOT ASKED, though", "WITH THOSE DISTANCES", "OF THE FEET OF THAT HEIGHT", "EACH WALK BY ITSELF", "WHERE THE HELD WALLS STAND", "row 1: ", "row 7: WAITS")) and ("PHOTOS TOGETHER" in s) == (name == "k1"), s
            [say("    " + v) for v in s.splitlines()]
        n = J["k2"]["numbers"]; f = [v for v in J["k2"]["feet"] if v["told"]]; assert len(f) >= 20 and n["told"] == len(f), n
        # the places told lie on the house's true eaves, though the folder's walks each have a turn, a shift, a size and a height of their own
        E = [(p, q) for p, q, what, _ in EE.yard(5)["E"]]; up = [0, 0, 200.]; far = [min(np.linalg.norm(v - p - np.clip((v - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1) * (q - p)) for p, q in E) / FT for v in (np.array(x["place"]) - up for x in f)]; say(f"  on files: {len(f)} ft told by the two walks, {np.median(far) * 12:.0f} / {np.percentile(far, 80) * 12:.0f} in off the true edges (50 / 80%)"); assert np.median(far) < 1. and np.percentile(far, 80) < 1.6, np.round(far, 1)
        q = dict(json.load(open(f"{d}/eave-carry-k1.json")), edges=[]); json.dump(q, open(f"{d}/eave-carry-other.json", "w")); X, s = go(f"{d}/other.json", a, f"{d}/eave-carry-other.json"); assert X["word"] == "NO WORD" and "row 1" not in s
        json.dump(dict(J["k2"], of="k3", lot="first"), open(f"{d}/eave-pooled-k3.json", "w")); json.dump(dict(X, lot="first"), open(f"{d}/first.json", "w")); F = [f"{d}/eave-pooled-{v}.json" for v in ("k1", "k2", "k3")]; log = []; w = PL.three(F, log.append); assert w and "the three together" in "".join(log) and PL.three([*F[:2], f"{d}/first.json"], log.append) is None and "NO WORD" in log[-1] and not re.search(SAY_NOT, "".join(log)), log; [say("    " + v) for v in log[:11]]
        try:
            PL.three([*F[:2], f"{d}/other.json"], log.append)
        except AssertionError as e:
            assert "the three are not" in str(e)
        else:
            raise AssertionError("two runs of a new walk are taken for the three")
        for of, one in ((("c0ffee", "c0ffee", "c0ffee"), True), (("c0ffee", "c0ffee", "beef"), False), (("", "", ""), False)):      # one commit and one day, or it is said; no refusal
            for v, c in zip(F, of):
                q = json.load(open(v)); q.update(commit=c, day="2026-12-29"); json.dump(q, open(v, "w"))
            log = []; assert PL.three(F, log.append) == w and ("NOT ONE COMMIT AND ONE DAY" in "".join(log)) != one, log
        # the walk asked by name holds only the smoothed depth, another walk the raw: VOID, for its own photos are not asked, and "it holds no depth" would be read as row 1's STOP
        b = less(a); g = next(b[j + 3] for j, v_ in enumerate(b) if v_ == "--walk" and os.path.basename(os.path.normpath(b[j + 1])) == "raw-" + b[b.index("--stands") + 1]); was = {f: open(f, "rb").read() for f in glob.glob(f"{g}/*.rdepth")}; assert was
        for f in was:
            c = np.fromfile(f, "<u2"); q = c[2 + EE.NX * EE.NY:]; q[q >= 200] = 255; c.tofile(f)
        EV.STANDS.clear(); k = f"{d}/eave-carry-s.json"; EC.main([b[0], k, *b[2:]], lambda s: None); X, s = go(f"{d}/smooth.json", b, k); assert X["word"] == "VOID" and "of the walk asked by name holds" in s and "row 1" not in s, s
        for f, v in was.items():
            open(f, "wb").write(v)
        # a window is read apart where the labeller names one, and only there
        class V:
            pass
        i = lot.index("--walk"); raw, photos, grids = lot[i + 1:i + 4]; kinds = json.load(open(f"{raw}/yard-kinds.json"))["kinds"]; v = V(); v.G = [dict(p, smooth=p["smooth"]) for p in EE.read(raw, photos, grids, 0., True)[0]]; v.walk = np.zeros(len(v.G), int); G, _, w = PL.windows_in(v, {0: (photos, raw)}, 2); assert not w and len(G) == sum(p["deep"] and not p["smooth"] for p in v.G) > 50; b = kinds.index("building"); done = 0
        json.dump(dict(kinds=[*kinds, "window"]), open(f"{raw}/yard-kinds.json", "w"))
        for p in v.G:
            y = p["path"][:-4] + ".yk"
            if os.path.exists(y):
                c = np.fromfile(y, np.uint8); c[4:][(c[4:] == b) & (np.arange(len(c) - 4) % 72 < 36)] = len(kinds); c.tofile(y); done += p["deep"]
        G2, _, w = PL.windows_in(v, {0: (photos, raw)}, 2); a_, b_ = (sum(int((p["l"] == n).sum()) for p in Q) for Q, n in ((G, 1), (G2, 1))); c_ = sum(int((p["l"] == PL.WINDOW).sum()) for p in G2); assert 0 < len(w) <= done and a_ - b_ == c_ > 500 and all(np.array_equal(p["f"], q["f"]) for p, q in zip(G, G2)), (len(w), done, a_, b_, c_)
        # the same photos with no grid of depth: that search has nothing to say or no photo with depth, and it is no STOP
        e = list(less(lot)); [e.__setitem__(j + 3, "-") for j, v_ in enumerate(e) if v_ == "--walk"]; EV.STANDS.clear(); k = f"{d}/eave-carry-n.json"; EC.main([e[0], k, *e[2:]], lambda s: None); X, s = go(f"{d}/none.json", e, k); assert X["word"] == "VOID" and "STOP" not in s.replace("no STOP", ""), s
    say(f"  the whole run on files: a new walk's and a lot's; the lidar and the twin left out, the same feet; another run's file, no word; no depth, void; the three together ({time.time() - t0:.0f} s)")


def test_quiet():
    """A failure tells its class and its lines, and no photo's name"""
    def fails(*_):
        raise FileNotFoundError("m1-1000000000001/key-000123.yk")
    was, PL.run, log = PL.run, fails, []
    try:
        PL.main(["run", "o", "m", "--walk", "a", "b", "c"], log.append)
    except SystemExit as e:
        assert e.code == 1 and len(log) == 1 and "IT FAILED: FileNotFoundError" in log[0] and not re.search(SAY_NOT, log[0]), log
    else:
        raise AssertionError("a failure passes for an end")
    finally:
        PL.run = was


def small(say):
    test_rows(); test_pick(); test_rules(); test_quiet(); say("  by hand: the pooled word at one foot, feet in a row, the rungs, the photo handed on, the rule's bars")


def part(name, say):
    small(say) if name == "small" else test_files(say) if name == "files" else test_yard(name, say)


def selftest(which="", *some, say=EE.say):
    t0 = time.time()
    if which == "part":
        return part(some[0], say)
    if which != "whole":
        small(say); O = test_yard("eaves:72", lambda s: s.startswith("NUMBERS") or say(s)); r, q = O["eaves:72"], O["over:72"]; assert r["told"] >= 25 and r["off"] == 0 and r["null"] <= .1 * r["told"] and q["told"] >= 10 and q["off"] == 0, O; say(f"eave_pooled: ok ({time.time() - t0:.0f} s); the frozen self-test is --selftest whole"); return None
    from concurrent.futures import ThreadPoolExecutor
    cores = os.cpu_count() or 2; n = max(1, min(cores // 2, 4)); bad, O = [], {}; env = dict(os.environ, NUMBA_NUM_THREADS=str(max(1, cores // n)), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"); here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eave_pooled.py"); alone = ["-I"] if sys.flags.isolated else []
    with ThreadPoolExecutor(n) as T:
        for a, p in [(a, T.submit(subprocess.run, [sys.executable, *alone, here, "--selftest", "part", a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)) for a in ("files", *YARDS, "small")]:
            p = p.result(); [O.update(json.loads(v[8:])) if v.startswith("NUMBERS ") else say(v) for v in p.stdout.splitlines()]; bad += [a] if p.returncode else []
    assert not bad, f"these parts failed: {bad}"; want = all_met(O); [say(f"  {s}: {v}, {'met' if ok else 'NOT MET'}") for s, v, ok in want]; assert all(ok for *_, ok in want), "the frozen self-test (6.89 (7)) is not met"; say(f"eave_pooled: ok ({time.time() - t0:.0f} s)")
