#!/usr/bin/env python3
"""PLACES THE OWNER IS ASKED ABOUT, OUTLINED ON THE WALKS' OWN PHOTOS (core session, 2026-12-31; docs/SCAN-PLAN.md, the last section): the bench's part of the page /ask.html.

    python -I scan/tools/eyes_ask.py ask <questions.json> --lot <first|second> --run <run> --graph <graph> --map <name>=<made map's folder> [--map ..] --walk <raw> <photos> <grids> [--walk ..] [--answers <answers.json>] [--most 12]
    python -I scan/tools/eyes_ask.py --selftest [whole]

The owner: "you can't tell if the deck your comparing with should count as deck in the first place." So every place that ANY of the maps named calls open deck is asked about, whatever the video twin says of it: the twin takes no part here.
  THE EDGE OF A DECK is not asked. Where the maps agree on a deck and part only in how far it goes, by 2 ft or less, no photo tells which is right, and such squares are counted out both ways and printed.
  HOW HIGH THE OUTLINE LIES is the whole danger: from an eye 5 ft up, an outline 10 ft away that is drawn 8 in too low lies a foot and a half off. So its height is never the map's (that would draw the map's own opinion): it is where the walks' own depth lies on those squares, the 4 in layer that most of it shares; and each photo's own depth may then move it a foot at most, or that photo is not used.
  THREE PHOTOS: the best look; the best from another side; one from farther back, so that the owner knows where in the yard it is. Whether a photo is sharp is told by how fast the phone turned and by its file's size beside its neighbours'. NO PICTURE IS OPENED HERE.
  A place that no photo sees well is not asked, and is counted.
The log: counts, square feet, inches. The file is private: it says where on which photo.
"""
import base64
import json
import math
import os
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, IN = .3048, .0254
RIM, SMALL, LONG, PARTS, FLOORS = 2, 6, 20, 3, 1.5     # ft an edge may part by; sq ft not worth asking; ft a place may be long; parts of one place in a batch; ft two floors of one place may part by
LAYER, REACH, OFF_GROUND, PICTURES = 4 * IN, 20 * FT, 4 * FT, 2   # the surface: layers so thick; depth from no farther; so far from the ground at most; so many photos on it
NEAR = dict(ft=(5, 20), down=15, inside=.8, inside_long=.5, wide=.08, told=.4, on=.6, before=.25)       # a photo good enough to tell by
FAIR = dict(ft=(5, 32), down=8, inside=.45, inside_long=.3, wide=.05, told=.25, on=.6, before=.25)       # one asked by only where no photo is that good: the owner can still say "can't tell" (2026-12-31: 12 of 16 places, nearly all the deck of the first lot, were kept from the owner by the first alone)
BACK = dict(ft=(15, 35), down=4, inside=.5, wide=.03, before=.25)                                      # one from farther back
TOL, TOL_R, MOVE, TURN, THIN = 8 * IN, .08, 1 * FT, 30., .55       # depth within so much of the surface; how far a photo's own depth may move it; degrees a second; a file so much smaller than its neighbours' is blurred
KIND = {1: "lawn", 9: "lawn", 2: "paving", 10: "paving", 3: "bare ground", 4: "a wall or something solid", 5: "deck", 6: "a pool", 7: "a roof"}
NOT = ("not in any photo near enough", "too flat a look, or too small in it", "partly out of every picture", "something stands before it, or the depth tells nothing there", "the photos put it at another height than the walks do", "the phone was turning too fast")


def say(s):
    print(s, flush=True)


def un(j, k):
    return np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8).reshape(j["h"], j["w"])


# ---------------------------------------------------------------- which squares

class Maps:
    """The made maps on one frame of square feet: where each has an open deck, and what each calls a square"""

    def __init__(self, named):
        J = [(n, *(json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else None for f in ("structures.json", "surfaces-map.json"))) for n, d in named]
        if any(abs(j["cellM"] - FT) > 1e-6 for _, j, _ in J):
            raise SystemExit("a map's squares are not a foot")
        self.names = [n for n, *_ in J]; self.i0, self.j0 = (min(j[k] for _, j, _ in J) for k in ("i0", "j0")); self.w = max(j["i0"] + j["w"] for _, j, _ in J) - self.i0; self.h = max(j["j0"] + j["h"] for _, j, _ in J) - self.j0

        def put(j, k):
            o = np.zeros((self.h, self.w), np.uint8); r, c = j["j0"] - self.j0, j["i0"] - self.i0; o[r:r + j["h"], c:c + j["w"]] = un(j, k); return o
        self.deck = np.stack([put(j, "kinds") == 5 for _, j, _ in J]); self.kind = np.stack([put(m, "kinds") if m else put(j, "kinds") for _, j, m in J])


def rims(deck):
    """deck (maps, h, w) -> the squares MOST maps call deck, the edges where they part by RIM or less, and what is left to tell"""
    from scipy import ndimage as nd
    n = deck.sum(0); core = n > len(deck) / 2; some = (n > 0) & ~core; near = nd.binary_dilation(core, np.ones((3, 3)), iterations=RIM) if core.any() else core; rim = some & near; left = some & ~near
    thin = left & ~nd.binary_opening(left, np.ones((2, 2)))      # (a line a foot wide is nobody's deck to be asked about)
    return core, rim, left & ~thin, thin


# ---------------------------------------------------------------- how high it lies, by the walks' own depth

def surface(G, at, ground):
    """G: the walks' photos (eave_edges.photo); at: (k, 2) squares; ground(k, 2) -> its height, m, nan unknown -> each square's height, m: the layer most of the depth on it shares; nan where under two photos tell"""
    i0, j0 = at.min(0) - 1; w, h = np.ptp(at, axis=0) + 3; ix = np.full((h, w), -1); ix[at[:, 1] - j0, at[:, 0] - i0] = np.arange(len(at)); mid = (at + .5) * FT; z0 = ground(mid); K, N, Z = [], [], []
    for p in G:
        if np.hypot(*(mid - p["C"][:2]).T).min() > REACH or not p["laid"]:
            continue
        A, E = np.meshgrid(p["az"], p["els"], indexing="ij"); f = p["f"]; ok = (f > 0) & (f < REACH) & (E < 0); f, a, e = f[ok], A[ok], E[ok]; X = p["C"] + f[:, None] * np.c_[np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)]; c = np.floor(X[:, :2] / FT).astype(int) - [i0, j0]; ok = (c >= 0).all(1) & (c < [w, h]).all(1); k = np.full(len(X), -1); k[ok] = ix[c[ok, 1], c[ok, 0]]; ok = k >= 0; k, z = k[ok], X[ok, 2]; g = z0[k]; ok = np.isnan(g) | (np.abs(z - g) < OFF_GROUND); k, z = k[ok], z[ok]
        if len(k):
            u, v, n = np.unique(k * 100000 + np.floor(z / LAYER).astype(int) + 50000, return_inverse=True, return_counts=True); K.append(u); N.append(np.minimum(n, 8)); Z.append(np.bincount(v.ravel(), z) / n)
    out = np.full(len(at), np.nan)
    if K:
        K, N, Z = (np.concatenate(v) for v in (K, N, Z)); u, v = np.unique(K, return_inverse=True); v = v.ravel(); n, m, z = np.bincount(v, N), np.bincount(v), np.bincount(v, N * Z)
        j = np.minimum(np.searchsorted(u, u + 1), len(u) - 1); up = u[j] == u + 1; n2, m2, z2 = n + up * n[j], np.maximum(m, up * m[j]), z + up * z[j]; s = u // 100000      # (a surface that lies on the line between two layers is in both)
        o = np.lexsort((n2, s)); o = o[m2[o] >= PICTURES]; last = np.flatnonzero(np.r_[s[o][1:] != s[o][:-1], True]) if len(o) else o; o = o[last]; out[s[o]] = z2[o] / n2[o]
    # a square nobody tells, and one a chair stood on, take their neighbours' middle
    from scipy.spatial import cKDTree
    T = cKDTree(at); q = T.query_ball_point(at, 1.5); med = np.array([np.nanmedian(out[k]) if np.isfinite(out[k]).sum() >= 2 else np.nan for k in q]); return np.where(np.isfinite(out) & ~(np.abs(out - med) > .5 * FT), out, med)


def patches(at, cls, z, small):
    """Squares (k, 2) of one class each, their heights; small: those already answered `part one, part another` -> [indices of one place]"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    if not len(at):
        return [], 0, 0
    q = cKDTree(at).query_pairs(2, p=np.inf, output_type="ndarray"); q = q[(cls[q[:, 0]] == cls[q[:, 1]]) & ~(np.abs(z[q[:, 0]] - z[q[:, 1]]) > FLOORS * FT)]; _, l = connected_components(coo_matrix((np.ones(len(q)), q.T), (len(at),) * 2), False); out, tiny, sq = [], 0, 0  # noqa: E741
    for g in range(l.max() + 1):
        k = np.flatnonzero(l == g)
        if len(k) < SMALL:
            tiny += 1; sq += len(k); continue
        p = at[k] - at[k].mean(0); _, _, V = np.linalg.svd(p, full_matrices=False); t = p @ V[0]; n = math.ceil((np.ptp(t) + 1) / (8 if small[k].mean() > .5 else LONG)); cut = np.minimum(((t - t.min()) / (np.ptp(t) + 1e-6) * n).astype(int), n - 1); parts = [k[cut == c] for c in range(n)]; out.append([v for v in parts if len(v) >= SMALL])
    return [v for v in out if v], tiny, sq


# ---------------------------------------------------------------- on a photo

def border(sq):
    """The squares' edge as closed loops of the middles of its feet (so that stairs of squares are a slanting line) -> [(k, 2) ft]"""
    S = set(map(tuple, sq.tolist())); nxt = {}
    for i, j in S:
        for a, b, n in (((i, j), (i + 1, j), (i, j - 1)), ((i + 1, j), (i + 1, j + 1), (i + 1, j)), ((i + 1, j + 1), (i, j + 1), (i, j + 1)), ((i, j + 1), (i, j), (i - 1, j))):
            if n not in S:
                nxt.setdefault(a, []).append(b)
    out = []
    while nxt:
        a = start = next(iter(nxt)); L = []; d = None
        while True:
            b = min(nxt[a], key=lambda q: 0 if d is None else -(d[0] * (q[1] - a[1]) - d[1] * (q[0] - a[0]))) if len(nxt[a]) > 1 else nxt[a][0]; nxt[a].remove(b)
            if not nxt[a]:
                del nxt[a]
            L.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)); d = (b[0] - a[0], b[1] - a[1]); a = b
            if a == start:
                break
        out.append(np.array(L))
    return sorted(out, key=lambda q: -len(q))


def on_photo(p, X):
    """Places on the map -> where in the photo, 0-1 upright, and how far ahead"""
    q = (X - p["C"]) @ p["R"]; z = q[:, 2]; s = np.maximum(z, 1e-6); return np.c_[(q[:, 0] / s * p["lens"][0] + p["lens"][2]) / p["w"], (q[:, 1] / s * p["lens"][1] + p["lens"][3]) / p["h"]], z


def plane_at(d, z):
    """The height at 0 of a plane through the heights near it: the border lies half a foot past the last square's middle, and on a slope that is an inch, which from the phone is half a foot"""
    m = d.mean(0); q = d - m; g = np.linalg.solve(q.T @ q + (.03 * len(d) + 1e-9) * np.eye(2), q.T @ (z - z.mean())); return float(z.mean() - g @ m)


def loops(p, sq, z, move):
    """The place's border on this photo: closed loops, cut where they run behind the phone, and to what lies within a photo's width of the picture"""
    from scipy.spatial import cKDTree
    T = cKDTree(sq + .5); out = []

    def clip(L, d):
        """A loop held to the side where d(point) >= 0"""
        v = [d(q) for q in L]; o = []
        for a, b, x, y in zip(L, np.roll(L, -1, 0), v, v[1:] + v[:1]):
            if x >= 0:
                o.append(a)
            if (x >= 0) != (y >= 0):
                o.append(a + (b - a) * x / (x - y))
        return np.array(o)
    for L in border(sq):
        h = np.array([plane_at(sq[k] + .5 - q, z[k]) for q, k in zip(L, T.query_ball_point(L, 2.6))]); q = (np.c_[L * FT, h + move] - p["C"]) @ p["R"]; q = clip(q, lambda v: v[2] - .3)
        if len(q) < 3:
            continue
        u = np.c_[(q[:, 0] / q[:, 2] * p["lens"][0] + p["lens"][2]) / p["w"], (q[:, 1] / q[:, 2] * p["lens"][1] + p["lens"][3]) / p["h"]]
        for i, s, e in ((0, 1, 1.), (0, -1, 2.), (1, 1, 1.), (1, -1, 2.)):
            u = clip(u, lambda v, i=i, s=s, e=e: s * v[i] + e) if len(u) >= 3 else u
        if len(u) >= 3:
            out.append(u.round(4).tolist())
    return out


def look(p, sq, z, back=False, fair=False):
    """One photo's look at a place -> (how good, 0-1; feet off; how far its own depth moves the outline, m) or the place in NOT of why it is no good. back: the photo from farther back"""
    B = BACK if back else FAIR if fair else NEAR; X = np.c_[(sq + .5) * FT, z]; m = X.mean(0) - p["C"]; r = np.linalg.norm(m) / FT
    if not B["ft"][0] <= r <= B["ft"][1] or m @ p["R"][:, 2] < 0:
        return 0
    down = math.asin(-m[2] / np.linalg.norm(m)); u, a = on_photo(p, X); inn = (a > .3) & (u > 0).all(1) & (u < 1).all(1)
    if math.degrees(down) < B["down"]:
        return 1
    long_ = np.linalg.norm(np.ptp(sq, axis=0) + 1) > 14
    if inn.mean() < (B["inside"] if back or not long_ else B["inside_long"]):
        return 2
    wide = np.ptp(np.clip(u[inn, 0], 0, 1))
    if wide < B["wide"]:
        return 1
    if p["turn"] > TURN or p["thin"] < THIN:
        return 5
    d = X[inn] - p["C"]; rr = np.linalg.norm(d, axis=1); el = np.arcsin(d[:, 2] / rr); da, de = p["az"][1] - p["az"][0], p["els"][1] - p["els"][0]; i = np.round(((np.arctan2(d[:, 0], d[:, 1]) - p["az"][0] + math.pi) % (2 * math.pi) - math.pi) / da).astype(int); j = np.round((el - p["els"][0]) / de).astype(int); ok = (i >= 0) & (j >= 0) & (i < len(p["az"])) & (j < len(p["els"])); f = np.where(ok, p["f"][np.clip(i, 0, len(p["az"]) - 1), np.clip(j, 0, len(p["els"]) - 1)], 0.); told = f > 0; dh = (f - rr) * np.sin(el); close = told & (np.abs(dh) < 1.5 * FT); move = 0.
    if not back and told.mean() < B["told"]:
        return 3
    if close.sum() >= max(3, .4 * told.sum()):
        move = float(np.median(dh[close]))
        if abs(move) > MOVE:
            return 4
    elif not back:
        return 4 if (told & (f > rr - TOL)).sum() > .5 * told.sum() else 3
    d[:, 2] += move; r2 = np.linalg.norm(d, axis=1); tol = np.maximum(TOL, TOL_R * r2); before = (told & (f < r2 - tol)).sum() / max(1, told.sum())
    if before > B["before"] or not back and (np.abs(f - r2) <= tol)[told].mean() < B["on"]:
        return 3
    sharp = (1 - p["turn"] / 60) * min(1, p["thin"]); return inn.mean() * (1 - before) * min(1, wide / (.12 if back else .4)) * (1 if back else min(1, math.sin(down) / .5) * min(1, 12 / r)) * sharp, r, move


def photos_of(G, sq, z):
    """The three photos to show a place on -> [(photo, look)], or why there is none"""
    from collections import Counter
    c = np.r_[(sq.mean(0) + .5) * FT, z.mean()]; P = np.array([p["C"] for p in G]); d = np.linalg.norm(P - c, axis=1) / FT; L = [(G[i], look(G[i], sq, z)) for i in np.flatnonzero(d < NEAR["ft"][1])]; good = [(p, v) for p, v in L if isinstance(v, tuple)]
    if not good:
        L = [(G[i], look(G[i], sq, z, fair=True)) for i in np.flatnonzero(d < FAIR["ft"][1])]; good = [(p, v) for p, v in L if isinstance(v, tuple)]
    if not good:
        n = Counter(v for _, v in L if v); return [], NOT[n.most_common(1)[0][0] if n else 0]
    one = max(good, key=lambda q: q[1][0]); a = one[0]["C"] - c; out = [one]

    def aside(p):
        b = p["C"] - c; t = abs((math.atan2(b[0], b[1]) - math.atan2(a[0], a[1]) + math.pi) % (2 * math.pi) - math.pi); return t > math.radians(30) or np.linalg.norm(b - a) > 6 * FT
    two = [q for q in good if aside(q[0])]
    if two:
        out.append(max(two, key=lambda q: q[1][0] * (1.2 if q[0]["walk"] != one[0]["walk"] else 1)))
    far = [(G[i], look(G[i], sq, z, True)) for i in np.flatnonzero((d > max(BACK["ft"][0], 1.5 * one[1][1])) & (d < BACK["ft"][1]))]; far = [q for q in far if isinstance(q[1], tuple)]
    if far:
        out.append(max(far, key=lambda q: q[1][0]))
    return out, ""


# ---------------------------------------------------------------- the questions

def after(M, sq):
    """What the maps have there, in words, for after the answer. The first map named is today's"""
    r, c = sq[:, 1] - M.j0, sq[:, 0] - M.i0; s = M.deck[:, r, c].mean(1)

    def one(i):
        if s[i] >= .8:
            return "a deck here"
        k = M.kind[i, r, c]; k = k[~np.isin(k, (0, 5, 255))]; k = np.bincount(k).argmax() if len(k) else 0; w = KIND.get(int(k), "nothing it could name"); return f"a deck on part of it, and {w} on the rest" if s[i] > .2 else f"{w} here"
    if len(s) == 1:
        return f"Today's map has {one(0)}."
    return f"Today's map has {one(0)}. The one on trial has {one(1)}." if len(s) == 2 else f"The map was made {len(s)} times over; {int((s >= .5).sum())} of them have a deck here."


def ask(M, G, ground, run, most, answers=None, say=say):
    """-> asks, unseen"""
    core, rim, left, thin = rims(M.deck); U = M.deck.any(0); a, b = M.deck[0], M.deck[-1]; say(f"  Open deck in any of the {len(M.names)} maps: {U.sum()} sq ft; in most of them {core.sum()}. Where they part: {(rim | left | thin).sum()} sq ft, of which {rim.sum()} are the edge of a deck that most have, {RIM} ft wide at most, and {thin.sum()} a line a foot wide: neither is asked.")
    if len(M.names) > 1:
        lost, new = a & ~b, b & ~a; e = rims(np.stack([a, b])); say(f"  {M.names[-1]} against {M.names[0]}: {lost.sum()} sq ft of deck gone and {new.sum()} new; of these {(lost & e[1]).sum()} and {(new & e[1]).sum()} are only the edge of a deck that both have.")
    done, small = np.zeros_like(U), np.zeros_like(U); gone = {x["undo"] for x in (answers or {}).get("answers", []) if x.get("undo")}
    for x in (answers or {}).get("answers", []):
        if x.get("undo") or x["id"] in gone or not x.get("sq"):
            continue
        s = np.array(x["sq"]) - [M.i0, M.j0]; s = s[(s >= 0).all(1) & (s < [M.w, M.h]).all(1)]; again = x["say"] == "mixed" and len(x["sq"]) > 40; (small if again else done)[s[:, 1], s[:, 0]] = True      # (a big place that was two things at once is asked again in smaller parts)
    w = (core | left) & ~done; say(f"  Told by the owner already: {(U & done).sum()} sq ft, not asked again.") if done.any() else None; r, c = np.nonzero(w); at = np.c_[c + M.i0, r + M.j0]
    if not len(at):
        say("  Nothing is left to ask."); return [], []
    z = surface(G, at, ground); D = left[r, c]; P, tiny, tsq = patches(at, D.astype(int), z, small[r, c]); say(f"  How high it lies: known by the walks' own depth on {np.isfinite(z).sum()} of {len(at)} sq ft. {sum(map(len, P))} places; {tiny} more of under {SMALL} sq ft ({tsq} in all) are not asked."); good, unseen, why = [], [], {}

    def none(k, s):
        unseen.append({"sq": at[k].tolist(), "why": s}); why[s] = why.get(s, 0) + 1
    for n, parts in enumerate(P):
        for k in parts:
            t = np.isfinite(z[k])
            if t.mean() < .3 or t.sum() < 4:
                none(k, "the walks' depth does not say how high it lies"); continue
            h = z[k].copy(); h[~t] = [plane_at(at[k][t] - q, z[k][t]) for q in at[k][~t]] if t.sum() >= 12 and t.mean() < .95 else np.nanmedian(z[k]); h = np.clip(h, np.nanmin(z[k]) - .5 * FT, np.nanmax(z[k]) + .5 * FT); s, no = photos_of(G, at[k], h)
            if not s:
                none(k, no); continue
            good.append((len(k) * (1 if D[k].mean() > .5 else .25) * (.3 + .7 * s[0][1][0]), n, k, h, s))
    good.sort(key=lambda q: -q[0]); asks, of, over = [], {}, 0
    for _, n, k, h, s in good:
        if len(asks) >= most or of.get(n, 0) >= PARTS:
            over += 1; continue
        of[n] = of.get(n, 0) + 1; asks.append({"id": f"{run}-{len(asks) + 1}-{zlib.crc32(np.array(at[k], int).tobytes()):08x}",      # (its squares are in the id: a batch made twice under one name must not take an older place's answer for a new one's)
                     "kind": "floor", "part": bool(D[k].mean() > .5), "sq": at[k].tolist(), "up": [round(float(v), 3) for v in h], "after": after(M, at[k]),
                     "photos": [{"walk": p["walk"], "key": p["name"], "cam": [round(float(v), 6) for v in (*p["C"], *p["R"].ravel(), *p["lens"], p["w"], p["h"])], "out": loops(p, at[k], h, v[2]), "ft": round(v[1], 1), "far": bool(v[1] > 15 and i == len(s) - 1 and i > 0)} for i, (p, v) in enumerate(s)]})
    sq = lambda f: sum(len(q["sq"]) for q in asks if f(q)); sh = [q["photos"][0]["ft"] for q in asks]; say(f"  ASKED: {len(asks)} places, {sq(lambda q: q['part'])} sq ft where the maps part and {sq(lambda q: not q['part'])} where most agree; {over} more wait for another batch. " + (f"The best photo of each from {min(sh):.0f} to {max(sh):.0f} ft; {sum(len(q['photos']) > 1 for q in asks)} have more than one, from {len({p['walk'] for q in asks for p in q['photos']})} walks; moved by the photo's own depth " + " / ".join(f"{abs(v) / IN:.1f}" for v in np.percentile([abs(g[4][0][1][2]) for g in good], (50, 80))) + " in (50 / 80 in 100)." if asks else "")); say("  NOT SEEN WELL ENOUGH, so not asked: " + (f"{len(unseen)} places, {sum(len(q['sq']) for q in unseen)} sq ft: " + ", ".join(f"{n} {s}" for s, n in sorted(why.items(), key=lambda q: -q[1])) if unseen else "none") + ".")
    return asks, unseen


def ready(G, walk, sizes):
    """Each photo's walk, how fast the phone was turning (degrees a second, by the photos beside it), and its file's size beside its neighbours'"""
    t = np.array([p["t"] for p in G]); s = np.asarray(sizes, float)
    for i, p in enumerate(G):
        v = [math.degrees(math.acos(np.clip((np.trace(p["R"].T @ G[j]["R"]) - 1) / 2, -1, 1))) / abs(t[i] - t[j]) for j in (i - 1, i + 1) if 0 <= j < len(G) and .05 < abs(t[i] - t[j]) < 2.5]; p.update(walk=walk, turn=float(np.mean(v)) if v else 15., thin=float(s[i] / max(1, np.median(s[max(0, i - 4):i + 5]))))
    return G


def run(out, lot, name, graph, maps, walks, answers=None, most=12, say=say):
    import eave_edges as EE
    import sky_open as SO
    t0 = time.time(); M = Maps(maps); cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); up, have = SO.offsets_of([(r, p) for r, p, _ in walks], lambda e, n: np.full(len(e), np.nan), cut)      # (no lidar: a ground that knows nothing)
    G = []
    say(f"PLACES TO ASK THE OWNER ABOUT, lot {lot}: maps {' '.join(M.names)}, {len(walks)} walks.")
    for (raw, photos, grids), o in zip(walks, up):
        g, s = EE.read(raw, photos, grids, o[0] if o else 0.); w = os.path.basename(os.path.normpath(raw)).replace("raw-", ""); g = [p for p in g if p["laid"] and not p["smooth"]] if o else []; G += ready(g, w, [os.path.getsize(os.path.join(photos, p["name"])) for p in g]); cut(f"  walk {w}: {len(g)} photos laid, with a depth of their own." if g else f"  walk {w}: none of its photos can be used: {s if o else 'its height is not known'}.")
    if not G:
        raise SystemExit("no photo of any walk can be used: nothing asked")
    sq, h = SO.squares_of(*have); from_ = __import__("scipy.spatial", fromlist=["x"]).cKDTree((sq + .5) * SO.SQ_M)

    def ground(q):
        d, i = from_.query(q); return np.where(d < 10 * FT, h[i], np.nan)
    asks, unseen = ask(M, G, ground, name, most, answers, cut)
    json.dump({"v": 1, "lot": lot, "run": name, "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "graph": graph, "cellM": FT, "maps": M.names, "asks": asks, "unseen": unseen}, open(out, "w")); say(f"  {os.path.getsize(out) / 1e3:.0f} KB, {time.time() - t0:.0f} s."); return asks


# ---------------------------------------------------------------- the self-test: a made-up yard, its photos cast, never drawn but as a phone's depth

def made_yard(slope=0., up=0., post=False, patch=(0, 0, 10, 8)):
    """Ground (rising east by slope) with one patch on it, `up` ft over it -> eave_edges.cast's yard, and its true surface height at (x, y), m"""
    import eave_edges as EE
    x0, y0, x1, y1 = patch; g = lambda x: 12 + slope * x  # noqa: E731
    Q = [(EE.quad((-60, -60, g(-60)), (60, -60, g(60)), (60, 60, g(60)), (-60, 60, g(-60))), 5, 5), (EE.quad((x0, y0, g(x0) + up + .01), (x1, y0, g(x1) + up + .01), (x1, y1, g(x1) + up + .01), (x0, y1, g(x0) + up + .01)), 6, 8)]
    if up:
        Q += [(EE.quad((a, b, g(a)), (c, d, g(c)), (c, d, g(c) + up), (a, b, g(a) + up)), 6, 7 + 2) for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0))]
    if post:                                    # (a hedge 5 ft high before it, all round but to the west)
        Q += [(EE.quad((a, b, g(a)), (c, d, g(c)), (c, d, g(c) + 5), (a, b, g(a) + 5)), 2, 9) for a, b, c, d in ((x0 - 3, y0 - 3, x1 + 3, y0 - 3), (x1 + 3, y0 - 3, x1 + 3, y1 + 3), (x1 + 3, y1 + 3, x0 - 3, y1 + 3))]
    return dict(Q=Q, E=[], T=np.zeros((0, 5))), lambda x: (g(x / FT) + up) * FT


def made_walk(Y, seed, n=70, slope=0., off=2.5, far=(9, 24), holes=.3, noise=.012, mid=(5, 4)):
    """A walk round `mid` (ft) looking in, laid some inches off -> photos as eave_edges.read gives them, each with its true place"""
    import eave_edges as EE
    g = np.random.default_rng(seed); G = []; d = g.normal(0, off * IN, 3); d[2] *= .6
    for i in range(n):
        a = 2 * math.pi * i / n; r = far[0] + (far[1] - far[0]) * (i % 9) / 8; x, y = mid[0] + r * math.cos(a), mid[1] + r * math.sin(a); C = np.array([x, y, 12 + slope * x + 5]) * FT; v = np.array([mid[0] + g.normal(0, 1.5), mid[1] + g.normal(0, 1.5), 12 + slope * 5 + 1.]) * FT - C; yaw, p = math.atan2(v[0], v[1]), math.asin(v[2] / np.linalg.norm(v)); f = np.array([math.sin(yaw) * math.cos(p), math.cos(yaw) * math.cos(p), math.sin(p)]); q = np.array([math.cos(yaw), -math.sin(yaw), 0]); R = np.stack([q, np.cross(f, q), f], 1)
        z, l, _ = EE.cast(Y, C, R); F = np.where((z < 20) & (g.uniform(0, 1, z.shape) > holes), z * (1 + noise * g.standard_normal(z.shape)), 0).astype(np.float32); p = EE.photo(C + d, R, EE.LENS, EE.PW, EE.PH, F, l, 2. * i, f"key-{i:04d}.jpg"); p.update(true=C, F=F, L=l); G.append(p)  # noqa: E741
    return ready(G, str(seed), np.full(n, 1e5))


def off_border(p, out, patch, top, slope):
    """How far the outline drawn on this photo lies from the patch's true border, asked where the photo truly was, on the true surface -> inches"""
    u = np.concatenate([np.array(v) for v in out]); u = u[((u > 0) & (u < 1)).all(1)]; d = np.c_[(u[:, 0] * p["w"] - p["lens"][2]) / p["lens"][0], (u[:, 1] * p["h"] - p["lens"][3]) / p["lens"][1], np.ones(len(u))] @ p["R"].T; C = p["true"]; t = (top(C[0]) - C[2]) / (d[:, 2] - slope * d[:, 0]); X = (C + t[:, None] * d)[:, :2] / FT; x0, y0, x1, y1 = patch
    q = np.maximum(np.abs(X - [(x0 + x1) / 2, (y0 + y1) / 2]) - [(x1 - x0) / 2, (y1 - y0) / 2], -99); return np.abs(np.where((q > 0).any(1), np.linalg.norm(np.maximum(q, 0), axis=1), q.max(1))) * 12


def folder(d, name, deck, box=(-20, -20, 60, 40), other=1):
    """A made-up map's folder: deck, a list of (i0, j0, i1, j1)"""
    z = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes())).decode(); os.makedirs(os.path.join(d, name)); k = np.zeros((box[3], box[2])); s = np.full_like(k, other)  # noqa: E731
    for i0, j0, i1, j1 in deck:
        k[j0 - box[1]:j1 - box[1], i0 - box[0]:i1 - box[0]] = 5
    h = dict(cellM=FT, i0=box[0], j0=box[1], w=box[2], h=box[3]); json.dump(dict(h, kinds=z(k)), open(os.path.join(d, name, "structures.json"), "w")); json.dump(dict(h, kinds=z(np.where(k == 5, 5, s))), open(os.path.join(d, name, "surfaces-map.json"), "w")); return name, os.path.join(d, name)


def selftest(which="", say=say):
    import tempfile
    t0 = time.time(); quiet = lambda s: None; res = []; P = (0, 0, 10, 8)  # noqa: E731
    with tempfile.TemporaryDirectory(prefix="ask-") as d:
        one = Maps([folder(d, "m", [P])]); wide = Maps([folder(d, "a", [P]), folder(d, "b", [(-1, 0, 12, 8)])]); extra = Maps([folder(d, "c", [P]), folder(d, "e", [P, (18, 0, 26, 8)])]); two = Maps([folder(d, f"n{i}", [P] if i < 3 else []) for i in range(8)])
    for what, slope, up in (("level ground", 0., 0.), ("a slope of 20%", .2, 0.), ("boards 2 ft up", 0., 2.), ("boards 2 ft up on the slope", .2, 2.)):
        Y, top = made_yard(slope, up); g = lambda q, s=slope: (12 + s * q[:, 0] / FT) * FT; v = []  # noqa: E731
        for seed in (3, 5, 7, 9):
            G = made_walk(Y, seed, slope=slope) + made_walk(Y, seed + 1, slope=slope); A, un_ = ask(one, G, g, "t", 9, say=quiet); assert len(A) == 1 and not un_ and len(A[0]["photos"]) == 3 and A[0]["photos"][-1]["far"], (what, len(A), un_); v += [off_border(next(p for p in G if p["walk"] == q["walk"] and p["name"] == q["key"]), q["out"], P, top, slope) for q in A[0]["photos"][:2]]
        a, b = np.percentile(np.concatenate(v), (50, 80)); res.append(f"{what} {a:.1f} / {b:.1f}"); assert a < 5 and b < 10, (what, a, b)
        if up == 2 and not slope:                # the same drawn at the ground's own height, as a map that thinks it lawn would have it
            q = A[0]["photos"][0]; p = next(p for p in G if p["walk"] == q["walk"] and p["name"] == q["key"]); w = np.percentile(off_border(p, loops(p, np.array(A[0]["sq"]), np.full(len(A[0]["sq"]), 12 * FT), 0.), P, top, slope), 50); assert w > 12, ("the outline at the map's height should be far off", w); res.append(f"(at the ground's height instead {w:.0f})")
    # a hedge before it on three sides: only the photos from the open side are shown, and none when nobody walked there
    Y, top = made_yard(post=True); g = lambda q: np.full(len(q), 12 * FT); G = made_walk(Y, 5); A, _ = ask(one, G, g, "t", 9, say=quiet); near = [q for a in A for q in a["photos"] if not q["far"]]; assert near and all(q["cam"][0] < 1 * FT for q in near), [q["cam"][:2] for q in near]  # noqa: E731
    A, u = ask(one, [p for p in G if p["C"][0] > 13.2 * FT], g, "t", 9, say=quiet); assert not A and len(u) == 1 and u[0]["why"], (len(A), u)
    # a deck a foot or two wider in one map is no question; one that only one map has is, apart from the one both have, and first
    Y, _ = made_yard(); G = made_walk(Y, 6) + made_walk(Y, 7); L = []; A, _ = ask(wide, G, g, "t", 9, say=L.append); assert len(A) == 1 and not A[0]["part"] and len(A[0]["sq"]) == 80 and any("0 sq ft of deck gone and 24 new; of these 0 and 24 are only the edge" in s for s in L), (len(A), L)
    A, u = ask(extra, G + made_walk(Y, 8, mid=(22, 4)), g, "t", 9, say=quiet); assert A and any(a["part"] and "The one on trial has a deck here" in a["after"] and "Today's map has lawn here" in a["after"] for a in A), ([(a["part"], len(a["sq"]), a["after"]) for a in A], u)
    A, _ = ask(two, G, g, "t", 9, say=quiet); assert len(A) == 1 and A[0]["after"] == "The map was made 8 times over; 3 of them have a deck here."
    # what was answered is not asked again; what was two things at once is, in smaller parts; what was taken back is
    was = lambda s, *m: {"answers": [{"id": "x", "say": s, "sq": A[0]["sq"]}, *m]}; assert not ask(two, G, g, "t", 9, was("lawn"), quiet)[0] and not ask(two, G, g, "t", 9, was("outline"), quiet)[0]; b = ask(two, G, g, "t", 9, was("mixed"), quiet)[0]; assert len(b) == 2 and max(len(q["sq"]) for q in b) <= 48; assert len(ask(two, G, g, "t", 9, was("lawn", {"id": "y", "undo": "x"}), quiet)[0]) == 1  # noqa: E731
    # a photo taken while the phone swung round, or a file far smaller than its neighbours', is not shown
    k = {q["key"] for q in b[0]["photos"]}; [p.update(turn=80.) for p in G if p["name"] in k]; assert not k & {q["key"] for q in ask(two, G, g, "t", 9, say=quiet)[0][0]["photos"]}; assert len(border(np.array([(i, j) for i in range(3) for j in range(3) if (i, j) != (1, 1)]))) == 2, "a hole has a border of its own"
    if which == "whole":
        on_files(say)
    say(f"eyes_ask: ok ({time.time() - t0:.0f} s); the outline off the true border, in, 50 / 80 in 100: " + "; ".join(res))


def drawn(p, corners):
    """A photo of level ground with one coloured patch on it, as the camera truly saw it"""
    import cv2
    w, h = p["w"], p["h"]; im = np.full((h, w, 3), (120, 170, 110), np.uint8); up = np.array([0, 0, 1.]) @ p["R"]; y, x = np.mgrid[0:h, 0:w]; im[((x - p["lens"][2]) / p["lens"][0] * up[0] + (y - p["lens"][3]) / p["lens"][1] * up[1] + up[2]) > 0] = (235, 200, 160); im = np.clip(im + np.random.default_rng(1).normal(0, 8, im.shape), 0, 255).astype(np.uint8); q = (corners - p["true"]) @ p["R"]; o = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        if a[2] > .1:
            o.append(a)
        if (a[2] > .1) != (b[2] > .1):
            o.append(a + (b - a) * (a[2] - .1) / (a[2] - b[2]))
    m = np.zeros((h, w), np.uint8)
    if len(o) > 2:
        o = np.array(o); cv2.fillPoly(m, [np.round(np.c_[o[:, 0] / o[:, 2] * p["lens"][0] + p["lens"][2], o[:, 1] / o[:, 2] * p["lens"][1] + p["lens"][3]]).clip(-9e3, 9e3).astype(np.int32)], 1); im[m > 0] = (60, 90, 150)
    return im, m


def on_files(say, d=None):
    """The whole of `run` on files as the store leaves them: two walks laid on the map, each with a turn, a shift, a size and a height of its own, their photos drawn; the outline has to lie on the patch in the picture. d: where to leave it all (the page's own test shows it) -> that folder"""
    import shutil
    import tempfile

    import cv2
    import edges_yard as EY
    d0 = d or tempfile.mkdtemp(prefix="ask-"); P = (0, 0, 10, 8); Y, _ = made_yard(); g = np.random.default_rng(2); W = []; seen = {}; up = 200.; corners = np.array([[a, b, 12.01] for a, b in ((0, 0), (10, 0), (10, 8), (0, 8))]) * FT; tool = __import__("eave_edges")
    for name, seed, at in (("1000000000001", 3, (.8, 4., -9., 1.03, 1.7)), ("1000000000002", 4, (-2.1, -6., 3., .97, -.6))):
        G = made_walk(Y, seed, n=70); pics = [drawn(p, corners) for p in G]; EY_ = [dict(im=cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (288, 640)), lab=np.zeros((128, 72), np.uint8), C=(p["C"] + [0, 0, up]) / FT, R=p["R"].T, t=p["t"]) for (i, _), p in zip(pics, G)]
        raw = EY.on_disk(d0, name, EY_, (0., 0., 12 + up / FT, -20., 20.), at, 0., False, up + 12 * FT); mend = os.path.join(d0, f"mend-{name}"); os.makedirs(mend); ks = json.load(open(f"{raw}/keys-0000.json"))
        for k, p, (im, m) in zip(ks, G, pics):
            n = k["name"][:-4]; F = np.where(p["F"] > 0, p["F"] / at[3], 0); np.r_[tool.NX, tool.NY, np.round(1000 * F).ravel(), np.where(F > 0, 200, 0).ravel()].astype("<u2").tofile(f"{mend}/{n}.rdepth"); shutil.copy(f"{raw}/{n}.sem", mend); cv2.imwrite(f"{raw}/{n}.jpg", cv2.resize(im, (k["w"], k["h"])), [cv2.IMWRITE_JPEG_QUALITY, 88]); seen[name, k["name"]] = m
        shutil.copy(f"{raw}/keys-0000.json", mend); W.append((raw, raw, mend))
    a, b = folder(d0, "a", [P]), folder(d0, "b", []); log = []; out = f"{d0}/questions.json"; asks = run(out, "second", "xx1", "g1", [a, b], W, None, 9, lambda s: (log.append(s), say("    " + s))); J = json.load(open(out)); assert len(asks) == 1 and J["asks"][0]["part"] and len(J["asks"][0]["photos"]) >= 2 and J["asks"][0]["after"] == "Today's map has a deck here. The one on trial has lawn here.", J["asks"]
    assert all(len(s) < 890 for s in log) and not __import__("re").search(r"key-|\d\.\d{4}", "\n".join(log)); res = []
    for q in J["asks"][0]["photos"]:
        m = seen[q["walk"], q["key"]]; o = np.zeros_like(m); [cv2.fillPoly(o, [np.round(np.array(l) * [m.shape[1], m.shape[0]]).clip(-9e3, 9e3).astype(np.int32)], 1) for l in q["out"]]; res.append((o & m).sum() / (o | m).sum())  # noqa: E741
    assert min(res) > .7 and np.median(res) > .75, ("the outline does not lie on the patch in the picture", res); say(f"  on files: the outline and the patch in the drawn photos share {', '.join(f'{100 * v:.0f}' for v in res)} in 100 of what either covers")
    if not d:
        shutil.rmtree(d0)
    return d0


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest(*a[1:2])
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("do", choices=["ask"]); p.add_argument("out"); p.add_argument("--map", action="append", required=True); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--answers"); p.add_argument("--most", type=int, default=12)
    for k in ("lot", "run", "graph"):
        p.add_argument(f"--{k}", required=True)
    v = p.parse_args(a); run(v.out, v.lot, v.run, v.graph, [m.split("=", 1) for m in v.map], v.walk, json.load(open(v.answers)) if v.answers and os.path.exists(v.answers) else None, v.most)


if __name__ == "__main__":
    main(sys.argv[1:])
