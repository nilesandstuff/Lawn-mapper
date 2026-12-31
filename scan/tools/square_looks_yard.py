#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF square_looks.py (docs/TWIN-TUNING.md 6.101): drawn houses, eaves and porches, pictures of depth that wander as the phone's do, each walk with a height of its own, and what the two words say of ceilings drawn right and drawn wrong.
  selftest()          the rules by themselves
  selftest("whole")   and through surfaces.py: the words off and on, with a lidar and without
Feet here, x east, y north, up; the rules get metres.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import asked as ASK  # noqa: E402
import square_looks as SL  # noqa: E402

FT = SL.FT
NX, NY, I0, J0, W, H = 54, 96, -20, -26, 70, 56                 # the map: 70 x 56 squares of a foot
_t = 1 / math.tan(math.radians(33)); LENS = np.array([[_t / (NX / NY), 0, 0, 0], [0, _t, 0, 0], [0, 0, -50.1 / 49.9, -10 / 49.9], [0, 0, -1, 0]])
_u, _v = np.meshgrid(2 * (np.arange(NX) + .5) / NX - 1, 1 - 2 * (np.arange(NY) + .5) / NY); RAYS = np.stack([_u.ravel() / LENS[0, 0], _v.ravel() / LENS[1, 1], -np.ones(NX * NY)], 1); RAYS /= np.linalg.norm(RAYS, axis=1, keepdims=True)
BUILT, TREE = 0, 2


def shoot(seed, boxes, walks=5, photos=32, apart=5., deep=0., slope=0., pitch=(5, 34), east=(-1, 13), off=(4, 13), scale=.03, bump=.03, some=.7, who=None, stand=None):
    """boxes: [(e, e, n, n, up, up, name)]. Each walk has its own place error (apart, in), its own zero of height, a part of a foot out in height; each picture its own scale (3%) and slow bumps. deep: ft every built cell reads too far. who: only these walks look. -> walks, as surfaces.py hands them on"""
    g = np.random.default_rng(seed); lo, hi = np.array([[b[0], b[2], b[4]] for b in boxes], float), np.array([[b[1], b[3], b[5]] for b in boxes], float); nm = np.array([b[6] for b in boxes] + [0, 1]); R = []
    y, x = np.indices((H, W)); x, y = (x + I0 + .5).ravel(), (y + J0 + .5).ravel(); free = ~np.any([(x > b[0]) & (x < b[1]) & (y > b[2]) & (y < b[3]) & (b[4] < 3) for b in boxes], 0) & (y < 4)
    for w in range(walks):
        zero = g.uniform(-3, 3); sh = np.r_[g.normal(0, apart / 12, 2), zero + g.normal(0, .1)]; ask, names = [], []
        for i in range(photos if who is None or w in who else 0):
            e = g.uniform(*east) if stand is None else stand[0] + g.uniform(-.5, .5); n = -g.uniform(*off) if stand is None else stand[1]; eye = np.array([e, n, slope * e + 5. + g.normal(0, .25)]); a, q = math.radians(g.uniform(*pitch)), math.radians(g.uniform(-22, 22)); f = np.array([math.sin(q) * math.cos(a), math.cos(q) * math.cos(a), math.sin(a)]); s = np.cross(f, [0, 0, 1.]); s /= np.linalg.norm(s); V = np.eye(4); V[:3, 0], V[:3, 1], V[:3, 2] = s, np.cross(s, f), -f; D = RAYS @ V[:3, :3].T
            with np.errstate(divide="ignore", invalid="ignore"):
                A, B = (lo[None] - eye) / D[:, None], (hi[None] - eye) / D[:, None]; t0, t1 = np.nanmax(np.minimum(A, B), 2), np.nanmin(np.maximum(A, B), 2); T = np.where((t1 >= t0) & (t0 > 0), t0, np.inf); z = (slope * eye[0] - eye[2]) / (D[:, 2] - slope * D[:, 0]); T = np.c_[T, np.where(z > 0, z, np.inf)]
            j = T.argmin(1); r = T[np.arange(len(T)), j]; sky = ~np.isfinite(r); r = np.where(sky, 0, r)
            m = r * (1 + g.normal(0, scale)) + ndimage.zoom(g.normal(0, 1, (10, 6)), (NY / 10, NX / 6), order=1).ravel() * bump * r + g.normal(0, 1, len(r)) * (.02 * r + .05) + deep * (j < len(boxes)); ok = ~sky & (g.random(len(r)) < some) & (m > 1.3) & (m < 39); V[:3, 3] = (eye + sh) * FT
            ask.append(ASK.look(2.5 * i, V, LENS, NX, NY, np.where(ok, m, 0) * FT)); k = np.where(sky, 1, np.where(nm[j] == TREE, 2, 0)).reshape(NY, NX); names.append(SL.names(k, 1, {2}))
        R.append(dict(name=str(w), e=x[free] * FT, n=y[free] * FT, gy=(slope * x[free] + zero + g.normal(0, .05, int(free.sum()))) * FT, ask=ask, names=names, built=True, zero=zero, asc=1.))
    return R


def box(*b):
    """These rectangles (e, e, n, n) as squares of the map"""
    y, x = np.indices((H, W)); x, y = x + I0 + .5, y + J0 + .5; return np.any([(x > e0) & (x < e1) & (y > n0) & (y < n1) for e0, e1, n0, n1 in b], 0)


def eave(dep, e0=0, e1=12, top=9.):
    """A house front at n = 0 with an eave this deep, its soffit at `top`, a roof that climbs one foot in two behind it"""
    return [(e0, e1, 0, 16, 0, top, BUILT)] + [(e0, e1, i - dep, 14, top + (.5 * i if i else 0), top + .7 + .5 * i, BUILT) for i in range(int(dep + 7))]


def _ceil(G, planes, own=None, lid=None, say=lambda *_: None, acts=("ceil-asked",)):
    """planes: [(whose walk, squares, up ft)] -> gone, what is kept of it. lid: squares under the lidar's roof (none unless said; False: no lidar was read)"""
    P = [[] for _ in G]; m = np.zeros((H, W), bool)
    for q, s, up in planes:
        P[q].append((s, (up + G[q]["zero"]) * FT)); m |= s
    g, J, k = SL.ceilings(G, P, m, np.zeros((H, W), bool) if own is None else own, None if lid is False else np.zeros((H, W), bool) if lid is None else lid, I0, J0, W, H, FT, acts, say)
    k.update(SL.judged(J, k["ceil_asked"] if lid is False else k["ceil_two"] | (False if lid is None else lid), say)); return g, k


def heights(say):
    """ceil-agree by itself, and with the looks"""
    tall = [(0, 12, 0, 16, 0, 18, BUILT)]; G = shoot(50, tall); m, r2 = box((0, 12, -4, 0)), box((0, 12, -2, 0)); on = lambda P, G=G, **k: _ceil(G, P, acts=("ceil-agree",), **k); z = [w["zero"] for w in G]  # noqa: E731
    g, k = on([(0, m, 9.), (1, m, 9 + 8 / 12)]); assert not g.any() and .4 < k["ceil_apart"][m].mean() < .95; deep, front = box((0, 12, -7, 0)), box((0, 12, 0, 16)); g, k = on([(0, deep, 9.), (1, deep, 7.)], own=front); j = str(k["ceil_word_agree"]); assert j == "NOT TOLD" and (g == deep).all(), j
    halves = [box((a, b, -7, 0)) for a, b in ((-1, 5), (7, 13))]; g, k = on([(q, x, 9. - 2 * q) for q in (0, 1) for x in halves], own=front); j = str(k["ceil_word_agree"]); assert j == "HOLDS" and (g == halves[0] | halves[1]).all(), j; g, k = on([(0, m, 9.), (1, m, 7.)]); assert (g == m).all() and 1.7 < k["ceil_apart"][m].mean() < 2.3; say(f"  two walks' ceilings, each walk with a zero of its own ({min(z):+.1f} to {max(z):+.1f} ft): 8 in apart they are one and stay; 2 ft apart {int(g.sum())} of {int(m.sum())} squares are let go of (told {k['ceil_apart'][m].mean():.1f} ft); two phantoms 7 ft deep judged by the looks, 2 ft of each by the wall not asked: {j}; one of 84 sq ft alone: NOT TOLD, one plane is one thing")
    assert not on([(0, m, 9.), (1, m, 7.), (2, m, 9.3)])[0].any(), "two of three agree"; assert not on([(0, m, 9.), (0, m, 7.)])[0].any(), "one walk's two ceilings are no pair"; assert not on([(0, m, 9.), (1, m, 7.)], lid=m)[0].any() and not on([(0, m, 9.), (1, m, 7.)], lid=False)[0].any(), "under the lidar's roof, and with no lidar, one walk is enough"
    g, k = on([(0, m, 9.), (1, r2, 7.)]); assert (g == r2).all() and not k["ceil_two"][m & ~r2].any(), "asked square by square: where one walk's alone lies, today's rule stands"
    # ground that climbs 3 ft along the house: two outlines of one soffit, one over its low half and one over the whole. By their middle heights over the ground they part by a foot and more, by their levels not at all
    hill = [(e, e + 1, a, b, z0, z1, BUILT) for e in range(12) for _, _, a, b, z0, z1, _ in eave(2)]; S = shoot(70, hill, slope=.25); half = box((0, 4, -2, 0)); g, k = on([(0, half, 9.), (1, r2, 9.)], S); up = [np.median((9 - .25 * (np.nonzero(q)[1] + I0 + .5))) for q in (half, r2)]; assert not g.any() and up[0] - up[1] > .9 and k["ceil_apart"][half].max() < .6; say(f"  one soffit over ground that climbs: by the middle height of each outline {up[0] - up[1]:.1f} ft apart, by their levels {k['ceil_apart'][half].max():.1f}: stays")
    # two walks that share no ground cannot be set against each other: as it is today
    A = shoot(50, tall); A[0]["e"], A[0]["n"], A[0]["gy"] = (A[0][x][A[0]["e"] < 0] for x in ("e", "n", "gy")); A[1]["e"], A[1]["n"], A[1]["gy"] = (A[1][x][A[1]["e"] > 9 * FT] for x in ("e", "n", "gy")); g, k = on([(0, m, 9.), (1, m, 6.)], A); assert not g.any(); say("  no ground in common: not told apart, and stays")
    # both words: a phantom both walks have 2 ft apart goes whole by its heights, its first foot too; one they have at one height goes by the looks from the second foot on; a real eave drawn by two walks at one height stays under both
    N = []; both = ("ceil-agree", "ceil-asked"); g, k = _ceil(G, [(0, m, 9.), (1, m, 7.)], acts=both, say=N.append); h, _ = _ceil(G, [(0, m, 9.), (1, m, 9.)], acts=both); e, _ = _ceil(shoot(20, eave(2)), [(0, r2, 9.), (1, r2, 9.4)], acts=both); say(f"  both words: a phantom drawn 2 ft apart, {int(g.sum())} of {int(m.sum())} go; drawn at one height, {int(h.sum())}; a real eave 2 ft deep drawn by two walks 5 in apart, {int(e.sum())} of {int(r2.sum())}"); assert (g == m).all() and h.sum() < g.sum() and e.sum() <= .15 * r2.sum()
    # WHAT IT CANNOT TELL: a real eave one walk's plane has 1.5 ft too low
    g, k = on([(0, r2, 9.), (1, r2, 7.5)], shoot(20, eave(2))); say(f"  a real eave one walk's plane has 1.5 ft too low: {int(g.sum())} of {int(r2.sum())} go, by this word alone; the looks stopped at one of the two on {int((g & k['ceil_stops']).sum())}, which is told beside it: the word's own harm"); assert (g == r2).all() and k["ceil_stops"][r2].mean() > .5
    assert SL.word((39, 39, 39)) == "NOT TOLD" and SL.word((40, 30, 40)) == "HOLDS" and SL.word((40, 29, 40)) == "FAILS" and SL.word((40, 30, 40), (40, 24, 40)) == "HOLDS" and SL.word((40, 30, 40), (40, 23, 40)) == "FAILS" and SL.word((40, 40, 40), (39, 0, 39)) == "HOLDS" and SL.word((90, 90, 90), rest=(19, 19, 19)) == "NOT TOLD" and SL.word((90, 80, 90), rest=(20, 14, 20)) == "FAILS" and SL.word((90, 80, 90), rest=(20, 15, 20)) == "HOLDS"
    # what the planes cover and the map does not take is no proof: a great phantom of one walk's alone, plainly seen through, judges neither word
    big = box((-10, 22, -14, -1)); N2 = []; g, k = _ceil(G, [(0, big, 9.)], say=N2.append); assert k["ceil_saw"].sum() > 100 and str(k["ceil_word"]) == str(k["ceil_word_agree"]) == "NOT TOLD", (int(k["ceil_saw"].sum()), k["ceil_word"]); g, k = _ceil(G, [(0, big, 9.)], lid=big); h = str(k["ceil_word"]); assert h == "NOT TOLD" == str(k["ceil_word_agree"]); say(f"  one walk's ceiling alone, which the map does not take, seen through on {int(k['ceil_saw'].sum())} sq ft: it judges neither word; and taken, it is one plane")
    return N


def roofs(say):
    from statistics import mean
    T = lambda g, m: f"{int((g & m).sum())} of {int(m.sum())}"  # noqa: E731
    out = {}
    for dep in (1, 2, 3):
        for dh in (-.8, 0., .8):
            f = []
            for sd in range(3):
                g, _ = _ceil(shoot(10 * dep + sd, eave(dep)), [(0, box((0, 12, -dep, 0)), 9 + dh), (1, box((0, 12, -dep, 0)), 9 + dh)]); f.append([(g & box((0, 12, -i - 1, -i))).sum() / 12 for i in range(dep)])
            out[dep, dh] = [mean(x) for x in zip(*f)]
    say("  a real eave, share let go of by foot from the wall: " + "; ".join(f"{d} ft deep, the plane {h * 12:+.0f} in: " + " / ".join(f"{100 * x:.0f}%" for x in v) for (d, h), v in out.items())); assert all(max(v) <= .1 for (d, _), v in out.items() if d == 1), "the 1 ft eave"; assert all(v[-1] <= .3 and max(v[:-1], default=0) <= .1 for v in out.values()), "a real eave's outer foot"
    tall = [(0, 12, 0, 16, 0, 18, BUILT)]; m = box((0, 12, -4, 0)); f = [_ceil(shoot(50 + s, tall), [(0, m, 9.), (1, m, 9.)])[0] for s in range(3)]; v = [mean((g & box((0, 12, -i - 1, -i))).sum() / 12 for g in f) for i in range(4)]; say("  a ceiling where there is none, 4 ft deep before a tall wall: " + " / ".join(f"{100 * x:.0f}%" for x in v) + " let go of"); assert v[2] > .85 and v[3] > .95, v
    g, k = _ceil(shoot(50, tall, who=(0,), stand=(30, -4)), [(0, m, 9.), (1, m, 9.)]); assert not g.any() and k["ceil_quiet"].sum() == m.sum(), "nobody looked"; say(f"  the same, nobody looking: {T(g, m)}")
    G = shoot(50, tall, walks=2, photos=4, who=(1,)); g, _ = _ceil(G, [(0, m, 9.), (1, m, 9.)]); assert not g.any(), "one spell through"; say(f"  one spell through alone: {T(g, m)}")
    porch = eave(1) + [(2, 10, -9, 0, 9, 9.7, BUILT)] + [(e, e + .4, -8.8, -8.4, 0, 9, BUILT) for e in (2.2, 9.4)]; p = box((2, 10, -9, 0)); G = shoot(60, porch, walks=1, east=(3, 9), off=(3, 8), pitch=(10, 50)) + shoot(61, porch, walks=1, off=(12, 16)); g, _ = _ceil(G, [(0, p, 9.)]); say(f"  a porch roof one walk stood under and another looked at from outside: {T(g, p)}"); assert g.sum() <= .05 * p.sum(), g.sum()
    r2 = box((0, 12, -2, 0)); hill = [(e, e + 1, a, b, z0, z1, BUILT) for e in range(12) for _, _, a, b, z0, z1, _ in eave(2)]; G = shoot(70, hill, slope=.25); g, k = _ceil(G, [(0, r2, 9.), (1, r2, 9.)]); say(f"  a real eave over ground that climbs 3 ft along it: {T(g, r2)}, its height over the ground {k['ceil_up'][r2].min():.1f} to {k['ceil_up'][r2].max():.1f} ft"); assert g.sum() <= .15 * r2.sum() and np.ptp(k["ceil_up"][r2]) > 2, g.sum()
    limb = tall + [(0, 12, -7, -5, 8.8, 9.2, TREE)]; b = box((0, 12, -7, -5)); G = shoot(80, limb, east=(3, 9), off=(8, 13), pitch=(15, 40)); g, k = _ceil(G, [(0, b, 9.), (1, b, 9.)]); S = int(k["ceil_stop"][b].sum()); G2 = shoot(80, limb[:1] + [limb[1][:6] + (BUILT,)], east=(3, 9), off=(8, 13), pitch=(15, 40)); k2 = _ceil(G2, [(0, b, 9.)])[1]; say(f"  a bare limb at the plane's height, named tree: {S} spells stopped where a board there has {int(k2['ceil_stop'][b].sum())}; {T(g, b)} let go of"); assert S < .1 * k2["ceil_stop"][b].sum()
    G = shoot(50, tall); G[2]["out"] = .5; G[3]["built"] = False; a = _ceil(G, [(0, m, 9.)])[1]; c = _ceil([G[0], G[1], G[4]], [(0, m, 9.)])[1]; assert (a["ceil_thru"] == c["ceil_thru"]).all(), "a walk out of place was heard"
    grown = eave(2, 0, 6) + [(6, 12, 0, 16, 0, 18, BUILT)]; q, real = box((0, 12, -6, 0)), box((0, 6, -2, 0)); g, _ = _ceil(shoot(90, grown), [(0, q, 9.), (1, q, 9.)]); rest = q & ~real & ~box((0, 12, -2, 0)) & ~box((0, 7, -3, 0)); say(f"  a plane grown past the eave it was seen on: of the eave {T(g, real)}, of the rest over 2 ft from the wall and 1 ft from the eave {T(g, rest)}"); assert g[real].mean() <= .2 and g[rest].mean() > .85, (g[real].mean(), g[rest].mean())
    N = []; _ceil(shoot(90, grown), [(0, q, 9.), (1, q, 9.)], say=N.append); say("  as it is told: " + " ".join(N)[:700])
    a = shoot(90, grown); [w.pop("ask") for w in a]; assert not _ceil(a, [(0, q, 9.)])[0].any(), "no depth kept"


def files(d, w, planes, yk):
    """One of shoot's walks as the app and the labeller leave it: ground points, depth pictures, labels, planes [(kind, corners e n up)]"""
    import json
    os.makedirs(d, exist_ok=True); g = np.random.default_rng(1); u, v = w["e"] / FT, w["n"] / FT; e, n = (np.concatenate([q + a for q in np.arange(-.45, .5, .3) for _ in range(4)]) for a in (u, v)); n = np.concatenate([v + q for _ in range(4) for q in np.arange(-.45, .5, .3)]); r = np.zeros((len(e), 6), "<f4"); r[:, 0] = np.arange(len(e)) * .005; r[:, 1:4] = 0; r[:, 2], r[:, 3], r[:, 4] = e * FT, w["zero"] * FT + g.normal(0, .01, len(e)), -n * FT; r[:, 5] = w["zero"] * FT; r.tofile(f"{d}/cloud-0.bin"); l = np.zeros((len(e), 4), np.uint8); l[:, 0] = 7; l.tofile(f"{d}/labels-0.bin")
    C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); keys, track = [], []; hdr = np.array([NX & 255, NX >> 8, NY & 255, NY >> 8], np.uint8)
    for i, (k, nm) in enumerate(zip(w["ask"], w["names"])):
        V = C @ k["V"]; t = 1. + k["t"]; f = f"{d}/key-{i:04d}"; keys.append(dict(name=f"key-{i:04d}.jpg", t=t, view=V.T.ravel().tolist(), proj=LENS.T.ravel().tolist())); track.append([t, 0, *V[:3, 3], 0, 0, 0, 0, 0]); on = k["r"].ravel() > 0; sky = nm.ravel() == 1
        z = k["V"][2, 3] - w["zero"] * FT; up = z + (k["r"].reshape(NY, NX) * (RAYS @ k["V"][:3, :3].T)[:, 2].reshape(NY, NX)).ravel(); built = on & (up > .15 * 2); a = np.where(built, 8, np.where(on, 1, 0))
        np.concatenate([[NX, NY], np.round(k["r"].ravel() * 1000), np.where(on, 255, 0)]).astype("<u2").tofile(f + ".rdepth"); np.concatenate([hdr, np.where(built, 2, np.where(on, 6, 0)).astype(np.uint8), np.full(NX * NY, 255, np.uint8)]).tofile(f + ".sem"); np.concatenate([hdr, a.astype(np.uint8)]).tofile(f + ".ade")
        np.concatenate([hdr, np.where(sky, yk.index("sky"), np.where(built, yk.index("building"), np.where(on, yk.index("turf"), 0))).astype(np.uint8), np.full(NX * NY, 255, np.uint8)]).tofile(f + ".yk")
    json.dump(keys, open(f"{d}/keys-0.json", "w")); json.dump(yk, open(f"{d}/yard-kinds.json", "w")); np.array(track, "<f4").tofile(f"{d}/track-0.bin"); json.dump(dict(ok=True, T=dict(theta=0, tx=0, ty=0, s=1), n=3, worstM=.1), open(f"{d}/fit.json", "w"))
    json.dump(dict(v=1, planes=[[i + 1, k, 0, [round(float(q), 4) for e_, n_, up in P for q in (e_ * FT, (up + w["zero"]) * FT, -n_ * FT)]] for i, (k, P) in enumerate(planes)]), open(f"{d}/planes.json", "w"))


def whole(say):
    """Through surfaces.py, as the bench calls it: a tall house front, a ceiling two walks' planes claim before it where there is none, one of them 2 ft lower over half of it, a garden wall under it, a fourth of it drawn by one walk alone"""
    import base64
    import json
    import shutil
    import subprocess
    import tempfile
    import zlib

    import tune_tops as TT
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="square-looks-")
    try:
        yk = ["other", "building", "turf", "tree", "sky"]; low = [(4, 8, -3.6, -3, 0, 4.5, BUILT)]; G = shoot(7, [(0, 30, 0, 16, 0, 18, BUILT)] + low, walks=4, photos=50, apart=3, east=(-3, 33), pitch=(-14, 26)); up = lambda a, b, c, e, z: [(a, c, z), (b, c, z), (b, e, z), (a, e, z)]  # noqa: E731
        for q, w in enumerate(G):
            files(f"{d}/w{q}", w, [(1, up(1, 14, -6, 0, 9.))] if q == 0 else [(1, up(1, 9, -6, 0, 7.)), (1, up(9, 14, -6, 0, 9.3))] if q == 1 else [], yk)
        i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > 0) & (e < 30))[None] & ((n > 0) & (n < 16))[:, None]; enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w"))  # noqa: E731

        def make(name, study, lidar=True, more=("--cloud",), at=d):
            out = f"{d}/{name}"; os.makedirs(out); t = time.time(); p = subprocess.run([sys.executable, os.environ.get("SURFACES", f"{here}/surfaces.py"), *[f"{at}/w{q}" for q in range(4)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", *(["--cloud", f"{out}/mapcloud.bin"] if more else [])], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"}); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; return out, [x for x in p.stdout.splitlines() if "SAW THROUGH" in x and "LIDAR'S BUILDINGS" not in x], time.time() - t

        def kinds(out):
            T = json.load(open(f"{out}/structures.json")); a = np.frombuffer(zlib.decompress(base64.b64decode(T["kinds"])), np.uint8).reshape(T["h"], T["w"]); o = np.zeros((H, W), np.uint8); y, x = np.indices((H, W)); y, x = y + J0 - T["j0"], x + I0 - T["i0"]; ok = (y >= 0) & (x >= 0) & (y < T["h"]) & (x < T["w"]); o[ok] = a[y[ok], x[ok]]; return o
        wall, right = box((4, 8, -4, -3)), box((0, 30, 0, 16)); parted, one = (box((a, b, -6, -2)) & ~wall for a, b in ((1, 9), (9, 14)))
        for lidar in (True, False):
            nm = "with a lidar" if lidar else "without"; b = "default asked-share tops"; M, S, t = {}, {}, {}
            for x, words in dict(base="", agree=" ceil-agree", asked=" ceil-asked", both=" ceil-agree ceil-asked").items():
                out, S[x], t[x] = make(f"{x}{lidar}", b + words, lidar); M[x] = kinds(out)
            s = lambda x, m: int(((M[x] == 4) & m).sum()); assert not S["base"]; say(f"  through surfaces.py, {nm} ({t['base']:.0f} s, {t['both']:.0f} s with both words), solid as made / ceil-agree / ceil-asked / both: a phantom drawn at two heights " + ", ".join(str(s(x, parted)) for x in M) + f" of {int(parted.sum())}; drawn at one " + ", ".join(str(s(x, one)) for x in M) + f" of {int(one.sum())}; the garden wall under it " + ", ".join(str(s(x, wall)) for x in M) + f" of {int(wall.sum())}; the house " + ", ".join(str(s(x, right)) for x in M))  # noqa: E731
            for x in S["both"]:
                assert len(x) < 890, len(x); say("    | " + x.strip()[:700])
            assert all(s(x, wall) >= .7 * wall.sum() and s(x, right) >= s("base", right) - 2 for x in M) and s("asked", parted) <= .3 * s("base", parted) and s("asked", one) <= .4 * s("base", one) and s("agree", one) == s("base", one) > 10 and s("both", parted) <= min(s("agree", parted), s("asked", parted)); assert s("agree", parted) <= .15 * s("base", parted) if lidar else s("agree", parted) == s("base", parted), "one walk's word is enough where no lidar is"
        # a lean-to 7 ft high the lidar has not, its inside never seen, under a ceiling at 9 ft that is none: the looks that went over it at 9 ft say nothing of what stands under. The map as if the ceiling had not been drawn
        lean = box((6, 26, -5, 0)); G = shoot(9, [(0, 30, 0, 16, 0, 18, BUILT), (6, 26, -5, 0, 0, 7, BUILT)], walks=4, photos=70, apart=3, east=(0, 32), pitch=(-14, 26)); M = {}
        for q, w in enumerate(G):
            for x in ("lean", "open"):
                files(f"{d}/{x}/w{q}", w, [(1, up(4, 28, -8, -.5, 9.))] if q < 2 and x == "lean" else [], yk)
        for x, words, at in (("none", "", "open"), ("as made", "", "lean"), ("asked", " ceil-asked", "lean")):
            out, said, _ = make(f"lean-{x}".replace(" ", ""), "default asked-share tops" + words, at=f"{d}/{at}"); M[x] = kinds(out) == 4
        n = {x: (int((m & lean).sum()), int((m & box((4, 28, -8, -5))).sum())) for x, m in M.items()}; say(f"  a lean-to of {int(lean.sum())} sq ft under a ceiling that is none, solid of it and before it: no ceiling drawn {n['none']}, as made {n['as made']}, ceil-asked {n['asked']}"); assert n["asked"][0] >= n["none"][0] - 2 > .8 * lean.sum() and n["asked"][1] <= n["none"][1] + 3 < n["as made"][1], n
        none, said, _ = make("none", "ceil-asked"); bare, _, _ = make("bare", "none"); assert "nobody looked" in said[0] and all(x for _, x in TT._same(none, bare)), (said, TT._same(none, bare)); off, said, _ = make("off", "ceil-asked ceil-agree", more=()); assert len(said) == 1 and "not asked" in said[0], said; say("  no grids (asked-share off), or no --cloud: said, and the map as it was")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


def selftest(what="", say=print):
    t0 = time.time(); assert what in ("", "whole", "maps"), what
    if what != "maps":
        heights(say); roofs(say)
    if what:
        whole(say)
    say(f"square_looks selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    selftest(*sys.argv[1:])
