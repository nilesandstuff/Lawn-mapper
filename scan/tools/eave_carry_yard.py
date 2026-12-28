#!/usr/bin/env python3
"""The made-up yards of eave_carry.py (docs/TWIN-TUNING.md 6.85) and its self-test: eave_edges.py's own houses, each walk's depth told on a third of each side only, with grey pictures of siding, windows and shingles; a wing in line with the eave and set back; walks out of place; a raised deck; hedges; the tool that asks nothing.
    python -I scan/tools/eave_carry.py --selftest [loud]"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_edges as EE  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN, W_, H_ = EC.FT, EC.IN, EC.W_, EC.H_
MID = dict(n=200, tour=1.15, holes=.5, smear=.7, bare=.4, wrong=.15, lab_off=2., pose=3., deg=.3)


@njit(parallel=True, cache=False)
def _shoot(C, D, Q, N, U, V, T):
    """Rays -> how far, which piece (-1 sky, -2 ground, -10 and under trunks), and where on it, ft"""
    k = len(D); r = np.full(k, 1e3); q = np.full(k, -1, np.int32); u, v = np.zeros(k), np.zeros(k)
    for i in prange(k):
        d = D[i]
        if d[2] < -1e-4:
            r[i] = -C[2] / d[2]; q[i] = -2
        for m in range(len(Q)):
            den = d[0] * N[m, 0] + d[1] * N[m, 1] + d[2] * N[m, 2]
            if abs(den) < 1e-9:
                continue
            t = ((Q[m, 0, 0] - C[0]) * N[m, 0] + (Q[m, 0, 1] - C[1]) * N[m, 1] + (Q[m, 0, 2] - C[2]) * N[m, 2]) / den
            if t < .05 or t >= r[i]:
                continue
            X, Y, Z = C[0] + t * d[0], C[1] + t * d[1], C[2] + t * d[2]; ok = True
            for e in range(4):
                f = (e + 1) % 4; ax, ay, az = Q[m, f, 0] - Q[m, e, 0], Q[m, f, 1] - Q[m, e, 1], Q[m, f, 2] - Q[m, e, 2]; bx, by, bz = X - Q[m, e, 0], Y - Q[m, e, 1], Z - Q[m, e, 2]
                if ax * ax + ay * ay + az * az > 1e-12 and (ay * bz - az * by) * N[m, 0] + (az * bx - ax * bz) * N[m, 1] + (ax * by - ay * bx) * N[m, 2] < -1e-9:
                    ok = False; break
            if ok:
                a, b, c = X - Q[m, 0, 0], Y - Q[m, 0, 1], Z - Q[m, 0, 2]; r[i] = t; q[i] = m; u[i] = (a * U[m, 0] + b * U[m, 1] + c * U[m, 2]) / FT; v[i] = (a * V[m, 0] + b * V[m, 1] + c * V[m, 2]) / FT
        a = d[0] * d[0] + d[1] * d[1]
        for m in range(len(T)):
            x, y = T[m, 0] - C[0], T[m, 1] - C[1]; w = x * x + y * y; b = d[0] * x + d[1] * y; s = b * b - a * (w - T[m, 2] ** 2)
            if w < (T[m, 2] + .05) ** 2 or s <= 0:
                continue
            t = (b - math.sqrt(s)) / max(a, 1e-9); z = C[2] + t * d[2]
            if 0 < t < r[i] and T[m, 3] < z < T[m, 4]:
                r[i] = t; q[i] = -10 - m
    return r, q, u, v


class Scene:
    def __init__(s, Y, seed=1):
        g = np.random.default_rng(seed + 900); s.Q = np.array([np.array(q[0]) for q in Y["Q"]]); s.lab, s.kind = (np.array([q[k] for q in Y["Q"]]) for k in (1, 2)); n = np.cross(s.Q[:, 1] - s.Q[:, 0], s.Q[:, 2] - s.Q[:, 0]); s.N = n / np.linalg.norm(n, axis=1)[:, None]; u = s.Q[:, 1] - s.Q[:, 0]; s.ft = np.linalg.norm(u, axis=1) / FT; s.U = u / np.linalg.norm(u, axis=1)[:, None]; s.V = np.cross(s.N, s.U); s.T = Y["T"]
        hb = g.uniform(-30, 45); s.tone = np.array([{1: 150, 2: 120, 3: 200, 4: 95, 5: 80, 6: 60, 7: 40}[k] + (hb if k == 1 else 0) + g.normal(0, 8) for k in s.kind]); s.win = np.array([(g.uniform(2, 5), g.uniform(6, 10)) for _ in s.kind])

    def cast(s, C, R, nx, ny):
        i, j = np.meshgrid((np.arange(nx) + .5) / nx * W_, (np.arange(ny) + .5) / ny * H_); D = np.stack([(i - W_ / 2) / 443, (j - H_ / 2) / 443, np.ones_like(i)], -1); D = D / np.linalg.norm(D, axis=-1, keepdims=True) @ R.T; return D, [a.reshape(ny, nx) for a in _shoot(C, np.ascontiguousarray(D.reshape(-1, 3)), s.Q, s.N, s.U, s.V, s.T)]

    def grey(s, C, R, g):
        import cv2
        from scipy.ndimage import gaussian_filter as gf
        _, (r, q, u, v) = s.cast(C, R, W_, H_); im = 225 + gf(g.normal(0, 1, q.shape), 25) * 200; im[q == -2] = 90 + gf(g.normal(0, 1, q.shape), 2)[q == -2] * 60; m = q <= -10; im[m] = 55 + ((-10 - q[m]) % 7) * 9; m = q >= 0; a, uu, vv = q[m], u[m], np.abs(v[m]); t, k = s.tone[a].astype(float), s.kind[a]; side = k == 1
        z = (vv / (5 / 12)) % 1; t += side * (z * 8 - 22 * (z < .12)); t -= (k == 4) * ((vv / .42) % 1 < .15) * 9; x, zz = (uu - s.win[a, 0]) % s.win[a, 1], vv % 9; on = side & (uu > 1) & (uu < s.ft[a] - 2); win = on & (x < 3) & (zz > 3) & (zz < 7); trim = on & (x < 3.33) & (zz > 2.67) & (zz < 7.33) & ~win; t[win] = 45; t[trim] = np.minimum(235, t[trim] + 45); im[m] = t; return np.clip(cv2.GaussianBlur(im.astype(np.float32), (0, 0), .8) + g.normal(0, 4, im.shape), 0, 255).astype(np.uint8)


def walked(Y, seed, k0=0, seen=(.33, .67), off=0., n=260, holes=.35, bare=0., wrong=.08, lab_off=1.2, pose=1., deg=.2, tour=1.6, smear=0, pics=True):
    """A walk round it as eave_edges.py's, but: the depth on the house told between these parts of each side only (None: all), each photo's turn wrong too, the whole walk laid off by so many inches, and its picture's pieces of line"""
    import edges as ED
    from scipy.ndimage import gaussian_filter as gf, minimum_filter
    S = Scene(Y); g = np.random.default_rng(seed); G = []; dr, da = np.zeros(3), np.zeros(3); s = g.uniform(0, 1); blob = lambda k: gf(g.standard_normal((128, 72)), k); o = g.normal(0, 1, 2); O = np.r_[o / np.linalg.norm(o), g.normal(0, .3)] * off * IN; ta = math.radians(g.normal(0, .35)) if off else 0.; Z = np.array([[math.cos(ta), -math.sin(ta), 0], [math.sin(ta), math.cos(ta), 0], [0, 0, 1.]])  # noqa: E731
    for i in range(n):
        a = 2 * math.pi * (s + i / n * tour); d = 14.5 + 7.5 * math.sin(i / 23. + s * 9); x, y = math.cos(a), math.sin(a); k = max(abs(x) / (20 + d), abs(y) / (14 + d)); C = np.array([x / k, 14 + y / k, 4.8 + .5 * math.sin(i / 17)]) * FT; v = np.array([np.clip(C[0] / FT, -20, 20), np.clip(C[1] / FT, 0, 28)]) * FT - C[:2]
        yaw = math.atan2(*v) + math.radians(45 * math.sin(i / 11.) + g.normal(0, 8)); p = math.radians(g.uniform(15, 38) if i // 12 % 4 == 0 else g.uniform(-22, 8)); f = np.array([math.sin(yaw) * math.cos(p), math.cos(yaw) * math.cos(p), math.sin(p)]); r = np.array([math.cos(yaw), -math.sin(yaw), 0]); R = np.stack([r, np.cross(f, r), f], 1); D, (z, q, _, _) = S.cast(C, R, 72, 128)
        l = np.full(q.shape, 4, np.uint8); l[q == -2] = 5; l[q <= -10] = 2; m = q >= 0; l[m] = S.lab[q[m]]; kd = np.zeros(q.shape, np.uint8); kd[m] = S.kind[q[m]]; X = (C + z[..., None] * D) / FT; z = np.minimum(z, 60.); z = gf(minimum_filter(z, 3), smear * .8) if smear else z; b = blob(2.); m = blob(1.8); z = z * (1 + .012 * b / b.std()); F = np.where((z < 20) & (m > np.quantile(m, holes)), z, 0); m = blob(3.) if bare else None; F = np.where(np.isin(kd, (2, 3)) & (m < np.quantile(m, bare)), 0, F) if bare else F  # noqa: E741
        if seen is not None:
            u = np.where(np.minimum(np.abs(X[..., 1]), np.abs(X[..., 1] - 28)) < np.minimum(np.abs(X[..., 0] + 20), np.abs(X[..., 0] - 20)), (X[..., 0] + 20) / 40, X[..., 1] / 28); F = np.where((l == 1) & ~((u > seen[0]) & (u < seen[1])), 0, F)
        a, b = blob(4.), blob(4.); a, b = a * lab_off / a.std(), b * lab_off / b.std(); jj, ii = np.meshgrid(np.arange(128), np.arange(72), indexing="ij"); L = l[np.clip(np.round(jj + a), 0, 127).astype(int), np.clip(np.round(ii + b), 0, 71).astype(int)].copy(); m = blob(6.); L[m > np.quantile(m, 1 - wrong)] = g.choice([0, 1, 2, 4])
        dr = .97 * dr + g.normal(0, pose * .25 * IN, 3); da = .9 * da + g.normal(0, math.radians(deg) * .436, 3); im = S.grey(C, R, g) if pics else None; u, _, v = np.linalg.svd(Z @ (np.eye(3) + np.array([[0, -da[2], da[1]], [da[2], 0, -da[0]], [-da[1], da[0], 0]])) @ R)
        G.append(EE.photo(Z @ (C + dr) + O, u @ v, EE.LENS, EE.PW, EE.PH, F.astype(np.float32), L, float(i + k0), f"k{k0 + i}")); G[-1].update(L=L, F=F, im=im, S=ED.segs(im)[0] if pics else np.zeros((0, 4)))
    return G


def yard_of(kind, seed):
    """mid | jog (a wing as high as the house and in line with it, set back 2.5 ft) | deck (two storeys, a deck 9 ft up along two walls) | none (hedges)"""
    if kind == "jog":
        Y = EE.yard(seed); g = np.random.default_rng(seed + 5); o = g.uniform(1, 2); (q1, e1), (q2, e2) = EE.house(-20, 0, 22, 28, 8.4, o, .6, .42), EE.house(2, 2.5, 18, 23, 8.4, o, .6, .42); return dict(Y, Q=q1 + q2 + [q for q in Y["Q"] if q[2] == 5], E=e1 + e2)
    if kind == "deck":
        Y = EE.yard(seed, 2); q, D = EE.quad, []
        for y0, y1 in ((28.02, 38), (-.02, -10)):
            D += [(q((-16, y0, z), (12, y0, z), (12, y1, z), (-16, y1, z)), 6, 5) for z in (8.6, 9.4)] + [(q((-16, y1, 8.6), (12, y1, 8.6), (12, y1, 12.4), (-16, y1, 12.4)), 6, 5)] + [(q((x, y0, 8.6), (x, y1, 8.6), (x, y1, 9.4), (x, y0, 9.4)), 6, 5) for x in (-16, 12)]
        return dict(Y, Q=Y["Q"] + D)
    return EE.yard(seed, what="none" if kind == "none" else "house")


def true_of(Y, P):
    """Each place -> ft off the nearest true edge, ft past its end, which edge, ft along it"""
    O = []
    for x in P:
        q = []
        for i, (a, b, *_) in enumerate(Y["E"]):
            m = np.linalg.norm(b - a); d = (b - a) / m; u = (x - a) @ d; q.append((np.linalg.norm(x - a - u * d) / FT, max(0, -u, u - m) / FT, i, u / FT))
        by = [z for z in q if z[1] <= .5]; O.append(min(by, key=lambda z: z[0]) if by and min(by)[0] < 1.5 else min(q, key=lambda z: z[0] + z[1], default=(99., 99., -1, 0.)))
    return np.array(O).reshape(-1, 4)


def right(Y, P):
    t = true_of(Y, P); ok = (t[:, 0] < 1.5) & (t[:, 1] <= .5); return int(ok.sum()), int((~ok).sum()), {(int(i), int(u)) for i, u in t[ok][:, 2:]}


def made_up(kind, seed, pics=True):
    """Four walks of a yard, laid 0, 4, 8 and 12 in off, their depth told on other parts -> the yard, the walks' photos, their lines by eave_edges.py's search, their edge points"""
    Y = yard_of(kind, seed); Gs, L, E = [], [], []
    for w in range(4):
        G = walked(Y, seed + 1000 + 37 * w, 1000 * w, None if kind == "none" else [(.33, .67), (0, .3), (.5, .85), (.33, .67)][w], [0, 4, 8, 12][w], pics=pics, **MID); e, X, _, _ = EE.searched(G, lambda q: np.zeros(len(q)), EE.Asker(G)) if pics else (None, [], 0, 0); Gs.append(G); E.append(e); L += [(w, x) for x in X if x["name"] == 1 and x["hang"] >= EE.HANG and not x["on"].all()]
    return Y, Gs, L, E


def tried(Y, Gs, L, E, blind=False, twin=None):
    """A through its own steps -> its numbers, the word, ft right and wrong of what was put down, and the true ft covered by depth and by both"""
    V = EC.Eyes(sum(Gs, []), np.repeat(range(len(Gs)), [len(g) for g in Gs])); n = np.r_[0, np.cumsum([len(g) for g in Gs])]; r, R = EC.judged_a(V, L, {w: (E[w], np.arange(n[w], n[w + 1])) for w in range(len(Gs))}, L, blind); P = [EC.points(x, y["f"]) for (_, x), y in zip(L, R)]; C, _ = EE.footing([(w, True, [dict(x, feet=y["f"], P=p, on=np.zeros(len(p), bool))]) for (w, x), y, p in zip(L, R, P) if len(p)]); F, _ = EE.footing([(w, True, [x]) for w, x in L]); r["carried"] = int(EE.once(C, ~EC.same_edge(C, C["roof"], F, F["roof"])).sum()) if len(C["Q"]) else 0
    a, b, hit = right(Y, np.concatenate([*P, np.zeros((0, 3))])); had = right(Y, np.concatenate([*(x["P"] for _, x in L), np.zeros((0, 3))]))[2]; return r, EC.rule_a(r), a, b, len(had), len(had | hit), R


def walls_given(seed):
    """The house's four walls, whole and some 3.5 in out of place"""
    g = np.random.default_rng(seed); O = []
    for c, T, N, half in (((0, 0), (1, 0), (0, -1), 21), ((0, 28), (1, 0), (0, 1), 21), ((-20, 14), (0, 1), (-1, 0), 15), ((20, 14), (0, 1), (1, 0), 15)):
        N = np.array(N, float); O.append((np.r_[np.array(c) * FT + N * g.normal(0, 3.5) * IN, 0.], np.array(T, float), N, (np.arange(-half, half) + .5) * FT))
    return O


def tried_b(Y, Gs, L, seed):
    r, F, alone = EC.judged_b([EC.Eyes(g, np.zeros(len(g))) for g in Gs], walls_given(seed), [x for _, x in L]); k = F["once"]; r["ask"] = 136; return r, *right(Y, np.c_[F["Q"], F["z"]][k])[:2], alone


def laid_off(Gs, seed, inches):
    g = np.random.default_rng(seed); O = []
    for G, c in zip(Gs, inches):
        v = g.normal(0, 1, 2); O.append([dict(p, C=p["C"] + np.r_[v / np.linalg.norm(v) * c * IN, 0.]) for p in G])
    return O


def told(r):
    return f"kinked {r['kinked']:.0f}, lines moved {r['moved']:.0f}, photos {r['photos']:.0f} of {r['put']}; hidden back {r['back']} of {r['hid']} (moved {r['back_moved']:.0f}); another walk's line {[round(v, 1) for v in r['vs']] if r['vs'] else None} in at {r['vs_ft']} ft"


def shown(J):
    """Every piece a photo is said to bear is before it and in its picture -> how many there are"""
    import eave_look as EL
    n = 0
    for p in J["photos"]:
        for k in p["on"]:
            n += 1; assert EL.stroke(p["cam"], *map(np.array, J["edges"][k]["ends"])) is not None, "a photo said to show a piece that is not in it"
    return n


def kept(Y, Gs, L, R, seed, d):
    """What a run keeps of A and B, on the yard itself: the pieces lie on true edges, foot for foot"""
    V, Vs, W = EC.Eyes(sum(Gs, []), np.repeat(range(len(Gs)), [len(g) for g in Gs])), [EC.Eyes(g, np.zeros(len(g))) for g in Gs], walls_given(seed); F, _ = EC.by_names(Vs, W); f = f"{d}/eave-carry-k1.json"; EC.keep(f, dict(v=1, tool="carry", word="-", void=[], walks=["1", "2", "3", "4"]), V, [(w, x, y) for (w, x), y in zip(L, R)], F, [], Vs, W); J = json.load(open(f)); ft = lambda k: sum(np.linalg.norm(np.subtract(*e["ends"])) / FT for e in J["edges"] if e["kind"] in k); assert shown(J) > 100 and abs(ft(("depth",)) - sum(len(x["feet"]) for _, x in L)) < 1 and abs(ft(("carried", "between")) - sum(len(y["f"]) for y in R)) < 1 and abs(ft(("names", "deck")) - (F["once"] | F["deck"]).sum()) < 1 and len(J["stops"]) == 2 * sum(y["borne"] for y in R)  # noqa: E731
    P = {k: right(Y, [np.mean(e["ends"], 0) for e in J["edges"] if e["kind"] == k])[:2] for k in ("depth", "carried", "names")}; assert all(a >= 4 * b and a for a, b in P.values()), P; import eave_look as EL; q = []; EL.main(["draw", f, d], q.append); assert "by names alone 0" not in "".join(q) and "carried on 0" not in "".join(q), q; return P


class _Found(Exception):
    pass


def on_files(d, say):
    """The whole of `run` on files as the store leaves them: the very folder eave_edges.py's own test makes (a walk laid and one the reference put, each with a turn, a shift, a size and a height of its own; the clean twin, the lidar's roofs)"""
    import shutil
    kept = []; was = EE.main

    def catch(a, _):
        kept.append(a); raise _Found
    EE.main = catch
    try:
        EE.on_files(d, lambda s: None)
    except _Found:
        pass
    finally:
        EE.main = was
    a = kept[0]; log = []

    def go(a):
        import re
        log.clear(); EV.STANDS.clear(); EC.main(a, lambda s: (log.append(s), say("    " + s))); s = "\n".join(log); assert all(len(v) < 890 for v in log) and not re.search(r"key-|\d\.\d{4}|raw-", s), "a line of the log too long, or with what it may not hold"; return json.load(open(a[1])), s
    J, s = go(a); r, b = J["numbers"]; Y = EE.yard(5); up = np.array([0, 0, 200.]); q = [np.array(e["ends"]) - up for e in J["edges"] if e["kind"] in ("depth", "carried")]; t = true_of(Y, np.concatenate(q)); assert r["known"] >= 30 and r["borne"] >= 40 and r["put"] >= 40 and np.median(t[:, 0]) < .6 and np.percentile(t[:, 0], 80) < 1.3, (r, t[:, 0].round(1)); assert "over 1 pieces of building wall" in s and "THE WHOLE" in s and "GUTTERS" in s and "LIDAR'S ROOF EDGE" in s and J["word"].startswith("A "), s
    assert shown(J) > 60 and len(J["photos"]) > 40; import eave_look as EL; os.makedirs(f"{d}/carry", exist_ok=True); shutil.copy(a[1], f"{d}/eave-carry-t1.json"); q = []; EL.main(["draw", f"{d}/eave-carry-t1.json", f"{d}/carry"], q.append); D = [json.load(open(f"{d}/carry/{w}/edgelook-carry.json")) for w in os.listdir(f"{d}/carry")]; k = [x["kind"] for v in D for p in v["photos"] for x in p["shapes"]]; assert D and all(v["tool"] == "carry" and 5 <= len(v["photos"]) <= 40 for v in D) and "placed" in k and not any("key-" in v for v in q), (q, set(k))
    # a walk with no mended depth has no line of its own and its names speak all the same; with no names either, all is VOID
    i = [j for j, v in enumerate(a) if v == "--walk"]; e = list(a); e[i[0] + 3] = "-"; J2, s = go(e); assert not J2["void"] and "asked for their names alone" in s and J2["numbers"][0]["known"] >= 30
    for w in i:
        for f in __import__("glob").glob(f"{a[w + 1]}/*.yk"):
            os.remove(f)
    for w in i:
        e[w + 3] = "-"
    J, s = go(e); assert J["word"] == "VOID" and "STOP" not in s, s


def selftest(which="", say=EE.say):
    import tempfile
    t0 = time.time(); at = lambda: f"({time.time() - t0:.0f} s)"; loud = say if which == "loud" else lambda s: None  # noqa: E731
    A = dict(known=20, borne=10, put=30, carried=25, kinked=10, moved=10, photos=10, hid=16, back=8, back_moved=2, place=[4, 8, 4, 8], vs_ft=15, vs=[8, 14, 6, 12], twin=(3, 20, 12, 12))
    for ch, w in (({}, "GO"), (dict(known=19), "NOT TOLD"), (dict(hid=14), "NOT TOLD"), (dict(carried=24), "BETWEEN"), (dict(carried=9), "STOP"), (dict(borne=9), "BETWEEN"), (dict(borne=6), "STOP"), (dict(kinked=10.1), "BETWEEN"), (dict(kinked=20), "STOP"), (dict(moved=20), "STOP"), (dict(photos=19), "BETWEEN"), (dict(photos=20), "STOP"), (dict(back=7), "BETWEEN"), (dict(back=3), "STOP"), (dict(back_moved=3), "BETWEEN"), (dict(place=[4, 8.1, 1, 1]), "BETWEEN"), (dict(vs=[8.1, 9, 1, 1]), "BETWEEN"), (dict(vs_ft=14), "BETWEEN"), (dict(twin=(3, 20, 13, 1)), "BETWEEN"), (dict(twin=(2, 50, 40, 1)), "GO"), (dict(twin=None), "GO")):
        assert EC.rule_a(A | ch)[0] == w, (ch, EC.rule_a(A | ch))
    assert "next eave" in EC.rule_a(A | dict(vs_ft=14))[1][0] and EC.rule_a(A | dict(vs=[12, 20, 10, 15]), True)[0] == "GO"; B = dict(ask=80, agreed=20, moved=6, vs_ft=15, vs_walls=3, vs=[8, 14, 6, 12])
    for ch, w in (({}, "GO"), (dict(ask=79, agreed=0), "NOT TOLD"), (dict(agreed=4), "STOP"), (dict(agreed=19), "BETWEEN"), (dict(moved=7), "BETWEEN"), (dict(moved=14), "STOP"), (dict(vs_ft=14), "BETWEEN"), (dict(vs_walls=2), "BETWEEN"), (dict(vs=[1, 1, 7, 1]), "BETWEEN")):
        assert EC.rule_b(B | ch)[0] == w, (ch, EC.rule_b(B | ch))
    for kind, seed in (("mid", 6), ("jog", 5)):
        Y, Gs, L, E = made_up(kind, seed); r, word, ok, no, had, all_, R = tried(Y, Gs, L, E); say(f"  {kind}, four walks: {len(L)} known lines; true edge covered by depth {had} ft, then {all_}; put down {ok} right, {no} wrong; {told(r)}. A: {word} {at()}")
        if kind == "jog":
            assert no <= (ok + no) / 5 and word[0] != "GO", (ok, no, word); continue
        assert ok >= 40 and no <= (ok + no) / 8 and max(r["moved"], r["kinked"]) <= r["put"] / 4 and r["back"] >= r["hid"] * 2 / 3, r; q = tried(Y, Gs, L, E, blind=True); say(f"  the tool that asks nothing: {q[2]} right, {q[3]} wrong; {told(q[0])}. A: {q[1]} {at()}"); assert q[1][0] == "STOP", q[1]
        V = EC.Eyes(sum(Gs, []), np.repeat(range(4), [len(g) for g in Gs])); w, x = L[0]; z = EC.Known(V, x["a"], x["d"], x["n"], x["feet"]); f = z.fs[z.past]; every = np.arange(len(V.C)); assert z.heard()[0][:, z.past].any() and not any(h[:, z.past].any() for k in (None, x["n"] * 2 * FT) for h in z.heard(k, (every, f))) and not z.carry(w, mute=(every, f))["f"] and sum(z.carry(w)["known"]) == len(x["feet"]), "photos told to be silent are heard, in step 6 or before it"
        b, ok, no, alone = tried_b(Y, Gs, L, seed); say(f"  by names alone: two walks agree on {b['agreed']} ft, {ok} right, {no} wrong; walls moved {b['moved']:.0f}; one walk alone {alone}. B: {EC.rule_b(b)} {at()}"); assert ok >= 15 and no <= (ok + no) / 6, b
        with tempfile.TemporaryDirectory(prefix="carry-") as d:
            loud(f"  kept and drawn, pieces right and wrong: {kept(Y, Gs, L, R, seed, d)}")
        H = laid_off(Gs, 51, (0, 12, 24, 36)); V = EC.Eyes(sum(H, []), np.repeat(range(4), [len(g) for g in H])); six = EC.ASIDE; N = []
        for off in ((0,), six):                  # (step 5 is what this asks; step 6 counts all photos in one heap, takes walks out of place for an eave beside, and is told and not held to it: 6.85 (12))
            EC.ASIDE = off; both = mine = 0
            for w, x in L:
                a = x["a"] + H[w][0]["C"] - Gs[w][0]["C"]; both += len(EC.Known(V, a, x["d"], x["n"], x["feet"]).carry(w)["f"]); mine += len(EC.Known(EC.Eyes(H[w], np.zeros(len(H[w]))), a, x["d"], x["n"], x["feet"]).carry(0)["f"])
            N += [both, mine]
        EC.ASIDE = six; say("  walks laid 0, 12, 24 and 36 in off: without step 6 {} ft put down, by each line's own walk alone {}; with it {} and {} {}".format(*N, at())); assert N[0] >= N[1], N
    # a deck: two walks agree on none of its foot; and all the photos given twice over, as two walks that agree on everything: its foot is found, and told apart
    Y, Gs, L, _ = made_up("deck", 5, pics=False); Vs = [EC.Eyes(g, np.zeros(len(g))) for g in Gs]; A = EC.Eyes(sum(Gs, []), np.zeros(sum(map(len, Gs)))); foot = lambda F, k: int((F[k] & (np.abs(F["N"][:, 1]) > .5) & (F["z"] < 9.6 * FT) & (np.abs(F["Q"][:, 0] + 2 * FT) < 14.5 * FT)).sum()); F, G = (EC.by_names(v, walls_given(5))[0] for v in (Vs, [A, A])); q = right(Y, np.c_[F["Q"], F["z"]][F["once"]]); say(f"  a deck 9 ft up on two walls, by names alone: {q[0]} ft right, {q[1]} wrong; of its foot told apart {foot(F, 'deck')}, counted {foot(F, 'once')}; with all photos in one heap {foot(G, 'deck')} and {foot(G, 'once')} {at()}"); assert not foot(F, "once") and not foot(G, "once") and foot(G, "deck") >= 20, "a deck's foot is counted as a roof's edge, or the test shows none"  # noqa: E731
    Y, Gs, L, E = made_up("none", 6); b, F, _ = EC.judged_b([EC.Eyes(g, np.zeros(len(g))) for g in Gs], walls_given(6), []); say(f"  hedges and trees: {len(L)} known lines, by names alone {b['agreed']} ft {at()}"); assert not L and not b["agreed"]
    with tempfile.TemporaryDirectory(prefix="carry-") as d:
        on_files(d, loud)
    say(f"eave_carry: ok {at()}")
