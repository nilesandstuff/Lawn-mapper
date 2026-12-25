"""
THE 3D VIEW'S DOTS AGAINST THE CLEAN TWIN (core session, 2026-12-25; docs/TWIN-TUNING.md 6.71, its rule 3). The second lot only: there is no twin of the first.

    python -I scan/tools/tune_dots.py clean.npz twin-map.json <name>=<mapcloud.bin> [<name>=<mapcloud.bin> ...]
    python -I scan/tools/tune_dots.py --selftest

A dot the map took for ground is held to the nearest level of its own square foot of the twin; a dot it took for built to the wall of the twin it stands before, behind or in
(within 3 ft), where the twin saw that very foot of wall. The view's heights and the twin's need not start from the same zero, and a wall may be laid some inches off: so one
middle is taken out a 12 ft tile of ground, and one a wall, over ALL the file's dots there, and what is left is how thick and how rough the thing is drawn. How far the walls'
middles stand off is said beside it. Files are told apart dot by dot by the share of the other looks that agree (asked.py), where they have it. Judges, never an input.
"""
import gzip
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FT, IN, TILE, NEAR = .3048, .0254, 12 * .3048, 3 * .3048


def read(path):
    b = gzip.decompress(open(path, "rb").read()); n = int.from_bytes(b[4:8], "little"); h = json.loads(b[8:8 + n]); at = [8 + n + -(8 + n) % 4]

    def part(count, kind="u1"):
        a = np.frombuffer(b, kind, count, at[0]); at[0] += a.nbytes + -a.nbytes % 4; return a
    N, g = h["n"], h["grid"]; pos = part(3 * N, "<i2").reshape(-1, 3) / 100.; col = part(4 * N).reshape(-1, 4); used = part(N); part(g["w"] * g["h"]); part(g["w"] * g["h"]); part(N); part(N)
    sh = part(N).astype(float) if h.get("asked") else np.full(N, 255.)
    return dict(P=pos + [*h["middle"], 0.], kind=col[:, 3], used=used, share=np.where(sh > 200, np.nan, sh / 200))


def middles(k, x):
    """The middle of x over each k, laid back on the rows"""
    u, i = np.unique(k, return_inverse=True); o = np.lexsort((x, i)); n = np.bincount(i); s = np.cumsum(n) - n; return x[o][s + n // 2][i], i, n


def held(T, M, D):
    """-> {"ground": (rows, inches off), "walls": (rows, inches off its wall's middle, inches the walls' middles stand off)}"""
    from tune_clean import FACE, PHANTOM, SQ, on_face
    B = np.linalg.inv(M); X = D["P"] @ B[:3, :3].T + B[:3, 3]; out = {}
    r = np.flatnonzero(D["used"] == 1); y = X[r]; far = np.inf
    for _ in range(4):          # (the zero of the heights first: the nearest level is only the right one once it is known)
        g = T.ground_at(y); ok = g["ok"]; far = float(np.median(g["err"][ok])) if ok.any() else 0.; y = y - [0, far, 0]
    zero = float(np.median((X[r] - y)[:, 1])) if len(r) else 0.
    g = T.ground_at(y); ok = np.flatnonzero(g["ok"] & (np.abs(g["err"]) < 1.)); t = np.floor(y[ok][:, [0, 2]] / TILE).astype(int); e = g["err"][ok]
    m, _, n = middles(t[:, 0] * 100003 + t[:, 1], e) if len(ok) else (e, 0, 0); out["ground"] = (r[ok], np.abs(e - m) / IN)
    F, C, may = T.T["f"], T.T["c"], T.may("wall", "wall_place"); r = np.flatnonzero((D["used"] == 2) | (D["used"] == 3)); Y = X[r] - [0, zero, 0]; best, who = np.full(len(r), NEAR), np.full(len(r), -1)
    for f in np.flatnonzero(may & (F["mark"] != PHANTOM)):
        k = np.flatnonzero(np.linalg.norm(Y - F["centre"][f], axis=1) < np.hypot(F["half_l"][f], F["half_h"][f]) + NEAR); u, v, d = on_face(F, f, Y[k]); a, b = np.floor(u / SQ).astype(int), np.floor(v / SQ).astype(int)
        q = (a >= 0) & (a < F["nu"][f]) & (b >= 0) & (b < F["nv"][f]); c = T._cells[f] + a * F["nv"][f] + b; q[q] = C["state"][c[q]] == FACE; d = np.where(q, d - np.clip(d, C["lo"][np.where(q, c, 0)], C["hi"][np.where(q, c, 0)]), np.inf)
        w = np.abs(d) < np.abs(best[k]); best[k[w]] = d[w]; who[k[w]] = f
    ok = np.flatnonzero(who >= 0); m, i, n = middles(who[ok], best[ok]) if len(ok) else (best[ok], np.zeros(0, int), np.zeros(0)); mm = np.array([abs(m[i == j][0]) / IN for j in np.flatnonzero(n >= 50)])
    out["walls"] = (r[ok], np.abs(best[ok] - m) / IN, mm); return out


def told(name, D, H, say=print):
    p = lambda v: " / ".join(f"{x:.1f}" for x in np.percentile(v, (50, 80, 95))) if len(v) >= 50 else "too few"; res = {}
    for z in ("ground", "walls"):
        r, e = H[z][:2]; s = D["share"][r]; sets = [("every dot", np.ones(len(r), bool))]
        if np.isfinite(s).any():
            sets += [("half or more agree", s >= .5), ("a quarter to a half", (s >= .25) & (s < .5)), ("under a quarter", s < .25), ("nobody else looked", np.isnan(s))]
        res[z] = {nm: (int(k.sum()), np.percentile(e[k], (50, 80, 95)).tolist() if k.sum() >= 50 else None) for nm, k in sets}
        say(f"  {name}: {z}, off the twin's, 50 / 80 / 95 of 100, in: " + "; ".join(f"{nm} {p(e[k])} ({k.sum():,})" for nm, k in sets) + (f"; the walls' own middles off it {p(H[z][2]) if len(H[z][2]) >= 50 else ' / '.join(f'{x:.1f}' for x in np.percentile(H[z][2], (50, 80)))} ({len(H[z][2])} walls)." if z == "walls" and len(H[z][2]) else "."))
    return res


def main():
    from tune_clean import Clean
    T, J = Clean(sys.argv[1]), json.load(open(sys.argv[2])); M = np.array(J["M"], float).reshape(4, 4); print("THE 3D VIEW'S DOTS AGAINST THE CLEAN TWIN (one middle taken out a 12 ft tile of ground and a wall):")
    for a in sys.argv[3:]:
        nm, f = a.split("=", 1); D = read(f); told(nm, D, held(T, M, D))


def selftest():
    """A wall and a floor drawn 1 in and 6 in thick, the thick half said to be ill borne out; heights from another zero, the wall laid 5 in off"""
    import tempfile
    import tune_clean as TC
    r = np.random.default_rng(1); n = 4000; SQ = TC.SQ
    with tempfile.TemporaryDirectory() as d:
        J = dict(ix=np.repeat(np.arange(-20, 20), 40), iz=np.tile(np.arange(-20, 20), 40)); k = len(J["ix"]); z = np.zeros(k)
        F = dict(centre=np.array([[0., 10 * SQ, 3.]]), along=np.array([[1., 0, 0]]), up=np.array([[0, 1., 0]]), normal=np.array([[0, 0, -1.]]), half_l=np.array([10 * SQ]), half_h=np.array([5 * SQ]), nu=np.array([20]), nv=np.array([10]), mark=np.zeros(1, "u1"), judges=np.array([TC.BIT["wall_place"]], np.uint32), fold=np.zeros(1, "u1"))
        C = dict(face=np.zeros(200, int), state=np.full(200, TC.FACE, "u1"), lo=np.zeros(200), hi=np.zeros(200))
        TC.write_clean(f"{d}/clean.npz", dict(g=dict(J, y=z, gx=z, gz=z, lo=z, hi=z, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=np.zeros(k, "u1")), f=F, c=C), dict(v=1)); T = TC.Clean(f"{d}/clean.npz")
        bad = np.arange(n) % 2 == 1; s = np.where(bad, 6, 1) * IN; e = r.normal(0, 1, n) * s; G = np.c_[r.uniform(-5, 5, n), e, r.uniform(-5, 2, n)]; W = np.c_[r.uniform(-2.9, 2.9, n), r.uniform(1.7, 4.3, n), 3 + e + 5 * IN]; a = .5; M = np.eye(4); M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]; M[:3, 3] = 4, 7, 50
        P = np.r_[G, W] @ M[:3, :3].T + M[:3, 3] + [0, 0, .7]; D = dict(P=P, used=np.repeat([1, 2], n), share=np.tile(np.where(bad, .1, .9), 2), kind=np.zeros(2 * n)); H = held(T, M, D); R = told("made up", D, H)
        for z in ("ground", "walls"):
            assert R[z]["every dot"][0] > .95 * n and .5 < R[z]["half or more agree"][1][0] < .9 and 3 < R[z]["under a quarter"][1][0] < 5, (z, R[z])
        assert abs(H["walls"][2][0] - 5) < .5, H["walls"][2]
    print("tune_dots selftest: ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
