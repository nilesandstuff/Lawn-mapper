#!/usr/bin/env python3
"""
THE MADE-UP YARDS THAT TRY 6.122 (core session, 2027-01-01; docs/TWIN-TUNING.md 6.122 (9)): a clean twin and a file of dots beside it, put through ground-sheet.mjs and ground_sheet_judge.py whole, each bar shown to fail when it should. No lot's numbers are in it; how errors spread from foot to foot is a guess.

    python -I scan/tools/ground_sheet_judge.py --selftest            (under a minute; node is needed)
    python -I scan/tools/ground_sheet_yard.py many <folder> [dots]   a yard of so many dots (3.8 million unless said), for the time and the memory it takes
"""
import gzip
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FT, IN, UNREAD = .3048, .0254, "1798409126535"
SIDE = 96                                   # ft: 64 tiles of 12 ft


def field(r, n, reach, sd):
    """A wandering height over n x n square feet, in"""
    from scipy.ndimage import gaussian_filter
    f = gaussian_filter(r.standard_normal((n + 40, n + 40)), reach)[20:-20, 20:-20]; return f / f.std() * sd


def truth(x, z, kind):
    """The yard's ground (in) at x, z (ft): level, a 20% bank, a kerb of 5 in, a terrace of 2.5 ft; or pegs of 7 in, a square foot each, one in nine, over half of it or a fifth"""
    t = x * .031      # (never quite level: the file's whole centimetres must not fall alike on every foot)
    if kind.startswith("pegs"):
        x, z = np.floor(x), np.floor(z); return np.where((x % 3 == 0) & (z % 3 == 0) & (x < (SIDE // 2 if kind == "pegs half" else SIDE // 5)), 7., 0.) + t
    return np.where(x < 30, 0, np.minimum(x - 30, 20) * 2.4) + np.where(z >= 48, 5., 0) + np.where(x >= 72, 30., 0) + t


def yard(d, kind="yard", walks=7, per=2.6, s=3.6, own=2.2, reach=6, shared=0., shared_reach=6, shared_from=0., angle=.5, known=1., extra=True, high=True, seed=1, name="made"):
    """-> the folder's clean.npz, map.json and <name>.bin. s: each dot's own scatter (in); own: how each walk wanders by itself; shared: what all walks have wrong alike, from that part of the yard on; known: the part of the yard the twin may judge; extra: a rock and low plants named ground, trunks' feet, loose dots named turf, a walk 5 ft too high over a third of it"""
    import tune_clean as TC
    import tune_dots as TD
    r = np.random.default_rng(seed); g = np.arange(SIDE); ix, iz = np.repeat(g, SIDE), np.tile(g, SIDE); k = len(ix); z0 = np.zeros(k); y = truth(ix + .5, iz + .5, kind) * IN; sl = np.where((ix >= 30) & (ix < 50) & (kind == "yard"), .2, 0.)
    F = dict(centre=np.array([[10 * FT, 5 * FT, -20 * FT]]), along=np.array([[1., 0, 0]]), up=np.array([[0, 1., 0]]), normal=np.array([[0, 0, -1.]]), half_l=np.array([5 * FT]), half_h=np.array([5 * FT]), nu=np.array([10]), nv=np.array([10]), mark=np.zeros(1, "u1"), judges=np.array([TC.BIT["wall_place"]], np.uint32), fold=np.zeros(1, "u1"), zone=np.zeros((1, 2), np.int64))
    if not os.path.exists(f"{d}/clean.npz"):
        TC.write_clean(f"{d}/clean.npz", dict(g=dict(ix=ix, iz=iz, y=y, gx=sl, gz=z0, lo=y, hi=y, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z0, e_shared=z0, judges=np.where(ix < known * SIDE, TC.BIT["ground_height"], 0).astype(np.uint32), fold=np.zeros(k, "u1"), zone=np.c_[np.floor(ix * FT / 8), np.floor(iz * FT / 8)].astype(np.int64)), f=F, c=dict(face=np.zeros(100, int), state=np.full(100, TC.FACE, "u1"), lo=np.zeros(100), hi=np.zeros(100))), dict(v=1))
    a = angle; M = np.eye(4); M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]; M[:3, 3] = 13 * FT, 23 * FT, 50; json.dump(dict(M=M.ravel().tolist()), open(f"{d}/map.json", "w"))
    both = field(r, SIDE, shared_reach, shared) if shared else np.zeros((SIDE, SIDE)); both[:int(shared_from * SIDE)] = 0; X, K, U, A, C = [], [], [], [], []; W = []
    for w in range(walks):
        n = r.poisson(per * SIDE * SIDE); p = r.random((n, 2)) * SIDE; c = tuple(np.floor(p).astype(int).T); f = field(r, SIDE, reach, own); e = r.normal(0, s, n); h = f[c] + both[c] + e; q = np.abs(f[c] + e) < 7.9; p, h = p[q], h[q]; n = len(h); hh = truth(*p.T, kind) + h + (60 * (p[:, 1] < 30) if high and w == 5 and extra else 0); kd, us = r.choice([1, 2, 3, 4], n, p=[.7, .1, .1, .1]), np.ones(n, int)
        if extra:
            m = 900; lo = r.random((m, 2)) * SIDE; t = np.c_[r.normal(20, .3, m // 3), r.normal(20, .3, m // 3)]; rock = np.c_[r.uniform(10, 13, m // 3), r.uniform(60, 63, m // 3)]; turf = r.random((2 * m, 2)) * SIDE
            p = np.r_[p, lo, t, rock, turf]; hh = np.r_[hh, truth(*lo.T, kind) + r.uniform(8, 120, m), truth(*t.T, kind) + r.uniform(0, 7.9, m // 3), truth(*rock.T, kind) + 7, truth(*turf.T, kind) + r.choice([-1, 1], 2 * m) * r.uniform(8, 20, 2 * m)]; kd, us = np.r_[kd, np.full(m, 2), np.full(m // 3, 6), np.full(m // 3, 5), np.full(2 * m, 1)], np.r_[us, np.zeros(m, int), np.ones(2 * (m // 3), int), np.zeros(2 * m, int)]
        X.append(np.c_[p[:, 0] * FT, hh * IN, p[:, 1] * FT]); K.append(kd); U.append(us); off = np.abs(hh - truth(*p.T, kind)); A.append(np.where(r.random(len(hh)) < .1, 255, np.where((off > 9) | (off > 5) & (r.random(len(hh)) < .5), 40, 180))); C.append(np.clip(r.poisson(6, len(hh)), 1, 255)); W.append(dict(id=UNREAD if w == walks - 1 and high == "unread" else str(100 + w), n=len(hh), built=True))
    P = np.concatenate(X) @ M[:3, :3].T + M[:3, 3] + [0, 0, .4]; mid = np.median(P, 0)[:2]; i0, j0 = (np.floor(P[:, :2].min(0) / FT).astype(int) - 2); w, h = (np.floor(P[:, :2].max(0) / FT).astype(int) + 3 - [i0, j0]); hd = json.dumps(dict(v=3, over=True, seen=True, asked=True, n=len(P), middle=mid.tolist(), walks=W, grid=dict(i0=int(i0), j0=int(j0), w=int(w), h=int(h), cellM=FT), planes=[], **(dict(under="at24") if name == "bundle" else {}))).encode(); pad = lambda b: b + b"\0" * (-len(b) % 4)  # noqa: E731
    u8 = lambda v: pad(np.asarray(v).astype("u1").tobytes()); N = len(P); body = pad(b"MCL1" + np.uint32(len(hd)).tobytes() + hd) + pad(np.round((P - [*mid, 0]) * 100).astype("<i2").tobytes()) + u8(np.c_[np.full((N, 3), 90), np.concatenate(K)]) + u8(np.concatenate(U)) + 2 * u8(np.zeros(w * h)) + u8(np.zeros(N)) + u8(np.concatenate(C)) + u8(np.concatenate(A))  # noqa: E731
    with gzip.open(f"{d}/{name}.bin", "wb", 1) as f_:
        f_.write(body)
    assert len(TD.read(f"{d}/{name}.bin")["P"]) == N; return f"{d}/{name}.bin"


def step0(d, *maps, leave=""):
    """ground-sheet.mjs, as the task calls it -> (whether it ended well, its lines)"""
    q = subprocess.run(["node", os.path.join(HERE, "ground-sheet.mjs"), f"{d}/sheet", *(["--leave", leave] if leave else []), *(f"{os.path.basename(m)[:-4]}={m}" for m in maps)], capture_output=True, text=True, stdin=subprocess.DEVNULL); return q.returncode == 0, (q.stdout + q.stderr).splitlines()


def selftest(say=print):
    import ground_sheet_judge as GJ
    import tune_dots as TD

    def go(what, role="made", **kw):
        with tempfile.TemporaryDirectory() as d:
            m = yard(d, name=role, **kw); ok, log = step0(d, m); assert ok, log; J = json.load(open(f"{d}/sheet/said.json")); o = J["maps"][0]; out = []; O, W, row = GJ.run(f"{d}/clean.npz", f"{d}/map.json", f"{d}/sheet", {role: m}, out.append); assert max(map(len, log + out)) < 890, max(log + out, key=len); say(f"  {what}: step 0 {o['bars']}; step 1 {O.get(role, '-')} {W.get(role, '')}"); return o, O.get(role), W.get(role, {}), log, out, row
    TD.selftest_lean()      # (6.126: whose zero is whose, before anything hangs on it: with the whole fault put back every yard below still passes, for none of them leans)
    o, w, W, log, out, row = go("a yard with a bank, a kerb, a terrace, a rock, and a walk 5 ft too high over a third of it"); assert o["bars"] == dict(S1="HOLDS", S2="HOLDS", S3="HOLDS") and not o["wide"] and w == "HOLDS" and set(W[8].values()) == {"HOLDS"} and row.startswith("STEPS 0 AND 1 HOLD AS LIVE"), (o, w, W, log, out); v = next(x for x in out if "D1 NEARER" in x); t, e = (float(v.split(x)[1].split(" / ")[1]) for x in ("TODAY ", "the faint ones too: ")); assert t < .97 * e, ("the faint dots are not in TODAY", v)
    # each bar of step 0 by itself
    o, *_, log, out, row = go("too few dots", per=.55, extra=False); assert o["bars"]["S1"] == "FAILS" and row is None and "CLOSED" in log[-1] and "not printed" in out[-1].lower(), (o, log[-1])
    o, *_, log, _, _ = go("a jumble, every foot its own height", own=2, shared=6, shared_reach=.6, s=2, extra=False); two = [v for v in log if "S2 SMOOTH" in v]; assert o["wide"] and len(two) == 2 and ": FAILS. In no rule" in two[0] and "THE SECOND FORM" in two[1], (o, log)
    o, *_, log, _, row = go("a worse jumble, which fails S3 beside S2: that ends it, and the second form is not asked", own=3, shared=7, shared_reach=.6, s=1, extra=False); assert o["bars"] == dict(S1="HOLDS", S2="FAILS", S3="FAILS") and not o["wide"] and o["word"] == "FAILS" and not any("THE SECOND FORM" in v for v in log) and row is None, (o, log)
    o, *_ = go("walks on floors of their own", own=7, reach=9, s=1, walks=3, extra=False, per=5); assert o["bars"]["S3"] == "FAILS", o
    # of step 1
    o, w, W, _, out, row = go("one error all walks share, and little scatter", shared=4, shared_reach=7, s=1.5, own=1, extra=False); assert w == "CLOSED" and W[8]["D1"] == W[8]["D2"] == "FAILS" and row.startswith("CLOSED"), (o, w, W, out)
    o, w, W, _, out, row = go("scatter and a shared error, both small", shared=2.2, shared_reach=5, s=2.6, own=.3, extra=False); assert w == "HOLDS" and W[8]["D1"] == "HOLDS" and W[8]["D2"] == "FAILS" and any("D2 fails alone" in v for v in out), (o, w, W, out)
    o, w, W, _, out, _ = go("pegs of 7 in over a fifth of it, which joining swallows", kind="pegs", s=2, own=1.5, angle=0, extra=False); assert W[8]["D3"] == "FAILS" and W[4]["D3"] == "HOLDS" and w == "HOLDS" and any("within 4 in, not 8" in v for v in out), (o, w, W, out)
    o, w, W, _, out, _ = go("the same pegs over half of it", kind="pegs half", s=2, own=1.5, angle=0, extra=False); assert W[8]["D3"] == "FAILS" and w == "HOLDS" and any("small steps are smoothed" in v for v in out), (o, w, W, out)
    o, w, W, _, out, _ = go("pegs in one half and a jumble in the other, so the second form, whose own middles swallow the pegs", kind="pegs", s=3, own=1, shared=6, shared_reach=.6, shared_from=.5, known=.5, angle=0, extra=False); assert o["wide"] and W[8]["D3"] == W[4]["D3"] == "FAILS" and w == "HOLDS" and any("small steps are smoothed" in v for v in out), (o, w, W, out)
    o, w, W, _, out, _ = go("a twin that knows a tenth of it", known=.1, extra=False); assert W[8]["D1"] == W[8]["D2"] == W[8]["D3"] == "NOT TOLD" and W[8]["D5"] == "HOLDS" and any("D1 (nearer) is NOT TOLD" in v for v in out), (w, W, out)
    # what was written out, spoiled by hand: a floor put up, and a dot moved that was not to be; and the bundle alone
    with tempfile.TemporaryDirectory() as d:
        yard(d, name="live", per=.55, extra=False); m = yard(d, name="bundle", high="unread"); ms = dict(live=f"{d}/live.bin", bundle=m); ok, log = step0(d, *ms.values()); assert not ok and log[-1].startswith("REFUSED") and len(log) == 2, log
        ok, log = step0(d, *ms.values(), leave=UNREAD); assert ok and "Left out before anything is counted: 1 of 7" in "".join(log) and UNREAD not in "".join(log), log; ask = lambda: GJ.run(f"{d}/clean.npz", f"{d}/map.json", f"{d}/sheet", ms, out.append); O, W, row = ask(); assert O == dict(live="FAILS step 0", bundle="HOLDS") and "BUNDLE ONLY" in row, (O, row)  # noqa: E731
        S = {k: np.load(f"{d}/sheet/bundle/{k}.npy") for k in ("sort", "on8", "z8", "on4", "z4")}; assert (S["sort"] == 255).sum() == json.loads(gzip.open(m).read(3000)[8:].split(b', "grid"')[0] + b"}")["walks"][-1]["n"] and not S["on8"][S["sort"] == 255].any() and (S["on8"] != S["on4"]).any()
        D, put = TD.read(m), lambda nm, a, kind: np.save(f"{d}/sheet/bundle/{nm}.npy", a.astype(kind)); own = np.round(D["P"][:, 2] * 100).astype(int); on = S["on8"] > 0; put("z8", np.where(on, own + np.minimum(S["z8"] - own + 2, 30), own), "<i2"); O, W, row = ask(); assert W["bundle"][8]["D4"] == "FAILS" and W["bundle"][8]["D5"] == "HOLDS" and O["bundle"] == "WAITS" and row.startswith("NOTHING IS BUILT YET"), (O, W)
        # D5 by the judge's own reading of which dots are ground: a dot moved that is not pressed; trunks' feet the drawing itself called ground, pressed and moved; the same, not moved; a ground dot moved too far
        def spoil(rows, by, sort=None, press=False):
            q, z, o = S["sort"].copy(), S["z8"].copy(), S["on8"].copy(); z[rows] = own[rows] + by; o[rows] |= press; q[rows] = q[rows] if sort is None else sort; put("z8", z, "<i2"); put("on8", o, "u1"); put("sort", q, "u1"); O, W, row = ask(); return O["bundle"] == "VOID" and W["bundle"][8]["D5"] == "FAILS" and row.startswith("VOID") and "no page is built" in row
        foot = np.flatnonzero((D["kind"] == 6) & (D["used"] == 1) & (S["sort"] == 0))[:200]; assert len(foot) == 200 and spoil(foot[:1], 1) and spoil(foot, 9, 1, True) and spoil(foot, 0, 1) and spoil(np.flatnonzero(on & (S["sort"] == 1))[:1], 31) and not spoil(foot[:0], 0), (O, W)
    assert (GJ.beside(.7004, .7), GJ.beside(.69, .7), GJ.beside(.0503, .05, 1, 100)) == ("0.7004", "0.69", "5.03"), "a bar missed by a hair shows it"
    rows = [("HOLDS", "HOLDS", "HOLDS", "STEPS 0 AND 1 HOLD AS LIVE"), ("HOLDS", "CLOSED", "CLOSED", "does not show the choice"), ("CLOSED", "HOLDS", "WAITS", "BUNDLE ONLY"), ("CLOSED", "CLOSED", "HOLDS", "CLOSED ("), ("FAILS step 0", "FAILS step 0", "-", "CLOSED ("), ("WAITS", "CLOSED", "HOLDS", "NOTHING IS BUILT YET"), ("WAITS", "HOLDS", "HOLDS", "NOTHING IS BUILT YET"), ("HOLDS", "WAITS", "HOLDS", "NOTHING IS BUILT YET"), ("CLOSED", "VOID", "HOLDS", "VOID"), ("HOLDS", "HOLDS", "VOID", "VOID")]
    for *v, must in rows:
        s = GJ.table(dict(zip(("AS LIVE", "THE BUNDLE", "TOLD ALONE"), v)), lambda _: 0); assert must in s and ("is built and the" in s or "the page is built," in s) == (must in ("STEPS 0 AND 1 HOLD AS LIVE", "does not show the choice", "BUNDLE ONLY")), (v, s)
    print("ground_sheet_judge selftest: ok")


if __name__ == "__main__":
    if sys.argv[1:2] == ["many"]:
        n = float(sys.argv[3]) if len(sys.argv) > 3 else 3.8e6; SIDE = 180; print(yard(sys.argv[2], per=n / 7 / SIDE ** 2 / .97))
    else:
        selftest()
