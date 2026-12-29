#!/usr/bin/env python3
"""
WHERE A HELD WALL COMES FROM, AND WHETHER THE WALKS' OWN DEPTH KNOWS ITS FACE BETTER: A PRINT (core session, 2026-12-29; docs/TWIN-TUNING.md 6.90, whose rule is frozen: no number of it is a word here). It mends nothing, moves nothing and drops nothing; no live step reads it and no map is changed by it.

THE FEET are 6.16's own (tune_shapes.py Walls: the clean twin's walls 3 ft tall or more, the lock box left out). At each:
(A) THE FALSE SOLID, joined to the wall, past it, in air the twin saw empty: which way of surfaces.py put it there (tune_tops.py's dump, study word tops): the walks' own cells, the lidar's shape as drawn again, both, an ARCore wall plane, filled, anything else.
(B) THE DEPTH'S FACE, foot by foot: the raw depth's sure cells named building or unnamed, 1 to 6.5 ft up and 1.5 ft to either side along; a photo's word is the middle of its cells, a spell's (10 s of one walk) of its photos, a walk's of its spells, the face's of the walks', each counted once to three times by its spells. Silent, and why, where it is not sure.
The twin says where to ask and judges. A face is asked from where the DRAWING ends, never from the twin's wall, so the twin gives it no place: only the way the wall runs.
FIVE ROWS (6.90 (4)): how much false solid lies where a face is told; how many feet and faces; the face off the twin's; the face against ONE NUMBER FOR ALL WALLS; each walk left out against the others. The first lot has no twin: there row 5 alone, at its held lines.

    python -I scan/tools/walls_why.py run <out.json> <made map's folder> --walk <raw> <photos> <grids> [--walk ..] (--twin <clean.npz> <twin-map.json> --evidence <grid dir> <evidence dir> | --first) [--was <the kept map's folder>] [--stands <walk>]
    python -I scan/tools/walls_why.py together <six.json> <five.json> <first.json>      the one word of 6.90 (4)
    python -I scan/tools/walls_why.py --selftest [whole]      (whole: besides, from surfaces.py's own squares, and on files)

The log: counts, feet, inches, walk ids. The file is private: it holds each foot's place and face.
"""
import base64
import hashlib
import json
import math
import os
import re
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT = .3048
# 6.90 (3): the face
REACH, NEAR, SHY, ASKEW, WIDE = 16.4, 13., 2., 60., 1.5      # ft along the ray; ft where near photos are enough; ft the camera stands before the line at least; degrees; ft to either side along
BANDS, CELLS, PHOTOS, SPELLS, SPELL_S = ((1., 2.5), (2.5, 4.5), (4.5, 6.5)), 8, 4, 3, 10.
SURE, SPREAD, LEAST = 6 / 12, 1.25, .5 / 12                # doubt at most, ft; times the spells' spread / root of their number; and at least
BEFORE, GAP, BAND = .12, 10 / 12, 10                       # a thing before the wall: over this share of a band's cells so much nearer than their photo's middle; a band asked from so many cells
RUN, STEP, NEXT, ISLAND = 3, 6 / 12, 1.6, 9 / 12           # ft in a run; the step in it; feet that follow each other; a run so much deeper than both beside it
DEEP, OUT = 2.5, 9 / 12                                    # counted apart: so far behind the drawing's end, so far before it
ASIDE = 8.                                                 # ft before or behind the line: a cell farther is of something else
ALONG = 4.                                                 # ft: "wall cells near" (surfaces.py WALL_NEAR_FT)
# 6.90 (4): the rows. (GO, STOP)
CEILING, FEET, FACES, LARGEST, OFF, EIGHTY = (.25, .15), (60, 30), 6, 1 / 3, (4., 6.), (9., 12.)
BEAT, NEARER, DEALS, NULL = .75, .6, 200, .95
LEFT, LEFT_FT = (.6, .5), 40
CHECK_IN, CHECK_SUM = 2., .01
WALK, SPELL, PHOTO, RANGE, MID, N, NAMED, B0 = range(8)    # a look's row; from B0 on, by band: cells, and those standing before
WAYS = ("the walks' own cells alone", "the lidar's shape alone, wall cells of the walks within 4 ft along it", "the lidar's shape alone, none within 4 ft", "both", "an ARCore plane", "filled", "anything else")
NODRAW, NOLOOK, FEW, UNSURE, THING, TOODEEP, TOOFAR, SHORT, BACK, TOLD = "the drawing has no wall there", "no look at it", "under 4 photos or 3 spells", "over 6 in of doubt", "a thing before the wall", "over 2.5 ft behind the drawing", "9 in or more before the drawing", "in a run under 3 ft", "a run set back from both its sides", "told"
APART = (TOODEEP, TOOFAR)
WORSE = ("GO", "BETWEEN", "NOT TOLD", "STOP")


def say(s):
    print(s, flush=True)


def code():
    """What the walls' word is made by, as one sum: the three runs are to be of one making (6.90 (4))"""
    here = os.path.dirname(os.path.abspath(__file__)); h = hashlib.sha256()
    for f in ("walls_why", "held_twin", "eave_edges", "eaves", "photo_ties", "sky_open", "tune_shapes", "tune_clean", "tune_evidence", "tune_tops"):
        h.update(open(os.path.join(here, f + ".py"), "rb").read())
    return h.hexdigest()[:12]


base = lambda d: os.path.basename(os.path.normpath(d))  # noqa: E731
worse = lambda a, b: max(a, b, key=WORSE.index)  # noqa: E731
three = lambda v: " / ".join(f"{x:+.0f}" for x in np.percentile(v, (20, 50, 80))) if len(v) else "-"  # noqa: E731
mid = lambda v: float(np.median(v)) if len(v) else math.nan  # noqa: E731


# ---------------------------------------------------------------- (B) the depth's face

def on_plane(p, q, T, n):
    """The photo's cells that hold the phone's own depth within reach and are named building or have no name, on the upright plane of a wall through q: how far along it (ft), how high (m) their ray meets it, how far before it (behind: -) what they show lies (ft), their range (ft), and whether they are named building"""
    i, j = np.nonzero((p["f"] > 0) & (p["f"] <= REACH * FT) & (p["l"] <= 1)); az, el, r, l_ = p["az"][i], p["els"][j], p["f"][i, j], p["l"][i, j]; u = np.c_[np.sin(az), np.cos(az)]; d = -(u @ n); k = d > .05; u, el, r, d, l_ = u[k], el[k], r[k], d[k], l_[k]; t = (p["C"][:2] - q) @ n / d
    a, z, b = (p["C"][:2] + t[:, None] * u - q) @ T / FT, p["C"][2] + t * np.tan(el), (p["C"][:2] + (r * np.cos(el))[:, None] * u - q) @ n / FT; k = np.abs(b) < ASIDE; return a[k], z[k], b[k], r[k] / FT, l_[k] == 1


def looks(F, G):
    """Every photo's word on every foot -> by foot: rows (walk, spell, photo, middle range, middle of how far before the line its cells lie, cells, those named building, by band: cells and those 10 in nearer than the photo's own middle)"""
    out = [[] for _ in F["Q"]]; C = np.array([p["C"][:2] for p in G]).reshape(-1, 2); tan = math.tan(math.radians(ASKEW)); ok = np.array([bool(p["laid"]) and not p["smooth"] for p in G], bool)
    for w in np.unique(F["wall"]):
        ix = np.flatnonzero(F["wall"] == w); T, n = F["T"][ix[0]], F["N"][ix[0]]; q = F["Q"][ix].mean(0); at = (F["Q"][ix] - q) @ T / FT; d = C - q; o, u = d @ n / FT, d @ T / FT
        for g in np.flatnonzero(ok & (o >= SHY) & (o <= REACH + ASIDE) & (u > at.min() - o * tan) & (u < at.max() + o * tan)):
            a, z, b, r, named = on_plane(G[g], q, T, n)
            if len(a) < CELLS:
                continue
            for i in np.flatnonzero(np.abs(u[g] - at) <= o[g] * tan):
                h = (z - F["low"][ix[i]]) / FT; s = (np.abs(a - at[i]) < WIDE) & (h > BANDS[0][0]) & (h < BANDS[-1][1]); m = int(s.sum())
                if m < CELLS:
                    continue
                v, h = b[s], h[s]; c = np.median(v); row = [G[g]["walk"], G[g]["walk"] * 1e6 + math.floor(G[g]["t"] / SPELL_S), g, np.median(r[s]), c, m, named[s].sum()]
                for x, y in BANDS:
                    k = (h >= x) & (h < y); row += [k.sum(), (v[k] - c > GAP).sum()]
                out[ix[i]].append(row)
    return [np.array(x, float).reshape(-1, B0 + 2 * len(BANDS)) for x in out]


def voice(V):
    """A foot's looks -> those taken (the near ones where they are enough), and the word of each spell and of which walk it is"""
    near = V[:, RANGE] <= NEAR
    if near.sum() >= PHOTOS and len(np.unique(V[near, SPELL])) >= SPELLS:
        V = V[near]
    sp = np.unique(V[:, SPELL]); return V, np.array([np.median(V[V[:, SPELL] == s, MID]) for s in sp]), np.array([V[V[:, SPELL] == s, WALK][0] for s in sp])


def told(F, L, walks=None, apart=True):
    """THE FACE by foot, ft before the line asked (behind: -), its doubt, and why it is silent. walks: only these are heard; apart=False: what lies too far from the drawing is let into the runs as well"""
    n = len(L); o = dict(face=np.full(n, np.nan), doubt=np.full(n, np.nan), why=np.full(n, "", object), photos=np.zeros(n, int), spells=np.zeros(n, int), walks=np.zeros(n, int), range=np.full(n, np.nan), named=np.full(n, np.nan))
    for i, V in enumerate(L):
        V = V if walks is None else V[np.isin(V[:, WALK], walks)]
        if not np.isfinite(F["end"][i]):
            o["why"][i] = NODRAW; continue
        if not len(V):
            o["why"][i] = NOLOOK; continue
        V, S, by = voice(V); o["photos"][i], o["spells"][i], o["walks"][i], o["range"][i], o["named"][i] = len(V), len(S), len(np.unique(by)), np.median(V[:, RANGE]), V[:, NAMED].sum() / V[:, N].sum()
        if len(V) < PHOTOS or len(S) < SPELLS:
            o["why"][i] = FEW; continue
        f = o["face"][i] = np.median(np.concatenate([np.full(min(3, (by == w).sum()), np.median(S[by == w])) for w in np.unique(by)])); o["doubt"][i] = max(SPREAD * 1.4826 * np.median(np.abs(S - f)) / math.sqrt(len(S)), LEAST); b = V[:, B0:].sum(0).reshape(-1, 2); hid = max([y / x for x, y in b if x >= BAND], default=0.)
        o["why"][i] = UNSURE if o["doubt"][i] > SURE else THING if hid > BEFORE else TOODEEP if apart and f - F["end"][i] < -DEEP else TOOFAR if apart and f - F["end"][i] >= OUT else TOLD
    for w in np.unique(F["wall"]):
        ix = np.flatnonzero(F["wall"] == w); al = (F["Q"][ix] - F["Q"][ix[0]]) @ F["T"][ix[0]] / FT; ix = ix[np.argsort(al)]; al = np.sort(al); ok, f = o["why"][ix] == TOLD, o["face"][ix]; cut = [0] + [a for a in range(1, len(ix)) if not (ok[a] and ok[a - 1] and abs(f[a] - f[a - 1]) <= STEP and al[a] - al[a - 1] < NEXT)] + [len(ix)]; R = [(a, b, np.median(f[a:b])) for a, b in zip(cut, cut[1:]) if ok[a]]
        for a, b, m in R:
            if b - a < RUN:
                o["why"][ix[a:b]] = SHORT; continue
            l_, r_ = [m2 for a2, b2, m2 in R if b2 <= a and b2 - a2 >= RUN], [m2 for a2, b2, m2 in R if a2 >= b and b2 - a2 >= RUN]
            if l_ and r_ and m <= min(l_[-1], r_[0]) - ISLAND:
                o["why"][ix[a:b]] = BACK
    return o


def moved_out(F, G, R):
    """THE CHECK: the same feet asked from lines 1 ft farther out -> the middle of how far the faces told both times part, in; feet told both times, before, after"""
    Q = told(dict(F, Q=F["Q"] + FT * F["N"], end=F["end"] - 1), looks(dict(F, Q=F["Q"] + FT * F["N"]), G)); a, b = R["why"] == TOLD, Q["why"] == TOLD; k = a & b; return dict(off=12 * mid(np.abs(Q["face"][k] + 1 - R["face"][k])) if k.any() else None, both=int(k.sum()), before=int(a.sum()), after=int(b.sum()))


# ---------------------------------------------------------------- the feet, and (A)

def frame_of(j):
    """The map's own squares, as tune_shapes.py wants them"""
    from types import SimpleNamespace

    import tune_shapes as TS
    s = SimpleNamespace(frame=(int(j["i0"]), int(j["j0"]), int(j["i0"]) + int(j["w"]), int(j["j0"]) + int(j["h"])), w_=int(j["w"]), h_=int(j["h"])); s.index = lambda e, n: TS.Squares.index(s, e, n); return s


def feet_of(tw, wl, t, ground):
    """6.16's feet, each to be asked from ITS FACE'S OWN STRAIGHT LINE THROUGH THE MIDDLE OF WHERE THE DRAWING ENDS on it -> by foot: Q, T, N, low (the walks' ground), wall (the face), all as eaves.py has its walls; end: where the drawing ends there, ft before that line; off: how far that line stands out of the twin's wall, to judge by alone; edge: the drawing's end against a right drawing's; false, past: sq ft"""
    P = tw.to_map(wl.P.reshape(-1, 3)).reshape(-1, 2, 3).mean(1)[:, :2]; A = tw.M[:3, :3]; s = float(np.cbrt(np.linalg.det(A))); flat = lambda v: v[:, :2] / np.maximum(np.hypot(*v[:, :2].T), 1e-9)[:, None]; n = flat(np.c_[wl.nl[:, 0], 0 * wl.nl[:, 0], wl.nl[:, 1]] @ A.T); T = flat(tw.all.T["f"]["along"][wl.face] @ A.T)  # noqa: E731
    with np.errstate(all="ignore"):
        e = np.where(np.isfinite(t["ends"]).any(1), np.nansum(t["ends"], 1) / np.maximum(np.isfinite(t["ends"]).sum(1), 1), np.nan) * s
    F = dict(Q=P.copy(), T=T, N=n, wall=wl.face.copy(), end=np.full(wl.n, np.nan), off=np.full(wl.n, np.nan), twin=P, edge=np.full(wl.n, np.nan), false=t["out"][:, 0], past=t["past"])
    for f in np.unique(wl.face):
        k = np.flatnonzero(wl.face == f); q = P[k].mean(0); rel = (P[k] - q) @ n[k[0]] / FT; ends = rel + e[k]; d = np.median(ends[np.isfinite(ends)]) if np.isfinite(ends).any() else 0.; F["Q"][k] = q + ((P[k] - q) @ T[k[0]])[:, None] * T[k[0]] + d * FT * n[k[0]]; F["end"][k] = ends - d; F["off"][k] = d - rel
    F["edge"] = np.where(np.isfinite(t["edge"]), t["edge"] * s, F["off"] + F["end"]); F["low"] = ground(F["Q"]); return F      # (no right drawing to take off there: the drawing's own end)


def ways(wl, t, D, F, ok, say=say):
    """(A) Each false square foot to one way, by what surfaces.py says had the square -> by way: sq ft, past the lidar's roof, at told feet, with an ARCore plane too; and the sum of them"""
    from scipy.spatial import cKDTree
    import tune_shapes as TS
    i, l_, m = np.nonzero(t["join"] & (wl.cls == 1)); at = wl.at[i, l_, m]; g = {k: D[f"all_{k}"].ravel()[at] for k in ("solid", "own", "shape", "plane", "fill")}; I0, J0, W, _ = D["grid"]; w = np.flatnonzero(D["all_walls"].ravel()); xy = lambda q: np.stack([q % W + I0 + .5, q // W + J0 + .5], 1) * float(D["cell"]) / FT; near = np.zeros(len(at), bool); tree = cKDTree(xy(w)) if len(w) else None  # noqa: E731
    for f in np.unique(F["wall"][i]) if tree else ():
        k = np.flatnonzero((F["wall"][i] == f) & g["shape"] & ~g["own"]); u, back = np.unique(at[k], return_inverse=True); T, n = F["T"][i[k]][:1], F["N"][i[k]][:1]
        if len(k):
            p = xy(u); near[k] = np.array([bool(q) and bool(((np.abs((xy(w[q]) - p[c]) @ T[0]) <= ALONG + 1e-6) & (np.abs((xy(w[q]) - p[c]) @ n[0]) <= ALONG + 1e-6)).any()) for c, q in enumerate(tree.query_ball_point(p, ALONG * 1.42))])[back]
    way = np.select([g["own"] & ~g["shape"], g["shape"] & ~g["own"] & near, g["shape"] & ~g["own"], g["own"] & g["shape"], g["plane"], g["fill"]], range(6), 6); sq = TS.STEP_FT / 2 * g["solid"]; eave = ~wl.eave[i, l_, m] if wl.eave is not None else np.ones(len(i), bool); add = lambda k: np.bincount(way, sq * k, len(WAYS)); return dict(sqft=add(1.), past=add(eave), told=add(ok[i]), plane=add(g["plane"]))  # noqa: E731


def same_map(a, b):
    """Two made maps, square for square -> how many of their squares differ in kind, top or seen top; None: not the same grid"""
    A, B = (json.load(open(os.path.join(d, "structures.json"))) for d in (a, b)); un = lambda j, k: np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8) if k in j else None  # noqa: E731
    if any(A[k] != B[k] for k in ("i0", "j0", "w", "h", "cellM")) or any((k in A) != (k in B) for k in ("kinds", "tops", "seenTops", "builtNotSeen")):
        return None
    return int(np.any([un(A, k) != un(B, k) for k in ("kinds", "tops", "seenTops", "builtNotSeen") if k in A], 0).sum())


# ---------------------------------------------------------------- the rows

def shift_of(y, n):
    """tune_shapes.py shift_or_bulge's own fit, each face's middle once, for the shift itself: off = out + (the wall's way) . shift -> the shift (2,), out, what is left, in the units of y; None under 4 faces, or none that face three ways"""
    A = np.c_[np.ones(len(y)), n]; w = np.ones(len(y))
    if len(y) < 4 or np.linalg.svd(A / np.sqrt(len(y)), compute_uv=False)[-1] < .25:
        return None
    for _ in range(10):
        q = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]; r = np.abs(y - A @ q); w = np.sqrt(1 / np.maximum(1, r / max(1.5 * 1.4826 * np.median(r), 5e-3 / .0254)))
    return q[1:], float(q[0]), float(np.sqrt(np.mean((y - A @ q) ** 2)))


def beaten(a, b):
    """Row 4, faces' own word against one number for all, each face once, in -> the word, the two means, in how many the own one is nearer"""
    a, b = np.abs(a), np.abs(b); m, o, k = float(a.mean()), float(b.mean()), float((a < b).mean()); return "STOP" if m >= o else "GO" if m <= BEAT * o and k >= NEARER else "BETWEEN", m, o, k


others = lambda v: np.array([v[i] - np.median(np.delete(v, i)) for i in range(len(v))])  # noqa: E731      (every face moved in by the middle of the OTHERS')


def judged(F, ok, face, held, shift):
    """Rows 3 and 4 on the feet that are ok, the lot's shift (in, on the map) taken out"""
    k = np.flatnonzero(ok); s = F["N"][k] @ shift; D = 12 * (F["off"] + face)[k] - s; r = dict(ft=len(k)); a = np.abs(D); r["off"] = [float(np.median(a)), float(np.percentile(a, 80))]; r["signed"] = [float(x) for x in np.percentile(D, (20, 50, 80))]; m, e = r["off"]
    r["three"] = "STOP" if m > OFF[1] or e > EIGHTY[1] else "GO" if m <= OFF[0] and e <= EIGHTY[0] else "BETWEEN"; ids = np.unique(F["wall"][k]); by = lambda v: np.array([np.median(v[F["wall"][k] == f]) for f in ids])  # noqa: E731
    own, E, X = by(D), by(12 * F["edge"][k] - s), by(12 * (F["off"] + F["end"])[k] - s); C = by(12 * (face - F["end"])[k]); r["faces"] = [dict(face=int(f), ft=int((F["wall"][k] == f).sum()), depth=float(a_), drawn=float(b_)) for f, a_, b_ in zip(ids, own, E)]
    if len(ids) < 4:
        return r | dict(four="NOT TOLD", why=f"{len(ids)} faces")
    r["four"], *r["drawn"] = beaten(own, others(E)); H = {}
    for i, f in enumerate(ids):
        q = held["off"][np.isin(held["at"], k[F["wall"][k] == f])]
        if len(q):
            H[i] = 12 * float(np.median(q)) - float(np.median(s[F["wall"][k] == f]))
    r["held_faces"] = len(H)
    if len(H) >= FACES:
        i = np.array(list(H)); w, *r["held"] = beaten(own[i], others(np.array(list(H.values())))); r["four"] = worse(r["four"], w)
    g = np.random.default_rng(690); deal = []
    while len(deal) < DEALS:                              # (no wall is given its own)
        p = g.permutation(len(ids))
        if (p != np.arange(len(ids))).all():
            deal.append(np.abs(X + C[p]).mean())
    r["deals"] = [float(np.percentile(deal, 5)), float(np.median(deal))]; r["under"] = float((np.abs(own).mean() < np.array(deal)).mean())
    if r["under"] < NULL and r["four"] == "GO":
        r["four"] = "BETWEEN"
    return r


def left_out(F, L, once):
    """ROW 5: each walk left out in turn. The others' face, foot by foot; does the left-out walk's own word lie nearer to it than to the one number's line (the line asked, moved by the middle of the OTHER walls' faces)? Each foot counts once, whatever number of walks it was asked of"""
    n = len(L); near, asked = np.zeros(n), np.zeros(n); by = {}
    for w in np.unique(np.concatenate([V[:, WALK] for V in L])) if n and sum(map(len, L)) else ():
        R = told(F, L, [x for x in np.unique(np.concatenate([V[:, WALK] for V in L])) if x != w]); k = np.flatnonzero((R["why"] == TOLD) & once); m = {f: np.median(R["face"][(R["why"] == TOLD) & (F["wall"] == f)]) for f in np.unique(F["wall"][k])}; a = b = 0
        for i in k:
            V = L[i][L[i][:, WALK] == w]; o = [x for f, x in m.items() if f != F["wall"][i]]
            if len(V) and o:
                own = np.median(voice(V)[1]); hit = abs(own - R["face"][i]) < abs(own - np.median(o)); near[i] += hit; asked[i] += 1; a += 1; b += hit
        by[int(w)] = (a, int(b))
    k = asked > 0; ft = int(k.sum()); share = float((near[k] / asked[k]).mean()) if ft else None; return dict(ft=ft, share=share, by=by, word="NOT TOLD" if ft < LEFT_FT else "GO" if share >= LEFT[0] else "STOP" if share < LEFT[1] else "BETWEEN")


def rows(F, R, held, say=say, name="THE ROWS"):
    """Rows 1 to 4 -> their words and numbers"""
    ok = R["why"] == TOLD; ft = int(ok.sum()); all_ = float(F["false"].sum()); c = np.unique(F["wall"][ok], return_counts=True)[1]; share = float(F["false"][ok].sum() / all_) if all_ > 0 else None; big = float(c.max() / ft) if ft else None
    J = dict(one=dict(word="NOT TOLD" if share is None else "GO" if share >= CEILING[0] else "STOP" if share < CEILING[1] else "BETWEEN", share=share, all=all_), two=dict(word="STOP" if ft < FEET[1] else "GO" if ft >= FEET[0] and len(c) >= FACES and big <= LARGEST + 1e-9 else "BETWEEN", ft=ft, faces=len(c), largest=big))
    say(f"{name}. 1, the ceiling: {100 * (share or 0):.0f}% of {all_:.0f} sq ft of false solid lies at feet where a face is told (25 asked, under 15 stops): {J['one']['word']}. 2: {ft} ft told of {len(c)} faces, the largest {100 * (big or 0):.0f}% of them (60, 6, a third at most; under 30 ft stops): {J['two']['word']}.")
    if not ft:
        J["three"] = J["four"] = dict(word="NOT TOLD"); say("   3 and 4: NOT TOLD, no face is told."); return J
    ids = np.unique(F["wall"][ok]); D = 12 * (F["off"] + R["face"]); S = shift_of(np.array([np.median(D[ok & (F["wall"] == f)]) for f in ids]), np.array([F["N"][np.flatnonzero(F["wall"] == f)[0]] for f in ids])); A = [judged(F, ok, R["face"], held, np.zeros(2))] + ([judged(F, ok, R["face"], held, S[0])] if S else []); w3, w4 = "GO", "GO"
    say("   THE LOT'S OWN SHIFT, by the told faces: " + (f"{np.hypot(*S[0]):.1f} in sideways, all of them {S[1]:+.1f} in out, {S[2]:.1f} in left over. Rows 3 and 4 are read with the shift in and out, and the worse counts." if S else "under 4 faces, or none that face three ways: not to be known, and rows 3 and 4 are read as the map lies alone."))
    for r, as_ in zip(A, ("as the map lies", "the shift out")):
        w3, w4 = worse(w3, r["three"]), worse(w4, r["four"]); say(f"   {as_}: 3, the face lies {r['off'][0]:.1f} in off the twin's in the middle, {r['off'][1]:.1f} at 80% (4 and 9; over 6 or 12 stops), {three(np.array(r['signed']))} out: {r['three']}. " + (f"4: NOT TOLD ({r['why']})." if r["four"] == "NOT TOLD" else "4, each face once: its own word {:.1f} in off, the drawing moved in by one number for all {:.1f}, the own word nearer at {:.0f}% of {} faces".format(r["drawn"][0], r["drawn"][1], 100 * r["drawn"][2], len(r["faces"])) + ("; where a held line stands too, {:.1f} against {:.1f}, nearer at {:.0f}% of {}".format(r["held"][0], r["held"][1], 100 * r["held"][2], r["held_faces"]) if "held" in r else f"; held lines at {r['held_faces']} of them, 6 asked") + f" (three quarters at most and 3 in 5; no smaller stops); another wall's word {r['deals'][1]:.1f} in the middle, the own one under {100 * r['under']:.0f}% of {DEALS} deals (95 asked): {r['four']}."))
    J["three"], J["four"] = dict(word=w3, reads=A, shift=None if S is None else [float(v) for v in S[0]]), dict(word=w4); say("   FACE BY FACE, ft told, the depth's face / the drawing's end off the twin's wall, in: " + "; ".join(f"{q['ft']} ft {q['depth']:+.0f} / {q['drawn']:+.0f}" for q in sorted(A[0]["faces"], key=lambda q: -q["ft"])[:30]) + ".")
    return J


# ---------------------------------------------------------------- the whole

def said_silent(F, R, say):
    c = {w: int((R["why"] == w).sum()) for w in (TOLD, NODRAW, NOLOOK, FEW, UNSURE, THING, *APART, SHORT, BACK)}; f = F.get("false"); say(f"THE DEPTH'S FACE, of {len(R['why'])} ft: told at {c[TOLD]}. SILENT: " + "; ".join(f"{w} {v}" + (f" ({f[R['why'] == w].sum():.1f} sq ft)" if f is not None else "") for w, v in c.items() if v and w != TOLD) + "." + (" In brackets the false solid there." if f is not None else "")); return c


def second(wl, t, D, roof, F, R, L, H, say):
    """What the lot with the twin is told: (A), the rows, and what stands beside them"""
    import held_twin as HT
    ok = R["why"] == TOLD; W = ways(wl, t, D, F, ok); a, b = float(W["sqft"].sum()), float(F["false"].sum()); say(f"(A) WHAT MADE THE FALSE SOLID, {b:.0f} sq ft past {wl.n} ft of wall, joined to it, in air the twin saw empty ({b / wl.n:.2f} a foot; {np.nansum(F['past']):.0f} past the lidar's roof); the drawing ends {12 * mid(F['edge'][np.isfinite(F['edge'])]):+.0f} in from where a right one would, in the middle:")
    for i, nm in enumerate(WAYS):
        say(f"   {nm}: {W['sqft'][i]:.1f} sq ft, {100 * W['sqft'][i] / max(b, 1e-9):.0f}%; {W['past'][i]:.1f} of it past the lidar's roof, {W['told'][i]:.1f} where a face is told" + (f", {W['plane'][i]:.1f} with an ARCore plane too" if W["plane"][i] and i != 4 else "") + ".")
    adds = abs(a - b) <= CHECK_SUM * b; say(f"   They add up to {a:.1f} of {b:.1f} sq ft (within 1% asked)" + ("." if adds else ": VOID, the dump is not of this map's squares.")); why = said_silent(F, R, say)
    held = dict(off=np.zeros(0), at=np.zeros(0, int))
    if H is not None and len(H["Q"]):
        o, who, at = HT.beside(H["Q"], H["N"], dict(face=F["wall"], Q=F["twin"], n=F["N"], t=F["T"]), FT * float(np.cbrt(np.linalg.det(wl.tw.M[:3, :3]))))      # (a foot of the twin's, as held_twin.py has it)
        k = at >= 0; held = dict(off=o[k], at=at[k])
    J = rows(F, R, held, say); X = told(F, L, apart=False); J["with_apart"] = rows(F, X, held, say, "THE SAME WITH WHAT WAS COUNTED APART LET IN, in no rule") if any(why[w] for w in APART) else None
    v = 12 * held["off"]; q = np.bincount(held["at"], minlength=len(ok)) > 0; say("HELD LINES BESIDE, in no rule but row 4's, against the same feet of the twin, + is out: " + (f"{len(v)} ft on {len(np.unique(F['wall'][held['at']]))} faces, {three(v)} in (20 / 50 / 80%); where a face is told {three(12 * held['off'][ok[held['at']]])}, the depth's own there {three(12 * (F['off'] + R['face'])[ok & q])}. A right drawing's held line reads some 2 in out by itself (0 to 4, made-up yards)." if len(v) else "none by them."))
    if wl.eave is not None:
        e = 12 * wl(roof)["edge"]; J["lidar"] = [float(x) for x in np.nanpercentile(e, (20, 50, 80))] if np.isfinite(e).any() else None; say("THE LIDAR'S EDGE BESIDE, in no rule, its own 4 in and 1 m squares beside it: " + (f"it ends {three(e[np.isfinite(e)])} in from where a right drawing would (an overhang is no fault of it), at {int(np.isfinite(e).sum())} ft." if J["lidar"] else "it has nothing at these walls."))
    d = 12 * np.abs(F["off"] + R["face"]); group = lambda nm, v, cuts: nm + " " + "; ".join(f"{s} {int(k.sum())} ft, {np.median(d[k]):.1f} in" for s, k in ((s, ok & (v >= x) & (v < y)) for s, x, y in cuts) if k.any())  # noqa: E731
    if ok.any():
        say("THE FACE OFF THE TWIN'S, middle, by how it was seen. " + ". ".join((group("By range:", R["range"], (("under 8 ft", 0, 8), ("8 to 13", 8, NEAR), ("over 13", NEAR, 99))), group("By photos:", R["photos"], (("under 10", 0, 10), ("10 to 30", 10, 30), ("30 and more", 30, 1e9))), group("By walks:", R["walks"], (("one", 0, 2), ("two", 2, 3), ("three and more", 3, 99))))) + ".")
    k = np.flatnonzero(R["why"] == TOOFAR)
    if len(k):
        S = wl.S; e = np.array([np.nanmean(t["ends"][i]) for i in k]); r = R["face"][k] - F["end"][k]; c = np.zeros(4)
        for i, x, y in zip(k, e, r):
            c += np.bincount(wl.cls[i][:, (S > x) & (S <= x + y)].ravel(), minlength=4) * .125 / 2
        J["before"] = dict(ft=len(k), cls=c.tolist()); say(f"WHERE THE DEPTH LIES 9 IN OR MORE BEFORE THE DRAWING'S END, {len(k)} ft, {12 * np.median(r):.0f} in in the middle, {100 * np.median(R['named'][k]):.0f}% of the cells named building: between the two the twin has the wall itself or what is behind it on {c[0]:.1f} sq ft, something standing on {c[2]:.1f}, empty air on {c[1]:.1f}, and says nothing of {c[3]:.1f}.")
    else:
        say("WHERE THE DEPTH LIES 9 IN OR MORE BEFORE THE DRAWING'S END: at no foot.")
    J["ways"] = {nm: {q: float(W[q][i]) for q in W} for i, nm in enumerate(WAYS)}; J["adds"] = [a, b, bool(adds)]; J["silent"] = why; return J


def lot(F, G, first, more, say=say):
    """What both lots are asked: the face, the check, row 5, and (more) the lot with the twin's own part -> the numbers, and the word of the run"""
    t0 = time.time(); L = looks(F, G); R = told(F, L); say(f"{len(G)} photos asked; {sum(map(len, L)):,} words of a photo on a foot, {time.time() - t0:.0f} s.")
    J = more(F, R, L) if more else dict(silent=said_silent(F, R, say)); once = np.ones(len(L), bool)
    if first:
        import eaves as EV
        once = EV.once(F, once); ok = (R["why"] == TOLD) & once; J["told"] = int(ok.sum()); say(f"   Each foot of wall once: {once.sum()} ft held, {ok.sum()} told; there the depth's face lies {three(12 * R['face'][ok])} in from the held line, + is before it (20 / 50 / 80%). No twin says which is right.")
    five = J["five"] = left_out(F, L, once); say(f"5, EACH WALK LEFT OUT IN TURN: at {five['ft']} ft of wall the others tell a face and the left-out walk has a word of its own; it lies nearer to their face than to the one number's line at " + (f"{100 * five['share']:.0f}% of them" if five["ft"] else "none") + f" (3 ft in 5 on 40 ft or more; under half stops): {five['word']}. By walk, nearer of asked: " + ("; ".join(f"walk {w + 1}: {b} of {a}" for w, (a, b) in five["by"].items()) or "none") + ".")
    c = J["check"] = moved_out(F, G, R); bad = c["off"] is not None and c["off"] > CHECK_IN; say(f"THE CHECK, the depth asked again from lines 1 ft farther out: " + (f"the same faces within {c['off']:.1f} in in the middle at {c['both']} ft told both times (2 asked)" if c["off"] is not None else "no foot told both times, so nothing to check by") + f"; told {c['before']} ft before, {c['after']} after" + (": VOID." if bad else "."))
    J["void"] = [s for s, b in (("the depth's faces hang on the line they were asked from", bad), ("(A) does not add up to the map's false solid", not J.get("adds", [0, 0, True])[2])) if b]; J["feet"] = dict(q=np.round(F["Q"], 2).tolist(), wall=F["wall"].tolist(), end=[None if not np.isfinite(x) else round(12 * float(x), 1) for x in F["end"]], face=[None if not np.isfinite(x) else round(12 * float(x), 1) for x in R["face"]], doubt=[None if not np.isfinite(x) else round(12 * float(x), 1) for x in R["doubt"]], why=R["why"].tolist()); return J


NAMES = dict(one="1", two="2", three="3", four="4", five="5")


def words(J):
    return {NAMES[k]: J[k]["word"] for k in NAMES if k in J}


def asked(made, twin, evidence, ground, say=say):
    """The made map and the twin's walls on it -> the walls, how the map draws them, which way had each square, the feet, the lidar's roof on the map's squares"""
    import tune_shapes as TS
    import tune_tops as TT
    TS.say = say; D = TT.read_dump(made)
    if "all_solid" not in D:
        raise SystemExit("this map's square-tops.npz was made before 6.90 and does not say which way had each square: make it again (task make, study=default+tops)")
    j, b = (json.load(open(os.path.join(made, f))) for f in ("structures.json", "lidar-built.json")); sq = frame_of(j); tw = TS.Twin(*evidence, *twin); roof = TS.on_frame(b, sq, (1, 4)); wl = TS.Walls(tw, sq, roof); t = wl(TS.on_frame(j, sq)) if wl.n else None; return wl, t, D, feet_of(tw, wl, t, ground) if wl.n else None, roof


def with_twin(made, twin, evidence, G, H, ground, say=say):
    """All of it on the lot with the twin; H: the lines the walks hold -> lot()'s numbers; None: no wall of the twin may judge here"""
    wl, t, D, F, roof = asked(made, twin, evidence, ground, say)
    if F is None:
        return None
    say(f"THE FEET: {wl.n} of {len(np.unique(wl.face))} faces, 3 ft tall or more (6.16 had 214 of 20)."); return lot(F, G, False, lambda F, R, L: second(wl, t, D, roof, F, R, L, H, say), say)


def photos_of(walks, up, say):
    """The photos of laid stretches with raw depth, by eave_edges.py's own reader; their sureness must have been kept, or the grid is left out -> [photo], each with its walk"""
    import eave_edges as EE
    G = []
    for w, (raw, photos, grids) in enumerate(walks):
        P, s = EE.read(raw, photos, grids, up.get(raw) or 0.); full = 2 * (2 + 2 * EE.NX * EE.NY); bare = 0; n = 0
        for p in P:
            f = os.path.join(grids, p["name"].rsplit(".", 1)[0] + ".rdepth"); sure = os.path.exists(f) and os.path.getsize(f) >= full; bare += not sure
            if p["laid"] and not p["smooth"] and sure and up.get(raw) is not None:
                G.append(dict(p, walk=w)); n += 1
        say(f"  walk {w + 1}, {re.sub('^raw-', '', os.path.basename(os.path.normpath(raw)))}: {s}. ASKED HERE: {n}" + (f"; {bare} whose depth says nothing of how sure it is are left out" if bare else "") + ("" if up.get(raw) is not None else "; its heights could not be set on the others', so none") + ".")
    return G


def run(out, made, walks, twin=None, evidence=None, first=False, was=None, stands=None, say=say):
    import eaves as EV
    import held_twin as HT
    import sky_open as SO
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); ids = [re.sub("^raw-", "", os.path.basename(os.path.normpath(w[0]))) for w in walks]; assert first != bool(twin), "the lot with a twin wants --twin and --evidence; the first lot --first"  # noqa: E731
    cut(f"WHERE A HELD WALL COMES FROM, AND WHETHER THE WALKS' OWN DEPTH KNOWS ITS FACE BETTER (docs/TWIN-TUNING.md 6.90; a print: nothing is moved, and no map reads it), {'the first lot, row 5 alone' if first else 'the lot with the twin'}, {len(walks)} walks.")
    if stands:
        assert stands in ids, "the walk asked by name is not among the walks"; EV.STANDS.add(stands); cut(f"Walk {stands} is asked where the reference has it.")
    void = []
    if was:
        d = same_map(made, was); void += [] if d == 0 else ["the map made with `tops` is not the kept one"]; cut("THIS MAP AGAINST THE KEPT ONE of the same words, square for square: " + ("the same." if d == 0 else "not even on one grid: VOID." if d is None else f"{d:,} squares differ: VOID."))
    elif not first:
        cut("THIS MAP WAS NOT HELD AGAINST A KEPT ONE (was=): that it is the map the walls were read on before is taken, not shown.")
    raws = [w[0] for w in walks]; J = json.load(open(os.path.join(made, "lidar-built.json"))); w, h, cm = J["w"], J["h"], J["cellM"]; g = np.frombuffer(zlib.decompress(base64.b64decode(J["ground"])), "<i2").reshape(h, w).astype(float); g[g == -32768] = np.nan; g = g / 100 + J["groundBaseM"]

    def lidar(e, n):
        c, r = np.floor(e / cm).astype(int) - J["i0"], np.floor(n / cm).astype(int) - J["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    off = {r: SO.ground_offset(r, lidar) for r in raws}; up = {r: o[0] for r, o in off.items() if o}; own = [(r, SO.own_ground(r)) for r in raws if r in up]; own = [np.stack([a[0], a[1], a[2] + up[r]]) for r, a in own if a is not None]; at = EV.grounds(*np.concatenate(own, 1)) if own else None; H = HT.held_lines(made, raws, cut) if own else None
    ground = lambda p: (lambda v: np.where(np.isfinite(v), v, lidar(*np.asarray(p, float).T)))(at(p) if at else np.full(len(p), np.nan))  # noqa: E731
    G = photos_of(walks, up, cut); cut(f"{clock()} read."); N_ = None
    if first and H is not None and len(H["Q"]):
        N_ = lot(dict(H, end=np.zeros(len(H["Q"]))), G, True, None, cut)
    elif not first:
        N_ = with_twin(made, twin, evidence, G, H, ground, cut)
    if N_ is None:
        cut("NOT TOLD: no wall to ask."); N_ = dict(void=[])
    void += N_.pop("void"); r = words(N_); cut("--------------------------------------------------------------")
    cut(f"6.90, {'the first lot' if first else 'the lot with the twin'}, {len(walks)} walks: " + ("VOID: " + "; ".join(void) + ". It is no word on the walls." if void else "row " + ", ".join(f"{k} {v}" for k, v in r.items()) + "." if r else "NOT TOLD.") + " The word of the rule is told by the three runs together, and nothing is acted on before all are read.")
    json.dump(dict(v=1, tool="walls-why", word="VOID" if void else "ROWS" if r else "NOT TOLD", void=void, first=first, walks=ids, code=code(), made=base(made), held_to=base(was) if was else None, rows=r, numbers=N_), open(out + ".part", "w")); os.replace(out + ".part", out); cut(f"{clock()} done."); return r


def together(files, say=say):
    """THE RULE, 6.90 (4): the six walks' rows, the five's, and the first lot's row 5 -> its word"""
    six, five, one = (json.load(open(f)) for f in files); assert all(x.get("tool") == "walls-why" for x in (six, five, one)) and one["first"] and not six["first"] and not five["first"] and set(five["walks"]) < set(six["walks"]) and not set(one["walks"]) & set(six["walks"]), "asked for: the run of the second lot's six walks, of its five, and of the first lot, in that order"
    for n, x in (("the six walks", six), ("the five", five), ("the first lot", one)):
        say(f"{n}: {x['word']}" + ("; " + "; ".join(x["void"]) if x["void"] else "") + (": row " + ", ".join(f"{k} {v}" for k, v in x["rows"].items()) if x["rows"] else "") + ".")
    bad = ["one of the three is void, and nothing follows from the others alone"] * ("VOID" in (six["word"], five["word"], one["word"])) + ["the three were not made by the same code, and one making is asked"] * (len({x.get("code") for x in (six, five, one)}) > 1) + ["a map of the second lot was not held against the kept one (was=)"] * (not (six.get("held_to") and five.get("held_to")))
    if bad:
        say("THE RULE (6.90 (4)): VOID: " + "; ".join(bad) + "."); return "VOID"
    lone = one["rows"].get("5", "NOT TOLD"); r = {str(k): six["rows"].get(str(k), "NOT TOLD") for k in range(1, 6)}; r["5"] = worse(r["5"], lone); stop = [k for k, v in r.items() if v == "STOP"]; no = [k for k, v in r.items() if v != "GO"]; five_ = [k for k, v in five["rows"].items() if v == "STOP"]; word = "STOP" if stop else "GO" if not no and not five_ and five["rows"] else "BETWEEN"
    say(f"THE RULE (6.90 (4)): {word}. Row 5 is asked on both lots and the worse counts. " + (f"Row {', '.join(stop)} stops it: 6.90 (5) says what each closes." if stop else "Every row holds on the six and none stops on the five. It is worth a mend written up as a section of its own, on the bench, by the words of 6.90 (6), and no more: no map changes by it." if word == "GO" else "It goes nowhere: " + "; ".join([f"row {k} on the six {r[k]}" for k in no] + [f"row {k} on the five STOP" for k in five_]) + ".")); return word


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import walls_why_yard as WY
        return WY.selftest(*a[1:], say=say)
    p = argparse.ArgumentParser(prog="walls_why.py", description="see the head of this file"); s = p.add_subparsers(dest="do", required=True); r = s.add_parser("run"); r.add_argument("out"); r.add_argument("made"); r.add_argument("--walk", nargs=3, action="append", required=True); r.add_argument("--twin", nargs=2); r.add_argument("--evidence", nargs=2); r.add_argument("--first", action="store_true"); r.add_argument("--was"); r.add_argument("--stands"); t = s.add_parser("together"); t.add_argument("files", nargs=3); o = p.parse_args(a)
    import eave_show
    return eave_show.quietly((lambda: together(o.files, say)) if o.do == "together" else (lambda: run(o.out, o.made, [tuple(w) for w in o.walk], o.twin, o.evidence, o.first, o.was, o.stands, say)), say)      # (a failure says its class and its lines)


if __name__ == "__main__":
    main(sys.argv[1:])
