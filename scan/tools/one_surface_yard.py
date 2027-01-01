#!/usr/bin/env python3
"""THE MADE-UP YARDS OF ONE SURFACE (docs/TWIN-TUNING.md 6.105): they prove the code, no number of a lot.
  python -I scan/tools/one_surface_yard.py                 two yards of made-up walks whose depth errs as the real one does, filled depth with it: today's dots, the patches, and the null
  python -I scan/tools/one_surface_yard.py through         the study word through surfaces.py whole, with a lidar and without: every file the same to the byte, one file and some lines more
  BESIDE=<another commit's scan/tools>                     and that commit's files and log against this one's with the word off
  python -I scan/tools/one_surface_yard.py size            the time and the memory at the size of a real map (4,000 pictures of 72 x 128)
"""
import gzip
import json
import multiprocessing
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import asked as A  # noqa: E402
import one_surface as OS  # noqa: E402

IN = 39.37
FLOOR, WALL, PANEL, POST, BOX, SIDE, SLATS, ONCE = range(8)
STEP, PAN = .127, .0381      # m: the step's 5 in; the panel's 1.5 in
YARDS = dict(one=(.12, .015, .02, .05), two=(.10, .05, .04, .08))      # how far out: a walk, a spell, a picture, a picture's filled depth


def _lens(nx, ny, f=3.5):
    M = np.array([[f, 0, 0, 0], [0, f * nx / ny, 0, 0], [0, 0, -1.002, -.2], [0, 0, -1, 0]], float); Mi = np.linalg.inv(M); jj, ii = np.divmod(np.arange(nx * ny), nx); u, v = 2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny; o = np.ones(nx * ny)
    a, b = (np.stack([u, v, s * o, o], 1) @ Mi.T for s in (-1, 1)); return M, b[:, :3] / b[:, 3:] - a[:, :3] / a[:, 3:]


def _cam(c, aim):
    z = c - aim; z /= np.linalg.norm(z); x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); V = np.eye(4); V[:3, 0], V[:3, 1], V[:3, 2], V[:3, 3] = x, np.cross(z, x), z, c; return V


def _hit(c, d):
    """lawn with a step of 5 in at x = 1; a wall at y = 6 and one square to it at x = 6 (a corner); a panel 1.5 in thick at y = 3, and beside it slats 2.5 in wide, 5 in apart; a post of 4 in; a box 8 in before the wall; two boxes far to the side"""
    t, k = np.full(len(d), np.inf), np.zeros(len(d), int)

    def take(s, ok, K):
        nonlocal t, k
        s = np.where(ok & (s > .1), s, np.inf); w = s < t; t, k = np.where(w, s, t), np.where(w, K, k)
    with np.errstate(all="ignore"):
        for z, lo, hi in ((0., -30, 1.), (STEP, 1., 12.)):
            s = (z - c[2]) / d[:, 2]; x = c[0] + s * d[:, 0]; take(s, (x > lo) & (x < hi), FLOOR)

        def flat(y, lo, hi, top, K, more=True):
            s = (y - c[1]) / d[:, 1]; h, x = c[2] + s * d[:, 2], c[0] + s * d[:, 0]; take(s, (h > 0) & (h < top) & (x > lo) & (x < hi) & (more if more is True else more(x)), K)
        flat(6., -1, 6, 2.7, WALL); s = (6. - c[0]) / d[:, 0]; h, y = c[2] + s * d[:, 2], c[1] + s * d[:, 1]; take(s, (h > 0) & (h < 2.7) & (y > 2.5) & (y < 6), SIDE)
        for y in (3., 3. + PAN):
            flat(y, -4, -2, 1.8, PANEL); flat(y, -6, -4, 1.8, SLATS, lambda x: np.mod(x, .127) < .0635)
        flat(5.797, 3, 3.25, 2., BOX)
        for x in (-10., -14.):
            flat(0., x - .2, x + .2, .5, ONCE)
        a = d[:, 0] ** 2 + d[:, 1] ** 2; e = c[:2] - np.array([0., 3.5]); b = (e * d[:, :2]).sum(1); q = b * b - a * ((e ** 2).sum() - .05 ** 2); s = (-b - np.sqrt(q)) / a; h = c[2] + s * d[:, 2]; take(s, (q > 0) & (h > 0) & (h < 1.5), POST)
    return t, k


def walks_of(hard, seed=3, W=4, spells=16, photos=8):
    """-> looks a walk, their masks, and every cell as the map has it (filled depth too): place, camera, walk, spell, range, what it is, filled"""
    out_w, out_s, out_p, out_f = hard; main, more = np.random.default_rng(seed), np.random.default_rng(seed + 100); nx, ny = 36, 64; M, D0 = _lens(nx, ny); looks, good, rows = [], [], []; shift = []
    plan = [(w, sp) for w in range(W) for sp in range(spells)] + [(w, spells + i) for w in range(W) for i in range(3)] + [(0, spells + 3), (1, spells + 3), (0, spells + 4)]      # (the first ones draw as the design's own yards did; then the corner, and the two boxes to the side)
    for w, sp in plan:
        r = main if sp < spells else more
        if w == len(shift):
            shift.append(main.normal(0, out_w, 3) * [1, 1, .5]); looks.append([]); good.append([])
        bias = r.normal(-.01, out_s); y0, x0 = r.choice([-1., 1.2, 4.2, 8.]), r.uniform(-6, 5); r.random()
        for k in range(photos):
            if sp < spells:
                c = np.array([x0 + .35 * k * (1 if x0 < 0 else -1), y0, 1.5 + r.normal(0, .05)]); aim = np.array([c[0] + r.normal(0, 1), c[1] + (4. if y0 < 3 else -4. if y0 < 5 else -3.), r.uniform(0, 1.2)])
            elif sp < spells + 3:
                c = np.array([1.5 + .3 * k, 4.2 + .2 * (sp - spells), 1.5]); aim = np.array([7., c[1] + r.normal(0, .5), r.uniform(0, 1.2)])
            else:                    # two walks look at the one box, one spell of the first walk alone at the other
                x = -14. if sp == spells + 3 else -10.; c = np.array([x + .1 * k, -2.5, 1.5]); aim = np.array([x, 0., .25])
            V = _cam(c, aim); d = D0 @ V[:3, :3].T; d /= np.linalg.norm(d, axis=1, keepdims=True); t, kd = _hit(c, d); n = len(t); m = t * (1 + bias + out_p * r.normal()) + r.normal(0, 1, n) * (.02 + .015 * np.minimum(t, 20)); s = r.random(n) < .02 + .02 * np.minimum(t, 8)
            m = np.where(s, t * (1 + np.abs(r.normal(0, .25, n))), m); m = np.where(np.isfinite(t) & (t < 9) & (m < 12), m, 0); Vs = V.copy(); Vs[:3, 3] += shift[w]; raw = m > 0; part = r.random((ny // 4 + 1, nx // 4 + 1)).repeat(4, 0).repeat(4, 1)[:ny, :nx].ravel(); hole = raw & (part < np.clip(.25 + .07 * t, 0, .85))
            with np.errstate(invalid="ignore"):
                f = t * (1 + bias + out_f * r.normal()) + r.normal(0, 1, n) * (.05 + .03 * np.minimum(t, 20)); f = f * np.where(r.random(n) < .12, 1 + np.abs(r.normal(0, .35, n)), 1); m2 = np.where(hole, f, m); m2 = np.where(np.isfinite(m2) & (m2 < 12) & (m2 > .3), m2, 0)
            m = np.where(hole, 0, m); looks[w].append(A.look(10 * sp + k, Vs, M, nx, ny, m)); good[w].append((m > 0).reshape(ny, nx)); i = np.flatnonzero(m2 > 0); rows.append(np.c_[Vs[:3, 3] + d[i] * m2[i, None], np.repeat(Vs[None, :3, 3], len(i), 0), np.full(len(i), w), np.full(len(i), sp), m2[i], kd[i], hole[i]])
    return looks, good, np.concatenate(rows)


def cubes(P, o):
    k = np.floor(P / A.CUBE).astype(np.int64) + (1 << 20); return o[np.unique(((k[:, 0] << 42) | (k[:, 1] << 21) | k[:, 2])[o], return_index=True)[1]]


HIGHER = lambda P: 7. + .02 * P[:, 0]      # noqa: E731      (the file's heights are not the asking's)


def _one(k):
    return _ASK(k)


def dots(looks, X):
    """Today's dots: one a cube a walk, the near and the raw first; asked; one a cube of all, the best borne out. (Only where the yard is judged, or a thing one spell saw stands)"""
    X = X[((np.abs(X[:, 0]) < 7) & (X[:, 1] > -3) & (X[:, 1] < 8)) | ((X[:, 0] < -8) & (np.abs(X[:, 1]) < 1.5))]; P, C, w, s, r, k, f = X[:, :3], X[:, 3:6], X[:, 6].astype(int), X[:, 7].astype(int), X[:, 8], X[:, 9].astype(int), X[:, 10] > 0; keep = np.concatenate([np.flatnonzero(w == q)[cubes(P[w == q], np.lexsort((np.random.default_rng(q).random((w == q).sum()), -((r[w == q] < 6).astype(int) + ~f[w == q]))))] for q in range(len(looks))])
    sh = np.empty(len(keep)); part = np.argsort(X[keep, 0], kind="stable"); global _ASK; _ASK = lambda k: A.share(A.ask(P[k], C[k], w[k], s[k], looks))  # noqa: E731
    with multiprocessing.get_context("fork").Pool(4) as ex:
        sh[part] = np.concatenate(ex.map(_one, np.array_split(keep[part], 8)))
    i = cubes(P[keep], np.argsort(-np.nan_to_num(sh, nan=.5), kind="stable")); i = np.sort(i); j = keep[i]
    return dict(P=P[j] + np.c_[np.zeros((len(j), 2)), HIGHER(P[j])], z=P[j, 2], used=np.where(k[j] == FLOOR, 1, 2), kind=np.where(k[j] == FLOOR, 1, 8), rgb=np.zeros((len(j), 3), np.uint8), share=sh[i], fill=f[j].astype(int), rng=r[j], walk=w[j]), k[j]


def errors(P):
    """how far a place lies off the lawn and off the wall (m), and whether it is asked of each: within 3 ft, away from the other things"""
    x, y, z = P.T; g, w = np.where(x < 1, np.abs(z), np.abs(z - STEP)), np.abs(y - 6); ok = (np.abs(y - 6) > .7) & (np.abs(y - 3) > .7) & (y > -2) & (y < 8) & (x > -6) & (x < 5.3) & (z < .45) & (np.hypot(x, y - 3.5) > .3); on = (z > .3) & (z < 2.6) & (x > -1) & (x < 5.3) & ((x < 2.8) | (x > 3.45)); return dict(ground=(g, ok & (g < .91), (0, 1)), wall=(w, on & (w < .91), (0, 2)))


def square(P, ax):
    return np.floor(P[:, ax[0]] / A_FT).astype(int) * 1000 + np.floor(P[:, ax[1]] / A_FT).astype(int)


A_FT = .3048


def table(D, O, say, name):
    """today's bold dots, those half or more bear out, the null, the trial and the design's old rule, off the truth where the surface speaks; -> the numbers"""
    low = lambda P: P - np.c_[np.zeros((len(P), 2)), HIGHER(P)]  # noqa: E731
    P, bold, half = low(D["P"]), ~(np.nan_to_num(D["share"], nan=1.) < .4975), np.nan_to_num(D["share"]) >= .4975; Q, S = low(O["P"].astype(float)), low(O["seed"].astype(float)); d9 = np.full(len(P), 9.)
    from scipy.spatial import cKDTree
    d9, _ = cKDTree(Q).query(P); old = bold & ~((d9 < 6 / IN) | ((d9 < 12 / IN) & ~half)); arms = dict(today=P[bold], half=P[half], null=np.r_[S, P[bold & (O["dots_null"] == 0)]], trial=np.r_[Q, P[bold & (O["dots"] == 0)]], old=np.r_[Q, P[old]]); out = {}
    for z in ("wall", "ground"):
        e, k, ax = errors(Q)[z]; u, c = np.unique(square(Q, ax)[k & ((O["used"] > 1) == (z == "wall"))], return_counts=True); speaks = u[c >= 4]; e, k, _ = errors(P)[z]; k &= bold; has = np.unique(square(P, ax)[k]); res = dict(speaks=len(np.intersect1d(speaks, has)), of=len(has))
        for nm, X in arms.items():
            e, k, _ = errors(X)[z]; k &= np.isin(square(X, ax), speaks); res[nm] = (*np.percentile(e[k], (50, 80, 95)) * IN, int((e[k] > (12 if z == "wall" else 8) / IN).sum()), int(k.sum()))
        out[z] = res; say(f"  {name}, {z}, speaks on {res['speaks']} of {res['of']} squares; off the truth 50 / 80 / 95 in 100, in (and how many over {12 if z == 'wall' else 8} in): " + "; ".join(f"{nm} {v[0]:.1f} / {v[1]:.1f} / {v[2]:.1f} ({v[3]:,} of {v[4]:,})" for nm, v in res.items() if nm in arms))
    return out, arms


def heights(say=print):
    """The heights by themselves: ground that rises 20%, walks of other sizes, two of them ASIDE by other heights: a true patch lifted stands nearer the file's truth than the file's own dots, whoever made it; and a long line is cut into pieces that lose nothing"""
    r = np.random.default_rng(1); n = 60000; x, y = r.uniform(0, 15, n), r.uniform(0, 15, n); w = r.integers(0, 4, n); size, up = np.array([1.02, .98, 1.01, 1.])[w], np.array([0, 0, .9, -.4])[w]; true = .2 * x; own = true / size; gy = .2 * (np.floor(x) + .5) / size; f = own - gy + .2 * (np.floor(x / A_FT) + .5) * A_FT; z = own * size + up      # (the file: a height over the walk's 1 m ground, on the square foot's own ground; the asking: metres up from the walk's zero)
    of = np.where(w < 2, 0, w + 1); e = z + OS.Lift(np.c_[x, y, f], z, np.ones(n, bool), of)(np.c_[x, y, z], of) - true; k = (np.minimum(x, y) > 1) & (np.maximum(x, y) < 14); q = [float(np.percentile(np.abs(v[k & (w == j)]), 80)) * IN for v in (f - true, e) for j in range(4)]
    say(f"  the heights, on ground that rises 20%: off the truth at 80 in 100, in, by walk (two of them 35 in too high and 16 too low): the file's own dots {', '.join(f'{v:.1f}' for v in q[:4])}; true patches lifted {', '.join(f'{v:.1f}' for v in q[4:])}"); assert max(q[4:]) < .5 * min(q[:4])
    v = "; ".join(f"walk {i}: {i * 7919:,} things of it" for i in range(90)) + "."; c = OS.in_lines(v); assert max(map(len, c)) <= 840 and " ".join(c) == v and OS.in_lines("short") == ["short"]


def selftest(say=print):
    from scipy.spatial import cKDTree
    t0 = time.time(); log = []; heights(say)
    for name, hard in YARDS.items():
        looks, good, X = walks_of(hard); D, what = dots(looks, X); W = len(looks); log.clear(); O = OS.build(D, looks, good, [str(q) for q in range(W)], [True] * W, log.append, leave=name == "one"); assert all(len(v) < 875 for v in log), max(map(len, log)); [say("  | " + v[:420]) for v in log if name == "one" or v.startswith("the patches")]
        T, arms = table(D, O, say, f"yard {name}"); Q = O["P"].astype(float); Q[:, 2] -= HIGHER(Q); N = O["facing"]
        for z, by in (("wall", .7), ("ground", .8)):
            r = T[z]; assert r["trial"][1] <= by * r["today"][1] and r["trial"][3] <= .5 * r["today"][3], (name, z, r); assert not (r["old"][1] <= .75 * r["today"][1] and r["old"][3] <= .5 * r["today"][3]), ("the design's first rule, the good dots taken out and the far ones left bold, passes here: the test cannot see that fault", name, z, r)
        lawn = lambda V: (np.abs(V[:, 1] - 6) > .7) & (np.abs(V[:, 1] - 3) > .5) & (V[:, 2] < .45); step = lambda V, k: (np.median(V[k & (V[:, 0] > 1.15) & (V[:, 0] < 2), 2]) - np.median(V[k & (V[:, 0] > 0) & (V[:, 0] < .85), 2])) * IN; Y = arms["today"]; a, b = step(Y, lawn(Y)), step(Q, lawn(Q) & (np.abs(N[:, 2]) > .9)); say(f"  yard {name}: the step of {STEP * IN:.1f} in: today's dots {a:.1f}, the patches {b:.1f}"); assert abs(b - 5) < (.5 if name == "one" else 1.5), "a step is a step still"      # (yard two: its walks lie 5 in apart in height, and other walks looked at either side from near)
        p = (Q[:, 0] > -3.9) & (Q[:, 0] < -2.1) & (Q[:, 2] > .3) & (Q[:, 2] < 1.7) & (np.abs(Q[:, 1] - 3) < .35) & (np.abs(N[:, 1]) > .7); a, b = (np.median(Q[p & (s * N[:, 1] > 0), 1]) for s in (-1, 1)); say(f"  yard {name}: the panel of 1.5 in, seen from both sides: {(b - a) * IN:.1f} in from face to face ({int((p & (N[:, 1] < 0)).sum())} and {int((p & (N[:, 1] > 0)).sum())} patches)"); assert min((p & (N[:, 1] < 0)).sum(), (p & (N[:, 1] > 0)).sum()) > 60 and abs(b - a - PAN) < .1
        U = cKDTree(arms["trial"]); spot = lambda *a: np.array([v.ravel() for v in np.meshgrid(*a)]).T; cover = {"the box 8 in before the wall": spot((3.06, 3.125, 3.19), 5.797, np.arange(.2, 1.9, .1)), "the post": spot(0., 3.45, np.arange(.2, 1.4, .1)), "the corner": spot(5.9, 5.9, np.arange(.3, 2.2, .1)), "the slats": spot(np.arange(-5.9, -4.1, .127) + .03, 3., np.arange(.3, 1.6, .1)), "the wall": spot(np.arange(-.8, 5.5, .3), 6., np.arange(.3, 2.4, .3))}; was = cKDTree(arms["today"])  # noqa: E731
        c = {k: (np.mean(was.query(v)[0] < 6 / IN), np.mean(U.query(v)[0] < 6 / IN)) for k, v in cover.items()}; say(f"  yard {name}: a bold thing within 6 in, today and with the patches: " + ", ".join(f"{k} {100 * a:.0f}% and {100 * b:.0f}%" for k, (a, b) in c.items())); assert c["the box 8 in before the wall"][1] == 1. and all(b >= .97 * a for a, b in c.values()), c
        x = D["P"][:, 0]; once = x < -8; assert once.sum() > 300 and (O["dots"][once] == 0).all() and (O["dots_null"][once] == 0).all() and not (Q[:, 0] < -8).any() and np.isnan(D["share"][x < -12]).mean() < .8 < np.isnan(D["share"][(x < -8) & (x > -12)]).mean(), "what one spell saw, or two, is as it is today"
        off = np.isin(O["dots"], (1, 2)); assert (D["used"][off] > 0).all() and not off[np.nan_to_num(D["share"], nan=1.) < .4975].any() and not ((O["dots"] == 2) & (D["fill"] == 0) & (D["rng"] < 13 * A_FT)).any(), "a raw look from under 13 ft is never turned down"
        if name == "one":            # the walks in another order; one walk 20 in too high, its file heights right; and one not placed
            said = json.loads(str(O["said"])); assert set(said["left_out"].values()) <= {"HOLDS"}, said; o = [2, 0, 3, 1]; back = np.argsort(o); D2 = {k: np.concatenate([v[D["walk"] == q] for q in o]) for k, v in D.items()}; D2["walk"] = back[D2["walk"]]; at = np.concatenate([np.flatnonzero(D["walk"] == q) for q in o])
            O2 = OS.build(D2, [looks[q] for q in o], [good[q] for q in o], [str(q) for q in o], [True] * W, lambda *_: None, leave=False); a, b = (v["P"][np.lexsort(np.round(v["P"], 3).T)] for v in (O, O2)); assert len(a) == len(b) and cKDTree(a).query(b)[0].max() < 1e-4 and np.array_equal(O["dots"][at], O2["dots"]) and np.array_equal(O["dots_null"][at], O2["dots_null"]), "the walks shuffled, another answer"
            up = .508; tall = [[A.look(k["t"], k["V"] + np.array([[0, 0, 0, 0]] * 2 + [[0, 0, 0, up]] + [[0, 0, 0, 0]]), k["M"], k["nx"], k["ny"], k["r"]) for k in ks] if q == 3 else ks for q, ks in enumerate(looks)]; D3 = {**D, "z": D["z"] + up * (D["walk"] == 3)}; log.clear(); O3 = OS.build(D3, tall, good, list("0123"), [True] * W, log.append, leave=False); T3, _ = table(D, O3, say, "one walk 20 in too high")
            assert json.loads(str(O3["said"]))["aside"] == [False, False, False, True] and "ASIDE" in log[0] and T3["ground"]["trial"][1] <= .8 * T3["ground"]["today"][1], log[0]; assert OS.grounds(D["P"], D["z"], D["walk"], D["used"], [True, False, True, True], W)[1].tolist() == [False, True, False, False], "a walk not placed is aside whatever its ground says"
    was, OS.leave_out, log[:] = OS.leave_out, lambda *_: 1 / 0, []; O = OS.build(D, looks, good, list("0123"), [True] * 4, log.append); OS.leave_out = was; assert "T8): not done" in log[-1] and "left_out" not in json.loads(str(O["said"])) and len(O["P"]) > 500, "a print that fails takes the surface with it"
    assert OS.build({k: v[:0] for k, v in D.items()}, [[], []], [[], []], ["0", "1"], [True, True], lambda *_: None) is None, "nothing seen, nothing made"; say(f"one surface, the made-up yards: ok ({time.time() - t0:.0f} s)")


def through(say=print):
    """the study word `surface` through surfaces.py whole: on against off, off against another commit's, with a lidar and without; and what it says where it cannot be done"""
    import roof_open_yard as RY
    t0 = time.time(); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="one-surface-"); files = (*RY.FILES, "structures.json"); base = "default asked-share tops"
    try:
        RY.yard(d, ["other", "building", "turf", "tree", "sky"]); i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > 0) & (e < 30))[None] & ((n > 0) & (n < 16))[:, None]
        enc = lambda a: RY.base64.b64encode(RY.zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); json.dump(dict(v=1, cellM=RY.FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w")); os.makedirs(f"{d}/no"); open(f"{d}/no/numba.py", "w").write("raise ImportError('none here')\n")  # noqa: E731

        def make(name, study, lidar, py=here, **env):
            out = f"{d}/{name}"; os.makedirs(out); p = subprocess.run([sys.executable, f"{py}/surfaces.py", *[f"{d}/w{q}" for q in range(4)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1", **env})
            assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; raw = lambda f: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(f).read(), count=1) if f.endswith(".bin") else open(f, "rb").read()  # noqa: E731      (the 3D file says when it was made, to the second)
            return {f: raw(f"{out}/{f}") for f in sorted(os.listdir(out)) if f != "surface.npz"}, RY.plain(p.stdout + p.stderr, out), f"{out}/surface.npz"
        for lidar in (True, False):
            nm = "with a lidar" if lidar else "without"; off, on = (make(f"{v}{int(lidar)}", base + (" surface" if v == "on" else ""), lidar) for v in ("off", "on")); assert set(files) <= set(off[0]), sorted(off[0]); assert off[0] == on[0] and not os.path.exists(off[2]) and "ONE SURFACE" not in off[1], "the word changed a file"
            a, b = off[1].splitlines(), on[1].splitlines(); new = [v for v in b if v not in a]; assert [v for v in b if v in a] == a and len(new) >= 6 and all(len(v) < 890 and "ONE SURFACE, " in v for v in new) and "not made" not in " ".join(new), new
            S = dict(np.load(on[2])); head = np.load(on[2])["said"]; assert json.loads(str(head))["n"] == len(S["dots"]) == len(S["dots_null"]) and len(S["P"]) > 500 and np.isfinite(S["P"]).all() and np.isfinite(S["seed"]).all() and set(np.unique(S["used"])) <= {1, 2, 3}
            import tune_dots as TD
            D = TD.read(os.path.join(os.path.dirname(on[2]), "mapcloud.bin")); assert len(D["P"]) == len(S["dots"]), "a byte a dot of the 3D file, in its order"; from scipy.spatial import cKDTree; m = S["dots"] == 1; r = cKDTree(S["P"]).query(D["P"][m])[0]; assert m.sum() > 500 and r.max() < (6.8 / IN) + .04 and (D["used"][S["dots"] > 0] > 0).all(), (m.sum(), r.max())      # (the file's places are whole centimetres)
            at = D["P"] * 100 + S["look_cam"]; rows = np.repeat(np.arange(len(D["walks"])), [k_ for _, k_ in D["walks"]]); far = np.linalg.norm(S["look_cam"] / 100., axis=1); assert all(len(S["look_" + a]) == len(m) for a in ("range", "fill", "spell", "cam")) and S["look_spell"].min() >= 0 and set(np.unique(S["look_fill"])) <= {0, 1}, "each dot's own look (6.114)"; place = [len(np.unique(np.round(at[rows == w] / 3), axis=0)) / max(1, (rows == w).sum()) for w in np.unique(rows)]; assert np.median(np.abs(far - S["look_range"] / 10.)) < .6 and max(place) < .5, ("a dot's camera and its place are of one look: few cameras, each with many dots", np.median(np.abs(far - S["look_range"] / 10.)), place)
            say(f"  {nm}: on against off, {len(off[0])} files the same to the byte, {len(new)} lines added to the {len(a)} of the log, all under 890 characters; surface.npz: {len(S['P']):,} strong patches, and of {len(m):,} dots of the 3D file {int(m.sum()):,} merged, each within its patch's own column there too"); [say("    | " + v.strip()[:330]) for v in new] if lidar else None
            if os.environ.get("BESIDE"):
                was = make(f"was{int(lidar)}", base, lidar, os.environ["BESIDE"]); assert was[1] == off[1] and was[0] == off[0], "off is not the commit's"; say(f"  {nm}: off, against the other commit's: {len(was[0])} files and the log ({len(a)} lines) the same to the byte")
        for v, study, env in (("no numba", base + " surface", dict(PYTHONPATH=f"{d}/no{os.pathsep}{os.environ.get('PYTHONPATH', '')}")), ("the points not asked", " ".join(w_ for w_ in _default() if w_ != "asked-share") + " tops surface", {})):
            o = make(v.replace(" ", ""), study, False, **env); q = [x for x in o[1].splitlines() if "ONE SURFACE" in x]; assert len(q) == 1 and "not made" in q[0] and not os.path.exists(o[2]), (v, q); assert v != "no numba" or o[0] == off[0]; say(f"  {v}: the update goes on as ever; {q[0].strip()}")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    say(f"surface through surfaces.py: ok ({time.time() - t0:.0f} s)")


def _default():
    return re.search(r'^STUDY_DEFAULT = "([^"]*)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces.py")).read(), re.M).group(1).split()


def size(say=print, pictures=4000, W=7, nx=72, ny=128, n=3_000_000):
    """a map as large as the second lot's, made up: what the word costs beside the update. The numbers of its surface mean nothing"""
    r = np.random.default_rng(5); t0 = time.time(); M, D0 = _lens(nx, ny); tell, say = say, lambda v: tell(v, flush=True); looks, good, rows = [[] for _ in range(W)], [[] for _ in range(W)], []; walls = [(a, b) for a in range(-32, 33, 16) for b in range(-32, 33, 16)]
    for i in range(pictures):
        w = i * W // pictures; q = i % 40
        if q == 0:                   # forty pictures a stretch, a spell or two of it
            c0, a0 = r.uniform(-15, 15, 2), r.uniform(0, 2 * np.pi); shift = r.normal(0, .08, 3) * [1, 1, .5]
        c = np.array([*(c0 + .3 * q * np.array([np.cos(a0), np.sin(a0)])), 1.5]); b = a0 + r.uniform(-2, 2); V = _cam(c, c + [4 * np.cos(b), 4 * np.sin(b), r.uniform(-2.2, .3)]); d = D0 @ V[:3, :3].T; d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.full(len(d), np.inf)
        with np.errstate(all="ignore"):
            s = -c[2] / d[:, 2]; t = np.where(s > .1, s, t)
            for x, y in walls:       # five and twenty walls 8 m long, 3 m high, both ways
                if abs(x - c[0]) + abs(y - c[1]) < 20:
                    for k, o, e in ((0, 1, (x, y)), (1, 0, (y, x))):
                        s = (e[0] - c[k]) / d[:, k]; t = np.where((s > .1) & (s < t) & (np.abs(c[o] + s * d[:, o] - e[1]) < 4) & (c[2] + s * d[:, 2] < 3), s, t)
        # the depth's errors, four cells to a side alike as ARCore's own picture has them, and holes
        g = r.normal(0, 1, (ny // 4, nx // 4)).repeat(4, 0).repeat(4, 1).ravel(); m = t * (1 + r.normal(-.01, .04) + .02 * g) + r.normal(0, .004, len(t)); hole = r.random((ny // 8, nx // 8)).repeat(8, 0).repeat(8, 1).ravel() < .45; m = np.where(np.isfinite(t) & (t < 12) & ~hole, m, 0); Vs = V.copy(); Vs[:3, 3] += shift
        looks[w].append(A.look(.25 * i, Vs, M, nx, ny, m)); good[w].append((m > 0).reshape(ny, nx)); f = np.flatnonzero(m > 0); f = r.choice(f, min(len(f), n // pictures), replace=False) if len(f) else f; P = Vs[:3, 3] + d[f] * m[f, None]; up = np.abs(d[f] @ [0, 0, 1.] * t[f] + c[2]) > .05; rows.append(np.c_[P, np.full(len(f), w), m[f], up])
    X = np.concatenate(rows); X = X[np.argsort(X[:, 3], kind="stable")]; u = X[:, 5] > 0; m = len(X); D = dict(P=X[:, :3] + np.c_[np.zeros((m, 2)), HIGHER(X)], z=X[:, 2], used=np.where(u, 2, 1), kind=np.where(u, 8, 1), rgb=np.zeros((m, 3), np.uint8), share=np.where(r.random(m) < .4, np.nan, r.random(m)), fill=(r.random(m) < .4).astype(int), rng=X[:, 4], walk=X[:, 3].astype(int)); before, longest = OS.memory(), []; say(f"  made up in {time.time() - t0:.0f} s: {pictures:,} pictures of {nx} x {ny}, {W} walks, {m:,} dots; {before}"); del X, rows
    t1 = time.time(); O = OS.build(D, looks, good, [str(q) for q in range(W)], [True] * W, lambda v: (say("  | " + v), longest.append(len(v)))); say(f"  in all {(time.time() - t1) / 60:.1f} min on {os.cpu_count()} cores, the walks left out with it; {len(O['P']):,} strong patches; {OS.memory()} (before: {before})"); assert max(longest) < 872, longest


if __name__ == "__main__":
    {"through": lambda: through(), "size": lambda: size()}.get((sys.argv[1:] or [""])[0], selftest)()
