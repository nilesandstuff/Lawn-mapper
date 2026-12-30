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


# ---------------------------------------------------------------- live: the lines for the map (docs/TWIN-TUNING.md 6.87)

def by_foot(l):
    """A line of the file -> {foot from its end a: its class}, and that foot's place"""
    a, b = np.array(l["a"]), np.array(l["b"]); m = np.linalg.norm(b - a); return {f: r["cls"] for r in l["runs"] for f in range(r["from"], r["to"])}, lambda f: a + (b - a) / m * (f + .5) * FT


def the_form(J):
    """The file as 6.87 (3) has it, and what must be true of every line in it"""
    assert set(J) - {"unread"} == {"v", "zero", "by", "at", "rule", "lines", "corners"} and J["v"] == 1 and len({l["id"] for l in J["lines"]}) == len(J["lines"]); has = {l["id"] for l in J["lines"]}
    for l in J["lines"]:
        assert set(l) - {"stands", "tie_in"} == {"id", "walk", "laid", "borne", "a", "b", "over", "out", "slope", "ends", "doubt_in", "runs"} and l["id"].startswith(l["walk"] + ":") and len(l["runs"]) and set(l["ends"]) <= {"ends", "steps aside", "not told", "reach"}, l
        assert ("stands" in l) == ("tie_in" in l) and (l.get("stands") is None or l["stands"] == "ties" and l["laid"] is False and 0 <= l["tie_in"] <= 8), l
        ft = np.linalg.norm(np.subtract(l["b"], l["a"])) / FT; q = [0, *(v for r in l["runs"] for v in (r["from"], r["to"])), round(ft)]; along = np.subtract(l["b"], l["a"])[:2]; assert abs(ft - round(ft)) < .02 and q == sorted(q) and q[1] == 0 and q[-2] == q[-1] and all(r["to"] > r["from"] for r in l["runs"]), (l["id"], ft, q)      # (whole feet from a to b, in order, none told twice)
        assert abs(np.hypot(*l["out"]) - 1) < 1e-3 and abs(along @ l["out"]) < .01 and abs(l["slope"] - (l["b"][2] - l["a"][2]) / np.hypot(*along)) < .01, l
        for r in l["runs"]:
            assert set(r) - {"wallOver"} == {"cls", "from", "to", "photos", "walks", "past", "wall_in", "beside"} and r["cls"] in ("depth", "carried", "between") and r.get("wallOver", True) is True and (r["wall_in"] is None or 0 <= r["wall_in"] <= 3.6 * FT + 1e-3) and (r["beside"] is None or r["beside"] in has - {l["id"]}) and (r["cls"] == "between" or r["photos"] >= (4 if r["cls"] == "depth" else 1)), r
    assert "key-" not in json.dumps(J), "a photo's name in the file"; return J


def live_lines(Y, Gs, L, E, R, seed):
    """The lines for the map from the yard of seed 6, against what `run`'s own judge put down; and one line put where another stands, a deck past it, a walk not laid -> the file"""
    V = EC.Eyes(sum(Gs, []), np.repeat(range(len(Gs)), [len(g) for g in Gs])); n = np.r_[0, np.cumsum([len(g) for g in Gs])]; Es = {(w, True): (E[w], np.arange(n[w], n[w + 1])) for w in range(len(Gs))}; ids = [f"100000000000{w + 1}" for w in range(len(Gs))]; flat = {w: lambda q: np.zeros(len(q)) for w in range(len(Gs))}; walls = walls_given(seed); xs = [w[3] for w in walls]  # noqa: E731
    W = dict(Q=np.concatenate([w[0][:2] + x[:, None] * w[1] for w, x in zip(walls, xs)]), T=np.concatenate([np.repeat(w[1][None], len(w[3]), 0) for w in walls]), N=np.concatenate([np.repeat(w[2][None], len(w[3]), 0) for w in walls])); W.update(low=np.zeros(len(W["Q"])), word=np.ones(len(W["Q"]), int)); as_file = lambda q: the_form(json.loads(json.dumps(dict(v=1, zero="the lidar's own metres", by="the walks", at="2026-01-01T00:00:00Z", rule="6.85 A", lines=q[0], corners=q[1]), default=lambda v: v.item())))["lines"]; make = lambda K, V=V, ap=(), Es=Es, W=W: as_file(EC.map_file(ids, V, K, ap, Es, W, flat))  # noqa: E731
    J = make(L); assert len(J) == len(L)
    for (w, x), y, l in zip(L, R, J):             # foot for foot what `run` puts down, class by class, and in its place
        want = {f: "depth" for f in x["feet"]} | {f: "between" if f in y["gaps"] else "carried" for f in y["f"]}; got, at = by_foot(l); f0 = min(want); assert {f + f0: c for f, c in got.items()} == want and l["walk"] == ids[w] and l["borne"] == y["borne"] and l["laid"], l["id"]; assert max(np.linalg.norm(at(f - f0) - EC.points(x, [f])[0]) for f in want) < .003; how = dict(end="ends", aside="steps aside", reach="reach"); assert l["ends"] == [how.get(e, "not told") for e in y["ends"][::-1]], (l["ends"], y["ends"])
    # a held wall's face, straight in: as far as the roof truly hangs out, give or take where the wall is held; and none where it is no building's, or too far
    lev = [l for l in J if abs(l["slope"]) < .1 and l["over"][0] < 10 * FT]; v = [r["wall_in"] for l in lev for r in l["runs"] if r["wall_in"] is not None]; true = [abs(e[0][1]) if e[0][1] < 0 else e[0][1] - 28 * FT for e in Y["E"] if e[2] == "eave" and e[0][2] < 10 * FT]; assert len(v) >= 3 and abs(np.median(v) - np.median(true)) < 8 * IN, (v, true); assert not any(r["wall_in"] for l in make(L, W=dict(W, word=W["word"] * 0)) + make(L, W=dict(W, Q=W["Q"] - 5 * FT * W["N"])) for r in l["runs"] if abs(l["slope"]) < .1 and l["over"][0] < 10 * FT)
    # one height and 2 ft apart: beside one another, both kept, both saying so; 3 ft apart in height: two roofs, and nothing in dispute; one edge seen twice 6 in apart: neither; facing the other way: neither
    w, x = max(((w, x) for w, x in L if abs(x["d"][2]) < .1), key=lambda q: len(q[1]["feet"])); two = lambda o: make([(w, x), (w, dict(x, a=x["a"] + o))]); says = lambda K: [[r["beside"] for r in l["runs"]] for l in K]; K = two(x["n"] * 2 * FT); a, b = ([(r["from"], r["to"]) for r in l["runs"] if r["beside"]] for l in K); assert K[1]["id"] in says(K)[0] and K[0]["id"] in says(K)[1] and sum(q - p for p, q in b) >= len(x["feet"]) and sum(len(by_foot(l)[0]) for l in K) >= 2 * len(x["feet"]) and a, says(K)  # noqa: E731
    for o in ([0, 0, 3 * FT], x["n"] * .5 * FT, x["n"] * 5 * FT, x["n"] * 2 * FT + [0, 0, 13 * IN]):
        assert not any(sum(says(two(np.array(o))), [])), o
    assert not any(sum(says(make([(w, x), (w, dict(x, a=x["a"] + x["n"] * 2 * FT, n=-x["n"]))])), []))
    # what is named past an edge: a deck where the sky was
    deck = [dict(p, L=np.where(p["L"] == 4, 6, p["L"]).astype(np.uint8)) for p in V.G]; D = make(L, V=EC.Eyes(deck, V.walk)); p = [[r["past"] for r in l["runs"]] for l in J]; q = [[r["past"] for r in l["runs"]] for l in D]; assert sum(v == "sky" for v in sum(p, [])) >= 5 and [len(v) for v in p] == [len(v) for v in q] and all((s == "deck") == (r == "sky") for r, s in zip(sum(p, []), sum(q, []))), (p, q)
    # building standing on over some of its feet: those are a run apart, and in the file
    on = dict(x, on=np.arange(len(x["feet"])) < 3); o = make([(w, on)])[0]["runs"]; assert sum(r["to"] - r["from"] for r in o if r.get("wallOver")) == 3 and sum(r["to"] - r["from"] for r in o if r["cls"] == "depth") == len(x["feet"])
    # A WALK NOT LAID: its lines whole, by its own photos alone, grey (laid false), and in nobody's way though one of them stands 2 ft beside another's
    mine = [x for w, x in L if w == 3]; U = EC.Eyes(Gs[3], np.zeros(len(Gs[3]))); far = [dict(x, a=x["a"] + x["n"] * 2 * FT)]; Eu = Es | {(3, False): (E[3], np.arange(len(Gs[3])))}; Z = make([(w, x) for w, x in L if w != 3] + [(w, x)] * (w == 3), ap=[(3, U, mine + far)], Es=Eu); g = [l for l in Z if not l["laid"]]; assert len(g) == len(mine) + 1 and not any(sum(says(g), [])) and all(l["walk"] == ids[3] for l in g)
    for x_, l in zip(mine, g):
        y = EC.Known(U, x_["a"], x_["d"], x_["n"], x_["feet"]).carry(0); assert {f + min([*x_["feet"], *y["f"]]) for f in by_foot(l)[0]} == {*x_["feet"], *y["f"]}
    # ...and one of its lines known to stand by its ties (6.87 (18)): two words more on that line and not one figure different anywhere, in dispute with nobody as before
    T = as_file(EC.map_file(ids, V, [(w, x) for w, x in L if w != 3] + [(w, x)] * (w == 3), [(3, U, mine + far)], Eu, W, flat, off=lambda w_, x_: 5.42 if x_ is far[0] else math.nan)); assert [l.get("tie_in") for l in T] == [None] * (len(Z) - 1) + [5.4] and [{k: v for k, v in l.items() if k not in ("stands", "tie_in")} for l in T] == Z and not any(sum(says(T), [])), [l.get("tie_in") for l in T]
    was = [l for l in make([(w, x) for w, x in L if w != 3] + [(w, x)] * (w == 3))]; assert was == [l for l in Z if l["laid"]], "a walk not laid changed another's line"
    # the carrying held back: the measured feet alone, every one of them
    EC.EDGES_CARRIED = False
    try:
        M = make(L)
    finally:
        EC.EDGES_CARRIED = True
    assert EC.feet_of(M) == EC.feet_of(M, "depth") == sum(len(x["feet"]) for _, x in L) and all(e == "not told" for (_, x), y, l in zip(L, R, M) for e, k in zip(l["ends"], (y["f"] and min(y["f"]) < min(x["feet"]), y["f"] and max(y["f"]) > max(x["feet"]))) if k); return J


def by_ties():
    """Which walks not laid stand by their ties (6.87 (18)): the rule, a case at a time, on made-up files of one night. Walks 1 and 2 laid, 3 and 4 put by the reference; 3 in two parts, 0-100 s and 110-200, a stretch of it (60-80 s) carried on from its neighbour"""
    import copy
    import tempfile
    W = [str(k) for k in (1, 2, 3, 4)]; win = lambda sd: [dict(c=float(c), t=float(c), M=dict(theta=.1, tx=c / 7, ty=2., s=1.), up=0., **({} if sd(c) is Ellipsis else dict(sd=sd(c)))) for c in range(0, 201, 4)]  # noqa: E731
    laid = dict(v=1, by="the walks together", windows=win(lambda c: .02), believed=True); ref = dict(v=1, by="the reference", windows=win(lambda c: None if 60 < c < 80 else ...), fallback=dict(theta=0)); now = {"1": laid, "2": dict(laid, fallback=1), "3": ref, "4": ref}
    good = lambda t: dict(bunches=24, spells=9, places=12, today=99., after=1., laid=dict(bunches=15, spells=5, places=9, today=t, to=["1", "2"])); part = lambda w, k, a, b, p: dict(walk=w, part=k, at=[a, b], proof=p); G = dict(believe=False, parts=[part("1", 1, 0., 200., good(3.)), part("3", 1, 0., 100., good(3.)), part("3", 2, 110., 200., good(5.4)), part("4", 1, 0., 200., None)])  # noqa: E731
    with tempfile.TemporaryDirectory() as d:
        raws = [f"{d}/raw-{w}" for w in W]
        for r in raws:
            os.makedirs(r); t = np.arange(0, 201.); a = np.zeros((201, 10), "<f4"); a[:, 0] = a[:, 1] = t; a.tofile(f"{r}/track-0000.bin")

        def ask(change=lambda o, g, m: None, solves=2, up=0., one=False, take=lambda d: None):
            """change(the walks as they now are, a solve's graph.json, its files of the walks), for each solve (one: the second alone) -> what walk 3's ties say at 50, 70, 105, 109.8, 150 and 200.4 s"""
            q = []
            for k in range(solves):
                o, g = copy.deepcopy(now), copy.deepcopy(G); m = {w: dict(copy.deepcopy(o[w]), refused=True) for w in W}
                if k or not one:
                    change(o, g, m)
                f = f"{d}/g{k}"; os.makedirs(f, exist_ok=True); [os.remove(f"{f}/{x}") for x in os.listdir(f)]; q.append(f)
                for x, v in [(f"{f}/graph.json", g), *((f"{f}/graph-{w}.json", v) for w, v in m.items()), *((f"{r}/onref.json", o[w]) for r, w in zip(raws, W))]:
                    if v is not None:
                        json.dump(v, open(x, "w"))
                take(f)
            got, said = EC.by_ties(raws, W, {r: up for r in raws}, q); assert set(got) <= {2} and set(said) == {2, 3}, (set(got), said); return [None if math.isnan(v) else round(float(v), 1) for v in got[2]([50, 70, 105, 109.8, 150, 200.4])] if got else None, said[2]
        both, first, second, none = [3., None, None, 5.4, 5.4, 5.4], [3., None, None, None, None, None], [None, None, None, 5.4, 5.4, 5.4], None      # (70 s is of the stretch carried on, 105 of no part)
        assert ask() == (both, "part 1 stands, its ties 3.0 in off in the middle; part 2 stands, its ties 5.4 in off in the middle"), ask(); assert ask(solves=1)[0] == both and ask(solves=0) == (none, "not told: no proof of tonight's laying")
        p = lambda k, **v: lambda o, g, m: g["parts"][k]["proof"]["laid"].update(v); assert ask(p(2, today=7.9))[0][4] == 7.9 and ask(p(2, today=8.))[0][4] == 8. and ask(p(2, today=8.1)) == (first, "part 1 stands, its ties 3.0 in off in the middle; part 2 not told: its ties stand 8.1 in apart")  # noqa: E731
        for v in (dict(bunches=3), dict(spells=2), dict(places=1)):      # one under the bar, each by itself; at it they pass
            assert ask(p(1, **v))[0] == second and "too few ties to laid stretches" in ask(p(1, **v))[1] and ask(p(1, **{k: n + 1 for k, n in v.items()}))[0] == both, v
        # the two solves must both say it, and the worse of the two counts
        assert ask(p(1, today=9.), one=True)[0] == second and ask(p(1, today=4.6), one=True)[0][0] == 4.6 and ask(lambda o, g, m: g["parts"].pop(2), one=True)[0] == first and ask(lambda o, g, m: g["parts"][2].update(at=[120., 200.]), one=True)[0] == first and ask(lambda o, g, m: g["parts"][1].update(proof=None), one=True)[0] == second
        # no tie to what is laid, whatever its ties to the rest say; tied to a walk whose file says it is not laid, or that is not here; a number that is none; the ties of the other part alone are the other part's
        tail = "; part 2 stands, its ties 5.4 in off in the middle"; assert ask(lambda o, g, m: g["parts"][1]["proof"].update(laid=None, today=1.)) == (second, "part 1 not told: no tie to a stretch that is laid" + tail) and ask(p(1, to=["1", "4"])) == (second, "part 1 not told: tied to a walk that is not laid" + tail) and ask(p(1, to=["1", "9"])) == (second, "part 1 not told: tied to a walk that is not among these" + tail)
        assert ask(p(1, today=math.nan))[0] == second and ask(p(1, today=-1.))[0] == second and ask(p(1, today=None))[0] is none and ask(p(1, to=[]))[0] == second
        # it was measured where a walk no longer stands: the walk itself, one it is tied to, by one figure; or the solve was taken and its file there is the new place
        def moved(w, how):
            def f(o, g, m):
                (m[w]["windows"][3]["M"].update(tx=9.) if how == "a figure" else m[w].pop("refused") if how == "taken" else m.update({w: dict(m[w], out=True)}) if how == "out" else m.update({w: None}))
            return f
        for how in ("a figure", "taken", "no file"):
            assert ask(moved("3", how)) == (none, "part 1 not told: it was moved since; part 2 not told: it was moved since") and ask(moved("1", how))[0] is none and "a walk it is tied to was moved since" in ask(moved("1", how))[1] and ask(moved("4", how))[0] == both, how
        assert ask(moved("3", "out"))[0] == both
        # (a stretch of a laid one marked as having no place tonight, apart.mjs, 6.94: the laid walk stands where it stood, and what is tied to it with it)
        def told_no(o, g, m):
            for w in ("1", "2"):
                ws = o[w]["windows"]; o[w]["windows"] = [*ws[:30], dict(ws[29], c=117., apart="edge"), *[dict(v, none=True, apart=True) for v in ws[30:]]]; o[w].update(fallback=None, fallbackWas=1) if "fallback" in o[w] else None
        assert ask(told_no)[0] == both, ask(told_no)
        # the walk placed otherwise: by its own corners, by its photos; its heights never set
        assert ask(lambda o, g, m: [x["3"].update(by="its own corners") for x in (o, m)]) == (none, "not told: the reference did not put it") and "its heights" in ask(up=None)[1]
        # a file that is not there, is broken, or is of an earlier make: not told, and nothing stops
        cut_ = lambda n: lambda f: open(f"{f}/{n}", "w").write('{"half'); assert all(ask(take=cut_("graph.json"))[k] == v for k, v in ((0, none), (1, "not told: no proof of tonight's laying"))) and ask(take=cut_("graph-3.json"))[0] is none  # noqa: E731
        for v in (lambda o, g, m: [x["proof"] and x["proof"].pop("laid") for x in g["parts"]], lambda o, g, m: [x.pop("at") for x in g["parts"]], lambda o, g, m: g.pop("parts"), lambda o, g, m: g.update(parts=None), lambda o, g, m: [x["proof"] and x["proof"]["laid"].pop("spells") for x in g["parts"]], lambda o, g, m: g.update(parts=[])):
            assert ask(v) == (none, "not told: the solves have no numbers of it"), ask(v)
        # (the bench's graph: what each walk was asked as is start-<walk>.json, and graph-<walk>.json its own file with no mark)
        def bench(o, g, m):
            [m.update({w: dict(o[w]), f"start-{w}": o[w]}) for w in W]
        ren = lambda f: [os.replace(f"{f}/{x}", f"{f}/{x[6:]}") for x in os.listdir(f) if x.startswith("graph-start-")]; assert ask(bench, solves=1, take=ren)[0] == both  # noqa: E731


def refused():
    """live takes nothing of the lidar's roofs or the twin's, and no walk by name"""
    for bad in (["--roofs", "a", "b"], ["--twin", "a", "b"], ["--stands", "1000000000002"], ["--first"], ["--twin=a", "b"]):
        try:
            EC.main(["live", "/nowhere/o.json", "/nowhere/map", "--walk", "a", "b", "c", *bad]); raise AssertionError(f"live took {bad[0]}")
        except SystemExit as e:
            assert "live takes no " + bad[0].split("=")[0] in str(e), e


def said_so(d, a, w, J, log):
    """The same live with what a night's solves say of the walk the reference put (6.87 (18)): the same lines to the figure, that walk's marked, and only they gone out of the count of the grey"""
    import re
    ids = ["1000000000001", "1000000000002"]; g = f"{d}/said"; os.makedirs(g); p = dict(bunches=15, laid=dict(bunches=15, spells=4, places=9, today=5.4, to=ids[:1])); json.dump(dict(believe=False, parts=[dict(walk=ids[1], part=1, at=[-1e6, 1e6], proof=p)]), open(f"{g}/graph.json", "w"))
    for i, v in zip(ids, [v for k, v in enumerate(w) if w[k - 1] == "--walk"]):
        json.dump(dict(json.load(open(f"{v}/onref.json")), refused=True), open(f"{g}/graph-{i}.json", "w"))
    q = []; EV.STANDS.clear(); EC.main(["live", f"{d}/ties.json", a[2], *w, "--graph", g, "--graph", f"{d}/not-there", "--jobs", "2"], q.append); T = the_form(json.load(open(f"{d}/ties.json"))); bare = [{k: v for k, v in l.items() if k not in ("stands", "tie_in")} for l in T["lines"]]; assert bare == J["lines"] and T["corners"] == J["corners"], "a word on a line changed another thing"
    s = [l for l in T["lines"] if l.get("stands")]; assert s and [l["id"] for l in s] == [l["id"] for l in J["lines"] if not l["laid"]] and all(l["tie_in"] == 5.4 and l["walk"] == ids[1] for l in s) and all(len(v) < 890 for v in q); e = re.search(r"of these 0 lines \(0 ft\) of walks not laid, and (\d+) \((\d+) ft\) of walks not laid that stand well where they are, by their photo ties to the laid ones \(5\.4 in off in the middle at most\); \d+ ft in disagreement; none dropped\.$", q[-1]); assert e and [int(v) for v in e.groups()] == [len(s), EC.feet_of(s)] and any(f"walk {ids[1]}: part 1 stands" in v for v in q) and any("(stands by its ties)" in v for v in q) and any(f"walk {ids[1]}: not told: no proof" in v for v in log) and not any("stand well" in v or "stands by" in v for v in log), q[-3:]


def live_files(d, a, say):
    """live on the very files, a walk laid and one the reference put, each of another turn, shift, size and height: what `run` finds and carries there, foot for foot and within an inch -> the file"""
    import re
    w = [v for i, v in enumerate(a) if v == "--walk" or "--walk" in a[max(0, i - 3):i]]; o, log = f"{d}/roof-edges.json", []; open(o, "w").write("an old answer"); EV.STANDS.clear(); EC.main(["live", o, a[2], *w, "--jobs", "2"], lambda s: (log.append(s), say("    " + s))); s = "\n".join(log); J = the_form(json.load(open(o))); assert all(len(v) < 890 for v in log) and not re.search(r"key-|\d\.\d{4}|raw-", s) and not os.path.exists(o + ".part"), "a line of the log too long, or with what it may not hold"
    said_so(d, a, w, J, log); q = []; EV.STANDS.clear(); EC.main(["run", f"{d}/plain.json", a[2], *w, "--jobs", "2"], q.append); K = json.load(open(f"{d}/plain.json")); ft = {}
    for e in K["edges"]:                          # (the pieces `run` keeps, foot by foot)
        if e["kind"] in ("depth", "carried", "between"):
            p, r = np.array(e["ends"]); m = round(np.linalg.norm(r - p) / FT); [ft.setdefault((K["walks"][e["walk"]], e["kind"]), []).append(p + (r - p) * (i + .5) / m) for i in range(m)]
    mine = {}
    for l in J["lines"]:
        c, at = by_foot(l); [mine.setdefault((l["walk"], k), []).append(at(f)) for f, k in c.items() if l["laid"]]
    assert set(ft) == set(mine) and {k[1] for k in ft} >= {"depth", "carried"} and all(len(ft[k]) == len(mine[k]) and np.abs(np.array(ft[k]) - mine[k]).max() < IN for k in ft), ({k: len(v) for k, v in ft.items()}, {k: len(v) for k, v in mine.items()})
    g = [l for l in J["lines"] if not l["laid"]]; told = re.search(r"IN NO COUNT: (\d+), (\d+) ft known, (\d+) carried".lower(), "\n".join(q).lower()); assert g and {l["walk"] for l in g} == {"1000000000002"} and [int(v) for v in told.groups()] == [len(g), EC.feet_of(g, "depth"), EC.feet_of(g, "carried") + EC.feet_of(g, "between")], (told and told.groups(), len(g))
    end = re.fullmatch(r"ROOF EDGES FOR THE MAP: (\d+) lines, (\d+) ft measured, (\d+) ft carried on, (\d+) ft bridged; of these (\d+) lines \((\d+) ft\) of walks not laid; (\d+) ft in disagreement; none dropped\.", log[-1]); assert end and [int(v) for v in end.groups()[:6]] == [len(J["lines"]), *(EC.feet_of(J["lines"], c) for c in ("depth", "carried", "between")), len(g), EC.feet_of(g)], log[-1]
    Y = EE.yard(5); t = true_of(Y, [at(f) - [0, 0, 200] for l in J["lines"] for c, at in [by_foot(l)] for f in c]); h = [o_ - (l[k][2] - 200) for l in J["lines"] for o_, k in zip(l["over"], "ab")]; assert np.median(t[:, 0]) < .6 and np.percentile(t[:, 0], 80) < 1.3 and np.abs(h).max() < .1, (t[:, 0].round(1), np.round(h, 2)); return J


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
    F = live_files(d, a, say); say(f"    live, on the same files: {len(F['lines'])} lines, {EC.feet_of(F['lines'])} ft, as `run` has them"); J, s = go(a); r, b = J["numbers"]; Y = EE.yard(5); up = np.array([0, 0, 200.]); q = [np.array(e["ends"]) - up for e in J["edges"] if e["kind"] in ("depth", "carried")]; t = true_of(Y, np.concatenate(q)); assert r["known"] >= 30 and r["borne"] >= 40 and r["put"] >= 40 and np.median(t[:, 0]) < .6 and np.percentile(t[:, 0], 80) < 1.3, (r, t[:, 0].round(1)); assert "over 1 pieces of building wall" in s and "THE WHOLE" in s and "GUTTERS" in s and "LIDAR'S ROOF EDGE" in s and J["word"].startswith("A "), s
    assert shown(J) > 60 and len(J["photos"]) > 40; import eave_look as EL; os.makedirs(f"{d}/carry", exist_ok=True); shutil.copy(a[1], f"{d}/eave-carry-t1.json"); q = []; EL.main(["draw", f"{d}/eave-carry-t1.json", f"{d}/carry"], q.append); D = [json.load(open(f"{d}/carry/{w}/edgelook-carry.json")) for w in os.listdir(f"{d}/carry")]; k = [x["kind"] for v in D for p in v["photos"] for x in p["shapes"]]; assert D and all(v["tool"] == "carry" and 5 <= len(v["photos"]) <= 40 for v in D) and "placed" in k and not any("key-" in v for v in q), (q, set(k))
    # a walk with no mended depth has no line of its own and its names speak all the same; with no names either, all is VOID
    i = [j for j, v in enumerate(a) if v == "--walk"]; e = list(a); e[i[0] + 3] = "-"; J2, s = go(e); assert not J2["void"] and "asked for their names alone" in s and J2["numbers"][0]["known"] >= 30
    # (live says which walk was not asked, and that one alone: the map keeps what it had of it)
    of = lambda e: [v for i, v in enumerate(e) if v == "--walk" or "--walk" in e[max(0, i - 3):i]]; EV.STANDS.clear(); q = []; EC.main(["live", f"{d}/one.json", a[2], *of(e), "--jobs", "2"], q.append); J1 = the_form(json.load(open(f"{d}/one.json"))); lost = os.path.basename(e[i[0] + 1])[4:]; assert J1["unread"] == [lost] and J1["lines"] and all(l["walk"] != lost for l in J1["lines"]) and "unread" not in F, J1.get("unread")  # noqa: E731
    for w in i:
        for f in __import__("glob").glob(f"{a[w + 1]}/*.yk"):
            os.remove(f)
    for w in i:
        e[w + 3] = "-"
    J, s = go(e); assert J["word"] == "VOID" and "STOP" not in s, s; EV.STANDS.clear(); q = []
    try:                                          # (nothing could be read: no file, not an empty one, and the old one is not left to be taken for it)
        EC.main(["live", f"{d}/roof-edges.json", a[2], *of(e), "--jobs", "2"], q.append); raise AssertionError("live wrote an answer where nothing could be read")
    except SystemExit as x:
        assert x.code == 1 and "VOID" in q[-1] and not os.path.exists(f"{d}/roof-edges.json"), q[-1]


def selftest(which="", say=EE.say):
    import tempfile
    t0 = time.time(); at = lambda: f"({time.time() - t0:.0f} s)"; loud = say if which == "loud" else lambda s: None; refused(); by_ties()  # noqa: E731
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
        J = live_lines(Y, Gs, L, E, R, seed); say(f"  live, for the map: {len(J)} lines, {EC.feet_of(J, 'depth')} ft measured, {EC.feet_of(J, 'carried')} carried on, {EC.feet_of(J, 'between')} bridged, foot for foot what was put down; beside one another, a deck, a wall over it, a walk not laid, the carrying held back: each told {at()}")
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
