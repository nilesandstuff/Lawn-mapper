#!/usr/bin/env python3
"""The made-up yards of eave_why.py (docs/TWIN-TUNING.md 6.85 (14)) and its self-test: carried lines beside a lidar roof whose edge is known, walls whose reason for having no edge is known, walks a known height apart; and the whole run on files.
    python -I scan/tools/eave_why.py --selftest [loud]"""
import json
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_edges as EE  # noqa: E402
import eave_why as WY  # noqa: E402

FT, IN = EC.FT, EC.IN
FLAT = lambda q: np.zeros(len(q))  # noqa: E731


def line_of(a, b, n, feet):
    """A known line on this true edge, over these feet of it"""
    a, b = np.array(a, float) * FT, np.array(b, float) * FT; d = (b - a) / np.linalg.norm(b - a); x = dict(a=a, d=d, n=np.r_[np.array(n, float), 0.], feet=list(feet), name=1, past=4, hang=1., spells=1, slope=0., on=np.zeros(len(feet), bool)); x["P"] = EC.points(x, x["feet"]); return x


def wall_at(T, N, q0, along, top, low=0.):
    """A held wall as eaves.walls_of has them, a sample a foot, ft"""
    n = len(along); T, N = np.array(T, float), np.array(N, float); return dict(Q=(np.array(q0, float) + np.array(along)[:, None] * T) * FT, T=np.repeat(T[None], n, 0), N=np.repeat(N[None], n, 0), top=np.full(n, (low + top) * FT), low=np.full(n, low * FT), wall=np.zeros(n, int), word=np.ones(n, int), src=np.ones(n, int))


def both(*W):
    """Several walls in one"""
    return {k: np.concatenate([w[k] + (i if k == "wall" else 0) for i, w in enumerate(W)]) for k in W[0]}


def state(Gs, K=(), W=None, others=None, names=False, must=None):
    """What eave_carry.run holds when it hands itself over, made by its own steps on these photos and known lines"""
    V = EC.Eyes([p for G in Gs for p in G], np.repeat(range(len(Gs)), [len(G) for G in Gs])); R = [EC.Known(V, x["a"], x["d"], x["n"], x["feet"]).carry(w) for w, x in K]
    for (w, x), y in zip(K, R):
        y["z"] = EC.Known(V, x["a"], x["d"], x["n"], x["feet"])
    F, _ = EE.footing([(w, True, [x]) for w, x in K]); C, _ = EE.footing([(w, True, [dict(x, feet=y["f"], P=EC.points(x, y["f"]), on=np.zeros(len(y["f"]), bool))]) for (w, x), y in zip(K, R) if y["f"]]); c1 = EE.once(C, ~EC.same_edge(C, C["roof"], F, F["roof"])) if len(C["Q"]) else np.zeros(0, bool); Vs = [EC.Eyes(G, np.zeros(len(G))) for G in Gs]; walls, on = EC.walls_asked(W) if W is not None else ([], np.zeros(0, bool))
    FB = EC.by_names(Vs, walls, False, must)[0] if names else None; none = np.zeros(int(on.sum()), bool)
    return dict(K=list(K), R=R, V=V, W=W, FB=FB, C=C, c1=c1, beyond=[EE.most_of(np.repeat(np.arange(8), v)) for (w, x), y in zip(K, R) if y["f"] for v in EC.past_by(V, EC.points(x, y["f"]), x["d"], x["n"])], every=FLAT, lidar=None, others=list(K) if others is None else others, asked=on, o0=none, oA=none, oB=none, all_=list(enumerate(Gs)), Vs=Vs, walls=walls, must=must, first=False, ids=[str(1000000000001 + i) for i in range(len(Gs))])


# ---------------------------------------------------------------- 1. a lidar roof beside a true eave

def roof_grid(edge, eave, low=None):
    """A lidar roof on half-metre squares, 200 ft each way: y at or over edge(x) (ft; the eave runs along x and faces -y), rising inward from this height. low: (how far out past the edge, how high) a lower roof goes on before it"""
    x = np.arange(120) * .5 - 29.75; E, N = np.meshgrid(x / FT, x[::-1] / FT); e = edge(E); T = np.where((N >= e) & (N < 20) & (np.abs(E) < 25), (eave + .4 * (N - e)) * FT, np.nan); T = np.where(np.isnan(T) & (N >= e - low[0]) & (N < 20) & (np.abs(E) < 25), low[1] * FT, T) if low else T; return T, x[0], x[-1], .5, .5


def test_one(say):
    """One true eave 40 ft long, known over 8 ft of it, carried on by two walks' photos; the lidar has it in six ways"""
    Q, E = EE.house(-20, 0, 40, 28, 8.4, 1.5, 1., .45); Y = dict(Q=Q, E=E, T=np.zeros((0, 5))); a, b, _, n = E[0]; Gs = [row(Y, 40, -11, 14, n=40, x=(-24, 24)), row(Y, 41, -14, 12, n=40, x=(-24, 24))]; a, b = a / FT, b / FT; y0, z = a[1], a[2]; at = a[0]; K = [(0, line_of(a, b, n, range(4, 12)))]; S = state(Gs, K, wall_at((1, 0), (0, -1), (-20, 0), np.arange(40) + .5, 8.)); f = S["R"][0]["f"]; assert len(f) >= 15 and min(f) >= -1 and max(f) <= 43, ("the eave was not carried on", f)
    from_ = at + 12                               # (x, ft, where the known part ends)
    six = dict(there=(lambda x: y0 + 0 * x, "it runs with the lidar's edge"), parallel=(lambda x: y0 + 5 + 0 * x, "beside the lidar's edge from its start (another edge)"), bends=(lambda x: y0 + np.maximum(0, x - from_) * .3, "it leaves the lidar's edge little by little"), jogs=(lambda x: y0 + 6. * (x > from_ + 5), "it leaves the lidar's edge at a step"), late=(lambda x: y0 + 6. * (x > from_ + 20), "it runs with the lidar's edge"), lower=(lambda x: y0 + 0 * x, "it runs with the lidar's edge"), gone=(lambda x: y0 + 0 * x, "the lidar has no edge along it"))
    for name, (edge, word) in six.items():
        roof = roof_grid(edge, z, (12, 4.) if name == "lower" else None)
        if name == "gone":                       # (the lidar's roof ends where the known part does)
            roof[0][:, np.abs((np.arange(120) * .5 - 29.75) / FT) < 100] = np.where((np.arange(120) * .5 - 29.75)[None] / FT < from_, roof[0], np.nan)
        log = []; O = WY.question_1(S, roof, log.append); r = WY.answer_1(S, roof, O, log.append); s = "\n".join(log); assert "nan" not in s, s; o = O[0]; off = np.array(o["off"])[:, 0] / FT; assert o["word"] == word, (name, o["word"], off.round(1)); [say("    " + v) for v in log]
        if name == "late":                       # (a jog near its end: the part's word is by its middle, so the feet past the jog are told by number)
            assert 6 <= r["by_foot"][2] <= 12 and sum(r["by_foot"]) == r["feet"] and re.search(r"over 24 in off it, or with none by it, at ([6-9]|1[012]) ft", s), (r["by_foot"], s)
        if name == "parallel":
            assert abs(np.nanmedian(off) - 5) < 1. and r["end"] == 0, off
        if name == "bends":
            assert off[0] < 1.5 and off[-1] > 4, off
        if name == "lower":                      # (a lower roof goes on past the eave: the 59 in are where the looking stopped, and the edge is where the line is)
            assert r["end"] >= .9 * r["feet"] and round(r["told"][0]) == 59 and "SO THE 59 IS MADE BY THE MEASURE" in s and "ONE LONG STRETCH" in s and np.nanmedian(np.abs(off)) < 1.5 and re.search(r"OVER the roof that goes on past it on [1-9]", s), (r, off)
        if name == "there":
            assert r["end"] == 0 and "THE MEASURE MAKES NONE OF IT" in s and "a held building wall by" in s and re.search(r"1\.\d ft in under it", s), s
    # the same words whichever way the house lies to the lidar's squares, whose steps are half a metre
    g = np.random.default_rng(1)
    for name, edge, word, least in (("2 ft in all along", lambda u: 0 * u + 2, "it leaves", 0), ("5 ft in all along", lambda u: 0 * u + 5, "beside the lidar's edge from its start", 40), ("bending", lambda u: np.maximum(0, u - 8) * .3, "little by little", 36), ("a step", lambda u: 5. * (u > 12), "at a step", 36)):
        n_ = 0
        for _ in range(40):
            t = g.uniform(0, 2 * math.pi); c, q = math.cos(t), math.sin(t); m = np.arange(160) * .5 - 39.75; A, B = np.meshgrid(m, m[::-1]); u, v = (A * c + B * q) / FT, (B * c - A * q) / FT; T = np.where((v >= edge(u)) & (v < 30) & (np.abs(u) < 60), (9 + .4 * (v - edge(u))) * FT, np.nan); w = dict(a=np.array([0, 0, 9 * FT]), d=np.array([c, q, 0]), feet=range(8)); n3 = np.array([q, -c, 0.]); n_ += word in WY.arm_word(*(WY.across((T, m[0], m[-1], .5, .5), EC.points(w, f_), n3) for f_ in (range(8), range(8, 30))))
        assert n_ >= least if least else n_ == 0, (name, n_)
    # two walks' lines of one eave are one stretch, and each is seen by the other; the gable's rake that ends on it is a corner; nearest edge across
    K = [(0, line_of(a, b, n, range(4, 12))), (1, line_of(a + [0, -.3, 0], b + [0, -.3, 0], n, range(20, 28)))]; S = state(Gs, K); log = []; O = WY.question_1(S, roof_grid(six["there"][0], z), log.append); s = "\n".join(log); assert len({o["stretch"] for o in O}) == 1 and "another line by" in s, s
    x = K[0][1]; u = line_of(a + [10, 0, 0], a + [10, 8, 4], (1, 0), range(0, 8)); assert WY.past_corner(x, range(4, 30), [(u, range(0, 8))]) == 1 and WY.past_corner(x, range(11, 30), [(u, range(0, 8))]) == 0; q = WY.Rim(roof_grid(six["there"][0], z)).by(EC.points(u, [3]), u["d"]); assert q[0, 1] > 60, q
    return len(f)


# ---------------------------------------------------------------- 2. walls whose reason is known

def shot(Y, x, y, z, yaw, pit, g, i):
    """One photo of names alone, from here (ft), its middle so many degrees round from north and up"""
    a, p = math.radians(yaw), math.radians(pit); f = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)]); r = np.array([math.cos(a), -math.sin(a), 0]); R = np.stack([r, np.cross(f, r), f], 1); C = np.array([x, y, z]) * FT; L = EE.cast(Y, C, R)[1]; return dict(C=C + g.normal(0, .5 * IN, 3), R=R, lens=EE.LENS, w=EE.PW, h=EE.PH, L=L, S=np.zeros((0, 4)), t=float(i), name=f"k{i}", deep=False)


def row(Y, seed, y, pit, yaw=0., n=30, z=4.8, x=(-14, 14)):
    g = np.random.default_rng(seed); return [shot(Y, q, y, z, yaw + g.normal(0, 4), pit + g.normal(0, 1), g, i) for i, q in enumerate(np.linspace(*x, n))]


def test_two(say):
    """One wall 20 ft long that faces south, under an eave 9 ft up; what is done to it is known"""
    house = lambda e: dict(zip("QE", EE.house(-20, 0, 40, 28, e, 1.5, 1., .45)), T=np.zeros((0, 5))); Y, tall = house(8.4), house(26.); box = [(EE.quad((-20, -4, 0), (20, -4, 0), (20, -4, 13), (-20, -4, 13)), EE.P, 5)]; hedge = dict(Y, Q=Y["Q"] + box); W = wall_at((1, 0), (0, -1), (-10, 0), np.arange(20) + .5, 7.); up = lambda G, m: [dict(p, C=p["C"] + [0, 0, m * FT]) for p in G]  # noqa: E731
    two = [row(Y, 1, -10, 18), row(Y, 2, -8, 22)]; C = WY.CAUSES
    for name, Gs, must, want in (("nobody stood before it", [row(Y, 1, 45, 10, 180), row(Y, 2, 48, 10, 180)], None, 0), ("nobody turned to it", [row(Y, 1, -10, 10, 180), row(Y, 2, -8, 10, 180)], None, 1), ("nobody looked up at it", [row(Y, 1, -10, -40), row(Y, 2, -8, -42)], None, 2), ("the photo cut off", [row(Y, 1, -10, -17), row(Y, 2, -8, -10)], None, 3), ("behind a hedge", [row(hedge, 1, -12, 12), row(hedge, 2, -14, 12)], None, 4),
                                 ("a wall that goes on up", [row(tall, 1, -30, 22), row(tall, 2, -28, 22)], None, 5), ("from far off", [row(Y, 1, -45, 8), row(Y, 2, -40, 8)], None, 7), ("one walk", two[:1], None, 9), ("one walk of two, asked by name", two[:1] + [row(Y, 2, -8, -42)], 1, 2), ("three photos", [row(Y, 1, -10, 18, n=3)], None, 0), ("two walks at other heights", [two[0], up(two[1], 2.5)], None, 14), ("two walks", two, None, 15)):
        S = state(Gs, W=W, must=must); log = []; r = WY.question_2(S, None, log.append); WY.answer_2(r, log.append); by = r["why"]; assert r["held"] == 20 and by.get(C[want], 0) >= 15, (name, by, log); say(f"    {name}: {by}")
        assert re.search(rf"{('1 to 4', '5 to 7', '8', '9 to 16')[(want > 3) + (want > 6) + (want > 7)]}\) (1[5-9]|20)\b" if want < 8 else r"AT (1[5-9]|20) FT THERE WERE FOUR GOOD LOOKS", log[-1]) and "IS THE MOST OF IT" in log[-2], log[-2:]
        if want == 0 and len(Gs) == 2:
            assert "OTHER side" in "\n".join(log) and "at 0 of them" not in "\n".join(log), log
        if want == 4:
            assert "named there: plant or tree" in "\n".join(log), log
    # most photos cut off, and a hedge before three of the six left: the first step is the hedge's, and what most of them have is said beside it
    S = state([row(Y, 1, -9, -14, n=40) + row(Y, 3, -9, 20, n=3, x=(-3, 3)) + row(hedge, 4, -12, 12, n=3, x=(-3, 3))], W=wall_at((1, 0), (0, -1), (-2, 0), np.arange(4) + .5, 7.)); log = []; r = WY.question_2(S, None, log.append); assert r["why"] == {C[4]: 4} and "WITHOUT THE ORDER" in "\n".join(log) and re.search(r"in their picture have there: cut off [34]", "\n".join(log)), log
    # a bough across the wall under its held top: a name that ends there is no roof's edge, and it is said
    S = state([row(dict(Y, Q=Y["Q"] + [(EE.quad((-20, -1, 7.2), (20, -1, 7.2), (20, -1, 13), (-20, -1, 13)), EE.P, 5)]), i, -7, 20) for i in (1, 2)], W=wall_at((1, 0), (0, -1), (-10, 0), np.arange(20) + .5, 9.)); log = []; WY.question_2(S, None, log.append); v = re.findall(r"plant or tree \d+%.*?in (\d+)% of those looks it ends over a foot UNDER", "\n".join(log)); assert v and max(map(int, v)) > 80, log
    # and by what the walks' lines say, foot by foot
    ones = lambda *v: WY.first_stop(np.full(8, 7), np.ones(8), np.repeat([0, 1], 4), np.ones(8, bool), np.array([[2. * i, 0, 0] for i in range(8)]), True, list(v), None, 8 * IN)[0]; assert [ones(), ones((0, .3, 3., 4)), ones((0, .3, 3., 6)), ones((0, .3, 3., 6), (1, .3, 3.5, 6)), ones((0, .3, 3., 6), (1, .3, 3.1, 6))] == [11, 12, 13, 14, 15]  # noqa: E731
    # the same wall held twice, and one inside another outline
    back = wall_at((1, 0), (0, 1), (-10, .8), np.arange(20) + .5, 7.); far = wall_at((1, 0), (0, -1), (-10, 12), np.arange(12) + .5, 7.); S = state(two, W=both(W, back, far)); log = []; r = WY.question_2(S, lambda q: (np.abs(q[:, 0]) < 20 * FT) & (q[:, 1] > .5 * FT) & (q[:, 1] < 28 * FT), log.append); assert r["held"] == 52 and r["twice"] == 20 and r["inside"] == 12 and r["own"] == 20, (r["held"], r["twice"], r["inside"], r["own"])
    # with its edges found by names, none of it is lost (the very feet the run counts)
    S = state(two, W=W, names=True); k = S["FB"]["once"]; assert k.sum() >= 14, k.sum(); S["oB"] = np.ones(20, bool); r = WY.question_2(S, None, log.append); assert r["edge"] == 20 and not r["why"]


# ---------------------------------------------------------------- 3. walks a known height apart

def test_three(say):
    E = [((-20, 0, 9), (20, 0, 9), (0, -1)), ((-20, 28, 9), (20, 28, 9), (0, 1)), ((-20, 0, 9), (-20, 28, 9), (-1, 0)), ((20, 0, 9), (20, 28, 9), (1, 0)), ((-20, 0, 17), (20, 0, 17), (0, -1)), ((-20, 28, 17), (20, 28, 17), (0, 1))]; g = np.random.default_rng(4)
    for name, off, rough, want in (("8 in apart", 8., .7, "WALKS OUT OF PLACE IN HEIGHT"), ("scatter", 0., 8., "SCATTER, not a walk's height")):
        K = []
        for w in (0, 1):
            for j, (a, b, n) in enumerate(E):
                h = [0, 0, (off * w + (g.normal(0, rough) if name != "scatter" else rough * (1 if (j + w) % 2 else -1) / 2)) / 12]; K.append((w, line_of(np.array(a) + h, np.array(b) + h, n, range(6, 14))))
        S = dict(K=K, R=[dict(f=[], ends=["end"] * 2, gaps=[]) for _ in K], others=K, ids=["1", "2"]); log = []; r = WY.question_3(S, log.append); WY.answer_3(r, log.append); [say("    " + v) for v in log]; s = "\n".join(log); m = float(re.search(r"walk 2 over walk 1: middle ([+-][\d.]+) in", s).group(1)); assert r["word"] == want and abs(m - off) < 1.5 and r["feet"] == 48 and "of 6 pairs of lines on 6 edge(s)" in s, (name, r, m)      # (each pair and each foot once, though either walk could ask it)
    # one eave alone, 8 in apart, each walk with two pieces of it: a gutter and a soffit would look the same, so it is no walk's height; and a rake that ends by an eave is a corner
    a, b, n = E[0]; up = lambda h, f: line_of(np.array(a) + [0, 0, h / 12], np.array(b) + [0, 0, h / 12], n, f); K = [(0, up(0, range(4, 12))), (0, up(0, range(20, 28))), (1, up(8, range(2, 14))), (1, up(8, range(18, 30)))]; non = lambda K: dict(S, K=K, others=K, R=[dict(f=[], ends=["end"] * 2, gaps=[]) for _ in K]); assert WY.question_3(non(K), log.append)["word"].startswith("NOT TOLD: only 0 ft"), log[-3:]  # noqa: E731
    log = []; assert WY.question_3(non([(0, up(0, range(30, 40))), (1, line_of((20, 0, 9), (20, 14, 15), (1, 0), range(10)))]), log.append) == {} and "ACROSS" in "".join(log), log
    assert WY.question_3(dict(S, others=[]), log.append) == {}


# ---------------------------------------------------------------- the whole run

class _Found(Exception):
    pass


def on_files(d, say):
    """The folder eave_edges.py's own test makes: eave_carry.py run on it and kept; then this, with the same words"""
    kept, was = [], EE.main

    def catch(a, _):
        kept.append(a); raise _Found
    EE.main = catch
    try:
        EE.on_files(d, lambda s: None)
    except _Found:
        pass
    finally:
        EE.main = was
    a = kept[0]; import eaves as EV; EV.STANDS.clear(); k = f"{d}/eave-carry-k1.json"; EC.main([a[0], k, *a[2:]], lambda s: None); EV.STANDS.clear(); log = []; o = f"{d}/why.json"  # noqa: E702
    WY.main([a[0], o, *a[2:], "--kept", k], lambda s: (log.append(s), say("    " + s))); s = "\n".join(log); J = json.load(open(o)); assert "THE SAME SEARCH" in s and J["same"] and J["word"] == "TOLD" and not os.path.exists(o + ".carry") and all(v in s for v in ("QUESTION 1", "QUESTION 2", "QUESTION 3", "IN SHORT", "THE MEASURE ITSELF")) and J["carried"] and J["walls"]["held"] > 5, s
    assert all(len(v) < 890 for v in log) and not re.search(r"key-|\d\.\d{4}|raw-", s), "a line of the log too long, or with what it may not hold"; assert not any(v.endswith(" ...") or "nan" in v for v in log), "a line cut short, or a number that is none"; say(f"    the longest line of the log: {max(map(len, log))}")
    q = json.load(open(k)); q["edges"][0]["ends"][0][0] += .001; json.dump(q, open(f"{d}/near.json", "w")); assert WY.same_as(f"{d}/near.json", k, log.append) and "within an inch" in log[-1]; q["edges"] = q["edges"][1:]; json.dump(q, open(f"{d}/other.json", "w")); log = []; assert WY.same_as(f"{d}/other.json", k, log.append) is False and "NOT THE SAME" in log[0] and WY.same_as(None, k, log.append) is None
    # no names and no depth: that search is VOID, and so is this
    i = [j for j, v in enumerate(a) if v == "--walk"]; e = list(a); e[1] = o
    for w in i:
        e[w + 3] = "-"; [os.remove(f) for f in __import__("glob").glob(f"{a[w + 1]}/*.yk")]
    EV.STANDS.clear(); log = []; WY.main(e, log.append); EV.STANDS.clear(); assert json.load(open(o))["word"] == "VOID" and "VOID" in "".join(log) and not os.path.exists(o + ".carry"), log


def selftest(which="", say=EE.say):
    import tempfile
    t0 = time.time(); at = lambda: f"({time.time() - t0:.0f} s)"; loud = say if which == "loud" else lambda s: None  # noqa: E731
    n = test_one(loud); say(f"  a true eave carried {n} ft, the lidar's edge under it, 5 ft in, bending away, jogging, jogging near its end, over a lower roof that goes on, and ending: each told {at()}"); test_two(loud); say(f"  a wall nobody stood before, turned to or looked up at, cut off, behind a hedge, going on up, seen from far, by one walk, by two that disagree, held twice, inside another, most photos cut off, a bough across it: each told {at()}"); test_three(loud); say(f"  two walks 8 in apart in height, and two that only scatter: told apart {at()}")
    with tempfile.TemporaryDirectory(prefix="why-") as d:
        on_files(d, loud)
    say(f"eave_why: ok {at()}")
