#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF THE STUDY WORD step-tilt (docs/TWIN-TUNING.md 6.107).
  python -I scan/tools/step_tilt_yard.py             the rule on drawn ground, then two yards through surfaces.py whole: one rising to the house, without a lidar and with, and one level (about a minute on two cores)
  python -I scan/tools/step_tilt_yard.py hand        the first part alone; ALL=1: every row of 6.107 (2), about a minute
  BESIDE=<another commit's scan/tools/surfaces.py>   and that one's files and log against this one's with the word off, to the byte
They prove the code, and no number of a lot.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import step_tilt as ST  # noqa: E402

FT = .3048
S8 = np.ones((3, 3))
Y, X = np.mgrid[0:60, 0:60]                                        # squares of a foot; the house from x = 32 on, a deck's squares from 20 to 32


# ---------------------------------------------------------------- the rule on drawn ground

def bumps(g):
    b = ndimage.gaussian_filter(g.normal(size=X.shape), 1.5); return b * .15 / b.std() + g.normal(0, .05, X.shape) + g.normal(0, .01) * (X - 20) + g.normal(0, .01) * (Y - 30)


def drawn(seed, ground, boards=None, wide=True, walks=5, rough=1., smear=0., past=0, thin=1, tiles=True):
    """Shares of a deck's squares, %: spared today, of those let go of, a step, none, cannot tell. boards: ft over the highest ground under them, level, and every walk took them for its ground; None: there are none, and a plane .9 ft up is asked. past: how much farther out the map has the deck than its boards go, ft (under 0: the boards go on under what the map calls yard). wide: the deck runs along the whole house, so the yard lies on one side. tiles: each walk's ground in cells of 1 m, its own way round, each at one height, as surfaces.py has it"""
    r = np.random.default_rng(seed); solid = X >= 32; rows = (Y >= 8) & (Y < 52) if wide else (Y >= 22) & (Y < 38); deck = (X >= 20) & ~solid & rows; real = (X >= 20 + past) & ~solid & rows; yard = ~ndimage.binary_dilation(solid | deck, S8, iterations=2); at = np.argwhere(deck)[::thin]; lev = ground[real].max() + (boards or 0); G = []
    for _ in range(walks):
        g = (np.where(real, lev, ground) if boards else ground) + rough * bumps(r); g = ndimage.gaussian_filter(g, smear) if smear else g
        if tiles:
            a, x0, y0 = r.uniform(0, 1.6), *r.uniform(0, 3.3, 2); k = np.floor((X * np.cos(a) + Y * np.sin(a) + x0) / 3.28).astype(int) * 1000 + np.floor((Y * np.cos(a) - X * np.sin(a) + y0) / 3.28).astype(int); u, j = np.unique(k, return_inverse=True); j = j.reshape(k.shape); g = np.array(ndimage.median(g, j, np.arange(len(u))))[j]
        g[solid] = np.nan; h = ndimage.gaussian_filter(r.normal(size=X.shape), 1.5); g[h > np.quantile(h, .85)] = np.nan; G.append(g)
    i = tuple(at.T); up = np.maximum(ST.ASKED_UP, (lev - ground)[i]) if boards else np.full(len(at), ST.ASKED_UP); need = ST.need_of(up); old = ST.middle([ST.mean_step(g, yard, at) for g in G]); v = ST.vote([ST.walk(g, yard, deck, at, need)[1] for g in G]); k = np.isfinite(old) & real[i]; was = old >= need; return np.array([100 * m[k].mean() for m in (was, was & (v == ST.NONE), v == ST.STEP, v == ST.NONE, v == ST.UNSURE)])


SLOPE, PAD = lambda s: s * X, lambda s: s * np.minimum(X, 18.)  # noqa: E731
FALSE = {"level": (SLOPE(0.), {}), "rising 5% to the house": (SLOPE(.05), {}), "rising 12%": (SLOPE(.12), {}), "rising 20%": (SLOPE(.2), {}), "rising 30%": (SLOPE(.3), {}), "falling 12% to the house": (SLOPE(-.12), {}), "falling 30%": (SLOPE(-.3), {}), "falling 20% along the wall": (.2 * Y, {}), "rising 20%, one walk": (SLOPE(.2), dict(walks=1)), "rising 20%, twice the bumps": (SLOPE(.2), dict(rough=2.)),
         "a patio 4 in up": (np.where(X >= 20, .33, 0.), {}), "a patio on 12%": (SLOPE(.12) + np.where(X >= 20, .33, 0.), {}), "the yard falls 30% to a level pad": (-PAD(.3), {}), "rises 30% to a level pad": (PAD(.3), {}), "a bank 3 ft high over 6 ft": (np.clip((X - 12) / 6, 0, 1) * 3, {}), "a terrace 2.5 ft up, 6 ft off": (np.where(X >= 14, 2.5, 0.), {}), "a retaining wall 2.5 ft, 1 ft off": (np.where(X >= 19, 2.5, 0.), {})}
TRUE = {**{f"{h} ft up, level": (SLOPE(0.), dict(boards=h)) for h in (1, 2, 3)}, "2 ft up, one walk": (SLOPE(0.), dict(boards=2, walks=1)), "2 ft up, twice the bumps": (SLOPE(0.), dict(boards=2, rough=2.)), "2 ft up, its edge smeared": (SLOPE(0.), dict(boards=2, smear=1.2)), "2 ft up, its edge a ramp 7 ft long": (SLOPE(0.), dict(boards=2, smear=2.)), **{f"{h} ft over ground rising {p}%": (SLOPE(p / 100), dict(boards=h)) for p in (5, 12) for h in (1, 2)}, "1 ft over ground falling 12% to the house": (SLOPE(-.12), dict(boards=1)),
        "1 ft over ground falling 12% along the wall": (.12 * Y, dict(boards=1)), **{f"{h} ft up on a pad, the yard rising {p}% to it": (PAD(p / 100), dict(boards=h)) for p in (12, 20, 30) for h in (1, 2, 3)}, "that, 30%, 1 ft up, painted 4 ft past its edge": (PAD(.3), dict(boards=1, past=4)), "that, 30%, 2 ft up, its edge smeared": (PAD(.3), dict(boards=2, smear=1.2)), "that, 30%, 1 ft up, one walk": (PAD(.3), dict(boards=1, walks=1)), **{f"{h} ft up, level, painted 4 ft short of its edge": (SLOPE(0.), dict(boards=h, past=-4)) for h in (1, 2)}, "2 ft up at the top of a terrace": (np.where(X >= 14, 2.5, 0.), dict(boards=2))}
FEW = {"1 ft up, level, painted 4 ft short of its edge", "level", "rising 12%", "rising 20%", "rising 30%", "falling 12% to the house", "the yard falls 30% to a level pad", "a retaining wall 2.5 ft, 1 ft off", "1 ft up, level", "2 ft up, level", "1 ft over ground rising 12%", "1 ft up on a pad, the yard rising 30% to it", "2 ft up on a pad, the yard rising 30% to it", "2 ft up on a pad, the yard rising 12% to it", "that, 30%, 2 ft up, its edge smeared"}


def hand(say):
    whole = bool(os.environ.get("ALL")); R = {}
    for nm, D in (("plain ground", FALSE), ("a true deck", TRUE)):
        for k, (g, kw) in D.items():
            if whole or k in FEW:
                R[nm, k] = a, b = [np.mean([drawn(s, g, wide=w, thin=1 if whole else 5, **kw) for s in range(2)], 0) for w in (True, False)]; say(f"  {nm}, {k}: the yard on one side: today spares {a[0]:.0f}%, let go of {a[1]:.0f} (a step {a[2]:.0f}, none {a[3]:.0f}, cannot tell {a[4]:.0f}); on three: {b[0]:.0f}, {b[1]:.0f} ({b[2]:.0f}, {b[3]:.0f}, {b[4]:.0f})")
    for (nm, k), v in R.items():
        for q in v:
            assert q[1] <= (100 if nm == "plain ground" else 8 if "past" in k or "short" in k else 4 if "1 ft" in k else 2) and (nm != "plain ground" or q[2] <= 10 or "retaining" in k), (nm, k, q)
    assert all(R["plain ground", k][0][1] > m * R["plain ground", k][0][0] for k, m in (("rising 12%", .5), ("rising 20%", .5), ("rising 30%", .25))) and all(q[2] > 40 for q in R["a true deck", "2 ft up, level"])
    # by hand, square by square: today's step is cloud_study.ground_step's to the last figure; a square with no ground, or a yard under 8 squares, is not asked; a yard in one line does not say how it leans across
    import cloud_study as CS
    r = np.random.default_rng(5); y, x = (np.repeat(q.ravel(), 4) for q in (Y, X)); gy = (.2 * x + r.normal(0, .1, len(x))) * FT; w = dict(e=(x + .5) * FT, n=(y + .5) * FT, h=np.zeros(len(x)), kind=np.full(len(x), 1), q=np.full(len(x), 2), used=np.ones(len(x)), gy=gy); ins = X >= 20; ins[:, 40:] = False; st = CS.ground_step([w], 0, 0, 60, 60, FT, ins); yard = ~ndimage.binary_dilation(ins, S8, iterations=2); at = np.argwhere(np.isfinite(st)); g = ST.DO.seen_ground(w, 0, 0, 60, 60, FT) / FT; assert np.allclose(ST.mean_step(g, yard, at) * FT, st[tuple(at.T)], atol=1e-6) and len(at) > 2000
    line = np.zeros((60, 60), bool); line[:, 17] = True; at = np.argwhere(ins & (Y > 20) & (Y < 40) & (X < 26)); flat, slope = (ST.word(ST.tilt(q + 0. * X, line, ins, at), np.full(len(at), ST.NEED)) for q in (0. * X, .2 * X)); assert (slope == ST.UNSURE).all() and not (flat == ST.STEP).any(); z = 0. * X; z[30, 22] = np.nan; assert np.isnan(ST.tilt(z, yard, ins, [(30, 22)])).all() and np.isnan(ST.tilt(np.where(X == 17, np.where(abs(Y - 30) < 4, 0., np.nan), np.where(X > 19, 0., np.nan)), yard, ins, [(30, 24)])).all()
    v = ST.vote([[1, 1, 1, 0, 2, 3, 1, 1], [1, 2, 0, 0, 2, 1, 1, 1], [1, 1, 0, 0, 2, 3, 3, 2], [1, 3, 0, 0, 1, 3, 3, 1]]); assert v.tolist() == [ST.NONE, ST.NONE, ST.NONE, ST.UNSEEN, ST.STEP, ST.UNSURE, ST.NONE, ST.NONE], v
    m = lambda *x, n=100: ST.m_word([0, (120, n, x[0]), *[(120, 100, k) for k in x[1:]]]); assert m(10, 5, 20, 10) == "HOLDS" and {m(11, 5, 20, 10), m(10, 6, 20, 10), m(10, 5, 21, 10), m(10, 5, 20, 11)} == {"FAILS"} and m(0, 0, 0, 0, n=99) == "NOT TOLD"
    r = np.random.default_rng(9); G = []
    for q in range(4):
        g = SLOPE(.2) + bumps(r); g[:, 45:] = np.nan; G.append(g)
    t0 = time.time(); T = ST.own_yard(G, X < 40); say(f"  the lot's own yard, a lawn that falls 20%: (asked, a step by today's, let go of) under a plane {ST.ASKED_UP} ft up {T[0]}, with made-up boards: {ST.m_said(T)}: {ST.m_word(T)}; {time.time() - t0:.1f} s"); assert T[0][1] > 50 and T[0][2] > .5 * T[0][1] and ST.m_word(T) == "HOLDS" and ST.own_yard([], X < 40)[1] == (0, 0, 0)


# ---------------------------------------------------------------- through surfaces.py

SPOTS = {1: dict(slab=(-14, 6, -10, 0), true=(14, 28, -10, 0), shut=(32, 39, -10, 0)), 0: dict(slab=(-14, 6, -10, 0), true=(14, 28, -10, 0), named=(32, 42, -8, 0))}      # (1: over the lawn that rises to the house; the same shut in between two garden walls, where what is no deck would be filled as a building's inside; and a deck whose boards both walks took for their ground)
RISE = .2                                                          # how much the first yard rises to the house, rise over run, from 14 ft off
UP = 2.                                                            # ft: the true deck's boards over the highest ground under them
FILES = ("surfaces-map.json", "mapcloud.bin", "square-tops.npz", "structures.json")


def land(e, n, falls):
    """The ground, ft: level, or rising to the house along n = 0"""
    return RISE * (np.asarray(n, float) + 14) if falls else 0. * np.asarray(n, float)


def yard(d, falls):
    """Two walks. The house's front along n = 0. `slab`: a floor plane drawn level .9 ft over the middle of plain lawn, with things here and there that the labeller names a floor; `true`: a deck, every cell of its boards named turf, the walks' own ground lying on them; `named` (level yard): a deck with its own cells"""
    import square_looks_yard as YD
    P = SPOTS[falls]; B = YD.BUILT; t = P["true"]; lev = float(land(0, 0, falls)) + UP; boxes = [(-16, 46, 0, 16, -4, 21, B), (*t, lev - .25, lev, B)]; st = lambda n: float(land(0, n, falls))  # noqa: E731
    if falls:      # (shoot() has ground that falls to the east alone: here it is steps of half a foot north, a fiftieth of an inch over the plain they make)
        boxes += [(-60, 80, n, n + .5, -9, st(n + .25), B) for n in np.arange(-40, 0, .5)]
    for x, up in ((P["slab"], st), (t, lambda n: lev), *([(P["shut"], st)] if falls else [])):      # (what makes a plane count at all today: here and there a thing the labeller names a floor, at any height)
        boxes += [(e, e + .3, n, n + .3, up(n) + .3, up(n) + 1.1, B) for e in np.arange(x[0] + .3, x[1], 2.) for n in np.arange(x[2] + .3, x[3], 2.)]
    boxes += [(*P["named"], 1.7, 2., B)] if not falls else [(e, e + .8, -10, 0, -4, st(0) + 5, B) for e in (P["shut"][0] - .9, P["shut"][1] + .1)]
    mid = lambda q: st((q[2] + q[3]) / 2)  # noqa: E731
    planes = [(P["slab"], mid(P["slab"]) + ST.ASKED_UP), (t, lev)] + ([(P["shut"], mid(P["shut"]) + ST.ASKED_UP)] if falls else [(P["named"], 2.)]); yk = ["other", "building", "turf", "tree", "sky"]; G = YD.shoot(31 + falls, boxes, walks=2, photos=120, apart=1, east=(-15, 42), off=(11, 15) if falls else (8, 12), pitch=(-45, -8), scale=.01, bump=.01)
    for q, w in enumerate(G):
        r = np.random.default_rng(q); f = f"{d}/w{q}"; YD.files(f, w, [(0, [(x[0], x[2], z), (x[1], x[2], z), (x[1], x[3], z), (x[0], x[3], z)]) for x, z in planes], yk)
        # its ground: the lawn, and the true deck's boards
        e, n = r.uniform(-30, 55, 60000), r.uniform(-34, 0, 60000); on = (e > t[0]) & (e < t[1]) & (n > t[2]) & (n < t[3]); y = np.where(on, lev, land(e, n, falls)) + w["zero"]; c = np.zeros((len(e), 6), "<f4"); c[:, 0] = np.arange(len(e)) * .004; c[:, 2], c[:, 4] = e * FT, -n * FT; c[:, 3] = y * FT + r.normal(0, .01, len(e)); c[:, 5] = y * FT; c.tofile(f"{f}/cloud-0.bin"); l = np.zeros((len(e), 4), np.uint8); l[:, 0] = 7; l.tofile(f"{f}/labels-0.bin")
        for i, k in enumerate(w["ask"]):
            p = k["V"][:3, 3] + k["r"].reshape(-1, 1) * (YD.RAYS @ k["V"][:3, :3].T); e, n, h = p[:, 0] / FT, p[:, 1] / FT, p[:, 2] / FT - w["zero"]; hit = k["r"].ravel() > 0; on = (e > t[0] - .3) & (e < t[1] + .3) & (n > t[2] - .3) & (n < 0) & (h > lev - .5); up = h - np.where(on, lev, land(e, n, falls)); built = hit & (up > .28) | hit & (n > -.05); s = (e > P["slab"][0] - .3) & ((e < t[1] + .3) | (e > SPOTS[1]["shut"][0] + .1) & (e < SPOTS[1]["shut"][1] - .1) & bool(falls)) & (n > t[2] - .3) & (n < -.3)
            floor = s | (False if falls else (e > P["named"][0] - .3) & (e < P["named"][1] + .3) & (n > P["named"][2] - .3) & (n < -.3)); F = f"{f}/key-{i:04d}"; a, y, m = (np.fromfile(F + x, np.uint8) for x in (".ade", ".yk", ".sem")); nn = hit.size; a[4:4 + nn] = np.where(built, np.where(floor, 9, 8), np.where(hit, 1, 0)); y[4:4 + nn] = np.where(hit, np.where(built, yk.index("building"), yk.index("turf")), y[4:4 + nn]); m[4:4 + nn] = np.where(hit, np.where(built, 2, 6), 0); [v.tofile(F + x) for v, x in ((a, ".ade"), (y, ".yk"), (m, ".sem"))]


def whole(say):
    import deck_own_yard as OY  # noqa: F401  (the same maker's ways: plain logs, and a map's file but for its time of day)
    import gzip
    import re

    import roof_open_yard as RO
    import square_looks_yard as YD
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="step-tilt-"); enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); raw = lambda p: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(p).read(), count=1) if p.endswith(".bin") else open(p, "rb").read()  # noqa: E731
    try:
        def make(a):
            nm, word, falls, lidar, py = a; out = f"{d}/{nm}-{falls}{lidar}"; os.makedirs(out)
            p = subprocess.run([sys.executable, py, *[f"{d}/{falls}/w{q}" for q in range(2)], "--reach", "14", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "default asked-share tops" + word, "OPENBLAS_NUM_THREADS": "1"}); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; return out, RO.plain(p.stdout + p.stderr, out)
        i0, j0, w, h = -40, -40, 110, 70; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; box = lambda q: ((e > q[0]) & (e < q[1]))[None] & ((n > q[2]) & (n < q[3]))[:, None]; k = box((-16, 46, 0, 16)); json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 60)), open(f"{d}/l.json", "w"))
        for falls in (0, 1):
            yard(f"{d}/{falls}", falls)
        ways = ((1, 0), (1, 1), (0, 1)); jobs = [(nm, word, *f, f"{here}/surfaces.py") for f in ways for nm, word in (("off", ""), ("tilt", " step-tilt"))] + ([("was", "", *f, os.environ["BESIDE"]) for f in ways] if os.environ.get("BESIDE") else [])      # (which yard, and whether the lidar's house is read)
        with ThreadPoolExecutor(2) as Q:
            R = {(j[0], *j[2:4]): r for j, r in zip(jobs, Q.map(make, jobs))}
        for falls, lidar in ways:
            (off, said), (new, told) = R["off", falls, lidar], R["tilt", falls, lidar]; nm = ("the lawn rising 20% to the house" if falls else "a level lawn") + (", the lidar's house" if lidar else ", no lidar"); A, B = (json.load(open(f"{q}/structures.json")) for q in (off, new)); a, b = (RO.sheet(q, "kinds") for q in (A, B)); w0, w3, line = ST.against(off, new); c = {q: (int((a == 5)[YD.box(v)].sum()), int((b == 5)[YD.box(v)].sum()), int(YD.box(v).sum())) for q, v in SPOTS[falls].items()}
            say(f"  {nm}: open as made today, and with step-tilt, of the squares there are: " + ", ".join(f"{q} {x} to {y} of {z}" for q, (x, y, z) in c.items())); say("    | " + line); lines = [q for q in told.splitlines() if ST.TAG in q]; [say("    | " + q.strip()) for q in lines]
            assert len(lines) == 5 + lidar and all(len(q) < 890 for q in lines + [line]), [len(q) for q in lines]; assert w0 == "HOLDS" and ((a == 4) == (b == 4)).all() and ST.against(off, off) is None, line
            q = subprocess.run([sys.executable, f"{here}/solids_beside.py", off, new], capture_output=True, text=True); assert q.stdout.splitlines()[-1].strip() == line, q.stderr
            D = dict(np.load(f"{new}/square-tops.npz")); assert {q[:5] for q in D.keys() - np.load(f"{off}/square-tops.npz").keys()} == {"tilt_"} and c["true"][0] == c["true"][1] >= .4 * c["true"][2], c
            if falls:
                assert c["slab"][0] >= 25 and c["slab"][1] <= .65 * c["slab"][0] and c["shut"][1] < c["shut"][0], c
            else:
                assert c["named"][0] == c["named"][1] >= 50 and c["slab"][0] == c["slab"][1], c
            if os.environ.get("BESIDE"):
                was, w_said = R["was", falls, lidar]; assert w_said == said and all(raw(f"{was}/{f}") == raw(f"{off}/{f}") for f in FILES), "off is not the commit's"; say(f"  {nm}: off, against the other commit's surfaces.py: {len(FILES)} files and the log ({len(said.splitlines())} lines) the same to the byte")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


def main(what="", say=print):
    t0 = time.time(); hand(say)
    if what != "hand":
        whole(say); __import__("step_tilt_judge").selftest(say)
    say(f"step-tilt selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:2])
