#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF pine_trail.py (docs/TWIN-TUNING.md 6.123): they prove the code, no number of a lot.
  selftest()          yards of cells where the name "evergreen" is lost in a place that was planted: each must give its own word, by the lidar's crowns and by plain tiles, and a broken or a wrong input none; the naming against the map's update's own code, to the byte; what the owner told, followed
  selftest("whole")   and through surfaces.py whole: the word off and on, every file and the log the same to the byte; what the watch counted against the files themselves
"""
import contextlib
import glob
import gzip
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import pine_trail as PT  # noqa: E402

FT = PT.FT
NAMES = ["other", "tree", "sky", "building", "evergreen", "shrub", "plant"]; EV, TREE, SHRUB = (NAMES.index(k) for k in ("evergreen", "tree", "shrub"))
W, H, I0, J0 = 260, 260, 12340, 54320      # (far from nought, so that a place in the log would be seen)
IDS = [str(1700000000001 + i) for i in range(4)]
STEPS = ["in the file", "one dot a 3 in cube of its walk", "a tree past 13 ft that four photos do not agree on", "under the ground"]


def spot(i):
    """The i-th crown's middle, in squares: every second 10 ft tile"""
    return I0 + 5 + 20 * (i % 12), J0 + 5 + 20 * (i // 12)


def made(crowns, lost=None, seed=1, over=None):
    """crowns: [(how many, {walk: (photos, cells a photo, feet off, the share of each photo's cells named evergreen)}, green)]. lost: {step: (share of evergreen dots, of tree dots)} -> pines.npz as a dict, and the lidar's (heights, i0, j0)"""
    g = np.random.default_rng(seed); R, E, N = [], [], []; V = np.zeros((H, W)); i = 0
    for many, seen, green in crowns:
        for _ in range(many):
            ce, cn = spot(i); y, x = np.mgrid[-4:4, -4:4]; V[cn - J0 - 4:cn - J0 + 4, ce - I0 - 4:ce - I0 + 4] = 9 - .2 * np.hypot(x + .5, y + .5)
            for w, (photos, cells, far, share) in seen.items():
                for p in range(photos):
                    r = np.zeros(cells, PT.CELL); r["w"], r["pic"], r["cell"] = w, 1000 * i + p, g.permutation(6912)[:cells]; r["h"] = g.uniform(7, 24, cells) * FT; r["d"] = (far + g.uniform(-1, 1, cells)) * FT; ev = np.arange(cells) < round(share * cells); r["yk"] = np.where(ev, EV, TREE); r["green"] = g.random(cells) < green
                    r["second"], r["old"], r["near"] = 255, np.where(ev, 1, 2), r["d"] <= PT.NEAR_M; R.append(r); E.append((ce + g.uniform(-4, 4, cells)) * FT); N.append((cn + g.uniform(-4, 4, cells)) * FT)
            i += 1
    C, E, N = np.concatenate(R), np.concatenate(E), np.concatenate(N); u = g.random(len(C)); a = np.zeros((len(C), 2))
    for k, (e, t) in (lost or {}).items():      # (each rule takes its own share of them all)
        s = np.where(C["yk"] == EV, e, t); C["out"][(u >= a[:, 0]) & (u < a[:, 0] + s)] = k; a[:, 0] += s
    import cloud_study as CS
    m = C["near"] > 0; std = CS.standing_kinds(E[m], N[m], C["h"][m], C["yk"][m], NAMES, I0, J0, W, H, FT)[0]; walks = []
    for w, n in enumerate(IDS):
        c = C[C["w"] == w]; kinds = np.bincount(c["yk"], minlength=len(NAMES) + 1); fate = np.zeros((2, 4, 3), int); fate[:, 0, 0] = [(c["yk"] == EV).sum(), (c["yk"] != EV).sum()]
        walks.append(dict(id=n, kinds=kinds.tolist(), all=kinds.tolist(), fate=fate.tolist(), photos=5, not_used=0, ever_photos=1, plant_photos=3, check=[[100, 2], [100, 20]], cubes=[10, 8, 1], before=[[5, 3, 1], [1, 50, 2], [0, 4, 90]], gone=[0, 50, 0], placed=True))
    doc = dict(names=NAMES, steps=STEPS, found=[1000, 1000], points={n: 1000 for n in IDS}, grid=[I0, J0, FT], walks=walks); doc.update(over or {})
    return dict(doc=json.dumps(doc), cells=C, e=E, n=N, std=std), (V, I0, J0)


def unplaced(D, many=200000, photos=(40, 40, 40), pieces=3000):
    """The same yard, and evergreens on the photos that never got a distance: `many` cells a walk (half with no sure distance, half past 39 ft), in `pieces` pieces of `photos` photos"""
    doc = json.loads(D["doc"])
    for w, n in zip(doc["walks"], photos):
        for k in ("kinds", "all"):
            w[k][EV] += many
        w["fate"][0][1][1] += many // 2; w["fate"][0][2][1] += many - many // 2; w["gone"] = [pieces if n else 0, w["gone"][1], n]
    return {**D, "doc": json.dumps(doc)}


ALL = lambda *v: {w: v for w in range(3)}  # noqa: E731
BARE = (34, ALL(4, 60, 20, 0.), .08)
PINES = {      # the word: who sees what of eight pines beside 34 bare trees
    "REACH": [(8, ALL(4, 60, 33, 1.), .4), BARE],
    "OUTVOTED": [(8, {0: (3, 30, 15, 1.), 1: (3, 30, 15, 1.), 2: (12, 120, 15, 0.)}, .4), BARE],      # two walks for it, and the third stood before it four times as long
    "THE NAME ARRIVES": [(8, ALL(4, 60, 15, 1.), .4), BARE],
    "MIXED": [(4, ALL(4, 60, 33, 1.), .4), (4, ALL(4, 60, 15, 1.), .4), BARE],
    "DISAGREE": [(8, {0: (4, 60, 15, 1.), 1: (4, 60, 15, 0.), 2: (4, 60, 15, 0.)}, .4), BARE],
    "NAMED BY ONE WALK ONLY": [(20, {0: (6, 80, 15, 1.)}, .4), BARE],      # (on the map, and no other walk ever stood before them)
    "NAMED, BUT NEVER PLACED": [BARE],      # (and the photos full of evergreens with no distance: unplaced())
    "SELDOM NAMED": [(8, ALL(4, 60, 15, .1), .4), BARE],      # (the labeller calls them trees)
    "NOT TOLD": [(3, ALL(4, 60, 15, 1.), .4), (20, ALL(4, 60, 20, 0.), .08)],
}


def _refused(what, f):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except SystemExit as x:
        assert what in str(x), (what, str(x)); return
    raise AssertionError(f"not refused: {what}")


def words(say):
    """Each planted cause gives its own word; none of them is found where another was planted"""
    for want, crowns in PINES.items():
        D, L = made(crowns); D = unplaced(D) if want == "NAMED, BUT NEVER PLACED" else D; log = []; before = {k: D[k].tobytes() for k in ("cells", "e", "n", "std")}; R = PT.read(D, L, say=log.append); assert R["word"] == want and R["words"] == [want, want] and not R["bad"], (want, R["word"], R["words"], R["count"], R["at"], R["bad"])
        assert all(D[k].tobytes() == v for k, v in before.items()), "the print altered what it read"; bare = PT.read(D, (L[0] * 0, *L[1:]), say=lambda *_: None); assert bare["words"] == [want, want], ("a lidar that has nothing there takes nothing away", want, bare["words"])
        assert all(len(v) < 890 for v in log) and not any(re.search(r"nan|inf\b|123[4-6]\d|54[3-5]\d\d\b|37[6-9]\d\.|165\d\d", v) for v in log), [v for v in log if len(v) >= 890 or "nan" in v][:2] or "a place in the log"
        A = R["ask"]; xy = {c["id"]: (c["e"], c["n"]) for c in R["crowns"]}; close = [1 for i, a in enumerate(A) for b in A[:i] if np.hypot(*np.subtract(xy[a["id"]], xy[b["id"]])) < PT.ASKED_APART * FT - .03]; assert 6 <= len(A) <= 12 and len({a["id"] for a in A}) == len(A) and not close and all(a["cells"] and a["walk"] in IDS for a in A), (want, len(A), len(close)); json.dumps(R)
        if want == "SELDOM NAMED":
            assert sum(a["group"] == "green, not so named by either" for a in A) >= 3, "pines the labeller misses are among those the owner is asked"
        if want == "NAMED BY ONE WALK ONLY":
            assert sum(a["group"] == "named evergreen" for a in A) >= 3, "the crowns one walk named are among those the owner is asked"
        say(f"  {want}: " + ", ".join(f"{k.lower()} {v}" for k, v in R["count"].items() if v) + f"; the raw share named evergreen {100 * R['raw']:.0f}%")
    # five firm crowns, four of them lost in one place: two thirds, and not five of them (the bar is both)
    go = lambda D, L, say=lambda *_: None: PT.read(D, L, say=say)["words"]  # noqa: E731
    for a, b, want in ((4, 1, "MIXED"), (4, 2, "MIXED"), (5, 2, "REACH"), (5, 3, "MIXED")):
        assert go(*made([(a, ALL(4, 60, 33, 1.), .4), (b, ALL(4, 60, 15, 1.), .4), BARE])) == [want] * 2, (a, b, want)
    # named on the photos and never placed: it is no word where one walk alone has it, where the photos are few, or where far more pieces were placed; and where a stronger word stands, that one is given and the share told beside it
    D, L = made([BARE]); assert go(unplaced(D, photos=(40, 0, 0)), L) == go(unplaced(D, photos=(14, 14, 40)), L) == go(unplaced(D, pieces=20), L) == ["SELDOM NAMED"] * 2; assert go(unplaced(D, photos=(15, 15, 0)), L) == ["NAMED, BUT NEVER PLACED"] * 2
    D, L = made(PINES["THE NAME ARRIVES"]); log = []; assert go(unplaced(D), L, log.append) == ["THE NAME ARRIVES"] * 2 and any("NAMED AND NEVER PLACED: 9" in v and ": REACHED" in v for v in log) and "never got a distance" in log[-3]
    on, ev = np.zeros((2, 128 * 72), bool); a = np.zeros((128, 72), bool); a[0:8, 0:8] = a[64:72, 40:48] = a[120:128, 64:72] = True; on[a.ravel()] = ev[a.ravel()] = True; a[:] = False; a[30:33, 30:33] = a[90:96, 8:16] = True; on[a.ravel()] = True; assert PT.patches(on, ev, 72, 128) == 3 and PT.patches(on & False, ev, 72, 128) == 0; g = np.random.default_rng(2); on[:] = True; ev = g.random(len(on)) < .2; assert PT.patches(on, ev, 72, 128) == 0, "a name strewn over the photo makes no piece"
    # the would-be count is the switch's own: today's squares stay, and what the wider vote would take from them is told beside
    log = []; D, L = made([(8, {0: (4, 60, 15, 1.), 1: (4, 60, 15, 1.), 2: (8, 200, 31, 0.)}, .4), BARE]); PT.read(D, L, say=log.append); t = f"{(D['std'] == 2).sum():,}"; assert any("WOULD BE EVERGREEN" in v and f"33 ft {t} (0 new; {t} of today's would lose" in v for v in log), [v for v in log if "WOULD BE" in v]
    # a lidar that joins a pine with the bare tree beside it, seen far more: the two cuts part, and there is no word
    D, L = made([(1, ALL(4, 60, 15, 1.), .4), (1, ALL(12, 300, 15, 0.), .1)] * 8 + [BARE]); V = L[0].copy()
    for i in range(0, 16, 2):
        (a, n), (b, _) = spot(i), spot(i + 1); x = np.arange(a - I0 - 4, b - I0 + 4); V[n - J0 - 4:n - J0 + 4, x] = 9 - .1 * np.abs(x - x.mean())
    R = PT.read(D, (V, *L[1:]), say=lambda *_: None); assert R["words"][1] == "THE NAME ARRIVES" and R["words"][0] != R["words"][1] and R["word"] == "NOT TOLD", R["words"]
    # what a rule by walks does: two for and two against is no firm crown; four for and two against is
    for fo, ag, want in ((2, 2, "DISPUTED"), (2, 1, "FIRM"), (3, 1, "FIRM"), (1, 0, "ONE WALK"), (0, 2, "NOT NAMED"), (0, 1, "SELDOM SEEN")):
        D, L = made([(2, {w: (3, 40, 15, float(w < fo)) for w in range(fo + ag)}, .1)]); K = PT.follow(D["cells"], np.floor(D["n"] / FT).astype(int), np.floor(D["e"] / FT).astype(int), D["cells"]["yk"] == EV, np.zeros(len(D["e"]), np.uint8), None, STEPS); assert set(K["kind"]) == {want}, (fo, ag, K["kind"])
    # a photo taken from too high is in the squares and in no dot
    D, L = made(PINES["THE NAME ARRIVES"]); a = PT.read(D, L, say=lambda *_: None); D["cells"]["high"] = 1; b = PT.read(D, L, say=lambda *_: None); assert b["word"] == a["word"] and a["points"] != "NOT TOLD" and b["points"] == "NOT TOLD"


def held(far):
    """Evergreens are held to trees only where trees were seen; and what never got a distance is told beside the word"""
    for near, bare, want in ((.3, 34, "AS TREES ARE"), (.6, 34, "MORE THAN TREES"), (.3, 0, "NO TREES TO HOLD IT TO")):      # eight pines at 20 ft, where trees lose 3 in 10, and eight past 26 ft, where no tree was seen and 9 in 10 go
        D, L = made([(8, ALL(4, 120, 20, 1.), .4), (8, ALL(4, 120, 33, 1.), .4)] + [(bare, ALL(4, 120, 20, 0.), .08)] * (bare > 0)); C = D["cells"]; u = np.random.default_rng(3).random(len(C)); C["out"] = np.where(C["d"] > PT.BANDS[1], u < .9, u < np.where(C["yk"] == EV, near, .3)) * 2; log = []; R = PT.read(D, L, say=log.append); assert R["points"] == f"LOST TO ONE RULE: {far}, {want}", (R["points"], want)
        assert "MOST OF THEM ARE LOST BEFORE" not in log[-2] and "dots read: 100% of all the evergreen cells" in log[-2], log[-2]
    D, L = made([(8, ALL(4, 120, 20, 1.), .4), BARE]); log = []; assert PT.read(unplaced(D), L, say=log.append)["points"] == "KEPT AS OFTEN AS NOT" and "MOST OF THEM ARE LOST BEFORE ANY RULE OF THE DOTS" in log[-2], log[-2]


def points(say):
    """The dots: the rule that was planted is the one named"""
    P = [(8, ALL(4, 120, 20, 1.), .4), (34, ALL(4, 120, 20, 0.), .08)]; go = lambda lost, c=P, **o: PT.read(*made(c, lost, over=o), say=lambda *_: None)["points"]  # noqa: E731
    far = STEPS[2]
    for lost, want in (({2: (.7, .7)}, f"LOST TO ONE RULE: {far}, AS TREES ARE"), ({2: (.7, .3)}, f"LOST TO ONE RULE: {far}, MORE THAN TREES"), ({2: (.3, .3), 3: (.35, .1)}, "LOST TO SEVERAL RULES"), ({2: (.2, .5)}, "KEPT AS OFTEN AS NOT"), ({1: (.5, .5), 2: (.05, .4)}, "KEPT AS OFTEN AS NOT")):
        assert go(lost) == want, (lost, go(lost), want)
    assert go({2: (.7, .7)}, c=[(1, ALL(4, 60, 20, 1.), .4), BARE]) == "NOT TOLD", "too few"; assert go({2: (.7, .7)}, found=[1000, 980]) == "NOT TOLD", "dots that do not find their photo"; held(far); say("  the dots: one rule as trees, one rule more than trees, several, kept; too few and unknown dots give no word")


def broken(say):
    """A broken or a wrong input is refused, or gives no word"""
    D, L = made(PINES["REACH"]); doc = lambda **k: {**D, "doc": json.dumps({**json.loads(D["doc"]), **k})}; W0 = json.loads(D["doc"])["walks"]; q = lambda x, l=L, live=False: PT.read(x, l, live, say=lambda *_: None)  # noqa: E731, E741
    _refused("kept unread", lambda: q(doc(walks=[{**W0[0], "id": PT.NEVER}, *W0[1:]]))); _refused("not the six walks", lambda: q(D, live=True)); _refused("no photo with names", lambda: q(doc(grid=None))); _refused("no photo with names", lambda: q(doc(walks=[{**w, "photos": 0} for w in W0]))); _refused("belong together", lambda: q({**D, "e": D["e"][1:]})); _refused("belong together", lambda: q(doc(steps=STEPS[:0] + ["x"]) | dict(cells=_with(D, out=3))))
    _refused("heights of plants", lambda: PT.lidar_tops(dict(w=1, h=1))); _refused("kept unread", lambda: PT.main(["name", "a", "b", f"m1-{PT.NEVER}"])); _refused("nothing is told", lambda: q({**D, "cells": D["cells"][:0], "e": D["e"][:0], "n": D["n"][:0]}))
    s = D["std"].copy(); s[s == 1] = 2; R = q({**D, "std": s}); assert R["word"] == "NOT TOLD" and R["points"] == "NOT TOLD" and R["bad"], "squares that are not the map's"
    # held to the live update: its own numbers pass, and each wrong one voids it
    six = [(n, *PT.LIVE[n]) for n in PT.SIX]; kin = lambda t: [round(1000 * (100 - t) / 100), 0, 0, 0, round(10 * t), 0, 0, 0]  # noqa: E731
    live = lambda f=lambda i, p, d, t: (p, d, t): doc(walks=[{**W0[0], "id": n, "photos": p - 3, "not_used": 3, "all": kin(t)} for i, (n, *v) in enumerate(six) for p, d, t in [f(i, *v)]], points={n: f(i, *v)[1] for i, (n, *v) in enumerate(six)})  # noqa: E731
    assert q(live(), live=True)["word"] == "REACH", "the live update's own numbers"
    for f in (lambda i, p, d, t: (p + (i == 2), d, t), lambda i, p, d, t: (p, d * (.85 if i == 0 else 1), t), lambda i, p, d, t: (p, d * 1.07, t), lambda i, p, d, t: (p, d, t + 3 * (i == 4))):
        R = q(live(f), live=True); assert R["bad"] and R["word"] == "NOT TOLD" and R["points"] == "NOT TOLD", R["bad"]
    assert PT.LIVE[PT.SIX[0]] == (793, 484918, 9) and PT.NEVER not in PT.SIX
    say("  refused: the walk kept unread, other walks than the six, parts that do not belong together, a lidar with no plants; void: other squares, other photos, other dots, another labeller's shares")


def _with(D, **k):
    C = D["cells"].copy()
    for a, v in k.items():
        C[a] = v
    return C


def the_owner(say):
    """What the owner told, followed to where those crowns were lost"""
    R = PT.read(*made(PINES["SELDOM NAMED"]), say=lambda *_: None); miss = [c for c in R["crowns"] if c["evergreen"] and not c["walks_for"]]; rest = [c for c in R["crowns"] if not c["evergreen"]]; assert len(miss) == 8; log = []; A = {str(c["id"]): "evergreen" for c in miss[:6]} | {str(c["id"]): "bare" for c in rest[:5]}; assert PT.told(R, A, log.append)["word"] == "NOT NAMED" and "the labeller" in log[-1]
    for want in ("REACH", "OUTVOTED"):
        R = PT.read(*made(PINES[want]), say=lambda *_: None); A = {str(c["id"]): "evergreen" for c in R["crowns"] if c["kind"] == "FIRM"}; assert len(A) == 8 and PT.told(R, A, log.append)["word"] == want
    for want, where in (("THE NAME ARRIVES", "THE NAME ARRIVES"), ("NAMED BY ONE WALK ONLY", "THE NAME ARRIVES"), ("DISAGREE", "DISAGREE")):      # (a crown one walk named and none spoke against is followed like any other)
        R = PT.read(*made(PINES[want]), say=lambda *_: None); A = {str(c["id"]): "evergreen" for c in R["crowns"] if c["evergreen"]}; assert len(A) >= 8 and PT.told(R, A, log.append)["word"] == where and "twelve" not in log[-1], log[-1]
    assert PT.told(R, dict(list(A.items())[:3]), log.append)["word"] == "NOT TOLD", "three are too few"; assert PT.told(R, {k: "ivy" for k in A}, log.append)["word"] == "NOT TOLD"; _refused("void", lambda: PT.told({**R, "bad": ["x"]}, A)); _refused("no word of the page", lambda: PT.told(R, {"999999": "evergreen"})); _refused("no word of the page", lambda: PT.told(R, {**A, next(iter(A)): "yes"})); _refused("no answer", lambda: PT.told(R, {}))
    say("  what the owner told: a pine the labeller calls a tree comes out as NOT NAMED, one past 26 ft as REACH, one outvoted as OUTVOTED")


def naming(say):
    """The photos' names are the map's update's own, both files, to the byte; the second choice is never the first"""
    from PIL import Image

    import replay_names as RN
    g = np.random.default_rng(4); kinds = NAMES
    with tempfile.TemporaryDirectory(prefix="pines-") as d:
        a = f"{d}/m1-1700000000001"; os.makedirs(a); json.dump([dict(name=f"key-{i:04d}.jpg", w=480, h=1067) for i in range(4)], open(f"{a}/keys-0000.json", "w")); json.dump(dict(kinds=kinds), open(f"{d}/yard.json", "w")); open(f"{d}/yard.onnx", "w").write("x")
        for i in range(4):
            Image.fromarray(g.integers(0, 255, (30, 14, 3), np.uint8)).resize((480, 1067)).save(f"{a}/key-{i:04d}.jpg")
            if i != 3:
                np.r_[np.array([72, 128], "<u2"), np.zeros(72 * 128, "<u2")].astype("<u2").tofile(f"{a}/key-{i:04d}.rdepth")
        b = f"{d}/up"; shutil.copytree(a, b); assert PT.name(a, RN._Net(), kinds, (RN._Net(), kinds[::-1])) == 3; RN._update(b, f"{d}/yard.onnx", f"{d}/yard.json"); raw = lambda q, e: {os.path.basename(f): open(f, "rb").read() for f in glob.glob(f"{q}/*.{e}")}; assert all(len(raw(a, e)) == 3 and raw(a, e) == raw(b, e) for e in ("yk", "ade")), "the names are not the update's"  # noqa: E731
        y, s, o = (np.fromfile(f"{a}/key-0000.{e}", np.uint8)[4:] for e in ("yk", "y2", "y3")); n = 72 * 128; assert len(s) == 2 * n and (s[:n] != y).all() and len(np.unique(y)) > 2; want = np.array([1 if k == "evergreen" else 2 if k in PT.PLANTS else 0 for k in kinds[::-1]])[y]; assert np.array_equal(o, want), "the labeller before, by its own list of kinds"
        assert json.load(open(f"{a}/yard-kinds.json"))["kinds"] == kinds
        # a photo that will not open stops it, and its name is in no log; a labeller that does not answer as its list says is found before any walk is fetched
        open(f"{a}/key-0001.jpg", "wb").write(g.integers(0, 255, 300, np.uint8).tobytes())
        for rest in ((), (RN._Net(), kinds)):
            try:
                PT.name(a, RN._Net(), kinds, *([rest] if rest else [])); raise AssertionError("a broken photo was named")
            except SystemExit as x:
                assert "could not be named (UnidentifiedImageError)" in str(x) and "1700000000001" in str(x) and "key" not in str(x) and x.__suppress_context__, str(x)
        assert PT.answers(RN._Net(), kinds) is None and "5 kinds" in PT.answers(RN._Net(), kinds[:5]); _refused("gives no answer", lambda: PT.main(["answers", f"{d}/none.onnx", f"{d}/none.json"])); json.dump(dict(kinds=["tree"]), open(f"{d}/no.json", "w")); _refused("no kind evergreen", lambda: PT.main(["answers", f"{d}/yard.onnx", f"{d}/no.json"]))
    say("  the naming: .yk and .ade as the map's update writes them, to the byte")


def whole(say):
    """Two evergreens, one near the path and one 32 ft off it, a bare tree and a house, walked by three, one photo of them taken from 9 ft up: through surfaces.py as the bench calls it"""
    import roof_open_yard as RO
    import square_looks_yard as YD
    from PIL import Image
    t0 = time.time(); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="pines-"); ids = IDS[:3]; yk = ["other", "building", "turf", "tree", "sky", "evergreen", "shrub", "plant"]; z = yk.index
    try:
        G = YD.shoot(5, [(22, 30, 2, 12, 0, 16, YD.BUILT), (0, 7, -2, 3, 0, 15, YD.TREE), (10, 16, 20, 26, 0, 22, YD.TREE), (16, 20, -1, 3, 0, 14, YD.TREE)], walks=3, photos=70, apart=1, east=(-3, 24), off=(6, 14), pitch=(-12, 28)); raw_ev = 0
        for n, w in zip(ids, G):
            at = f"{d}/m1-{n}"; YD.files(at, w, [], yk); json.dump(dict(kinds=yk), open(f"{at}/yard-kinds.json", "w"))
            for i, (k, nm) in enumerate(zip(w["ask"], w["names"])):
                f = f"{at}/key-{i:04d}"; r = k["r"].ravel(); x = (k["V"][0, 3] + r * (YD.RAYS @ k["V"][:3, :3].T)[:, 0]) / FT; tree = nm.ravel() == 2; ev = tree & (x < 15.5); q = np.fromfile(f + ".yk", np.uint8); q = q[:4 + YD.NX * YD.NY]; q[4:][ev], q[4:][tree & ~ev] = z("evergreen"), z("tree"); q.tofile(f + ".yk"); a = np.fromfile(f + ".ade", np.uint8); a[4:][tree] = 6; a.tofile(f + ".ade"); s = np.fromfile(f + ".sem", np.uint8); s[4:4 + YD.NX * YD.NY][tree] = 3; s.tofile(f + ".sem")
                raw_ev += int(ev.sum()); np.concatenate([q[:4], np.where(ev, 1, np.where(tree, 2, 0)).astype(np.uint8)]).tofile(f + ".y3"); c = np.where(ev[:, None], [45, 85, 45], np.where(tree[:, None], [112, 104, 98], [120, 120, 118])); Image.fromarray(c.reshape(YD.NY, YD.NX, 3).astype(np.uint8).repeat(4, 0).repeat(4, 1)).save(f + ".jpg", quality=95)
        K = json.load(open(f"{d}/m1-{ids[0]}/keys-0.json")); up = max(range(len(K)), key=lambda i: int((np.fromfile(f"{d}/m1-{ids[0]}/key-{i:04d}.yk", np.uint8)[4:] == z("evergreen")).sum())); K[up]["view"][13] += 5 * FT; json.dump(K, open(f"{d}/m1-{ids[0]}/keys-0.json", "w")); p = f"{d}/m1-{ids[0]}/track-0.bin"; T = np.fromfile(p, "<f4").reshape(-1, 10); T[up, 3] += 5 * FT; T.tofile(p)

        def make(name, study):
            out = f"{d}/{name}"; os.makedirs(out); p = subprocess.run([sys.executable, f"{here}/surfaces.py", *[f"{d}/m1-{n}" for n in ids], "--colour", "--reach", "12", "--smooth", "--ade", "--deck-label", "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"}); assert p.returncode == 0 and os.path.exists(f"{out}/mapcloud.bin"), (p.stdout + p.stderr)[-2500:]
            raw = lambda f: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(f).read(), count=1) if f.endswith(".bin") else open(f, "rb").read()  # noqa: E731      (the 3D file says when it was made, to the second)
            return {f: raw(f"{out}/{f}") for f in sorted(os.listdir(out)) if f != "pines.npz"}, RO.plain(p.stdout + p.stderr, out)
        off, on = make("off", "default tops"), make("on", "default tops pines"); assert off == on and len(off[0]) >= 4, ("the word changed something", [k for k in off[0] if off[0][k] != on[0].get(k)], [v for v in on[1].splitlines() if v not in off[1].splitlines()][:3])
        D = dict(np.load(f"{d}/on/pines.npz")); doc, C = json.loads(str(D["doc"])), D["cells"]; log = []; R = PT.read(D, (np.zeros((4, 4)), 0, 0), say=log.append); assert not R["bad"], R["bad"]
        assert sum(w["kinds"][z("evergreen")] for w in doc["walks"]) == raw_ev == sum(np.sum(w["fate"][0]) for w in doc["walks"]) == np.sum([w["before"][0] for w in doc["walks"]]), "the raw count is not the files'"; f0, f1 = doc["found"]; assert f0 > 300 and f1 >= .99 * f0, ("the dots do not find their cells", f0, f1)
        said = re.search(r"kind 12\): ([\d,]+) of ([\d,]+) tree points", on[1]); n12 = int(said[1].replace(",", "")); inn = C["out"] == 0; mine = int((C["k12"][inn] > 0).sum()); assert n12 >= mine >= .97 * n12 > 0, ("kind 12", n12, mine); assert C["high"].sum() > 20 and (C["out"][C["high"] > 0] == 1).all() and C["near"][C["high"] > 0].any(), "the photo from 9 ft up: in the squares, in no dot"
        far = (C["yk"] == z("evergreen")) & (C["d"] > 9); assert far.sum() > 300 and not C["near"][far].any() and (D["std"] == 2).sum() > 8, (int(far.sum()), int((D["std"] == 2).sum())); assert len([k for k in R["drops"] if R["drops"][k][0] > 0]) >= 2
        assert all((w["gone"][0] > 0) == (w["gone"][2] > 0) for w in doc["walks"]) and sum(w["gone"][1] for w in doc["walks"]) > 20 and np.abs(R["never"] - sum(np.sum(w["fate"][0][1:]) for w in doc["walks"]) / raw_ev) < 1e-9, [w["gone"] for w in doc["walks"]]
        say(f"  through surfaces.py: off against on, {len(off[0])} files and the log ({len(off[1].splitlines())} lines) the same to the byte; {raw_ev:,} cells named in the files and {raw_ev:,} counted; {f1:,} of {f0:,} tree dots found again; {mine:,} of the {n12:,} dots the map calls evergreen ({time.time() - t0:.0f} s)")
        if os.environ.get("SHOW"):
            [say("    | " + v) for v in log]
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


def selftest(*more, say=print):
    t0 = time.time(); words(say); points(say); broken(say); the_owner(say); naming(say)
    if "whole" in more:
        whole(say)
    say(f"pine_trail selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    selftest(*sys.argv[1:])
