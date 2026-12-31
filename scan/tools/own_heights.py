#!/usr/bin/env python3
"""
THE 3D FILE'S DOTS AT THE HEIGHTS THEIR OWN WALK MEASURED (core session, 2026-12-31; docs/TWIN-TUNING.md 6.109 B). Bench only: a study word of surfaces.py, OFF.

A dot is written today at its height over its own walk's ground, that ground one number a square metre, put back on a pool of such numbers. Here it is written at the height its walk measured it at, less ONE number for the walk (the walks set on one
another by the ground they share), less the walk's SLOW difference from the middle of the walks (over 4 ft and more, up and down alone). It is called where the file is written, after every step that keeps or drops a dot, so no dot is lost and none is
won, and no other file changes. No lidar, no twin. IT IS NO SECOND WAY OF FIXING OR FUSING A WALK'S GROUND (public/lib/walk-ground.js is that home): like terrain_of's pool, which it stands in for in this one file, it is for the view, and hands no ground on.

  own-heights            the change
  own-heights=one        its rival: the one number a walk alone
  own-heights=against    its null: the slow difference put on, not taken off (as large a move, the wrong way)
Turned back by TUNE_OLD `ownheights`, as every study word.

  lay(...), planes(...)  what surfaces.py write_cloud calls
  python -I scan/tools/own_heights.py --selftest                   seconds
  python -I scan/tools/own_heights.py against <folder> <folder>    B0: is all the same but the heights? (solids_beside.py says it under a bench run's later maps)
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

TAG = "built things for the fused model"                           # (tune-make.sh lets lines with these words through)
# frozen in 6.109 (6), chosen on made-up yards before any run on a lot
WIDE, ROUNDS, LEAST, GIVE, ASTRAY = 4., 4, 30, .15, .5             # squares: how slow a difference is taken off; how many times over; shared squares a walk must have to be set on the others; m off that slow difference at which a square weighs a quarter; m: a part nothing tied that wanders more speaks only where nobody else stood (as terrain_of)
FAR_M, FT = 10 * .3048, .3048
ARMS = {"own-heights": "own", "own-heights=one": "one", "own-heights=against": "against"}


def arm_of(study):
    """The arm asked for, or None. A word it does not know stops the making, or a map made as today would be read as a trial"""
    w = sorted(w for w in study if w.split("=")[0] == "own-heights")
    if len(w) > 1 or w and w[0] not in ARMS:
        raise SystemExit(f"Error: {' '.join(w)}: one of {', '.join(ARMS)}")
    return ARMS[w[0]] if w else None


def middle(S):
    """The middle over the first axis of what is known there; nan where nothing is"""
    S = np.sort(S, 0); n = np.isfinite(S).sum(0); at = lambda i: np.take_along_axis(S, np.maximum(i, 0)[None], 0)[0]; return np.where(n > 0, (at((n - 1) // 2) + at(n // 2)) / 2, np.nan)  # noqa: E731


def slow(d, w):
    """d by its weights w, told over WIDE squares; where none is near, the nearest square's"""
    a, b = (ndimage.gaussian_filter(x, WIDE, truncate=5) for x in (np.where(w > 0, d, 0.) * w, w)); f = np.where(b > 2e-3, a / np.maximum(b, 1e-9), np.nan)
    return np.zeros(d.shape) if np.isnan(f).all() else f[tuple(ndimage.distance_transform_edt(np.isnan(f), return_indices=True)[1])]


def fields(V, own, arm="own"):
    """V: each part's ground on the squares, m, nan where it has none; own: which walk each part is of -> each part's one number, and its slow difference on every square"""
    n = [int(np.isfinite(v).sum()) for v in V]; order = sorted(range(len(V)), key=lambda i: -n[i]); off, mute = np.zeros(len(V)), np.zeros(len(V), bool); S, left, set_ = [V[order[0]]], order[1:], [order[0]]; C = S[0]
    while left:
        i = max(left, key=lambda i: (int((np.isfinite(V[i]) & np.isfinite(C)).sum()), n[i])); left.remove(i); d = V[i] - C; k = np.isfinite(d)
        if k.sum() >= LEAST:
            off[i] = np.median(d[k]); mute[i] = own.index(own[i]) != i and np.percentile(np.abs(d[k] - off[i]), 80) > ASTRAY
        else:      # sharing too little with any set so far: a part takes its walk's own number, a walk its middle
            p = next((j for j in set_ if own[j] == own[i]), None); off[i] = off[p] if p is not None else np.nanmedian(V[i]) - np.nanmedian(C) if n[i] and np.isfinite(C).any() else 0.
        set_.append(i); S.append(np.where(mute[i] & np.isfinite(C), np.nan, V[i] - off[i])); C = middle(np.stack(S))
    U, F = [v - o for v, o in zip(V, off)], [np.zeros(V[0].shape) for _ in V]; many = np.sum([np.isfinite(v) for v in V], 0) > 1; others = np.any([np.isfinite(v) for v, m in zip(V, mute) if not m], 0)
    for _ in range(ROUNDS if arm != "one" and len(V) > 1 else 0):
        C, now = middle(np.stack([np.where(m & others, np.nan, u) for u, m in zip(U, mute)])), []
        for i, u in enumerate(U):
            d = u - C; k = np.isfinite(d) & many
            if k.sum() < LEAST:
                now.append(u); continue
            d = np.where(k, d, 0.); f = slow(d, np.where(k, 1 / (1 + ((d - slow(d, k * 1.)) / GIVE) ** 2) ** 2, 0.)); F[i] = F[i] + f; now.append(u - f)
        U = now
    return off, F


def lay(walks, H_, i0, j0, W, H, cell, arm):
    """walks: as write_cloud has them just before it writes; H_: every dot's height as it is written today, m -> (every dot's height instead, what planes() wants, the line of the log)"""
    t0 = time.time(); P, own, V, Y, at, sq = [], [], [], [], [], []; first = []; bare = "groundparts" in os.environ.get("TUNE_OLD", "").replace(",", " ").split()
    for q, w in enumerate(walks):      # a walk, and the part of it that nothing tied to the others, by itself (surfaces.py loose_apart)
        n = len(w["e"]); first.append(sum(len(x["e"]) for x in walks[:q])); lp = w.get("loose_pics", ()); m = np.isin(np.asarray(w["pic"]), lp) if n and len(lp) and not bare else np.zeros(n, bool)
        for k in (~m, m) if 0 < m.sum() < n else (np.ones(n, bool),) if n else ():
            r = np.flatnonzero(k); e, no = (np.asarray(w[x], float)[r] / cell - z for x, z in (("e", i0), ("n", j0))); y = np.asarray(w["h"], float)[r] + np.asarray(w["gy"], float)[r]; c, o = np.floor(e).astype(np.int64), np.floor(no).astype(np.int64); g = np.flatnonzero((np.asarray(w["used"])[r] == 1) & (c >= 0) & (o >= 0) & (c < W) & (o < H) & np.isfinite(y)); key = o[g] * W + c[g]; s = np.lexsort((y[g], key)); u, st, nn = np.unique(key[s], return_index=True, return_counts=True); v = np.full(H * W, np.nan); v[u] = (y[g][s][st + (nn - 1) // 2] + y[g][s][st + nn // 2]) / 2
            P.append((q, r)); own.append(q); V.append(v.reshape(H, W)); Y.append(y); at.append((no - .5, e - .5)); sq.append((e, no))
    U = np.concatenate([np.asarray(w["used"]) for w in walks]); ground = U == 1
    if not P or not ground.any():
        raise ValueError("no dot of ground in it")
    off, F = fields(V, own, arm); sign = -1. if arm == "against" else 1.; new = np.array(H_, float); lone = np.zeros(len(new), bool)
    for i, (q, r) in enumerate(P):
        z = Y[i] - off[i] - sign * ndimage.map_coordinates(F[i], at[i], order=1, mode="nearest"); ok = np.isfinite(z); new[first[q] + r[ok]] = z[ok]
        has = np.isfinite(V[i]); away = ndimage.distance_transform_edt(~has) * cell if has.any() else np.full((H, W), 1e9); c, o = (np.clip(np.floor(x), 0, m - 1).astype(np.int64) for x, m in zip(sq[i], (W, H))); lone[first[q] + r] = away[o, c] > FAR_M
    up = float(np.median((H_ - new)[ground])); new += up; mv = np.abs(new - H_); p = lambda x, *a: " / ".join(f"{v / .0254:.1f}" for v in np.percentile(x, a)) if len(x) else "-"; sl = np.concatenate([np.abs(f[np.isfinite(v)]) for f, v in zip(F, V)])  # noqa: E731
    said = f"     THE DOTS AT THEIR OWN HEIGHTS (own-heights{'' if arm == 'own' else '=' + arm}; 6.109; {TAG}), the 3D file alone: {len(new):,} dots of {len({q for q, _ in P})} walks, none dropped; moved by {p(mv, 50, 95)} in in the middle and at 95 of 100, the {int(ground.sum()):,} of ground by {p(mv[ground], 50, 95)}, the {int(lone.sum()):,} over 10 ft from any ground dot of their own walk by {p(mv[lone], 50, 95)}; a walk's one number {p(np.abs(off - np.median(off)), 50, 100)} in off the middle one; its slow difference from the walks' middle {p(sl, 50, 80, 95)} in at 50 / 80 / 95 of its squares{'' if arm == 'own' else ', PUT ON and not taken off' if arm == 'against' else ', NOT asked for'}; {time.time() - t0:.1f} s."
    return new, (off, F, own, sign, up, i0, j0, cell), said


def planes(L, q, e, n, y):
    """An ARCore outline of walk q, at its own measured height y, laid as that walk's dots are"""
    off, F, own, sign, up, i0, j0, cell = L
    if q not in own:
        return None
    i = own.index(q); return np.asarray(y, float) - off[i] - sign * ndimage.map_coordinates(F[i], [np.asarray(n, float) / cell - j0 - .5, np.asarray(e, float) / cell - i0 - .5], order=1, mode="nearest") + up


# ---------------------------------------------------------------- B0

def cloud(path):
    """mapcloud.bin -> its header, its dots (east, north, height, cm) and everything after them as it lies"""
    import gzip
    b = gzip.open(path).read(); n = int.from_bytes(b[4:8], "little"); H = json.loads(b[8:8 + n]); at = 8 + n + -(8 + n) % 4; return H, np.frombuffer(b, "<i2", 3 * H["n"], at).reshape(-1, 3), b[at + 6 * H["n"]:]


def but_heights(a, b):
    """What differs between two 3D files but the dots' and the outlines' heights, the time of day and the mark own-heights leaves -> a list, empty where nothing does"""
    (G, P, r), (H, Q, s) = cloud(a), cloud(b); flat = lambda T: [(q, k, [v for i, v in enumerate(x) if i % 3 != 2]) for q, k, x in T["planes"]]; bad = [f"the header's {k}" for k in sorted((set(G) | set(H)) - {"at", "planes", "heights"}) if G.get(k) != H.get(k)]  # noqa: E731
    return bad + (["how many dots"] if len(P) != len(Q) else ["the dots east and north"] if (P[:, :2] != Q[:, :2]).any() else []) + ([] if r == s else ["what is kept of each dot or square"]) + ([] if flat(G) == flat(H) else ["the outlines' places"])


def against(a, b):
    """B0, the line of the bench under a map made with own-heights -> (row, word, the line), or None where it was not"""
    OJ = __import__("own_ground_judge")      # (the bench's own: the live update imports this file and never comes here, so its Python need not read that one)
    f, g = (os.path.join(d, "mapcloud.bin") for d in (a, b))
    if not (os.path.exists(f) and os.path.exists(g)) or not str((h := cloud(g))[0].get("heights", "")).startswith("own-heights"):
        return None
    bad = [x for x in OJ.same(a, b) if x != "mapcloud.bin"] + but_heights(f, g); H = cloud(f); mv = np.abs(h[1][:, 2].astype(int) - H[1][:, 2]) if len(H[1]) == len(h[1]) else np.zeros(1); w = "VOID" if bad else "HOLDS"
    return "B0", w, f"B0 of 6.109 ({TAG}), {h[0]['heights']}: beside the run's first map {'all but the heights of the dots and outlines of the 3D file is the same to the byte (' + OJ.held_files(a, b) + ')' if not bad else 'NOT THE SAME: ' + ', '.join(bad)[:400]}: {w}. {int((mv > 0).sum()):,} of {len(mv):,} dots stand at another height, by {np.percentile(mv, 50) / 2.54:.1f} / {np.percentile(mv, 95) / 2.54:.1f} in at 50 / 95 of 100."


# ---------------------------------------------------------------- self-test

def made(land, seed, walks=5, wander=4.6, noise=1.6, patch=0., reach=None, loose=False):
    """Made-up walks over a lawn 60 ft each way (land: f(east, north), ft), each wandering slowly up and down by some inches, told today's way: a number a metre, and each dot's height over it -> walks, the true height of every dot, ft"""
    r = np.random.default_rng(seed); O, T = [], []
    for q in range(walks):
        N = 9000; a, b = (0, 60) if reach is None else (reach * q, reach * q + 14); e, n = r.uniform(a, min(60, b), N), r.uniform(0, 60, N); ph = r.uniform(0, 6.28, 3); am = r.normal(0, 1, 3) * wander / 12 / 1.22; t = land(e, n)
        y = t + am[0] * np.sin(e / 12 + ph[0]) + am[1] * np.sin(n / 9 + ph[1]) + am[2] * np.sin((e + n) / 7 + ph[2]) + r.normal(0, noise / 12, N) + r.normal(0, 3); pic = (e > 30).astype(np.int64); k = np.floor(e * FT) * 1000 + np.floor(n * FT)
        if loose and q == 1:
            y = y + 2. * pic                       # half of it over a jump of the phone's tracking: 2 ft up
        if patch and q == 0:
            y = y + patch * ((e > 20) & (e < 26) & (n > 20) & (n < 26))
        u, inv = np.unique(k, return_inverse=True); inv = inv.ravel(); g = np.array([np.median(y[inv == i]) for i in range(len(u))])[inv]; O.append(dict(e=e * FT, n=n * FT, h=(y - g) * FT, gy=g * FT, used=np.where(np.abs(y - g) * FT <= .2, 1, 0), pic=pic, loose_pics=np.array([1]) if loose and q == 1 else ())); T.append(t)
    return O, np.concatenate(T)


def today(O):
    """The heights as terrain_of's pool gives them, for made-up walks that all stand on one another"""
    V = []
    for w in O:
        k = np.floor(w["n"] / FT).astype(int) * 60 + np.floor(w["e"] / FT).astype(int); v = np.full(3600, np.nan); m = w["used"] == 1; u, inv = np.unique(k[m], return_inverse=True); v[u] = [np.median(w["gy"][m][inv.ravel() == i]) for i in range(len(u))]; V.append(v)
    G = middle(np.stack([v - np.nanmedian(v - V[0]) for v in V])); G = np.where(np.isnan(G), np.nanmedian(G), G); return np.concatenate([w["h"] + G[np.floor(w["n"] / FT).astype(int) * 60 + np.floor(w["e"] / FT).astype(int)] for w in O])


def selftest(say=print):
    t0 = time.time(); off = lambda y, t, u: np.percentile(np.abs((d := (y / FT - t)[u] * 12) - np.median(d)), (50, 80, 95)); three = lambda v: "/".join(f"{x:.1f}" for x in v)  # noqa: E731
    lands = {"level": lambda e, n: 0 * e, "20% and a wall 2.5 ft high": lambda e, n: .2 * n + np.where(n > 30, 2.5, 0), "a kerb": lambda e, n: .02 * e + np.where(n > 30, .5, 0), "a terrace 8 ft wide": lambda e, n: .1 * n + np.where((n > 26) & (n < 34), 2, 0)}
    for nm, f in lands.items():
        O, T = made(f, 1); H_ = today(O); u = np.concatenate([w["used"] for w in O]) == 1; R = {a: lay(O, H_, 0, 0, 60, 60, FT, a) for a in ("own", "one", "against")}; a = off(H_, T, u); E = {k: off(v[0], T, u) for k, v in R.items()}; say(f"  {nm}: ground dots off the truth at 50/80/95, in: today {three(a)}; own-heights {three(E['own'])}, =one {three(E['one'])}, =against {three(E['against'])}")
        assert E["own"][1] < (.85 if "20%" in nm else 1.02) * a[1] and E["own"][1] < .75 * E["one"][1] and E["against"][1] > 1.2 * E["one"][1] and all(len(v[0]) == len(H_) and len(v[2]) < 890 and TAG in v[2] for v in R.values()) and abs(np.median((R["own"][0] - H_)[u])) < 1e-9, (nm, E)
        mv = {k: np.concatenate([np.ravel(x) for x in v[1][1]]) for k, v in R.items()}; assert not mv["one"].any() and np.array_equal(mv["own"], mv["against"]) and np.allclose((R["own"][0] + R["against"][0]) / 2 - R["one"][0], np.median((R["own"][0] + R["against"][0]) / 2 - R["one"][0]), atol=1e-9)      # (against moves by the same size)
    say("    | " + R["own"][2].strip())
    f = lands["20% and a wall 2.5 ft high"]; O, T = made(f, 2, patch=1.5); u = np.concatenate([w["used"] for w in O]) == 1; me = np.repeat(np.arange(5), 9000); y = lay(O, today(O), 0, 0, 60, 60, FT, "own")[0]; e, n = (np.concatenate([w[x] for w in O]) / FT for x in "en"); d = (y / FT - T) * 12; d -= np.median(d[u & (me > 0)]); assert np.percentile(np.abs(d[u & (me > 0)]), 80) < 4 and np.median(d[u & (me == 0) & (e > 20) & (e < 26) & (n > 20) & (n < 26)]) > 12, "a patch that one walk alone has 18 in wrong spoils nobody else's, and is not bent flat"
    O, T = made(f, 3, loose=True); u = np.concatenate([w["used"] for w in O]) == 1; y, L, _ = lay(O, today(O), 0, 0, 60, 60, FT, "own"); assert L[2] == [0, 1, 1, 2, 3, 4] and off(y, T, u)[1] < 4 and abs(L[0][2] - L[0][1] - .61) < .2, ("a part nothing tied is set by itself", L[0], off(y, T, u))
    # ONE WALK: its own heights, a number put on; a walk with no dot and one with no ground beside others; a dot with no ground written keeps today's height; an outline goes with its walk's dots
    O, T = made(f, 4, walks=1); y, L, s = lay(O, today(O), 0, 0, 60, 60, FT, "own"); z = y - O[0]["h"] - O[0]["gy"]; assert np.ptp(z) < 1e-9 and not L[1][0].any()
    O, T = made(f, 5, walks=3); O[1] = {k: v[:0] if isinstance(v, np.ndarray) else v for k, v in O[1].items()}; O[2]["used"] = 0 * O[2]["used"]; O[0]["gy"][5] = np.nan; H_ = np.concatenate([w["h"] for w in O]); y, L, s = lay(O, H_, 0, 0, 60, 60, FT, "own"); assert np.isfinite(y).all() and planes(L, 1, [1.], [1.], [0.]) is None
    O, T = made(f, 6); y, L, _ = lay(O, today(O), 0, 0, 60, 60, FT, "own"); q, k = 3, slice(10, 40); assert np.allclose(planes(L, q, O[q]["e"][k], O[q]["n"][k], (O[q]["h"] + O[q]["gy"])[k]), y[27000:36000][k], atol=1e-9)
    try:
        lay([dict(w, used=0 * w["used"]) for w in O], today(O), 0, 0, 60, 60, FT, "own"); raise AssertionError("a file with no ground was laid")
    except ValueError:
        pass
    assert arm_of({"tops"}) is None and [arm_of({w}) for w in ARMS] == ["own", "one", "against"]
    for w in ({"own-heights=sheet"}, {"own-heights", "own-heights=one"}):
        try:
            arm_of(w); raise AssertionError(f"taken: {w}")
        except SystemExit:
            pass
    say(f"own_heights selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif sys.argv[1:2] == ["against"] and len(sys.argv) == 4:
        print((against(*sys.argv[2:]) or ("", "", "the second map was not made with own-heights"))[2])
    else:
        raise SystemExit(__doc__)
