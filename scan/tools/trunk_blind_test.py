"""The self-test of trunk_blind.py (its --selftest; docs/TWIN-TUNING.md 6.83 (4) step 2): made-up woods walked twice, each walk in a frame of its own some inches off the other's. The pictures' depth is trunk_probe.py's own maker (_shots); nothing here is real."""
import json
import math
import os
import tempfile
import time

import numpy as np

import photo_ties as PT
import trunk_blind as B
import trunk_probe as T

FT, IN = T.FT, T.IN
LANES = ((6, 22, 38), (14, 30, 46))              # ft north of the first walk's and the second's paths; nothing stands within 2 ft of any
WALL = 58


def wood(rng, stems=40, brush=40, top=(1.5, 3.5)):
    """east, north, half thickness, top -> m, the trunks first, 3 ft apart or more. Half of the shrubs stand by a trunk"""
    out = []
    while len(out) < stems + brush:
        k = len(out) >= stems; p = rng.uniform((-38, -2), (38, 54))
        if k and len(out) % 2 and stems:
            p = np.array(out[rng.integers(stems)][:2]) + rng.uniform(1.5, 3, 2) * rng.choice((-1, 1), 2)
        h = rng.uniform(.5, 1.5) if k else rng.uniform(.17, .6)
        if min(abs(p[1] - y) for L in LANES for y in L) > 1.2 + h and (k or all(math.hypot(p[0] - q[0], p[1] - q[1]) > 3 for q in out)):
            out.append((*p, h, rng.uniform(*top) if k else 99))
    return np.array(out).reshape(-1, 4) * FT


def cams(rng, lanes, photos, pace=1.75):
    """Up one lane and down the next, over and over, looking about -> [(C, R)]"""
    out, k = [], 0
    while len(out) < photos:
        for x in np.arange(-38, 38, pace):
            i = len(out); e = -1 if k % 2 else 1; C = np.array([e * x, lanes[k % len(lanes)] + rng.normal(0, .4), 5 + rng.normal(0, .2)]) * FT; a = math.radians(90 * e + 75 * math.sin(i / 4.5) + rng.normal(0, 5)); out.append((C, T._turned(a, math.radians({0: -35, 2: 35}.get(i % 5, rng.uniform(-22, 8))))))
        k += 1
    return out[:photos]


def names(rng, what, wall=1):
    """What the labeller says: a plant for every trunk and shrub, a building for the wall; one cell in twenty wrong"""
    g = np.where(what == -1, 5, np.where(what == -2, wall, 2)).astype(np.uint8); m = rng.random(g.shape) < .05; g[m] = rng.integers(0, 7, m.sum()); return g


def walk(rng, OB, lanes, photos, off, id_, wall=True, label=True, **k):
    """One walk, as trunk_probe.read gives it: its place on the map off by `off` in, wandering 1.5 in about that, an inch of its own a photo; the ground level at 0"""
    cam = cams(rng, lanes, photos); what = []; S = T._shots(rng, OB, cams=cam, wall=wall, off=WALL, what=what, **k); n = len(S); a = rng.uniform(0, 2 * math.pi); t = .7 * np.arange(n); u = np.array([math.cos(a), math.sin(a)]) * off * IN
    P = np.array([C + np.r_[u + 1.5 * IN * np.array([math.sin(j / 60), math.cos(j / 45)]) + rng.normal(0, .5 * IN, 2), 0] for j, (C, _, _) in enumerate(S)]); one = np.ones(n)
    W = dict(id=id_, t=t, C=P, place=P, R=np.array([R for _, R, _ in S]), turn=0 * t, size=one, lens=np.tile(T.LENS, (n, 1)), wh=np.tile(np.array(T.PIC, float), (n, 1)), bounds=np.zeros(0), jobs=[(f"key-{j:04d}.jpg", None, set(), *T.PIC, None) for j in range(n)])
    G = [T.look(P[j], R, T.LENS, *T.PIC, g) | dict(i=j, lab=names(rng, w) if label else None) for j, ((_, R, g), w) in enumerate(zip(S, what))]; return dict(G=G, W=W, ground=lambda u, how=False: 0., said="made up", truth=S)


def truth(R, finds, OB, stems):
    """Finds at a trunk (12 in), at a shrub, at the wall, at nothing; and of the trunks a walk had 8 photos of, how many it found"""
    at = np.array([f["at"] for L in finds for f in L]).reshape(-1, 2); seen = got = 0; hit = lambda u, Q, r=0.: bool(len(Q) and (np.hypot(*(Q[:, :2] - u).T) - r * Q[:, 2] < FT).any()); n = dict(trunk=0, shrub=0, wall=0, nothing=0)  # noqa: E731
    for u in at:
        n["trunk" if hit(u, OB[:stems]) else "shrub" if hit(u, OB[stems:], 1.) else "wall" if u[1] > (WALL - 2) * FT else "nothing"] += 1
    for r, L in zip(R, finds):
        Q = np.array([f["at"] for f in L]).reshape(-1, 2)
        for p in OB[:stems]:
            near = T.near(r["G"], p[:2], 0.)[0]
            if len(near) and T.enough(near):
                seen += 1; got += bool(len(Q) and np.hypot(*(Q - p[:2]).T).min() < FT)
    return n, got, seen


def one(seed, stems=40, brush=40, photos=300, holes=.8, say=lambda s: None, other=False, top=(1.5, 3.5), apart=None, **k):
    """other: the second walk is of another wood altogether, so that nothing the first finds is there; top: how high the shrubs are, ft; apart: how far beside each other the two walks lie, in"""
    rng = np.random.default_rng(seed); OB = wood(rng, stems, brush, top); two = (OB, wood(rng, stems, brush, top) if other else OB); off = rng.uniform(2, 4, 2) if apart is None else np.array([apart, 0.]); R = [walk(rng, two[i], LANES[i], photos, off[i] * (-1) ** i, str(i + 1), holes=holes, **k) for i in range(2)]; word, J, F = B.tell(os.devnull, R, [], 0, 2, None, None, "", say, time.time()); return word, J, F, R, OB


def line(seed, **k):
    t = time.time(); word, J, F, R, OB = one(seed, **k); n, got, seen = truth(R, F, OB, k.get("stems", 40)); z = B.pc; return f"{word} {J['bars']}: {J['counts']} finds standing free, by a wall {[sum(f['wall'] for f in L) for L in F]}; shown {z(J['shown'])} / {z(J['moved'])}, looked through {z(J['through'])} / {z(J['through_moved'])}, {J['places']} places; at {n}; of the trunks it could see it found {got} of {seen} ({time.time() - t:.0f} s)"


def yk(folder, shots, what, rng):
    """The yard labeller's names beside the photos, as it leaves them"""
    json.dump(dict(kinds=["other", "building", "tree", "fence", "sky", "grass", "deck"]), open(f"{folder}/yard-kinds.json", "w"))
    for i, w in enumerate(what):
        np.r_[[T.NX, 0, T.NY, 0], names(rng, w).ravel()].astype(np.uint8).tofile(f"{folder}/key-{i:04d}.yk")


def on_picture(shot, tree, k=5):
    """Which of a picture's pixels a made-up trunk or shrub is on, 1.5 to 6 ft up, each pixel's own ray against the round stem (no code of the drawing's) -> (rows, columns), every k-th pixel"""
    C, R, _ = shot; w, h = T.PIC; u, v = np.meshgrid(np.arange(0, w, k) + k / 2, np.arange(0, h, k) + k / 2); d = np.stack([(u - T.LENS[2]) / T.LENS[0], (v - T.LENS[3]) / T.LENS[1], np.ones(u.shape)], -1) @ R.T; o = C[:2] - tree[:2]; a = d[..., 0] ** 2 + d[..., 1] ** 2; b = d[..., 0] * o[0] + d[..., 1] * o[1]; q = b * b - a * (o @ o - tree[2] ** 2); t = np.where(q > 0, (-b - np.sqrt(np.maximum(q, 0))) / a, -1); y = C[2] + t * d[..., 2]; return (t > 0) & (y > T.LOW) & (y < min(T.HIGH, tree[3]))


def filled(pts, k=5):
    import cv2
    w, h = T.PIC; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts) * [w, h] * 16).astype(np.int32)], 1, shift=4); return m[k // 2::k, k // 2::k].astype(bool)


def files(D):
    """Two walks as the store leaves them (a turn, a size and a height each, a last stretch nobody laid, one grid in seven that could not be put back), through main, with the twin beside, trunks.py's own points and the drawings"""
    rng = np.random.default_rng(5); up = 200.; lanes = ((6, 20), (13, 27)); ob = []
    while len(ob) < 34:
        k = len(ob) >= 22; p = rng.uniform((-34, 0), (34, 33)); hw = rng.uniform(.5, 1.2) if k else rng.uniform(.2, .6)
        if min(abs(p[1] - y) for L in lanes for y in L) > 1.2 + hw and all(math.hypot(p[0] - q[0], p[1] - q[1]) > 4 for q in ob):
            ob.append((*p, hw, rng.uniform(1.5, 3.5) if k else 99))
    OB = np.array(ob) * FT; two, shots, at_ = [], [], []
    for n, th, sh, si, ri, off in ((11, 1.1, (3., -7.), 1.02, 201.3, (.08, .05)), (12, -2.2, (-20., 4.), .97, 198.8, (-.07, .04))):
        what = []; S = T._shots(rng, OB, cams=cams(rng, lanes[n - 11], 175, 1.2), holes=.5, wall=True, off=36, what=what); lift = [(C + [0, 0, up], R, g) for C, R, g in S]; w, at = T._files(f"{D}/{n}", [(C + [*off, 0], R, g) for C, R, g in lift], th, sh, si, ri, up); yk(w[0], S, what, rng); two.append(w); shots.append(lift); at_.append(at)
        rec = []                                     # trunks.py reads the walk's own points: twelve trunks of them, the ground under each
        for k, o in enumerate(OB[:12]):
            z = rng.uniform(.25, 3.6, 260); a = rng.uniform(0, 2 * math.pi, 260); p = np.array([at([*(o[:2] + o[2] * np.array([math.cos(b), math.sin(b)])), up + h]) for b, h in zip(a, z)]); rec.append(np.c_[np.full(260, 30. + 5 * k), np.full(260, .25 * (20 + 5 * k)), p, np.full(260, at([0, 0, up])[1])])
        np.concatenate(rec).astype("<f4").tofile(f"{w[0]}/cloud-0001.bin")
    T._twin(D, OB, rng, up); arg = [v for w in two for v in ("--walk", *w)]; log = []; keep = B.say; B.say = B.run.__defaults__[-1]
    try:
        r = B.run(f"{D}/o.json", two, (f"{D}/clean.npz", f"{D}/twin-map.json"), f"{D}/look", "r1", log.append)
    finally:
        B.say = keep
    J = json.load(open(f"{D}/o.json")); assert all(len(v) < 890 for v in log), "a line of the log is too long"; assert r[0] == J["word"] and J["ids"] == ["11", "12"] and sum(J["counts"]) >= 10, (J["word"], J["counts"], log)
    at = np.array([f["at"] for L in J["finds"] for f in L]); d = np.hypot(*(at[:, None] - OB[None, :22, :2]).transpose(2, 0, 1)).min(1); good = d < FT; assert good.mean() > .75, f"{good.mean():.2f} of the finds stand at a trunk"
    assert J["shown"] >= .6 and J["moved"] <= .3 and min(J["trunks"]["counts"]) >= 10 and J["trunks"]["shown"] >= .6 and J["trunks"]["places"] >= 4 and J["whole"], (J["shown"], J["moved"], J["trunks"])
    assert any(v.startswith("THE TWIN'S UPRIGHTS") for v in log) and any(v.startswith("BETWEEN PASSES") for v in log), log
    i = [next(i for i, v in enumerate(log) if v.startswith(h)) for h in ("THE WORD OF THE THREE BARS", "TRUNKS.PY ON THE SAME", "THE TWIN'S", "THE RULE:", "TRUNKS.PY BESIDE IT", "WHAT IT MEANS")]; assert i == sorted(i) and ("It does AS WELL" in log[-3]) == J["trunks_as_well"] == ("NOTHING IS BUILT" in log[-2]) == ("GO" in (J["trunks"]["word"], J["trunks_not_free"]["word"]) and (r[0] != "GO" or J["trunks"]["middle"] >= J["middle"])), log[-4:]
    # THE DRAWINGS: a stem that stands where the find says is drawn on the picture's own; and the finds, some inches off, on it too
    err, lap, n, all_, W = [], [], 0, set(), [T.read(*w, False) for w in two]
    for i, (w, S) in enumerate(zip(two, shots)):
        L = json.load(open(f"{D}/look/{11 + i}/edgelook-trunks.json")); assert (L["v"], L["tool"], L["walk"], L["run"]) == (1, "trunks", str(11 + i), "r1") and 5 <= len(L["photos"]) <= 40 and any(not p["shapes"] for p in L["photos"]) and all(set(p) == {"key", "t", "why", "shapes"} and os.path.exists(f"{w[0]}/{p['key']}") for p in L["photos"]); kinds = set()
        for p in L["photos"]:
            k = int(p["key"][4:8])
            for s in p["shapes"]:
                assert set(s) == {"kind", "pts", "ft", "photos", "say"} and len(s["pts"]) >= 2 and all(0 <= v <= 1 for q in s["pts"] for v in q), s
                kinds.add(s["kind"])
                if len(s["pts"]) == 5 and "no piece of it" not in s["say"]:
                    m, c = filled(s["pts"]), np.arange(0, T.PIC[0], 5); near = []
                    for a in (on_picture((S[k][0] - [0, 0, up], S[k][1], None), o) for o in OB):
                        y = a.any(1) & m.any(1); near += [(abs((a[y] @ c / a[y].sum(1) - m[y] @ c / m[y].sum(1)).mean()) / T.LENS[0] * s["ft"] * 12, bool((a & m).any()))] if y.sum() > 5 else []
                    lap.append(min(near) if near else (99., False)); n += 1
        assert kinds <= {"placed", "alone", "other"}, kinds; all_ |= kinds
        off = np.array(((.08, .05), (-.07, .04))[i])                                          # (the walk lies so far off: what stands at a place on ITS map)
        for q in W[i]["G"][::3]:
            for o in OB[:22]:
                box = B.outline(W[i]["W"], q["i"], dict(at=o[:2] + off, thick=2 * o[2]), up); a = on_picture((S[q["i"]][0] - [0, 0, up], S[q["i"]][1], None), o)
                if len(box) == 1 and len(box[0]) == 5 and a.sum() > 40 and 6 * FT < math.hypot(*(S[q["i"]][0][:2] - o[:2])):
                    m = filled(box[0]); err.append((a & m).sum() / (a | m).sum())
    assert "placed" in all_ and len(err) > 20 and np.percentile(err, 10) > .75, f"{len(err)} true stems drawn, sharing {np.percentile(err, (10, 50))} of their pixels with the picture's own"
    lap = np.array(lap); assert n >= 6 and lap[:, 1].mean() > .85, f"{lap[:, 1].mean():.2f} of {n} drawn finds touch a trunk or a shrub of the picture"
    # NOTHING TOLD BESIDES CAN LOSE THE WORD: it is on the disk before trunks.py is asked, and a tie of the twin that refuses itself costs only the twin's line
    json.dump(json.load(open(f"{D}/twin-map.json")) | dict(ok=False), open(f"{D}/no-map.json", "w")); log, disk, real = [], [], B.trunks_py; B.trunks_py = lambda *a: disk.append(json.load(open(f"{D}/c.json"))) or {}
    try:
        B.run(f"{D}/c.json", two, (f"{D}/clean.npz", f"{D}/no-map.json"), None, "", log.append)
    finally:
        B.trunks_py = real
    K = json.load(open(f"{D}/c.json")); assert not disk[0]["whole"] and K["whole"] and disk[0]["word"] == K["word"] == J["word"] and disk[0]["counts"] == J["counts"] == [sum(not f["wall"] for f in L) for L in disk[0]["finds"]] and any("could not be told" in v for v in log) and "NOT ASKED" in log[-3], log[-6:]
    # THE NAMES: the labeller's file beside the photo, and else none are its own; a grid that names nothing is no grid
    own, some = B.name(W[0], *two[0]); assert own[0] == len(W[0]["G"]) and some > .5, (own, some)
    for f in [f for f in os.listdir(two[0][0]) if f.endswith(".yk")]:
        b = np.fromfile(f"{two[0][0]}/{f}", np.uint8); b[4:] = 77; b.tofile(f"{two[0][0]}/{f[:-3]}.sem"); os.remove(f"{two[0][0]}/{f}")
    own, some = B.name(W[0], *two[0]); assert own == [0, 0] and some == 0 and all(q["lab"] is None for q in W[0]["G"]), (own, some)
    # a walk without grids is VOID and no STOP; the proof walk is refused; and main takes the words
    B.main(["run", f"{D}/v.json", "--walk", *two[0], "--walk", two[1][0], two[1][0], "-"]); assert json.load(open(f"{D}/v.json"))["word"] == "VOID"
    try:
        B.main(["run", f"{D}/v.json", *arg, "--walk", f"{D}/raw-{T.PROOF}", D, "-"]); raise AssertionError("the proof walk was read")
    except SystemExit:
        pass
    return f"the word {J['word']}, trunks.py's {J['trunks']['word']}; {good.mean() * 100:.0f}% of {len(at)} finds at a trunk; {len(err)} true stems drawn, 9 in 10 sharing {100 * np.percentile(err, 10):.0f}% of their pixels or more with the picture's own; {100 * lap[:, 1].mean():.0f}% of {n} drawn finds lie on a trunk or a shrub of the picture, their middle {PT.cuts(lap[:, 0], d=0)} in beside its (50/80/95%)"


def selftest(table=False):
    t0 = time.time()
    if table:
        for nm, k in TABLE:
            for s in (1, 2):
                T.say(f"  {nm}: {line(s, **k)}")
        return
    # 1. THE BARS AT THEIR EDGES
    for a, w in ((([8, 9], .45, .1125, 6, .3, .9), "GO"), (([7, 30], .9, 0, 9, 0, .9), "BETWEEN"), (([3, 3, 9], .9, 0, 9, 0, .9), "STOP"), (([4, 9], .9, 0, 9, 0, .9), "BETWEEN"), (([9, 9], .45, .12, 9, 0, .9), "BETWEEN"), (([9, 9], .24, 0, 8, 0, .9), "STOP"), (([9, 9], .24, 0, 7, 0, .9), "NOT TOLD"), (([9, 9], .6, .31, 9, 0, .9), "STOP"),
                 (([9, 9], .9, 0, 5, 0, .9), "NOT TOLD"), (([9, 9], .9, 0, 9, .31, .9), "BETWEEN"), (([9, 9], .9, 0, 9, .6, .9), "STOP"), (([9, 9], .9, 0, 9, 0, 0), "NOT TOLD"), (([9, 9], .9, 0, 9, .1, 0), "STOP"), (([9, 9], .9, math.nan, 9, 0, .9), "NOT TOLD"), (([], 0, math.nan, 0, 0, math.nan), "STOP")):
        assert B.bars(*a)[0] == w, (a, w, B.bars(*a))
    e = dict(places=3); g, h = ["GO"] * 3, ("GO", ["GO"] * 3); m = lambda word, w=g, end=e, high=h, well=False, drawn=True: B.meaning(word, w, end, high, well, 80, 900., 0, 2, drawn)  # noqa: E731
    assert "BY THE COUNT ALONE" in m("STOP", ["STOP", "NOT TOLD", "NOT TOLD"]) and "80 photos" in m("STOP", ["STOP", "NOT TOLD", "NOT TOLD"]) and "closed" in m("STOP", ["STOP", "STOP", "GO"], dict(places=9)) and "closed" in m("STOP", ["GO", "STOP", "GO"], dict(places=9))
    assert "NOTHING IS BUILT" in m("GO", well=True) and "may be next" not in m("GO", well=True) and "NOTHING IS BUILT" in m("NOT TOLD", well=True) and "taps" in m("BETWEEN") and all("OVER 4 FT PASSES" in m("GO", well=v) for v in (True, False, None)) and "not told" in m("GO", well=None) and "low shrubs" in m("GO", high=("STOP", ["STOP"] * 3))
    # 2. ONE PHOTO AT MANY PLACES IS THE PROBE'S OWN QUESTION, count for count; and photos of one run together are what the probe makes of them
    rng = np.random.default_rng(3); OB = wood(rng, 25, 20); G = walk(rng, OB, LANES[0], 60, 0, "1", holes=.6)["G"]; P = np.r_[OB[:, :2], rng.uniform((-11, 0), (11, 16), (60, 2))]; Z = rng.uniform(-.3, .3, len(P)); n = [0, 0, 0]
    for q in G[::2]:
        S, *_ = B.at_places(q, P, Z)
        for j, u in enumerate(P):
            L, hid = T.near([q], u, Z[j]); n[S[j, 0]] += 1; assert S[j, 0] == (1 if L else 2 if hid else 0), (S[j, 0], len(L), hid)
            if L:
                _, az, F, d, _ = L[0]; x, e = (T.wrap(az - math.atan2(*(u - q["c"][:2]))) * d)[F > 0], F[F > 0] - d
                for r, h in enumerate(T.HALF):
                    on, a, b = np.abs(x) < max(.7 * h, .5 * d * q["cell"] + .005), (x > -h - T.OUT) & (x < -h - T.PAST), (x < h + T.OUT) & (x > h + T.PAST); assert S[j, 1 + 6 * r:7 + 6 * r].tolist() == [on.sum(), (on & (np.abs(e + h) < T.STEM)).sum(), a.sum(), (a & (e > T.BEYOND)).sum(), b.sum(), (b & (e > T.BEYOND)).sum()]
    assert min(n) > 5, n
    # 3. MADE-UP WOODS: trunks GO, none STOP, two walks of different woods STOP (nothing found is there for the other), a wall whose windows are seen into is told apart by its names
    said = []
    for nm, k, w in (("trunks", {}, "GO"), ("no trunk", dict(stems=0), "STOP"), ("two different woods", dict(other=True), "STOP"), ("no trunk, windows seen into", dict(stems=0, glass=8.), "STOP"), ("no trunk, 80 shrubs", dict(stems=0, brush=80), "GO"), ("no trunk, 45 shrubs of 5 to 8 ft", dict(stems=0, brush=45, top=(5, 8), photos=450), "GO"), ("the walks 24 in apart", dict(apart=24), "STOP")):      # (the two of shrubs are the rule's own weakness, kept here so that the log never hides it; tall ones pass the second word too)
        word, J, F, R, OB = one(1, **k); c = sum(f["wall"] for L in F for f in L); said.append(f"{nm} {word} ({'/'.join(map(str, J['counts']))} finds, shown {B.pc(J['shown'])}, moved {B.pc(J['moved'])}, looked through {B.pc(J['through'])}, moved {B.pc(J['through_moved'])})"); assert word == w and J["going_up"]["word"] == ("STOP" if k.get("stems", 40) == 0 and "top" not in k or "other" in k else w) and (c >= 4 if "glass" in k else c <= 4), (said, c)
        a = J["aside"] if "aside" in J else None; share = (a[0] / max(1, a[1]), a[2] / max(1, a[3])) if a else None
        if nm in ("the walks 24 in apart", "two different woods"):
            said[-1] += f", asked again 2 ft off {a[0]} of {a[1]}, moved {a[2]} of {a[3]}"; assert (share[0] >= .4 and share[0] > 3 * share[1]) if "apart" in k else share[0] < .3, (nm, a)
        if nm == "trunks":
            t, got, seen = truth(R, F, OB, 40); assert t["trunk"] >= .7 * sum(t.values()) and got >= .5 * seen, (t, got, seen); a = R[0]; f = max(F[0], key=lambda f: f["show"]); own = np.array([x["at"] for x in F[0] if x is not f]); M = B.moved(a, f, own, np.zeros((0, 2)), a["lo"]); assert M and all(abs(math.hypot(*(v - f["at"])) - T.AWAY) < 1e-6 and np.hypot(*(own - v).T).min() >= B.CLEAR for v in M); a["could"][:] = 0; assert not B.moved(a, f, own, np.zeros((0, 2)), a["lo"]), "a moved place nobody looked at"
            r = R[0]; was, held = r["ground"], r["held"]; assert r["bare"] == 0; r["ground"] = lambda u, how=False: 0. if u[0] < 0 else None; L = B.seek(r, a["lo"], np.array(r["could"].shape[:2])); assert r["bare"] > .5 * held and r["held"] < .7 * held and len(L) < len(F[0]) and all(x["at"][0] < FT for x in L), "ground it does not have is not counted"; r["ground"] = was
    T.say("  " + "; ".join(said) + f" ({time.time() - t0:.0f} s)")
    # 4. FILES
    with tempfile.TemporaryDirectory() as D:
        T.say("  " + files(D))
    T.say(f"trunk_blind: ok ({time.time() - t0:.0f} s)")


TABLE = (("40 trunks and 40 shrubs, 8 cells in 10 missing", {}), ("20 trunks", dict(stems=20)), ("60 trunks, 80 shrubs", dict(stems=60, brush=80)), ("the holes in bigger blobs", dict(blob=4.)), ("depth smeared a little", dict(fat=1.)), ("smeared a lot", dict(fat=2.)), ("900 photos", dict(photos=900)),
         ("no trunk", dict(stems=0)), ("no trunk, 80 shrubs", dict(stems=0, brush=80)), ("no trunk, 80 shrubs, 900 photos", dict(stems=0, brush=80, photos=900)), ("no trunk, windows seen into", dict(stems=0, glass=8.)), ("the same without names", dict(stems=0, glass=8., label=False)), ("the trunks give no depth", dict(bare=40)), ("two different woods", dict(other=True)))
