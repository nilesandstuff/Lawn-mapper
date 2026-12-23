"""
THE TWIN PUT ON THE MAP BY THE WALKS' OWN PHOTOS (core session, 2026-12-23; docs/TWIN-TUNING.md I6, second form).

The lidar alone (tune_onmap.py) could hold the twin one way only: one pair of opposite walls was seen whole, and the answers
stood 53 in apart the other way (S13 51325915412). But what is to be judged on the PRODUCT ledger is not the lidar, it is
what the AR walks put on the map; and where each walk's camera stood is known twice at every moment near a solved photo:
in the twin (tune_place.py, by its photos; no shape in it) and on the map (onref.json, as the map's update shipped it).
So one turn, one shift and one size join the two, from thousands of moments of five walks:
  - TURN, SHIFT, SIZE across the ground from those pairs of places, every walk with one vote, wanderings outvoted (Huber).
    What is left, walk by walk, is itself a result: how far a walk as shipped stands from where it was.
  - TILT from gravity: each walk's own (the phone knows down), as tune_place.py read it against the twin's upright.
  - HEIGHT from the lidar's ground alone, one number: a walk's own zero is not the lidar's.
The lidar's answer, given beside it, is a check. SIZE goes into M only when it is surely not 1 (three times its doubt and
0.3%): then a foot of the twin is M's size of a foot on the map; the log says so.

    python -I scan/tools/tune_tie.py <clean.npz> <sky-points.bin> <out twin-map.json> [--lidar-says twin-map-lidar.json] --walk <raw walk dir> <walk-X.npz> [--walk ...]
    python -I scan/tools/tune_tie.py --selftest

The file is tune_onmap.py's, with "by": "photos". Its two "halves" are the walks parted in two, and hold no faces or trunks:
nothing of the lidar's walls placed it, so every wall may be judged by M itself. The log: distances and shares only.
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_common as C                                    # noqa: E402
import tune_place as P                                     # noqa: E402
from tune_prep import on_map                               # noqa: E402

IN, FT = 1 / C.IN, 1 / C.FT
NEAR_S = 3.0
AXES = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])  # twin x, y up, z -> level x, -z, up


def say(s):
    print(s[:889], flush=True)


def moments(raw, z, step=1.0):
    """Every second near a solved photo: -> t, twin place (n,3), map place [east, north, up of the walk's own zero] (n,3),
    the turn from the twin to the map that moment (rad), the size the map's update gave the walk there, the walk's own up
    as the twin has it (3)"""
    place = on_map(raw)
    if place is None:
        return None
    tr = np.concatenate([np.fromfile(f, "<f4")[: os.path.getsize(f) // 40 * 10].reshape(-1, 10) for f in P.TL._parts(raw, "track", "bin")]).astype(float)
    tr = tr[np.isfinite(tr).all(1)]; tr = tr[np.argsort(tr[:, 0], kind="stable")]; T, odo = tr[:, 0], tr[:, 1]      # t s, the walk's own count of metres
    t = np.arange(z["t"][0], z["t"][-1], step)
    j = np.clip(np.searchsorted(T, t), 0, len(T) - 1); t, od = T[j], odo[j]
    Ctw, R, cs, near, _, _ = P.moment(z, t)
    k = np.clip(np.searchsorted(z["t"], t), 0, len(z["t"]) - 1)
    ok = (near <= NEAR_S) & np.isfinite(Ctw).all(1) & (~z["doubt"][k].astype(bool) if "doubt" in z else True)
    out = []
    for i in np.flatnonzero(ok):
        M = place(float(od[i]))
        if M is None:
            continue
        m = M @ np.r_[cs[i], 1.0]
        s = np.linalg.norm(M[:3, 0])
        Q = (M[:3, :3] / s) @ R[i].T                       # twin -> map axes (x east, y up, z south)
        out.append([t[i], *Ctw[i], m[0], -m[2], m[1], math.atan2(Q[0, 2] - Q[2, 0], Q[0, 0] + Q[2, 2]), s, *R[i][:, 1]])
    return np.array(out) if out else None


def similarity(a, b, w, size=True):
    """b = s Rot(q) a + d, weighted least squares in the plane -> q, s, d"""
    w = w / w.sum(); ma, mb = w @ a, w @ b; A, B = a - ma, b - mb
    c, d = (w * (A * B).sum(1)).sum(), (w * (A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0])).sum()
    q = math.atan2(d, c); s = math.hypot(c, d) / (w * (A * A).sum(1)).sum() if size else 1.0
    R = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]])
    return q, s, mb - s * R @ ma


def go(a, q, s, d):
    return s * a @ np.array([[math.cos(q), math.sin(q)], [-math.sin(q), math.cos(q)]]) + d


def held(a, b, w, size=True, soft=0.15, rounds=15):
    """The same, a moment far off outvoted (its say falls with its miss at first, then with the square of it)"""
    u = np.ones(len(a))
    for i in range(rounds):
        q, s, d = similarity(a, b, w * u, size); e = np.linalg.norm(go(a, q, s, d) - b, axis=1)
        k = max(soft, 1.5 * float(C.quantile(e, w, 0.5))); u = 1 / np.maximum(1, e / k) if i < 6 else 1 / (1 + (e / k) ** 2)
    return q, s, d


def upright(up):
    """The smallest turn that takes the direction `up` (the walks' own up, seen in the twin) to the twin's y -> (3, 3)"""
    u = np.asarray(up, float) / np.linalg.norm(up); y = np.array([0, 1.0, 0]); v = np.cross(u, y); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + u @ y)


def matrix(q, s, d, up, L=np.eye(3)):
    """[x y z 1] of the twin -> [east north up 1]. L: upright()'s turn, first of all"""
    R = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1.0]]) @ AXES @ L
    M = np.eye(4); M[:3, :3] = s * R; M[:3, 3] = [d[0], d[1], up]; return M


def tie(W, say=say):
    """W: {walk: moments()}. -> dict(q, s, d, L, sd...)"""
    ids = list(W); own = [C.REPLAY_OF.get(w, w) for w in ids]
    ups = np.array([np.median(W[w][:, 9:12], 0) for w in ids]); up = np.median(ups, 0); L = upright(up)
    lean = lambda A, B: math.degrees(math.acos(min(1.0, float(A @ B / np.linalg.norm(A) / np.linalg.norm(B)))))  # noqa: E731
    W = {w: np.c_[m[:, :1], m[:, 1:4] @ L.T, m[:, 4:]] for w, m in W.items()}      # the twin stood upright first
    a = np.concatenate([np.stack([W[w][:, 1], -W[w][:, 3]], 1) for w in ids]); b = np.concatenate([W[w][:, 4:6] for w in ids])
    who = np.concatenate([np.full(len(W[w]), i) for i, w in enumerate(ids)]); t = np.concatenate([W[w][:, 0] for w in ids])
    st, zo = np.zeros(len(a), np.int64), np.zeros(len(a), np.int64)
    for i, w in enumerate(ids):
        k = who == i; st[k], zo[k] = C.units(w, t[k], a[k, 0], -a[k, 1])
    voice = {o: own.count(o) for o in own}                 # a replay and its walk share one vote
    wt = np.concatenate([np.full(len(W[w]), 1 / len(W[w]) / voice[own[i]]) for i, w in enumerate(ids)]); mid = wt @ a / wt.sum()

    def fit(w, size=True):
        q, s, d = held(a, b, w, size); return np.r_[q, math.log(s), go(mid[None], q, s, d)[0]]
    x = fit(wt); x1 = fit(wt, False)
    # how sure: walks drawn again and again, and the stretches in each
    r = np.random.default_rng(1); U = sorted(set(own)); got = []
    for _ in range(200):
        n = r.multinomial(len(U), np.full(len(U), 1 / len(U))) if len(U) > 1 else np.ones(1); s_, si = np.unique(st, return_inverse=True)
        ww = wt * np.array([n[U.index(o)] for o in own])[who] * r.multinomial(len(s_), np.full(len(s_), 1 / len(s_)))[si]
        if (ww > 0).sum() > 50:
            got.append(fit(ww))
    sd = np.std(np.array(got), 0) if len(got) > 20 else np.full(4, np.inf)
    size, se = math.exp(x[1]), float(sd[1]); use = abs(size - 1) > max(0.003, 3 * se)
    if not use:
        x = x1
    q, s = x[0], math.exp(x[1]) if use else 1.0; d = x[2:] - go(mid[None], q, s, np.zeros(2))[0]
    e = np.linalg.norm(go(a, q, s, d) - b, axis=1)
    say(f"THE WALKS' PLACES, IN THE TWIN AND ON THE MAP: {len(a):,} moments of {len(ids)} walks within {NEAR_S:.0f} s of a solved photo, {len(np.unique(zo))} zones.")
    say(f"SIZE: a foot of the twin is {size:.4f} of a foot on the walks' map, give or take {2 * se:.4f}: {'TAKEN INTO THE PLACING' if use else 'not surely other than 1, left out of the placing'}.")
    alone = []
    for i, w in enumerate(ids):
        k = who == i; qi, si, di = held(a[k], b[k], np.ones(k.sum())); y = go(mid[None], qi, si, di)[0] - x[2:]
        off = go(a[k], q, s, d) - b[k]; mean = np.median(off, 0); aw = (W[w][:, 6] - np.median(W[w][:, 6])) - (W[w][:, 2] - np.median(W[w][:, 2]))
        turn = (W[w][:, 7] - q + np.pi) % (2 * np.pi) - np.pi; alone.append(np.r_[qi, si, y])
        say(f"  walk {w}: {k.sum():,} moments. As shipped it stands {C.spread_in(e[k])} (50 / 80 / 95%) from where the twin has it; one shift of the whole walk would take {np.hypot(*mean) / IN:.1f} in of that, leaving {C.spread_in(np.linalg.norm(off - mean, axis=1))}. "
            f"Its turn {math.degrees(np.median(turn)):+.2f} deg off, {np.degrees(np.percentile(np.abs(turn - np.median(turn)), 80)):.2f} on 80%. Its size on the map {np.median(W[w][:, 8]):.4f} of the phone's; by itself it says the twin's foot is {si:.4f}. Its height wanders {C.spread_in(aw)}.")
    dq = [abs((v[0] - q + np.pi) % (2 * np.pi) - np.pi) for v in alone]
    say(f"  WALK AGAINST WALK: each by itself puts the twin's middle {C.spread_in([np.hypot(v[2], v[3]) for v in alone])} from the answer of all, turned {math.degrees(np.median(dq)):.2f} deg in the middle and {math.degrees(max(dq)):.2f} at the most.")
    off_ = [lean(u, up) for u in ups]
    say(f"  THE TWIN LEANS {lean(up, np.array([0, 1.0, 0])):.2f} deg against the walks' own gravity; each walk by itself within {max(off_):.2f} of that. It is stood upright by it.")
    halves = []
    for h in (0, 1):
        k = np.isin(who, [i for i in range(len(ids)) if U.index(own[i]) % 2 == h])
        if k.sum() > 50:
            y = fit(wt * k, use); sh = math.exp(y[1]) if use else 1.0; halves.append((y[0], sh, y[2:] - go(mid[None], y[0], sh, np.zeros(2))[0]))
    return dict(q=q, s=s, d=d, size=size, size_sd=se, sd=dict(shift_m=float(max(0.01, np.hypot(*sd[2:]))), turn_deg=math.degrees(sd[0])), L=L, tilt_sd=max(off_),
                halves=halves, walks=len(U), a=a, b=b, left=C.quantile(e, wt, [.5, .8, .95]))


def ground_height(T, L, M):
    """ONE number: how far the lidar's ground stands over the twin's laid by M, a vote a 15 ft tile. -> (m, tiles' spread, left (m))"""
    import tune_onmap as TO
    E, d, tile, _ = TO.ground_rows(T, L, M)
    if len(d) < 50:
        return 0.0, float("inf"), d
    d0 = np.median(d); k = np.abs(d - d0) < max(0.3, 4 * 1.4826 * np.median(np.abs(d - d0))); d, tile = d[k], tile[k]
    m = np.array([np.median(d[tile == u]) for u in np.unique(tile) if (tile == u).sum() >= 5])
    return float(np.median(m)), 1.4826 * float(np.median(np.abs(m - np.median(m)))), m - np.median(m)


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    walks = []; says = None
    while "--walk" in a:
        i = a.index("--walk"); walks.append((a[i + 1], a[i + 2])); del a[i:i + 3]
    if "--lidar-says" in a:
        i = a.index("--lidar-says"); says = a[i + 1]; del a[i:i + 2]
    if len(a) != 3 or not walks:
        print(__doc__); return 1
    W = {}
    for raw, f in walks:
        w = os.path.basename(f).split("-")[1]
        if not os.path.exists(f):
            say(f"  walk {w}: not laid in the twin (too few photos): left out."); continue
        z = P.load(f); m = moments(raw, z)
        if m is None or len(m) < 30:
            say(f"  walk {w}: {'has no place on the map' if m is None else f'only {len(m)} moments near a photo'}: left out."); continue
        W[w] = m
    if len({C.REPLAY_OF.get(w, w) for w in W}) < 2:
        say("NOT PLACED: fewer than two walks to place it by."); json.dump(dict(v=1, ok=False, M=np.eye(4).ravel().tolist(), sd={}, halves=[], size=None, by="photos", said=["too few walks"]), open(a[2], "w")); return 0
    import tune_onmap as TO
    r = tie(W); T, L = TO.Twin(a[0]), TO.Lidar(np.fromfile(a[1], "<f4").reshape(-1, 6))
    M = matrix(r["q"], r["s"], r["d"], 0.0, r["L"]); up, tiles, left = ground_height(T, L, M); M[2, 3] += up
    say(f"HEIGHT by the lidar's ground: its tiles of 15 ft stand {C.spread_in(left)} (50 / 80 / 95%) from one height; with each walk's gravity for the tilt.")
    f = TO.fit_ground(T, L, M)[0]
    say(f"  the ground would tilt it another {math.degrees(math.hypot(f[1], f[2])):.2f} deg (not taken: the walks' gravity says how it stands; over 0.3 would be worth a look).")
    H = []
    for h in r["halves"]:
        X = matrix(*h, 0.0, r["L"]); X[2, 3] += ground_height(T, L, X)[0]; H.append(dict(M=X, faces=[], trunks=[]))
    if len(H) == 2:
        A = TO.apart(H[0]["M"], H[1]["M"], T.g); say(f"  the walks parted in two: {A[0] / IN:.1f} in across and {abs(TO.turned(H[0]['M'], H[1]['M'])):.2f} deg from each other.")
    if says and os.path.exists(says):
        J = json.load(open(says)); X = np.array(J["M"], float).reshape(4, 4); A = TO.apart(M, X, T.g)
        say(f"  THE LIDAR'S OWN ANSWER (tune_onmap.py, sure to {J.get('sd', {}).get('shift_m', float('nan')) / IN:.0f} in) stands {A[0] / IN:.1f} in across, {abs(TO.turned(M, X)):.2f} deg and {A[1] / IN:.1f} in of height from this: a check, not a judge.")
    sd = dict(r["sd"], height_m=max(IN, tiles / math.sqrt(max(1, len(left)))), tilt_deg=max(0.05, r["tilt_sd"]))
    say(f"PLACED BY PHOTOS: sure to {sd['shift_m'] / IN:.1f} in across, {sd['turn_deg']:.2f} deg of turn, {sd['height_m'] / IN:.1f} in of height, by {r['walks']} walks drawn again and again.")
    R = dict(M=M, ok=True, sd=sd, halves=H, size=(r["size"], r["size_sd"]), said=["by photos"]); TO.write_map(a[2], R)
    j = json.load(open(a[2])); j["by"] = "photos"; j["scale"] = r["s"]; json.dump(j, open(a[2], "w"), indent=1); say("KEPT: the placing (private).")
    return 0


def selftest():
    r = np.random.default_rng(2); q0, d0 = 2.1, np.array([31.0, -14.0]); lean = matrix(0, 1, (0, 0), 0)[:3, :3]; c, sn = math.cos(.02), math.sin(.02)
    T0 = np.array([[1, 0, 0], [0, c, -sn], [0, sn, c]])                    # the twin leans 1.15 degrees
    def yard(n_walks=5, size=1.012, bad=0.0):
        W = {}
        for i in range(n_walks):
            n = 700; t = np.arange(n) * 1.0; p = np.cumsum(r.normal(0, .8, (n, 2)), 0); p = 25 * np.tanh(p / 25)
            lv = np.c_[p[:, 0], np.full(n, 1.4), p[:, 1]]; off = r.normal(0, .15, 2); slow = np.cumsum(r.normal(0, .01, (n, 2)), 0)
            m = go(np.c_[lv[:, 0], -lv[:, 2]], q0, size, d0) + off + slow + r.normal(0, .03, (n, 2))
            if i == 0 and bad:
                m[: n // 3] += bad
            W[str(1000 + i)] = np.c_[t, lv @ T0.T, m, np.full(n, 1.4), np.full(n, q0) + r.normal(0, .005, n), np.full(n, 1.01), np.tile(T0[:, 1], (n, 1)) + r.normal(0, .001, (n, 3))]
        return W
    for size, bad in ((1.012, 0), (1.0, 0), (1.012, 3.0)):
        for _ in range(3):
            x = tie(yard(size=size, bad=bad), say=lambda s: None); p = np.c_[r.uniform(-25, 25, 500), np.full(500, 3.0), r.uniform(-25, 25, 500)]
            M = matrix(x["q"], x["s"], x["d"], 0.0, x["L"]); g = (M[:3, :3] @ (p @ T0.T).T).T + M[:3, 3]; e = np.linalg.norm(g[:, :2] - go(np.c_[p[:, 0], -p[:, 2]], q0, size, d0), axis=1)
            assert np.median(e) < 4 * max(x["sd"]["shift_m"], .05) and e.max() < .9 and np.abs(g[:, 2] - 3 * x["s"]).max() < .08, (size, bad, np.median(e), e.max(), x["sd"]); assert abs(x["size"] - size) < 0.015
    # M's own convention, and the turn read from two rotations: about up by +0.3, level x -> (cos, sin) with north = -z
    m = matrix(q0, 1.0, d0, 2.0) @ np.array([3.0, 1.0, -2.0, 1.0]); assert np.allclose(m[:2], go(np.array([[3.0, 2.0]]), q0, 1.0, d0)[0]) and abs(m[2] - 3.0) < 1e-9 and np.linalg.det(matrix(q0, 1.0, d0, 2.0)[:3, :3]) > 0
    Q = np.array([[math.cos(.3), 0, math.sin(.3)], [0, 1, 0], [-math.sin(.3), 0, math.cos(.3)]]); v = Q @ np.array([1.0, 0, 0]); assert abs(math.atan2(-v[2], v[0]) - math.atan2(Q[0, 2] - Q[2, 0], Q[0, 0] + Q[2, 2])) < 1e-9 and lean.shape == (3, 3)
    # THE WHOLE WAY, through a made-up walk's own files: its moments give back the turn between the twin and its map
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        J, w = P._made_up(f"{d}/raw-1", 1, 4., jumps=0, stray=0.); z = P.run(J, f"{d}/raw-1", "1", f"{d}/walk-1-x.npz", say=lambda s: None); th, s1 = 0.6, 1.03
        json.dump(dict(windows=[dict(c=c_, M=dict(theta=th, tx=4.0, ty=-7.0, s=s1)) for c_ in np.arange(0, 2000, 15.0)]), open(f"{d}/raw-1/onref.json", "w"))
        m = moments(f"{d}/raw-1", P.load(f"{d}/walk-1-x.npz")); L = upright(np.median(m[:, 9:12], 0)); lv = m[:, 1:4] @ L.T; a = np.c_[lv[:, 0], -lv[:, 2]]; q, s, dd = similarity(a, m[:, 4:6], np.ones(len(m)))
        e = np.linalg.norm(go(a, q, s, dd) - m[:, 4:6], axis=1); tq = np.median((m[:, 7] - q + np.pi) % (2 * np.pi) - np.pi)
        assert len(m) > 60 and np.median(e) < .2 and abs(math.degrees(tq)) < 1.0 and abs(s * float(z["size"]) / s1 - 1) < .02, (len(m), np.median(e), math.degrees(tq), s, float(z["size"]))
    print("tune_tie: ok")


if __name__ == "__main__":
    sys.exit(main() or 0)
