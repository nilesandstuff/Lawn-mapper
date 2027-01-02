#!/usr/bin/env python3
"""
WALLS DRAWN AS FACES, STEP 1: THE FACES STEP 0 KEPT, HELD ONCE TO THE CLEAN TWIN (core session, 2027-01-02; the rule, its bars and its table, fixed before: docs/TWIN-TUNING.md 6.127 (4); how each bar is counted: 6.127 (8)). Bench only, the second lot only: a print, no map and no page changes by it.

    python -I scan/tools/wall_faces_judge.py read <clean.npz> <twin-map.json> <air-locked.npz> <air-second.npz> <folder of wall-faces-<run>.tar: best.json, faces/> <private.json> <name>=<mapcloud.bin> ..
    python -I scan/tools/wall_faces_judge.py --selftest                     a made-up twin and faces of known answer, one for each line of the table: wall_faces_judge_yard.py

Nothing is found anew: the faces are the kept ones, laid on their own file by wall-faces.js lay() (wall-faces-lay.mjs). The six, the five and the third map are the ones best.json and told.json name; the third is in no rule.
EVERY BAR IS COUNTED AS THE BENCH COUNTED IT that passed the made-up yards of (5), AND AS THE WORDS OF (4) SAY. Where the two differ both are printed and a bar holds only if it holds by both; THE WORD is by that, and the word by either count alone is told beside it.
A place is laid in the twin with the heights taken off along the map's own upright (6.126, tune_dots.py). No lidar is read. NOTHING IS DROPPED: what the twin cannot judge is counted as that and its places are kept for the owner's eyes, in the private file; the log holds counts, feet, inches and shares. The walk kept unread is refused by name.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import wall_looks as WL  # noqa: E402

FT, IN = .3048, .0254
BARS = dict(reach=.40, walls=6, at50=4.5, at80=10., over=.15, nowall=.10, judged=.50, joints=.10, today=1.3, sure=1.1, faint=1.2)      # 6.127 (4): none of them is a word of a run
TWELVE, STEP, STRETCH = 12., 6., 10      # in; in; ft
MOST, PAST, LIKE = 36., 6., .94          # in off a wall; in past its end; the cosine of 20 degrees: the bench's own (lib.mjs of())
BY, BY_PAST = 42., 24.                   # the bench's "by a wall, turned or past its end"
TALL = (1, 8)                            # ft up: the squares the eye is asked of, as the bench took them
STAND, UP, MISS = .457, (2.5, 3.5, 4.5, 5.5), .1      # what stands within 18 in of the plate, asked at these feet over the ground; so many of a ball's boxes may be ones nobody can tell (tune_dots.py READERS)
SIDE = (3., 4., 5.)                      # ft off to a side: open ground or seen air at two of the three is no building's inside
TIMES = 400
F = ("F1", "F2", "F3", "F4", "F5", "F6")
SAID = {True: "HOLDS", False: "FAILS", None: "NOT TOLD"}
WALL, PLANT, BUILT, THING, AIR, TURNED, UNSURE, CLOSED, CANNOT = range(9)
SORT = {PLANT: "a plant (a trunk or a crown of the twin's)", BUILT: "a wall of the twin's with no building's inside behind it (a fence, a rail, a free wall)", THING: "a thing that stands with open air on both sides, or open before it and the twin's own wall behind it (no name for it: hedge, shrub, fence, vehicle)", AIR: "air, seen empty",
        TURNED: "by a wall, turned or past its end, where the twin cannot say what stands", UNSURE: "on a wall of the twin's whose place may not judge", CLOSED: "in the lock box, or rubbed out", CANNOT: "where the twin cannot say"}
TABLE = {"FLAT": ("THE WALLS ARE NOT FLAT ENOUGH", "stop. No finder can mend it; only better depth or truer walks can"), "CHANCE": ("THE FILE CANNOT TELL A WALL FROM CHANCE", "stop"), "F4": ("NOT TOLD", "no page; the faces the twin could not judge are shown to the owner on the walks' photos"),
         "TURNS": ("TURNS ON THE WALKS", "no page; asked again with the next new walk"), "F3": ("IT WALLS WHAT IS NO WALL", "stop"), "F25": ("DRAWN IN THE WRONG PLACE", "stop"), "F16": ("RIGHT, AND NOT WORTH A PAGE", "a row in docs/SMALL-GAINS.md"), "ALL": ("A TRIAL PAGE", "6.127 (6)")}


say = WL.say


def by(v, bar, up=False, d=2):
    """A number with as many figures as it takes to stand on its own side of its bar"""
    if v is None:
        return "none"
    while d < 6 and (round(v, d) >= bar if up else round(v, d) <= bar) != (v >= bar if up else v <= bar):
        d += 1
    return f"{v:.{d}f}"


def pct(v, bar=None, up=False):
    return "none" if v is None else by(100 * v, 100 * bar, up, 0) if bar is not None else f"{100 * v:.0f}"


def word_of(A, B, six, five):
    """The first line of 6.127 (4)'s table that fits. A: best.json; B: told.json; six, five: {bar: True, False or None} -> its key"""
    if not (A["six"]["holds"] and A["five"]["holds"]):
        return "FLAT"
    if any(m["level"] is None for m in B["maps"].values()):
        return "CHANCE"
    ok = [{b: v[b] is True for b in F} for v in (six, five)]
    if not (ok[0]["F4"] and ok[1]["F4"]):
        return "F4"
    if ok[0] != ok[1]:
        return "TURNS"
    ok = ok[0]; return "F3" if not ok["F3"] else "F25" if not (ok["F2"] and ok["F5"]) else "F16" if not (ok["F1"] and ok["F6"]) else "ALL"


# ---------------------------------------------------------------- the eye, scan bench's own (faces2/fin/eye.mjs), line for line

def eye(R, away):
    """Of all the light that comes from within 36 in of the wall, the share from within 6 in, each square foot looked at square on from `away` ft, its dots laid one over another from the nearest in. R: square, in off (+ out), side px, strength, is a plate"""
    if not len(R):
        return 0.
    px = 900.7 / away; R = R[np.lexsort((-R[:, 1], R[:, 0]))]; size = np.minimum(28, np.maximum(2, np.floor(8 * R[:, 2] / (away * .3048) + .5))); c = np.where(R[:, 4] > 0, 2 / 3, np.minimum(1, (size / px) ** 2)); on = all_ = 0.; was, left = None, 1.
    for s, d, k, a in zip(R[:, 0].tolist(), R[:, 1].tolist(), R[:, 3].tolist(), c.tolist()):
        if s != was:
            was, left = s, 1.
        e = left * a * k; all_ += e; on += e if abs(d) <= 6 else 0.; left *= 1 - a
    if not np.isfinite(all_):
        raise SystemExit("THE EYE: a dot without a size or a strength; no share can be told and nothing is")
    return on / max(1e-9, all_)


# ---------------------------------------------------------------- the twin: its feet of wall, what lies behind them, and what stands elsewhere

class Twin:
    """The clean twin's walls by feet, all of them (to place the faces), and which of them may judge (wall_looks.py Feet: the 214 ft)"""

    def __init__(s, clean, tie, airs, say=say):
        import tune_clean as TC
        import tune_dots as TD
        import tune_evidence as TE
        s.W = W = WL.Feet(clean, tie); s.A = TD.airs(airs, say); s.scale = float(np.cbrt(np.linalg.det(W.M[:3, :3]))); T = W.T; f, C, G = T.T["f"], T.T["c"], T.T.get("g"); SQ = TC.SQ; s.flat = np.linalg.inv(W.M[:2][:, [0, 2]])
        g = np.flatnonzero((G["kind"] == TC.GROUND) & np.isin(G["prov"], (1, 2, 3))) if G is not None else np.zeros(0, int); s.lawn = np.unique(G["ix"][g].astype(np.int64) * 1000003 + G["iz"][g]) if len(g) else np.zeros(0, np.int64)
        ground = TC.ground_lookup(np.stack([(G["ix"][g] + .5) * SQ, (G["iz"][g] + .5) * SQ], 1), G["y"][g], 3 * FT) if len(g) else lambda q: np.full(len(q), np.nan); R = {k: [] for k in ("f", "cu", "y", "judged", "lock", "p4", "t", "n", "lean")}
        for i in np.flatnonzero((f["mark"] != TC.PHANTOM) & np.isin(f["prov"], (1, 2, 3)) & (np.abs(f["normal"][:, 1]) < .5)):
            a = slice(T._cells[i], T._cells[i + 1]); k = np.isin(C["state"][a], (TC.FACE, TC.NOJUDGE, TC.HIDDEN)); cu = np.unique(C["cu"][a][k]).astype(int)
            if not len(cu):
                continue
            piece = W.piece.get(i, np.full(f["nu"][i], -1)); n = W.M[:3, :3] @ f["normal"][i]; n = n[:2] / np.hypot(*n[:2]); t = np.array([-n[1], n[0]])
            for c in cu:
                y = W.foot_y[i][c] if piece[c] >= 0 else np.nan
                if not np.isfinite(y):
                    at = TC.place_of(f, i, (c + .5) * SQ, (C["cv"][a][k & (C["cu"][a] == c)] + .5) * SQ); y = ground(at[:1, [0, 2]])[0]; y = y if np.isfinite(y) else at[:, 1].min() - SQ / 2
                p = [W.M @ np.r_[TC.place_of(f, i, (c + .5) * SQ, f["half_h"][i] + (y + h * FT / s.scale - f["centre"][i][1]) / f["up"][i][1]), 1.] for h in (1, 4, 7)]
                [R[q].append(v) for q, v in dict(f=i, cu=c, y=y, judged=piece[c] >= 0, lock=T.closed and f["fold"][i] == TC.LOCK, p4=p[1][:2], t=t, n=n, lean=float((p[2] - p[0])[:2] @ n) / (6 * FT)).items()]
        if not any(R["judged"]):
            raise SystemExit("the twin holds no foot of wall that may judge: NOTHING IS READ")
        s.R = {k: np.array(v) for k, v in R.items()}; s.ft = int(s.R["judged"].sum()); assert s.ft == int(W.size.sum()), "another count of the twin's feet than print A's"
        s._behind(TE.footprint, TE.things_of(clean), ground)

    def open(s, X, y):
        """Places beside a foot whose ground lies at y (twin): 2 its ground was seen there, 1 the air at a body's height was seen empty, 0 neither"""
        import tune_dots as TD
        from tune_clean import SQ
        key = np.floor(X[:, 0] / SQ).astype(np.int64) * 1000003 + np.floor(X[:, 2] / SQ).astype(np.int64); up = np.array([h * FT / s.scale for h in UP]); P = np.repeat(X, len(up), 0); P[:, 1] = np.repeat(y, len(up)) + np.tile(up, len(X)); air = (TD.stand(P, s.A, .1).reshape(len(X), -1) == 2).sum(1) >= 3; return np.where(np.isin(key, s.lawn), 2, air.astype(int))

    def _behind(s, footprint, T, ground):
        """IS THERE A BUILDING'S INSIDE BEHIND THE WALL? The side a face looks out to is open: it was seen from there. Behind it, 3, 4 and 5 ft in: ground seen at two of the three, or seen air where the twin's walls do not close round it, is no inside. A whole face has one word, by half its feet"""
        R, f = s.R, s.W.T.T["f"]; back = -f["normal"][R["f"]].astype(float); back[:, 1] = 0; back /= np.linalg.norm(back, axis=1)[:, None]; at = s.twin_of(R["p4"][:, 0], R["p4"][:, 1], R["y"]); P = np.concatenate([at + back * d * FT / s.scale for d in SIDE]); o = s.open(P, np.tile(R["y"], len(SIDE))).reshape(len(SIDE), -1)
        ins = footprint(T["face"], T["cu"], T["cv"], T["of"], ground, P[:, [0, 2]])[0].reshape(len(SIDE), -1).sum(0) >= 2; seen = ((o == 2).sum(0) >= 2) | (((o > 0).sum(0) >= 2) & ~ins); none = {i: seen[R["f"] == i].mean() >= .5 for i in np.unique(R["f"])}; R["none"] = np.array([none[i] for i in R["f"]]) & ~R["lock"]; R["inside"] = ins & ~R["none"]

    def twin_of(s, e, n, y):
        """Places of the map at the twin's own height y"""
        M = s.W.M; e, n, y = (np.asarray(v, float) for v in (e, n, y)); X = np.c_[e - M[0, 1] * y - M[0, 3], n - M[1, 1] * y - M[1, 3]] @ s.flat.T; return np.c_[X[:, 0], y, X[:, 1]]

    def off(s, f, cu, e, n, h):
        """How far places of the map, h (m) over the ground, stand off the twin's own face there, in (+ out), nothing within the wall's relief an error; nan where the twin has no face at that height"""
        from tune_clean import FACE, SQ, on_face
        T, W = s.W.T, s.W; F_, C = T.T["f"], T.T["c"]; out = np.full(len(f), np.nan); h = np.broadcast_to(np.asarray(h, float), len(f))
        for i in np.unique(f):
            k = np.flatnonzero(f == i); y = W.foot_y[i][cu[k]] + h[k] / s.scale; _, v, w = on_face(F_, i, s.twin_of(np.asarray(e)[k], np.asarray(n)[k], y)); b = np.floor(v / SQ).astype(int); ok = (b >= 0) & (b < F_["nv"][i]); c = T._cells[i] + cu[k] * F_["nv"][i] + np.clip(b, 0, F_["nv"][i] - 1); ok &= C["state"][c] == FACE; out[k] = np.where(ok, (w - np.clip(w, C["lo"][c], C["hi"][c])) / IN * s.scale, np.nan)
        return out

    def near(s, e, n, t):
        """Where each foot of plate stands: on a foot of the twin's walls (-1 none; the bench's reach: 36 in off, 6 past an end, 20 degrees turned), and whether it lies by a judged one, turned or past its end. TWO ANSWERS: by the words of (4) ("feet up to 36 in off count here") the nearest wall that MAY JUDGE, where one is in reach; as the bench had it, the nearest of all.
        A sheet of the twin's that may not judge (glass, a door, a double) so takes no foot from the wall before it by the words"""
        R = s.R; x = np.c_[e, n]; who, any_, close = np.full(len(x), -1), np.full(len(x), -1), np.zeros(len(x), bool); half = 6 * s.scale
        for i in range(len(x)):
            v = (x[i] - R["p4"]) / IN; al, d = np.abs((v * R["t"]).sum(1)), np.abs((v * R["n"]).sum(1)); k = np.flatnonzero((al <= half + PAST) & (d <= MOST) & (np.abs(R["t"] @ t[i]) >= LIKE)); close[i] = bool((R["judged"] & (al < half + BY_PAST) & (d < BY)).any())
            if len(k):      # (of each face the foot nearest along it; of the faces the one least far off)
                k = k[np.lexsort((al[k], R["f"][k]))]; k = k[np.r_[True, R["f"][k][1:] != R["f"][k][:-1]]]; any_[i] = k[np.argmin(d[k])]; k = k[R["judged"][k]] if R["judged"][k].any() else k; who[i] = k[np.argmin(d[k])]
        return who, any_, close

    def backed(s, x, d):
        """Does a wall of the twin's that may judge stand behind these places of the map (x), looking out at them? Along d (level) from 36 in on (nearer, and the place is by the wall) to 5 ft, as far as the sides are asked"""
        R = s.R; k = R["judged"]; N, T, Q = R["n"][k], R["t"][k], R["p4"][k]; d = d / np.linalg.norm(d, axis=1)[:, None]; to = -(d @ N.T); go = ((x[:, None] - Q[None]) * N[None]).sum(2) / np.maximum(to, 1e-9); al = ((x[:, None] + d[:, None] * go[..., None] - Q[None]) * T[None]).sum(2); return ((to > 1e-6) & (go > MOST * IN) & (go <= SIDE[-1] * FT) & (np.abs(al) <= 6 * IN * s.scale)).any(1)

    def what(s, X, y, t, x):
        """What stands at feet of plate that lie on no wall of the twin's. X: in the twin, y its ground there, t (twin, level) along the plate; x: the same places on the map"""
        import tune_dots as TD
        m = len(X); out = np.full(m, CANNOT)
        if not m:
            return out
        T = s.W.T; up = np.array([h * FT / s.scale for h in UP]); P = np.repeat(X, len(up), 0); P[:, 1] = np.repeat(y, len(up)) + np.tile(up, m); q = TD.stand(P, s.A, STAND / s.scale, MISS).reshape(m, -1); stands = (q == 1).sum(1) >= 2; out[((q == 2).sum(1) >= 3) & ~stands] = AIR
        n = np.c_[-t[:, 2], 0 * t[:, 0], t[:, 0]]; side = []
        for g in (1, -1):
            o = s.open(np.concatenate([X + g * n * d * FT / s.scale for d in SIDE]), np.tile(y, len(SIDE))).reshape(len(SIDE), -1); side.append((o > 0).sum(0) >= 2)
        back = [s.backed(x, -g * (n @ s.W.M[:3, :3].T)[:, :2]) for g in (1, -1)]; out[stands & (side[0] & (side[1] | back[0]) | side[1] & back[1])] = THING; plant = np.zeros(m, bool)
        if len(T.T.get("t", {}).get("r", ())) and len(T.T.get("k", {}).get("rin", ())):
            plant |= (T.crown_at(P)["say"].reshape(m, -1) == 1).sum(1) >= 2
        if len(T.T.get("t", {}).get("r", ())):
            K = T.T["t"]; h = np.clip(y[:, None] + 4 * FT / s.scale - K["foot"][:, 1], 0, K["h1"]); ax = K["foot"][None, :, [0, 2]] + (K["dir"][:, [0, 2]] / K["dir"][:, 1:2])[None] * h[..., None]; plant |= (np.linalg.norm(X[:, None, [0, 2]] - ax, axis=2) < K["r"] + STAND / s.scale).any(1)
        out[stands & plant] = PLANT; P = X.copy(); P[:, 1] = y + 4 * FT / s.scale; out[TD.closed(P) | T.silent(P)] = CLOSED; return out


# ---------------------------------------------------------------- one map's faces

def laid(kept, cloud):
    """The kept faces on their own file, by the page's own lines (wall-faces-lay.mjs)"""
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "wall-faces-lay.mjs"), kept, cloud, f"{d}/o"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if r.returncode:
            raise SystemExit(f"the faces could not be laid on their file: {(r.stdout.strip().splitlines() or ['the tool died'])[-1][:300]}. NOTHING IS READ")
        K = json.load(open(f"{d}/o.json")); b = np.fromfile(f"{d}/o.bin", np.uint8); n = K["n"]; assert len(b) == 3 * n; K["on"], K["to"] = b[:n], b[n:].view("<i2"); return K


def lines(fs):
    """The faces in lines: one goes on in the next where their ends meet as joints() has it (wall-faces.js: 30 in along, 36 aside, 20 degrees), however much they step; each end goes on once, the nearest first -> [[(face, laid the other way about)]]"""
    E = []
    for i, f in enumerate(fs):
        for j, g in enumerate(fs[:i]):
            t, v = (np.array(z["t"], float) for z in (f, g)); c = t @ v
            for e in "ab":
                for h in "ab":
                    x = np.array(g["p"]) + v * g[h] - np.array(f["p"]) - t * f[e]; al, d = abs(x @ t), abs(x[0] * t[1] - x[1] * t[0])
                    if abs(c) >= LIKE and al <= 30 and d <= MOST and (e == h) == (c < 0):
                        E.append((float(np.hypot(al, d)), (i, e), (j, h)))
    to, out, done = {}, [], set()
    for _, a, b in sorted(E):
        if a not in to and b not in to:
            to[a], to[b] = b, a
    for i in sorted(range(len(fs)), key=lambda i: (i, "a") in to and (i, "b") in to):      # (an open end first; what is left goes round)
        at, line = (i, "b" if (i, "a") in to and (i, "b") not in to else "a"), []
        while at and at[0] not in done:
            done.add(at[0]); line.append((at[0], at[1] == "b")); at = to.get((at[0], "ab"[at[1] == "a"]))
        if line:
            out.append(line)
    return out


def count(name, K, D, s, say=say):
    """Every number of one map's faces against the twin, by the bench's count and by the words'"""
    import tune_dots as TD
    from scipy.spatial import cKDTree
    W, R, mid = s.W, s.R, np.asarray(D["mid"], float); TD.mend_seen(name, W.T, W.M, D, say); at = TD.held(W.T, W.M, D)["at"]; fs = K["faces"]; r = {}
    if fs and sum("1" in f["full"] for f in fs) < len(fs) / 2:
        raise SystemExit(f"{name}: most of the kept faces have no dots on them in this file: they are another map's. NOTHING IS READ")
    c = [(i, j, f["from"] + (j + .5) * 12) for i, f in enumerate(fs) for j, v in enumerate(f["plate"]) if v == "1"]; who, foot = (np.array([v[q] for v in c], int) for q in (0, 1)); u = np.array([v[2] for v in c], float); p, t = (np.array([fs[i][q] for i in who], float).reshape(-1, 2) for q in ("p", "t")); P = (p + t * u[:, None]) * IN + mid; m = len(P)
    on, any_, close = s.near(P[:, 0], P[:, 1], t); g = np.flatnonzero(np.isin(D["used"], (1, 2, 3)) & (D["over"] < 255)); floor = np.zeros(m)
    if m:      # (the file's own ground there: what its dots say they stand over)
        i = cKDTree(D["P"][g, :2]).query(P, k=min(25, len(g)))[1].reshape(m, -1); floor = np.median(D["P"][g, 2][i] - D["over"][g][i] * .1, 1)
    X = TD.laid(dict(P=np.c_[P, floor]), W.M, at); q = TD.laid(dict(P=np.c_[P + t * FT, floor]), W.M, at) - X; q[:, 1] = 0; q /= np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; k = np.flatnonzero(on < 0); none = np.full(m, CANNOT); none[k] = s.what(X[k], X[k, 1], q[k], P[k, :2]); C = W.T.T["c"]; V = {}

    def place(on):
        """Each foot's sort, how far off its wall it stands, and F1 and F2 of it, each foot of plate on the wall `on`"""
        kind = none.copy(); k = np.flatnonzero(on >= 0); w = on[k]; kind[k] = np.where(R["lock"][w], CLOSED, np.where(R["none"][w], BUILT, np.where(R["judged"][w], WALL, UNSURE))); kind[(kind == CANNOT) & close] = TURNED
        k = np.flatnonzero(kind == WALL); w = on[k]; d = np.full(m, np.nan); d[k] = s.off(R["f"][w], R["cu"][w], P[k, 0], P[k, 1], 4 * FT); best = {}
        for i in k[np.isnan(d[k])]:      # (no face of the twin's at 4 ft just there: the nearest height of that foot that has one)
            d[i] = next(v for h in np.argsort(np.abs(np.arange(.5, 40) - 4)) + .5 for v in s.off(R["f"][on[i:i + 1]], R["cu"][on[i:i + 1]], P[i:i + 1, 0], P[i:i + 1, 1], h * FT) if np.isfinite(v))
        for i in k:
            if abs(d[i]) < abs(d[best.get(on[i], i)]) or on[i] not in best:
                best[on[i]] = i
        o = np.array(list(best.values()), int); off = np.abs(d[o]); n = np.bincount(kind, minlength=9); return kind, d, o, dict(reach=len(off) / s.ft, ft=len(off), walls=len(np.unique(R["f"][on[o]])), off=np.percentile(off, (50, 80, 95)).tolist() if len(off) else None, over=float((off > TWELVE).mean()) if len(off) else None, sorts=n.tolist(), false=int(n[PLANT] + n[BUILT] + n[THING] + n[AIR]))
    old, *_, V["bench"] = place(any_); kind, d, o, V["words"] = place(on); off = np.abs(d[o]); face = R["f"][on[o]]; walls = np.unique(face); k = np.flatnonzero(kind == WALL); r.update(level=K["level"], faces=len(fs), drawn=m, other=int((any_ != on).sum()), ways=V, **V["words"])
    a = np.abs(d[k]); r["every"] = [len(a)] + (np.percentile(a, (50, 80, 95)).tolist() if len(a) else [])
    if len(off):
        z = np.random.default_rng(6127); each = [off[face == i] for i in walls]; L = [np.concatenate([each[i] for i in z.integers(0, len(each), len(each))]) for _ in range(TIMES)]; r["bad"] = np.percentile([np.percentile(v, 80) for v in L], (10, 50, 90)).tolist(); r["over6"] = float((off > 6).mean())
    n, e = V["words"]["sorts"], V["bench"]["sorts"]; seen = n[WALL] + r["false"]; told_ = m - e[CANNOT] - e[CLOSED]; r.update(seen=int(seen), share=dict(words=r["false"] / seen if seen else None, bench=(V["bench"]["false"] + e[TURNED]) / told_ if told_ else None), harsh=(V["bench"]["false"] + e[TURNED] + e[CANNOT]) / (m - e[CLOSED]) if m > e[CLOSED] else None, judged=float(seen / m) if m else None)
    bad = np.isin(kind, (PLANT, BUILT, THING, AIR, TURNED)) | np.isin(old, (PLANT, BUILT, THING, AIR, TURNED)); stop = (kind == WALL) & ~bad; kind_ = np.where(np.isin(kind, (WALL, UNSURE)), old, kind); r["stretches"] = []; r["where"] = []; xy = lambda j: [round(float(v), 2) for v in P[j]]  # noqa: E731
    for line in lines(fs):      # A FALSE STRETCH, by its length on the ground from its first false foot to its last: over feet not drawn and not judged, and on over the next face of the same line; a foot that stands on a wall ends it
        run = []
        for j in [*(j for i, turned in line for j in np.flatnonzero(who == i)[::-1 if turned else 1]), -1]:
            if j >= 0 and not stop[j]:
                run += [j] if bad[j] else []; continue
            long = 1 + sum(float(np.hypot(*(P[b] - P[a]))) / FT for a, b in zip(run, run[1:])) if run else 0
            if round(long, 1) > STRETCH:
                v = int(np.argmax(np.bincount(kind_[run], minlength=9))); r["stretches"].append((round(long, 1), len(run), v)); r["where"].append(dict(what="false", faces=sorted({int(who[q]) for q in run}), long=round(long, 1), ft=len(run), sort=SORT[v], **{"from": xy(run[0]), "to": xy(run[-1])}))
            run = []
    for i in range(len(fs)):
        j = np.flatnonzero((who == i) & (kind > AIR))
        if len(j):
            r["where"].append(dict(what="not judged", face=i, ft=len(j), of=int((who == i).sum()), sort=SORT[int(np.argmax(np.bincount(kind[j], minlength=9)))], **{"from": xy(j[0]), "to": xy(j[-1])}))
    st = sum(f["step"] > STEP for f in fs); r.update(stepped=st, steps=st / 2, joints=int(K["joints"])); al = np.array([bool(fs[i]["alone"]) for i in who], bool); r["alone"] = [int((al & (kind == WALL)).sum()), int((al & bad).sum()), int((al & ~bad & (kind != WALL)).sum())]
    r["each"] = []
    for i in walls:      # each wall found: feet of it, how far off in the middle, and the turn and the lean of the face that holds the most of it against the wall's own
        j = o[face == i]; v = on[j[0]]; h = np.bincount(who[j]).argmax(); ft = fs[h]; c = float(np.dot(ft["t"], R["t"][v])); z = float(np.cross(np.r_[R["t"][v], 0], np.r_[ft["t"], 0])[2]); ln = ft["lean"] * float(np.dot((ft["t"][1], -ft["t"][0]), R["n"][v])) - R["lean"][v]; r["each"].append((len(j), int((R["judged"] & (R["f"] == i)).sum()), float(np.median(d[j])), float(np.degrees(np.arctan2(z * np.sign(c), abs(c)))), 96 * ln))
    r["eye"] = {way: eyes(K, D, s, way == "words") for way in ("bench", "words")}; return r


def eyes(K, D, s, lean):
    """F6's four drawings of each judged square foot of wall, 1 to 8 ft up, from 25 ft and 60: today, only confirmed dots, unconfirmed ones faint and no face, faces. lean: the plates with their lean, as they are drawn; without, as the bench had them -> [where a face stands, at 25 and 60], and the whole walls"""
    W, R, mid = s.W, s.R, np.asarray(D["mid"], float); ok = R["judged"] & ~R["none"]; G = {i: np.zeros(W.T.T["f"]["nu"][i], bool) for i in np.unique(R["f"])}
    for i, c in zip(R["f"][ok], R["cu"][ok]):
        G[i][c] = True
    h = D["over"].astype(float) * .1; k = np.flatnonzero((D["kind"] == 8) & (D["used"] != 4) & (h / FT >= TALL[0]) & (h / FT < TALL[1])); e, n, h = D["P"][k, 0], D["P"][k, 1], h[k]; piece, _, u = W.before(e, n, h); i = np.flatnonzero(piece >= 0); k, e, n, h = k[i], e[i], n[i], h[i]; f = W.turn[piece[i]]; cu = np.floor(u[i] / W.SQ).astype(int); i = np.array([G[a][b] for a, b in zip(f, cu)], bool); k, e, n, h, f, cu = (v[i] for v in (k, e, n, h, f, cu))
    d = s.off(f, cu, e, n, h); i = np.abs(d) < MOST; k, e, n, h, f, cu, d = (v[i] for v in (k, e, n, h, f, cu, d)); sq = f * 1e6 + cu * 20. + np.floor(h / FT); sh = D["share"][k]; weak, once = sh < .5, np.isnan(sh); o = np.ones(len(k)); rel, kk = np.where(weak, 1, np.where(once, 1.9, 3)), np.where(weak, .28, np.where(once, .62, 1.)); on, to = K["on"][k], K["to"][k]
    now = np.c_[sq, d, rel, kk, 0 * o]; sure = np.c_[sq, d, 3 * o, o, 0 * o][~weak & ~once]; faint = now.copy(); faint[on == 2, 2:4] = 1, .28; face = faint.copy(); lost = 0; j = np.flatnonzero(on == 1); fs = K["faces"]; plates = []
    if len(j):
        p, t = (np.array([fs[q][a] for q in to[j]], float) for a in ("p", "t")); ln = np.array([fs[q]["lean"] for q in to[j]]) * lean; x = (np.c_[e, n][j] - mid) / IN; al = ((x - p) * t).sum(1); q = p + t * al[:, None] + np.c_[t[:, 1], -t[:, 0]] * (ln * (h[j] / IN - 48))[:, None]; q = q * IN + mid; v = s.off(f[j], cu[j], q[:, 0], q[:, 1], h[j]); face[j, 1] = v; face[j, 2:4] = 3, 1; gone = np.zeros(len(face), bool); gone[j] = ~(np.abs(v) <= MOST); lost = int(gone.sum()); face = face[~gone]      # (a dot laid where the twin has no face at that height, a window say, has no distance: in no share, as such dots are in none of the other three. Until wj1 it made the whole share nan)
    for v in np.flatnonzero(ok):      # the plates before each judged foot of wall, square on
        i, c, N, T = R["f"][v], R["cu"][v], R["n"][v], R["t"][v]
        for g in fs:
            tt, pp = np.array(g["t"], float), np.array(g["p"], float); nn = np.array([-tt[1], tt[0]]); den = N @ nn
            if abs(den) < .5:
                continue
            for z in range(*TALL):
                x = ((R["p4"][v] + N * R["lean"][v] * (z + .5 - 4) * FT) - mid) / IN; a = ((pp - nn * (g["lean"] * lean * ((z + .5) * 12 - 48)) - x) @ nn) / den
                if abs(a) > MOST + 12:
                    continue
                q = x + N * a; al = (q - pp) @ tt
                if al < g["a"] or al > g["b"] or g["full"][min(g["nt"] - 1, int((al - g["a"]) // 12)) * 12 + z] != "1":
                    continue
                q = q * IN + mid; plates.append((i, c, q[0], q[1], z))
    if plates:
        P = np.array(plates); i, c = P[:, 0].astype(int), P[:, 1].astype(int); v = s.off(i, c, P[:, 2], P[:, 3], (P[:, 4] + .5) * FT); q = np.abs(v) <= MOST; face = np.r_[face, np.c_[i * 1e6 + c * 20. + P[:, 4], v, 3 + 0 * v, 1 + 0 * v, 1 + 0 * v][q]]
    onf = np.unique(face[face[:, 4] > 0, 0]); return dict(squares=len(onf), lost=lost, here=[[eye(v[np.isin(v[:, 0], onf)], a) for v in (now, sure, faint, face)] for a in (25, 60)], whole=[[eye(v, a) for v in (now, sure, faint, face)] for a in (25, 60)])


def holds(r):
    """Each bar by the bench's count, by the words', and by both: True, False, or None where there is nothing to tell it by"""
    B, out = BARS, {}
    for way in ("bench", "words"):
        E, p = r["eye"][way], r["ways"][way]; e = E["here"][0]; v = dict(F1=p["reach"] >= B["reach"] and p["walls"] >= B["walls"] if r["drawn"] else None, F2=p["off"][0] <= B["at50"] and p["off"][1] <= B["at80"] and p["over"] <= B["over"] if p["off"] else None, F3=r["share"][way] <= B["nowall"] if r["share"][way] is not None else None, F4=r["judged"] >= B["judged"] if r["drawn"] else None)
        v["F5"] = (r["steps"] <= B["joints"] * max(10, p["walls"]) if way == "bench" else r["joints"] <= B["joints"] * p["walls"]) if p["walls"] else None; v["F6"] = e[3] >= B["today"] * e[0] and e[3] >= B["sure"] * e[1] and e[3] >= B["faint"] * e[2] if E["squares"] else None; out[way] = v
    out["both"] = {b: None if None in (x := out["bench"][b], y := out["words"][b]) else x and y for b in F}; return out


def told(name, r, h, ft, say=say, rule=True):
    """One map's print"""
    B, H = BARS, h["both"]; n = r["sorts"]; w = lambda b: f"{SAID[H[b]]}" + ("" if h["bench"][b] == h["words"][b] else f" (by the bench's count alone {SAID[h['bench'][b]]}, by the words of (4) {SAID[h['words'][b]]})")  # noqa: E731
    say(f"  {name}: {r['drawn']} ft of plate on {r['faces']} faces, at the level {r['level'] if r['level'] is not None else 'NONE'}" + ("" if rule else "; IN NO RULE") + f". Of it {n[WALL]} ft on walls the twin can judge, {r['false']} where it sees no wall, {r['drawn'] - r['seen']} not judged.")
    if r["drawn"]:      # (the numbers are by the words of (4); the bench's stand beside them)
        o = r["off"] or [None] * 3; Q = r["ways"]["bench"]
        say(f"  {name}: F1 REACH: {r['ft']} of the {ft} ft the twin can judge, {pct(r['reach'], B['reach'], True)} in 100 (must: {100 * B['reach']:.0f} or more), on {r['walls']} walls (must: {B['walls']} or more): {w('F1')}." + (f" {r['other']} ft of plate have a wall of the twin's that may not judge nearer than the judged one within 36 in, and are held to the judged one, by the words of (4); as the bench had it, to the nearest of all: {Q['ft']} ft, {pct(Q['reach'], B['reach'], True)} in 100, on {Q['walls']} walls." if r["other"] else ""))
        say(f"  {name}: F2 PLACE: off the twin's wall at 50 / 80 / 95, in: " + (f"{by(o[0], B['at50'])} / {by(o[1], B['at80'])} / {o[2]:.1f} (must: {B['at50']} or less, {B['at80']:.0f} or less); over 12 in {pct(r['over'], B['over'])} in 100 (must: {100 * B['over']:.0f} or less)" if r["off"] else "no foot on a wall") + f": {w('F2')}." + (f" Told: over 6 in {pct(r['over6'])}; whole walls drawn anew {TIMES} times, the 80 mark at 10 / 50 / 90 of them {' / '.join(f'{v:.1f}' for v in r['bad'])}; every foot of plate, where two faces hold one foot both, {r['every'][0]} ft, {' / '.join(f'{v:.1f}' for v in r['every'][1:])}." if r["off"] else "") + ((f" As the bench had it, without the {r['other']} ft above: {by(Q['off'][0], B['at50'])} / {by(Q['off'][1], B['at80'])} / {Q['off'][2]:.1f}, over 12 in {pct(Q['over'], B['over'])} in 100." if Q["off"] else " As the bench had it, none on a wall.") if r["other"] else ""))
        say(f"  {name}: F3 NO WALL THERE: {pct(r['share']['words'], B['nowall'])} in 100 of the plate the twin can judge, {pct(r['share']['bench'], B['nowall'])} with the plate by a wall, turned or past its end, counted false too, as the bench did (must: {100 * B['nowall']:.0f} or less): {w('F3')}. In no rule: {pct(r['harsh'])} were all false that the twin cannot say (the bench's yards had an answer for every foot). By sort, ft: " + "; ".join(f"{SORT[q]} {n[q]}" for q in (PLANT, BUILT, THING, AIR, TURNED)) + ".")
        z = sorted(r["stretches"], reverse=True)
        say(f"  {name}: FALSE STRETCHES OVER {STRETCH} FT, from the first false foot to the last, over open and not judged feet and on over the next face of the same line, for the owner's eyes whatever the share: {len(z)}" + "".join(f"; {a:g} ft, {b} of it false, mostly {SORT[q].split(' (')[0]}" for a, b, q in z[:5]) + (f"; and {len(z) - 5} shorter" if len(z) > 5 else "") + ". All their places are in the private file alone.")
        say(f"  {name}: F4 NOT JUDGED: the twin can judge {pct(r['judged'], B['judged'], True)} in 100 of the plate (must: {100 * B['judged']:.0f} or more): {w('F4')}. The rest, ft: " + "; ".join(f"{SORT[q]} {n[q]}" for q in (UNSURE, CANNOT, TURNED, CLOSED)) + ".")
        say(f"  {name}: F5 JOINTS that step over {STEP:.0f} in: {r['joints']} on {r['walls']} walls (must: 1 wall in 10 or fewer); as the bench counted, {r['stepped']} faces that end at one, two to a joint, {r['steps']:g} on {Q['walls']}, the walls never taken for fewer than 10: {w('F5')}.")
        E, Y = r["eye"]["bench"], r["eye"]["words"]; sh = lambda v: " / ".join(f"{100 * x:.0f}" for x in v); ra = lambda v: " / ".join(f"{v[3] / max(v[i], 1e-9):.2f}" for i in range(3))  # noqa: E731
        say(f"  {name}: F6 THE EYE, square on from 25 ft, where a face stands ({E['squares']} squares of a foot; {Y['lost']:,} dots laid where the twin has no face, in no share), in 100 of the light from within 6 in of the twin's wall, today / only confirmed / made faint, no face / faces: as the bench counted, the face without its lean, {sh(E['here'][0])}: times {ra(E['here'][0])}; with its lean, as it is drawn, {sh(Y['here'][0])}: times {ra(Y['here'][0])} (must: {B['today']} / {B['sure']} / {B['faint']} or more): {w('F6')}. Told: from 60 ft {sh(Y['here'][1])}; all of the judged walls, 25 ft {sh(Y['whole'][0])}, 60 ft {sh(Y['whole'][1])}.")
        say(f"  {name}: TOLD, in no rule: of the faces that stand alone, ft on a wall / on none / not judged {' / '.join(map(str, r['alone']))}.")
        W_ = [f"{a} of {b}, {c:+.1f}, {d:+.1f}, {e:+.1f}" for a, b, c, d, e in sorted(r["each"], reverse=True)]
        for i in range(0, len(W_), 12):
            say(f"  {name}: EACH WALL FOUND" + (" (more)" if i else ", in no rule: feet drawn of those the twin can judge; in off in the middle (+ out); degrees turned; in it leans otherwise over 8 ft") + ": " + "; ".join(W_[i:i + 12]) + ".")


# ---------------------------------------------------------------- the whole

def files_of(folder, maps):
    """The kept faces and their two prints, and the maps they are of: every one is asked whether it may be read before anything is counted"""
    import tune_dots as TD
    no = lambda why: SystemExit(f"{why}: NOTHING IS READ")  # noqa: E731
    try:
        A, B = (json.load(open(os.path.join(folder, f))) for f in ("best.json", "faces/told.json")); six, five = A["six"]["map"], A["five"]["map"]; assert all(isinstance(A[k]["holds"], bool) and A[k]["ft"] > 0 for k in ("six", "five")); kept = B["maps"]; assert len(kept) == 3 and six != five and {six, five} < set(kept)
    except (OSError, ValueError, KeyError, TypeError, AssertionError):
        raise no("the kept files are not step 0's (best.json, faces/told.json, of the six, the five and one more)") from None
    if sorted(maps) != sorted(kept):
        raise no(f"the faces kept are of {', '.join(sorted(kept))}, the maps given are {', '.join(sorted(maps))}")
    order = [six, five, next(m for m in kept if m not in (six, five))]; D, K = {}, {}
    for m in order:
        D[m] = TD.read(maps[m]); ids = [a for a, _ in D[m]["walks"]]
        if WL.NEVER in ids:
            raise no("the walk kept unread is in a map")
        want = {six: WL.SIX, five: WL.SIX[1:]}.get(m)
        if want and sorted(ids) != sorted(want):
            raise no(f"{m} holds {len(ids)} walks, not the {len(want)} asked for")
    for m in order:
        K[m] = laid(os.path.join(folder, "faces", f"{m}-faces.json"), maps[m])
        if (K[m]["level"], len(K[m]["faces"]), sum(f["plate"].count("1") for f in K[m]["faces"])) != tuple(kept[m][q] for q in ("level", "faces", "feet")) or K[m]["n"] != len(D[m]["P"]):
            raise no(f"{m}: these are not the faces step 0 told of")
    return A, B, order, D, K


def read(clean, tie, airs, folder, to, maps, say=say, twin=None):
    t0 = time.time(); A, B, order, D, K = files_of(folder, maps); s = twin or Twin(clean, tie, airs, say); R = s.R; u = R["judged"]
    say("WALLS AS FACES, STEP 1: THE KEPT FACES AGAINST THE CLEAN TWIN (docs/TWIN-TUNING.md 6.127 (4), (8); nothing is found anew, no number is a word, no map changes). A bar holds only if it holds as the bench counted it and as the words of (4) say:")
    say(f"  THE TWIN can judge {s.ft} ft on {len(np.unique(R['f'][u]))} walls. Behind them: no building's inside {int((u & R['none']).sum())} ft ({len(np.unique(R['f'][u & R['none']]))} walls: plate there is false, and F1 still asks of all {s.ft}), an inside by the twin's own walls {int((u & R['inside']).sum())}, not said {int((u & ~R['none'] & ~R['inside']).sum())} (taken for walls).")
    got, H = {}, {}
    for i, m in enumerate(order):
        got[m] = count(m, K[m], D[m], s, say); H[m] = holds(got[m]); told((f"THE SIX ({m})", f"THE FIVE ({m})", f"TODAY'S MAP ({m})")[i], got[m], H[m], s.ft, say, i < 2)
    w = {way: word_of(A, B, H[order[0]][way], H[order[1]][way]) for way in ("both", "bench", "words")}; line = lambda q: "; ".join(f"{b} {SAID[q[b]]}" for b in F)  # noqa: E731
    say(f"STEP 0, as kept: A by the six {SAID[A['six']['holds']]}, by the five {SAID[A['five']['holds']]}; a level of its own: " + ", ".join(f"{m} {'NONE' if B['maps'][m]['level'] is None else B['maps'][m]['level']}" for m in order) + ".")
    say(f"THE BARS, the stricter count: the six: {line(H[order[0]]['both'])}. The five: {line(H[order[1]]['both'])}.")
    if w["bench"] != w["both"] or w["words"] != w["both"]:
        say("THE TWO COUNTS DO NOT SAY THE SAME (told, in no rule): by the bench's alone " + TABLE[w["bench"]][0] + "; by the words of (4) alone " + TABLE[w["words"]][0] + ".")
    json.dump(dict(private="places on the map, metres: for the owner's eyes, never for a log", word=TABLE[w["both"]][0], alone={k: TABLE[w[k]][0] for k in ("bench", "words")}, maps={m: dict({k: v for k, v in got[m].items()}, bars=H[m]) for m in order}), open(to, "w"), default=lambda v: v.item())
    say(f"  {time.time() - t0:.0f} s. In the private file: {sum(len(v['stretches']) for v in got.values())} false stretches over {STRETCH} ft and {sum(x['what'] == 'not judged' for v in got.values() for x in v['where'])} faces with feet the twin could not judge, each with its place.")
    say(f"THE WORD OF STEP 1 (docs/TWIN-TUNING.md 6.127 (4)): {TABLE[w['both']][0]}: {TABLE[w['both']][1]}."); return w, got, H


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        __import__("wall_faces_judge_yard").selftest()
    elif a[:1] == ["read"] and len(a) == 10 and all("=" in m for m in a[7:]):
        read(a[1], a[2], a[3:5], a[5], a[6], dict(m.split("=", 1) for m in a[7:]))
    else:
        print(__doc__); sys.exit(1)
