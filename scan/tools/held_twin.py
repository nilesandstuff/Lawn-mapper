#!/usr/bin/env python3
"""
WHERE THE HELD WALLS STAND: the lines the walks hold against the clean twin's walls (core session, 2026-12-29; docs/TWIN-TUNING.md 6.89 (9) step 1, whose rule is frozen: no number of it is a word here).

The bench's roof-edge tools hang on held walls (eaves.py walls_of): a line through ARCore's own wall planes, or through the outermost solid squares of the map that the walks saw stand. The photos of missed roof edges showed many held 1 to 4 ft before the seen wall. Here each held line is laid beside
the twin's walls that may judge a place (tune_clean.py; the 20 faces of 6.16): middle and 20 / 80% of how far out it stands, + out, and apart for lines held by planes, by squares, by both. A line is held against a face within 20 degrees and 4 ft.
NO PHOTO IS READ, so what a wall is by name is not known, and all held lines are asked: a rail, fence or hedge held by a wall is in it, and a wall held twice is in it twice (the roof-edge tools ask only feet called a building, each once). The twin only judges. Of the lidar only the ground is read, to put the walks' heights on one zero, as eaves.py does. Nothing is moved, dropped or kept for a map.

    python -I scan/tools/held_twin.py run <out.json> <made map's folder> --walk <raw> [--walk <raw> ..] --twin <clean.npz> <twin-map.json> [--stands <walk>]
    python -I scan/tools/held_twin.py --selftest [whole]      (whole: besides, on the files of eaves.py's own test, one minute more)

The log and the file: counts, feet, inches. No place, no walk's own wall, no direction on the map.
"""
import base64
import json
import math
import os
import re
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, IN = .3048, .0254
FACES, REACH = 20., 4.                               # degrees, ft: a line is held against a face within these
FAR, NEAR, LEAST, WALLS = 9., 6., 60, 6              # in: TOO FAR OUT from, NO FAULT under; ft and faces it takes to say either
MOVE, WITHIN = 1., 2.                                # the check: lines moved out so many ft must change it by that, within so many in
PLANES, ENOUGH = 6., 20                              # what follows a TOO FAR OUT: the planes stand under so many in off, on so many ft
TALL, LOW = 3., (.4, 2.2)                            # ft: a face's feet as tune_shapes.py Walls takes them; m up, where the face must have been seen
HELD = {1: "by ARCore's planes", 2: "by the map's squares", 3: "by both"}


def say(s):
    print(s, flush=True)


# ---------------------------------------------------------------- what the walks hold

def held_lines(made, raws, say=say):
    """The walls the walks hold, as edges.py `held` has them, by the same functions, but with no photo: so without their names -> eaves.walls_of's arrays by foot; None"""
    import eaves as EV
    import sky_open as SO
    J = json.load(open(os.path.join(made, "lidar-built.json"))); w, h, cm = J["w"], J["h"], J["cellM"]; g = np.frombuffer(zlib.decompress(base64.b64decode(J["ground"])), "<i2").reshape(h, w).astype(float); g[g == -32768] = np.nan; g = g / 100 + J["groundBaseM"]; K = EV.KNOBS

    def lidar(e, n):
        c, r = np.floor(e / cm).astype(int) - J["i0"], np.floor(n / cm).astype(int) - J["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    off = [SO.ground_offset(r, lidar) for r in raws]; up = {r: o[0] for r, o in zip(raws, off) if o}; own = [(r, SO.own_ground(r)) for r in raws if r in up]; own = [np.stack([a[0], a[1], a[2] + up[r]]) for r, a in own if a is not None]
    if not own:
        say("NO GROUND OF THE WALKS' OWN: nothing to stand the walls on."); return None
    ground = EV.grounds(*np.concatenate(own, 1)); S = []; n = left = 0
    for i, r in enumerate(raws):
        if r in up:
            try:
                a, b, c = EV.planes_of(r, up[r], i, K); S += a; n += b; left += c
            except ValueError as e:
                say(f"   one walk not asked for its planes: {e}")
    R, _, seen, _ = EV.rims_of(made, lambda p: (lambda v: np.where(np.isfinite(v), v, lidar(*np.asarray(p, float).T)))(ground(p)), K); F = EV.walls_of(S + R, ground, K)
    name = lambda q: ", ".join(re.sub("^raw-", "", os.path.basename(os.path.normpath(r))) for r in q) or "none"; say(f"HELD: {len(up)} of {len(raws)} walks went in: {name([r for r in raws if r in up])}; left out, without a height: {name([r for r in raws if r not in up])} (a walk that has a height and no photo on the map goes in here, and not in the roof-edge tools).")  # noqa: E731
    say(f"   {n} wall planes of ARCore's, {left} of stretches not laid; {len(R)} straight rims of the map's solid" + ("" if seen is not None else " (made without seen-tops: its squares are not asked)") + f". {len(np.unique(F['wall']))} lines, {len(F['Q'])} ft.")
    return F


def held_by(F):
    """What holds each line, all of it together: 1 planes, 2 squares, 3 both -> by foot"""
    out = np.zeros(len(F["wall"]), int)
    for w in np.unique(F["wall"]):
        k = F["wall"] == w; out[k] = np.bitwise_or.reduce(F["src"][k])
    return out


# ---------------------------------------------------------------- the twin's walls, on the map

def walls_twin(clean, on):
    """The clean twin's walls that may judge a place, foot by foot as tune_shapes.py Walls takes them (3 ft tall or more, seen low down; the lock box left out), on the map -> dict of face, Q (the wall as seen, its own relief in), n (out of it, level), t; and how long a foot of its own is on the map"""
    import tune_clean as TC
    j = json.load(open(on)); M = np.array(j["M"], float).reshape(4, 4); s = float(np.cbrt(np.linalg.det(M[:3, :3])))
    if j.get("ok") is False:
        raise SystemExit("the placing of the twin on the map says of itself that it is not to be trusted")
    assert .5 < s < 2 and M[2, 1] > .9 * s, "twin-map.json mirrors the yard, or its up is not up"
    T = TC.Clean(clean); F, C, G = T.T["f"], T.T["c"], T.T.get("g"); may = np.flatnonzero(T.may("wall", "wall_place") & (F["mark"] != TC.PHANTOM) & np.isin(F["prov"], (1, 2, 3))); st = np.searchsorted(C["face"], np.arange(len(F["nu"]) + 1)); g = np.flatnonzero((G["kind"] == TC.GROUND) & np.isin(G["prov"], (1, 2, 3))) if G is not None else np.zeros(0, int)
    ground = TC.ground_lookup(np.stack([(G["ix"][g] + .5) * TC.SQ, (G["iz"][g] + .5) * TC.SQ], 1), G["y"][g], TALL * FT) if len(g) else lambda q: np.full(len(q), np.nan); face, Q, N, A = [], [], [], []
    for f in may:
        a, b = st[f], st[f + 1]; cu, cv, q = C["cu"][a:b].astype(int), C["cv"][a:b].astype(int), C["state"][a:b]; wall = np.isin(q, (TC.FACE, TC.NOJUDGE, TC.HIDDEN)); n = M[:3, :3] @ F["normal"][f]; n = n[:2] / max(np.hypot(*n[:2]), 1e-9); t = M[:3, :3] @ F["along"][f]
        for c in np.unique(cu[wall]):
            k = wall & (cu == c); y = TC.place_of(F, f, (c + .5) * TC.SQ, (cv[k] + .5) * TC.SQ); y0 = ground(y[:1, [0, 2]])[0]; y0 = y0 if np.isfinite(y0) else y[:, 1].min() - TC.SQ / 2; up = y[:, 1] - y0
            low = (q[k] == TC.FACE) & (up > LOW[0]) & (up < LOW[1])
            if up.max() + TC.SQ / 2 < TALL * FT or not low.any():
                continue
            r = C["r"][a:b][k][low]; r = np.median(r[np.isfinite(r)]) if np.isfinite(r).any() else 0.; p = np.median(y[low], 0) + r * F["normal"][f]; face.append(f); Q.append((M[:3, :3] @ p + M[:3, 3])[:2]); N.append(n); A.append(t[:2] / max(np.hypot(*t[:2]), 1e-9))
    return dict(face=np.array(face, int), Q=np.array(Q).reshape(-1, 2), n=np.array(N).reshape(-1, 2), t=np.array(A).reshape(-1, 2)), TC.SQ * s


# ---------------------------------------------------------------- the one against the other

def beside(Q, N, T, foot, faces=FACES):
    """Each foot of held line against the twin's wall: of the wall's feet that it stands before or behind (half a foot along at most), that face within 20 degrees of the way it does, the nearest within 4 ft -> ft out of the wall (+), nan none; which face, and which foot of the twin's wall, -1 none"""
    off, who, at = np.full(len(Q), np.nan), np.full(len(Q), -1), np.full(len(Q), -1)
    for i in range(len(Q)) if len(T["face"]) else ():
        r = Q[i] - T["Q"]; o = (r * T["n"]).sum(1) / FT; k = np.flatnonzero((np.abs((r * T["t"]).sum(1)) <= .51 * foot) & (np.abs(o) <= REACH) & (T["n"] @ N[i] >= math.cos(math.radians(faces))))
        if len(k):
            j = k[np.argmin(np.abs(o[k]))]; off[i], who[i], at[i] = o[j], T["face"][j], j
    return off, who, at


def told(off, who, *_):
    v = 12 * off[np.isfinite(off)]; return dict(ft=len(v), faces=len(np.unique(who[who >= 0])), p=[float(x) for x in np.percentile(v, (20, 50, 80))] if len(v) else None)


line = lambda t: f"{t['ft']} ft, {t['faces']} faces" + (": {:+.1f} in in the middle ({:+.1f} / {:+.1f}, 20 / 80%)".format(t["p"][1], t["p"][0], t["p"][2]) if t["p"] else "")  # noqa: E731


def word_of(t, moved):
    """The rule: middle in, on so many ft and faces; VOID when lines moved out a foot do not say a foot more"""
    if t["ft"] < LEAST or t["faces"] < WALLS:
        return "NOT TOLD", f"under {LEAST} ft or {WALLS} faces"
    by = moved["p"][1] - t["p"][1] if moved["p"] else math.nan
    if not abs(by - 12 * MOVE) <= WITHIN:
        return "VOID", f"the held lines moved 1 ft out change the middle by {by:+.1f} in, and 12 within {WITHIN:.0f} were asked" if math.isfinite(by) else "the held lines moved 1 ft out meet no wall"
    m = t["p"][1]; return ("TOO FAR OUT", f"{FAR:.0f} in or more in the middle") if m >= FAR else ("NO FAULT", f"under {NEAR:.0f} in") if m < NEAR else ("BETWEEN", "")


def judged(F, T, foot, say=say):
    """-> everything the log says, as numbers"""
    import eaves as EV
    by = held_by(F); off, who, at = beside(F["Q"], F["N"], T, foot); all_ = told(off, who); out = F["Q"] + MOVE * FT * F["N"]; off2, who2, _ = beside(out, F["N"], T, foot); moved = told(off2, who2); G = {n: told(off[by == n], who[by == n]) for n in HELD}; word, why = word_of(all_, moved)
    one = EV.once(F, np.ones(len(F["Q"]), bool)) if len(F["Q"]) else np.zeros(0, bool); once = told(off[one], who[one]); back = beside(F["Q"], -F["N"], T, foot)[1]; other = int(((who < 0) & (back >= 0)).sum())
    say(f"THE TWIN'S WALLS THAT MAY JUDGE: {len(T['face'])} ft of {len(np.unique(T['face']))} faces, 3 ft tall or more (6.16 had 214 ft of 20)."); say(f"HELD LINES AGAINST THEM, within {FACES:.0f} degrees and {REACH:.0f} ft, + is out of the wall: {line(all_)}. {len(off) - all_['ft']} ft of held line have no such wall by them ({other} of those run by one and face the other way): not judged, and it says nothing of them.")
    for n, name in HELD.items():
        say(f"   lines held {name}: {line(G[n])}; of {int((by == n).sum())} ft held so.")
    v = [(int((who == f).sum()), float(np.median(12 * off[who == f]))) for f in np.unique(who[who >= 0])]; v.sort(key=lambda x: (-x[0], x[1]))
    if v:
        say("   FACE BY FACE, ft and the middle in: " + "; ".join(f"{a} ft {b:+.0f}" for a, b in v[:30]) + f". Each face once: {np.median([b for _, b in v]):+.1f} in in the middle.")
    say(f"   Beside it, in no rule: each foot of wall held once (as the roof-edge tools ask them, the longer line first): {line(once)}."); say(f"THE CHECK: the held lines moved 1 ft out: {line(moved)}" + (f", {moved['p'][1] - all_['p'][1]:+.1f} in more" if moved["p"] and all_["p"] else "") + f" (12 within {WITHIN:.0f} asked).")
    a, b = np.isfinite(off), np.isfinite(off2); j = at[a]; same = 12 * float(np.median(((out[a] - T["Q"][j]) * T["n"][j]).sum(1) / FT) - np.median(off[a])) if a.any() else None; went, came, other_ = int((a & ~b).sum()), int((b & ~a).sum()), int((a & b & (who != who2)).sum())
    if same is not None:
        say(f"   Beside it, in no rule: on the very same feet and faces the middle changes by {same:+.1f} in (12 but for the lines' own turn off the faces: a wrong sign would show here). By the move {went} ft fell out past {REACH:.0f} ft, {came} came in, {other_} met another face: the check above can fail by these alone.")
    p = G[1]; next_ = word == "TOO FAR OUT" and p["ft"] >= ENOUGH and abs(p["p"][1]) < PLANES; r = dict(all=all_, moved=moved, by={str(n): G[n] for n in G}, once=once, faces=v, twin_ft=len(T["face"]), twin_faces=len(np.unique(T["face"])), word=word, why=why, planes_first=bool(next_), same_feet=same, fell_out=went, came_in=came); say("--------------------------------------------------------------")
    say(f"WHERE THE HELD WALLS STAND (6.89 (9) step 1): {word}" + (f" ({why})" if why else "") + "." + (f" HELD IN BY {-all_['p'][1]:.0f} IN, which this rule does not ask." if word == "NO FAULT" and all_["p"][1] <= -NEAR else "") + ("" if word != "TOO FAR OUT" else f" THE PLANES STAND UNDER {PLANES:.0f} IN OFF ON {p['ft']} FT: on the bench a plane may give the place where a plane and a longer row of squares stand side by side, and this is asked again on the same faces." if next_ else f" The planes do not stand under {PLANES:.0f} in off on {ENOUGH} ft or more: nothing follows from them.") + " The map is not touched by it. IT IS OF ALL HELD LINES, whatever they are: a deck's rail, a fence or a hedge held up to 4 ft before a wall reads as that wall held out, and a wall held twice is in it twice."); return r


def run(out, made, raws, twin, stands=None, say=say):
    import eaves as EV
    t0 = time.time(); say(f"THE WALLS THE WALKS HOLD AGAINST THE CLEAN TWIN'S (docs/TWIN-TUNING.md 6.89 (9) step 1): {len(raws)} walks, no photo read; the twin only judges.")
    if stands:
        EV.STANDS.add(stands); say(f"Walk {stands} is asked where the reference has it.")
    T, foot = walls_twin(*twin); F = held_lines(made, raws, say); r = judged(F, T, foot, say) if F is not None and len(F["Q"]) else None
    if r is None:
        say("WHERE THE HELD WALLS STAND: NOT TOLD. The walks hold no wall here.")
    json.dump(dict(v=1, tool="held-twin", word=r["word"] if r else "NOT TOLD", numbers=r), open(out + ".part", "w")); os.replace(out + ".part", out); say(f"[{time.time() - t0:4.0f} s] done."); return r


# ---------------------------------------------------------------- made-up walls

def made_twin(d, walls, M):
    """A clean twin of these walls [((a (2,), b (2,)), out (2,), top m, fold less than the lock box's or not)] on the map, in a frame of its own"""
    import tune_clean as TC
    I = np.linalg.inv(M); s = np.cbrt(np.linalg.det(I[:3, :3])); F = {k: [] for k in ("centre", "along", "up", "normal", "half_l", "half_h", "nu", "nv", "fold", "judges", "mark", "prov")}; C = {k: [] for k in ("face", "cu", "cv", "state", "r", "lo", "hi")}
    for i, ((a, b), n, top, lock, may) in enumerate(walls):
        a, b, n = (np.asarray(x, float) for x in (a, b, n)); L = np.linalg.norm(b - a) * s; H = top * s; nu, nv = max(1, round(L / TC.SQ)), max(1, round(H / TC.SQ)); al = np.r_[(b - a) / np.linalg.norm(b - a), 0.] @ I[:3, :3].T / s; up = np.array([0, 0, 1.]) @ I[:3, :3].T / s; c = np.r_[(a + b) / 2, 0.] @ I[:3, :3].T + I[:3, 3] + up * nv * TC.SQ / 2
        [F[k].append(v) for k, v in dict(centre=c, along=al, up=up, normal=np.r_[n, 0.] @ I[:3, :3].T / s, half_l=nu * TC.SQ / 2, half_h=nv * TC.SQ / 2, nu=nu, nv=nv, fold=TC.LOCK if lock else TC.LOCK - 1, judges=TC.BIT["wall_place"] if may else 0, mark=TC.OK, prov=3).items()]; u, v = (x.ravel() for x in np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij")); [C[k].append(x) for k, x in dict(face=np.full(nu * nv, i), cu=u, cv=v, state=np.full(nu * nv, TC.FACE), r=np.zeros(nu * nv), lo=np.zeros(nu * nv), hi=np.zeros(nu * nv)).items()]
    F = {k: np.array(v) for k, v in F.items()}; F["judges"] = F["judges"].astype(np.uint32); os.makedirs(d, exist_ok=True); TC.write_clean(os.path.join(d, "clean.npz"), dict(f=F, c={k: np.concatenate(v) for k, v in C.items()}), dict(v=1)); json.dump(dict(M=np.asarray(M).ravel().tolist(), ok=True), open(os.path.join(d, "twin-map.json"), "w")); return os.path.join(d, "clean.npz"), os.path.join(d, "twin-map.json")


def frame(turn, size, shift):
    """A twin's frame (y up) to the map's (z up)"""
    a = math.radians(turn); c, s = math.cos(a) * size, math.sin(a) * size; return np.array([[c, 0, -s, shift[0]], [-s, 0, -c, shift[1]], [0, size, 0, .4], [0, 0, 0, 1.]])


def line_off(a, b, n, out, src, wall):
    """A held line so many in out of this wall, a sample a foot"""
    a, b, n = (np.asarray(x, float) for x in (a, b, n)); L = np.linalg.norm(b - a); t = (b - a) / L; k = int(L / FT + 1e-6); Q = a + ((np.arange(k) + .5) * FT)[:, None] * t + out * IN * n; o = np.ones(k); return dict(Q=Q, T=o[:, None] * t, N=o[:, None] * n, top=2.6 * o, low=0. * o, src=np.full(k, src), wall=np.full(k, wall), word=np.zeros(k, int))


join = lambda L: {k: np.concatenate([x[k] for x in L]) for k in L[0]}  # noqa: E731


def houses():
    """Two houses, 8 walls, one with a truly slanted side"""
    P = []
    for x, y, w, h, skew in ((0, 0, 9, 7, 0.), (20, 4, 8, 6, .5)):
        c = [np.array(q, float) for q in ((x, y), (x + w, y), (x + w + skew, y + h), (x, y + h))]
        for a, b in zip(c, c[1:] + c[:1]):
            t = (b - a) / np.linalg.norm(b - a); P.append(((a, b), np.array([t[1], -t[0]])))
    return P


def test_lines(d, say):
    P = houses()
    for m, M in enumerate((frame(0, 1., (0, 0)), frame(37, 1.04, (3., -2.)), frame(-110, .95, (-40., 12.)))):
        T, foot = walls_twin(*made_twin(f"{d}/t{m}", [(*w, 2.6, False, True) for w in P], M)); assert len(np.unique(T["face"])) == 8
        for out, src, want in ((12., 2, "TOO FAR OUT"), (7.5, 2, "BETWEEN"), (3., 1, "NO FAULT"), (-10., 3, "NO FAULT")):
            log = []; r = judged(join([line_off(*w, n, out, src, i) for i, (w, n) in enumerate(P)]), T, foot, log.append); assert r["word"] == want and abs(r["all"]["p"][1] - out) < .1 and abs(r["moved"]["p"][1] - out - 12) < .1 and r["by"][str(src)]["ft"] == r["all"]["ft"] > 150, (out, r)
    T, foot = walls_twin(*made_twin(f"{d}/t", [(*w, 2.6, False, True) for w in P], frame(20, 1., (1, 1)))); q = lambda L: judged(join(L), T, foot, lambda s: None)  # noqa: E731
    # squares a foot out and planes true, side by side: the planes may give the place. Each held twice: once each, the longer first
    two = [line_off(*w, n, 14, 2, i) for i, (w, n) in enumerate(P)] + [line_off(w[0], w[0] + .6 * (w[1] - w[0]), n, 2, 1, 8 + i) for i, (w, n) in enumerate(P[:4])]; log = []; r = judged(join(two), T, foot, log.append); assert r["word"] == "TOO FAR OUT" and r["planes_first"] and abs(r["by"]["1"]["p"][1] - 2) < .1 and abs(r["by"]["2"]["p"][1] - 14) < .1 and "THE PLANES STAND UNDER 6 IN OFF" in log[-1] and r["once"]["ft"] < r["all"]["ft"], r
    assert not q([line_off(*w, n, 14, 2, i) for i, (w, n) in enumerate(P)])["planes_first"] and not q([line_off(*w, n, 14, 1 + i % 2, i) for i, (w, n) in enumerate(P)])["planes_first"]
    # over 4 ft off, turned 25 degrees, or facing the other way: held against nothing, and told
    assert q([line_off(*w, n, 50, 2, i) for i, (w, n) in enumerate(P)])["word"] == "NOT TOLD"; a = math.radians(25); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); L = join([line_off(*w, n, 0, 2, i) for i, (w, n) in enumerate(P)]); L["N"] = L["N"] @ R.T; assert judged(L, T, foot, lambda s: None)["all"]["ft"] == 0
    # held in: no fault by the rule, and said
    for in_, say_ in ((-10., True), (-4., False)):
        log = []; r = judged(join([line_off(*w, n, in_, 2, i) for i, (w, n) in enumerate(P)]), T, foot, log.append); assert r["word"] == "NO FAULT" and ("HELD IN BY 10 IN" in log[-1]) == say_ and "HELD IN" not in log[0] and "a fence or a hedge" in log[-1] and abs(r["same_feet"] - 12) < .1, log[-1]
    L = join([line_off(*w, n, 4, 2, i) for i, (w, n) in enumerate(P)]); L["N"] = -L["N"]; log = []; r = judged(L, T, foot, log.append); assert r["word"] == "NOT TOLD" and r["all"]["ft"] == 0 and int(log[1].split("not such")[0].split("(")[-1].split()[0]) > 150, log[1]
    # too few feet, too few faces; the check: lines so far out that a foot more takes most of them past 4 ft is VOID
    assert q([line_off(*w, n, 12, 2, i) for i, (w, n) in enumerate(P[:5])])["word"] == "NOT TOLD" and q([line_off(w[0], w[0] + (w[1] - w[0]) / np.linalg.norm(w[1] - w[0]) * 2.2, n, 12, 2, i) for i, (w, n) in enumerate(P)])["word"] == "NOT TOLD"
    r = q([line_off(*w, n, 42 if i % 3 else 5, 2, i) for i, (w, n) in enumerate(P)]); assert r["word"] == "VOID" and abs(r["same_feet"] - 12) < .1 and r["fell_out"] > 60 and r["came_in"] == 0, r
    # the lock box's walls, and those not sure enough to judge, judge nothing; a placing that does not trust itself is refused
    T, foot = walls_twin(*made_twin(f"{d}/l", [(*w, 2.6 if i != 5 else .7, i == 2, i != 3) for i, w in enumerate(P)], frame(0, 1., (0, 0)))); assert sorted(set(T["face"].tolist())) == [0, 1, 4, 6, 7], set(T["face"].tolist()); c, on = made_twin(f"{d}/n", [(*w, 2.6, False, True) for w in P], frame(0, 1., (0, 0))); json.dump(dict(json.load(open(on)), ok=False), open(on, "w"))
    try:
        walls_twin(c, on); raise AssertionError("a placing that does not trust itself was read")
    except SystemExit:
        pass
    assert all(len(v) < 890 for v in log); say("  walls held 12, 7.5, 3 and -10 in out in three frames: told so to a tenth, each with its word; planes beside squares; no wall by them, too few, VOID; the lock box left out")


def test_files(d, say):
    """On the files eaves.py's own test makes (three walks, their planes, a made map): the same held lines as edges.py `held` has, and the made-up houses' true walls beside them"""
    import re
    import subprocess

    import eaves as EV

    class Made(Exception):
        pass

    def stop(*a, **k):
        raise Made
    was, subprocess.run = subprocess.run, stop
    try:
        EV.on_disk(d, dict(EV.KNOBS), lambda s: None)
    except Made:
        pass
    finally:
        subprocess.run = was
    Y = EV.yard(2); raws = sorted(os.path.join(d, x) for x in os.listdir(d) if x.startswith("raw-") or os.path.exists(os.path.join(d, x, "onref.json"))); M = np.array([[.8, 0, -.6, 3.], [-.6, 0, -.8, -2.], [0, 1., 0, .4], [0, 0, 0, 1]]); c, on = made_twin(f"{d}/twin", [((a, b), n, 2.6, False, True) for a, b, n, *_ in Y["faces"]], M); log = []; main(["run", f"{d}/held.json", f"{d}/map", *[x for r in raws for x in ("--walk", r)], "--twin", c, on], log.append); s = "\n".join(log); J = json.load(open(f"{d}/held.json")); r = J["numbers"]
    assert r["word"] == "NO FAULT" and r["all"]["ft"] > 60 and abs(r["all"]["p"][1]) < 6 and r["by"]["1"]["ft"] + r["by"]["3"]["ft"] > 10 and not re.search(r"\d\.\d{4}|key-|raw-|nan", s), s; import edges as ED; F = held_lines(f"{d}/map", raws, lambda s: None); G = ED.held(f"{d}/map", [(r_, r_) for r_ in raws], dict(EV.KNOBS, jobs=2), lambda s: None, time.time())[2]  # noqa: E702
    assert all(np.array_equal(F[k], G[k]) for k in ("Q", "T", "N", "top", "low", "src", "wall")), "not the walls that edges.py holds"; say(f"  on files, no photo read: the very lines edges.py holds, {len(F['Q'])} ft; {line(r['all'])}")


def selftest(what="", say=print):
    import tempfile
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="held-twin-") as d:
        test_lines(d, say)
        if what == "whole":
            os.makedirs(f"{d}/files"); test_files(f"{d}/files", say)
    say(f"held_twin: ok ({time.time() - t0:.0f} s)")


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        return selftest(*a[1:], say=say)
    p = argparse.ArgumentParser(prog="held_twin.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", action="append", required=True); p.add_argument("--twin", nargs=2, required=True); p.add_argument("--stands"); o = p.parse_args(a)
    import eave_show
    eave_show.quietly(lambda: run(o.out, o.made, o.walk, o.twin, o.stands, say), say)      # (a failure says its class and its lines)


if __name__ == "__main__":
    main(sys.argv[1:])
