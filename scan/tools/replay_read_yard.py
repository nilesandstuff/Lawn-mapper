#!/usr/bin/env python3
"""MADE-UP CAPTURES AND THEIR REPLAYS, for replay_read.py --selftest (docs/TWIN-TUNING.md 6.92 (9)). A phone carried about a lot (tune_place.py's), the video's cameras 4 a second in the twin, the app's own path of the same minutes with its wander, its keys with ARCore's time. Nothing real is read.
What is proved: the clock, one 0.3 s out and one that slips midway; the one turn between the axes; the path's numbers; holes, and what is no yardstick, never asked; the table and its word, line by line; the placing by the video, and who refuses it; the judge: 4 ft wrong over 60 ft is a STOP, a weak spot alone is none, a Street View trail changes no word; the look as a whole; one walk is one walk; the kept solves' files read and laid on one another."""
import json
import math
import os
import shutil
import struct
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay_read as R  # noqa: E402
import tune_lag as TL  # noqa: E402
import tune_place as TP  # noqa: E402
import numpy as np  # noqa: E402
import tune_common as TC  # noqa: E402

IN, FT = R.IN, R.FT
ONE, TWO = "1797627607573", "1797887116146"
TURN = TL.turn(np.array([0, 0, np.pi / 2])) @ R.GL_CV @ TL.turn(np.radians([.2, -.3, .1]))       # page's axes from the video picture's: a quarter, and a little


def replay(work, walk, cap, seed, slip=0., ft0=812345., mins=7., late=11., q=.008, trail=0):
    """raw-<walk> in work: a replay of cap, its keys' ft the recording's clock less `late` s (slip: s it loses at the middle) -> the truth"""
    d = os.path.join(work, f"raw-{walk}"); L, W = TP._made_up(d, seed=seed, mins=mins, q=q, jumps=1, stray=0.); K = json.load(open(f"{d}/keys-0000.json")); kC = np.array([-np.array(k["view"]).reshape(4, 4).T[:3, :3].T @ np.array(k["view"]).reshape(4, 4).T[:3, 3] for k in K]); a = np.fromfile(f"{d}/track-0000.bin", "<f4").reshape(-1, 10).astype(float)
    W["at"] = W["T"] - W["T"][0]                                                    # the recording's own seconds
    for k, c in zip(K, kC):
        i = int(np.linalg.norm(W["cs"] - c, axis=1).argmin()); s = W["at"][i]; k["ft"] = round(ft0 + 1000 * (s - (slip if s > W["at"][-1] / 2 else 0)), 1); k["odo"] = float(np.interp(W["T"][i], a[:, 0], a[:, 1])); k["re"] = 1; k["_s"] = s
        for e in ("jpg", "rdepth"):
            open(f"{d}/{k['name'].rsplit('.', 1)[0]}.{e}", "w").close()
    W["first"] = K[0]["_s"]; [k.pop("_s") for k in K]; json.dump(K, open(f"{d}/keys-0000.json", "w")); json.dump(dict(walk=walk, engine="arcore", replayOf=cap), open(f"{d}/meta.json", "w")); json.dump(dict(geoTrail=[dict(t=1., odo=1.)] * trail), open(f"{d}/live.json", "w")); return W


def camera(W, no=(), seed=5, noise=.004):
    """The video's frames of it, 4 a second -> t, C, R; no: holes"""
    rng = np.random.default_rng(seed); t = np.arange(0, W["at"][-1], .25); t = t[~np.any([(t >= a) & (t < b) for a, b in no], 0)] if no else t; i = np.clip(np.searchsorted(W["at"], t), 0, len(W["at"]) - 1); return t, W["C"][i] + rng.normal(0, noise, (len(t), 3)), W["R"][i] @ TURN @ TL.turn(rng.normal(0, .001, (len(t), 3)))


def images_bin(f, frames):
    """frames: [(name, R camera to world, C)] written as COLMAP writes them"""
    from scipy.spatial.transform import Rotation
    with open(f, "wb") as o:
        o.write(struct.pack("<Q", len(frames)))
        for i, (n, Rc, C) in enumerate(frames):
            Rw = Rc.T; x, y, z, w = Rotation.from_matrix(Rw).as_quat(); o.write(struct.pack("<I4d3dI", i, w, x, y, z, *(-Rw @ C), 1) + n.encode() + b"\0" + struct.pack("<Q", 2) + b"\0" * 48)


def solves(t, rng):
    """The kept files of the two captures: read, and laid on one another"""
    a, b = f"{t}/cam-1", f"{t}/cam-2"; os.makedirs(a); os.makedirs(b); n = 300; C = np.cumsum(rng.normal(0, .2, (n, 3)), 0); Rc = TL.turn(rng.normal(0, 1, (n, 3))); s, S, T = .37, TL.turn(np.array([.3, -.8, .2])), np.array([3., 1, -2])      # solver = s S twin + T
    old = [(f"f{i + 1:06d}.jpg", S @ Rc[i], s * S @ C[i] + T) for i in range(n)]; rng.shuffle(old); images_bin(f"{a}/images.bin", old); M = np.tile(np.eye(4), (n, 1, 1)); M[:, :3, :3], M[:, :3, 3] = Rc, C; np.save(f"{a}/c2w.npy", M.astype(np.float32))
    s2, S2, T2 = 2.1, TL.turn(np.array([-.5, .1, .9])), np.array([0., 5, 1]); Cn = np.cumsum(rng.normal(0, .2, (120, 3)), 0); Rn = TL.turn(rng.normal(0, 1, (120, 3))); two = [(f"f{i + 1:06d}.jpg", S2 @ Rc[i], s2 * S2 @ (C[i] + (1.5 if i < 5 else 0)) + T2) for i in range(n)] + [(f"new/f{3 * i + 1:06d}.jpg", S2 @ Rn[i], s2 * S2 @ Cn[i] + T2) for i in range(120)]; images_bin(f"{b}/images.bin", two); open(f"{b}/fps", "w").write("5.0\n")
    z = R.cams(f"{t}/cams.npz", a, b, lambda x: None); assert np.abs(z["C1"] - C).max() < 1e-4 and np.allclose(z["t1"], np.arange(n) / 4)
    assert np.abs(z["C2"] - Cn).max() < 1e-3 and np.abs(z["R2"] - Rn).max() < 1e-5 and np.allclose(z["t2"], np.arange(120) * 3 / 5)
    np.save(f"{a}/c2w.npy", M[::-1].astype(np.float32))
    try:
        R.cams(f"{t}/x.npz", a, b, lambda x: None); raise AssertionError("a store out of order was taken")
    except SystemExit:
        pass


def table():
    """The table's word, each line by itself on both sides of its two bars"""
    o = lambda **k: dict(dict(end=True, time=.97, pictures=dict(raw=900, own=970, grids=1000), path=[2., 5., 8.]), **k); d = lambda g=(5000, .78, .03), w=(9000, .41): dict(ground=g, walls=w); w = lambda a, b: R.word_of(R.lines(a, b))  # noqa: E731
    P = lambda raw=900, own=970: dict(pictures=dict(raw=raw, own=own, grids=1000))  # noqa: E731
    for want, a, b in (("HOLDS", o(), d()), ("BETWEEN", o(time=.89), d()), ("FAILS", o(time=.59), d()), ("BETWEEN", o(end=False), d()), ("NOT TOLD", o(end=None), d()), ("FAILS", o(end=None, time=.2), d()), ("HOLDS", o(**P(600, 900)), d()), ("BETWEEN", o(**P(599)), d()), ("FAILS", o(**P(299)), d()), ("BETWEEN", o(**P(700, 899)), d()), ("FAILS", o(**P(500, 699)), d()),
                       ("HOLDS", o(path=[4., 8., 30.]), d()), ("BETWEEN", o(path=[3., 8.1, 9.]), d()), ("BETWEEN", o(path=[8., 16., 40.]), d()), ("FAILS", o(path=[8.1, 9., 9.]), d()), ("FAILS", o(path=[3., 17., 20.]), d()), ("BETWEEN", o(), d((5000, .64, .03))), ("BETWEEN", o(), d((5000, .9, .09))), ("FAILS", o(), d((5000, .49, .0))), ("FAILS", o(), d((5000, .9, .16))),
                       ("BETWEEN", o(), d(w=(2000, .29))), ("FAILS", o(), d(w=(2000, .19))), ("HOLDS", o(), d(w=(1999, .05))), ("HOLDS", o(), d(w=(0, None))), ("NOT TOLD", o(), None), ("NOT TOLD", o(), d((9, None, None)))):
        assert w(a, b) == want, (want, w(a, b), R.lines(a, b))
    said = []; q = o(walk="1", of=ONE); assert R.word(q, None, say=said.append) == "NOT TOLD"; q = o(walk="1", of=ONE, word="VOID"); assert R.word(q, None, say=said.append) == "VOID"
    q = o(walk="1", of=ONE, word="NOT TOLD", time=.1); q.pop("path"); assert R.word(q, None, say=said.append) == "FAILS"      # (cut short before a clock could be found: replayed once more)


def ways():
    """The look as a whole, by its words"""
    no = {"9": "refused", "8": "refused"}; w = R.whole; assert w(["GO", "GO"], no) == "GO" and w(["GO", "NOT FOUND"], no) == "GO, ON ONE OF TWO" and w(["GO", "STOP"], no) == "STOP" == w(["GO", "GO"], {**no, "7": "placed"}) and w(["NOT FOUND"] * 2, no) == "NOT FOUND"
    assert w(["GO", "BETWEEN"], no) == "BETWEEN" == w(["GO", "NOT TOLD"], no) and w(["NOT TOLD"] * 2, no) == "NOT TOLD" and w(["GO", "GO"], {}).startswith("NOT TOLD") and w(["GO", "GO"], {"9": "not told"}).startswith("NOT TOLD") and w(["GO"], no) == "BETWEEN" and w(["STOP"], {}) == "STOP"


def selftest():
    t0 = time.time(); say = lambda s: print(f"  {time.time() - t0:3.0f} s: {s}", flush=True); rng = np.random.default_rng(4); was = {k: dict(v) for k, v in R.CAPTURES.items()}; reps = dict(TC.REPLAY_OF)  # noqa: E731
    table(); ways(); TC.selftest()
    with tempfile.TemporaryDirectory() as t:
        solves(t, rng); say("the table's words and the look's, line by line; the two kept solves read, laid on one another, a store out of order refused")
        work = f"{t}/work"; os.makedirs(work); a, b, c = "1799000000001", "1799000000002", "1799000000003"; TC.REPLAY_OF.update({a: ONE, b: TWO, c: ONE}); mins = 7.
        A, B, C = replay(work, a, ONE, 0, mins=mins), replay(work, b, TWO, 1, mins=mins, trail=6), replay(work, c, ONE, 0, mins=mins, slip=.3); (t1, C1, R1), (t2, C2, R2) = camera(A, no=((100., 109.),)), camera(B); z = dict(t1=t1, C1=C1, R1=R1, t2=t2, C2=C2, R2=R2); np.savez(f"{work}/video-cams.npz", **z)
        R.CAPTURES[ONE].update(lasts=60 * mins); R.CAPTURES[TWO].update(lasts=60 * mins, no=((130., 190.),), weak=((190., 250.),))
        # the clock, the axes, the path
        out = {}
        for w, W in ((a, A), (b, B)):
            said = []; o = out[w] = R.read(work, w, z, "t1", True, said.append); o["run"] = "t1"; assert o["word"] is None, said; assert abs(o["clock"]["at"] - W["first"]) < .04, (o["clock"], W["first"]); assert o["time"] > .9 and o["pictures"]["raw"] == o["pictures"]["own"] == o["pictures"]["all"] > 200 and o["path"][0] < 4 and o["placed"]
            q = [float(x.split(" deg from")[0].split()[-1]) for x in said if "deg from an even quarter" in x][0]; assert .2 < q < .6, q; assert abs(o["size"] - 1.012) < .01, o["size"]; json.dump(o, open(f"{work}/replay-{w}.json", "w"))
            p = TP.load(f"{work}/walk-{w}-t1.npz"); near = p["near_s"] < 1; e = IN * np.linalg.norm(p["C"][near] - np.stack([np.interp(p["t"][near], W["T"], W["C"][:, k]) for k in range(3)], 1), axis=1); assert np.percentile(e, 80) < 2.5, np.percentile(e, (50, 80, 95))
        assert out[b]["trail"] == 6 and out[a]["trail"] == 0; V, V2 = R.Video(z, ONE), R.Video(z, TWO); assert list(V.yard([50., 104., 99.9])) == [True, False, False] and list(V2.yard([129., 131., 189., 191.])) == [True, False, False, True] and list(V2.weak([191., 251.])) == [True, False]
        say(f"the clock found within {1000 * max(abs(out[a]['clock']['at'] - A['first']), abs(out[b]['clock']['at'] - B['first'])):.0f} ms on both, the axes' one turn, the path {out[a]['path'][0]:.1f} / {out[a]['path'][1]:.1f} in, 15 s at a time; holes and what is no yardstick left out")
        said = []; o = R.read(work, c, z, "t1", True, said.append); assert o["word"] == "VOID" and any("VOID" in x and "clock" in x for x in said) and not os.path.exists(f"{work}/walk-{c}-t1.npz"); d = o["clock"]["halves"][1] - o["clock"]["halves"][0]; assert abs(d - .3) < .06, d
        K = json.load(open(f"{work}/raw-{a}/keys-0000.json")); [k.update(ft=k["ft"] + (300 if i else 0)) for i, k in enumerate(K)]; shutil.copytree(f"{work}/raw-{a}", f"{t}/w2/raw-{a}"); json.dump(K, open(f"{t}/w2/raw-{a}/keys-0000.json", "w")); o = R.read(f"{t}/w2", a, z, "t1", True, lambda s: None); assert o["word"] is None and abs(o["clock"]["at"] - out[a]["clock"]["at"] + .3) < .04, o["clock"]
        say(f"a clock 0.3 s out is found so; one that loses 0.3 s midway is VOID, {d:.2f} s told, and nothing more is read")
        # a walk that is no replay of the two is not read
        json.dump(dict(replayOf="1796674435810"), open(f"{t}/w2/raw-{a}/meta.json", "w"))
        try:
            R.read(f"{t}/w2", a, z, "t1", True, lambda s: None); raise AssertionError("a replay of another walk was read")
        except SystemExit:
            pass
        # the depth's readings, by tune_depth.py's own rows
        depth(say)
        # by the video on the map: a turn, a shift and a height of its own
        th = .6; M = np.array([[math.cos(th), 0, math.sin(th), 41.], [math.sin(th), 0, -math.cos(th), -17.], [0, 1, 0, 3.]]); tie = f"{t}/tie.json"; json.dump(dict(ok=True, by="photos", M=[*M.ravel(), 0, 0, 0, 1], sd=dict(shift_m=.038)), open(tie, "w")); g = f"{t}/graph"; os.makedirs(g); json.dump(dict(v=1, by="the walks together", windows=[]), open(f"{g}/graph-1796674435810.json", "w")); json.dump(dict(big=1), open(f"{g}/graph.json", "w"))
        for w in (a, b):
            json.dump({**out[w], "word": "HOLDS"}, open(f"{work}/replay-{w}.json", "w"))
        try:
            R.vp(work, "t1", g, f"{t}/no", tie, z, [a], lambda s: None); raise AssertionError("a run not named vp was taken")
        except SystemExit:
            pass
        try:
            R.vp(work, "vp1", g, f"{t}/no", tie, z, [a, c], lambda s: None); raise AssertionError("two replays of one capture were taken for two walks")
        except SystemExit as e:
            assert "one walk" in str(e)
        said = []; R.vp(work, "vp1", g, f"{t}/vp", tie, z, [a, b], said.append); assert open(f"{t}/vp/graph-1796674435810.json", "rb").read() == open(f"{g}/graph-1796674435810.json", "rb").read() and not os.path.exists(f"{t}/vp/graph.json") and TC.video_placed(f"{t}/vp", f"graph-{a}.json") and not TC.video_placed(g, "graph-1796674435810.json")
        P = {w: json.load(open(f"{t}/vp/graph-{w}.json")) for w in (a, b)}; assert all(p["by"] == "the walks together" and p["name"] == "video-placed" and "BENCH" in p["bench"] and all(x["M"]["s"] == 1 for x in p["windows"]) for p in P.values()); assert all((x["sd"] is None) == bool(x.get("none")) for p in P.values() for x in p["windows"])
        assert .035 < np.median([x["sd"] for x in P[a]["windows"] if x["sd"] is not None]) < .1
        try:
            R.vp(work, "vp2", f"{t}/vp", f"{t}/no", tie, z, [a], lambda s: None); raise AssertionError("a graph that holds a video-placed walk was built on")
        except SystemExit:
            pass
        no = [x["t"] for x in P[b]["windows"] if x.get("none")]; s_of = lambda T_: np.interp(T_, B["T"], B["at"]); assert no and any(130 < s_of(x) - .3 < 190 for x in no) and not any(135 < s_of(x["t"]) < 185 for x in P[b]["windows"] if x["sd"] is not None), "a window with no yardstick was laid"
        # height through the tie, and the place, against the truth: by the reader every tool uses
        from tune_prep import on_map
        shutil.copytree(f"{work}/raw-{a}", f"{t}/map/raw-{a}"); shutil.copy(f"{t}/vp/graph-{a}.json", f"{t}/map/raw-{a}/onref.json"); at = on_map(f"{t}/map/raw-{a}"); tr = np.fromfile(f"{work}/raw-{a}/track-0000.bin", "<f4").reshape(-1, 10).astype(float); e = []
        for q in tr[50::60]:
            m = at(q[1]); i = min(len(A["T"]) - 1, int(np.linalg.norm(A["cs"] - q[2:5], axis=1).argmin()))
            if m is not None:
                e.append((m, q[2:5], M[:, :3] @ A["C"][i] + M[:, 3]))
        off = placed_off(e); assert np.percentile(off, 80) < 4 / IN * 1.5, np.percentile(off, (50, 80, 95)) * IN
        say(f"laid by the video, {sum(x['sd'] is not None for x in P[a]['windows'])} of {len(P[a]['windows'])} windows; a phone's place then {IN * np.median(off):.1f} in off on the map in the middle; none laid where the video is no yardstick; the walks beside it as they were, to the byte")
        refused(t, a, P[a]); say("a video-placed walk is refused by the laying's own reader and by surfaces.py")
        judging(t, work, a, b, P, z, tie, M, say)
    R.CAPTURES.clear(); R.CAPTURES.update(was); TC.REPLAY_OF.clear(); TC.REPLAY_OF.update(reps); print(f"replay_read: ok ({time.time() - t0:.0f} s)"); return 0


def placed_off(e):
    """tune_prep.on_map's (4, 4) gives x east, y up, z = -north"""
    return np.array([np.linalg.norm((m[:3, :3] @ c + m[:3, 3]) - np.array([w[0], w[2], -w[1]])) for m, c, w in e])


def depth(say):
    """depth_of on made-up rows: which cells are asked, by which distance"""
    import tune_depth as TD
    n = 4000; r = np.random.default_rng(1); D = dict(names=np.array(["7", "8"]), walk=np.r_[np.zeros(n, int), np.ones(n, int)]); m = 2 * n; earth = np.arange(m) % 2 == 0; own = np.where(earth, 4., 9.) / FT
    D.update(kind=np.where(earth, TD.EARTH, TD.WALL), group=np.where(earth, 1, 0), src=np.full(m, TD.RAW), conf=np.full(m, .9), rconf=np.full(m, np.nan), told=np.ones(m, bool), edge=np.zeros(m, bool), ar=own, true=own.copy(), near_side=own, far_side=own, bent=np.ones(m), used_bent=False, e_judge=np.zeros(m), patch=np.arange(m), stretch=np.arange(m) % 40, zone=np.arange(m) % 11, moved=np.ones(m), moved3=np.ones(m), t=np.zeros(m))
    D["right"] = np.where(D["walk"] == 0, np.where(earth, r.random(m) < .8, r.random(m) < .4), False); D["gross"] = np.where(D["walk"] == 0, r.random(m) < .05, True); poor = r.random(m) < .3; D["conf"][poor] = .1; D["right"] = np.where(poor, False, D["right"])       # (unsure cells, all wrong: not asked)
    q = R.depth_of(D, ["7"]); assert abs(q["ground"][1] - .8) < .04 and abs(q["ground"][2] - .05) < .03 and abs(q["walls"][1] - .4) < .05 and q["far"][1] is None and q["walls_was"][1] < .33 and R.depth_of(D, ["5"]) is None, q
    D["true"] = np.where(earth, own, 12.9 / FT); D["ar"] = np.where(earth, 6.1 / FT, own); q = R.depth_of(D, ["7"]); assert q["ground"][1] is None and q["walls"][0] > 1000, "the ground is asked by the phone's own distance, a wall by the true one"; say("the depth's share by tune_depth.py's own rows: sure raw cells alone, the ground within 6 ft by the phone's distance, walls by the true one")


def refused(t, w, P):
    """(9): a vp file is refused by the laying and by surfaces (lay-walks.sh, the update's mover and the store: scan/test/replay-read.test.js)"""
    import walk_graph as WG
    d = f"{t}/map/raw-{w}"; json.dump(P, open(f"{d}/onref.json", "w")); v = WG.read_walk(d, None, WG.KNOBS if hasattr(WG, "KNOBS") else {}); assert isinstance(v, str) and "REFUSED" in v, v
    import surfaces as SF
    json.dump(dict(ok=True, T=dict(theta=0, tx=0, ty=0, s=1), by="the walks together"), open(f"{d}/fit.json", "w"))
    try:
        SF.load_walk(d); raise AssertionError("surfaces.py took a video-placed walk")
    except SystemExit as e:
        assert "REFUSED" in str(e)


def judging(t, work, a, b, P, z, tie, M, say):
    """(4) 3 by files as `later` keeps them: right, 4 ft wrong over 60 ft, over 8, too sure of itself, a size, refused, the trail heard"""
    L = f"{t}/later"

    def plan(way, w, off=0., over=(0, 0), worst=.9, half=None):
        o = json.loads(json.dumps(P[w])); o.pop("name"); o.pop("bench"); o.update(by="its photos, on the walks that stand", worstM=worst); s = [x["c"] for x in o["windows"]]
        for x in o["windows"]:
            if over[0] <= x["c"] < over[1]:
                x["M"]["tx"] += off
            if half and x["c"] > half:
                x["none"] = True
        os.makedirs(f"{L}/{way}/{w}", exist_ok=True); json.dump(o, open(f"{L}/{way}/{w}/onref.json", "w")); return s

    def kept(**k):
        base = dict(v=1, new=["bends"], stands=["1796674435810", "1797457489763"], void=[], stiff={"its trail hidden": {}, "no trail kept": {}}, bent={"no trail kept": {a: "placed"}, "its trail hidden": {b: "placed"}, "its trail may speak": {b: "placed"}, "another lot": {"9": "refused", "8": "refused"}}); base.update(k); json.dump(base, open(f"{L}/said.json", "w"))

    def ask(arm="plain"):
        said = []; w = R.judged(work, L, z, tie, [a, b], arm, said.append); return w, said
    for w in (a, b):
        plan("plan-none-bent", w)
    plan("plan-with-bent", b); kept(); w, said = ask(); assert w == "GO", said; word_b = [x for x in said if x.startswith(f"  {b}: ") and x.endswith(("GO.",))]; assert word_b, said
    # the trail heard changes no word, whatever it says
    plan("plan-with-bent", b, 9., (0, 1e9)); w2, s2 = ask(); assert w2 == "GO" and any("Street View readings heard" in x for x in s2); kept(bent={"its trail hidden": {b: "placed"}, "no trail kept": {a: "placed"}, "another lot": {"9": "refused"}}); w3, s3 = ask(); assert w3 == "GO" and [x for x in s3 if "beside, in no word" not in x and "FIRST LOT" not in x] == [x for x in s2 if "beside, in no word" not in x and "FIRST LOT" not in x], "the trail is in the word"; kept()
    mid = P[a]["windows"][len(P[a]["windows"]) // 2]["c"]; plan("plan-none-bent", a, 4 / FT, (mid, mid + 60 / FT + 3)); w, said = ask(); assert w == "STOP" and any("in a row over 3 ft" in x and "STOP" in x for x in said), said
    plan("plan-none-bent", a, 9 / FT, (mid, mid + 20 / FT + 3)); w, said = ask(); assert w == "STOP" and any("in a row over 8 ft" in x for x in said), said
    plan("plan-none-bent", a, 4 / FT, (mid, mid + 20 / FT)); w, said = ask(); assert w == "BETWEEN" or w == "GO", said
    plan("plan-none-bent", a, 1.9 / FT, (0, 1e9)); w, said = ask(); assert w == "BETWEEN" and any("in the middle, asked: 15" in x for x in said), said
    plan("plan-none-bent", a, worst=.001); w, said = ask(); assert w == "BETWEEN" and any("of itself and is" in x for x in said), said
    plan("plan-none-bent", a, half=P[a]["windows"][int(.4 * len(P[a]["windows"]))]["c"]); w, said = ask(); assert w == "BETWEEN" and any("asked: half" in x for x in said), said
    plan("plan-none-bent", a, half=P[a]["windows"][int(.05 * len(P[a]["windows"]))]["c"]); w, said = ask(); assert any("asked: 300" in x and "else it would be" in x for x in said), said
    # wrong at the weak spots alone (15:00 to 18:00 of capture 2; here 190 to 250 s): no STOP, and no GO
    plan("plan-none-bent", a); at = [x["c"] for x in P[b]["windows"] if x["sd"] is not None and 192 < x["t"] - 5 < 248]; plan("plan-none-bent", b, 5 / FT, (min(at), max(at))); w, said = ask(); assert w == "BETWEEN" and any("rests on the weak spots alone" in x for x in said), said; plan("plan-none-bent", b)
    kept(bent={"no trail kept": {a: "placed"}, "its trail hidden": {b: "refused"}, "another lot": {"9": "refused"}}); w, said = ask(); assert w == "GO, ON ONE OF TWO" and any("not found, and no STOP" in x for x in said), said
    kept(bent={"no trail kept": {a: "placed"}, "its trail hidden": {b: "placed"}, "another lot": {"9": "placed", "8": "refused"}}); assert ask()[0] == "STOP"
    kept(bent={"no trail kept": {a: "placed"}, "its trail hidden": {b: "placed"}}); assert ask()[0].startswith("NOT TOLD")
    for bad, arm in ((dict(new=["bends", "trueother"]), "plain"), (dict(new=[]), "plain"), (dict(new=["bends"]), "shape"), (dict(stands=[b]), "plain")):      # (another arm's run; a replay that stood)
        kept(**bad)
        try:
            ask(arm); raise AssertionError(bad)
        except SystemExit:
            pass
    kept()
    try:
        R.judged(work, L, z, tie, [a, a], "plain", lambda s: None); raise AssertionError("one walk was judged as two")
    except SystemExit as e:
        assert "one walk" in str(e)
    say("the look's placing judged: right is GO, 4 ft wrong over 60 ft and 9 ft over 20 are STOP, 23 in off, too sure of itself or half of it unplaced BETWEEN, wrong at the weak spots alone no STOP; refused is not found; the first lot placed is a STOP; a Street View trail heard changes no word; a replay that stood, or another word, VOID")


if __name__ == "__main__":
    sys.exit(selftest())
