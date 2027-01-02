#!/usr/bin/env python3
"""
THE MADE-UP TWIN AND FACES OF wall_faces_judge.py (docs/TWIN-TUNING.md 6.127 (8)): they prove the code, no number of a lot.
  selftest()     twelve walls with a building's inside behind them, a free wall with open air on both sides, a hedge, a trunk, a wall whose place may not judge, and ground nobody looked over; faces put so far off, turned and leaning so much, or where no wall is: every number must come back as it was put, and each line of
                 the table of (4) must come out by the faces made for it. The same twin, leaning, with the map's heights from another zero, must say the same. The bench's eye, by its own code. What may not be read is refused before anything is counted.
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import wall_faces_judge as J  # noqa: E402
import wall_looks as WL  # noqa: E402
import wall_looks_yard as WY  # noqa: E402

FT, IN = .3048, .0254
LOT = ((-4., 52.), (-4., 32.))      # m: the yard's ground, and what the air was asked of
N, LONG = 12, 13.
FREE = (70., 62., 14.)      # ft: where the free wall starts, and how long it runs east
HEDGE = (10., 62., 14.); TRUNK = (110., 62.); UNSEEN = (20., 86.); UNJUDGED = (125., 60., 14.)
GLASS, SHRUBS, DEEP = range(7, N), range(3), 4.      # of the second yard: walls with a sheet of the twin's own 14 in behind them, and walls with shrubs from them to so many ft out


def twin(d, lean=0., up=0., second=False):
    """-> clean, tie, the two airs. second: with the sheets behind glass, which may not judge, and the shrubs against the house, whose ground nobody saw. Heights of the tie `up` m over the 3D file's; the twin `lean` degrees off upright"""
    import held_twin as HT
    import tune_clean as TC
    M = HT.frame(20, 1., (3., -5.)); a = np.radians(lean); x = np.array([[0, -.64, 0], [.64, 0, -.77], [0, .77, 0]]); M[:3, :3] = M[:3, :3] @ (np.eye(3) + np.sin(a) * x + (1 - np.cos(a)) * x @ x); ft = lambda *v: np.array(v) * FT  # noqa: E731
    walls = [((a, b), n, 9 * FT, False, True) for a, b, n in WY.walls(N, LONG)] + [((ft(*FREE[:2]), ft(FREE[0] + FREE[2], FREE[1])), np.array([0, -1.]), 8 * FT, False, True), ((ft(*UNJUDGED[:2]), ft(UNJUDGED[0] + UNJUDGED[2], UNJUDGED[1])), np.array([0, -1.]), 8 * FT, False, False)]
    n_ = len(walls); W_ = WY.walls(N, LONG); walls += [((a - n * 14 * IN, b - n * 14 * IN), n, 9 * FT, False, False) for a, b, n in (W_[i] for i in GLASS)] if second else []
    shrub = lambda P: np.any([(np.abs((P[:, :2] - (a + b) / 2) @ ((b - a) / np.linalg.norm(b - a))) < (LONG / 2 + .3) * FT) & ((P[:, :2] - a) @ n > 0) & ((P[:, :2] - a) @ n < DEEP * FT) for a, b, n in (W_[i] for i in SHRUBS)], 0) if second else np.zeros(len(P), bool)  # noqa: E731
    c, on = HT.made_twin(d, walls, M); z = dict(np.load(c)); z["f_mark"][n_:] = TC.INHOLE; SQ = TC.SQ; B = np.linalg.inv(M); g = np.stack(np.meshgrid(np.arange(-260, 260), np.arange(-260, 260)), -1).reshape(-1, 2); q = (g + .5) * SQ; y = -(M[2, 0] * q[:, 0] + M[2, 2] * q[:, 1] + M[2, 3]) / M[2, 1]; P = np.c_[q[:, 0], y, q[:, 1]] @ M[:3, :3].T + M[:3, 3]
    inside = lambda P: np.any([(np.abs((P[:, :2] - (a + b) / 2) @ ((b - a) / np.linalg.norm(b - a))) < (LONG / 2 + .5) * FT) & ((P[:, :2] - a) @ n < .02) & ((P[:, :2] - a) @ n > -8 * FT) for a, b, n in WY.walls(N, LONG)], 0)  # noqa: E731
    dark = lambda P: inside(P) | (P[:, 1] > 80 * FT) | (P[:, 0] > 118 * FT) & (P[:, 1] > 55 * FT)  # noqa: E731
    k = (P[:, 0] > LOT[0][0]) & (P[:, 0] < LOT[0][1]) & (P[:, 1] > LOT[1][0]) & (P[:, 1] < LOT[1][1]) & ~dark(P) & ~shrub(P); g, y = g[k], y[k]; n = len(g); o = np.zeros(n); T = B[:3, :3] @ np.array([0, 0, 1.]); T = T / np.linalg.norm(T); foot = B[:3, :3] @ [TRUNK[0] * FT, TRUNK[1] * FT, 0] + B[:3, 3]
    z.update(g_ix=g[:, 0], g_iz=g[:, 1], g_y=y, g_gx=o - M[2, 0] / M[2, 1], g_gz=o - M[2, 2] / M[2, 1], g_lo=o, g_hi=o, g_step=o > 1, g_kind=np.full(n, TC.GROUND, "u1"), g_prov=np.full(n, 3, "u1"), g_e_rand=o, g_e_shared=o, g_judges=np.full(n, TC.BIT["ground_height"], np.uint32), g_fold=np.zeros(n, "u1"),
             t_foot=foot[None], t_dir=T[None], t_r=np.array([.2]), t_h0=np.zeros(1), t_h1=np.full(1, 6.), t_prov=np.full(1, 3, "u1"), t_passes=np.full(1, 3), t_judges=np.zeros(1, np.uint32), t_fold=np.zeros(1, "u1")); np.savez(c, **z)
    box = np.array([[x, y, h] for x in LOT[0] for y in LOT[1] for h in (-.3, 2.9)]) @ B[:3, :3].T + B[:3, 3]; org = np.floor(box.min(0)); dims = tuple(np.ceil((box.max(0) - org) / .1).astype(int)); through, hit = np.zeros(dims, "u1"), np.zeros(dims, "u1")
    for i in range(dims[0]):
        P = (org + (np.stack(np.meshgrid([i], np.arange(dims[1]), np.arange(dims[2]), indexing="ij"), -1).reshape(-1, 3) + .5) * .1) @ M[:3, :3].T + M[:3, 3]; e, n_, h = P.T; lot = (e > LOT[0][0]) & (e < LOT[0][1]) & (n_ > LOT[1][0]) & (n_ < LOT[1][1]) & (h < 2.9) & ~dark(P); E, Q = e / FT, n_ / FT
        solid = (h < .1) | np.any([(np.abs((P[:, :2] - a) @ n) < .1) & (np.abs((P[:, :2] - (a + b) / 2) @ ((b - a) / np.linalg.norm(b - a))) < (LONG / 2 + .2) * FT) for a, b, n in WY.walls(N, LONG)], 0) | (np.abs(Q - FREE[1]) < .35) & (E > FREE[0]) & (E < FREE[0] + FREE[2]) | (np.abs(Q - HEDGE[1]) < 1) & (E > HEDGE[0]) & (E < HEDGE[0] + HEDGE[2]) | (np.hypot(E - TRUNK[0], Q - TRUNK[1]) < .9) | shrub(P)
        through[i].flat[:] = np.where(lot & ~solid, 9, 0); hit[i].flat[:] = np.where(solid & ~(dark(P) & (h > .1)), 5, 0)
    air = []
    for nm, k in (("locked", 1), ("second", 0)):
        f = f"{d}/c-air-{nm}.npz"; t, h = (v if k else v[:2, :2, :2] * 0 for v in (through, hit)); np.savez_compressed(f, through=t, hit=h, unsaid=t * 0, origin=org if k else org - 500, cell=np.float64(.1), said=np.array(json.dumps(dict(need=2, met=True, false_empty_flat_pct=.1, frames_told=9)))); air.append(f)
    j = json.load(open(on)); j["M"][11] += up; json.dump(j, open(on, "w")); return c, on, air


def face(a, t, L, off=0., turn=0., lean=0., plate=None, alone=0):
    """A face from a place (ft), along t, L ft long, `off` in to its right, turned (degrees) and leaning (in an in up) to its right about its middle"""
    t = np.array(t, float); r = np.array([t[1], -t[0]]); p = (np.array(a, float) + t * L / 2) * 12 + r * off; g = np.radians(turn); u = t * np.cos(g) + r * np.sin(g); return dict(p=p.round(1).tolist(), t=u.round(5).tolist(), a=-L * 6, b=L * 6, **{"from": -L * 6}, lean=lean, plate=plate or "1" * L, alone=alone)


def on_walls(which, off=3., L=12, **k):
    """Faces on walls of the yard, each `off` in out of it"""
    W = WY.walls(N, LONG); return [face(W[i][0] / FT, (W[i][1] - W[i][0]) / np.linalg.norm(W[i][1] - W[i][0]), L, off[i] if isinstance(off, (list, tuple)) else off, **k) for i in which]


def dots(path, faces, ids, good=False, seed=1):
    """The 3D file of a yard whose walls are seen so and so, with dots on each face: some that others bear out near it, and a haze that nobody does. good: the dots lie on the walls as they are, and the faces can add nothing"""
    r = np.random.default_rng(seed); P, kind, used, share = [], [], [], []

    def add(X, k, u, s):
        P.append(X); kind.append(np.full(len(X), k)); used.append(np.full(len(X), u)); share.append(np.broadcast_to(s, len(X)).astype(float))
    for f in faces:
        t = np.array(f["t"]); R = np.array([t[1], -t[0]]); L = (f["b"] - f["a"]) / 12
        for n, sd, s in ((int(L * 9 * (30 if good else 9)), .8 if good else 4., .9), (int(L * 9 * (0 if good else 14)), 13., .2), (int(L * 9 * (0 if good else 8)), 9., np.nan)):
            u, z = r.uniform(f["a"], f["b"], n), r.uniform(4, 106, n); d = np.clip(r.normal(0, sd, n), -34, 34) + f["lean"] * (z - 48); add(np.c_[np.array(f["p"]) + t * u[:, None] + R * d[:, None], z] * IN, 8, 2, s)
    x = np.stack(np.meshgrid(np.arange(-2, 50, .25), np.arange(-2, 30, .25)), -1).reshape(-1, 2); add(np.c_[x, r.normal(0, .01, len(x))], 1, 1, .9); P, kind, used, share = (np.concatenate(v) for v in (P, kind, used, share)); w = np.sort(r.integers(0, len(ids), len(P))); WY.write_dots(path, P, kind, used, share, [(a, int((w == i).sum())) for i, a in enumerate(ids)])


def kept(d, six, five, more=None, a=(True, True), level=(.5, .5, .5), ids=None, good=False):
    """What step 0 would have kept of these faces, and the three maps they are of"""
    os.makedirs(f"{d}/faces", exist_ok=True); maps, told = {}, {}; ids = ids or (WL.SIX, WL.SIX[1:], WL.SIX[1:])
    for m, F, l, w in zip(("m6", "m5", "m0"), (six, five, more if more is not None else five), level, ids):
        F = F if l is not None else []; json.dump(dict(v=1, level=l, faces=F), open(f"{d}/faces/{m}-faces.json", "w")); told[m] = dict(level=l, feet=sum(f["plate"].count("1") for f in F), faces=len(F), alone=0); maps[m] = f"{d}/{m}.bin"; dots(maps[m], F, w, good)
    json.dump(dict(maps=told), open(f"{d}/faces/told.json", "w")); json.dump(dict(bar=10, six=dict(ft=150, holds=a[0], map="m6"), five=dict(ft=150, holds=a[1], map="m5")), open(f"{d}/best.json", "w")); return d, maps


def same_eye(log):
    """The eye against the bench's own lines (faces2/fin/eye.mjs, copied here as they were), on rows made by lot"""
    JS = """const fs=require('fs');function eye(rows, away) {
  const px = 900.7 / away, size = (rel) => Math.min(28, Math.max(2, Math.round(8 * rel / (away * .3048)))), by = new Map(); for (const r of rows) (by.get(r[0]) || by.set(r[0], []).get(r[0])).push(r); let on = 0, all = 0;
  for (const v of by.values()) { v.sort((a, b) => b[1] - a[1]); let left = 1; for (const [, d, rel, k, plate] of v) { const c = plate ? 2 / 3 : Math.min(1, (size(rel) / px) ** 2), e = left * c * k; all += e; if (Math.abs(d) <= 6) on += e; left *= 1 - c; } }
  return on / Math.max(1e-9, all);
} const R=JSON.parse(fs.readFileSync(process.argv[1]));console.log(JSON.stringify([eye(R,25),eye(R,60)]))"""
    r = np.random.default_rng(4); n = 4000; i = r.integers(0, 3, n); R = np.c_[r.integers(0, 150, n), r.normal(0, 9, n).round(1), np.array([1, 1.9, 3])[i], np.array([.28, .62, 1])[i], r.random(n) < .05]
    with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
        json.dump(R.tolist(), f); f.flush(); got = json.loads(subprocess.run(["node", "-e", JS, f.name], capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL).stdout)
    assert np.allclose(got, [J.eye(R, 25), J.eye(R, 60)], atol=1e-12); assert J.eye(R[:0], 25) == 0; bad = R.copy(); bad[7, 2:4] = np.nan
    try:
        J.eye(bad, 25); raise AssertionError("a dot without a size gave a share")
    except SystemExit:
        pass      # (run wj1: such dots made the shares of two maps some 10^11, and the bar 'held')
    log(f"  the eye is the bench's own, line for line: {100 * got[0]:.1f} and {100 * got[1]:.1f} by both on rows made by lot")


def table():
    """The word by every pattern of the bars there is, against the table read out line by line"""
    A = lambda a, b: dict(six=dict(holds=a), five=dict(holds=b)); B = lambda *l: dict(maps={str(i): dict(level=v) for i, v in enumerate(l)}); n = 0  # noqa: E731
    for i in range(3 ** 6):
        v = {b: (True, False, None)[i // 3 ** k % 3] for k, b in enumerate(J.F)}; no = {b for b in J.F if not v[b]}; want = "F4" if "F4" in no else "F3" if "F3" in no else "F25" if no & {"F2", "F5"} else "F16" if no else "ALL"; assert J.word_of(A(True, True), B(.5, .5, .5), v, v) == want; n += 1
        for b in J.F:
            o = dict(v, **{b: not v[b]}); assert J.word_of(A(True, True), B(.5, .5, .5), v, o) == ("F4" if not (v["F4"] and o["F4"]) else "TURNS"), (v, o)
        assert J.word_of(A(True, False), B(None, .5, .5), v, v) == "FLAT" and J.word_of(A(True, True), B(.5, .5, None), v, v) == "CHANCE"
    assert set(J.TABLE) == {"FLAT", "CHANCE", "F4", "TURNS", "F3", "F25", "F16", "ALL"}; return n


def selftest(say=None):
    out = sys.stdout; say = say or (lambda v: print(v, file=out, flush=True)); t0 = time.time(); log = []; line = log.append; same_eye(say); n = table(); say(f"  the word by each of {n} patterns of the bars, alike by both sets of walks and then with each bar turned over by one: the table's first line that fits")
    EAST, ALL = (1, 0), range(N)
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as quiet:
        c, on, air = twin(f"{d}/t"); s = J.Twin(c, on, air, line); k = s.R["judged"]; free = s.R["f"] == N; assert s.ft == N * 13 + 14, s.ft; assert s.R["none"][free].all() and not s.R["none"][s.R["f"] < N].any(), "the free wall is no building, and the others are"; ft = s.ft
        many = on_walls(ALL, [2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5, 8]); hedge, fence, sky = (face((x, y), EAST, 12) for x, y in ((HEDGE[0] + 1, HEDGE[1] - 1), (FREE[0] + 1, FREE[1] - .2), (42, 62))); dark = [face((UNSEEN[0] + 30 * i, UNSEEN[1]), EAST, 24) for i in range(3)] + [face((UNSEEN[0] + 30 * i, UNSEEN[1] + 8), EAST, 24) for i in range(3)]
        split = lambda i, by=8: [face(WY.walls(N, LONG)[i][0] / FT + (WY.walls(N, LONG)[i][1] - WY.walls(N, LONG)[i][0]) / FT / LONG * 6 * q, (WY.walls(N, LONG)[i][1] - WY.walls(N, LONG)[i][0]) / FT / LONG, 6, by / 2 * (1 - 2 * q), plate="111110" if not q else "011111") for q in (0, 1)]  # noqa: E731
        def run(six, five=None, want=None, T=s, **k):
            with tempfile.TemporaryDirectory() as o:
                f, maps = kept(o, six, five if five is not None else six, **k); w, got, H = J.read(None, None, None, f, f"{o}/p.json", maps, line, T); P = json.load(open(f"{o}/p.json"))
            assert want is None or w["both"] == want, (w, want, H["m6"], H["m5"], log[-20:]); return w, got, H, P
        # EVERY LINE OF THE TABLE, in its order
        w, g, H, P = run(many, want="ALL"); q = g["m6"]; off = np.repeat([2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5, 8], 12); assert q["ft"] == q["drawn"] == 144 and q["walls"] == 12 and abs(q["reach"] - 144 / ft) < 1e-9 and np.allclose(q["off"], np.percentile(off, (50, 80, 95)), atol=.1) and q["false"] == 0 and q["judged"] == 1 and w["bench"] == w["words"] == "ALL", q
        run(many, want="FLAT", a=(True, False)); run(many, want="CHANCE", level=(.5, .5, None))
        w, g, *_ = run(on_walls(range(8)) + dark, want="F4"); assert abs(g["m6"]["judged"] - 96 / 240) < 1e-9 and g["m6"]["false"] == 0
        w, g, H, _ = run(many, on_walls(range(4)), want="TURNS"); assert H["m5"]["both"]["F1"] is False and all(v is True for b, v in H["m5"]["both"].items() if b not in ("F1",)), H["m5"]
        w, g, _, P = run(many + [hedge, fence, sky], want="F3"); q = g["m6"]; assert q["false"] == 36 and [q["sorts"][z] for z in (J.THING, J.BUILT, J.AIR)] == [12, 12, 12] and sorted(q["stretches"]) == [(12, 12, z) for z in sorted((J.THING, J.BUILT, J.AIR))] and abs(q["share"]["words"] - .2) < 1e-9, q; assert sum(v["what"] == "false" for v in P["maps"]["m6"]["where"]) == 3
        run(on_walls(ALL, 7.), want="F25"); w, *_ = run(on_walls(range(2, N)) + split(0) + split(1), want="F25"); assert w["bench"] == "F25"
        run(on_walls(range(4)), want="F16"); w, g, H, _ = run(on_walls(ALL, .5), want="F16", good=True); assert H["m6"]["both"] == dict(F1=True, F2=True, F3=True, F4=True, F5=True, F6=False), H["m6"]
        say("  a made-up twin and faces of known answer for each of the table's eight lines, the kept faces laid on their own file: every line says its own word; 144 of 144 ft found, off as they were put within .1 in; a hedge, a free wall and bare air each told by its sort; faces over ground nobody saw are not judged, and not called false")
        # WHERE THE BENCH AND THE WORDS PART: one joint on eight walls (the bench took them for ten); a face that runs on past its wall's end; a face that leans where its wall does not
        w, g, H, _ = run(on_walls(range(1, 8)) + split(0), want="F25"); q = g["m6"]; assert q["steps"] == 1 and q["walls"] == 8 and H["m6"]["bench"]["F5"] and not H["m6"]["words"]["F5"] and w["bench"] == "ALL" and w["words"] == "F25", (w, q["steps"], q["walls"]); assert any("THE TWO COUNTS DO NOT SAY THE SAME" in v and "the bench's alone A TRIAL PAGE" in v for v in log)
        long = lambda off=3.: [face(a / FT, (b - a) / FT / LONG, 15, off) for a, b, _ in WY.walls(N, LONG)]  # noqa: E731
        _, g, *_ = run(long()); q = g["m6"]; assert q["drawn"] == 180 and q["ft"] == 156 and q["sorts"][J.WALL] >= 156 and q["sorts"][J.PLANT] == q["sorts"][J.BUILT] == q["sorts"][J.UNSURE] == 0 and q["sorts"][J.TURNED] > 0 and q["share"]["bench"] > q["share"]["words"] > 0, q
        _, g, *_ = run(on_walls(ALL, 3., lean=.1)); e = g["m6"]; assert np.allclose(e["off"][:2], 3, atol=.15) and all(abs(abs(v[4]) - 9.6) < .2 and abs(v[3]) < .1 for v in e["each"]), e["each"]; assert e["eye"]["words"]["here"][0][3] < e["eye"]["bench"]["here"][0][3]
        _, g, *_ = run(on_walls(ALL, 3., turn=4.)); e = g["m6"]; assert all(abs(abs(v[3]) - 4) < .1 and abs(v[4]) < .2 for v in e["each"]) and e["ft"] == 144, e["each"]
        # A CHAIN OF THREE FACES: the middle one steps at both ends, and there are two joints, not one and a half; four such faces in one chain would be three, and twenty walls found would not carry them
        a, b, _ = WY.walls(N, LONG)[0]; u = (b - a) / FT / LONG; chain = [face(a / FT + u * 4.33 * i, u, 4, o, plate=("0" if i else "1") + "11" + ("0" if i < 2 else "1")) for i, o in enumerate((4., -4., 4.))]; _, g, H, _ = run(on_walls(range(1, N)) + chain); q = g["m6"]; assert (q["stepped"], q["steps"], q["joints"]) == (3, 1.5, 2), q
        w20 = dict(q, steps=2., joints=3, ways={k: dict(v, walls=20) for k, v in q["ways"].items()}); h = J.holds(w20); assert h["bench"]["F5"] and not h["words"]["F5"] and not h["both"]["F5"] and J.holds(dict(w20, joints=2))["both"]["F5"]
        # A FALSE STRETCH is as long as it stands on the ground: in two faces end to end, with every other foot open, with feet left out; two that are 6 ft apart, and one of 10 ft, are none
        at = lambda u, L, **k: face((HEDGE[0] + u, HEDGE[1] - 1), EAST, L, **k)  # noqa: E731
        for F, want in (([at(1, 6), at(7, 6)], [(12, 12)]), ([at(7, 6), face((HEDGE[0] + 7, HEDGE[1] - 1), (-1, 0), 6)], [(12, 12)]), ([at(1, 12, plate="10" * 6)], [(11, 6)]), ([at(.5, 13, plate="1110011100111")], [(13, 9)]), ([at(0, 10)], []), ([at(0, 4), at(10, 4)], [])):
            _, g, _, P = run(many + F); q = g["m6"]; assert [v[:2] for v in q["stretches"]] == want and sum(v["what"] == "false" for v in P["maps"]["m6"]["where"]) == len(want), (q["stretches"], want)
        say("  three faces in a chain: two joints by the words, one and a half as the bench counted; a false stretch is told by its length on the ground, in two faces, with open feet and with feet left out")
        # THE SECOND YARD: five walls of glass with a sheet of the twin's own behind them, which may not judge, and shrubs from three walls to 4 ft out
        c, on, air = twin(f"{d}/s", second=True); t = J.Twin(c, on, air, line); assert t.ft == ft; F = on_walls(ALL, [3] * 7 + [-14] * 5)
        for T in (s, t):      # (the faces stand where the glass let the walk through)
            w, g, H, _ = run(F, want="F25", T=T); q = g["m6"]; assert q["ft"] == 144 and np.allclose(q["off"], (3, 14, 14), atol=.1) and H["m6"]["words"]["F2"] is False, (q, H["m6"])
        assert q["other"] == 60 and q["ways"]["bench"]["ft"] == 84 and H["m6"]["bench"]["F2"] and w["bench"] == "ALL" and any("60 ft of plate have a wall of the twin's that may not judge nearer" in v for v in log), (q, w)
        w, g, H, _ = run(on_walls(ALL) + on_walls(SHRUBS, 3.7 * 12), want="F3", T=t); q = g["m6"]; assert q["sorts"][J.THING] == 36 and abs(q["share"]["words"] - .2) < 1e-9 and abs(q["share"]["bench"] - .2) < 1e-9 and [v[:2] for v in q["stretches"]] == [(12, 12)] * 3, q
        say("  faces 14 in behind glass where the twin has a sheet of its own there: held to the judged wall all the same, DRAWN IN THE WRONG PLACE, and told that by the nearest of all it would have passed; faces on shrubs that stand 4 ft deep against a house: no wall there")
        # a trunk, a wall whose place may not judge, and no face at all
        T_ = face((TRUNK[0] - 6, TRUNK[1] - .4), EAST, 12); U = face((UNJUDGED[0] + 1, UNJUDGED[1] - .3), EAST, 12); _, g, *_ = run(many + [T_, U]); v = g["m6"]["sorts"]; assert 2 <= v[J.PLANT] <= 5 and v[J.PLANT] + v[J.AIR] + v[J.THING] + v[J.CANNOT] == 12 and v[J.UNSURE] == 12, v
        w, g, H, _ = run([], want="F4"); assert all(v is None for v in H["m6"]["both"].values()), H["m6"]
        say("  one joint that steps, on eight walls: the bench lets it pass and the words do not, and both words are told; leans and turns come back within .2 in and .1 degree; a trunk is a plant; a wall whose place may not judge is set aside; no face at all is NOT TOLD")
        # THE SAME YARD, THE TWIN LEANING AND ITS HEIGHTS FROM ANOTHER ZERO
        for deg, up in ((.12, 200.), (.6, 45.)):
            c2, on2, air2 = twin(f"{d}/l{up:.0f}", deg, up); t = J.Twin(c2, on2, air2, line); assert t.ft == ft; a = g0 = None
            for F in (many, many + [hedge, fence, sky]):
                (_, a, *_), (_, g0, *_) = run(F, want="ALL" if F is many else "F3", T=t), run(F); p, q = a["m6"], g0["m6"]; assert np.allclose(p["off"], q["off"], atol=.15) and p["sorts"] == q["sorts"] and p["ft"] == q["ft"] and np.allclose(p["eye"]["words"]["here"], q["eye"]["words"]["here"], atol=.02), (p, q)
            aside = [float(m.group(1)) for v in log if (m := re.search(r"the old way ([\d.]+) in aside", v))][-4:]; assert max(aside) > 12, aside
        say(f"  the twin leaning .12 and .6 degrees with its heights 656 and 148 ft from the map's zero: the same feet, sorts and distances, within .15 in; the way before 6.126 would have stood {max(aside):.0f} in aside")
        # WHAT MAY NOT BE READ
        was = len(log); o = f"{d}/no"; f, maps = kept(o, many, many); go = lambda m=maps, f=f: J.read(None, None, None, f, f"{o}/p.json", m, line, s)  # noqa: E731
        for why, k in (("the walk kept unread is in a map", dict(ids=(WL.SIX, WL.SIX[1:], [WL.NEVER]))), ("the walk kept unread is in a map", dict(ids=([WL.NEVER, *WL.SIX[1:]], WL.SIX[1:], WL.SIX[1:]))), ("walks, not the", dict(ids=(WL.SIX[1:], WL.SIX[1:], WL.SIX[1:])))):
            f2, m2 = kept(f"{d}/no2", many, many, **k); WY.refused(why, lambda: go(m2, f2))
        WY.refused("the maps given are", lambda: go({k: v for k, v in maps.items() if k != "m0"})); WY.refused("not step 0's", lambda: go(maps, d)); kept(o, many, many); z = json.load(open(f"{o}/faces/m5-faces.json")); z["faces"].pop(); json.dump(z, open(f"{o}/faces/m5-faces.json", "w")); WY.refused("not the faces step 0 told of", go); open(f"{o}/faces/m5-faces.json", "w").write('{"v":2}'); WY.refused("NOT KEPT FACES", go); assert len(log) == was, "something was counted first"
        kept(o, many, many); z = [dict(f, p=[f["p"][0] + 6000, f["p"][1]]) for f in many]; json.dump(dict(v=1, level=.5, faces=z), open(f"{o}/faces/m6-faces.json", "w")); WY.refused("they are another map's", go)
    log = [v for v in [*log, *quiet.getvalue().splitlines()] if v.strip()]; WY.clean(log); assert not any(re.search(r"17\d{11}|/tmp|[a-z]:/", v) for v in log), "a log line holds what it may not"; say("  the walk kept unread in any of the three, other walks, other maps, other faces: refused, and nothing counted first"); say(f"wall-faces-judge selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    selftest()
