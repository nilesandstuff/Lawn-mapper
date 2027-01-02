#!/usr/bin/env python3
"""
DO THE WALKS' NEAR LOOKS STAND NEARER THE WALLS THAN THE 3D FILE'S DOTS, AND WHERE IS THAT LOST (core session, 2027-01-01; the rule, written before any run: docs/TWIN-TUNING.md 6.124). Bench only, the second lot only: a print, no map changes by it.

    python -I scan/tools/wall_looks.py read <clean.npz> <twin-map.json> <the six walks' made map> <the five older walks' made map> [--sheet <folder>] [--best <file>] [<name>=<any made map> ..]
    python -I scan/tools/wall_looks.py --selftest [whole]                                    made-up yards, wall_looks_yard.py

THE TWIN SAYS ONLY WHERE TO LOOK: each foot of wall it may judge (held_twin.py), in pieces of 4 ft and whole. Nothing is taken out of any distance: no wall's middle, no shift of a walk or of the lot.
THE WATCH: surfaces.py with the study word `wall-looks` hands over every cell it takes for built, photo by photo, and each is followed through the map's own rules to its dot in the 3D file, or to the step where it stays behind: by that code and no second telling of it. With the word the map is the same to the byte.
(a) is the near looks, one vote a photo a 3 in step along the wall; (b) the dots the file kept; between them one step at a time. NOTHING IS DROPPED OR MOVED. MIND (6.124 (13)): (a) takes 16 ft as the phone READ it and the NEAREST wall, and is not sha7's near looks; two_numbers() at the end asks by the sight line. The walk kept unread is refused by name here as well. Log: counts, inches, shares.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import pine_trail as PT  # noqa: E402

FT, IN = .3048, .0254
NEVER = PT.NEVER
SIX = PT.SIX                               # the newest first
NOT_BUILT = (1, 3, 6, 9, 10)               # surfaces.py NOT_BUILT: the phone's own labels that speak against a building (sky, tree, terrain, car, person); held to it by the self-test
NEAR_M, MID_M = 5.0, 8.0                   # surfaces.py BUILT_MAX_M, FILL_M: 16.4 ft, 26 ft; past that, to the 39 ft the map asks
LOW = (.5 * FT, 6.5 * FT)                  # the band of the near looks
STEP_M = .0762                             # a photo's vote, along the wall; and the file's cube
REACH, WINDOW, MOVED = 60., 36., 12.       # in: who belongs to a wall; what is asked of it; how far the window is moved to see whether it pulls
PIECE = 4                                  # ft along a wall
VOTES, PHOTOS, DOTS = 12, 4, 30            # a piece is told by so many votes of so many photos, and by so many dots
LEAST = 2.                                 # in at 80 between (a) and (b): under it there is nothing to win, whatever the ratio
PIECES, FACES = 20, 8                      # the word wants so many pieces told at every step, on so many walls
HALF, BAD, CLOSED = .50, .80, .80          # (a) at 80 over (b): at most, its bad end, and from here "no nearer"
CLEAR = .60                                # (a) at 80 over what haze alone gives in the same pieces
SHIFTED = .65                              # the same ratio with the window moved, either way
MOST, LED = .50, 60                        # one step undone FROM THE FILE'S END wins back half of it, and wins the most in so many of 100 drawings of the walls
SAME = .75                                 # another step undone that wins so much of what the first one wins holds the same bad looks: neither is named alone
PAGE = .25                                 # only confirmed dots leave at most this much of what lies between (a) and (b): the page has it
SHA7 = (-.6, 3.1)                          # S12 shapes sha7, the five older walks, whole walls from under 16 ft: the middle and the root mean square, the worst wall left out
LIKE = (2.5, 5.5)                          # mine may stand so far from that middle, and be so large at most
TIMES, KEEP = 400, .90
MISS, PLACED = .15, .60                    # (13): a photo's place is known if its cells miss it by so much (m) at most in the middle; so much of the cells must have one
CELL = np.dtype([("w", "u1"), ("pic", "u4"), ("x", "f4"), ("z", "f4"), ("h", "f4"), ("r", "f4"), ("kind", "u1"), ("q", "u1"), ("fill", "u1"), ("phone", "u1"), ("out", "u1"), ("cube", "u4"), ("row", "i4")])
GROUPS = ("the names let in", "the range", "the height band", "one vote a photo", "one dot a 3 in cube of its walk", "the map's rules after that", "one dot a cube over the walks")
NEXT = {
    GROUPS[0]: "the things let in beside walls (floors, railings, roofs from under, what the phone's own label speaks against) are told apart in the file, by a mark of their own, off by default",
    GROUPS[1]: "how far off a dot was seen is written beside it, and a far one is drawn less sure, off by default; what no nearer look saw stays as it is",
    GROUPS[2]: "nothing is built: what stands nearer low down than high up is no fault of the file. The walls' upper parts are looked into first",
    GROUPS[3]: "a dot is drawn by how many photos stand behind it, off by default: a photo that stood long before a wall no longer outweighs the others",
    GROUPS[4]: "the dot of a cube is chosen by its looks (the place most photos have, in the cubes one behind another), off by default",
    GROUPS[5]: "the one rule among them is found by its own count, and turned back in a trial map",
    GROUPS[6]: "the dot of a cube several walks share is chosen by its looks, off by default",
}


def say(s):
    print(s[:889], flush=True)


class Watch(PT.Watch):
    """What surfaces.py hands over of its built cells, walk by walk; it keeps and never answers"""

    def __init__(s):
        super().__init__(); s.names = True

    def _walk(s, d):
        n = re.search(r"\d{10,}", os.path.basename(os.path.normpath(d))); n = n.group(0) if n else os.path.basename(os.path.normpath(d))
        if n == NEVER:
            raise SystemExit("the walk kept unread was handed in: nothing is read")
        assert n not in [w["id"] for w in s.W], "a walk came twice"
        s.W.append(dict(id=n, d=d, photos=0, high=0, placed=False)); s.cells = []

    def photo(s, d, pic, *a):
        if not s.W or s.W[-1]["d"] != d:
            s._walk(d)
        s.W[-1]["photos"] += 1

    def placed(s, m, P, hgt, dist, rgb, high):
        s.W[-1]["high"] += int(high)      # (a photo from under 1 ft or over 8 ft up gives no dot, and no look here)

    def looks_at(s, t, phone):
        """One photo's cells as they go to the 3D file (surfaces.py CLOUD_CELLS), before one a cube is kept; phone: the phone's own label of each"""
        i = np.flatnonzero(t[2] == 2); R = np.zeros(len(i), CELL); p = t[0][i].astype(np.float64); R["w"] = len(s.W) - 1; R["pic"] = t[7][i]; R["x"], R["h"], R["z"] = t[0][i].T
        R["r"] = np.linalg.norm(np.c_[p[:, 0], p[:, 1] + t[5][i], p[:, 2]] - t[6][i], axis=1); R["kind"], R["q"], R["fill"] = t[1][i], t[4][i], t[8][i]; R["phone"] = np.isin(phone[i], NOT_BUILT); R["row"] = -1; s.cells.append(R)

    def on_map(s, d, in_place, to):
        if not s.W or s.W[-1]["d"] != d:
            s._walk(d)
        C = np.concatenate(s.cells) if s.cells else np.zeros(0, CELL); s.cells = []; s.W[-1]["placed"] = bool(in_place); s.C.append(C); s.EN.append(tuple(np.asarray(v, np.float64) for v in to(C["x"].astype(np.float64), C["z"].astype(np.float64))))

    def thinned(s, t, vox):
        C = s.C[-1]
        if t is None:
            C["out"] = 1; s.W[-1]["t"] = None; return
        v = np.floor(np.c_[C["x"], C["h"], C["z"]] / vox).astype(np.int64) + (1 << 20); C["cube"] = np.unique((v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2], return_inverse=True)[1].ravel() if len(C) else 0
        C["out"] = PT._rows(PT._key(C["pic"], C["x"], C["z"]), PT._key(t[7], t[0][:, 0], t[0][:, 2])) < 0

    def squares(s, *a):
        pass

    def keep(s, path, walks, kinds):
        """Beside the 3D file: wall-looks.npz"""
        at, n = 0, {}
        s.still("left at the file's door", walks)
        for w in walks:
            n[w["name"]] = int(np.isin(w["used"], (2, 3)).sum()); K = PT._key(w["pic"], w["e"], w["n"])
            for q, mine in enumerate(s.W):
                if mine.get("t") and mine["t"][0] == w["name"]:
                    C = s.C[q]; _, i, k = mine["t"]; on = C["out"][i] == 0; C["row"][i[on]] = at + PT._rows(k[on], K)
            at += len(K)
        doc = dict(steps=s.steps, built=n, walks=[{k: v for k, v in w.items() if k not in ("d", "t")} for w in s.W]); C = np.concatenate(s.C) if s.C else np.zeros(0, CELL)
        np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(path)), "wall-looks.npz"), doc=json.dumps(doc), e=np.concatenate([a for a, _ in s.EN]).astype(np.float32) if s.EN else np.zeros(0, "f4"), n=np.concatenate([b for _, b in s.EN]).astype(np.float32) if s.EN else np.zeros(0, "f4"), **{k: C[k] for k in CELL.names if k not in ("x", "z")})


# ---------------------------------------------------------------- the twin's walls, and what stands before them

class Feet:
    """The feet of wall the clean twin may judge, in pieces of 4 ft"""

    def __init__(s, clean, tie):
        import held_twin as HT
        import tune_clean as TC
        W, _ = HT.walls_twin(clean, tie); s.T = TC.Clean(clean); s.M = np.array(json.load(open(tie))["M"], float).reshape(4, 4); s.B = np.linalg.inv(s.M); F, C, G = s.T.T["f"], s.T.T["c"], s.T.T.get("g"); SQ = s.SQ = TC.SQ
        g = np.flatnonzero((G["kind"] == TC.GROUND) & np.isin(G["prov"], (1, 2, 3))) if G is not None else np.zeros(0, int); ground = TC.ground_lookup(np.stack([(G["ix"][g] + .5) * SQ, (G["iz"][g] + .5) * SQ], 1), G["y"][g], 3 * FT) if len(g) else lambda q: np.full(len(q), np.nan)
        s.n = len(W["face"]); s.faces = np.unique(W["face"]); s.piece, s.foot_y, s.size, s.turn = {}, {}, [], []
        for f in s.faces:
            Q = W["Q"][W["face"] == f]; z = (s.M[:3, :3] @ F["centre"][f] + s.M[:3, 3])[2]; P = np.c_[Q, np.full(len(Q), z)] @ s.B[:3, :3].T + s.B[:3, 3]; cu = np.unique(np.clip(np.floor(((P - F["centre"][f]) @ F["along"][f] + F["half_l"][f]) / SQ).astype(int), 0, F["nu"][f] - 1))
            p = np.full(F["nu"][f], -1); y = np.full(F["nu"][f], np.nan); a = slice(s.T._cells[f], s.T._cells[f + 1]); v, n = np.unique((cu - cu[0]) // PIECE, return_inverse=True); p[cu] = len(s.size) + n.ravel(); s.size += np.bincount(n.ravel()).tolist(); s.turn += [int(f)] * len(v)
            for c in cu:      # (held_twin.py's own way of saying where the ground is at a foot of wall)
                k = (C["cu"][a] == c) & np.isin(C["state"][a], (TC.FACE, TC.NOJUDGE, TC.HIDDEN)); at = TC.place_of(F, f, (c + .5) * SQ, (C["cv"][a][k] + .5) * SQ); g0 = ground(at[:1, [0, 2]])[0]; y[c] = g0 if np.isfinite(g0) else at[:, 1].min() - SQ / 2
            s.piece[f], s.foot_y[f] = p, y
        s.size, s.turn = np.array(s.size), np.array(s.turn)

    def before(s, e, n, h):
        """Things at e, n of the map and h over the ground -> the piece of wall each stands before or behind, the nearest within 60 in (-1: none), how far off the wall as seen (in, + out), and how far along it (m)"""
        import tune_clean as TC
        F, C = s.T.T["f"], s.T.T["c"]; N = len(e); who, d, u0 = np.full(N, -1), np.full(N, np.inf, np.float32), np.zeros(N, np.float32); A = np.linalg.inv(s.M[:2][:, [0, 2]]); H = np.asarray(h, float) / np.cbrt(np.linalg.det(s.M[:3, :3]))
        for f in s.faces:
            y = F["centre"][f][1]; X = np.c_[e - s.M[0, 1] * y - s.M[0, 3], n - s.M[1, 1] * y - s.M[1, 3]] @ A.T; k = np.flatnonzero(((X - F["centre"][f][[0, 2]]) ** 2).sum(1) < (F["half_l"][f] + REACH * IN) ** 2); al = F["along"][f][[0, 2]]
            u = (X[k] - F["centre"][f][[0, 2]]) @ al + F["half_l"][f]; a = np.floor(u / s.SQ).astype(int); ok = (a >= 0) & (a < F["nu"][f]); ok[ok] = s.piece[f][a[ok]] >= 0; k, u, a = k[ok], u[ok], a[ok]
            _, v, w = TC.on_face(F, f, np.c_[X[k, 0], s.foot_y[f][a] + H[k], X[k, 1]]); b = np.floor(v / s.SQ).astype(int); ok = (b >= 0) & (b < F["nv"][f]); k, u, a, b, w = k[ok], u[ok], a[ok], b[ok], w[ok]; c = s.T._cells[f] + a * F["nv"][f] + b
            w = (w - np.clip(w, C["lo"][c], C["hi"][c])) / IN; ok = (C["state"][c] == TC.FACE) & (np.abs(w) < REACH) & (np.abs(w) < np.abs(d[k])); k = k[ok]; who[k], d[k], u0[k] = s.piece[f][a[ok]], w[ok], u[ok]
        return who, d, u0


def peaks(key, x):
    """wall_dots_why.py's PEAK, all at once: of each key the densest 6 in, then twice the median of what lies within 12 in -> the keys, the PEAK of each, the plain middle of each, how many"""
    if not len(key):
        return np.zeros(0, np.int64), np.zeros(0), np.zeros(0), np.zeros(0, int)
    u, i, n = np.unique(key, return_inverse=True, return_counts=True); i = i.ravel(); BIG = 1e4; g = np.sort(i * BIG + np.asarray(x, float)); st = np.cumsum(n) - n; en = st + n; off = np.arange(len(u)) * BIG; mid = lambda a, b: (g[(a + b - 1) // 2] + g[(a + b) // 2]) / 2  # noqa: E731
    j = np.searchsorted(g, g + 6., "right"); m = j - np.arange(len(g)); own = np.repeat(np.arange(len(u)), n); top = np.flatnonzero(m == np.maximum.reduceat(m, st)[own]); c = np.bincount(own[top], minlength=len(u)); a = top[np.cumsum(c) - c + c // 2]; p = mid(a, j[a])
    for _ in range(2):
        p = mid(np.maximum(np.searchsorted(g, p - 12.), st), np.minimum(np.searchsorted(g, p + 12.), en))
    return u, p - off, mid(st, en) - off, n


BEST = 10.                                 # in, at 80: 6.127's F2 asks no less of a face, and no face stands nearer than its wall's own dots do


def ceiling(off, size, turn):
    """6.127, print A: each wall at ONE distance (the twin has told its turn and its ends), by feet of wall"""
    k = np.isfinite(off); d, n, t = np.abs(off[k]), np.asarray(size)[k].astype(int), np.asarray(turn)[k]; v = np.repeat(d, n); who = np.repeat(t, n); g = np.unique(who)
    if not len(v):
        return dict(ft=0, walls=0, at=[None] * 3, over=None, bad=[None] * 3)
    by = [v[who == q] for q in g]; r = np.random.default_rng(6127); z = [np.percentile(np.concatenate([by[i] for i in r.integers(0, len(g), len(g))]), 80) for _ in range(TIMES)]
    return dict(ft=len(v), walls=len(g), at=np.percentile(v, (50, 80, 95)).tolist(), over=float((v > 12).mean()), bad=np.percentile(z, (10, 50, 90)).tolist())


def one_each(K, mask):
    """How far off the twin's wall each wall's dots lie thickest, in, by piece: within 36 in as 6.124 (14) asked it. A wall with too few dots there and enough within 60 is taken by those: it stands far off, and is not left out for that"""
    a, far_ = (asked(K, mask, False, reach=(-v, v), least=100)[0] for v in (WINDOW, REACH)); return np.where(np.isfinite(a), a, far_)[K["turn"]]


def told_best(nm, c, all_ft, must, say):
    """Print A's line. must: by these walks the bar is asked (the six, the five); else it is told, in no rule"""
    if not c["ft"]:
        say(f"    {nm}: THE BEST ANY FLAT FACE COULD DO (6.127, print A): NOT TOLD, no wall has dots enough."); return c
    c["holds"] = c["at"][1] <= BEST + 1e-9; d = next((d for d in range(1, 9) if (round(c["at"][1], d) <= BEST) == c["holds"]), 9)      # (a figure more where the one shown would say other than the bar does)
    say(f"    {nm}: THE BEST ANY FLAT FACE COULD DO (6.127, print A): each wall at one distance, off the twin's wall at 50 / 80 / 95 of {c['ft']} ft (of {all_ft} that may be judged) on {c['walls']} walls {c['at'][0]:.1f} / {c['at'][1]:.{d}f} / {c['at'][2]:.1f} in, over 12 in {100 * c['over']:.0f} in 100; the 80 mark with whole walls drawn anew {TIMES} times, 10 / 50 / 90 of them {c['bad'][0]:.1f} / {c['bad'][1]:.1f} / {c['bad'][2]:.1f}"
        + (f". The other {all_ft - c['ft']} ft have under 100 dots of their wall's within {REACH:.0f} in: no face could stand there, and they are not counted" if all_ft > c["ft"] else "")
        + (f" (must: {BEST:.0f} or less as it is, by the six and by the five): {'GOES ON' if c['holds'] else 'STOPS'}." if must else ". In no rule.")); return c


def best_of_file(D, W):
    """The same of a map no watch went with, by the dots of its file alone (their height over the ground is kept in tenths of a metre there)"""
    k = np.isin(D["used"], (2, 3)); P = D["P"][k]; who, d, _ = W.before(P[:, 0], P[:, 1], D["over"][k] * .1); turn = np.unique(W.turn, return_inverse=True)[1].ravel(); on = who >= 0
    return ceiling(one_each(dict(d=d.astype(float), who=np.where(on, turn[np.maximum(who, 0)], -1), turn=turn, pieces=len(W.size)), on), W.size, W.turn)


# ---------------------------------------------------------------- one map, its cells from the looks to the file

def load(folder, want):
    """A made map's watch and its 3D file, or why they cannot be read"""
    import tune_dots as TD
    f = os.path.join(folder, "wall-looks.npz")
    if not os.path.exists(f):
        raise SystemExit("a map made without the study word wall-looks: NOTHING IS READ")
    Z = np.load(f); doc = json.loads(str(Z["doc"])); ids = [w["id"] for w in doc["walks"]]; D = TD.read(os.path.join(folder, "mapcloud.bin")); there = [a for a, _ in D["walks"]]
    if NEVER in ids + there:
        raise SystemExit("the walk kept unread is in a map: NOTHING IS READ")
    if sorted(ids) != sorted(want) or sorted(there) != sorted(want):
        raise SystemExit(f"a map of {len(ids)} walks, not the {len(want)} asked for: NOTHING IS READ")
    K = {k: Z[k] for k in Z.files if k != "doc"}; r = K["row"] >= 0; K["used"] = np.zeros(len(r), np.uint8); K["used"][r] = D["used"][K["row"][r]]; K["share"] = np.full(len(r), np.nan); K["share"][r] = D["share"][K["row"][r]]
    built = {a: 0 for a in there}; at = 0
    for a, n in D["walks"]:
        built[a] = int(np.isin(D["used"][at:at + n], (2, 3)).sum()); at += n
    mine = np.bincount(K["w"][np.isin(K["used"], (2, 3))], minlength=len(ids)); K["found"] = [(int(mine[q]), built[a]) for q, a in enumerate(ids)]; K["ids"], K["doc"] = ids, doc; return K, D


def votes(k, K, d, reach=(-WINDOW, WINDOW)):
    """One vote a photo a 3 in step along the wall: where that photo's cells there lie thickest (not their middle: of haze alone the middle stands near the middle of the window, and a wall would be found where none is) -> piece, d, walk, photo"""
    k = k[(d[k] > reach[0]) & (d[k] < reach[1])]; ph = K["photo"][k]; key = (K["who"][k].astype(np.int64) << 40) | (ph.astype(np.int64) << 12) | np.minimum(K["step"][k], 4095); u, p, _, _ = peaks(key, d[k]); return (u >> 40).astype(int), p, ((u >> 12) & ((1 << 28) - 1)).astype(np.int64)


def chain(K, used=True):
    """The steps from (a) to (b), each a mask over the cells before a wall and whether a photo votes there -> [(name, which of GROUPS, cells, votes)], the same steps each taken by itself from (a), and each undone by itself from (b), one for each of GROUPS: what the file would hold were that step done without loss"""
    name = np.isin(K["kind"], (8, 9)) & (K["phone"] == 0); near, mid, low = K["r"] <= NEAR_M, K["r"] <= MID_M, (K["h"] > LOW[0]) & (K["h"] < LOW[1]); every = np.ones(len(near), bool); first = np.zeros(len(near), bool); r = np.random.default_rng(6124)
    def lot(m):      # one cell a cube of its walk, by lot, of those in m
        i = np.flatnonzero(m); i = i[r.permutation(len(i))]; o = np.zeros(len(m), bool); o[i[np.unique((K["w"][i].astype(np.int64) << 33) | K["cube"][i], return_index=True)[1]]] = True; return o
    pick = K["out"] != 1; late = [i for i, s in enumerate(K["doc"]["steps"]) if s.startswith("another walk's dot")]; kept = np.isin(K["out"], [0, *late]); fil = K["out"] == 0; b = np.isin(K["used"], (2, 3)); a = name & near & low
    S = [("the near looks", None, a, True), ("every name the file calls built", 0, near & low, True), ("to 26 ft", 1, mid & low, True), ("to 39 ft", 1, low, True), ("any height", 2, every, True), ("every cell, not one vote a photo", 3, every, False), ("one a cube of its walk, by lot", 4, lot(every), False), ("the one the map picks of a cube", 4, pick, False), ("what the map's rules leave of them", 5, kept, False), ("one a cube over the walks", 6, fil, False), ("those the map still calls built: THE FILE'S DOTS", 5, b, False)]
    X = [("every name", 0, near & low, True, 0), ("to 26 ft", 1, name & mid & low, True, 0), ("to 39 ft", 1, name & low, True, 0), ("any height", 2, name & near, True, 0), ("every cell", 3, a, False, 0), ("one a cube by lot", 4, lot(a), False, 5), ("the map's pick", 4, a & pick, False, 5), ("its rules", 5, a & kept, False, 5), ("one a cube over the walks", 6, a & fil, False, 5), ("still built", 5, a & b, False, 5)]      # (the last: beside which of them a step is set: 0 the near looks, 5 the same cells without the vote)
    cube = (K["w"].astype(np.int64) << 33) | K["cube"]; v = np.floor(np.c_[K["e"], K["n"], K["h"]].astype(np.float64) / STEP_M).astype(np.int64) + (1 << 20); lot_cube = (v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2]      # (the cubes over the walks, as surfaces.py cuts them: a dot lost to one that the map then calls not built was not lost to the other walk)
    U = [("walls by name only, nothing the phone speaks against", b & name, False), ("only from within 16 ft", b & near, False), ("only under 6.5 ft up", b & low, False), ("one vote a photo", b, True), ("every cell of a dot's cube back", np.isin(cube, cube[b]), False), ("what the rules took put back", b | (pick & ~kept) | fil, False), ("what other walks' dots took put back", b | (kept & ~fil & ~np.isin(lot_cube, lot_cube[fil & ~b])), False)]
    return S, X, U


def asked(K, mask, vote, d=None, reach=(-WINDOW, WINDOW), by="who", least=None):
    """-> {piece: (PEAK, plain middle, how many)} as three arrays over the pieces, nan where too few stand there"""
    d = K["d"] if d is None else d; k = np.flatnonzero(mask); P = K["pieces"]; O = np.full((3, P), np.nan)
    if vote:
        w, x, ph = votes(k, K, d, reach); w = K["turn"][w] if by == "turn" else w; u, p, m, n = peaks(w, x); pics = np.bincount(np.unique(w.astype(np.int64) << 32 | ph) >> 32, minlength=P) if len(w) else np.zeros(P, int); ok = (n >= (least or VOTES)) & (pics[u] >= PHOTOS)
    else:
        k = k[(d[k] > reach[0]) & (d[k] < reach[1])]; w = K["who"][k]; w = K["turn"][w] if by == "turn" else w; u, p, m, n = peaks(w, d[k]); ok = n >= (least or DOTS)
    O[:, u[ok]] = p[ok], m[ok], n[ok]; return O


def far(x):
    """How far off: at 50, 80 and 95 of 100, and root mean square"""
    x = np.abs(x[np.isfinite(x)]); return np.r_[np.percentile(x, (50, 80, 95)), np.sqrt(np.mean(x ** 2))] if len(x) else np.full(4, np.nan)


def redraw(turn, rows, fn, times=TIMES, seed=6124):
    """fn of the rows with whole walls drawn anew"""
    r = np.random.default_rng(seed); u, i = np.unique(turn[rows], return_inverse=True); G = [rows[i.ravel() == q] for q in range(len(u))]; return [fn(np.concatenate([G[q] for q in r.integers(0, len(G), len(G))])) for _ in range(times)] if len(G) else []


def of_map(name, K, W, say=say):
    """One map's print -> the numbers its word goes by"""
    p3 = lambda v: " / ".join(f"{x:.1f}" if np.isfinite(x) else "none" for x in v)  # noqa: E731
    who, d, u = W.before(K["e"], K["n"], K["h"]); on = np.flatnonzero(who >= 0); K = {k: v[on] if isinstance(v, np.ndarray) and len(v) == len(who) else v for k, v in K.items()}; K["who"], K["d"] = who[on], d[on].astype(float); K["step"] = np.floor(u[on] / STEP_M).astype(np.int64); K["photo"] = (K["w"].astype(np.int64) << 21) | K["pic"]; K["pieces"] = len(W.size); K["turn"] = np.unique(W.turn, return_inverse=True)[1].ravel()
    R = dict(name=name); S, X, U = chain(K); A = [asked(K, m, v) for _, _, m, v in S]; P = np.stack([a[0] for a in A]); M = np.stack([a[1] for a in A]); one = np.isfinite(P[0]) & np.isfinite(P[-1]); both = np.flatnonzero(np.isfinite(P).all(0)); turn = K["turn"]; R["pieces"], R["faces"] = len(both), len(np.unique(turn[both]))
    say(f"  {name}: {len(K['ids'])} walks, {len(who):,} cells the map took for built, {len(on):,} of them before or behind {W.n} ft of the twin's wall (within {REACH:.0f} in of it), in {len(W.size)} pieces on {len(W.faces)} walls. TOLD by (a) the near looks on {int(W.size[np.isfinite(P[0])].sum())} ft, by (b) the file's dots on {int(W.size[np.isfinite(P[-1])].sum())} ft, by both on {int(W.size[one].sum())}; at every step between on {int(W.size[both].sum())} ft, {len(both)} pieces of {R['faces']} walls: these alone are asked below. Photos from too low or too high, which give no dot: {sum(w['high'] for w in K['doc']['walks'])} of {sum(w['photos'] for w in K['doc']['walks'])}.")
    R["found"] = min((m / n for m, n in K["found"] if n), default=0.); R["none"] = sum(n == 0 for _, n in K["found"]);      # (a walk whose cubes all went to others has no dot to be found)
    R["enough"] = len(both) >= PIECES and R["faces"] >= FACES
    if not len(both):
        R["word"] = "NOT TOLD"; return R, K, W
    F = np.stack([far(p[both]) for p in P]); G = np.stack([far(m[both]) for m in M]); gap = F[-1, 1] - F[0, 1]; off = lambda r: np.array([np.percentile(np.abs(p[r]), 80) for p in P]); Q = np.array(redraw(turn, both, off)); ratio = F[0, 1] / max(F[-1, 1], 1e-9); end = float(np.percentile(Q[:, 0] / np.maximum(Q[:, -1], 1e-9), 95)); R.update(a=F[0], b=F[-1], ratio=ratio, end=end, gap=gap)
    share = lambda q: np.stack([sum(np.diff(q, axis=-1)[..., i] for i in range(len(S) - 1) if S[i + 1][1] == g) for g in range(len(GROUPS))], -1)  # noqa: E731
    mu = np.abs(P[:, both]).mean(1); took, took_mean = (share(x) / (x[-1] - x[0]) if abs(x[-1] - x[0]) > 1e-9 else np.zeros(len(GROUPS)) for x in (F[:, 1], mu))
    say(f"  {name}: HOW FAR OFF THE TWIN'S WALL, nothing taken out, in, at 50 / 80 / 95 of the pieces and root mean square. By where they lie thickest (PEAK), and in brackets by the plain middle:")
    for (nm, g, m, v), a, b, n in zip(S, F, G, (np.nansum(x[2][both]) for x in A)):
        say(f"    {name}: {'(a) ' if g is None else '(b) ' if 'DOTS' in nm else '    '}{nm}: {p3(a)} ({p3(b)}); {int(n):,} {'votes' if v else 'cells'}.")
    # each step by itself
    parts = []; base = {0: (F[0, 1], P[0]), 5: None}
    for nm, g, m, v, o in X:
        a = asked(K, m, v)[0]; base[5] = base[5] if nm != "every cell" else (None, a); z = base[o][1]; r = both[np.isfinite(a[both]) & np.isfinite(z[both])]; t = np.percentile(np.abs(a[r]), 80) - np.percentile(np.abs(z[r]), 80) if len(r) >= 5 else np.nan; parts.append(f"{nm} {t:+.1f} ({len(r)})" if np.isfinite(t) else f"{nm} not told")
    say(f"    {name}: EACH STEP BY ITSELF from (a), in at 80 (pieces): " + ", ".join(parts) + ".")
    # and from the other end, which is what the word goes by: the file's own dots with one step undone, in the same pieces, each step's win beside what lies between (a) and (b) there
    B = np.stack([asked(K, m, v)[0] for _, m, v in U]); q80 = lambda x: np.percentile(np.abs(x), 80); rows = [both[np.isfinite(b[both])] for b in B]; told = np.array([len(r) >= PIECES and len(np.unique(turn[r])) >= FACES for r in rows])  # noqa: E731

    def wins(r):
        o = np.zeros(len(B))
        for g in np.flatnonzero(told):
            k = r[np.isfinite(B[g][r])]; o[g] = (q80(P[-1][k]) - q80(B[g][k])) / max(q80(P[-1][k]) - q80(P[0][k]), LEAST) if len(k) else 0.
        return o
    back = wins(both); led = np.bincount(np.array(redraw(turn, both, wins)).argmax(1), minlength=len(GROUPS)) * 100 / TIMES; R.update(back=back, led=led, told=told)
    say(f"    {name}: FROM THE OTHER END, the file's own dots with ONE STEP UNDONE: in won at 80, that in 100 of what lies between (a) and (b), and in how many of 100 drawings it won the most (pieces): " + "; ".join(f"{u[0]} {q80(P[-1][r]) - q80(b[r]):+.1f}, {100 * x:.0f}, {l:.0f} ({len(r)})" if t else f"{u[0]} NOT TOLD ({len(r)})" for u, b, r, t, x, l in zip(U, B, rows, told, back, led)) + ".")
    # haze alone, and the window moved
    rr = np.random.default_rng(7); even = np.where(np.abs(K["d"]) < WINDOW, rr.uniform(-WINDOW, WINDOW, len(K["d"])), 99.); hz = [far(asked(K, S[q][2], S[q][3], even)[0][both]) for q in (0, -1)]; hm = [far(asked(K, S[q][2], S[q][3], even)[1][both]) for q in (0, -1)]; R["haze"] = F[0, 1] / max(hz[0][1], 1e-9); R["moved"] = []
    sh = []
    for by in (MOVED, -MOVED):
        w = (by - WINDOW, by + WINDOW); a, b = (asked(K, S[q][2], S[q][3], None, w)[0] for q in (0, -1)); r = both[np.isfinite(a[both]) & np.isfinite(b[both])]; x, y = far(a[r]), far(b[r]); R["moved"].append(x[1] / max(y[1], 1e-9)); sh.append(f"{by:+.0f} in: {x[1]:.1f} of {y[1]:.1f}")
    say(f"    {name}: CHANCE: the same cells strewn evenly over the {2 * WINDOW:.0f} in, same pieces: (a) {p3(hz[0])} ({p3(hm[0])}), (b) {p3(hz[1])} ({p3(hm[1])}); so (a) at 80 is {R['haze']:.2f} of haze alone (must: {CLEAR} or less). THE WINDOW'S PULL, (a) and (b) at 80 with it moved {', '.join(sh)} (must: {SHIFTED} of it or less).")
    # by how many walks, raw and filled, only confirmed dots
    V = np.zeros((len(K["ids"]), len(W.size)), int); w, x, ph = votes(np.flatnonzero(S[0][2]), K, K["d"]); np.add.at(V, (ph >> 21, w), 1); two = (V >= VOTES).sum(0) >= 2
    for nm, r in (("one walk's near looks", both[~two[both]]), ("two walks' or more", both[two[both]])):
        say(f"    {name}: PIECES WITH {nm.upper()}: {len(r)}" + (f", (a) {p3(far(P[0][r]))}, (b) {p3(far(P[-1][r]))}." if len(r) else "."))
    for nm, c in (("raw", K["fill"] == 0), ("filled", K["fill"] == 1)):
        a, b = (asked(K, S[q][2] & c, S[q][3])[0][both] for q in (0, -1)); say(f"    {name}: THE {nm.upper()} DEPTH ALONE: (a) {p3(far(a))} in {int(np.isfinite(a).sum())} pieces, (b) {p3(far(b))} in {int(np.isfinite(b).sum())}.")
    c = asked(K, S[-1][2] & (np.nan_to_num(K["share"]) >= .5), False)[0]; r = both[np.isfinite(c[both])]; R["page"] = (np.percentile(np.abs(c[r]), 80) - np.percentile(np.abs(P[0][r]), 80)) / max(np.percentile(np.abs(P[-1][r]), 80) - np.percentile(np.abs(P[0][r]), 80), 1e-9) if len(r) >= PIECES and np.percentile(np.abs(P[-1][r]), 80) - np.percentile(np.abs(P[0][r]), 80) > LEAST else np.nan
    say(f"    {name}: (c) ONLY CONFIRMED DOTS, which the page has: {p3(far(c[r]))} in {len(r)} pieces, where (a) has {p3(far(P[0][r]))} and every dot {p3(far(P[-1][r]))}" + (f"; what is left of the way from (a) to (b): {R['page']:.2f} (at most {PAGE}: the page has it)." if np.isfinite(R["page"]) else "; too few pieces, or nothing between (a) and (b), to say."))
    # whole walls
    L = np.stack([asked(K, S[q][2], S[q][3], by="turn", least=100)[0] for q in (0, -1)]); r = np.isfinite(L).all(0); worst = lambda v: np.sqrt(np.mean(np.sort(np.abs(v))[:-1] ** 2)) if len(v) > 5 else np.nan  # noqa: E731
    say(f"    {name}: WHOLE WALLS, {int(r.sum())}: (a) {p3(far(L[0][r]))}, (b) {p3(far(L[1][r]))}; root mean square with the worst wall left out (a) {p3([worst(L[0][r])])}, (b) {p3([worst(L[1][r])])}.")
    k = np.flatnonzero(np.isin(K["kind"], (8, 9)) & (K["phone"] == 0) & (K["r"] <= NEAR_M) & (K["h"] > .15) & (np.abs(K["d"]) < WINDOW)); q, _, m, n = peaks(turn[K["who"][k]], K["d"][k]); m = m[n >= 100]; R["like"] = (float(np.median(m)), float(worst(m)), len(m)) if len(m) > 5 else (np.nan, np.nan, len(m))
    # the word
    R["step"] = step_of(back, led, told, R["page"]); R["most"] = GROUPS[int(np.argmax(back))]; R["word"] = ("NOT TOLD" if not R["enough"] else "HAZE" if R["haze"] > CLEAR else "NO NEARER" if gap < LEAST else "NEARER" if ratio <= HALF + 1e-9 and end <= BAD + 1e-9 and max(R["moved"]) <= SHIFTED + 1e-9 else "NO NEARER" if ratio > CLOSED else "SOMEWHAT NEARER")
    say(f"  {name}: (a) at 80 is {ratio:.2f} of (b) (half or less asked), at the bad end of {TIMES} drawings of whole walls {end:.2f} ({BAD} or less): {R['word']}. WHAT EACH STEP TOOK on the way, in this order, of the {gap:.1f} in between at 80, in 100, and of the {mu[-1] - mu[0]:.1f} in by the plain mean (told only: the first bad step takes what a later one would): " + "; ".join(f"{g} {100 * t:.0f} ({100 * l:.0f})" for g, t, l in zip(GROUPS, took, took_mean)) + "."); return R, K, W


def step_of(back, led, told, page):
    """What one map says of the steps, by what each wins when it alone is undone in the file's own dots -> (the word, the steps it means)"""
    i = int(np.argmax(back)); same = tuple(GROUPS[g] for g in np.flatnonzero((back >= SAME * back[i]) & (back > 0)))
    if np.isfinite(page) and page <= PAGE:
        return "THE PAGE HAS IT", ()
    if not all(told):
        return "STEP NOT TOLD", tuple(GROUPS[g] for g in np.flatnonzero(~np.array(told)))
    if back[i] < MOST:
        return "SEVERAL STEPS", ()
    return ("TWO STEPS", same) if len(same) > 1 else ("SEVERAL STEPS", ()) if led[i] < LED else (GROUPS[i], (GROUPS[i],))


def word_of(six, five, say=say):
    """The table of 6.124 (6), frozen before the run"""
    bad = []
    for R in (six, five):
        if R["found"] < .99:
            bad.append(f"{R['name']}: only {100 * R['found']:.1f} in 100 of a walk's built dots in the file were found among the cells watched")
    m, q, n = five.get("like", (np.nan, np.nan, 0)); seen = np.isfinite(m) and np.isfinite(q); like = seen and abs(m - SHA7[0]) <= LIKE[0] and q <= LIKE[1]; none = six["none"] + five["none"]
    say(f"  CHECK: every built dot found again among the cells watched: {100 * six['found']:.1f} and {100 * five['found']:.1f} in 100 (must: 99 or more{f'; {none} times a walk kept no built dot, and is not asked' if none else ''}). THE KNOWN ANSWER: the five older walks' cells on whole walls from under 16 ft, {n} walls: " + (f"{m:+.1f} in in the middle, {q:.1f} root mean square with the worst left out" if seen else "too few, not told") + f"; sha7 had {SHA7[0]:+.1f} and {SHA7[1]} over 17 (must: within {LIKE[0]} of the one, {LIKE[1]} or less): {'HOLDS' if like else 'FAILS' if seen else 'NOT TOLD'}.")
    if seen and not like:
        bad.append("the five walks' near looks are not what sha7 measured")
    a, b = six["word"], five["word"]; told = lambda R: "the near looks nearer by half, and " + {"STEP NOT TOLD": "a step that cannot be told", "TWO STEPS": "two steps alike", "SEVERAL STEPS": "no one step", "THE PAGE HAS IT": "only confirmed dots most of the way"}.get(R["step"][0], "the step") + (f" ({', '.join(R['step'][1])})" if R["step"][1] else "")  # noqa: E731
    if bad:
        w, s = "VOID", "VOID: " + "; ".join(bad) + ". No number above is read for a rule; the cause is found first"
    elif a == "NOT TOLD":
        w, s = "NOT TOLD", "NOT TOLD: too few pieces of wall have both near looks and dots. Nothing is built; a walk that goes close along the walls is what is wanting"
    elif a == "HAZE":
        w, s = "HAZE", "NOT TOLD: the near looks do not stand clear of haze alone, so their distance is no wall's. Nothing is built; the matter waits for a walk that goes in close"
    elif b == "NOT TOLD" or not seen:
        w, s = "NOT TOLD", f"NOT TOLD: the six say {a}, but the five older walks have too few walls or pieces to be asked, or to be held to sha7, so nothing checks the six. Nothing is built"
    elif b != a:
        w, s = "TURNS ON THE WALKS", f"IT TURNS ON THE WALKS: the six say {a}, the five {b}. Nothing is built on it"
    elif a == "NO NEARER":
        w, s = "CLOSED", "CLOSED: the near looks are no nearer the walls than the file's dots. No step of the file is to blame, and walls wait for a walk that goes in close"
    elif a == "SOMEWHAT NEARER":
        w, s = "SOMEWHAT", f"SOMEWHAT NEARER, and not by half: nothing is built. The step that won back the most when undone, {six['most']}" + ("" if five["most"] == six["most"] else f" (by the five: {five['most']})") + ", goes on the list of small gains"
    elif six["step"] != five["step"]:
        w, s = "TURNS ON THE WALKS", f"IT TURNS ON THE WALKS: the six say {told(six)}; the five {told(five)}. Nothing is built on it"
    elif six["step"][0] == "THE PAGE HAS IT":
        w, s = "THE PAGE HAS IT", "THE NEAR LOOKS ARE NEARER BY HALF OR MORE, AND ONLY CONFIRMED DOTS GET MOST OF THE WAY: nothing new is built in the file; what is left is the count of holes, below. (The step that won back the most when undone: " + six["most"] + ")"
    elif six["step"][0] == "STEP NOT TOLD":
        w, s = "STEP NOT TOLD", f"THE NEAR LOOKS ARE NEARER BY HALF OR MORE, AND NO STEP CAN BE NAMED: with a step undone too few pieces keep dots ({', '.join(six['step'][1])}), so it cannot be ruled out. Nothing is built"
    elif six["step"][0] == "TWO STEPS":
        w, s = "TWO STEPS", f"THE NEAR LOOKS ARE NEARER BY HALF OR MORE, AND MORE THAN ONE STEP HOLDS THE SAME BAD LOOKS: {', '.join(six['step'][1])}. Undoing any of them wins nearly the same, so none is named. Nothing is built by this print; they are told apart first"
    elif six["step"][1]:
        w = six["step"][0]; s = f"THE STEP IS {w.upper()}. What is built next: {NEXT[w]}. Judged by the drawn view against today and against only confirmed dots"
    else:
        w, s = "SEVERAL STEPS", "THE NEAR LOOKS ARE NEARER BY HALF OR MORE, AND NO ONE STEP UNDONE WINS BACK HALF OF WHAT IS LOST: no single mend. Nothing is built by this print; the two that won back the most are tried in one map only if the owner wants it"
    say(f"THE WORD (6.124 (6)): {s}."); return w


# ---------------------------------------------------------------- two numbers that did not agree (6.124 (13))

def upright(W, D):
    """THE 3D FILE WITH ITS HEIGHTS PUT WHERE THE TWIN'S TIE EXPECTS THEM, before anything is turned: the file counts them from the lot's middle ground, the tie from the lidar's zero. tune_dots.held() took that off AFTER the turn and along the twin's upright alone (until 6.126), so with a twin that
    leans by a hair the rest stayed behind as one shift of the whole lot -> (the file so, by how much it was raised (m), how far across the map that shift is (in), the lean (degrees))"""
    import tune_dots as TD
    up = W.B[:3, 2]; zero = TD.held(W.T, W.M, D)["at"]["zero"]; D = dict(D, P=D["P"] + [0, 0, -zero / up[1]]); more = TD.held(W.T, W.M, D)["at"]["zero"]; D["P"] = D["P"] + [0, 0, -more / up[1]]; n = W.M[:3, 1] / np.linalg.norm(W.M[:3, 1])
    return D, -(zero + more) / up[1], float(np.hypot(up[0], up[2]) * abs(zero + more) / up[1] * np.cbrt(np.linalg.det(W.M[:3, :3])) / IN), float(np.degrees(np.arccos(min(1., abs(n[2])))))


def camera_of(P, r, draws=400):
    """Where one photo stood: each of its cells lies r from it -> (place, the middle miss (m)), or None. Cells on one flat wall leave two places, one each side: then None, unless they miss otherwise"""
    if len(P) < 30:
        return None
    if len(P) > draws:
        k = np.random.default_rng(len(P)).choice(len(P), draws, replace=False); P, r = P[k], r[k]
    m = P.mean(0); Q = P - m; s, V = np.linalg.eigh(np.cov(Q[:, :2].T)); V = np.r_[V[:, 0], 0.]; L = []
    c0 = np.linalg.lstsq(np.c_[-2 * Q, np.ones(len(Q))], r ** 2 - (Q ** 2).sum(1), rcond=None)[0][:3]; c0 = c0 * min(1., 12 / max(1e-9, np.linalg.norm(c0))); flat = c0 - V * (c0 @ V); h = max(abs(c0 @ V), np.sqrt(max(.25, np.median(r) ** 2 - (flat ** 2).sum())))
    for c in (flat + h * V, flat - h * V):
        for _ in range(25):
            d = c - Q; q = np.maximum(np.linalg.norm(d, axis=1), 1e-6); e = q - r; w = np.sqrt(1 / np.maximum(1., np.abs(e) / .05)); J = np.r_[(d / q[:, None]) * w[:, None], [[0, 0, .01]]]; by = np.linalg.lstsq(J, np.r_[-e * w, 0.], rcond=None)[0]; by *= min(1., 1. / max(1e-9, np.linalg.norm(by))); c = c + by
            if np.abs(by).max() < 1e-4:
                break
        L.append((float(np.median(np.abs(np.linalg.norm(c - Q, axis=1) - r))), c))
    L.sort(key=lambda v: v[0]); (a, c), (b, c2) = L
    return None if a > MISS or b < 2 * a and np.linalg.norm(c - c2) > .5 else (c + m, a)


def cameras(K, D):
    """Every photo's place on the map, from its own built cells: the kept watch holds how far off each was read, not where the photo stood. The ground's height under a cell by the file's dots -> (the height of every cell in the file's own, the place of each cell's photo or nan, told)"""
    row = np.flatnonzero(K["row"] >= 0); sq = lambda i: (np.floor(K["e"][i]).astype(np.int64) << 32) + np.floor(K["n"][i]).astype(np.int64); u, j = np.unique(sq(row), return_inverse=True); g = D["P"][K["row"][row], 2] - K["h"][row]; o = np.lexsort((g, j.ravel())); n = np.bincount(j.ravel()); mid = g[o][np.cumsum(n) - n + n // 2]
    from scipy.spatial import cKDTree
    at = np.c_[np.bincount(j.ravel(), K["e"][row]) / n, np.bincount(j.ravel(), K["n"][row]) / n]; t = cKDTree(at); P = np.c_[K["e"], K["n"], K["h"]].astype(np.float64); d, i = t.query(P[:, :2], k=min(4, len(u)), workers=-1); d, i = d.reshape(len(P), -1), i.reshape(len(P), -1); w = 1 / np.maximum(d, .3) ** 2; P[:, 2] += (w * mid[i]).sum(1) / w.sum(1)
    key = (K["w"].astype(np.int64) << 32) | K["pic"]; o = np.argsort(key, kind="stable"); v, st = np.unique(key[o], return_index=True); O = np.full((len(P), 3), np.nan); miss, high = [], []
    for a, b in zip(st, np.r_[st[1:], len(o)]):
        k = o[a:b]; c = camera_of(P[k], K["r"][k].astype(np.float64))
        if c is not None:
            O[k] = c[0]; miss.append(c[1]); high.append(c[0][2] - np.median(P[k, 2] - K["h"][k]))
    return P, O, dict(photos=len(v), placed=len(miss), miss=np.array(miss), high=np.array(high))


def met(W, P, O, up):
    """The wall of the twin each cell's own line of sight meets first, as tune_shapes.py looked_at() asks it -> its face (-1 none), its piece (-1: a foot that may not be judged), how far off that wall the cell lies (in, + out), how far the wall truly was (m), how far along it (m)"""
    import tune_clean as TC
    F, C = W.T.T["f"], W.T.T["c"]; n = len(P); face, piece, off, true, u = np.full(n, -1), np.full(n, -1), np.full(n, np.nan), np.full(n, np.nan), np.zeros(n); ok = np.flatnonzero(np.isfinite(O).all(1)); s = np.cbrt(np.linalg.det(W.M[:3, :3])); to = lambda X: (X + [0, 0, up]) @ W.B[:3, :3].T + W.B[:3, 3]  # noqa: E731
    for a in range(0, len(ok), 400000):
        k = ok[a:a + 400000]; o, p = to(O[k]), to(P[k]); d = p - o; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); q = W.T.wall_hits(o, d); m = np.flatnonzero((q["face"] >= 0) & np.isin(q["state"], (TC.FACE, TC.NOJUDGE))); f, c, k = q["face"][m], q["cell"][m], k[m]
        rel = np.nan_to_num(C["r"][c]) if "r" in C else np.zeros(len(c)); face[k], true[k] = f, q["t"][m] * s; off[k] = (((p[m] - F["centre"][f]) * F["normal"][f]).sum(1) - rel) * s / IN; u[k] = ((o[m] + q["t"][m][:, None] * d[m] - F["centre"][f]) * F["along"][f]).sum(1) + F["half_l"][f]
        for g in np.intersect1d(np.unique(f), W.faces):
            j = f == g; piece[k[j]] = W.piece[g][C["cu"][c[j]]]
    return face, piece, off, true, u


def whole_walls(face, d, mask, least=100):
    """tune_shapes.py's way: each wall's plain middle within 36 in -> (walls, their middle, root mean square with the farthest left out, the same by where they lie thickest). The last is no part of sha7's way: of haze alone the plain middle stands near the twin's wall, and would pass"""
    k = np.flatnonzero(mask & (np.abs(np.nan_to_num(d, nan=99.)) < WINDOW)); _, p, m, n = peaks(face[k].astype(np.int64), d[k].astype(float)); p, m = p[n >= least], m[n >= least]; rms = lambda v: float(np.sqrt(np.mean(np.sort(np.abs(v))[:-1] ** 2))) if len(v) > 5 else np.nan; return len(m), float(np.median(m)) if len(m) else np.nan, rms(m), rms(p)  # noqa: E731


def eight(W, D, old=False):
    """wall_dots_why.py's W8 and W5, by its own code (old: with the heights taken off as until 6.126) -> the shift of the whole lot, what it leaves, the root mean square, the walls; a square foot off the twin and off its own wall"""
    import warnings
    import tune_dots as TD
    import wall_dots_why as WD
    L = []
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore"); WD.one("w", D, TD.held(W.T, W.M, D, old), W.T, W.M, None, None, L.append)
    t = "".join(L); v = re.search(r"one shift of the whole lot, ([\d.]+) in, with all walls out by [-+\d.]+, leaves ([\d.]+) of the ([\d.]+) in by which (\d+)", t); a = re.search(r"off the twin's own plane ([\d. /]+);", t); b = re.search(r"50 / 80 / 95, in: ([\d. /]+) \(where", t)
    return dict(shift=float(v[1]), left=float(v[2]), rms=float(v[3]), walls=int(v[4]), twin=a[1] if a else "not told", own=b[1] if b else "not told") if v else None


def two_numbers(files, W, say=say, best=None):
    """6.124 (13): which of two pairs of numbers is the walls' -> (the word of the near looks, the word of the dots). best: filled with print A of 6.127, by the files' names"""
    import tune_dots as TD
    best = {} if best is None else best
    import wall_dots_why as WD
    worst = lambda v: float(np.sqrt(np.mean(np.sort(np.abs(v))[:-1] ** 2))) if len(v) > 1 else np.nan  # noqa: E731
    p3 = lambda v: " / ".join(f"{x:.1f}" if np.isfinite(x) else "none" for x in v); words = ["NOT TOLD", "NOT TOLD"]; turn = np.unique(W.turn, return_inverse=True)[1].ravel()  # noqa: E731
    say("TWO NUMBERS THAT DID NOT AGREE (6.124 (13); the cells and dots are those above, no map is made; in, + is out of the wall):")
    for nm, d, want in files:
        K, D = load(d, want); E, up, across, lean = upright(W, D); P, O, C = cameras(K, D); who, near_d, u0 = W.before(K["e"], K["n"], K["h"]); face, piece, off, true, u1 = met(W, P, O, up)
        mine = np.where(who >= 0, W.turn[np.maximum(who, 0)], -1); judged = np.isin(face, W.faces); base = np.isin(K["kind"], (8, 9)) & (K["phone"] == 0) & (K["h"] > .15); have = np.isfinite(O[:, 0]); read, truly = K["r"] <= NEAR_M, np.nan_to_num(true, nan=99.) <= NEAR_M
        say(f"  {nm}: WHERE EACH PHOTO STOOD, from its own cells: {C['placed']:,} of {C['photos']:,} photos ({100 * have.mean():.0f} in 100 of the cells), missing by {100 * np.median(C['miss']) / 2.54 if len(C['miss']) else 0:.1f} in in the middle; {p3(np.percentile(C['high'], (10, 50, 90)) / FT) if len(C['high']) else 'none'} ft over the ground at 10 / 50 / 90 (must: 60 in 100 of the cells, and 3 to 7 ft in the middle).")
        good = have.mean() >= PLACED and len(C["high"]) > 0 and 3 <= np.median(C["high"]) / FT <= 7
        rows = [("as printed above: 16 ft as READ, the NEAREST wall", mine, near_d, base & (who >= 0) & read), ("the same, only photos whose place is known", mine, near_d, base & (who >= 0) & read & have), ("16 ft as it TRULY was, the nearest wall", mine, near_d, base & (who >= 0) & truly), ("16 ft as read, the wall LOOKED AT", face, off, base & judged & read), ("BOTH: the wall looked at, truly within 16 ft", face, off, base & judged & truly)]; R = [whole_walls(f, x, m) for _, f, x, m in rows]
        say(f"    {nm}: THE NEAR LOOKS, WHOLE WALLS (walls, their middle, root mean square with the farthest left out, and that by where they lie thickest): " + "; ".join(f"{a[0]}: {n}, {m:+.1f}, {q:.1f}, {t:.1f}" if np.isfinite(q) else f"{a[0]}: {n}, too few" for a, (n, m, q, t) in zip(rows, R)) + ".")
        Q = dict(K, d=np.where(np.isfinite(off), off, 99.), who=np.where(judged, piece, -1), step=np.floor(u1 / STEP_M).astype(np.int64), photo=(K["w"].astype(np.int64) << 21) | K["pic"], pieces=len(W.size), turn=turn); N = dict(Q, d=np.where(who >= 0, near_d, 99.).astype(float), who=who); low = base & (K["h"] > LOW[0]) & (K["h"] < LOW[1])
        a = asked(Q, low & truly & (Q["who"] >= 0), True)[0]; rr = np.random.default_rng(7); hz = asked(Q, low & truly & (Q["who"] >= 0), True, np.where(np.abs(Q["d"]) < WINDOW, rr.uniform(-WINDOW, WINDOW, len(off)), 99.))[0]; dots = np.isin(K["used"], (2, 3)) & (who >= 0); b = asked(N, dots, False)[0]; r = np.isfinite(a) & np.isfinite(b); h = r & np.isfinite(hz)
        say(f"    {nm}: 4 FT PIECES, by where they lie thickest, 50 / 80 / 95 and root mean square: the near looks asked both ways right {p3(far(a[r]))} ({p3(far(hz[h]))} of haze alone), the file's dots in the same {int(r.sum())} pieces {p3(far(b[r]))}; told by such near looks on {int(W.size[np.isfinite(a)].sum())} ft, by the dots on {int(W.size[np.isfinite(b)].sum())}.")
        if nm == files[-1][0]:      # (the five: sha7 is theirs)
            n, m, q, t = R[-1]; q0 = R[1][2]; words[0] = "NOT TOLD" if not good or n < 12 or not np.isfinite(q0) else "THE LOOKS' OWN WAY" if abs(m - SHA7[0]) <= LIKE[0] and max(q, t) <= LIKE[1] and q0 > LIKE[1] else "NOT THAT" if q > LIKE[1] else "NOT TOLD"
        # the dots, whole walls
        as_is, right = eight(W, D, True), eight(W, E); B = W.B; i = np.flatnonzero(np.isin(E["used"], (2, 3))); X = WD.near_walls(W.T, E["P"][i] @ B[:3, :3].T + B[:3, 3] - (at := TD.held(W.T, W.M, E)["at"])["zero"] * at["up"], REACH * IN); k = (X["who"] >= 0) & (np.abs(X["d"]) < WINDOW); g, z, _, n = peaks(X["who"][k].astype(np.int64), X["d"][k]); g, z = g[n >= 200], z[n >= 200]
        k = rows[-1][3] & (np.abs(np.nan_to_num(off, nan=99.)) < WINDOW); g1, n = np.unique(face[k], return_counts=True); near = np.isin(g, g1[n >= 100]); two = lambda v: f"{far(v)[3]:.1f} over {len(v)}" + (f", {worst(v):.1f} with the farthest left out" if len(v) > 5 else "") if len(v) else "none"  # noqa: E731
        say(f"    {nm}: THE TWIN LEANS {lean:.2f} degrees, and the 3D file's heights start elsewhere than the tie's: taken off after the turn, as tune_dots.py did it until 6.126, that leaves the whole lot {across:.1f} in aside.")
        say(f"    {nm}: THE DOTS, WHOLE WALLS, root mean square by W8's own code: " + "; ".join(f"{t} {v['rms']:.1f} over {v['walls']} walls, one shift of {v['shift']:.1f} leaves {v['left']:.1f}; a square foot off the twin {v['twin']}, off its own wall {v['own']}" if v else f"{t} not told" for t, v in (("as it was", as_is), ("heights put right before the turn", right))) + f". The same dots with nothing taken out, heights right: {two(z)}; the walls truly seen from within 16 ft {two(z[near])}; the others {two(z[~near])}.")
        if nm == files[0][0] and as_is and right:
            won, fine = as_is["rms"] - right["rms"] >= 2, near.sum() > 5 and worst(z[near]) <= LIKE[1]; words[1] = "NOT TOLD" if as_is["rms"] < 9 else "THE HEIGHTS" if right["rms"] <= LIKE[1] else "THE HEIGHTS, AND WALLS NOBODY SAW FROM NEAR" if won and fine else "WALLS NOBODY SAW FROM NEAR" if fine else "STILL OPEN"
        # what a face through the dots would stand on
        by = dict(N, who=np.where(who >= 0, turn[np.maximum(who, 0)], -1)); F = asked(by, dots, False, least=100)[0][turn]; k = np.flatnonzero(dots & (np.abs(near_d) < WINDOW)); hold = np.bincount(who[k], np.abs(near_d[k] - b[who[k]]) <= 6, len(W.size)) / np.maximum(1, np.bincount(who[k], minlength=len(W.size))); t = np.isfinite(b); half = t & (hold >= (np.median(hold[t]) if t.any() else 0)); seen = np.isfinite(a); ft = lambda v, m: " / ".join(f"{int(W.size[m & (np.abs(np.nan_to_num(v, nan=999.)) <= x)].sum())}" for x in (3, 6, 12)) + f" of {int(W.size[m].sum())} ft"  # noqa: E731
        say(f"    {nm}: HOW MANY FEET OF WALL THE DOTS PUT WITHIN 3 / 6 / 12 in of the twin's (no rule; which dot is which wall's, and how the wall is turned, the twin has said). 4 FT PIECES: all {ft(b, t)}; truly seen from within 16 ft {ft(b, t & seen)}, the others {ft(b, t & ~seen)}; the half whose dots pile up best {ft(b, half)}, the other half {ft(b, t & ~half)}. EACH WALL AT ONE DISTANCE, where all its dots lie thickest: {ft(F, np.isfinite(F))}.")
        best[nm] = told_best(nm, ceiling(one_each(by, dots), W.size, W.turn), int(W.size.sum()), True, say); del K
    say(f"THE WORDS (6.124 (13)): the near looks, {words[0]}; the dots, {words[1]}."); return tuple(words)


# ---------------------------------------------------------------- the holes

def holes(name, W, D, sheet=None, say=say):
    """How much of the twin's wall and ground keeps a dot within a foot when only confirmed dots are drawn, and with the ground as one surface as well; and how thick the two are then"""
    import tune_dots as TD
    from scipy.spatial import cKDTree
    from tune_clean import FACE, FT as FOOT, place_of
    z = on = None
    if sheet:
        z, on = (np.fromfile(os.path.join(sheet, name + e), t) for e, t in ((".z", "<i2"), (".on", "u1")))
        assert len(z) == len(on) == len(D["P"]), "the surface is not of this file's dots"
    D, up, _, _ = upright(W, D); z = None if z is None else z + 100 * up      # (until 2027-01-02 the heights were taken off after the turn: 6.124 (13))
    H = TD.held(W.T, W.M, D); at = H["at"]; X = TD.laid(D, W.M, at); srt, sh = TD.sort_of(D), D["share"]
    F, C, G = W.T.T["f"], W.T.T["c"], W.T.T.get("g"); Q = []
    for f in W.faces:      # (the wall where this map has it, as 6.109 counts: its own middle in)
        a = slice(W.T._cells[f], W.T._cells[f + 1]); k = (C["state"][a] == FACE) & (W.piece[f][C["cu"][a]] >= 0); m = at["wall_mid"][at["wall"] == f]; Q.append(place_of(F, f, (C["cu"][a][k] + .5) * W.SQ, (C["cv"][a][k] + .5) * W.SQ, m[0] if len(m) else 0.))
    g = W.T.may("ground", "ground_height"); Q = dict(wall=np.concatenate(Q), ground=np.c_[(G["ix"][g] + .5) * W.SQ, G["y"][g], (G["iz"][g] + .5) * W.SQ]); ok = sh >= .5; Y = X.copy(); press = np.zeros(len(X), bool)
    if on is not None:
        press = on > 0; Y[:, 1] += (z / 100. - D["P"][:, 2]) / np.cbrt(np.linalg.det(W.M[:3, :3]))
    plant = np.isin(D["kind"], (2, 6, 12)); drawn = lambda sheet_: ok | (press & sheet_ & ~np.isnan(sh)) | (plant & np.isnan(sh))  # noqa: E731      (together-view.js, "only confirmed dots": one nobody else looked at is left out, trees and low plants aside; one pressed on the surface is not left out for a doubt of its height)
    ways = [("every dot, as today", np.ones(len(X), bool), X), ("only confirmed dots", drawn(False), X)] + ([("one surface as well", drawn(True), Y)] if on is not None else []); R = {}; near = lambda P, S: np.isfinite(cKDTree(P).query(S, distance_upper_bound=FOOT, workers=-1)[0]) if len(P) and len(S) else np.zeros(len(S), bool)  # noqa: E731
    for nm, s in (("wall", 1), ("ground", 0)):
        h = [near(P[(srt == s) & k], Q[nm]) for _, k, P in ways]; n = max(1, int(h[0].sum())); R[nm] = [float((h[0] & x).sum() / n) for x in h]; r, e = (H["walls"][0], at["wall_off"]) if s else (H["ground"][0], None); key = at["wall_sq"] if s else at["tile_sq"]; T = []
        for _, k, P in ways:      # (10th to 90th of a square foot's dots, 5 or more: the usual square)
            v = e if s else P[r, 1] / IN; i = k[r]; u, j, c = np.unique(key[i], return_inverse=True, return_counts=True); x = v[i]; o = np.lexsort((x, j.ravel())); st = np.cumsum(c) - c; w = c >= 5; x = x[o]; T.append(float(np.median(x[(st + np.round(.9 * (c - 1)).astype(int))[w]] - x[(st + np.round(.1 * (c - 1)).astype(int))[w]])) if w.any() else np.nan)
        say(f"  {name}: THE HOLES, {nm}, {len(Q[nm]):,} sq ft of the twin's: a dot of its own sort within 1 ft in {int(h[0].sum()):,} today; of those keep one: " + ", ".join(f"{a[0]} {100 * x:.1f} in 100" for a, x in zip(ways[1:], R[nm][1:])) + "; how thick a square foot's dots lie, in: " + ", ".join(f"{a[0]} {t:.1f}" if np.isfinite(t) else f"{a[0]} not told" for a, t in zip(ways, T)) + "."); R[nm + "_thick"] = T
    k = drawn(False); b = R["wall"][-1]; say(f"  {name}: of its {len(X):,} dots only confirmed leaves {100 * k.mean():.0f} in 100 (built {100 * k[srt == 1].mean():.0f}, ground {100 * k[srt == 0].mean():.0f}). {'No one surface for this map: it was not made with the truer ground. ' if on is None else ''}THE BUTTON'S BAR (6.124 (7)), {100 * KEEP:.0f} in 100 of the wall's squares kept: {100 * b:.1f}: {'HOLDS' if b >= KEEP - 1e-9 else f'UNDER IT, so its line must say that {100 * (1 - b):.0f} in 100 of the wall goes'}."); return R


def read(a, say=say, two=True):
    sheet = to = None
    if "--sheet" in a:
        i = a.index("--sheet"); sheet = a[i + 1]; a = a[:i] + a[i + 2:]
    if "--best" in a:      # (print A of 6.127 written out, for the word of its step 0)
        i = a.index("--best"); to = a[i + 1]; a = a[:i] + a[i + 2:]
    clean, tie, six, five, *more = a; import tune_dots as TD
    more = [(x.split("=", 1)[0], TD.read(os.path.join(x.split("=", 1)[1], "mapcloud.bin"))) for x in more]
    for nm, D in more:      # (its dots left out by name would not do: how sure the other walks' dots are may rest on it)
        if NEVER in [a for a, _ in D["walks"]]:
            raise SystemExit(f"the map {nm} was made with the walk kept unread: NOTHING IS READ")
    W = Feet(clean, tie); t0 = time.time(); say("THE WALKS' NEAR LOOKS AGAINST THE 3D FILE'S DOTS, BEFORE THE TWIN'S WALLS (docs/TWIN-TUNING.md 6.124; the twin says where to look, no map changes; + is out of the wall):"); R = []; files = []
    for nm, d, want in (("THE SIX", six, SIX), ("THE FIVE OLDER", five, SIX[1:])):
        K, D = load(d, want); files.append((os.path.basename(os.path.normpath(d)).replace("maps-", ""), D)); R.append(of_map(nm, K, W, say)[0]); del K
    w = word_of(*R, say=say); say("THE HOLES, a count (6.124 (7)):")
    for nm, D in files[:1] + more:
        holes(nm, W, D, sheet if sheet and os.path.exists(os.path.join(sheet, nm + ".z")) else None, say)
    if two:
        two_numbers((("THE SIX", six, SIX), ("THE FIVE OLDER", five, SIX[1:])), W, say, best := {})
        for nm, D in more:
            told_best(nm, best_of_file(D, W), int(W.size.sum()), False, say)
        if to:
            json.dump(dict(bar=BEST, six=dict(best["THE SIX"], map=files[0][0]), five=dict(best["THE FIVE OLDER"], map=files[1][0])), open(to, "w"))
    say(f"  {time.time() - t0:.0f} s."); return w


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        __import__("wall_looks_yard").selftest(*[v for v in sys.argv[1:] if v != "--selftest"])
    elif sys.argv[1:2] == ["read"] and len(sys.argv) >= 6:
        read(sys.argv[2:])
    else:
        print(__doc__); sys.exit(1)
