#!/usr/bin/env python3
"""TWO MAPS LAID ON ONE ANOTHER FOR THE OWNER'S EYES (core session, 2026-12-31; docs/SCAN-PLAN.md, the last section): what together.html?lot=<lot>&trial=1 switches between.

    python -I scan/tools/eyes_pair.py make <today's mapcloud.bin> <the one on trial> <out folder> --id <id> --lot <first|second> --say <key of eyes-words.json> --of <a> <b> [--by ground|squares|drawn] [--live <the live mapcloud.bin>]
    python -I scan/tools/eyes_pair.py --selftest

THE TWO FILES DO NOT SHARE A ZERO: each has the middle of its own dots for its own (surfaces.py write_cloud), across and in height. Laid one on the other as they are, every wall would jump at the switch by the difference of the zeros. So the second is moved onto the first: across by the two middles, which are known; in height by the middle of the differences of the ground both have, square foot by square foot. A step common to ALL heights is thereby lost, means nothing in this view, and is printed.
THE PLACES the page flies to are where the two differ MOST, and are chosen blind: this tool does not say, and does not know, which of the two is the better one.
--by drawn: the two hold the SAME dots and the second alone says how each stands on its own line of sight (own_line.py; docs/TWIN-TUNING.md 6.115 (6)). Places 1 to 3 are where the most strong dots of built things go faint, 4 the same of ground, 5 THE PRICE: where the most 1 ft cubes in which other looks bore out three strong built dots or more lose their last.
The log: counts, sizes, shares and inches. The files are the yard's shape: private.
"""
import gzip
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, IN = .3048, .0254
PATCH, FAR, MOST = 12, 25, 5            # a place is so many feet across; two of them so far apart; so many of them
LEAST, CAP = 5, 12.                     # ground dots a square foot; the most a square counts, in
SEE, THICK, SHARE, NEED = 3., 4., .4, 3  # to be seen by eye: a middle over 3 in off or a thickness over 4 in, on 40 in 100 of a place's squares, at three places


def say(s):
    print(s, flush=True)


def load(path):
    """A map's file (together-file.js parseTogether) -> its header, its dots in metres on the map (heights from its own zero), what each was used for, the map's squares"""
    b = gzip.open(path, "rb").read()
    if b[:4] != b"MCL1":
        raise SystemExit("not the file of every walk together")
    up = lambda n: n + (-n % 4)  # noqa: E731
    hl = int(np.frombuffer(b, "<u4", 1, 4)[0]); h = json.loads(b[8:8 + hl]); n = h["n"]; o = up(8 + hl); G = h["grid"]; nsq = G["w"] * G["h"]
    p = np.frombuffer(b, "<i2", n * 3, o).reshape(-1, 3) / 100.; o = up(up(o + n * 6) + n * 4); used = np.frombuffer(b, np.uint8, n, o); o = up(o + n); sq = np.frombuffer(b, np.uint8, nsq, o).reshape(G["h"], G["w"])
    return h, np.c_[p[:, 0] + h["middle"][0], p[:, 1] + h["middle"][1], p[:, 2]], used, sq


def ground(P, used, I0, J0, W, H):
    """The ground dots of each square foot: how many, their middle, and from the 10th to the 90th in 100 of them"""
    q = P[used == 1]; i, j = np.floor(q[:, 0] / FT).astype(int) - I0, np.floor(q[:, 1] / FT).astype(int) - J0; ok = (i >= 0) & (i < W) & (j >= 0) & (j < H); k = j[ok] * W + i[ok]; z = q[ok, 2]
    s = np.lexsort((z, k)); k, z = k[s], z[s]; u, st, n = np.unique(k, return_index=True, return_counts=True); at = lambda f: z[st + np.round(f * (n - 1)).astype(int)]  # noqa: E731
    N = np.zeros(W * H, int); M = np.full(W * H, np.nan); T = np.full(W * H, np.nan); N[u] = n; M[u] = at(.5); T[u] = at(.9) - at(.1)
    return N.reshape(H, W), M.reshape(H, W), T.reshape(H, W)


def pair(a, b, by="ground"):
    """-> the shift of b's drawing onto a's (m), the places, and what the log says of them"""
    (ha, Pa, ua, sa), (hb, Pb, ub, sb) = a, b; ma, mb = np.array(ha["middle"]), np.array(hb["middle"])
    I0, J0 = (int(np.floor(min(Pa[:, c].min(), Pb[:, c].min()) / FT)) for c in (0, 1)); W, H = (int(np.floor(max(Pa[:, c].max(), Pb[:, c].max()) / FT)) + 1 - o for c, o in ((0, I0), (1, J0)))
    na, za, ta = ground(Pa, ua, I0, J0, W, H); nb, zb, tb = ground(Pb, ub, I0, J0, W, H); both = (na >= LEAST) & (nb >= LEAST)
    if both.sum() < 100:
        raise SystemExit("THE SWITCH: the two maps have under 100 sq ft of ground in common: nothing made")
    dz = float(np.median((zb - za)[both])); d = np.where(both, (zb - za - dz) / IN, 0.); t = np.where(both, (tb - ta) / IN, 0.)
    score = np.minimum(np.abs(d), CAP) + np.minimum(np.abs(t), CAP); seen = (np.abs(d) > SEE) | (np.abs(t) > THICK); told = both
    if by == "squares":                 # (the map's own squares of two kinds: a deck here and none there)
        G, Q = ha["grid"], hb["grid"]; e, n = (np.arange(W) + I0 + .5) * FT, (np.arange(H) + J0 + .5) * FT

        def kinds(g, s):
            c, r = np.floor(e / g["cellM"]).astype(int) - g["i0"], np.floor(n / g["cellM"]).astype(int) - g["j0"]; out = np.zeros((H, W), int); C, R = np.meshgrid(c, r); ok = (C >= 0) & (C < g["w"]) & (R >= 0) & (R < g["h"]); out[ok] = s[R[ok], C[ok]]
            return out % 8              # (a guessed turf or paving is its sure one's kind: 9 and 10)
        ka, kb = kinds(G, sa), kinds(Q, sb); told = (ka > 0) | (kb > 0); seen = told & (ka != kb); score = CAP * seen
    s = np.pad(np.cumsum(np.cumsum(np.stack([score, told, seen]).astype(float), 1), 2), ((0, 0), (1, 0), (1, 0)))
    if H < PATCH or W < PATCH:
        raise SystemExit("THE SWITCH: the maps are too small for a place")
    box = s[:, PATCH:, PATCH:] - s[:, :-PATCH, PATCH:] - s[:, PATCH:, :-PATCH] + s[:, :-PATCH, :-PATCH]; best = np.where(box[1] >= 60, box[0], 0); places, said = [], []
    rng = np.arange(H - PATCH + 1)[:, None], np.arange(W - PATCH + 1)[None]
    while len(places) < MOST and best.max() > 0:
        r, c = np.unravel_index(int(best.argmax()), best.shape); w = np.s_[r:r + PATCH, c:c + PATCH]; m = told[w]; said.append((float((np.minimum(np.abs(d[w]), CAP) + np.minimum(np.abs(t[w]), CAP))[both[w]].mean()) if both[w].any() else 0., box[2][r, c] / box[1][r, c]))
        best = np.where((rng[0] - r) ** 2 + (rng[1] - c) ** 2 < FAR ** 2, 0, best)
        y, x = np.indices((PATCH, PATCH)); g = both[w]; z0 = float(np.median(za[w][g])) if g.any() else 0.; mid = np.array([(I0 + c + PATCH / 2) * FT, (J0 + r + PATCH / 2) * FT])
        fall = np.linalg.lstsq(np.c_[x[g], y[g], np.ones(g.sum())], za[w][g] / FT, rcond=None)[0][:2] if g.sum() > 20 else np.zeros(2)
        if np.linalg.norm(fall) < .03:   # (level: the slice through the middle that holds the most of the difference)
            u = [np.array([np.cos(v), np.sin(v)]) for v in np.arange(4) * np.pi / 4]; q = np.stack([x - PATCH / 2 + .5, y - PATCH / 2 + .5], -1); fall = max(u, key=lambda v: score[w][np.abs(q @ [-v[1], v[0]]) < 1.5].sum())
        fall = fall / np.linalg.norm(fall); look = np.array([-fall[1], fall[0]]); q = Pa[:, :2] - mid; along, side = q @ look, np.abs(q @ fall); up = (Pa[:, 2] > z0 + .3) & (side < 2) & (Pa[:, 2] < z0 + 2.5)
        if (up & (along < 0) & (along > -7)).sum() > (up & (along > 0) & (along < 7)).sum():
            look = -look                 # (from the side with less standing before the place)
        places.append({"id": str(len(places) + 1), "at": [round(float(v), 3) for v in (*(mid - ma), z0)], "az": round(float(np.degrees(np.arctan2(look[0], look[1])) % 360), 1), "ft": PATCH + 2, "sq": int(m.sum())})
    shift = [float(v) for v in (*(mb - ma), -dz)]; hard = sum(q >= SHARE for _, q in said) < NEED
    return shift, places, dict(said=said, hard=hard, both=int(both.sum()), over=int((both & (np.abs(d) > SEE)).sum()), thick=int((both & (np.abs(t) > THICK)).sum()), dz=dz / IN, across=float(np.linalg.norm(mb - ma)) / IN, sq=int((told & seen).sum()) if by == "squares" else None)


def levels_of(path):
    """How the page draws each dot of a map's file: today's strong ones, and by the levels on its own line of sight where the file has them (own_line.py), else None; and which of them anybody else looked at"""
    import own_line as OL
    import tune_dots as TD
    D = TD.read(path); return OL.strongly(D, OL.today(D["used"], D["share"])), None if D["line"] is None else OL.strongly(D, D["line"]), ~np.isnan(D["share"])


def drawn(a, b, was, now, borne):
    """by=drawn: the same dots in both, the second drawn by their levels -> as pair()"""
    (ha, P, used, _), (hb, Q, ub, _) = a, b
    if now is None:
        raise SystemExit("by=drawn: the map on trial does not say how its dots stand on their own line (made without own-line)")
    if len(P) != len(Q) or not np.array_equal(used, ub) or np.abs(P - Q).max() > .001:
        raise SystemExit("by=drawn: the two maps do not hold the same dots: nothing made")
    ma = np.array(ha["middle"]); I0, J0 = (int(np.floor(P[:, c].min() / FT)) for c in (0, 1)); W, H = (int(np.floor(P[:, c].max() / FT)) + 1 - o for c, o in ((0, I0), (1, J0)))
    if H < PATCH or W < PATCH:
        raise SystemExit("THE SWITCH: the maps are too small for a place")
    i, j = np.floor(P[:, 0] / FT).astype(int) - I0, np.floor(P[:, 1] / FT).astype(int) - J0; count = lambda k: np.bincount(j[k] * W + i[k], minlength=W * H).reshape(H, W).astype(float)  # noqa: E731
    built, lawn = (used == 2) | (used == 3), used == 1; up = np.floor(P[:, 2] / FT).astype(np.int64); cube = ((up - up.min()) * H + j) * W + i; had = np.unique(cube[built & was]); keeps = np.unique(cube[built & now]); every = np.setdiff1d(had, keeps); u, n = np.unique(cube[built & was & borne], return_counts=True); gone = np.setdiff1d(u[n >= 3], keeps)      # (the price is asked of cubes where three strong dots or more were borne out by other looks: haze that nobody else looked at goes by the thousand, and that is what the rule is for)
    cubes = np.bincount(gone % (W * H), minlength=W * H).reshape(H, W).astype(float)

    def boxes(g):
        s = np.pad(np.cumsum(np.cumsum(g, 0), 1), ((1, 0), (1, 0))); return s[PATCH:, PATCH:] - s[:-PATCH, PATCH:] - s[PATCH:, :-PATCH] + s[:-PATCH, :-PATCH]
    lost = {"built": boxes(count(built & was & ~now)), "ground": boxes(count(lawn & was & ~now)), "price": boxes(cubes)}; strong = {"built": boxes(count(built & was)), "ground": boxes(count(lawn & was))}; free = np.ones((H - PATCH + 1, W - PATCH + 1), bool); ry, rx = np.arange(H - PATCH + 1)[:, None], np.arange(W - PATCH + 1)[None]; places, said = [], []
    for kind in ("built", "built", "built", "ground", "price"):
        best = np.where(free, lost[kind], 0)
        if best.max() <= 0:
            continue
        r, c = np.unravel_index(int(best.argmax()), best.shape); free &= (ry - r) ** 2 + (rx - c) ** 2 >= FAR ** 2; here = (i >= c) & (i < c + PATCH) & (j >= r) & (j < r + PATCH); k = "ground" if kind == "ground" else "built"; said.append((kind, int(lost[k][r, c]), int(strong[k][r, c]), int(lost["price"][r, c])))
        mid = np.array([(I0 + c + PATCH / 2) * FT, (J0 + r + PATCH / 2) * FT]); g = P[here & lawn & now] if (here & lawn & now).sum() > 20 else P[here & now] if (here & now).any() else P[here]; z0 = float(np.median(g[:, 2])) if k == "ground" or (here & lawn & now).sum() > 20 else float(np.percentile(g[:, 2], 5)); s = P[here & built & (was & np.isin(cube, gone) if kind == "price" else now)]      # (at the price, what went and not what stayed)
        if k == "ground" or len(s) < 20:  # (along the fall, as the other places)
            f = np.linalg.lstsq(np.c_[g[:, :2] - mid, np.ones(len(g))], g[:, 2], rcond=None)[0][:2] if len(g) > 20 else np.zeros(2); across = f / np.linalg.norm(f) if np.linalg.norm(f) >= .03 else np.array([1., 0.])
        else:                            # ACROSS the thing: of eight ways the one in which the strong built dots lie narrowest; and through the middle of them, or the slice could pass beside the wall
            u = [np.array([np.cos(v), np.sin(v)]) for v in np.arange(8) * np.pi / 8]; across = min(u, key=lambda v: np.ptp(np.percentile(s[:, :2] @ v, (10, 90)))); mid = np.median(s[:, :2], 0)
        look = np.array([-across[1], across[0]]); q = P[:, :2] - mid; along, side = q @ look, np.abs(q @ across); high = (P[:, 2] > z0 + .3) & (side < 2) & (P[:, 2] < z0 + 2.5)
        if (high & (along < 0) & (along > -7)).sum() > (high & (along > 0) & (along < 7)).sum():
            look = -look                 # (from the side with less standing before the place)
        places.append({"id": str(len(places) + 1), "at": [round(float(v), 3) for v in (*(mid - ma), z0)], "az": round(float(np.degrees(np.arctan2(look[0], look[1])) % 360), 1), "ft": PATCH + 2, "sq": PATCH * PATCH})
    hard = sum(3 * l_ >= n for _, l_, n, _ in said) < NEED; return [0., 0., 0.], places, dict(said=said, hard=hard, dz=0., across=0., drawn=True, faint=int((was & ~now).sum()), strong=int((was & (used >= 1) & (used <= 3)).sum()), cubes=(len(every), len(had), len(gone)))


def share_of(a, live, n=40000):
    """How many in 100 of a map's dots the live file has too, within an inch, their heights set on one another"""
    from scipy.spatial import cKDTree
    dz = -pair(a, live)[0][2]; P = a[1]; q = P[np.random.default_rng(1).choice(len(P), min(n, len(P)), replace=False)] + [0, 0, dz]; return 100 * float(np.mean(cKDTree(live[1]).query(q, distance_upper_bound=IN)[0] < IN))


def make(fa, fb, out, id_, lot, key, of, by="ground", live=None, say=say):
    words = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyes-words.json")))
    if key not in words:
        raise SystemExit(f"say=: no such line in eyes-words.json ({', '.join(sorted(words))})")
    a, b = load(fa), load(fb); shift, places, L = drawn(a, b, *levels_of(fb)) if by == "drawn" else pair(a, b, by); os.makedirs(out, exist_ok=True); J = {"v": 1, "id": id_, "lot": lot, "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "say": words[key], "of": {"a": of[0], "b": of[1]}, "shift": [round(v, 4) for v in shift], "places": places, "hard": bool(L["hard"])}
    for k, f, h in (("a", fa, a[0]), ("b", fb, b[0])):
        J[k] = {"file": f"trial-{id_}-{k}.bin", "bytes": os.path.getsize(f), "n": h["n"]}; shutil.copyfile(f, os.path.join(out, J[k]["file"]))
    say(f"THE SWITCH, lot {lot}: 2 files, {(J['a']['bytes'] + J['b']['bytes']) / 1e6:.1f} MB, {a[0]['n']:,} and {b[0]['n']:,} dots from {len(a[0]['walks'])} and {len(b[0]['walks'])} walks; the second moved {L['across']:.1f} in across and {abs(L['dz']):.1f} in {'down' if L['dz'] > 0 else 'up'} to lie on the first.")
    if [w["id"] for w in a[0]["walks"]] != [w["id"] for w in b[0]["walks"]]:
        say("  NOT THE SAME WALKS in the two: what differs is not the thing on trial alone.")
    if L.get("drawn"):
        say(f"  The same dots in both; of {L['strong']:,} strong ones of ground and built {L['faint']:,} go faint on trial, and of {L['cubes'][1]:,} 1 ft cubes with a strong built dot {L['cubes'][0]:,} lose their last, {L['cubes'][2]:,} of them places that other looks bore out.")
        say(f"  {len(places)} places (drawn), how many of their strong dots go faint: " + ("; ".join(f"{i + 1} ({k}) {l_:,} of {n:,}" + (f", {c:,} cubes" if k == "price" else "") for i, (k, l_, n, c) in enumerate(L["said"])) or "none") + ".")
    else:
        say(f"  Of {L['both']:,} sq ft of ground that both have, its middle differs by over {SEE:.0f} in on {L['over']:,} and its thickness by over {THICK:.0f} in on {L['thick']:,}." + (f" The map's squares are of two kinds on {L['sq']:,} sq ft." if L["sq"] is not None else ""))
        say(f"  {len(places)} places ({by}): " + (", ".join(f"{m:.1f} in and {100 * q:.0f} in 100 of it to be seen" for m, q in L["said"]) or "none") + ".")
    if live:
        s = share_of(a, load(live)); J["live"] = s >= 98; say(f"  Of today's dots here the live file has {s:.0f} in 100 too." + ("" if s >= 98 else " TODAY IS NOT THE LIVE MAP: the first is this pair's own making, and the page says so."))
    json.dump(J, open(os.path.join(out, "trial.json"), "w"))
    say("  HARD TO SEE BY EYE: too few places differ by enough. The link is not to be sent, and the start page does not name it." if L["hard"] else "  TO BE SEEN BY EYE: the link may be sent.")
    return J


def write(path, P, used, middle, walks=("w1",), at="", grid=None):
    """A made-up map's file, as surfaces.py lays it out"""
    G = grid or {"i0": 0, "j0": 0, "w": 3, "h": 3, "cellM": FT}; n = len(P); hb = json.dumps({"v": 3, "over": True, "seen": True, "at": at, "middle": list(middle), "n": n, "walks": [{"id": w, "n": n if i == 0 else 0, "built": True} for i, w in enumerate(walks)], "kinds": [], "grid": G, "planes": []}).encode()
    pad = lambda b: b + b"\0" * (-len(b) % 4)  # noqa: E731
    pos = np.round((P - [*middle, 0]) * 100).astype("<i2"); one = np.full(n, 200, np.uint8); sq = np.zeros(G["w"] * G["h"], np.uint8)
    with gzip.open(path, "wb", compresslevel=1) as f:
        f.write(pad(b"MCL1" + np.uint32(len(hb)).tobytes() + hb) + pad(pos.tobytes()) + pad(np.repeat(one, 4).tobytes()) + pad(used.astype(np.uint8).tobytes()) + pad(sq.tobytes()) + pad(sq.tobytes()) + pad(one.tobytes()) + pad(one.tobytes()))


def selftest(say=say):
    import tempfile
    d = tempfile.mkdtemp(); g = np.random.default_rng(4); n = 200000
    xy = g.uniform(0, 24, (n, 2)) + [100, -50]; z = .06 * (xy[:, 0] - 100) + g.normal(0, .01, n); P = np.c_[xy, z]; used = np.ones(n); wall = g.uniform(0, 1, n) < .05; P[wall, 2] += g.uniform(0, 3, wall.sum()); used[wall] = 2; m = np.median(P[:, :2], 0)
    f = lambda k: os.path.join(d, k)  # noqa: E731
    write(f("a"), P, used, m)
    # the same yard with another zero, across and in height
    write(f("same"), P + [0, 0, .3], used, m + [.031, -.027]); A = load(f("a")); s, pl, L = pair(A, load(f("same"))); B = load(f("same")); r = np.abs(B[1] - [*B[0]["middle"], 0] + s - (A[1] - [*A[0]["middle"], 0]))
    assert r.max() < .0151 and L["hard"] and L["over"] == 0, ("one world point lands on itself, and a common lift is nothing to see", r.max(), L)
    # a step of six inches in one corner, and a ground told twice in another
    Q = P.copy(); k = (xy[:, 0] < 105) & (xy[:, 1] < -45); Q[k, 2] += 6 * IN; k2 = (xy[:, 0] > 119) & (xy[:, 1] > -31); Q[k2 & (g.uniform(0, 1, n) < .5), 2] += 8 * IN; k3 = (xy[:, 0] > 119) & (xy[:, 1] < -45); Q[k3, 2] -= 5 * IN
    write(f("b"), Q, used, m + [.031, -.027]); s, pl, L = pair(A, load(f("b"))); at = np.array([p["at"][:2] for p in pl[:3]]) + m; want = np.array([[102.5, -47.5], [121.5, -28.5], [121.5, -47.5]])
    assert not L["hard"] and all(np.linalg.norm(at - w, axis=1).min() < 1.5 for w in want), ("the three planted places are found", at, L)
    assert all(abs(np.cos(np.radians(p["az"]))) > .95 for p in pl[:3]), "looked at across the fall (which runs east), so that the slope lies along the slice"
    # the choice does not know which is the better one: the two the other way round, the same places
    s2, pl2, _ = pair(load(f("b")), A); assert np.allclose(np.array([p["at"][:2] for p in pl2[:3]]) + load(f("b"))[0]["middle"], at, atol=.01) and np.allclose(np.add(s, s2), 0, atol=1e-6)
    assert share_of(A, load(f("same"))) > 99 and share_of(A, load(f("b"))) < 90
    J = make(f("a"), f("b"), f("out"), "xx1", "second", "ground", ("a", "b"), live=f("same"), say=lambda s: None); assert sorted(os.listdir(f("out"))) == ["trial-xx1-a.bin", "trial-xx1-b.bin", "trial.json"] and len(J["places"]) >= 3 and J["hard"] is False and J["live"] is True and make(f("a"), f("b"), f("out"), "xx1", "second", "ground", ("a", "b"), live=f("b"), say=lambda s: None)["live"] is False and json.load(open(f("out") + "/trial.json"))["live"] is False
    # the same dots drawn otherwise: two walls with haze, one of which the levels clear; a lawn with a patch of it; and a thing that goes faint whole
    import tune_dots as TD
    N = 60000; wall = np.c_[g.uniform(0, 30, N), np.r_[g.normal(5, .03, N // 2), g.normal(5, .4, N // 2)], g.uniform(.3, 2.5, N)]; lawn = np.c_[g.uniform(0, 30, (N, 2)), np.r_[g.normal(0, .02, N // 2), g.normal(0, .2, N // 2)]]; post = np.c_[g.normal(24, .1, (400, 2)), g.uniform(.3, 2, 400)]; X = np.r_[wall, lawn, post] + [500, -300, 0]; u_ = np.r_[np.full(N, 2), np.ones(N), np.full(400, 2)].astype(int); lev = np.where(np.r_[np.abs(wall[:, 1] - 5) < .1, (np.abs(lawn[:, 2]) < .06) | (np.hypot(lawn[:, 0] - 8, lawn[:, 1] - 18) > 4), np.zeros(400, bool)], 2, 0)
    TD._write_dots(f("now"), X, np.full(len(X), 8), u_, np.where((lev == 0) & (np.arange(len(X)) < N), np.nan, .9), np.zeros(len(X)), np.full(len(X), 9), [{"id": "w1", "n": len(X), "built": True}]); raw = gzip.open(f("now")).read(); hl = int.from_bytes(raw[4:8], "little"); h = json.loads(raw[8:8 + hl]); h["grid"].update(i0=0, j0=0, cellM=FT); up4 = lambda b: b + b"\0" * (-len(b) % 4)  # noqa: E731
    for nm, more, tail in (("now", {}, b""), ("line", {"line": True}, up4(lev.astype(np.uint8).tobytes()))):
        hb = json.dumps({**h, **more}).encode(); open(f(nm), "wb").write(gzip.compress(up4(b"MCL1" + np.uint32(len(hb)).tobytes() + hb) + raw[8 + hl + -(8 + hl) % 4:] + tail, 1))
    log = []; J = make(f("now"), f("line"), f("out2"), "xx2", "second", "drawn", ("a", "b"), "drawn", say=log.append); at = [np.array(p["at"][:2]) + h["middle"] - [500, -300] for p in J["places"]]; assert not J["hard"] and J["shift"] == [0., 0., 0.] and len(at) == 5 and all(abs(p[1] - 5) < .1 for p in at[:3]) and all(abs(np.sin(np.radians(p["az"]))) > .95 for p in J["places"][:3]) and max(map(len, log)) < 890 and any("(price)" in v for v in log) and np.linalg.norm(at[3] - [8, 18]) < 3 and np.linalg.norm(at[-1] - 24) < .3, (at, J["places"], log)
    try:
        make(f("line"), f("now"), f("out3"), "xx3", "second", "drawn", ("a", "b"), "drawn", say=log.append); raise AssertionError("a map that says nothing of its lines was shown")
    except SystemExit as e_:
        assert "own-line" in str(e_)
    shutil.rmtree(d); say(f"eyes_pair: ok; a planted step of 6 in, a ground told twice and one 5 in too low are found; a lift of all of it is nothing to see; one world point lands within {r.max() * 100:.1f} cm of itself")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("do", choices=["make"]); p.add_argument("a"); p.add_argument("b"); p.add_argument("out")
    for k in ("id", "lot", "say"):
        p.add_argument(f"--{k}", required=True)
    p.add_argument("--of", nargs=2, required=True); p.add_argument("--by", default="ground", choices=["ground", "squares", "drawn"]); p.add_argument("--live"); v = p.parse_args(a)
    make(v.a, v.b, v.out, v.id, v.lot, v.say, v.of, v.by, v.live)


if __name__ == "__main__":
    main(sys.argv[1:])
