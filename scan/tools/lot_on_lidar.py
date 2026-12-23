"""
THE WHOLE LOT SET ON THE LIDAR BY ONE MOVE (core session, 2026-12-23; docs/TWIN-TUNING.md 6.21).

walk_graph.py lays all the walks on one another and leaves the whole where the walks stood ON THE WHOLE: each by corners the owner
tapped, good to a foot or two. Until then every stretch was bent toward the map's shapes by itself, which hid that the whole stood
aside; with the walks one, the second lot's walls stood a foot and a half to one side of the lidar's roofs, and its map got walls twice over.
What the lidar is for (the owner, 2026-12-03: "we should treat 3dep as a globally consistent reference, and remember that ar has the
potential to be locally more precise") is just this: ONE turn and ONE shift for all the walks together. Nothing is bent.

THE MEASURE: a wall stands under its roof, as far in on one side of a house as on the other. Each flat upright piece the phone called a
building (walk_graph.py's patches) looks out along its own facing for the edge of the lidar's roof; how far that is, is the roof's
reach there less the lot's shift along that facing. Solved for the shift, the turn and each building's own reach at once.

    python -I scan/tools/lot_on_lidar.py <graph dir> <lidar-built json> --walk <raw walk dir> [lag npz | - [grids dir]] [--walk ...] [--try]
    python -I scan/tools/lot_on_lidar.py --selftest

IT STANDS DOWN (the graph's files left as they are) when the walls do not say it surely: too few, all facing alike, one side of one
house only, the shift not known to 6 in by drawing the faces again, its two halves over 9 in apart, or nothing gained by it. When sure it writes
the move into every graph-<walk>.json (theta, tx, ty; "on_lidar": how sure) and lot.json beside them. --try: says and writes nothing.
The log says how FAR the lot moved and how surely, never which way. Counts, inches and degrees only.
"""
import base64
import glob
import json
import math
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_graph as WG  # noqa: E402
import tune_lag as TL  # noqa: E402
import tune_place as TP  # noqa: E402
from tune_prep import on_map  # noqa: E402
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

IN, FT = 39.3701, 3.28084
BUILDING = 3                    # the phone's label + 1
LOOK_M = 2.2                    # a roof's edge is looked for this far either way of a wall
REACH_M, REACH_SD_M = .6, .45   # how far a roof's edge, as the lidar's 1 m columns draw it, stands out from its wall: about 2 ft, give or take
SOFT_M = .22                    # a wall farther off than this from what the rest say loses its vote
ROOF_M2 = 14.                   # a smaller roof (150 sq ft) is not asked
SURE_M, HALVES_M, GAIN = .15, .23, .15


def say(s):
    print(s[:889], flush=True)


def roofs(path):
    """-> which building each square is (0 none), its map corner and size, the buildings kept"""
    j = json.load(open(path)); k = np.frombuffer(zlib.decompress(base64.b64decode(j["kinds"])), np.uint8).reshape(j["h"], j["w"]) == 1
    pad = 12; k = np.pad(k, pad); k = ndimage.binary_opening(ndimage.binary_closing(k, np.ones((3, 3)), 1), np.ones((3, 3)), 1); lab, n = ndimage.label(k, np.ones((3, 3))); c = float(j["cellM"])
    size = np.bincount(lab.ravel(), minlength=n + 1) * c * c; ok = size >= ROOF_M2; ok[0] = False; lab = np.where(ok[lab], lab, 0)
    # (the lidar's kinds stand on 1 m columns: a slanting side is a flight of steps. Smoothed over that metre, its half way line is the side)
    return lab, (j["i0"] - pad) * c, (j["j0"] - pad) * c, c, ndimage.gaussian_filter((lab > 0).astype(np.float32), .8 / c), ndimage.grey_dilation(lab, size=(7, 7))


def edges(X, N, R):
    """How far out along its facing each wall's roof ends -> d (nan: none within reach), the building"""
    lab, x0, y0, c, soft, near = R; s = np.arange(-LOOK_M, LOOK_M + 1e-9, c / 3); P = X[:, None] + s[None, :, None] * N[:, None]; g = np.stack([(P[..., 1] - y0) / c - .5, (P[..., 0] - x0) / c - .5]); L = ndimage.map_coordinates(soft, g, order=1)
    a, b = L[:, :-1], L[:, 1:]; out = (a > .5) & (b <= .5); m = s[:-1] + np.where(out, (a - .5) / np.maximum(a - b, 1e-6), 0) * (s[1] - s[0]); cost = np.where(out, np.abs(m - REACH_M), np.inf); k = cost.argmin(1); r = np.arange(len(X)); good = np.isfinite(cost[r, k])
    q = np.clip(np.round(g[:, r, k]).astype(int), 0, np.array(lab.shape)[:, None] - 1); return np.where(good, m[r, k], np.nan), np.where(good, near[q[0], q[1]], 0)


def votes(X, N, w):
    """One vote for each square metre of wall, facing (sixteen ways) and walk: -> X, N, w of the votes"""
    f = np.round(np.arctan2(N[:, 1], N[:, 0]) / (np.pi / 8)).astype(int) % 16; k = np.stack([np.floor(X[:, 0]).astype(int), np.floor(X[:, 1]).astype(int), f, w], 1); _, i, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); i = i.ravel()
    mean = lambda v: np.stack([np.bincount(i, v[:, c]) for c in range(v.shape[1])], 1) / n[:, None]  # noqa: E731
    Y, M = mean(X), mean(N); return Y, M / np.maximum(np.linalg.norm(M, axis=1), 1e-9)[:, None], np.bincount(i, w) / n, n


def move(p, q, t, c):
    s, k = math.sin(q), math.cos(q); p = p - c; return np.stack([k * p[:, 0] - s * p[:, 1], s * p[:, 0] + k * p[:, 1]], 1) + c + t


def solve(X, N, R, say_w=None, rounds=14):
    """-> q (rad), t (2) to give the walks about the middle c, the reaches, misses before and after, the votes used"""
    c = X.mean(0); q, t = 0., np.zeros(2); w0 = np.ones(len(X)) if say_w is None else say_w; first = None
    for it in range(rounds):
        Y = move(X, q, t, c); k, s = math.cos(q), math.sin(q); M = np.stack([k * N[:, 0] - s * N[:, 1], s * N[:, 0] + k * N[:, 1]], 1); d, b = edges(Y, M, R); ok = np.isfinite(d) & (w0 > 0)
        if ok.sum() < 12:
            return None
        ids, bi = np.unique(b[ok], return_inverse=True); n = len(ids); A = np.zeros((ok.sum(), 3 + n)); r = Y[ok] - c - t; A[:, 0], A[:, 1] = M[ok, 0], M[ok, 1]; A[:, 2] = (M[ok, 1] * r[:, 0] - M[ok, 0] * r[:, 1]); A[np.arange(len(r)), 3 + bi] = 1.
        # d = reach - (the move still wanted, along the facing taken from it): d = reach_b + ... with the walls moved by x, d falls by N.x
        H0 = np.diag(np.r_[1e-4, 1e-4, 1 / math.radians(2.) ** 2 * 1e-0, np.full(n, 1 / REACH_SD_M ** 2)]); x = np.zeros(3 + n); x[3:] = REACH_M; y = d[ok]; soft = SOFT_M * (3 if it < 4 else 1); g = np.r_[0, 0, 0, np.full(n, REACH_M / REACH_SD_M ** 2)]
        for _ in range(12):
            e = y - A @ x; u = w0[ok] / (1 + (e / soft) ** 2) ** 2 / .15 ** 2; x = np.linalg.solve(A.T @ (u[:, None] * A) + H0, A.T @ (u * y) + g)
        e = y - A @ x
        if first is None:
            x0 = np.r_[0, 0, 0, [np.median(y[bi == i]) for i in range(n)]]; first = float(np.median(np.abs(y - A @ x0)))
        t, q = t + x[:2], q + x[2]
        if np.hypot(*x[:2]) < .003 and abs(x[2]) < 2e-4 and it > 5:
            break
    return dict(q=q, t=t, c=c, reach=dict(zip(ids.tolist(), x[3:].tolist())), before=first, after=float(np.median(np.abs(e))), n=int(ok.sum()), b=b, facing=M, used=ok)


def faces(X, N, b):
    """The unit that is drawn again: one side of one building"""
    f = np.round(np.arctan2(N[:, 1], N[:, 0]) / (np.pi / 4)).astype(int) % 8; return np.unique(np.stack([b, f], 1), axis=0, return_inverse=True)[1].ravel()


def ask(X, N, w, R, say=say, draws=60, seed=0):
    """The move, or None and why not"""
    V, M, _, n = votes(X, N, w); keep = n >= 2; V, M = V[keep], M[keep]
    if len(V) < 30:
        return None, f"only {len(V)} square metres of wall"
    S = solve(V, M, R)
    if S is None:
        return None, "hardly a wall stands near a lidar roof"
    at = lambda s: move(S["c"][None], s["q"], s["t"], s["c"])[0]  # noqa: E731
    k = S["used"]; F = faces(V, S["facing"], S["b"]); F[~k] = -1; u = np.unique(F[k]); G = S["facing"][k]; ev = np.linalg.eigvalsh(G.T @ G / len(G)); d0 = np.hypot(*(at(S) - S["c"]))
    say(f"THE WALLS UNDER THE LIDAR'S ROOFS: {len(V):,} square metres of wall by {len(np.unique(w))} walks, {S['n']:,} of them near a roof, {len(u)} sides of {len(S['reach'])} buildings. One move of the whole lot, {d0 * IN:.0f} in and {abs(math.degrees(S['q'])):.1f} deg, "
        f"takes what the walls stand off an even reach from {S['before'] * IN:.1f} in in the middle to {S['after'] * IN:.1f}; the roofs' edges then reach {', '.join(f'{v * FT:.1f}' for v in S['reach'].values())} ft past their walls.")
    if len(u) < 4 or ev[0] < .12:
        return None, "the walls seen do not face enough ways"
    r = np.random.default_rng(seed); T, Q = [], []
    for _ in range(draws):                                  # the sides drawn again with replacement
        c = np.bincount(r.integers(0, len(u), len(u)), minlength=len(u)); q = np.zeros(len(V)); q[k] = c[np.searchsorted(u, F[k])]; s = solve(V, M, R, q, 9)
        if s:
            T.append(at(s)); Q.append(s["q"])
    T = np.array(T) - at(S); sd = float(np.sqrt((np.median(np.abs(T), 0) ** 2).max()) * 1.4826); g = np.floor(V / 3.).astype(int).sum(1) % 2; h = [solve(V, M, R, (g == i).astype(float)) for i in (0, 1)]; apart = np.hypot(*(at(h[0]) - at(h[1]))) if all(h) else np.inf
    out = []
    for i in S["reach"]:                                    # each building left out
        s = solve(V, M, R, (S["b"] != i).astype(float)) if len(S["reach"]) > 1 else None
        out.append(float(np.hypot(*(at(s) - at(S)))) if s else np.nan)
    say(f"  how sure: the sides drawn again put it {sd * IN:.1f} in either way in an axis and {np.degrees(np.std(Q)):.2f} deg; the walls in two halves, 10 ft and 10 ft by turns, say {apart * IN:.0f} in apart; without one building it moves by " + ", ".join(f"{v * IN:.0f}" for v in out) + " in.")
    why = []
    why += [f"not known to {SURE_M * IN:.0f} in"] if sd > SURE_M else []
    why += [f"its halves are over {HALVES_M * IN:.0f} in apart"] if apart > HALVES_M else []
    why += ["nothing is gained by it"] if S["after"] > (1 - GAIN) * S["before"] and d0 > 2 * sd else []
    why += ["it is no farther than its own doubt"] if d0 <= 1.5 * sd else []
    if why:
        return None, "; ".join(why)
    return dict(S, sd=sd, halves=float(apart)), ""


def write(d, S):
    """The move into every placing of the graph"""
    q, t, c = S["q"], S["t"], S["c"]; cs, sn = math.cos(q), math.sin(q); off = c + t - np.array([cs * c[0] - sn * c[1], sn * c[0] + cs * c[1]]); n = 0

    def to(M):
        M["theta"], M["tx"], M["ty"] = M["theta"] + q, cs * M["tx"] - sn * M["ty"] + off[0], sn * M["tx"] + cs * M["ty"] + off[1]
    for f in sorted(glob.glob(os.path.join(d, "graph-*.json"))):
        j = json.load(open(f))
        for w in j.get("windows") or []:
            to(w["M"])
        if j.get("fallback"):
            to(j["fallback"])
        j["on_lidar"] = dict(sd=round(S["sd"], 3)); json.dump(j, open(f, "w")); n += 1
    json.dump(dict(theta=q, tx=float(off[0]), ty=float(off[1]), sd=S["sd"], halves=S["halves"], before=S["before"], after=S["after"], n=S["n"]), open(os.path.join(d, "lot.json"), "w")); return n


def walls(raw, lag, grids, graph, K):
    """A walk's building pieces where the graph has them -> X (n,2) on the map, N (n,2) facing out"""
    name = os.path.basename(os.path.normpath(raw)).replace("raw-", ""); p = os.path.join(graph, f"graph-{name}.json")
    if not os.path.exists(p):
        return None
    tr, broken, _, _ = TP.read_path(raw); i = np.flatnonzero(broken); bounds = (tr.t[i - 1] + tr.t[i]) / 2
    if lag and lag != "-" and os.path.exists(lag):
        L = TL.load(lag); of = L["b_of"]; ok = L["b_ok"][of]; t = L["b_t"][of].astype(float); P, lab = L["b_xyz"].astype(float), L["b_label"]; cam = tr.at(t)[1]; cam[ok] = L["b_gl"][of[ok], :3, 3]
    else:
        g = TL.read_points(raw)
        if g is None:
            return None
        t, P, lab = g["t"], g["xyz"], g["label"]; cam = tr.at(t)[1]; L = None
    k = np.isfinite(P).all(1) & (lab == BUILDING); T, X, C = [t[k]], [WG.plan(P[k])], [WG.plan(cam[k])]
    if L is not None and grids and os.path.isdir(grids):
        for i in np.flatnonzero((L["kind"] == "rdepth") & L["ok"] & (L["batch"] >= 0) & np.isin(L["how"], (1, 3)) & ~L["filled"]):
            stem = os.path.join(grids, str(L["name"][i]).rsplit(".", 1)[0]); G = TL.read_grid(stem + ".rdepth"); s = np.fromfile(stem + ".sem", "u1") if os.path.exists(stem + ".sem") else np.zeros(0, "u1")
            if G is None or len(s) < 4 + TL.NX * TL.NY:
                continue
            Q, z, conf, c = TL.grid_points((L, i), G); m = (s[4:4 + TL.NX * TL.NY][c] + 1 == BUILDING) & (conf >= K["sure"])
            if m.sum() >= 20:
                T.append(np.full(int(m.sum()), float(L["b_t"][L["batch"][i]]))); X.append(WG.plan(Q[m])); C.append(np.tile(WG.plan(L["gl"][i][:3, 3]), (int(m.sum()), 1)))
    t, P, cam = np.concatenate(T), np.concatenate(X), np.concatenate(C); z = np.linalg.norm(P - cam, axis=1); m = (z < 9.) & (z > .4)
    if m.sum() < 200:
        return None
    S = WG.patches(t[m], P[m], cam[m], z[m], bounds, dict(K, uprights=1e9, grounds=0)); u = S["up"]
    at = on_map(raw, p)
    a = np.concatenate([np.fromfile(f, "<f4")[:os.path.getsize(f) // 40 * 10].reshape(-1, 10) for f in TL._parts(raw, "track", "bin")]).astype(float); a = a[np.argsort(a[:, 0], kind="stable")]; odo = np.interp(S["t"][u], a[:, 0], a[:, 1]); X, N = np.full((u.sum(), 2), np.nan), np.full((u.sum(), 2), np.nan)
    for i, (o, p_, n_) in enumerate(zip(odo, S["P"][u], S["N"][u])):
        M = at(float(o))
        if M is not None:
            v = M @ np.r_[p_[0], p_[2], -p_[1], 1.]; w = M[:3, :3] @ np.r_[n_[0], 0, -n_[1]]; X[i], N[i] = (v[0], -v[2]), (w[0], -w[2])
    ok = np.isfinite(X).all(1); N = N[ok] / np.linalg.norm(N[ok], axis=1)[:, None]; return X[ok], N


def run(graph, lidar, W, K, trial=False):
    if not os.path.exists(lidar) or not glob.glob(os.path.join(graph, "graph-*.json")):
        say("THE LOT ON THE LIDAR: not asked (no lidar shapes, or no placing)."); return None
    X, N, w = [], [], []
    for i, (raw, lag, grids) in enumerate(W):
        got = walls(raw, lag, grids, graph, K)
        if got and len(got[0]):
            X.append(got[0]); N.append(got[1]); w.append(np.full(len(got[0]), i))
    if not X:
        say("THE LOT ON THE LIDAR: LEFT WHERE IT IS (no walls seen)."); return None
    S, why = ask(np.concatenate(X), np.concatenate(N), np.concatenate(w), roofs(lidar))
    if S is None:
        say(f"THE LOT ON THE LIDAR: LEFT WHERE IT IS ({why})."); return None
    if trial:
        say("THE LOT ON THE LIDAR: it would be moved so; only asked, nothing written."); return S
    n = write(graph, S); say(f"THE LOT ON THE LIDAR: MOVED so, all {n} walks by the one move, sure to {S['sd'] * IN:.0f} in."); return S


def selftest():
    import tempfile
    rng = np.random.default_rng(3); c = .3048
    def lot(H, reach, shift, turn, seen=lambda b, f: True, noise=.25, walks=4, wild=.1):
        """Houses (x, y, a, b, angle); the roofs on 1 m columns as the lidar draws them, the walls as walks saw them, all moved by one error"""
        g = np.zeros((260, 300), bool); yy, xx = np.indices(g.shape); px, py = (np.floor((xx + .5) * c) + .5), (np.floor((yy + .5) * c) + .5); X, N, w = [], [], []
        for b, (x, y, a, e, q) in enumerate(H):
            k, s = math.cos(q), math.sin(q); u, v = k * (px - x) + s * (py - y), -s * (px - x) + k * (py - y); g |= (np.abs(u) < a / 2 + reach[b] + .25) & (np.abs(v) < e / 2 + reach[b] + .25)
            for f, (nu, nv, l) in enumerate(((1, 0, e), (0, 1, a), (-1, 0, e), (0, -1, a))):
                if seen(b, f):
                    m = int(l * 40); o = rng.uniform(-l / 2, l / 2, m); d = rng.normal(0, noise, m); U = np.stack([nu * (a / 2 + d) - nv * o, nv * (e / 2 + d) + nu * o], 1); X.append(np.stack([k * U[:, 0] - s * U[:, 1] + x, s * U[:, 0] + k * U[:, 1] + y], 1)); z = rng.normal(0, .15, m); n = np.array([k * nu - s * nv, s * nu + k * nv])
                    N.append(np.stack([n[0] * np.cos(z) - n[1] * np.sin(z), n[0] * np.sin(z) + n[1] * np.cos(z)], 1)); w.append(rng.integers(0, walks, m))
        X, N, w = map(np.concatenate, (X, N, w)); bad = rng.uniform(size=len(X)) < wild; a = rng.uniform(0, 6.28, bad.sum()); X[bad] = rng.uniform([5, 5], [80, 70], (bad.sum(), 2)); N[bad] = np.stack([np.cos(a), np.sin(a)], 1); m = X.mean(0)
        return move(X, turn, np.array(shift), m), N @ np.array([[math.cos(turn), math.sin(turn)], [-math.sin(turn), math.cos(turn)]]), w, g, m
    def file(g, p):
        json.dump(dict(cellM=c, i0=0, j0=0, w=g.shape[1], h=g.shape[0], kinds=base64.b64encode(zlib.compress(g.astype(np.uint8).tobytes())).decode()), open(p, "w")); return roofs(p)
    said = []; hush = lambda s: said.append(s)  # noqa: E731
    H = [(25, 25, 14, 9, .3), (55, 30, 8, 6, -.4), (40, 55, 6, 6, 1.0)]
    with tempfile.TemporaryDirectory() as D:
        off = []
        for i, (shift, turn) in enumerate((((.45, -.25), 0.), ((-.3, .5), .02), ((.0, .4), -.015), ((.6, .3), .01))):
            X, N, w, g, m = lot(H, (.3, .6, .1), shift, turn); S, why = ask(X, N, w, file(g, f"{D}/l.json"), hush); assert S, why
            e = move(move(np.array([[25., 25], [55, 30], [40, 55]]), turn, np.array(shift), m), S["q"], S["t"], S["c"]) - [[25, 25], [55, 30], [40, 55]]; off.append(np.hypot(*e.T).max())
        assert max(off) < .12, off
        # a lot that already lies right is left alone; one house seen from one side only, or two sides that face alike, cannot say
        X, N, w, g, m = lot(H, (.3, .6, .1), (0, 0), 0.); S, why = ask(X, N, w, file(g, f"{D}/l.json"), hush); assert S is None or np.hypot(*S["t"]) < .1, (S and S["t"], why)
        X, N, w, g, m = lot(H[:1], (.3,), (.5, .2), 0., lambda b, f: f == 0); assert ask(X, N, w, file(g, f"{D}/l.json"), hush)[0] is None
        X, N, w, g, m = lot(H[:1], (.3,), (.5, .2), 0., lambda b, f: f in (0, 1)); assert ask(X, N, w, file(g, f"{D}/l.json"), hush)[0] is None            # an L of two sides: reach and shift are one
        # written into a placing, a wall's point lands where the move puts it
        X, N, w, g, m = lot(H, (.3, .6, .1), (.45, -.25), .02); S, _ = ask(X, N, w, file(g, f"{D}/l.json"), hush); M = dict(theta=.7, tx=3., ty=-8., s=1.01); json.dump(dict(windows=[dict(c=0., M=dict(M))], fallback=dict(M)), open(f"{D}/graph-1.json", "w")); write(D, S)
        J = json.load(open(f"{D}/graph-1.json")); p = np.array([[4., 9.]]); go = lambda M: WG.spin(p, M["theta"]) * M["s"] + [M["tx"], M["ty"]]  # noqa: E731
        for Q in (J["windows"][0]["M"], J["fallback"]):
            assert np.abs(go(Q) - move(go(M), S["q"], S["t"], S["c"])).max() < 1e-9
        assert all(len(s) < 889 for s in said); say(f"lot_on_lidar: ok (four lots put 14 to 27 in aside and up to 1.1 deg round: left {max(off) * IN:.1f} in off at the worst house)")


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    W, rest, i, trial = [], [], 0, "--try" in a; a = [x for x in a if x != "--try"]
    while i < len(a):
        if a[i] == "--walk":
            v = []; i += 1
            while i < len(a) and len(v) < 3 and not a[i].startswith("--"):
                v.append(a[i]); i += 1
            W.append(tuple(v + [None] * (3 - len(v)))); continue
        rest.append(a[i]); i += 1
    if len(rest) != 2 or not W:
        print(__doc__); return 1
    run(rest[0], rest[1], W, dict(WG.KNOBS), trial); return 0


if __name__ == "__main__":
    sys.exit(main())
