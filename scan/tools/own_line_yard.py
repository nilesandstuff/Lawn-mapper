#!/usr/bin/env python3
"""THE MADE-UP YARDS OF HOW A DOT STANDS ON ITS OWN LINE OF SIGHT (docs/TWIN-TUNING.md 6.115): they prove the code, no number of a lot.
  python -I scan/tools/own_line_yard.py                 the rule on a yard of a wall, ground on a slope, a downspout, a thin trunk, a twig crown, a post, a fence one walk saw well and strays; and the judge on a made-up twin: each mark can hold and can fail
  python -I scan/tools/own_line_yard.py through         the study word through surfaces.py whole, with a lidar and without: off, every file and the log the same to the byte; on, the 3D file's header and last part alone; and the judge's levels those of the file
  BESIDE=<another commit's scan/tools>                  and that commit's files and log against this one's with the word off
  python -I scan/tools/own_line_yard.py table           the table of 6.115 (5): eight yards of one_surface_yard.py, seven walks each, and again with no look from under 10 ft (4 minutes)
  python -I scan/tools/own_line_yard.py size [dots]     the time and the memory at the size of a real map
"""
import gzip
import json
import multiprocessing
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import own_line as OL  # noqa: E402

IN = .0254
WALL, GROUND, SPOUT, TRUNK, CROWN, POST, FENCE, STRAY = range(8)
NAMES = ("the wall", "the ground on a slope", "the downspout", "the thin trunk", "the twig crown", "the post", "the fence one walk saw well", "the strays")
SLOPE = .2


def _seen(r, S, C, bad, rough=1.2 * IN, far=14 * IN):
    """Places S seen from C, each wrong along its own line: most by a little, a share `bad` of them (filled depth) by a lot -> where they are put, how far off, and which are filled"""
    d = S - C; R = np.linalg.norm(d, axis=1); f = r.random(len(S)) < bad; e = np.where(f, r.normal(0, far, len(S)), r.normal(0, rough, len(S))); return C + d * ((R + e) / R)[:, None], e, f, R


def _thinned(P, share, *more):
    """One dot a 3 in cube, the best borne out, as the file keeps them"""
    k = np.floor(P / .0762).astype(np.int64) + (1 << 20); k = (k[:, 0] << 42) | (k[:, 1] << 21) | k[:, 2]; o = np.argsort(-np.nan_to_num(share, nan=.5), kind="stable"); i = np.sort(o[np.unique(k[o], return_index=True)[1]]); return (P[i], share[i], *(v[i] for v in more))


def _share(r, P, e, blocks=.42):
    """The share of the others that agree: high near the thing, low off it, and nobody looked in so many 2 ft blocks"""
    s = np.clip(np.where(np.abs(e) < 4 * IN, r.normal(.75, .2, len(e)), r.normal(.3, .25, len(e))), 0, 1); k = np.unique(np.floor(P / .6096).astype(int) @ [1000003, 1009, 1], return_inverse=True)[1].ravel(); return np.where(r.random(k.max() + 1)[k] < blocks, np.nan, s)


def yard(seed=1):
    """-> dict(P, cam, used, share, fill, rng, spell, what, e: how far off its thing along the line), heights from the yard's own zero"""
    r = np.random.default_rng(seed); out = []; u = r.uniform; on = lambda x, y, z: np.c_[np.broadcast_arrays(x, y, z)]  # noqa: E731

    def look(S, C, what, used, spell, bad, lone=False, **k):
        P, e, f, R = _seen(r, S, C, bad, **k); out.append((P, np.repeat(np.array(C, float)[None], len(S), 0) if np.ndim(C) == 1 else C, e, f, R, np.full(len(S), what), np.full(len(S), used), np.full(len(S), spell), np.full(len(S), lone)))
    for w in range(3):
        for s in range(4):
            sp = w * 1000 + s; C = np.array([u(0, 8), u(.5, 2.5), 1.5]); n = 2600; look(on(u(0, 8, n), 6., u(.1, 2.5, n)), C, WALL, 2, sp, .6); look(on(4 + u(-.04, .04, 90), 5.93, u(.1, 2.5, 90)), C, SPOUT, 2, sp, .4)
            C = np.array([u(-12, -4), u(-3, 3), 0]); C[2] = 1.5 + SLOPE * C[0]; x = u(-12, -3, 6000); look(on(x, u(-3, 4, 6000), SLOPE * x), C, GROUND, 1, sp, .3)
            a = u(0, 2 * np.pi, 200); look(on(-7 + .04 * np.cos(a), 6 + .04 * np.sin(a), u(-1, 1.4, 200)), C, TRUNK, 0, sp, .5); look(r.normal(0, .5, (700, 3)) + [-7, 6, 2.4], C, CROWN, 0, sp, .5)
            look(on(-1.5 + u(-.05, .05, 60), 9., u(0, 1.3, 60)), np.array([-1.5 + u(-1, 1), 9 - u(1.5, 2.9), 1.4]), POST, 2, sp, 0.)
    look(on(u(12, 16, 900), 4., u(0, 1.2, 900)), np.array([14., 1.5, 1.4]), FENCE, 2, 1009, 0., True); look(on(u(-12, 16, 60), u(14, 30, 60), u(1, 4, 60)), np.array([2., 12., 1.5]), STRAY, 2, 2009, 0., True)
    P, C, e, f, R, what, used, spell, lone = (np.concatenate([v[i] for v in out]) for i in range(9)); sh = np.where(lone | (what == FENCE), np.nan, _share(r, P, e)); sh = np.where((what == POST), np.where(r.random(len(P)) < .3, np.nan, .8), sh); sh[(what == TRUNK) & (sh > .6)] = .7
    P, sh, C, e, f, R, what, used, spell = _thinned(P, sh, C, e, f, R, what, used, spell); return dict(P=P, cam=C - P, used=used, share=np.round(sh * 200) / 200, fill=f, rng=R, spell=spell + 1, what=what, e=e)      # (1 and up: 0 is "not known")


def _ask(D, **k):
    return OL.levels(*(D[q] for q in ("P", "cam", "used", "share", "fill", "rng", "spell")), **k)


def _slow(D, i):
    """The rule of 6.115 (2) for one dot, as it is written and with nothing clever"""
    X, C = np.round(D["P"] * 100), np.round(D["cam"] * 100); n = np.isnan(D["share"]); b = D["used"] >= 2; k = np.flatnonzero((b == b[i]) & (D["used"] > 0)); u = C[i] / np.linalg.norm(C[i]); d = X[k] - X[i]; h = d @ u; t = np.floor(h / 2.54 / 1.5).astype(int); ok = ((d * d).sum(1) - h * h < (4.5 * 2.54) ** 2) & (t >= -24) & (t < 24); w = np.where(np.isnan(D["share"][k]), 100, np.round(np.nan_to_num(D["share"][k]) * 200)).astype(int); other = (D["spell"][k] != D["spell"][i]) & (D["spell"][k] % OL.SPELLS != 0)
    here, best = np.where(n[k] & ~D["fill"][k], 200, w)[ok & (t >= -2) & (t < 2)].sum(), max(w[ok & other & (t >= q) & (t < q + 4)].sum() for q in range(-24, 21)); s = D["share"][i]; weak = s < .5; stands = not weak and (2 * here >= best or not D["fill"][i] and round(D["rng"][i] * 10) <= 30); return 0 if not stands else 1 if np.isnan(s) else 2


def alone(fill=False, seed=1, gap=18 * IN):
    """A picket fence, a rail and a post that ONE 10 s saw from 16 ft, each before a stretch of wall that three other walks bear out 0.9 -> how many in 100 of each one's strong dots go faint. fill: seen by filled depth"""
    r = np.random.default_rng(seed); u = r.uniform; out = []; x = u(-2, 2, 4000); S = (np.c_[x[np.mod(x, .15) < .09], u(0, 1, int((np.mod(x, .15) < .09).sum()))], np.c_[u(8, 12, 2000), .9 + u(-.025, .025, 2000)], np.c_[u(19.95, 20.05, 2000), u(0, 2, 2000)])

    def add(x, y, z, C, spell, share, what):
        P, _, _, R = _seen(r, np.c_[x, np.full(len(x), y), z], np.array(C), 0.); out.append((P, np.repeat(np.array(C, float)[None], len(x), 0), np.full(len(x), spell), np.full(len(x), share), np.full(len(x), what), R))
    for w, s in enumerate(S):
        add(s[:, 0], -gap, s[:, 1], [10. * w, -gap - 5, 1.5], w, np.nan, w + 1)
        for v in range(3):
            add(u(10 * w - 3, 10 * w + 3, 9000), 0., u(0, 2.5, 9000), [10 * w + u(-5, 5), -5., 1.5], 100 + v, .9, 0)
    P, C, sp, sh, what, R = (np.concatenate([v[i] for v in out]) for i in range(6)); P, sh, C, sp, what, R = _thinned(P, sh, C, sp, what, R); v = OL.levels(P, C - P, np.full(len(P), 2), sh, np.full(len(P), fill), R, sp)[1]; return [100 * float((v[what == w] == 0).mean()) for w in range(4)]


def rule(say=print):
    D = yard(); S, v = _ask(D); t = OL.today(D["used"], D["share"]); w, e = D["what"], np.abs(D["e"]) / IN; b = D["used"] > 0; i = np.flatnonzero(b)[np.random.default_rng(3).permutation(int(b.sum()))[:500]]; assert [int(v[j]) for j in i] == [_slow(D, j) for j in i], "the loop is not the rule as it is written"
    was, now = OL.strongly(D, t), OL.strongly(D, v); lot = was.copy(); r = np.random.default_rng(1)
    for z in (D["used"] == 1, D["used"] >= 2):
        g = np.flatnonzero(was & z); lot[r.permutation(g)[:int((was & ~now & z).sum())]] = False
    turned = OL.strongly(D, _ask(D, turned="along")[1]); q = lambda k, m: (float(np.percentile(e[k & (w == m)], 80)), float(np.ptp(np.percentile(D["e"][k & (w == m)], (10, 90))) / IN))  # noqa: E731
    for m in (WALL, GROUND):
        A = [q(k, m) for k in (was, now, lot, turned)]; say(f"  {NAMES[m]}, strong dots off it at 80 in 100, and how thick from the 10th to the 90th, in: today {A[0][0]:.1f}, {A[0][1]:.1f}; the rule {A[1][0]:.1f}, {A[1][1]:.1f}; as many by lot {A[2][0]:.1f}, {A[2][1]:.1f}; the line laid along it {A[3][0]:.1f}, {A[3][1]:.1f}")
        assert A[1][0] < (.75 if m == WALL else .9) * A[0][0] and A[1][1] < (.75 if m == WALL else .9) * A[0][1] and A[2][0] > .93 * A[0][0] and (m == GROUND or A[3][0] > .9 * A[0][0]), A      # (a level line crosses ground that falls: the nulls are asked of walls alone. Laid along a wall it still hears raw looks over filled ones, and gains that little)
    from scipy.spatial import cKDTree
    cover = {}
    for m in (WALL, GROUND, SPOUT, POST, FENCE):
        p = D["P"][was & (w == m) & (e < 4)]; cover[m] = float(np.mean(cKDTree(D["P"][now]).query(p)[0] < 6 * IN)); say(f"  {NAMES[m]}: of its strong dots that lie on it, {100 * cover[m]:.1f}% still have a strong dot within 6 in")
    assert min(cover[m] for m in (WALL, GROUND, POST, FENCE)) > .97 and cover[SPOUT] > .9, cover
    near = (w == POST) & ~(D["share"] < .5); assert near.sum() > 50 and (v[near] > 0).all(), "a raw look from under 10 ft is never made faint by its strength"; assert (v[w == FENCE] == t[w == FENCE]).all() and (v[w == STRAY] == t[w == STRAY]).all() and (t[w == FENCE] == 1).all(), "what one walk alone saw well, and a stray alone in the air, are as today"
    tree = D["used"] == 0; assert (v[tree] == 3).all() and (t[tree] == 3).all() and (was[tree] == now[tree]).all() and (w[tree] == CROWN).sum() > 500 and (v <= t).all(), "trees are as today, and no dot is drawn stronger than today"
    A = alone(); say(f"  a picket fence, a rail and a post that one 10 s alone saw raw from 16 ft, 18 in before a wall that others bore out: {A[1]:.0f}, {A[2]:.0f} and {A[3]:.0f}% of their dots go faint (by filled depth {', '.join(f'{q:.0f}' for q in alone(True)[1:])})"); assert max(A[1:]) < 20, ("what one walk alone saw well goes quiet", A)
    o = np.random.default_rng(5).permutation(len(v)); E = {k: x[o] for k, x in D.items()}; E["spell"] = (E["spell"] * 7919) % 100_003; assert np.array_equal(_ask(E)[1], v[o]), "the walks in another order, another answer"
    bare = {**D, "cam": D["cam"] * 0}; assert np.array_equal(_ask(bare)[1], t), "no camera: as today"; one = {**D, "spell": D["spell"] * 0}; assert np.array_equal(_ask(one)[1], t), "nothing of a dot's own 10 s speaks against it"
    mute = {**D, "spell": (D["spell"] // OL.SPELLS) * OL.SPELLS}; assert np.array_equal(_ask(mute)[1], t), "pictures asked.py does not hear speak against no place (4c)"
    some = {**D, "spell": np.where(np.random.default_rng(9).random(len(v)) < .17, 0, D["spell"])}; q = _ask(some)[1]; assert [int(q[j]) for j in i[:200]] == [_slow(some, j) for j in i[:200]] and (q != v).any(), "the same, with 17 in 100 of them such, as on the lot"
    assert _ask({k: x[:0] for k, x in D.items()})[1].shape == (0,)


def twin_yard(M, B, seed=2, haze=14 * IN, bad=.6, many=.35, wire=2.4, hidden=False, sheet=0., lost=0.):
    """tune_dots._hang_yard's lawn, 14 walls and thin things, seen by five walks along their own lines. haze: how far filled depth is off; wire: the thin things' cameras stand so far; hidden: they are seen from afar by filled depth, and a hedge of better dots stands a foot and a half behind each on its line;
    sheet: on half of every wall that share of the looks agrees on a place 14 in behind it; lost: that share of the dots has no camera -> D as tune_dots.read has it, and S as surface.npz"""
    import tune_dots as TD
    r = np.random.default_rng(seed); u = r.uniform; cx, cz = np.tile(np.linspace(-15, 15, 7), 2), np.repeat([-9., 9.], 7); out = []; FT = TD.FT; on = lambda x, y, z: np.c_[np.broadcast_arrays(x, y, z)]  # noqa: E731

    def look(S, C, used, walk, spell, bad, far, near=1.2 * IN, lean=0.):
        P, e, f, R = _seen(r, S, C, bad, near, far); out.append((P + (S - C) / R[:, None] * np.asarray(lean)[..., None], e, f, R, np.repeat(C[None], len(S), 0) - P, np.full(len(S), used), np.full(len(S), walk), np.full(len(S), spell)))
    for w in range(5):
        for s in range(3):
            for j in range(14):
                n = int(700 * many); C = np.array([cx[j] + u(-1.5, 1.5), 1.5, cz[j] - np.sign(cz[j]) * u(3, 6)]); x = cx[j] + u(-6, 6, n) * FT; look(on(x, u(.2, 9.8 * FT, n), cz[j]), C, 2, w, s, bad, haze, lean=14 * IN * ((x > cx[j]) & (r.random(n) < sheet)))
            for a in range(12):
                n = int(2200 * many); c = u(-15, 15, 2); q = c + r.normal(0, 2.5, (n, 2)); q = q[(np.abs(q) < 18).all(1)]; look(on(q[:, 0], 0., q[:, 1]), np.array([c[0], 1.5, c[1]]), 1, w, s, .3, .5 * haze)
    for w in range(2):
        for s in (5, 6):
            for i in np.array_split(r.permutation(len(B)), 40):
                C = B[i].mean(0) * [1, 0, 1] + [0, 1.6, 0]; d = B[i] - C; d /= np.linalg.norm(d, axis=1, keepdims=True); k = 9. if hidden else wire
                for S, c in zip(B[i], B[i] - d * k):
                    look(S[None] + r.normal(0, .02, (2, 3)), c, 2, w, s, float(hidden), 2 * IN)
                    if hidden:
                        look(S[None] + (S - c) / k * .45 + r.normal(0, .08, (70, 3)), c, 2, w, s + 2, 0., IN)
    P, e, f, R, C, used, walk, spell = (np.concatenate([v[i] for v in out]) for i in range(8)); sh = _share(r, P, e + 0, .35); P, sh, f, R, C, used, walk, spell = _thinned(P, sh, f, R, C, used, walk, spell)
    o = np.argsort(walk, kind="stable"); P, sh, f, R, C, used, walk, spell = (v[o] for v in (P, sh, f, R, C, used, walk, spell)); n = len(P); J = M[:3, :3]; C = np.where((r.random(n) < lost)[:, None], 0., C); X = P @ J.T + M[:3, 3]; mid = [*np.median(X, 0)[:2], 0.]; X = np.round((X - mid) * 100) / 100 + mid
    return (dict(P=X, mid=mid[:2], line=None, kind=np.where(used == 1, 1, 8), used=used, share=np.round(sh * 200) / 200, over=np.zeros(n), seen=np.full(n, 12), walks=[(str(w), int((walk == w).sum())) for w in range(5)]),
            dict(look_range=np.round(R * 10).astype(np.uint16), look_fill=f.astype(np.uint8), look_spell=spell.astype(np.int16), look_cam=np.round(C @ J.T * 100).astype(np.int16), said=np.array(json.dumps(dict(n=n)))))


def the_judge(say=print):
    import tune_dots as TD
    from tune_clean import Clean
    with tempfile.TemporaryDirectory() as d:
        _, _, M = TD._hang_yard(d, many=300); T = Clean(f"{d}/clean.npz"); A = TD.airs([f"{d}/locked.npz", f"{d}/second.npz"], lambda *_: None); B = TD.stands_of([f"{d}/locked.npz", f"{d}/second.npz"]); log = []

        def go(nm, more=lambda D, S: None, **k):
            log.clear(); D, S = twin_yard(M, B, **k); more(D, S); O = OL.judge(nm, D, S, T, M, A, B, log.append); assert all(len(v) < 890 for v in log) and not any(re.search(r"nan|inf\b", v) for v in log), [v for v in log if len(v) >= 890 or "nan" in v]; return O, D, S
        O, D, S = go("made up"); [say(v) for v in log]; assert [O[k] for k in ("V", "L1", "L2", "L3", "L4", "L5", "next")] == ["HOLDS"] * 6 + ["GOES"], O
        D["line"] = OL.levels(D["P"] - [*D["mid"], 0], S["look_cam"] / 100., D["used"], D["share"], S["look_fill"], S["look_range"] / 10., OL.spells(np.repeat(np.arange(5), [n for _, n in D["walks"]]), S["look_spell"]))[1]; log.clear(); Q = OL.by_the_file("made up", D, T, M, log.append); assert all(Q[k] == O[k] for k in ("L1", "L2", "L3", "L4")) and len(log) >= 6 and all(len(v) < 890 for v in log), (Q, O)
        said = {}

        def wrong(D, S):      # (fewer dots lie there, but the others speak for them: today's middle is right and the rule's is not)
            z = ((D["P"] - M[:3, 3]) @ M[:3, :3])[:, 2]; b = (D["used"] == 2) & (np.abs(np.abs(z) - 9) < .6); D["share"][b] = np.where(np.abs(z[b]) > 9.2, 1., .5)
        for nm, want, k in (("no haze", dict(L1="FAILS", L2="FAILS", next="NOT MADE"), dict(haze=1.3 * IN)), ("the thin things hidden", dict(L1="HOLDS", L2="HOLDS", L5="FAILS", next="NOT SHOWN"), dict(hidden=True)), ("the looks bear out the wrong place on half of every wall", dict(L3="FAILS", next="NOT SHOWN"), dict(sheet=.4, more=wrong)), ("too little", dict(L1="NOT TOLD", L2="NOT TOLD", next="NOT TOLD"), dict(many=.03)), ("one dot in twenty of no known camera", dict(V="FAILS", next="NOTHING READ"), dict(lost=.05))):
            O, D, S = go(nm, **k); said[nm] = O; say(f"  {nm}: " + ", ".join(f"{a} {b}" for a, b in O.items())); assert all(O[a] == b for a, b in want.items()), (nm, O, log)
        for nm, f in (("a row missing", lambda D, S: S.update(look_spell=S["look_spell"][1:])), ("an older map", lambda D, S: S.pop("look_cam"))):
            assert go(nm, f, many=.03)[0] == {"V": "FAILS", "next": "NOTHING READ"}, nm
        log.clear(); assert OL.judged(lambda: 1 / 0, log.append) is None and "NOT TOLD" in log[0]
    H = dict(V="HOLDS", L1="HOLDS", L2="HOLDS", L3="HOLDS", L4="HOLDS", L5="HOLDS"); N = dict(over=1., things=.97); f = lambda n=None, **k: OL.follows({**H, **k}, {**N, **(n or {})})[0]  # noqa: E731
    assert [f(), f(L5="FAILS", n=dict(things=.9)), f(L5="FAILS", n=dict(things=.8)), f(L3="FAILS", n=dict(over=1.2)), f(L3="FAILS", n=dict(over=1.3)), f(L1="STRUCK"), f(L1="STRUCK", L2="STRUCK"), f(L1="STRUCK", L2="FAILS"), f(L1="FAILS", L2="NOT TOLD"), f(L2="FAILS", L4="FAILS")] == ["GOES", "GOES", "NOT SHOWN", "GOES", "NOT SHOWN", "ONE HOLDS", "NOTHING", "NOT MADE", "NOT TOLD", "ONE HOLDS"], "the table of 6.115 (4)"


def through(say=print):
    """the study word through surfaces.py whole"""
    import one_surface_yard as OY
    import own_heights as HT
    import roof_open_yard as RY
    import tune_dots as TD
    t0 = time.time(); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="own-line-"); base = "default asked-share tops"
    try:
        RY.yard(d, ["other", "building", "turf", "tree", "sky"]); i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > 0) & (e < 30))[None] & ((n > 0) & (n < 16))[:, None]
        enc = lambda a: RY.base64.b64encode(RY.zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); json.dump(dict(v=1, cellM=RY.FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w")); os.makedirs(f"{d}/no"); open(f"{d}/no/numba.py", "w").write("raise ImportError('none here')\n")  # noqa: E731

        def make(name, study, lidar, py=here, **env):
            out = f"{d}/{name}"; os.makedirs(out); p = subprocess.run([sys.executable, f"{py}/surfaces.py", *[f"{d}/w{q}" for q in range(4)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1", **env})
            assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; raw = lambda f: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(f).read(), count=1) if f.endswith(".bin") else open(f, "rb").read()  # noqa: E731      (the 3D file says when it was made, to the second)
            return {f: raw(f"{out}/{f}") for f in sorted(os.listdir(out)) if f != "surface.npz"}, RY.plain(p.stdout + p.stderr, out), out
        mine = lambda s: [x for x in s.splitlines() if "ITS OWN LINE" in x]  # noqa: E731
        for l in (True, False):
            nm = "with a lidar" if l else "without"; off, on, both, back = (make(f"{v}{int(l)}", base + more, l, **env) for v, more, env in (("off", "", {}), ("on", " own-line", {}), ("both", " own-line surface own-heights", {}), ("back", " own-line", dict(TUNE_OLD="ownline"))))
            assert off[:2] == back[:2] and not mine(off[1]), "turned back by TUNE_OLD: as if it had not been given"; assert {f: v for f, v in off[0].items() if f != "mapcloud.bin"} == {f: v for f, v in on[0].items() if f != "mapcloud.bin"}, "another file than the 3D one changed"
            L = mine(on[1]); assert len(L) == 1 and len(L[0]) < 890 and "not done" not in L[0] and [x for x in on[1].splitlines() if x not in L and "EVERY WALK TOGETHER" not in x] == [x for x in off[1].splitlines() if "EVERY WALK TOGETHER" not in x], L      # (that one line says how many MB the file has)
            (G, P, r), (H, Q, s) = (HT.cloud(f"{x[2]}/mapcloud.bin") for x in (off, on)); assert {k_: v for k_, v in H.items() if k_ != "at"} == {**{k_: v for k_, v in G.items() if k_ != "at"}, "line": True} and np.array_equal(P, Q) and s[:len(r)] == r and len(s) == len(r) + H["n"] + -H["n"] % 4, "all that stands before the last part is the same to the byte"
            for x, heights in ((on, False), (both, True)):
                D = TD.read(f"{x[2]}/mapcloud.bin"); t = OL.today(D["used"], D["share"]); asked = t < 3; assert D["line"] is not None and ((D["line"] < 3) == asked).all() and asked.any() and (D["line"] <= t).all() and bool(D["heights"]) == (heights and "NOT DONE" not in x[1]), "no dot is drawn stronger than today"
            S = dict(np.load(f"{both[2]}/surface.npz")); v = OL.levels(D["P"] - [*D["mid"], 0], S["look_cam"] / 100., D["used"], D["share"], S["look_fill"], S["look_range"] / 10., OL.spells(np.repeat(np.arange(len(D["walks"])), [n_ for _, n_ in D["walks"]]), S["look_spell"]))[1]; assert np.array_equal(v, D["line"]) and OL.looks_right(D, S)[0] == "HOLDS", "the map's making and the judge give every dot the same level"
            say(f"  {nm}: off and turned back the same to the byte, {len(off[0])} files and the log ({len(off[1].splitlines())} lines); on, {H['n']:,} dots, one byte more each and nothing else, {(os.path.getsize(f'{on[2]}/mapcloud.bin') - os.path.getsize(f'{off[2]}/mapcloud.bin')) / 1e3:.0f} kB more of {os.path.getsize(f'{off[2]}/mapcloud.bin') / 1e3:.0f} zipped; the judge's levels are the file's on all {len(v):,}\n    | {L[0].strip()}")
            if os.environ.get("BESIDE"):
                was = make(f"was{int(l)}", base, l, os.environ["BESIDE"]); assert was[1] == off[1] and was[0] == off[0], "off is not the commit's"; say(f"  {nm}: off, against the other commit's: {len(was[0])} files and the log the same to the byte")
        for v, study, env in (("no numba", base + " own-line", dict(PYTHONPATH=f"{d}/no{os.pathsep}{os.environ.get('PYTHONPATH', '')}")), ("the points not asked", " ".join(w_ for w_ in OY._default() if w_ != "asked-share") + " tops own-line", {})):
            o = make(v.replace(" ", ""), study, False, **env); q = mine(o[1]); assert len(q) == 1 and "not done" in q[0] and "line" not in HT.cloud(f"{o[2]}/mapcloud.bin")[0], (v, q); assert v != "no numba" or o[0] == off[0]; say(f"  {v}: the update goes on as ever; {q[0].strip()}")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    say(f"own-line through surfaces.py: ok ({time.time() - t0:.0f} s)")


def _one(a):
    import asked as A
    import one_surface_yard as Y
    name, seed, near = a; looks, _, X = Y.walks_of(dict(one=(.10, .03, .03, .07), two=(.10, .06, .05, .10))[name], seed=seed, W=7, spells=2, photos=5); W = len(looks); X = X if near else X[X[:, 8] > 3.05]; X = X[((np.abs(X[:, 0]) < 7) & (X[:, 1] > -3) & (X[:, 1] < 8)) | ((X[:, 0] < -8) & (np.abs(X[:, 1]) < 1.5))]; P, C, w, s, r, k, f = X[:, :3], X[:, 3:6], X[:, 6].astype(int), X[:, 7].astype(int), X[:, 8], X[:, 9].astype(int), X[:, 10] > 0
    keep = np.concatenate([np.flatnonzero(w == q)[Y.cubes(P[w == q], np.lexsort((np.random.default_rng(q).random((w == q).sum()), -((r[w == q] < 6).astype(int) + ~f[w == q]))))] for q in range(W)]); sh = A.share(A.ask(P[keep], C[keep], w[keep], s[keep], looks)); i = np.sort(Y.cubes(P[keep], np.argsort(-np.nan_to_num(sh, nan=.5), kind="stable"))); j = keep[i]; P, sh = P[j], sh[i].copy()
    b = np.unique(np.floor(P / .6096).astype(int) @ [1000003, 1009, 1], return_inverse=True)[1].ravel(); sh[np.random.default_rng(1).random(b.max() + 1)[b] < .42] = np.nan; sh = np.round(sh * 200) / 200; used = np.where(k[j] == Y.FLOOR, 1, 2); sort = used - 1; D = (P, C[j] - P, used, sh, f[j], r[j], OL.spells(w[j], s[j]))      # (in 42 of 100 places nobody else looked, as on the lot)
    import tune_dots as TD
    st = lambda v: v > 0; was = st(OL.today(used, sh)); now = st(OL.levels(*D)[1]); lot = was.copy(); g = np.random.default_rng(1)  # noqa: E731
    for z in (0, 1):
        q = np.flatnonzero(was & (sort == z)); lot[g.permutation(q)[:int((was & ~now & (sort == z)).sum())]] = False
    arms = {"today": was, "neighbours alone (G26)": was & ~TD.quiet(P, sort, used, sh), "THE RULE": now, "N1, as many by lot": lot, "as many, the poorest looks": OL.poorest(was, now, sort, sh, f[j], r[j]), "N2, the line along the wall": st(OL.levels(*D, turned="along")[1]), "the line level, square to the sight": st(OL.levels(*D, turned="level")[1]), "a reach of 60 in": st(OL.levels(*D, reach=60.)[1]), "the full ones alone": OL.levels(*D)[1] == 2}
    from scipy.spatial import cKDTree
    spot = lambda *a: np.array([v.ravel() for v in np.meshgrid(*a)]).T; at = np.arange; feet_ = {1: spot(at(-.85, 5.9, .3048), 6., at(.4, 2.6, .3048)), 0: np.concatenate([spot(at(-5.8, .9, .3048), at(-1.8, 5.2, .3048), 0.), spot(at(1.1, 5.2, .3048), at(-1.8, 5.2, .3048), Y.STEP)])}; things = (spot((3.06, 3.125, 3.19), 5.797, at(.2, 1.9, .1)), spot(0., 3.45, at(.2, 1.4, .1)), spot(at(-5.9, -4.1, .127) + .03, 3., at(.3, 1.6, .1)), spot(at(-3.9, -2.1, .1), 3., at(.3, 1.7, .1))); E = Y.errors(P); out = {}  # noqa: E731
    for nm, m in arms.items():
        v = []
        for z, ax in ((1, (0, 2)), (0, (0, 1))):
            err, ok, _ = E["wall" if z else "ground"]; q = ok & m & (sort == z); off = (P[q, 1] - 6 if z else P[q, 2] - np.where(P[q, 0] < 1, 0, Y.STEP)) / IN; a = np.floor(P[q][:, ax] / .3048).astype(int) @ [100003, 1]; c = [np.isfinite(cKDTree(P[b_ & (sort == z)]).query(feet_[z], distance_upper_bound=.3048)[0]) for b_ in (was, m)]; v += [*np.percentile(np.abs(off), (50, 80, 95)), np.median(OL.feet(a, off)[2]), np.percentile(np.abs(OL.feet(a, off)[1]), 80), 100 * (c[0] & c[1]).sum() / max(1, c[0].sum())]
        out[nm] = v + [100 * np.mean(cKDTree(P[m]).query(t)[0] < 6 * IN) for t in things]
    return out


def table(say=print):
    """6.115 (5): eight yards, their mean; and the same yards with every look from under 10 ft taken away (on the lot a tenth of the walls' dots are such, here a third)"""
    J = [(n, s, k) for k in (True, False) for s in (3, 11, 12, 13) for n in ("one", "two")]
    with multiprocessing.get_context("fork").Pool(4) as ex:
        E = ex.map(_one, J, chunksize=1)
    for near in (True, False):
        R = [e for e, q in zip(E, J) if q[2] == near]; say(f"  {'as they are' if near else 'NO LOOK FROM UNDER 10 FT'}: inches off at 50 / 80 / 95, a square foot's thickness, its middle at 80, and the square feet kept: wall | ground | of the box, the post, the slats and the panel how much has a strong dot within 6 in")
        for nm in R[0]:
            v = np.mean([r[nm] for r in R], 0); g = lambda q: f"{q[0]:.1f} / {q[1]:.1f} / {q[2]:.1f}, {q[3]:.1f}, {q[4]:.1f}, {q[5]:.1f}%"; say(f"  {nm:36s} {g(v)} | {g(v[6:])} | " + " / ".join(f"{x:.0f}" for x in v[12:]))  # noqa: E731


def size(n=3_800_000, say=print):
    """A lot's worth of dots: a part of the yard set side by side, half as many again not asked"""
    from one_surface import memory
    D = yard(); k = D["used"] > 0; D = {q: v[k] for q, v in D.items()}; m = int(np.ceil(.5 * n / k.sum())); E = {q: np.tile(v, (m, 1)) if v.ndim == 2 else np.tile(v, m) for q, v in D.items()}; i = np.repeat(np.arange(m), k.sum()); E["P"] = E["P"] + np.c_[30. * (i % 8), 32. * (i // 8), 0 * i]; rest = n - len(i); E = {q: np.concatenate([v, np.zeros((rest, *v.shape[1:]), v.dtype)]) for q, v in E.items()}; was = memory(); OL.kernel(); t = time.time(); _, v = _ask(E); say(f"  {n:,} dots, {len(i):,} of them asked: {time.time() - t:.1f} s on {os.cpu_count()} cores; {memory()} (before: {was})"); return v


def selftest(say=print):
    t = time.time(); rule(say); the_judge(say); say(f"own_line_yard: ok ({time.time() - t:.0f} s)")


if __name__ == "__main__":
    {"through": lambda: through(), "table": lambda: table(), "size": lambda: size(*map(int, sys.argv[2:3]))}.get((sys.argv[1:] or [""])[0], selftest)()
