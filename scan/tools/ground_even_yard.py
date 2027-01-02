#!/usr/bin/env python3
"""
DRAWN YARDS FOR ground_even.py AND asked.py's hides() (core session, 2027-01-02; docs/TWIN-TUNING.md 6.129). Nothing of a lot is read.

  python -I scan/tools/ground_even_yard.py            the self-test: seconds to a minute
  python -I scan/tools/ground_even_yard.py whole      and surfaces.py itself on its own self-test's drawn walks: the word off, on, and turned back
"""
import contextlib
import gzip
import json
import os
import re
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asked as ASK  # noqa: E402
import ground_even as GE  # noqa: E402

IN, SIZE, CE = .0254, 9., .05
NX, NY = 60, 100
M = (lambda f: np.array([[f, 0, 0, 0], [0, f * NX / NY, 0, 0], [0, 0, -1.002, -.2], [0, 0, -1, 0]]))(1 / np.tan(np.radians(24)))
RAY = (lambda j, i: np.stack([(2 * (i + .5) / NX - 1) / M[0, 0], (1 - 2 * (j + .5) / NY) / M[1, 1], -np.ones((NY, NX))], -1))(*np.mgrid[0:NY, 0:NX]).reshape(-1, 3); RAY = RAY / np.linalg.norm(RAY, axis=1, keepdims=True)


def truth(x, y):
    """The yard's ground, m: a gentle fall, a hollow 8 in deep and 5 ft across, a pit of 24 in, a kerb of 9 in along one side"""
    d = np.hypot(x - 6.2, y - 2.6); return .03 * x + .02 * np.sin(y / 1.5) - 8 * IN * np.clip((.8 - d) / .3, 0, 1) - 24 * IN * ((abs(x - 2.2) < .5) & (abs(y - 6.3) < .8)) - 9 * IN * (y > 7.6)


def yard(seed=1, walks=4, pics=36, stray=.3, low=True, sunk=0.):
    """Walks with their phone at 4 to 6 ft; each picture leans by 3% of its distance, and some of its cells stray in blots, as often near as far; sunk: the first walk stands so many inches low -> the dots (place, camera, walk, spell, how high over the truth), the pictures, each with the cells it calls ground"""
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(seed); D, looks = [], []; to = np.arange(.4, 9., .05); land = truth if low else (lambda x, y: .03 * x + .02 * np.sin(y / 1.5))
    for w in range(walks):
        up = r.normal(0, 1.2 * IN) - sunk * IN * (w == 0); pos = r.uniform(1, SIZE - 1, 2); goal = pos; L = []
        for k in range(pics):
            if np.hypot(*(goal - pos)) < .8:
                goal = r.uniform(.8, SIZE - .8, 2)
            pos = pos + (goal - pos) / max(np.hypot(*(goal - pos)), 1e-6) * .7; yaw, pitch = np.arctan2(*(goal - pos)[::-1]) + r.normal(0, .8), np.radians(r.uniform(20, 55)); c = np.r_[pos, land(*pos) + r.uniform(1.3, 1.8)]
            z = -np.r_[np.cos(yaw) * np.cos(pitch), np.sin(yaw) * np.cos(pitch), -np.sin(pitch)]; x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); V = np.eye(4); V[:3, 0], V[:3, 1], V[:3, 2], V[:3, 3] = x, np.cross(z, x), z, c; d = RAY @ V[:3, :3].T
            t = np.full(len(d), np.inf); i = np.arange(len(d)); last = np.full(len(d), 9.)
            for s in to:
                p = c + d[i] * s; h = p[:, 2] - land(p[:, 0], p[:, 1]); on = h <= 0; t[i[on]] = s - .05 * np.clip(-h[on] / np.maximum(last[i[on]] - h[on], 1e-6), 0, 1); last[i] = h; i = i[~on & (np.abs(p[:, :2] - SIZE / 2) < SIZE / 2 + .5).all(1)]
            ok = np.isfinite(t) & (t < 8.5); blot = gaussian_filter(r.normal(size=(NY, NX)), 2.2) * 7.8; e = 1 + r.normal(0, .03) + .01 * r.normal(size=(NY, NX)) + (np.abs(blot) > np.quantile(np.abs(blot), 1 - stray)) * np.sign(blot) * (.06 + np.abs(r.normal(0, .08)))
            m = np.where(ok, np.where(ok, t, 0) * e.ravel(), 0); V = V.copy(); V[2, 3] += up; L.append(ASK.look(2.5 * k, V, M, NX, NY, m) | dict(ground=np.ones((NY, NX), bool))); i = np.flatnonzero(m > 0); i = i[r.random(len(i)) < .05]; p = V[:3, 3] + d[i] * m[i, None]; h = p[:, 2] - land(p[:, 0], p[:, 1]); u = np.abs(h - up) < .2
            D.append(np.c_[p[u], np.repeat(V[None, :3, 3], u.sum(), 0), np.full(u.sum(), w), np.full(u.sum(), 2.5 * k // ASK.SPELL_S), h[u]])
        looks.append(L)
    return np.concatenate(D), looks


@contextlib.contextmanager
def other(**k):
    """asked.py with another rule in the place of its own"""
    was = {n: getattr(ASK, n) for n in k}
    try:
        for n, v in k.items():
            setattr(ASK, n, v)
        yield
    finally:
        for n, v in was.items():
            setattr(ASK, n, v)


def by_hand():
    """hides(): a level floor seen from 5 ft up, and dots at planted heights under it"""
    c, d = np.array([0, 0, 1.5]), RAY @ np.array([[1, 0, 0], [0, .7, .714], [0, -.714, .7]]); V = np.eye(4); V[:3, :3], V[:3, 3] = np.array([[1, 0, 0], [0, .7, .714], [0, -.714, .7]]).T, c; down = d[:, 2] < -.2; spot = c + d[down][d[down][:, 1].argsort()[len(d[down]) // 2]] * 1.5
    def look(floor):  # noqa: E306
        t = np.full(len(d), 0.); t[down] = (floor - c[2]) / d[down, 2]; p = c + d * t[:, None]; return p, t
    p, t = look(0.); k = ASK.look(0, V, M, NX, NY, t) | dict(ground=np.ones((NY, NX), bool)); F, _ = ASK._faces(k); i = np.flatnonzero(down & (np.abs(p[:, 0]) < .3) & (p[:, 1] > .9) & (p[:, 1] < 2)); X = lambda h: np.c_[p[i, :2], np.full(len(i), -h * IN)]; up = np.full(len(i), 4 * IN)  # noqa: E731
    assert len(i) > 20 and spot is not None and ASK.hides(k, F, X(6), up).mean() > .95 and not ASK.hides(k, F, X(3), up).any() and not ASK.hides(k, F, X(-6), up).any() and not ASK.hides(k, F, X(14), up).any()
    assert not ASK.hides(k | dict(ground=np.zeros((NY, NX), bool)), F, X(6), up).any(), "not ground by its name"
    edge = k | dict(ground=(p[:, 0] > .15).reshape(NY, NX)); j = np.abs(p[i, 0]) < .1; assert not ASK.hides(edge, F, X(6), up)[j].any(), "ground to one side alone: a kerb's or a step's"
    j = i[np.argmin(np.hypot(p[i, 0], p[i, 1] - 1.3))]; z = t.copy(); z[j] *= (c[2] + 6 * IN) / c[2]; x = (c + d[j] * z[j])[None]      # (one cell alone sees the bottom of a small hole, 6 in down)
    assert ASK.hides(k, F, x, up[:1]).all() and not ASK.hides(k | dict(r=z.reshape(NY, NX)), F, x, up[:1]).any(), "a small hole has its rim all round: the nearest cell is its own bottom"


def made_file(path, like, change, even):
    """A 3D file as another, its shares changed by change(D) and its header saying how its ground was asked"""
    import tune_dots as TD
    b = gzip.decompress(open(like, "rb").read()); n = int.from_bytes(b[4:8], "little"); h = json.loads(b[8:8 + n]); D = TD.read(like); N = h["n"]; s = change(D, D["share"].copy()); rest = b[8 + n + -(8 + n) % 4:]; tail = N + -N % 4; h |= dict(even=even) if even else {}; hd = json.dumps(h).encode(); pad = lambda x: x + b"\0" * (-len(x) % 4)  # noqa: E731
    with gzip.open(path, "wb", 1) as f:
        f.write(pad(b"MCL1" + np.uint32(len(hd)).tobytes() + hd) + rest[:len(rest) - tail] + pad(np.where(np.isnan(s), 255, np.round(np.nan_to_num(s) * 200)).astype("u1").tobytes()))


def files(say):
    """beside(), on the made files and the made twin of ground_sheet_yard.py"""
    import ground_sheet_yard as GS
    out = {}
    with tempfile.TemporaryDirectory() as d:
        base = GS.yard(d, walks=5, high=False, seed=5); import tune_dots as TD; D0 = TD.read(base); g = GE.is_ground(D0["kind"], D0["used"]); off = (lambda F: (D0["P"][:, 2] - F.at(D0["P"])[1]) / IN)(GE.Floor(D0["P"][g])); r = np.random.default_rng(1); luck = r.random(len(off))
        set_ = lambda k, v: (lambda D, s: np.where(g & k, v, np.where(g, .9, s)))  # noqa: E731
        high, low = (np.nan_to_num(off) > 4.5) & (luck < .6), (np.nan_to_num(off) < -4.5) & (luck < .25); even = high | (np.nan_to_num(off) < -4.5) & (luck < .6); made_file(f"{d}/a.bin", base, set_(high | low, .2), ""); tw = (f"{d}/clean.npz", f"{d}/map.json")
        for nm, c in (("good", set_(even, .2)), ("none", set_(high | low, .2)), ("kerb", set_(even | (np.nan_to_num(off) < 1) & (luck < .8), .2)), ("wall", lambda D, s: np.where(np.arange(len(s)) == np.flatnonzero(~g)[5], .111, set_(even, .2)(D, s)))):
            made_file(f"{d}/b.bin", base, c, "ground-even"); L = []; out[nm] = GE.beside(("a", f"{d}/a.bin"), ("b", f"{d}/b.bin"), tw, L.append)
            if nm == "good":
                [say(x[:700]) for x in L]
        for a, b in (("b", "a"), ("a", "a")):
            try:
                GE.beside((a, f"{d}/{a}.bin"), (b, f"{d}/{b}.bin"), None, lambda x: None); raise AssertionError("two files that are no pair were read")
            except SystemExit:
                pass
    say("  " + "; ".join(f"{k}: {' '.join(f'{a} {b}' for a, b in v.items())}" for k, v in out.items())); w = out["good"]; assert w["E0"] == w["E1"] == w["E5"] == w["E6"] == w["E8"] == "HOLDS" and "FAILS" not in w.values(), w
    assert out["none"]["E1"] == "FAILS" and out["wall"]["E0"] == "FAILS" and out["kerb"]["E7"] != "HOLDS" and "FAILS" in out["kerb"].values(), out


def selftest(say=print):
    by_hand(); X, looks = yard(); P, C, w, s, e = X[:, :3], X[:, 3:6], X[:, 6].astype(int), X[:, 7].astype(int), X[:, 8] / IN; g = np.ones(len(P), bool)
    R, E = ASK.ask(P, C, w, s, looks), ASK.ask(P, C, w, s, looks, ground=g); assert all(np.array_equal(R[k], E[k]) for k in R), "the votes of today are the same to the last bit, whoever asks beside them"
    none = ASK.ask(P, C, w, s, looks, ground=~g); assert np.array_equal(ASK.evenly(none), ASK.share(R), equal_nan=True), "no ground dot, nothing else"
    half = np.arange(len(P)) % 2 == 0; H = ASK.ask(P, C, w, s, looks, ground=half); a, b, h = ASK.share(E), ASK.evenly(E), ASK.evenly(H); assert np.array_equal(h[half], b[half], equal_nan=True) and np.array_equal(h[~half], a[~half], equal_nan=True), "a dot that is not asked so keeps its share"
    assert not (np.nan_to_num(b, nan=.5) > np.nan_to_num(a, nan=.5)).any(), "only ever fainter"
    k = np.isfinite(a) & (np.abs(e) > 5); t = [100 * np.mean(v[k & (z * e > 0)] < .5) for v in (a, b) for z in (1, -1)]; say(f"  drawn yard, {len(P):,} dots: over 5 in off the truth and doubted, over / under: {t[0]:.0f} / {t[1]:.0f} in 100 -> {t[2]:.0f} / {t[3]:.0f}"); assert t[2] - t[0] < 1 and t[3] > 1.6 * t[1]
    W = {}; least, GE.LEAST = GE.LEAST, 300      # (a small yard)
    for nm, rule in (("the rule", {}), ("any ground about, however high", dict(CELLS=1, SIDES=1, CAP=9., BY=9.)), ("by lot", dict(hides=(lambda r: lambda k, F, X, up: r.random(len(X)) < .5)(np.random.default_rng(3))))):
        with other(**rule):
            L = []; W[nm] = GE.left_out(P, C, w, s, looks, g, L.append)
        say(f"  {nm}: " + ", ".join(f"{k} {v}" for k, v in W[nm][0].items()) + "; " + ", ".join(f"{k} {v:.2g}" if k == "lot_p" else f"{k} {v:.0f}" for k, v in W[nm][1].items() if k != "walks"))
        if nm == "the rule":
            [say("  " + x) for x in L]; assert max(map(len, L)) < 800, "a line is cut at 890 in the log"
    rise = {k: v[1]["low_now"] - v[1]["low_was"] for k, v in W.items()}; (a, _), (c, _), (d, _) = W.values(); assert a["E2"] == a["E4"] == a["E10"] == a["E11"] == a["E12"] == "HOLDS" and a["E3"] != "FAILS" and d["E11"] == d["E4"] == "FAILS" and rise["any ground about, however high"] > 1.5 * rise["the rule"], (W, rise)
    X, looks = yard(sunk=6.); L = []; w, n = GE.left_out(X[:, :3], X[:, 3:6], X[:, 6].astype(int), X[:, 7].astype(int), looks, np.ones(len(X), bool), L.append, lots=0); GE.LEAST = least; say(f"  the first walk 6 in low: {w}, " + ", ".join(f"{k} {n[k]:.0f}" for k in ("new_low", "over_high", "new_own", "over_own", "rise"))); assert "FAILS" in (w["E10"], w["E12"]), (w, n)
    files(say); return W


def whole(say=print):
    """surfaces.py on its own self-test's drawn walks, two of them: the word off is today; on, only the 3D file differs, and in it only ground dots' shares and which of a cube is kept; turned back, today to the byte; the print alone, today to the byte"""
    import subprocess
    import surfaces_selftest as SS
    here = os.path.dirname(os.path.abspath(__file__)); got = {}
    with tempfile.TemporaryDirectory() as d:
        a, b, lf = f"{d}/m1", f"{d}/m1-2", f"{d}/lidar-built.json"; os.makedirs(a); SS.make(a); SS.lidar_file(lf); __import__("shutil").copytree(a, b); json.dump({"ok": True, "T": {"theta": 0, "tx": 0.1, "ty": 0.1, "s": 1}, "n": 3, "worstM": 0.1}, open(f"{b}/fit.json", "w"))
        for f in sorted(x for x in os.listdir(b) if x.endswith((".rdepth", ".sdepth")))[::2]:      # (half of the second walk's pictures a tenth too near: their ground stands some 6 in over the rest's)
            z = np.fromfile(f"{b}/{f}", "<u2"); n = 2 + int(z[0]) * int(z[1]); z[2:n] = np.round(z[2:n] * .9); z.tofile(f"{b}/{f}")
        for nm, words, old in (("today", "default", ""), ("why", "default asked even-why", ""), ("on", "default asked ground-even even-why", ""), ("back", "default ground-even", "groundeven")):
            o = f"{d}/{nm}"; os.makedirs(o); q = subprocess.run([sys.executable, f"{here}/surfaces.py", a, b, "--ade", "--keep", f"{o}/surfaces-map.json", "--lidar", lf, "--cloud", f"{o}/mapcloud.bin"], capture_output=True, text=True, stdin=subprocess.DEVNULL, env={**os.environ, "SURF_STUDY": words, "TUNE_OLD": old}); assert q.returncode == 0, q.stderr[-2000:]
            import own_ground_judge as OJ
            got[nm] = (o, [x for x in q.stdout.splitlines() if "ASKED ALIKE" in x or "NEWLY DOUBTED" in x]); assert not any("not done" in x for x in got[nm][1]), got[nm][1]
        bad = {nm: OJ.same(got["today"][0], got[nm][0]) for nm in ("why", "on", "back")}; say(f"  surfaces.py on the drawn walks, what differs from today: {bad}"); [say("  " + x.strip()[:420]) for x in got["on"][1]]; assert not bad["why"] and not bad["back"] and bad["on"] in (["mapcloud.bin"],), bad
        r = GE.against(got["today"][0], got["on"][0]); say("  " + r[1]); assert r[0] == "HOLDS" and GE.against(got["today"][0], got["why"][0]) is None
        assert len(got["on"][1]) == 5 and not got["today"][1] and not got["back"][1]; assert int(re.search(r"ground dots ([0-9,]+) more are doubted", got["on"][1][-1]).group(1).replace(",", "")) > 50, "low dots newly doubted"; A, B = (GE.read(f"{got[n][0]}/mapcloud.bin") for n in ("today", "on")); assert B["even"] == "ground-even" and not A["even"]; L = []; W = GE.beside(("today", f"{got['today'][0]}/mapcloud.bin"), ("on", f"{got['on'][0]}/mapcloud.bin"), None, L.append); assert W["E0"] == "HOLDS", L


if __name__ == "__main__":
    selftest()
    if "whole" in sys.argv:
        whole()
    print("ground_even: ok")
