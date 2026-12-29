"""A made-up house walked round on three sides, for walls_why.py's self-test (docs/TWIN-TUNING.md 6.90 (7)): the yard of scratchpad d690/faceA, with side A in two parts so that seven faces can be told apart.
Its photos hold the real walks' kind of depth error: by walk, by photo, by patches of a photo, by cell, strays, and a little short from afar. Glass reads 3 ft behind. The DRAWING is made here and not by surfaces.py, so that how far out each wall is drawn is known. No real lot is in it. Feet inside; what is handed on is metres on the map, z up."""
import base64
import json
import math
import os
import re
import zlib

import numpy as np
from scipy import ndimage

FT = .3048
S, NX, NY = 84, 72, 128                               # squares a side; a photo's columns and cells
PH = np.radians(17.); T0, N0 = np.array([np.cos(PH), np.sin(PH)]), np.array([-np.sin(PH), np.cos(PH)]); MID = np.array([S / 2 + .3, S / 2 - .2])
K5 = 14 * np.tan(np.radians(5))
POLY = np.array([[-22, -14], [3, -14], [3, -12.5], [22, -12.5], [22, 0], [22 - K5, 14], [8, 14], [8, 16], [1, 16], [1, 14], [-22, 14]], float)      # A in two parts, 1.5 ft apart; B, its second half turned in by 5 degrees; C with a bay; D, never walked by
NAMED = {0: "A1", 2: "A2", 3: "B1", 4: "B2", 5: "C1", 7: "bay", 9: "C2", 10: "D"}
OUT = {0: "own", 3: "shape by walls", 5: "shape alone"}      # the walls drawn a foot out, and which way; A2, B2, the bay and C2 are drawn right: of the six that photos can tell, half and half
GLASS = [(0, -4, 1, 3., 6.5), (2, 14, 18, 3., 6.5), (7, 4, 8, 3., 6.5), (9, -8, -2, 0., 6.8)]      # side, along it, up: windows, and a glass door


def plan(u, v):
    """The house's feet -> the map's feet"""
    return MID + np.multiply.outer(np.asarray(u, float), T0) + np.multiply.outer(np.asarray(v, float), N0)


def things():
    """Upright pieces: (u0, v0, u1, v1, from, to, how much of it stops a look, name, side)"""
    R = [(*POLY[i], *POLY[(i + 1) % len(POLY)], 0, 9.5, 1., "wall", i) for i in range(len(POLY))]; box = lambda u0, v0, u1, v1, h, n: [(*a, *b, 0, h, 1., n, -1) for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0)))]  # noqa: E731
    R += box(8, -15.5, 11, -13, 3., "unit")                    # an outdoor unit, half a foot off A2
    R += [(-16, -16.2, -10, -16.2, 0, 4., .45, "shrub", -1), (-20, 20, -10, 20, 0, 3.2, .35, "rail", -1)]      # a bare shrub 2.2 ft before A1; a porch's rail 6 ft before C2, on posts
    for u in (-20, -15, -10):
        R += box(u - .25, 19.75, u + .25, 20.25, 8., "post")
    return R


def look(rng, cam, az, el, R):
    """Rays -> range to the nearest thing, which piece it is (-1 the ground, -2 the sky)"""
    d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], 1); best = np.where(d[:, 2] < 0, cam[2] / np.maximum(-d[:, 2], 1e-9), 99.); who = np.where(d[:, 2] < 0, -1, -2)
    for j, r in enumerate(R):
        p, e = np.array(r[:2]), np.array(r[2:4]) - r[:2]; M = d[:, 1] * e[0] - d[:, 0] * e[1]; M = np.where(np.abs(M) < 1e-9, 1e-9, M); w = p - cam[:2]; t, s = (w[1] * e[0] - w[0] * e[1]) / M, (d[:, 0] * w[1] - d[:, 1] * w[0]) / M; z = cam[2] + t * d[:, 2]; ok = (t > .3) & (t < best) & (s >= 0) & (s <= 1) & (z >= r[4]) & (z <= r[5])
        if r[6] < 1:
            ok &= rng.random(len(t)) < r[6]
        best, who = np.where(ok, t, best), np.where(ok, j, who)
    return d, best, who


def shoot(seed, walks=5, photos=70, deep=0., apart=5., scale=.03, bump=.03, cell=.02, stray=.08, near=(6, 18), short=.03):
    """-> [photo], as walls_why.py reads them (eave_edges.py's: az, els, f, l). photos: a walk; deep: ft every built cell reads too far; apart: in, how far the walks lie from each other"""
    rng = np.random.default_rng(seed); R = things(); nm = np.array([r[7] for r in R] + ["sky", "ground"], object); side_ = np.array([r[8] for r in R] + [-1, -1]); G = []
    for w in range(walks):
        sh, base = rng.normal(0, apart / 12, 2), rng.uniform(*near)
        for i in range(photos):
            side = rng.integers(0, 3); o = np.clip(base + rng.normal(0, 3.5), 4.5, 26); a = rng.uniform(-15, 15) if side == 1 else rng.uniform(-24, 24); (u, v), f = (((a, -14 - o), np.pi / 2), ((22 + o, a), np.pi), ((a, 14 + o), -np.pi / 2))[side]; cam = np.array([u, v, 5. + rng.normal(0, .4)]); face, tip = f + rng.normal(0, .45), rng.normal(-.08, .18)
            ca, ce = face + np.arctan(((np.arange(NX) + .5) / NX * 2 - 1) * .42), tip + np.arctan(((np.arange(NY) + .5) / NY * 2 - 1) * .74); A, E = (q.ravel() for q in np.meshgrid(ca, ce, indexing="ij")); d, r, who = look(rng, cam, A, E, R); hit, name, wall = cam + d * r[:, None], nm[who], side_[who]; behind = np.zeros(len(r))
            for q, u0, u1, z0, z1 in GLASS:
                behind[(wall == q) & (hit[:, 0] > u0) & (hit[:, 0] < u1) & (hit[:, 2] > z0) & (hit[:, 2] < z1)] = 3.
            b = ndimage.zoom(rng.normal(0, 1, (6, 10)), (NX / 6, NY / 10), order=1).ravel(); e = rng.normal(0, scale) * r + rng.normal(0, 1.5 / 12) + b * bump * r + rng.normal(0, 1, len(r)) * (cell * r + .06) - short * np.maximum(0, r - 10) / 10 * r; e = np.where(rng.random(len(r)) < stray, rng.normal(0, .12 * r + .3), e)
            built = np.isin(name, ("wall", "unit", "rail", "post")) | ((name == "shrub") & (rng.random(len(r)) < .35)); m = r + behind + e + deep * built; some = (r < 30) & (rng.random(len(r)) < .45 * (1 - np.clip((r - 6) / 25, 0, .6))) & (m > 1) & (m < 40)
            G.append(dict(C=np.r_[(plan(u, v) + sh) * FT, cam[2] * FT], az=np.pi / 2 - (ca + PH), els=ce, f=(np.where(some, m, 0) * FT).reshape(NX, NY).astype(np.float32), l=np.where(name == "sky", 4, np.where(built, np.where(rng.random(len(r)) < .1, 0, 1), 5)).reshape(NX, NY).astype(np.uint8), t=2.5 * i, walk=w, laid=True, smooth=False))
    return G


def within(u, v, V):
    """Points of the outline's own feet inside it"""
    c = np.zeros(len(u), bool)
    for a, b in zip(V, np.roll(V, -1, 0)):
        c ^= ((a[1] > v) != (b[1] > v)) & (u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return c


def inside(P, V):
    h = P - MID; return within(h @ T0, h @ N0, V)


def touched(V):
    """The map's squares that any of this outline lies in"""
    y, x = np.indices((S, S)); f = (np.arange(10) + .5) / 10; return np.any([inside(np.c_[(x + a).ravel(), (y + b).ravel()], V) for a in f for b in f], 0).reshape(S, S)


def drawing(out=1., which=OUT):
    """Every square the house lies in, and past these walls what a wall `out` ft farther out would lie in -> solid, and by way: own, shape, walls"""
    right = touched(POLY); sol, own, shape, walls = right.copy(), right.copy(), right.copy(), right & ~ndimage.binary_erosion(right)
    for i, how in which.items():
        a, b = POLY[i], POLY[(i + 1) % len(POLY)]; t = (b - a) / np.hypot(*(b - a)); n = np.array([t[1], -t[0]]); more = touched(np.array([a - .5 * n, a + out * n, b + out * n, b - .5 * n])[::-1]) & ~right; sol |= more; own |= more if how == "own" else False; shape |= more if how != "own" else False; walls |= more if how == "own" else False
        if how == "shape alone":                               # (nothing of the walks' own by that wall)
            y, x = np.indices((S, S)) + .5; h = np.stack([x, y], -1) - MID; q = np.stack([h @ T0, h @ N0], -1) - a; walls &= ~((np.abs(q @ n) < 6) & (q @ t > -6) & (q @ t < np.hypot(*(b - a)) + 6))
    return sol, dict(solid=sol, own=own, shape=shape, plane=np.zeros((S, S), bool), fill=np.zeros((S, S), bool), walls=walls)


pack = lambda a, t=np.uint8: base64.b64encode(zlib.compress(np.asarray(a).astype(t).tobytes())).decode()  # noqa: E731


def made(d, sol, layers, ij=(0, 0), roof=None):
    """A made map's folder: structures.json, lidar-built.json and square-tops.npz, as tune-make.sh study=default+tops leaves them (what walls_why.py reads of them)"""
    os.makedirs(d, exist_ok=True); h, w = sol.shape; top = np.where(sol, 29, 0); json.dump(dict(cellM=FT, i0=ij[0], j0=ij[1], w=w, h=h, kinds=pack(np.where(sol, 4, 0)), tops=pack(top), seenTops=pack(top)), open(f"{d}/structures.json", "w")); at = np.flatnonzero(sol)
    json.dump(dict(cellM=FT, i0=ij[0], j0=ij[1], w=w, h=h, kinds=pack(sol * 0 if roof is None else roof), ground=pack(sol * 0, "<i2"), groundBaseM=0.), open(f"{d}/lidar-built.json", "w")); np.savez_compressed(f"{d}/square-tops.npz", grid=np.array([*ij, w, h]), cell=FT, at=at, kind=np.full(len(at), 4), top=np.full(len(at), 29), **{f"all_{k}": v for k, v in layers.items()}); return d


def twin(d, V=POLY, at=plan, things_=((8, -15.5, 11, -13, 2), (-16, -17, -10, -15.4, 1)), box=(-3., -3., 29., 29.), low=0.):
    """The clean twin of this outline and its evidence on a fused grid, in tune_shapes.py's own formats -> clean, on the map, grid, evidence. things_: what else stands, and what the twin calls it; low: m, where the ground lies"""
    import held_twin as HT
    W = []
    for i in range(len(V)):
        a, b = at(*V[i]), at(*V[(i + 1) % len(V)]); t = (b - a) / np.hypot(*(b - a)); W.append(((a * FT, b * FT), np.array([t[1], -t[0]]), 9.5 * FT, False, True))
    clean, on = HT.made_twin(d, W, HT.frame(37, 1., (3., -2.))); M = HT.frame(37, 1., (3., -2.)); M[2, 3] += low; json.dump(dict(M=M.ravel().tolist(), ok=True), open(on, "w")); nz, z0 = 12, low - 1.; east, north = np.arange(box[0], box[2], .5) + .25, np.arange(box[1], box[3], .5)[::-1] + .25; w, h = len(east), len(north); g, ev = f"{d}/grid", f"{d}/evidence"; os.makedirs(g); os.makedirs(ev); [np.ascontiguousarray(x).astype("<f4").tofile(f"{g}/grid-{k}.f32") for k, x in (("east", east), ("north", north), ("ground", np.full((h, w), low)))]; json.dump(dict(w=w, h=h, nz=nz, z0=z0, dz=1.), open(f"{g}/grid.json", "w")); json.dump(dict(w=w, h=h, nz=nz, z0=z0, dz=1., met=[True, True], placed=True), open(f"{ev}/evidence.json", "w"))
    E, N = np.meshgrid(east / FT, north / FT); o, eu, ev_ = at(0, 0), at(1, 0) - at(0, 0), at(0, 1) - at(0, 0); P = np.c_[E.ravel(), N.ravel()] - o; u, v = P @ eu, P @ ev_; in_ = within(u, v, V); v_ = np.full((w * h, nz), 3, np.uint8); up = np.arange(nz) - .5; v_[:, up < .3] = 0; v_[np.ix_(in_, (up > 0) & (up < 9.5 * FT))] = 2
    for a, b, c, e, k in things_:
        v_[np.ix_((u > a - .5) & (u < c + .5) & (v > b) & (v < e), (up > 0) & (up < 1.6))] = k
    [(v_ if k == "verdict" else 0 * v_).tofile(f"{ev}/ev-{k}.u8") for k in ("verdict", "fill", "trunk", "flip", "why")]; return clean, on, g, ev


def along(P, reach=1.):
    """By place on the map (m): what of the yard is there: plain, a corner, behind the unit, the shrub or the porch, glass"""
    h = P / FT - MID; u, v = h @ T0, h @ N0; out = np.full(len(P), "plain", object)
    for i in range(len(POLY)):
        a, b = POLY[i], POLY[(i + 1) % len(POLY)]; t = (b - a) / np.hypot(*(b - a)); q = np.stack([u, v], 1) - a; on = np.abs(q @ [t[1], -t[0]]) < 2; s = q @ t; out[on & (((s > -1) & (s < 1.5)) | ((s > np.hypot(*(b - a)) - 1.5) & (s < np.hypot(*(b - a)) + 1)))] = "corner"
    for k, a, b, c, e in (("the shrub", -16.5, -9.5, -16, -12), ("the unit", 7.5, 11.5, -14.5, -10.5), ("the porch", -20.5, -9.5, 12, 16), ("a glass door", -8.5, -1.5, 12, 16)):
        out[(u > a) & (u < b) & (v > c) & (v < e)] = k
    return out


# ---------------------------------------------------------------- the self-test

def held(F, more=-4.):
    """The lines the walks would hold: one a face, along the middle of its outermost squares: 4 in inside of where the drawing ends, so that a right drawing's reads some 2 in out"""
    import held_twin as HT
    L = []
    for i, f in enumerate(np.unique(F["wall"])):
        k = np.flatnonzero(F["wall"] == f); u = (F["Q"][k] - F["Q"][k[0]]) @ F["T"][k[0]]; a, b = F["Q"][k[0]] + (u.min() - .15) * F["T"][k[0]], F["Q"][k[0]] + (u.max() + .15) * F["T"][k[0]]; L.append(HT.line_off(a, b, F["N"][k[0]], more, 2, i))
    return HT.join(L)


def one_yard(d, seed=0, out=1., which=OUT, lines=True, moved=0, **kw):
    """The yard asked as the lot with the twin is -> the numbers, the log, and what was asked. moved: ft the whole map and the walks on it lie east of the twin"""
    import walls_why as WW
    os.makedirs(d); T = twin(f"{d}/twin"); sol, lay = drawing(out, which); r = touched(POLY); sol, lay = np.roll(sol, moved, 1), {k: np.roll(v, moved, 1) for k, v in lay.items()}; m = made(f"{d}/map", sol, lay, roof=r | (drawing(out, {0: "own"})[0] if out else r)); log = []; flat = lambda p: np.zeros(len(p)); A = WW.asked(m, T[:2], T[2:], flat, log.append); G = [dict(p, C=p["C"] + np.r_[moved * FT, 0, 0]) for p in shoot(seed, **kw)]; J = WW.with_twin(m, T[:2], T[2:], G, held(A[3]) if lines else None, flat, log.append); return J, log, A, G  # noqa: E731


def rules(say):
    """The words of the rows, and the three runs' one, by hand"""
    import tempfile

    import walls_why as WW
    assert [WW.beaten(np.array(a, float), np.array(b, float))[0] for a, b in (((3, 3, 3, 3), (4, -4, 4, 4)), ((3.1, 3.1, 3.1, 3.1), (4, 4, 4, 4)), ((1, 1, 8, 1), (0, 0, 16, 0)), ((4, 4, 4, -4), (4, 4, 4, 4)), ((5, 5), (4, 4)))] == ["GO", "BETWEEN", "BETWEEN", "STOP", "STOP"] and np.allclose(WW.others(np.array([0., 12, 12, 0])), [-12, 12, 12, -12]) and np.allclose(WW.others(np.array([12., 12, 12])), 0)
    # the lot's own shift: as tune_shapes.py fits it, and which way
    import tune_shapes as TS
    n = np.array([[1, 0], [0, 1], [-1, 0], [0, -1], [.8, .6]]); y = 2 + n @ [3., -5.]; q = WW.shift_of(y, n); f = np.repeat(np.arange(5), 150); b = TS.shift_or_bulge(f, y[f] * .0254, f >= 0, np.arange(5), n); assert np.allclose(q[0], (3, -5), atol=.02) and abs(np.hypot(*q[0]) - b[1] / .0254) < .02 and abs(q[1] - b[0] / .0254) < .02 and WW.shift_of(y[:3], n[:3]) is None and WW.shift_of(y[[0, 0, 0, 0]], n[[0, 0, 0, 0]]) is None
    with tempfile.TemporaryDirectory(prefix="walls-why-") as d:
        go = {str(k): "GO" for k in range(1, 6)}

        def rule(six=go, five=go, one=dict([("5", "GO")]), void=0, order=(0, 1, 2), code="aaa", was="kept"):
            w = (["11", "12", "13"], ["11", "12"], ["21"]); [json.dump(dict(tool="walls-why", word="VOID" if void == i + 1 else "ROWS", void=["x"] if void == i + 1 else [], first=i == 2, walks=w[i], rows=r, code=code if i == 2 else "aaa", held_to=was if i == 1 else "kept" if not i else None), open(f"{d}/{i}.json", "w")) for i, r in enumerate((six, five, one))]; return WW.together([f"{d}/{i}.json" for i in order], lambda s: None)
        assert rule() == "GO" and rule(void=2) == rule(code="bbb") == rule(was=None) == "VOID" and rule({**go, "3": "STOP"}) == "STOP" and rule({**go, "4": "BETWEEN"}) == "BETWEEN" and rule(five={**go, "1": "STOP"}) == "BETWEEN" and rule(five={**go, "1": "BETWEEN", "5": "NOT TOLD"}) == "GO" and rule(one={"5": "NOT TOLD"}) == "BETWEEN" and rule(one={}) == "BETWEEN" and rule(one={"5": "STOP"}) == "STOP" and rule({**go, "5": "NOT TOLD"}) == "BETWEEN" and rule({}, five={}) == "BETWEEN"
        for o in ((1, 0, 2), (2, 1, 0), (0, 2, 1)):
            try:
                rule(order=o); raise RuntimeError("three runs in another order were taken")
            except AssertionError:
                pass
        # a map's square changed in kind, in top or in seen top is another map
        sol, lay = drawing(); a = made(f"{d}/a", sol, lay); b = made(f"{d}/b", sol, lay); assert WW.same_map(a, b) == 0; j = json.load(open(f"{b}/structures.json"))
        for k in ("kinds", "tops", "seenTops"):
            q = np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8).copy(); q[[5, 900]] ^= 1; json.dump({**j, k: pack(q)}, open(f"{b}/structures.json", "w")); assert WW.same_map(a, b) == 2, k
        json.dump({**j, "i0": 1}, open(f"{b}/structures.json", "w")); assert WW.same_map(a, b) is None
    say("  the rows' words, the lot's shift, the three runs' one word, a map that is not the kept one: as written")


def clean_log(log):
    bad = [s for s in log if len(s) >= 890 or re.search(r"key-|raw-|\bnan\b|\binf\b|\d\.\d{4}|\b(north|south|east|west)", s)]; assert not bad, ("a line too long for the log, or with what it may not hold", bad[0][:300])


def yards(d, say, seeds=(0,)):
    # (six yards of this make were asked, 0 to 5, before the word was chosen to be tested on 0, 1 and 5: the uneven one came out GO in those three and BETWEEN in 2, 3 and 4, by 48 to 51 ft told where 60 are asked, or by walks lying apart; never STOP. Depth 10 in too deep STOPPED at row 3 in 0, 1, 3 and 4 and was BETWEEN in 2 and 5. Alike walls stopped at row 4 in all six)
    import walls_why as WW
    w = lambda J: " ".join(f"{k} {v}" for k, v in WW.words(J).items())  # noqa: E731
    for s in seeds:
        J, log, A, G = one_yard(f"{d}/uneven{s}", s); clean_log(log); F = A[3]; r, two = J["three"]["reads"][0], J["two"]; say(f"  every other wall a foot out: told {two['ft']} ft of {two['faces']} faces, the face {r['off'][0]:.1f} / {r['off'][1]:.1f} in off (50 / 80%), against one number {r['drawn'][0]:.1f} to {r['drawn'][1]:.1f}, held {r['held'][0]:.1f} to {r['held'][1]:.1f}; left out {100 * J['five']['share']:.0f}% of {J['five']['ft']} ft; {w(J)}"); assert set(WW.words(J).values()) == {"GO"} and not J["void"] and len(WW.words(J)) == 5, (w(J), J["void"], log)
        if s == seeds[0]:
            say("\n".join("      " + x[:400] for x in log if x[:3] in ("(A)", "   ", "THE", "WHE", "HEL", "5, "))) if say is print and "loud" in os.environ.get("WALLS_WHY", "") else None
        # what a shrub and a unit hide is silent; glass is; the plain wall is told
        R = WW.told(F, WW.looks(F, G)); k, seen = along(F["twin"]), R["why"] != WW.NOLOOK; tell = {x: (R["why"][(k == x) & seen] == WW.TOLD).mean() for x in np.unique(k[seen])}; say("     told, of the feet any photo looked at: " + ", ".join(f"{x} {100 * v:.0f}%" for x, v in tell.items())); assert tell["the shrub"] <= .2 and tell["the unit"] <= .2 and tell["a glass door"] <= .2 and tell["plain"] >= .5, tell
        # another wall's word
        ok = R["why"] == WW.TOLD; ids = np.unique(F["wall"][ok]); c = [np.median((R["face"] - F["end"])[ok & (F["wall"] == f)]) for f in ids]; Q = dict(R, face=R["face"].copy())
        for i, f in enumerate(ids):
            Q["face"][F["wall"] == f] += c[i - 1] - c[i]
        q = WW.rows(F, Q, dict(off=np.zeros(0), at=np.zeros(0, int)), lambda x: None); say(f"     each wall given the next one's word: {w(q)}"); assert q["four"]["word"] != "GO", q
        if s == seeds[0]:          # (A): what was put there by hand, by the way it was
            a = J["ways"]; t = {x: sum(v["sqft"] for k, v in a.items() if k.startswith(x)) for x in ("the walks' own", "the lidar's shape alone, wall", "the lidar's shape alone, none")}; say("     (A) of what was drawn a foot out: " + ", ".join(f"{x} {v:.0f} sq ft" for x, v in t.items())); want = {x: sum(F["false"][F["wall"] == i].sum() for i, h in OUT.items() if h == y) for x, y in zip(t, ("own", "shape by walls", "shape alone"))}; assert J["adds"][2] and all(abs(t[x] - want[x]) < 1. + .05 * want[x] and t[x] > 4 for x in t) and sum(v["past"] for v in a.values()) < .8 * J["adds"][1], (t, want)
            D = dict(A[2]); m = D["all_solid"].copy(); m[:, :S // 2] = False; D["all_solid"] = m; x = WW.second(A[0], A[1], D, A[4], F, R, WW.looks(F, G), None, lambda x: None); assert not x["adds"][2], "a dump of another map adds up"
    J, log, *_ = one_yard(f"{d}/even", 0, which={i: "own" for i in range(len(POLY))}); clean_log(log); r = J["three"]["reads"][0]; say(f"  all walls a foot out alike: one number leaves {r['drawn'][1]:.1f} in, the own word {r['drawn'][0]:.1f}; {w(J)}"); assert J["four"]["word"] != "GO", w(J)
    J, log, *_ = one_yard(f"{d}/moved", 0, moved=1); clean_log(log); (a, b), g = J["three"]["reads"], J["three"]["shift"]; say(f"  the uneven one, all of it laid a foot east of the twin: the shift told {np.hypot(*g):.0f} in; the face {a['off'][0]:.1f} in off as the map lies, {b['off'][0]:.1f} with it out; row 4 {a['four']} and {b['four']}; {w(J)}"); assert 9 < g[0] < 15 and abs(g[1]) < 8 and b["off"][0] < a["off"][0] and b["three"] == b["four"] == "GO" and J["three"]["word"] == a["three"] != "GO" and J["four"]["word"] == a["four"] != "GO", (g, w(J))
    J, log, *_ = one_yard(f"{d}/tenth", 0, photos=7); clean_log(log); say(f"  a tenth of the photos: told {J['two']['ft']} ft; {w(J)}"); assert not J["one"]["word"] == J["two"]["word"] == "GO", w(J)
    J, log, *_ = one_yard(f"{d}/deep", 0, deep=10 / 12); clean_log(log); say(f"  every depth 10 in too deep: {J['three']['reads'][0]['off'][0]:.1f} in off; {w(J)}"); assert J["three"]["word"] == "STOP", w(J)


def squares(d, say):
    """The dump of surfaces.py's own made-up walks (tune_tops.py's): every solid square is in it, by the way that put it there"""
    import tune_tops as TT
    import walls_why as WW
    os.makedirs(d); [TT._walk(f"{d}/m1-{q}", q, 7 + q) for q in range(2)]; TT._lidar(f"{d}/l.json"); a, b = TT._made(d, "", "plain"), TT._made(d, "tops", "tops"); same = TT._same(a, b); assert all(x[1] for x in same) and WW.same_map(a, b) == 0, same
    D = TT.read_dump(b); j = json.load(open(f"{b}/structures.json")); k = np.frombuffer(zlib.decompress(base64.b64decode(j["kinds"])), np.uint8).reshape(j["h"], j["w"]); g = {q: D[f"all_{q}"] for q in ("solid", "own", "shape", "plane", "fill", "walls")}; n = g["solid"].sum(); some = g["own"] | g["shape"] | g["plane"] | g["fill"]; assert all(v.shape == k.shape and v.dtype == bool for v in g.values()) and np.array_equal(g["solid"], k == 4) and tuple(D["grid"]) == (j["i0"], j["j0"], j["w"], j["h"]) and (g["solid"] & some).sum() > .97 * n and g["own"].any() and g["shape"].any(), (n, (g["solid"] & some).sum())
    say(f"  surfaces.py's own dump: with the word and without the same files ({', '.join(x[0] for x in same)}); of {n} solid squares " + ", ".join(f"{q} {(v & g['solid']).sum()}" for q, v in g.items() if q != "solid") + f", none of these ways {(g['solid'] & ~some).sum()}")


def files(d, say):
    """The whole of `run` on files as the store leaves them (eave_edges.py's own: a walk laid and one the reference put, each with a turn, shift, size and height of its own), two of its walls drawn a foot out. (Its walls lie on the squares' very lines, where a square that only touches a wall is part of a right drawing too)"""
    import shutil

    import eave_edges as EE
    import eaves as EV
    import edges_yard as EY
    import walls_why as WW
    Y = EE.yard(5); up = 200.; made_ = EY.made_map(f"{d}/map", ground=up); W = []
    for n, (name, at, ref, zero) in enumerate((("1000000000001", (.8, 4., -9., 1.03, 1.7), False, 0.), ("1000000000002", (-2.1, -6., 3., .97, 0.), True, .9))):
        G = EE.walked(Y, 105 + 400 * n, n=150, tour=.95); g = np.random.default_rng(3); raw = EY.on_disk(d, name, [dict(im=np.full((640, 288), 90, np.uint8), lab=p["L"], C=(p["C"] + [0, 0, up]) / FT, R=p["R"].T, t=p["t"]) for p in G], (0., 0., 7.6 + up / FT, -20., 20.), at, zero, ref, up); mend = f"{d}/mend-{name}"; os.makedirs(mend); ks = json.load(open(f"{raw}/keys-0000.json"))
        for i, (k, p) in enumerate(zip(ks, G)):
            f = k["name"][:-4]; q = np.r_[72, 128, np.round(1000 * p["F"] / at[3]).ravel(), np.where(p["F"] > 0, 200, 60).ravel()].astype("<u2"); (q[:2 + 72 * 128] if i % 10 == 7 else q).tofile(f"{mend}/{f}.rdepth"); shutil.copy(f"{raw}/{f}.sem", mend); np.r_[np.array([72, 0, 128, 0], np.uint8), np.array([0, 3, 1, 0, 2, 4], np.uint8)[p["L"]].ravel()].tofile(f"{raw}/{f}.yk")      # (one grid in ten does not say how sure it is)
        json.dump(ks, open(f"{mend}/keys-0000.json", "w")); [k.pop("re") for k in ks]; json.dump(ks, open(f"{raw}/keys-0000.json", "w")); json.dump(dict(kinds=["other", "tree", "sky", "building", "grass", "deck"]), open(f"{raw}/yard-kinds.json", "w")); W.append((raw, raw, mend))
    V = np.array([[-20, 0], [20, 0], [20, 28], [-20, 28]], float); T = twin(f"{d}/twin", V, lambda u, v: np.array([u, v], float), (), (-18., -14., 18., 22.), up); j = json.load(open(f"{made_}/structures.json")); y, x = np.indices((j["h"], j["w"])); x, y = x + j["i0"], y + j["j0"]; right = (x >= -21) & (x < 21) & (y >= -1) & (y < 29); sol = (x >= -22) & (x < 21) & (y >= -1) & (y < 30); keep_ = f"{made_}/lidar-built.json"; b = json.load(open(keep_)); lay = dict(solid=sol, own=sol, shape=right, plane=sol & False, fill=sol & False, walls=sol & (y > 26)); made(made_, sol, lay, (j["i0"], j["j0"])); b["kinds"] = pack(right); json.dump(b, open(keep_, "w")); shutil.copytree(made_, f"{d}/kept"); log = []

    def go(*a):
        log.clear(); EV.STANDS.clear(); WW.main(["run", f"{d}/o.json", made_, *[q for w in W for q in ("--walk", *w)], *a], lambda s: (log.append(s), say("    " + s) if "loud" in os.environ.get("WALLS_WHY", "") else None)); clean_log(log); return json.load(open(f"{d}/o.json"))
    two = ("--twin", *T[:2], "--evidence", *T[2:], "--stands", "1000000000002"); J = go(*two, "--was", f"{d}/kept"); n = J["numbers"]; r = n["three"]["reads"][0]; assert J["word"] == "ROWS" and set(J["rows"]) == set("12345") and n["two"]["ft"] >= 25 and r["off"][0] < 4 and n["adds"][2] and "15 whose depth says nothing" in "\n".join(log), (J["rows"], r, log)
    far = [q for q in r["faces"] if q["drawn"] > 8]; assert len(far) >= 1 and all(abs(q["depth"]) < 6 for q in far), r["faces"]; say(f"  on files: {n['two']['ft']} ft told of {n['two']['faces']} faces, {r['off'][0]:.1f} in off in the middle; the walls drawn a foot out: " + ", ".join(f"drawn {q['drawn']:+.0f}, the depth's face {q['depth']:+.0f}" for q in far))
    F = go("--first", "--stands", "1000000000002"); assert set(F["rows"]) <= {"5"} and F["first"] and F["numbers"]["told"] > 5, F["rows"]; say(f"     as the first lot, by the held lines alone: told at {F['numbers']['told']} ft; row {F['rows']}")
    j = json.load(open(f"{d}/kept/structures.json")); made(f"{d}/kept", right, lay, (j["i0"], j["j0"])); assert go(*two, "--was", f"{d}/kept")["word"] == "VOID" and "VOID" in log[-2]; made(made_, sol, {**lay, "solid": right}, (j["i0"], j["j0"])); json.dump(b, open(keep_, "w")); assert go(*two)["word"] == "VOID" and "does not add up" in "\n".join(log); D = dict(np.load(f"{made_}/square-tops.npz")); np.savez(f"{made_}/square-tops.npz", **{k: v for k, v in D.items() if not k.startswith("all_")})
    try:
        go(*two); raise RuntimeError("a dump of before 6.90 was read")
    except SystemExit as e:
        assert "before 6.90" in str(e) + "".join(log)
    say("     a map that is not the kept one: VOID; a dump of other squares: VOID; a dump of before 6.90: said so, and stopped")


def selftest(what="", say=print):
    import tempfile
    import time
    t0 = time.time(); rules(say)
    with tempfile.TemporaryDirectory(prefix="walls-why-") as d:
        yards(d, say, (0, 1, 5) if what == "whole" else (0,))
        if what == "whole":
            squares(f"{d}/squares", say); files(f"{d}/files", say)
    say(f"walls_why: ok ({time.time() - t0:.0f} s)")
