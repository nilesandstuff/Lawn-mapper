#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF wall_looks.py (docs/TWIN-TUNING.md 6.124): they prove the code, no number of a lot.
  selftest()          walls looked at by six walks, the near looks lost at a step that was planted: each step must give its own word, a file where looks and dots are alike the closing one, haze alone none; a broken, a wrong or a mixed-up input no word; the walk kept unread refused
  selftest("whole")   and through surfaces.py whole: the word off and on, every file and the log the same to the byte; each built dot of the file found again among the cells watched
"""
import contextlib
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

import wall_looks as WL  # noqa: E402

FT, IN = WL.FT, WL.IN
STEPS = ["in the file", "one dot a 3 in cube of its walk", "under the ground", "another walk's dot has its 3 in cube"]


def walls(n=12, long=12.5):
    """Walls that face four ways, 30 ft apart"""
    out = []
    for i in range(n):
        o = np.array([(i % 6) * 30., (i // 6) * 30.]) * FT; t = [(1, 0), (0, 1), (-1, 0), (0, -1)][i % 4]; t = np.array(t, float); out.append((o, o + t * long * FT, np.array([t[1], -t[0]])))
    return out


def write_dots(path, P, kind, used, share, walks, more=None):
    """The 3D file as surfaces.py writes it"""
    N = len(P); m = [0., 0.]; h = dict(n=N, middle=m, asked=1, over=1, seen=1, grid=dict(i0=-40, j0=-40, w=4, h=4, cellM=FT), walks=[dict(id=a, n=int(k)) for a, k in walks], **(more or {})); b = b"MCL1"; j = json.dumps(h).encode(); b += len(j).to_bytes(4, "little") + j; pad = lambda x: x + b"\0" * (-len(x) % 4)  # noqa: E731
    b = pad(b)
    for a in (np.round(P * 100).astype("<i2"), np.c_[np.zeros((N, 3)), kind].astype("u1"), used.astype("u1"), np.zeros(16, "u1"), np.zeros(16, "u1"), np.clip(P[:, 2] * 10, 0, 255).astype("u1"), np.full(N, 12, "u1"), np.where(np.isnan(share), 255, np.round(np.nan_to_num(share) * 200)).astype("u1")):
        b += pad(a.tobytes())
    open(path, "wb").write(gzip.compress(b, 1))


def made(d, ids, seed=1, rough=1.2, place=0., haze=0., names=0., far=0., high=0., crowd=0., strewn=0., rule=0., over=0., unused=0., clump=0., told=False, either=False, mix=False, copy=False):
    """A lot of 12 walls 9 ft high, each walk six photos of each from about 10 ft, three from 20, and the map's own steps in small. Planted, inches or shares:
    place: each stretch of each wall off by so much, alike for all; haze: that share of each look strewn evenly; names: as many cells again named a floor or spoken against by the phone, 14 to 24 in out; far: the photos from 20 and 33 ft so much off (with far or high there are twelve more from 20 ft); high: what stands over 6.5 ft so much off on the photos from 20 and 33 ft, and nine in ten of their cells stand there; the near ones saw none of it; crowd: one photo from 10 ft so much off to either side by turns (a wall's middle stays right, as sha7 found it), with ten times the cells of all the others; clump: the wall's own looks pile up in that share of its cubes; told: the other looks know a stray (else a dot's share says nothing); strewn: as many looks again strewn evenly, each in a cube of its own where the wall's own share theirs;
    rule: a rule of the map takes that share of what stands on the wall; over: the same of one a cube over the walks; unused: the map calls that share of it not built;
    either: what stands high is so much off on every photo, near ones too, to either side by turns; mix: half the walls have their wrong names only, the other half their far looks only; copy: the last walk saw what the first saw, and keeps no dot"""
    r = np.random.default_rng(seed); R = {k: [] for k in ("w", "pic", "e", "n", "h", "r", "kind", "phone", "q", "fill", "wall")}; pic = 0; W = walls(); off = {(i, p): r.normal(0, place) if place else 0. for i in range(len(W)) for p in range(4)}
    for i, (a, b, n) in enumerate(W):
        t = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a) / FT
        for w, _ in enumerate(ids):
            for s in range(21 if far or high else 9):
                pic += 1; rg = (10, 10, 10, 10, 10, 10, 20, 33, 33)[s] if s < 9 else 20; loud = crowd and s == 5; turn = np.where(np.arange(6000) % 2, 1, -1); odd = mix and i % 4 > 1; k = 6000 if loud else 90 if crowd else (25 if rg < 16 and not either else 60) if high else 150 if strewn > 1 else 420; u, v = r.uniform(0, L, k), r.uniform(.2, 9, k); v = np.where(r.random(k) < .9 * (rg > 16 or either), 6.5 + 2.5 * r.random(k), np.minimum(v, 6.4 * r.random(k) + .1)) if high else v; u, v = (np.floor(z * 4 * clump) / 4 / clump + w / 8 / clump / 3 + .05 + .1 * r.random(k) for z in (u, v)) if clump else (u, v); g = np.minimum(u // 4, 3).astype(int); own = np.array([off[i, p] for p in g]); own = np.sign(own) * np.maximum(np.abs(own), 0); x = own + r.normal(0, rough, k); wall = np.ones(k, bool); side = 1 if i % 2 else -1
                if loud:
                    x += crowd * turn
                if rg > 16 and not (mix and not odd):
                    x += far * side
                x = np.where((v > 6.5) & (rg > 16 or either), x + high * (turn[:k] if either else side), x); st = r.random(k) < haze; x = np.where(st, r.uniform(-58, 58, k), x); wall &= ~st; kind, phone = np.full(k, 8), np.zeros(k, int)
                if names and not odd:      # (as many again, and nearer together)
                    m = 2 * k; u, v, x = np.r_[u, r.uniform(0, L, m)], np.r_[v, r.uniform(.2, 9, m)], np.r_[x, side * names + r.normal(0, rough, m)]; kind, phone = np.r_[kind, r.choice([9, 8, 10], m, p=[0, .5, .5])], np.r_[phone, np.full(m, 3)]; wall = np.r_[wall, np.zeros(m, bool)]
                if strewn:
                    m = int(strewn * k); u, v, x = np.r_[u, r.uniform(0, L, m)], np.r_[v, r.uniform(.2, 9, m)], np.r_[x, r.uniform(-58, 58, m)]; kind, phone, wall = np.r_[kind, np.full(m, 8)], np.r_[phone, np.zeros(m, int)], np.r_[wall, np.zeros(m, bool)]
                P = a + (u * FT)[:, None] * t + (x * IN)[:, None] * n; c = len(u); [R[q].append(z) for q, z in dict(w=np.full(c, w), pic=np.full(c, pic), e=P[:, 0], n=P[:, 1], h=v * FT, r=rg * FT + r.normal(0, .1, c), kind=kind, phone=phone, q=np.full(c, 2 if rg < 19 else 1), fill=(r.random(c) < .3).astype(int), wall=wall).items()]
    R = {k: np.concatenate(v) for k, v in R.items()}; R = {k: np.concatenate([v[R["w"] < len(ids) - 1], np.full((R["w"] == 0).sum(), len(ids) - 1) if k == "w" else v[R["w"] == 0]]) for k, v in R.items()} if copy else R; N = len(R["w"]); cu = np.floor(np.c_[R["e"], R["h"], R["n"]] / WL.STEP_M).astype(np.int64) + (1 << 20); key = (cu[:, 0] << 42) | (cu[:, 1] << 21) | cu[:, 2]; out = np.ones(N, np.uint8); cube = np.unique(key, return_inverse=True)[1].ravel()
    o = np.lexsort((-R["q"],)); first = lambda k_, i: i[np.unique(k_[i], return_index=True)[1]]  # noqa: E731
    for w in range(len(ids)):
        out[first(key, o[R["w"][o] == w])] = 0
    k = (out == 0) & R["wall"] & (r.random(N) < rule); out[k] = 2
    share = np.where(R["wall"], r.uniform(.6, 1, N), r.uniform(0, .4, N)) if told else r.uniform(0, 1, N); share = np.where(copy and R["w"] == len(ids) - 1, 0., share); i = np.flatnonzero(out == 0); i = i[np.argsort(-share[i], kind="stable")]; f = first(key, i); k = np.ones(N, bool); k[f] = False; out[k & (out == 0)] = 3; k = (out == 0) & R["wall"] & (r.random(N) < over); out[k] = 3
    i = np.flatnonzero(out == 0); i = i[np.argsort(R["w"][i], kind="stable")]; row = np.full(N, -1); row[i] = np.arange(len(i)); used = np.where(R["wall"][i] & (r.random(len(i)) < unused), 0, 2); g = np.stack(np.meshgrid(np.arange(-20, 560, 2.), np.arange(-20, 360, 2.)), -1).reshape(-1, 2) * IN * 12; os.makedirs(d, exist_ok=True); m = len(i); z = np.zeros(len(g))
    wk = np.r_[R["w"][i], np.full(len(g), len(ids) - 1)]; write_dots(f"{d}/mapcloud.bin", np.r_[np.c_[R["e"][i], R["n"][i], R["h"][i]], np.c_[g, z]], np.r_[R["kind"][i], z + 1], np.r_[used, z + 1], np.r_[share[i], z + .9], [(a, (wk == q).sum()) for q, a in enumerate(ids)])
    doc = dict(steps=STEPS, walks=[dict(id=a, photos=216, high=3, placed=True) for a in ids]); np.savez(f"{d}/wall-looks.npz", doc=json.dumps(doc), **{k: R[k].astype(t) for k, t in dict(w="u1", pic="u4", e="f4", n="f4", h="f4", r="f4", kind="u1", q="u1", fill="u1", phone="u1").items()}, cube=cube.astype("u4"), out=out, row=row.astype("i4")); return d


def twin(d, n=12, lean=0., up=0.):
    """lean: how far off upright the twin stands (degrees); up: how much higher the tie's heights are than the 3D file's (m)"""
    import held_twin as HT
    import tune_clean as TC
    M = HT.frame(20, 1., (3., -5.)); a = np.radians(lean); x = np.array([[0, -.64, 0], [.64, 0, -.77], [0, .77, 0]]); M[:3, :3] = M[:3, :3] @ (np.eye(3) + np.sin(a) * x + (1 - np.cos(a)) * x @ x); c, on = HT.made_twin(d, [((a, b), n, 9 * FT, False, True) for a, b, n in walls(n)], M); z = dict(np.load(c)); g = np.stack(np.meshgrid(np.arange(-250, 750), np.arange(-700, 250)), -1).reshape(-1, 2)
    X = np.c_[(g + .5) * TC.SQ, np.zeros(len(g))][:, [0, 2, 1]] @ M[:3, :3].T + M[:3, 3]; k = (X[:, 0] > -3) & (X[:, 0] < 50) & (X[:, 1] > -3) & (X[:, 1] < 32); g = g[k]; n = len(g); o = np.zeros(n); q = (g + .5) * TC.SQ; y = -(M[2, 0] * q[:, 0] + M[2, 2] * q[:, 1] + M[2, 3]) / M[2, 1]
    J = json.load(open(on)); J["M"][11] += up; json.dump(J, open(on, "w"))
    z.update(g_ix=g[:, 0], g_iz=g[:, 1], g_y=y, g_gx=o, g_gz=o, g_lo=o, g_hi=o, g_step=o > 1, g_kind=np.full(n, TC.GROUND, "u1"), g_prov=np.full(n, 3, "u1"), g_e_rand=o, g_e_shared=o, g_judges=np.full(n, TC.BIT["ground_height"], np.uint32), g_fold=np.zeros(n, "u1"), f_e_shared=np.zeros(len(z["f_nu"]))); np.savez(c, **z); return c, on


PLANTED = [      # (what was planted, how, the word)
    ("looks and dots alike, each stretch its own 6 in off", dict(place=6., copy=True), "CLOSED"),
    ("the same, and the far looks 7 in off", dict(place=6., far=7.), "SOMEWHAT"),
    ("haze alone", dict(haze=1.), ("HAZE", "NOT TOLD")),
    ("things beside walls", dict(names=19.), WL.GROUPS[0]),
    ("far looks 18 in off", dict(far=18., ), WL.GROUPS[1]),
    ("what stands high 20 in off", dict(high=20., either=True), WL.GROUPS[2]),
    ("what stands high 20 in off, and only the far photos saw it", dict(high=20.), "TWO STEPS"),
    ("half the walls lost by what stands beside them, half by far looks", dict(names=19., far=18., mix=True), "SEVERAL STEPS"),
    ("photos that stood long before a wall, 16 in off either way", dict(crowd=16.), WL.GROUPS[3]),
    ("looks strewn, each in a cube of its own", dict(strewn=8., clump=.05), WL.GROUPS[4]),
    ("a rule that takes what stands on the wall", dict(rule=1., strewn=1.2), WL.GROUPS[5]),
    ("a wall the map calls not built", dict(unused=1., strewn=1.2), WL.GROUPS[5]),
    ("one a cube over the walks, taken badly", dict(over=1., strewn=1.2), WL.GROUPS[6]),
    ("things beside walls, which the other looks do not bear out", dict(names=19., told=True), "THE PAGE HAS IT"),
]


def refused(what, f):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except SystemExit as x:
        assert what in str(x), (what, str(x)); return
    raise AssertionError(f"not refused: {what}")


def fast(say):
    """The PEAK all at once is wall_dots_why.py's, wall by wall; and a place on the map comes back on the piece and at the distance it was put"""
    import wall_dots_why as WD
    r = np.random.default_rng(3); k = r.integers(0, 90, 20000); x = np.where(r.random(20000) < .4, r.normal(4, 1.5, 20000), r.uniform(-36, 36, 20000)); x = np.round(x, 2); u, p, m, n = WL.peaks(k, x); v, q, _, c = WD.peaks(k, x); assert np.array_equal(u, v) and np.array_equal(n, c) and np.allclose(p, q, atol=1e-5), np.abs(p - q).max(); assert np.allclose(m[:5], [np.median(x[k == a]) for a in u[:5]], atol=1e-5)
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces.py")).read(); assert tuple(int(v) for v in re.search(r"^NOT_BUILT = \(([\d, ]+)\)", src, re.M)[1].split(",")) == WL.NOT_BUILT and float(re.search(r"^BUILT_MAX_M = ([\d.]+)", src, re.M)[1]) == WL.NEAR_M, "the map's own numbers are other than those kept here"
    say("  the PEAK as wall_dots_why.py has it, and the map's own numbers as surfaces.py has them")


def one(job):
    """One planted yard, read -> what it says"""
    d, i, c, on = job; nm, k, want = PLANTED[i]; made(f"{d}/{i}/six", WL.SIX, **k); made(f"{d}/{i}/five", WL.SIX[1:], seed=2, **k); log = []; w = WL.read([c, on, f"{d}/{i}/six", f"{d}/{i}/five"], log.append, i == 0); shutil.rmtree(f"{d}/{i}")
    assert w in (want if isinstance(want, tuple) else (want,)), (nm, want, w, [v for v in log if "OTHER END" in v or "CHECK" in v or "(a) at 80" in v]); clean(log)
    assert ("kept no built dot" in "".join(log)) == bool(k.get("copy")) and (w != "TWO STEPS" or f"{WL.GROUPS[1]}, {WL.GROUPS[2]}" in "".join(log)), nm; return f"  {nm}: {w}"


def clean(log):
    assert all(len(v) < 890 for v in log) and not any(re.search(r"key-|raw-|\bnan\b|\binf\b|\d\.\d{4}", v) for v in log), [v[:300] for v in log if len(v) >= 890 or re.search(r"\bnan\b|\binf\b|\d\.\d{4}", v)][:2]


def words(d, say):
    """Each planted cause gives its own word"""
    from concurrent.futures import ProcessPoolExecutor
    c, on = twin(d + "/t")
    with ProcessPoolExecutor(3) as ex:
        for v in ex.map(one, [(d, i, c, on) for i in range(len(PLANTED))]):
            say(v)
    return c, on


def steps(say):
    """Which step one map names, by what each wins undone: the bars one by one"""
    G, f = WL.GROUPS, lambda b, led=90, told=(True,) * 7, page=np.nan: WL.step_of(np.array([*b, 0, 0, 0, 0], float), np.array([led] * 7), np.array(told), page)
    assert f((.1, .9, .2)) == (G[1], (G[1],)) and f((0, .9, .7)) == ("TWO STEPS", (G[1], G[2])) and f((0, .9, .6))[0] == G[1] and f((.3, .45, .4))[0] == "SEVERAL STEPS" and f((0, .9, 0), led=50)[0] == "SEVERAL STEPS"
    assert f((.9, 0, 0), told=(True, False, *[True] * 5)) == ("STEP NOT TOLD", (G[1],)) and f((0, .9, 0), page=.2)[0] == "THE PAGE HAS IT" and f((0, .9, 0), page=.3)[0] == G[1]; say("  a step under half, one that leads too seldom, one not told, two that win alike: none is named")


def broken(d, c, on, say):
    """What is not the thing asked for gives no word"""
    log = []; rd = lambda *more: (log.clear(), WL.read([c, on, d + "/six", d + "/five", *more], log.append, False), clean(log))[1]  # noqa: E731
    made(d + "/six", WL.SIX, far=18.); made(d + "/five", WL.SIX[1:], seed=2); assert rd() == "TURNS ON THE WALKS"
    made(d + "/five", WL.SIX[1:], seed=2, names=19.); assert rd() == "TURNS ON THE WALKS" and WL.GROUPS[0] in log[-1 - [WL.GROUPS[0] in v and "THE WORD" in v for v in log[::-1]].index(True)], "the six name one step, the five another"
    f = d + "/five/wall-looks.npz"; made(d + "/five", WL.SIX[1:], seed=2, far=18.); z = dict(np.load(f))
    for most in (12., -99.):      # (the five's near looks on a few walls only, and on none: nothing checks the six)
        np.savez(f, **{**z, "r": np.where((z["r"] < 5) & (z["e"] > most), 6., z["r"]).astype("f4")}); assert rd() == "NOT TOLD" and any("NOT TOLD." in v for v in log if "CHECK" in v), "the five cannot be told"
    made(d + "/five", WL.SIX[1:], seed=2, far=18.); z = dict(np.load(d + "/six/wall-looks.npz")); q = dict(z); k = np.flatnonzero(q["row"] >= 0)[::3]; q["row"] = q["row"].copy(); q["row"][k] = -1; np.savez(d + "/six/wall-looks.npz", **q); assert rd() == "VOID", "a third of the dots not found"
    q = {a: (v if a == "doc" else v[z["row"] < 0] if len(v) == len(z["row"]) else v) for a, v in z.items()}; np.savez(d + "/six/wall-looks.npz", **q); assert rd() == "VOID"      # (not one dot found)
    np.savez(d + "/six/wall-looks.npz", **z); made(d + "/five", WL.SIX[1:], seed=2, place=16., far=18.); assert rd() == "VOID", "near looks that are not what sha7 measured"
    made(d + "/five", WL.SIX, seed=2); refused("a map of 6 walks, not the 5", rd); made(d + "/five", (WL.NEVER, *WL.SIX[2:]), seed=2); refused("the walk kept unread is in a map", rd); os.remove(d + "/five/wall-looks.npz"); refused("without the study word", rd)
    made(d + "/five", WL.SIX[1:], seed=2); made(d + "/old", (WL.NEVER, *WL.SIX[1:3])); refused("the map old was made with the walk kept unread", lambda: rd("old=" + d + "/old"))
    W = WL.Watch()
    try:
        W.photo(f"/x/m1-{WL.NEVER}", 1); raise AssertionError("the watch took the walk kept unread")
    except SystemExit:
        pass
    say("  the six and the five apart, or naming two steps, the five not to be told, dots not found, looks that are not sha7's, a wrong map, the walk kept unread in any map: no word, or refused")


def apart(d, say):
    """6.124 (13): photos that stood somewhere, cells on their own sight lines. Planted: 5 of 18 walls seen from 17 to 19 ft only, a twin that leans, a tie whose heights start elsewhere; the walls 2.6 in off. And near looks that are haze, whose plain middle stands on the wall: no word. Each cause must come out by its own word, and none where none was planted"""
    import tune_dots as TD
    V = walls(18); off = np.random.default_rng(8).normal(0, 2.6, 18); ids = WL.SIX; N = 18

    def lot(at, shy=(), short=0., place=0., seed=1, flat=False, haze=False, ids=ids):
        r = np.random.default_rng(seed); R = {k: [] for k in ("w", "pic", "e", "n", "h", "r")}; cams = []; pic = 0
        for i, (a, b, n) in enumerate(V):
            t = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a)
            for s in range(24):
                pic += 1; go = r.uniform(17.2, 19) if i in shy else r.uniform(7, 14); far_ = i in shy; c = np.r_[a + t * r.uniform(0, L) + n * go * FT, r.uniform(4, 5.5) * FT]; k = 300; X = np.c_[a + (r.uniform(0, L, k))[:, None] * t + n * (off[i] + place) * IN, r.uniform(.3, 8.6, k) * FT]; D = X - c; q = np.linalg.norm(D, axis=1); e = (r.normal(0, 10 if far_ else 1.5) + r.normal(0, 14 if far_ else 2, k) - (short if far_ else 0)) * IN * (not flat); e = r.uniform(-50, 50, k) * IN * q / (go * FT) if haze and not far_ else e; P = c + D * ((q + e) / q)[:, None]
                [R[z].append(x) for z, x in dict(w=np.full(k, s % len(ids)), pic=np.full(k, pic), e=P[:, 0], n=P[:, 1], h=P[:, 2], r=q + e).items()]; cams.append(c)
        R = {k: np.concatenate(v) for k, v in R.items()}; o = np.argsort(R["w"], kind="stable"); R = {k: v[o] for k, v in R.items()}; m = len(o); g = np.stack(np.meshgrid(np.arange(-20, 180, 2.), np.arange(-20, 90, 2.)), -1).reshape(-1, 2) * FT; z = np.zeros(len(g)); os.makedirs(at, exist_ok=True); w = np.r_[R["w"], np.full(len(g), len(ids) - 1)]
        write_dots(f"{at}/mapcloud.bin", np.r_[np.c_[R["e"], R["n"], R["h"]], np.c_[g, z]], np.r_[np.full(m, 8), z + 1], np.r_[np.full(m, 2), z + 1], np.full(m + len(g), .9), [(a, (w == q).sum()) for q, a in enumerate(ids)]); J = dict(w="u1", pic="u4", e="f4", n="f4", h="f4", r="f4")
        np.savez(f"{at}/wall-looks.npz", doc=json.dumps(dict(steps=STEPS, walks=[dict(id=a, photos=72, high=0, placed=True) for a in ids])), **{k: R[k].astype(t) for k, t in J.items()}, kind=np.full(m, 8, "u1"), q=np.full(m, 2, "u1"), fill=np.zeros(m, "u1"), phone=np.zeros(m, "u1"), cube=np.arange(m, dtype="u4"), out=np.zeros(m, "u1"), row=np.arange(m, dtype="i4")); return np.array(cams)
    shy = (1, 4, 8, 11, 14); (c0, on0), (c1, on1) = twin(d + "/a0", N), twin(d + "/a1", N, .12, 190.); L = []
    for what, k, t, want in (("walls seen from far only, and a twin that leans", dict(shy=shy), (c1, on1), ("THE LOOKS' OWN WAY", "THE HEIGHTS")), ("the same, and the far looks 22 in short", dict(shy=shy, short=22.), (c1, on1), ("THE LOOKS' OWN WAY", "THE HEIGHTS, AND WALLS NOBODY SAW FROM NEAR")), ("the far looks alone", dict(shy=shy, short=22.), (c0, on0), ("THE LOOKS' OWN WAY", "WALLS NOBODY SAW FROM NEAR")), ("every wall seen from near", {}, (c0, on0), ("NOT TOLD", "NOT TOLD")), ("every near look 12 in out", dict(place=12.), (c0, on0), ("NOT THAT", "STILL OPEN")), ("the near looks haze, the far ones 22 in short", dict(shy=shy, short=22., haze=True), (c1, on1), ("NOT TOLD", "STILL OPEN"))):
        cams = lot(d + "/p", **k); W = WL.Feet(*t); log = []; w = WL.two_numbers((("MADE UP", d + "/p", ids),), W, log.append, best := {}); clean(log); assert w == want, (what, want, w, log)
        if not k:      # (6.127, print A: every wall seen from near, so each stands as far off as it was planted; and by the file alone, as a map without a watch is asked)
            A, V2 = best["MADE UP"], WL.best_of_file(WL.load(d + "/p", ids)[1], W); x = np.repeat(np.abs(off), np.bincount(np.unique(W.turn, return_inverse=True)[1].ravel(), W.size, 18).astype(int)); x = np.percentile(x, (50, 80, 95))
            assert A["walls"] == 18 and A["ft"] == W.size.sum() and np.abs(np.subtract(A["at"], x)).max() < .6 and np.abs(np.subtract(V2["at"], A["at"])).max() < .3 and A["holds"] and any("print A" in v and "GOES ON" in v for v in log), (A, V2, x, log[-3:]); top = (A["at"], x)
            lot(d + "/q", place=44.); V3 = WL.best_of_file(WL.load(d + "/q", ids)[1], W); assert V3["ft"] == W.size.sum() and V3["at"][0] > 36 and V3["over"] == 1, V3      # (walls that stand 44 in off are not left out for it)
        if not L:      # (the places of the photos come back, and the file put upright lies on the twin)
            K, D = WL.load(d + "/p", ids); P, O, C = WL.cameras(K, D); e = np.linalg.norm(O - cams[K["pic"] - 1], axis=1); assert C["placed"] == C["photos"] and np.nanmax(e) < .1, (C["placed"], np.nanmax(e)); E, up, across, lean = WL.upright(W, D); assert abs(up - 190) < .05 and abs(lean - .12) < .002 and abs(across - 190 * np.radians(.12) / IN) < .3 and abs(TD.held(W.T, W.M, E)["at"]["zero"]) < 1e-3, (up, lean, across)
            was, now, same = WL.eight(W, D, True), WL.eight(W, D), WL.eight(W, E); assert was["rms"] > now["rms"] + 2 and abs(now["rms"] - same["rms"]) < .05 and abs(now["shift"] - same["shift"]) < .05, (was, now, same)      # (6.126: the judge as it is now needs no such raising)
        L.append(f"{what}: {w[0]}; {w[1]}")
    lot(d + "/p", flat=True); K, D = WL.load(d + "/p", ids); O = WL.cameras(K, D)[1]; assert np.isnan(O[:, 0]).all(), "cells on a wall without thickness say a place, and there are two"
    say("  two numbers that did not agree: " + ". ".join(L) + ". A photo whose cells lie on one plane has no place")
    c = WL.ceiling(np.array([2., -9, 11, np.nan]), np.array([10, 10, 2, 9]), np.array([0, 1, 2, 3])); assert (c["ft"], c["walls"], c["over"]) == (22, 3, 0) and np.allclose(c["at"], (9, 9, 10.9)); log = []
    WL.told_best("x", dict(c), 31, True, log.append); assert "The other 9 ft have under 100 dots" in log[-1] and log[-1].endswith("GOES ON.")
    for v, want in ((10., "10.0 / 10.0 in, over 12 in 0 in 100"), (10.02, "10.02 / 10.0 in")):      # (ten is on the good side, a hair over it is not, and its figure says so)
        WL.told_best("x", WL.ceiling(np.array([v]), np.array([8]), np.array([0])), 8, True, log.append); assert want in log[-1] and log[-1].endswith("GOES ON." if v == 10 else "STOPS."), log[-1]
    WL.told_best("x", WL.ceiling(np.array([np.nan]), np.array([8]), np.array([0])), 8, True, log.append); assert log[-1].endswith("NOT TOLD, no wall has dots enough."); clean(log)
    log = []; lot(d + "/maps-m6"); lot(d + "/maps-m5", ids=ids[1:]); WL.read([c0, on0, d + "/maps-m6", d + "/maps-m5", "--best", d + "/best.json", f"m0={d}/maps-m6"], log.append); clean(log); J = json.load(open(d + "/best.json")); L2 = [v for v in log if "print A" in v]      # (the way the bench calls it: two lines under the rule and one of the live one in none, and the figures for the word)
    assert len(L2) == 3 and "m0: " in L2[2] and L2[2].endswith("In no rule.") and [J[k]["map"] for k in ("six", "five")] == ["m6", "m5"] and J["bar"] == 10 and J["six"]["holds"] is J["five"]["holds"] is True and J["six"]["ft"] == J["five"]["ft"] > 200, (L2, J)
    say(f"  print A of 6.127: 18 walls planted {top[1][0]:.1f} / {top[1][1]:.1f} / {top[1][2]:.1f} in off at 50 / 80 / 95 come back as {top[0][0]:.1f} / {top[0][1]:.1f} / {top[0][2]:.1f}")


def holed(d, c, on, say):
    """The count of holes against one counted by hand: a third of the walls has no dot that a second look confirmed; the ground drawn as one surface is as thin as it is drawn"""
    from scipy.spatial import cKDTree
    import held_twin as HT
    import tune_dots as TD
    W = WL.Feet(c, on); r = np.random.default_rng(5); P, sh, w = [], [], []
    for i, (a, b, n) in enumerate(walls()):
        k = 9000; u, v = r.random(k), r.uniform(0, 9, k) * FT; P.append(np.c_[a + (b - a) * u[:, None] + n * r.normal(0, 2 * IN, (k, 1)), v]); sh.append(np.where(i % 3 == 0, [np.nan, .2, .2][i // 3 % 3], .9) * np.ones(k)); w.append(r.integers(0, 2, k))
    g = np.stack(np.meshgrid(np.arange(-2, 180, .4), np.arange(-2, 120, .4)), -1).reshape(-1, 2) * FT; G = np.c_[g, r.normal(0, 3 * IN, len(g))]; P, sh, w, n = np.concatenate([*P, G]), np.concatenate([*sh, np.full(len(g), .9)]), np.r_[np.concatenate(w), r.integers(0, 2, len(g))], len(P) * 9000; o = np.argsort(w, kind="stable"); P, sh, w, gr = P[o], sh[o], w[o], (o >= n)
    os.makedirs(d + "/h"); write_dots(d + "/h/mapcloud.bin", P, np.where(gr, 1, 8), np.where(gr, 1, 2), sh, [("1700000000001", (w == 0).sum()), ("1700000000002", (w == 1).sum())]); D = TD.read(d + "/h/mapcloud.bin"); z = np.round(P[:, 2] * 100); z[gr] = 0; z.astype("<i2").tofile(d + "/h/h.z"); gr.astype("u1").tofile(d + "/h/h.on"); log = []; R = WL.holes("h", W, D, d + "/h", log.append)
    assert abs(R["wall"][1] - 2 / 3) < .03 and R["wall"][2] == R["wall"][1] and R["ground"][1] > .99 and 4 < R["ground_thick"][0] < 9 and R["ground_thick"][2] < .3 and 4 < R["wall_thick"][0] < 6, R; assert "UNDER IT" in log[-1] and f"{len(w):,} dots" in log[-1], log[-1]; say(f"  the holes: {100 * R['wall'][1]:.0f} in 100 of the wall kept where 67 were planted; ground {R['ground_thick'][0]:.1f} in thick, as one surface {R['ground_thick'][2]:.1f}")


def whole(say):
    """A house and a shed walked by three, one photo of them taken from 9 ft up: through surfaces.py as the bench calls it"""
    import roof_open_yard as RO
    import square_looks_yard as YD
    import tune_dots as TD
    from PIL import Image
    t0 = time.time(); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="wall-looks-"); ids = [str(1700000000001 + i) for i in range(3)]; yk = ["other", "building", "turf", "tree", "sky", "evergreen", "shrub", "plant"]
    try:
        G = YD.shoot(5, [(0, 24, 0, 12, 0, 16, YD.BUILT), (-10, -4, -2, 3, 0, 8, YD.BUILT), (28, 33, -2, 3, 0, 14, YD.TREE)], walks=3, photos=60, apart=1, east=(-8, 28), off=(4, 30), pitch=(-12, 28))
        for n, w in zip(ids, G):
            at = f"{d}/m1-{n}"; YD.files(at, w, [], yk)
            for i in range(len(w["ask"])):
                f = f"{at}/key-{i:04d}"; s = np.fromfile(f + ".sem", np.uint8); k = np.arange(4, 4 + YD.NX * YD.NY)[::11]; s[k] = np.where(s[k] == 2, 3, s[k]); s.tofile(f + ".sem"); Image.fromarray(np.full((YD.NY * 4, YD.NX * 4, 3), 120, np.uint8)).save(f + ".jpg")
        K = json.load(open(f"{d}/m1-{ids[0]}/keys-0.json")); K[5]["view"][13] += 5 * FT; json.dump(K, open(f"{d}/m1-{ids[0]}/keys-0.json", "w")); p = f"{d}/m1-{ids[0]}/track-0.bin"; T = np.fromfile(p, "<f4").reshape(-1, 10); T[5, 3] += 5 * FT; T.tofile(p)

        def make(name, study, among=ids):
            out = f"{d}/{name}"; os.makedirs(out); p = subprocess.run([sys.executable, f"{here}/surfaces.py", *[f"{d}/m1-{n}" for n in among], "--colour", "--reach", "12", "--smooth", "--ade", "--deck-label", "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"})
            if len(among) < 3:
                return p
            assert p.returncode == 0 and os.path.exists(f"{out}/mapcloud.bin"), (p.stdout + p.stderr)[-2500:]; raw = lambda f: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(f).read(), count=1) if f.endswith(".bin") else open(f, "rb").read()  # noqa: E731
            return {f: raw(f"{out}/{f}") for f in sorted(os.listdir(out)) if f != "wall-looks.npz"}, RO.plain(p.stdout + p.stderr, out)
        off, on = make("off", "default asked-share tops"), make("on", "default asked-share tops wall-looks"); assert off == on and len(off[0]) >= 4, ("the word changed something", [k for k in off[0] if off[0][k] != on[0].get(k)], [v for v in on[1].splitlines() if v not in off[1].splitlines()][:3])
        K, D = WL.load(f"{d}/on", ids); b = np.isin(D["used"], (2, 3)); got = np.isin(K["used"], (2, 3)); assert b.sum() > 2000 and got.sum() == b.sum() and len(np.unique(K["row"][got])) == b.sum() and all(m == n for m, n in K["found"]), ("the dots do not find their cells", int(b.sum()), K["found"])
        r = K["row"][got]; assert np.abs(D["P"][r][:, :2] - np.c_[K["e"][got], K["n"][got]]).max() < .0061 and (D["kind"][r] == K["kind"][got]).all() and np.abs(np.clip(np.round(K["h"][got] * 10), 0, 255) - D["over"][r]).max() <= 3, "a dot tied to another cell"      # (the height over the ground the file tells is the map's word, asked again after the cells; here it stays the photo's own, at every step)
        inn = K["out"] != 1; c = (K["w"].astype(np.int64) << 33) | K["cube"]; assert len(np.unique(c[inn])) == inn.sum() and len(np.unique(c)) >= inn.sum() > .5 * len(np.unique(c)); w = K["doc"]["walks"]; assert sum(v["high"] for v in w) == 1 and sum(v["photos"] for v in w) == 180 and .03 < K["phone"].mean() < .2 and K["r"].max() > 9 > K["r"].min() > .4, [v["high"] for v in w]
        os.rename(f"{d}/m1-{ids[1]}", f"{d}/m1-{WL.NEVER}"); p = make("never", "default wall-looks", [ids[0], WL.NEVER]); assert p.returncode and "kept unread" in p.stdout + p.stderr and not os.path.exists(f"{d}/never/mapcloud.bin"), "the walk kept unread went through"
        say(f"  through surfaces.py: off against on, {len(off[0])} files and the log ({len(off[1].splitlines())} lines) the same to the byte; {len(K['e']):,} built cells watched, {int(inn.sum()):,} left at one a cube, {int(b.sum()):,} built dots in the file and every one tied to its own cell; the walk kept unread stops it ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def selftest(*more, say=print):
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="wall-looks-") as d:
        fast(say); steps(say); c, on = words(d, say); broken(d, c, on, say); holed(d, c, on, say); apart(d, say)
    if "whole" in more:
        whole(say)
    say(f"wall_looks selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    selftest(*sys.argv[1:])
