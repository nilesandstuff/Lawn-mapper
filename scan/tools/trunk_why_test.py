"""The self-test of trunk_why.py: made-up woods in which each known upright is lost at ONE step of the blind look, and must be told there. Nothing here is real."""
import json
import math
import os
import re
import tempfile
import time

import numpy as np

import trunk_blind as B
import trunk_blind_test as X
import trunk_probe as T
import trunk_why as Y

FT, IN = T.FT, T.IN
AT = np.array([0., 10.])                         # ft: where the upright stands; the path runs along north 0
POST, HEDGE = [[*AT, .2, 99]], [[AT[0] + e, AT[1], .95, 99] for e in (-2.4, 0, 2.4)]


def path(rng, photos=24, x=(-9, 9), up=None, back=None):
    """Past it, each photo looking about at it, 0.7 s apart. up(i): degrees up, instead of a little down; back(i): ft farther off"""
    out = []
    for i, e in enumerate(np.linspace(*x, photos)):
        y = rng.normal(0, .2) - (back(i) if back else 0); a = math.atan2(AT[0] - e, AT[1] - y) + math.radians(rng.normal(0, 4)); out.append((np.array([e, y, 5]) * FT, T._turned(a, math.radians(up(i) if up and up(i) else rng.uniform(-14, -4)))))
    return out


def wood(ob, photos=24, x=(-9, 9), up=None, back=None, edit=None, wall=False, ground=None, off=15, other=None, t=None, **k):
    """One made-up walk past ob (east, north, half thickness, top: ft). edit(i, what each cell is on, how far beside the upright's middle line it lies, ft): the cells that lose their depth; other: what the later half of the photos walked past instead; t: when each photo was"""
    rng = np.random.default_rng(7); cam = path(rng, photos, x, up, back); G, what, S = [], [], []
    for o, c in ((ob, cam),) if other is None else ((ob, cam[:photos // 2]), (other, cam[photos // 2:])):
        S += T._shots(rng, np.array(o, float).reshape(-1, 4) * FT, cams=c, holes=.02, wall=wall, off=off, what=what, **k)
    for i, ((C, R, g), w) in enumerate(zip(S, what)):
        q = T.look(C, R, T.LENS, *T.PIC, g); v = AT * FT - C[:2]
        if edit:
            q = T.look(C, R, T.LENS, *T.PIC, np.where(edit(i, w, T.wrap(q["az"] - math.atan2(*v)) * math.hypot(*v) / FT), 0, g))
        G.append(q | dict(i=i, lab=np.where(w == -2, 1, np.where(w == -1, 5, 2)).astype(np.uint8)))
    n = len(S); C = np.array([c for c, _, _ in S]); W = dict(id="1", t=.7 * np.arange(n) if t is None else np.array(t, float), C=C, place=C, R=np.array([r for _, r, _ in S]), turn=np.zeros(n), size=np.ones(n), lens=np.tile(T.LENS, (n, 1)), wh=np.tile(np.array(T.PIC, float), (n, 1)), bounds=np.zeros(0), jobs=[(f"key-{j:04d}.jpg", None, set(), *T.PIC, None) for j in range(n)])
    r = dict(G=G, W=W, ground=ground or (lambda u, how=False: 0.)); lines = []; return Y.lot("made up", [r], AT[None] * FT, [5.], [Y.words(r, ".", ".")], lines.append), r, lines


def losses():
    """name, the step it must be lost at, with no leeway, what is there, how it is walked, the steps whose leaving out finds it (one of them at least must; the others must not)"""
    three = lambda i: 0 if i < 3 else 62  # noqa: E731
    return (("a post", None, None, POST, {}, None),
            ("no ground there", "ground", "ground", POST, dict(ground=lambda u, how=False: 0. if u[1] < 5 * FT else None), ["ground"]),
            ("in three pictures only", "frame", "frame", POST, dict(photos=9, x=(-4, 4), up=three), ["four"]),
            ("three photos near and three far", "band", "band", POST, dict(photos=6, x=(-3, 3), back=lambda i: 6 * (i % 2)), ["band"]),
            ("behind a shrub's whole height", "clear", "clear", [*POST, [0, 5.5, 3.2, 99]], {}, []),
            ("no depth for a foot and more to either side", "depth", "depth", POST, dict(edit=lambda i, w, x: np.abs(x) < 2.2), []),
            ("bark that gives no depth", "stem", "stem", POST, dict(edit=lambda i, w, x: w == 0), None),
            ("no trunk in the depth", "stem", "stem", [], {}, None),
            ("no depth past its edges", "told", "told", POST, dict(edit=lambda i, w, x: np.abs(x) > .25), ["untold", "sides"]),
            ("in a hedge", "sides", "sides", HEDGE, {}, ["sides"]),
            ("thin to three photos, thick to three", "width", "width", POST, dict(photos=6, x=(-2, 2), other=[[*AT, 1.3, 99]], t=[0, .7, 1.4, 9, 9.7, 10.4]), ["width"]),
            ("one side told by three photos", "each", "each", POST, dict(photos=15, edit=lambda i, w, x: (x < -.25) & (i % 5 != 2)), ["untold", "four"]),
            ("seen by few of those that could", "third", "third", POST, dict(photos=30, edit=lambda i, w, x: (np.abs(x) < 1.7) & (i % 15 > 2)), ["third"]),
            ("a better one 23 in from it", "apart", None, [[-.95, 10, .2, 99], [.95, 10, .2, 99]], {}, ["apart"]),
            ("before a wall", "wall", None, POST, dict(wall=True, off=11.6, x=(-3, 3)), ["wall"]))


def counts_agree(r):
    """What is counted of a photo at one place (looked) is what the look itself counts there, cell for cell -> how many photos were asked"""
    R3 = [L for L, _ in B.runs(r)]; n = 0
    for u in (AT * FT, (AT + [.3, -.2]) * FT, (AT + [3, 2]) * FT):
        for k, h in enumerate(T.HALF):
            for p in Y.looked(R3, u, 0., h)[0]:
                n += 1; assert p["S"][1 + 6 * k:7 + 6 * k].tolist() == [p["told"], int((np.abs(p["e"]) < T.STEM).sum()), p["sides"][0], p["far"][0], p["sides"][1], p["far"][1]]
    return n


def untouched(D):
    """The whole thing through its files: two walks, the twin, a tapped walk. The log up to the why's own first line and the kept file are byte for byte those of a run without it; the look counted is the look judged; a why that cannot be told costs the word nothing"""
    rng = np.random.default_rng(3); up = 200.; OB = np.r_[[[4 * i - 24, 8 + 5 * (i % 2), rng.uniform(.2, .5), 99] for i in range(12)], [[e, 11, 1., 3] for e in (-14, 2, 18)]] * FT; W = []
    for n, th, sh, si, ri in ((11, 1.1, (3., -7.), 1.02, 201.3), (12, -2.2, (-20., 4.), .97, 198.8), (13, .7, (5., 5.), 1., 201.)):
        what = []; S = T._shots(rng, OB, step=.7, holes=.3, what=what); w, at = T._files(f"{D}/{n}", [(C + [0, 0, up], R, g) for C, R, g in S], th, sh, si, ri, up, laid=n != 13); X.yk(w[0], S, what, rng); W.append(w)
    json.dump(dict(v=1, trunks=[at([*(p[:2] - [0, p[2]]), up + 1.2]).tolist() for p in OB[:12]]), open(f"{W[2][0]}/owner-trunks.json", "w")); T._twin(D, OB, rng, up); two = (f"{D}/clean.npz", f"{D}/twin-map.json"); logs = []; still = lambda L: [re.sub(r"\(\d+ s\)|^\d+ s\.$", "(s)", v) for v in L]; was = B.say  # noqa: E731
    for why in (None, dict(out=f"{D}/why.json", tapped=W[2]), dict(out=f"{D}/bad.json", tapped=(D, D, "-"))):
        logs.append([]); f = f"{D}/o{len(logs)}.json"; B.run(f, W[:2], two, None, "", logs[-1].append, why)
    a, b, c = (still(L) for L in logs); assert b[:len(a)] == a == c[:len(a)] and len(b) > len(a) + 20 and b[len(a) + 1].startswith("WHERE IS EACH KNOWN UPRIGHT LOST"), "the word is not what it is without why="
    assert len({open(f"{D}/o{i}.json", "rb").read() for i in (1, 2, 3)}) == 1, "the kept file is not what it is without why="
    assert max(map(len, logs[1])) < 890, "a line of the log is too long"; J, K = (json.load(open(f"{D}/{n}.json")) for n in ("why", "bad")); assert J["whole"] and J["twin"]["same"] and J["twin"]["known"] == 7 and J["tapped"]["known"] == 12 and not K["whole"] and K["twin"] == J["twin"], (J["whole"], K["whole"])
    text = " ".join(logs[1]) + json.dumps(J); assert not re.search(r"key-\d|-?\d+\.\d{6,}", " ".join(logs[1])) and "at\"" not in text and "tree" in J["tapped"]["names"], "the counts hold a photo or a place"
    main = [f"{D}/m.json", "--walk", *W[0], "--walk", *W[1], "--twin", *two]
    try:
        B.main(["run", *main, "--tapped", *W[2]]); raise AssertionError("--tapped without --why was taken")
    except SystemExit:
        pass
    return J, len(a), len(b), logs[1]


def selftest(show=False):
    t0 = time.time(); said = []
    for nm, want, given, ob, k, cure in losses():
        J, r, lines = wood(ob, **k); ends = [k for k, v in J["ended"].items() if v], [k for k, v in J["ended_as_given"].items() if v]; lo = J["left_out"]; assert ends[0] == ([want] if want else []) and lo[""][0] == (want is None) and (given is None or ends[1] == [given]), (nm, want, given, ends)
        if cure is not None:
            assert all(lo[c][0] for c in cure) and set(cure) | {"sides", "four"} >= {c for c, v in lo.items() if v[0]}, (nm, {c: v[0] for c, v in lo.items()})
        a = [J["squares"][k][0] for k in Y.KEYS[:Y.SQS]]; assert a == sorted(a, reverse=True), (nm, a); v, t = np.array(J.get("verdict", [])), J.get("tree_cells"); said.append(f"{nm}: {want or 'found'}")
        if "bark" in nm:
            assert t[0] > .95 * sum(t[:4]) and sum(t[:4]) > 1000, (v, t); L = Y.looked([x for x, _ in B.runs(r)], AT * FT, 0., None, 5.)[0]; assert np.mean([p["verdict"] == 0 for p in L]) > .8, "bark with no depth is not told as such at its own place"; assert J["bark"] == 1 and any("in 1 of 1 askings most have no depth" in x for x in lines), "bark with no depth is told as seen through"
        if nm == "a post":
            assert v[3] > .9 and counts_agree(r) > 100
            assert J["probe"]["found"] == J["probe"]["asked"] == 1 and any("1. SHOWN by the probe" in x and x.endswith("found.") for x in lines), "the probe at the same place is not told"
        if nm == "no trunk in the depth":
            assert J["bark"] == 0, "seen through is told as bark with no depth"
            assert v[1] > .9 and lo["stem"][3] >= .5 * lo["stem"][4], "leaving out what must stand there does not find the moved places too"
            assert any("SMEARED INTO" in x for x in lines)
        assert max(map(len, lines)) < 890, nm
    J, _, lines = wood([[1.2, 11.3, .2, 99]]); a = J["leeway"]; assert [k for k, v in J["ended"].items() if v] == ["stem"] and J["bark"] == 0 and a["12 known"][-1] == 0 and a["24 known"][-1] == a["24 known"][0] == 1 and a["24 moved"][-1] == 0 and a["24 moved"][0] >= 4, ("a walk laid 21 in beside the place is not told as such", a); said.append("21 in beside the place: stem, and found with 24 in of leeway")
    T.say("  each lost where it must be: " + "; ".join(said) + f" ({time.time() - t0:.0f} s)")
    with tempfile.TemporaryDirectory() as D:
        J, a, b, L = untouched(D)
    if show:
        for v in L[a:]:
            T.say(v)
    T.say(f"trunk_why: ok; the word's {a} lines and its file byte for byte as without it, {b - a} more told after ({time.time() - t0:.0f} s)")
