#!/usr/bin/env python3
"""
WHAT MADE THE FALSE SOLID PAST THE TWIN'S WALLS, AND WHAT MADE IT GROW: A PRINT (core session, 2026-12-31; docs/TWIN-TUNING.md 6.100, whose numbers were fixed before any run and are no words here). It mends nothing, moves nothing and drops nothing; no live step reads it.

walls_why.py (6.90) says by seven ways what made that solid, and called 98.8 of 285 sq ft "anything else". This one takes the same walls and the same lines (tune_shapes.py Walls, one inch and a half by half a foot at a time) for one made map, or for two of them UNDER ONE TIE AND ONE EVIDENCE, and splits the same false solid:
1. BY THE STEP of surfaces.py that made it (tune_tops.py's dump, study word tops), with the CEILINGS told by themselves (ARCore's planes facing down: a roof over open air seen from under, which structures.json hands on as solid) and the hot tub by name. A map made without the word has its ceilings all the same: a square that is 4 in structures.json and 7 in surfaces-map.json is one.
2. BY WHAT THE MEASURE COUNTED IT FOR: an empty cell of the twin's there; only the rule that the air 2.5 ft before a wall seen is empty; something the twin itself has built there; or something built OVERHEAD with none below: a real eave. And what a step brings by joining what stands beyond it to the wall.
3. BY WHO MADE IT: how many walks have cells there, which; of a ceiling, whose planes.
4. BY THE LOOKS: the walks' own raw depth, every laid photo: how many stopped in the square 2 to 6 ft up (no higher than it is drawn) and how many went through it and 1.5 ft on, a word for each 10 s of a walk. Beside it the same of the RIGHT squares, those the twin's wall runs through with their middle behind its face (what is before it is air, and a look along the wall goes through it rightly): a count that goes through those as well tells nothing.
5. BY THE DAYS of the walks, by how high it is drawn, and by how few walls hold it.
6. FOR A PAIR: what is new, what is gone, what changed hands; of the new, which of the walks added has cells in it; how much is drawn new and how much stood there before and is only joined to the wall now; and the growth with the ceilings out of both, less the walls they had hidden.
7. THE MEASURE'S OWN PART: the same maps by another tie and its evidence (--other), and the lidar alone.
8. --why (6.101): WHOSE CEILINGS ARE SEEN THROUGH, each asked at its own height: by the walk that drew it and by the others, and by how far apart two walks' are; and WALLS DRAWN TOO THICK, a print on the first half of the walls: the solid squares the looks go through to something solid just behind.
9. A MAP MADE WITH ceil-agree OR ceil-asked (square_looks.py), set beside the same map without: THE PASS RULES OF 6.101, their numbers fixed there before any run. The walls are dealt in two halves; the lock box is opened by --lockbox alone, once, after the rest has passed.

    python -I scan/tools/walls_split.py run <out.json> <made map's folder> [--beside <the folder it is set against>] --twin <clean.npz> <twin-map.json> --evidence <grid dir> <evidence dir> [--other <twin-map.json> <grid dir> <evidence dir>] [--walk <raw> <photos> <grids> ..] [--stands <walk>] [--why] [--lockbox]
    python -I scan/tools/walls_split.py --selftest [whole]      (whole: besides, surfaces.py's own dump, and all of it on files)

The log: counts, feet, square feet, walk ids and days. The file is private: it says where each square is.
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

FT = .3048
# the looks (4): no number of these is a word
LOW, PAST, CELLS, REACH, SPELL_S = (2., 6.), 1.5, 4, 16.4, 10.      # ft up; ft a look goes on past the square to have gone through it; cells of a photo in it to have a word; ft from the phone at most; s
FROM = 3                                                           # cells of a walk in a square (surfaces.py MIN_PTS) to have stood it
APART_DAYS = 7                                                     # walks further apart than this are of other days
# 6.100 (4): the words
ALL_OF, SOME_OF = .8, .5                                           # of "anything else", ceilings: YES from, NO under
GROWTH, BY_CEIL = 20., (.6, .3)                                    # sq ft a pair must part by to be asked; the share of it the ceilings carry: CEILINGS from, WALLS to
REAL, OVER_LEAST = (.6, .3), 20.                                   # of the ceilings the twin can speak over, built there: REAL from, PHANTOM to; sq ft it must speak of
OWN = .25                                                          # of the false solid that is no ceiling, on a thing the twin has: MEND THE MEASURE FIRST from
TELL, HARM = (.4, .2), (.2, .3)                                    # of it, more looks through than stopping: CAN from, CANNOT under; of the right squares the same: CAN to, CANNOT over (a pane reads deep: a right house in a made-up yard has 15 to 20)
# 6.101: the pass rules
DEAL = 6101                                                        # the 20 walls dealt in two halves
CEIL_CURE = dict(least=20, empty=.8, near=6., box=10, lost=1., real=3, fill=5., fall=5.)   # R2: sq ft the twin must speak of, the share of them empty up there, ft from the walls asked; R3: the same share, of so many in the lock box; R4: right wall squares, squares with a thing built overhead; R5: sq ft more of filling, and sq ft of false solid fewer in each half
TS_BUILT, TS_EMPTY = 2, 3                                              # the evidence's verdicts (tune_shapes.py BUILT, EMPTY)
DECK = dict(most=117, least=20, box=10, yes=.6, behind=.15, built=.25)      # 6.104, written before any run. D0: sq ft at most; D1: squares the twin must speak of (box: in the lock box, D6), the share of them with boards, and how far behind today's open decks; D2: built to empty at most
UP = 1.5                                                           # ft a look must end over a ceiling to have gone through it (square_looks.py RISE): the wall under a real eave stops a look past its height too
WALL_PRINT = dict(go=10., stop=5., ratio=(4., 2.), harm=.2, least=10, out=.3)          # sq ft of false solid that would go; right to wrong; right squares looked through, in all and in each step of so many asked; a step over this is left out for good
NEAR, FAR, BANDS, UNDER_TOP = 1., 4., ((1., 2.5), (2.5, 6.5)), .5   # a look ends within NEAR ft past a square: it stopped in it; up to FAR, on what is solid: behind it. Two bands of height, ft, and no nearer its top than this
BEHIND, WALKS, LOW_VOTES, PIECE, LAYERS, PANE = 3, 2, 2, 3, 3, 8.   # votes that ended behind, of so many walks; of the low band alone; squares in a piece; feet taken at most; ft between two that stopped the looks: a pane or a door
STEPS = ("the walks' own cells alone", "the lidar's shape alone, past the lidar's own roof", "the lidar's shape alone, on its own roof's squares", "both", "an ARCore wall plane", "filled", "A CEILING under the lidar's roof or a foot off it", "A CEILING elsewhere, where two walks' lie", "a hot tub by name", "none of these", "not told: made without the word tops")
OWNC, PASTR, ONR, BOTH, PLANE, FILL, CEIL_IN, CEIL_OUT, HOT, NONE_, UNTOLD = range(11)
CEILS, WALLISH = (CEIL_IN, CEIL_OUT), (OWNC, PASTR, ONR, BOTH, PLANE, FILL, HOT, NONE_, UNTOLD)
WORDS = ("an empty cell there, nothing over it", "BUILT OVERHEAD, none below: an eave", "neither empty nor built there, only the rule of 2.5 ft", "BUILT there, in reach of the wall's own", "BUILT there, farther off: a thing that stands", "BUILT OVERHEAD, none below, in reach of the wall's own: an eave or the wall")
AIR, EAVE, RULE, OWNWALL, THING, EAVE_IN = range(6)
TOPS = (("no height given", -1, 0), ("under 5 ft", 0, 5), ("5 to 8", 5, 8), ("over 8", 8, 99))
AREA = .125 / 2                                                    # sq ft to a step of a line: an inch and a half by half a foot


def say(s):
    print(s, flush=True)


base = lambda d: os.path.basename(os.path.normpath(d))  # noqa: E731
pc = lambda a, b: f"{100 * a / b:.0f}%" if b > 0 else "-"  # noqa: E731
un = lambda j, k: np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8).reshape(j["h"], j["w"])  # noqa: E731


def day(w):
    """A walk's id is the moment it began -> the day, Eastern"""
    from datetime import datetime, timedelta, timezone
    try:
        from zoneinfo import ZoneInfo
        z = ZoneInfo("America/New_York")
    except Exception:
        z = timezone(timedelta(hours=-5))
    return datetime.fromtimestamp(int(w) / 1000, z).strftime("%b %-d")


def days_of(ids):
    """The walks by the days they were made, a gap of over a week between two groups -> [(name, [ids])], the oldest first"""
    s = sorted(ids, key=int); G = []
    for w in s:
        if G and int(w) - int(G[-1][-1]) <= APART_DAYS * 864e5:
            G[-1].append(w)
        else:
            G.append([w])
    return [(day(g[0]) if day(g[0]) == day(g[-1]) else f"{day(g[0])} to {day(g[-1])}", g) for g in G]


# ---------------------------------------------------------------- the made map

class Made:
    """A made map on a frame of squares: what is solid, how high, which step made it, whose cells are in it"""

    def __init__(self, d, frame):
        J, K = (json.load(open(os.path.join(d, f))) for f in ("structures.json", "surfaces-map.json")); self.name = base(d).replace("maps-", ""); i0, j0, w, h = (int(J[k]) for k in ("i0", "j0", "w", "h")); self.frame = frame; self.H, self.W = frame[3] - frame[1], frame[2] - frame[0]
        if [K[k] for k in ("i0", "j0", "w", "h")] != [i0, j0, w, h]:
            raise SystemExit("structures.json and surfaces-map.json are not of one making")
        self.r, self.c = j0 - frame[1], i0 - frame[0]; self.shape = (h, w); put = self.put; k4 = un(J, "kinds") == 4; b = json.load(open(os.path.join(d, "lidar-built.json"))); self.solid, self.top = put(k4), put(un(J, "tops") * .1 / FT); self.ceil = put(k4 & (un(K, "kinds") == 7)); self.air = put(un(J, "roofUnder")) if J.get("roofUnder") else None; self.raw = J, K; self.deck, self.lid, self.by_ = (put(un(J, "deckUnder") * .1), put(un(J, "deckRoof") * .1), None) if J.get("deckUnder") and J.get("deckRoof") else (None, None, None); self.today = put(np.where(un(J, "kinds") == 5, un(J, "tops") * .1, 0.)); f = os.path.join(d, "walks.txt"); self.walks = open(f).read().split() if os.path.exists(f) else []; self.step = np.full((self.H, self.W), -1); n = self.H * self.W; self.cells = None; self.planes = None; self.why = ""; self.stood = self.wall = None
        L = np.zeros((self.H, self.W), bool); lk = un(b, "kinds"); r, c = np.nonzero(lk > 0); r, c = r + int(b["j0"]) - frame[1], c + int(b["i0"]) - frame[0]; q = (r >= 0) & (c >= 0) & (r < self.H) & (c < self.W); L[r[q], c[q]] = True; from_ = np.pad(L, 1); L = L.copy(); L[r[q], c[q]] = np.isin(lk[lk > 0][q], (1, 4)); self.roof = L; near = np.any([np.roll(np.roll(from_, a, 0), b_, 1) for a in (-1, 0, 1) for b_ in (-1, 0, 1)], 0)[1:-1, 1:-1]      # (a foot of slack about it, as surfaces.py roof_fp)
        self.step[self.solid] = UNTOLD; f = os.path.join(d, "square-tops.npz"); D = dict(np.load(f)) if os.path.exists(f) else None
        if D is not None and ("all_solid" not in D or [int(x) for x in D["grid"]] != [i0, j0, w, h] or (D["all_solid"] != k4).any()):
            self.why = "its dump of how each square was made is not of this map, or is from before 6.90: not read"; D = None
        self.by_ = put(D["deck_by"]) if D is not None and "deck_by" in D else None
        self.dump = D is not None; self.asked = {k[6:]: put(v) if v.shape == (h, w) else v.item() for k, v in D.items() if k.startswith("asked_")} if D is not None else {}      # (what square_looks.py was asked, and answered: 6.101)
        if D is not None:
            g = {k: put(D[f"all_{k}"]) for k in ("own", "shape", "plane", "fill")}; hot = put(D["all_hot"]) if "all_hot" in D else np.zeros((self.H, self.W), bool); way = np.zeros(h * w, int); way[D["at"]] = D["way"] if "way" in D else 0; hot |= put(way.reshape(h, w) == 9)
            self.step = np.where(self.solid, np.select([g["own"] & ~g["shape"], g["shape"] & ~g["own"] & ~L, g["shape"] & ~g["own"], g["own"], g["plane"] if "all_taken" not in D else put(D["all_taken"]), g["fill"], hot, g["plane"]], (OWNC, PASTR, ONR, BOTH, PLANE, FILL, HOT, PLANE), NONE_), -1)
            if "all_walls" in D:
                self.wall = put(D["all_walls"]).astype(bool); self.stood = self.ceil & self.wall      # (surfaces.py takes a wall of the walks' own away where a ceiling lies over it: with no ceiling there it would stand)
            self.else_ = self.solid & ~(g["own"] | g["shape"] | g["plane"] | g["fill"])
            if "walks" in D and D["walks"].shape[1] == len(self.walks):
                self.row = np.full(h * w, -1); self.row[D["at"]] = np.arange(len(D["at"])); self.row = put(self.row.reshape(h, w) + 1).astype(int) - 1; self.cells = D["walks"]
            if "ceil_at" in D:
                q = np.zeros(h * w, bool); q[D["ceil_at"]] = True
                if (q.reshape(h, w) != (k4 & (un(K, "kinds") == 7))).any():
                    self.why = "the ceilings of its dump are not those it handed on: whose they are is not read"
                else:
                    near = put(np.isin(np.arange(h * w), D["ceil_at"][D["ceil_lidar"]]).reshape(h, w)); self.planes = {k: D[f"ceil_{k}"] for k in ("low", "high", "far")}; r = np.full(h * w, -1); r[D["ceil_at"]] = np.arange(len(D["ceil_at"])); self.crow = put(r.reshape(h, w) + 1).astype(int) - 1
        self.step[self.ceil] = np.where(near, CEIL_IN, CEIL_OUT)[self.ceil]; self.n = n

    def put(self, a):
        """The map's own grid -> the frame"""
        out = np.zeros((self.H, self.W), a.dtype); h, w = a.shape; r, c = self.r, self.c; assert r >= 0 and c >= 0 and r + h <= self.H and c + w <= self.W; out[r:r + h, c:c + w] = a; return out

    def open(self, other=None, whole=False):
        """The solid with the ceilings taken out, but not where the walks' own wall cells stand under them (whole, or a map that does not say where: those too), nor where the other map has the square solid without one"""
        keep = np.zeros_like(self.ceil) if whole or self.stood is None else self.stood; return self.solid & ~(self.ceil & ~(keep if other is None else keep | other.solid & ~other.ceil))

    def by(self, at):
        """Of these squares, by walk of this map: its built cells there; None where that is not kept. Of a ceiling: a walk whose plane lies over it is given 999 (the cells under it are none of its making)"""
        if self.cells is None:
            return None
        r = self.row.ravel()[at]; o = np.where(r[:, None] >= 0, self.cells[np.maximum(r, 0)] if len(self.cells) else np.zeros((len(at), len(self.walks)), int), 0); c = self.ceil.ravel()[at]
        if c.any():
            if self.planes is None:
                o = o * ~c[:, None]
            else:
                o[c] = np.where(self.planes["low"][self.crow.ravel()[at[c]]] > 0, 999, 0)
        return o


def frame_of(dirs):
    """The least frame that holds every made map's squares -> (i0, j0, i1, j1), as tune_shapes.py wants its squares"""
    J = [json.load(open(os.path.join(d, "structures.json"))) for d in dirs]
    if any(abs(float(j["cellM"]) - FT) > 1e-6 for j in J):
        raise SystemExit("the map's squares are not a foot")
    return min(int(j["i0"]) for j in J), min(int(j["j0"]) for j in J), max(int(j["i0"]) + int(j["w"]) for j in J), max(int(j["j0"]) + int(j["h"]) for j in J)


# ---------------------------------------------------------------- the measure, and what it counted each step for

class Lines:
    """6.16's lines on the maps' squares by one tie and one evidence; every step of them where the twin was asked"""

    def __init__(self, frame, twin, evidence, roof, say):
        import tune_shapes as TS
        from types import SimpleNamespace
        TS.say = say; s = SimpleNamespace(frame=frame, w_=frame[2] - frame[0], h_=frame[3] - frame[1]); s.index = lambda e, n: TS.Squares.index(s, e, n); self.tw, self.sq = TS.Twin(*evidence, *twin), s; self.wl = wl = TS.Walls(self.tw, s, roof); self.n = wl.n
        if not wl.n:
            return
        x = wl.S[None, None, :] * FT; X, Z = wl.P[..., 0, None] + wl.nl[:, None, None, 0] * x, wl.P[..., 2, None] + wl.nl[:, None, None, 1] * x; self.E = self.tw.to_map(np.stack([X, np.broadcast_to(wl.P[..., 1, None], X.shape), Z], -1).reshape(-1, 3)).reshape(*X.shape, 3)      # (which square of the evidence each step lies in is asked by where it lies, not by the map's square)
        A = self.tw.M[:3, :3]; n = np.c_[wl.nl[:, 0], 0 * wl.nl[:, 0], wl.nl[:, 1]] @ A.T; self.N = n[:, :2] / np.maximum(np.hypot(*n[:, :2].T), 1e-9)[:, None]; self.face = wl.face

    def got(self, k, heights):
        """The twin's word at these steps, at each of these heights over its ground"""
        E = self.E[k]; return np.stack([np.where(i >= 0, self.tw.v[np.maximum(i, 0)], 0) for i in (self.wl.cell(E, h) for h in heights)])

    def word(self, k):
        """What the measure counted these steps for -> WORDS"""
        import tune_shapes as TS
        v, up = self.got(k, (.75, 1.25)), self.got(k, (1.75, 2.25, 2.75, 3.25, 3.75)); low = (v == TS.BUILT).any(0); s = np.broadcast_to(self.wl.S, self.wl.at.shape)[k]; empty = (v == TS.EMPTY).any(0) | (up[0] == TS.EMPTY); high = (up == TS.BUILT).any(0); return np.where(low, np.where(s < 1.7, OWNWALL, THING), np.where(high, np.where(s < 1.7, EAVE_IN, EAVE), np.where(empty, AIR, RULE)))      # (1.7 ft: the evidence's squares are half a metre, and one that the wall runs through is built)

    def __call__(self, solid):
        t = self.wl(solid); t["false"] = t["join"] & (self.wl.cls == 1); return t


def overhead(tw, m, at, each=False):
    """(each, 6.101: at every walk's own ceiling there, not at the middle of them, where two that part by 3 ft have none) THE CEILINGS OF THE WHOLE LOT, the lock box out: what the twin has over each square, at its height where the dump says it, else 6 to 12 ft up -> built with none below; empty; plant up there and nothing built; nothing said, or not to be told from a wall; not asked"""
    import tune_shapes as TS
    c, r = at % m.W, at // m.W; e, n = (c + m.frame[0] + .5) * FT, (r + m.frame[1] + .5) * FT; ask = lambda h: tw.verdict(tw.cell(e, n, h)[0]); low = np.stack([ask(np.full(len(at), h)) for h in (.75, 1.25)])  # noqa: E731
    if m.planes is not None and each:
        q = m.planes["low"][m.crow.ravel()[at]]; up = np.stack([np.where(q[:, i] > 0, ask(np.where(q[:, i] > 0, q[:, i], 2.5) + d), 0) for i in range(q.shape[1]) for d in (-.3, 0, .3)])
    elif m.planes is not None:
        q = m.planes["low"][m.crow.ravel()[at]]; h = np.array([np.median(v[v > 0]) if (v > 0).any() else 2.5 for v in q]); up = np.stack([ask(h + d) for d in (-.3, 0, .3)])
    else:
        up = np.stack([ask(np.full(len(at), h)) for h in (1.75, 2.25, 2.75, 3.25, 3.75)])
    b = (up == TS.BUILT).any(0) & ~(low == TS.BUILT).any(0); p = ~(up == TS.BUILT).any(0) & (up == TS.PLANT).any(0); x = ~(up == TS.BUILT).any(0) & (up == TS.EMPTY).any(0) & ~p; mine = np.stack([tw.cell(e, n, np.full(len(at), .75))[1]])[0] >= 0; return b & mine, x & mine, p & mine, mine & ~b & ~x & ~p, ~mine


# ---------------------------------------------------------------- the looks

def crossing(p, D):
    """A photo's columns of cells through squares a foot wide, their middles D (k, 2) from the phone, m -> square, column, how far off it goes in and comes out"""
    u = np.c_[np.sin(p["az"]), np.cos(p["az"])]; u = np.where(np.abs(u) < 1e-9, 1e-9, u); a, b = (D[:, None] - FT / 2) / u[None], (D[:, None] + FT / 2) / u[None]; i, o = np.minimum(a, b).max(2), np.maximum(a, b).min(2); k, j = np.nonzero((o > .3) & (i > 0) & (o - i > .25 * FT)); return k, j, i[k, j], o[k, j]


def voted(rows, K, G, walks):
    """(square, photo, cells through, cells that stopped) -> by square and walk: spells that went through, spells that stopped"""
    T, S = np.zeros((K, walks), int), np.zeros((K, walks), int)
    if not rows:
        return T, S
    k, g, a, b = (np.concatenate(x) for x in zip(*rows)); w = np.array([p["walk"] for p in G])[g]; sp = w * 1e6 + np.floor(np.array([p["t"] for p in G])[g] / SPELL_S); u, i = np.unique(np.c_[k, sp], axis=0, return_inverse=True); i = i.ravel(); m = np.bincount(i, a / (a + b)) / np.bincount(i); ks, ws = u[:, 0].astype(int), (u[:, 1] // 1e6).astype(int); np.add.at(T, (ks, ws), m > .5); np.add.at(S, (ks, ws), m <= .5); return T, S


def looks(G, E, low, N, walks, square_on=False, tall=None):
    """Every laid photo's raw depth on squares (E: their middles, m; low: the ground there; N: which way the wall behind looks). square_on: only what meets that wall under 60 degrees off it; tall: ft, how high each is drawn: a look over the top of what is drawn says nothing against it"""
    rows = []; hi = np.full(len(E), LOW[1]) if tall is None else np.where(tall > LOW[0], np.minimum(tall, LOW[1]), LOW[1])
    for g, p in enumerate(G):
        D = E - p["C"][:2]; near = np.flatnonzero(np.hypot(*D.T) < REACH * FT)
        if not len(near):
            continue
        k, j, i, o = crossing(p, D[near])
        if square_on and len(k):
            q = np.abs((np.c_[np.sin(p["az"]), np.cos(p["az"])][j] * N[near[k]]).sum(1)) > .5; k, j, i, o = k[q], j[q], i[q], o[q]
        if not len(k):
            continue
        z = (p["C"][2] + ((i + o) / 2)[:, None] * np.tan(p["els"])[None] - low[near[k]][:, None]) / FT; F = p["f"][j]; R = F * np.cos(p["els"])[None]; on = (z >= LOW[0]) & (z < hi[near[k]][:, None]) & (F > 0); thr = (on & (R >= o[:, None] + PAST * FT)).sum(1); end = (on & (R >= i[:, None]) & (R <= o[:, None])).sum(1); a, b = np.bincount(k, thr, len(near)), np.bincount(k, end, len(near)); q = np.flatnonzero(a + b >= CELLS)
        if len(q):
            rows.append((near[q], np.full(len(q), g), a[q], b[q]))
    return voted(rows, len(E), G, walks)


def over(G, E, low, h, walks, up_=0.):
    """THE LOOKS UP AT A CEILING, h m over the ground: those that stopped within a foot of it, those that went 1.5 ft on (up_, 6.101: and ended so many ft over it), and those whose cell is named sky (it has no depth) -> spells through or to the sky, spells stopped"""
    rows = []
    for g, p in enumerate(G):
        D = E - p["C"][:2]; near = np.flatnonzero(np.hypot(*D.T) < REACH * FT)
        if not len(near):
            continue
        k, j, i, o = crossing(p, D[near]); t = np.tan(p["els"])[None]; up = (low + h)[near[k]][:, None] - p["C"][2]
        with np.errstate(all="ignore"):
            x = np.where((t > .03) & (up > 0), up / t, np.inf)
        on = (x >= i[:, None]) & (x <= o[:, None]); F = p["f"][j]; x = np.where(on, x, 0) / np.cos(p["els"])[None]; thr = (on & ((F >= x + PAST * FT) & ((F - x) * np.sin(p["els"])[None] >= up_ * FT) | ((p["l"][j] == 4) & (F <= 0)))).sum(1); end = (on & (F > 0) & (np.abs(F - x) <= FT)).sum(1); a, b = np.bincount(k, thr, len(near)), np.bincount(k, end, len(near)); q = np.flatnonzero(a + b >= CELLS)
        if len(q):
            rows.append((near[q], np.full(len(q), g), a[q], b[q]))
    return voted(rows, len(E), G, walks)


# ---------------------------------------------------------------- the print

def table(m, L, t, say, head):
    """1 and 2: by step -> sq ft by step, by step and word, and the total with the ceilings taken out before anything is joined"""
    k = np.nonzero(t["false"]); at = L.wl.at[k]; st = m.step.ravel()[at]; w = L.word(k); A = AREA * np.bincount(st * 6 + w, minlength=66).reshape(11, 6); tot = float(A.sum()); past = ~m.roof.ravel()[at]
    say(f"{head}: {tot:.1f} sq ft past {L.n} ft of wall, joined to it, in air by the twin ({tot / L.n:.2f} a foot). BY THE STEP THAT MADE IT" + (f" ({m.why})" if m.why else "") + ":")
    out = {}
    for s in range(11):
        if A[s].sum() <= 0:
            continue
        other = L.wl((m.solid & (m.step != s))); lost = tot - float(AREA * (other["join"] & (L.wl.cls == 1)).sum()); q = st == s; out[STEPS[s]] = dict(sqft=float(A[s].sum()), past=float(AREA * (q & past).sum()), without=tot - lost, words=A[s].tolist())
        say(f"   {STEPS[s]}: {A[s].sum():.1f} sq ft, {pc(A[s].sum(), tot)}; {AREA * (q & past).sum():.1f} past the lidar's roof" + (f", {AREA * (q & m.wall.ravel()[at]).sum():.1f} with wall cells of the walks' own on it" if m.wall is not None and s not in (OWNC, BOTH) else "") + f"; without this step {tot - lost:.0f} in all, so {max(0., lost - A[s].sum()):.1f} more hangs on it for being joined through it. The twin there: " + "; ".join(f"{WORDS[x]} {A[s][x]:.1f}" for x in range(6) if A[s][x]) + ".")
    x = m.else_.ravel()[at] if m.dump else np.isin(st, CEILS); e, c, h, z = (float(AREA * (x & np.isin(st, v)).sum()) for v in (range(11), CEILS, (HOT,), (NONE_, OWNC, PASTR, ONR, BOTH, PLANE, FILL))); say(f"   ALL OF IT, what the twin has there: " + "; ".join(f"{WORDS[x]} {A[:, x].sum():.1f} ({pc(A[:, x].sum(), tot)})" for x in range(6)) + ".")
    if m.dump:
        p = float(AREA * (np.isin(st, CEILS) & ~x).sum()); say(f"   walls_why.py's \"anything else\" is here {e:.1f} sq ft: ceilings {c:.1f}, a hot tub {h:.1f}, none of these {z:.1f}" + (f"; {p:.1f} more of the ceilings stood there under its other ways, by a plane or cells there too" if p else "") + ".")
    bare = L.wl(m.open()); own_ = float(AREA * m.stood.ravel()[at].sum()) if m.stood is not None else 0.; b = float(AREA * (bare["join"] & (L.wl.cls == 1)).sum()); T = m.top.ravel()[at]; say(f"   WITH THE CEILINGS TAKEN OUT BEFORE ANYTHING IS JOINED: {b:.0f} sq ft ({b / L.n:.2f} a foot)" + (f"; left in, {own_:.1f} of them where the walks' own wall cells stand too, for with no ceiling there the map would have that wall" if m.stood is not None else "; the walks' own walls under them go with them, for this map does not say where they stand") + f". By how high it is drawn: " + "; ".join(f"{nm} {AREA * (np.isin(st, CEILS) & (T > a) & (T <= z)).sum():.0f} of ceilings and {AREA * (~np.isin(st, CEILS) & (T > a) & (T <= z)).sum():.0f} of the rest" for nm, a, z in TOPS) + ".")
    air = {}
    if m.air is not None:      # (surfaces.py's word roof-open, 6.102: another way of counting, and no gain: the squares and their tops are what they were)
        on = (m.air >= 15) & (m.air < 255); o = L.wl(m.solid & ~on); v = float(AREA * (o["join"] & (L.wl.cls == 1)).sum()); off = int(((m.air > 0) & ~m.ceil).sum()); air = dict(air=v, air_squares=int(on.sum()), air_blind=int((m.air == 255).sum()), air_off=off)
        say(f"   ROOFS OVER OPEN AIR NOT COUNTED AS WALL (roof-open, 6.102; a way of counting and no gain): {v:.1f} sq ft ({v / L.n:.2f} a foot; {tot:.1f} and {tot / L.n:.2f} as it was always counted). The layer has {int(on.sum())} sq ft with an underside and {int((m.air == 255).sum())} without; " + ("all of it lies on ceilings handed on as solid." if not off else f"MIND: {off} sq ft of it lie on NO ceiling handed on as solid."))
    f = np.sort([AREA * (t["false"][L.face == x]).sum() for x in np.unique(L.face)])[::-1]; say(f"   By wall: of {len(f)} the first holds {pc(f[0], tot)}, the first three {pc(f[:3].sum(), tot)}.")
    return dict(total=tot, foot=tot / L.n, steps=out, stood=own_, else_=dict(all=e, ceilings=c, hot=h, none=z), bare=b, words=A.sum(0).tolist(), rest=[float(A[list(WALLISH)][:, x].sum()) for x in range(6)], **air)


def who(m, L, t, say):
    """3 and 5: how many walks have cells in it, and which; and whose planes a ceiling is"""
    k = np.nonzero(t["false"]); at = L.wl.at[k]; st = m.step.ravel()[at]; C = m.by(at)
    if C is None:
        say("   BY WHOSE CELLS: not told, " + ("the map does not say it (made without the word tops)." if not m.dump else "the walks of the dump and those of the map are not as many.")); return {}
    on = C >= FROM; n = on.sum(1); q = ~np.isin(st, CEILS); share = lambda s: "; ".join(f"{a} {AREA * (s & b).sum():.0f}" for a, b in (("no walk", n == 0), ("one", n == 1), ("two", n == 2), ("three or more", n > 2)) if (s & b).any())  # noqa: E731
    say(f"   BY WHOSE CELLS (a walk with {FROM} or more in the square), sq ft: what is no ceiling: {share(q)}. By walk, any with others / alone: " + "; ".join(f"walk {i + 1} ({w}, {day(w)}) {AREA * (q & on[:, i]).sum():.0f} / {AREA * (q & on[:, i] & (n == 1)).sum():.0f}" for i, w in enumerate(m.walks)) + ".")
    if (~q).any() and m.planes is not None:
        r = m.crow.ravel()[at[~q]]; P = {x: v[r] for x, v in m.planes.items()}; has = P["low"] > 0; lo, hi = np.where(has, P["low"], np.inf).min(1), P["high"].max(1); far = np.where(has, P["far"], np.inf).min(1); two = has.sum(1) > 1
        say(f"   WHOSE CEILINGS, sq ft: " + share(~q) + ". By walk, any with others / alone: " + "; ".join(f"walk {i + 1} {AREA * has[:, i].sum():.0f} / {AREA * (has[:, i] & ~two).sum():.0f}" for i in range(len(m.walks)) if has[:, i].any()) + f". They lie {np.median(lo[np.isfinite(lo)]) / FT if np.isfinite(lo).any() else 0:.1f} ft up in the middle; where two or more walks' do, {AREA * (two & (hi - lo > FT)).sum():.0f} of {AREA * two.sum():.0f} sq ft are planes over a foot apart in height; {AREA * (far > 2).sum():.0f} lie over 2 ft from the nearest thing built that any of those walks saw at that height.")
    elif (~q).any():
        say("   WHOSE CEILINGS: not told, the map was made before the dump said it.")
    return dict(none=float(AREA * (q & (n == 0)).sum()), one=float(AREA * (q & (n == 1)).sum()))


def ceilings(m, L, say):
    """The ceilings of the whole lot, by the twin"""
    at = np.flatnonzero(m.ceil); b, x, p, u, no = overhead(L.tw, m, at) if len(at) else (np.zeros(0, bool),) * 5; top = m.top.ravel()[at] > 0; o = m.step.ravel()[at] == CEIL_OUT; far = None
    if m.planes is not None and len(at):
        far = np.where(m.planes["low"] > 0, m.planes["far"], np.inf).min(1)[m.crow.ravel()[at]]
    n = lambda s: f"built {(b & s).sum()}, empty {(x & s).sum()}, plant {(p & s).sum()}, nothing said or a wall's own cell {(u & s).sum()}, not asked {(no & s).sum()}"  # noqa: E731
    say(f"THE CEILINGS HANDED ON AS SOLID, THE WHOLE LOT of {m.name}: {len(at)} sq ft, {o.sum()} of them where two walks' lie and no roof of the lidar's; {(~top).sum()} have no height given, so the fused model does not stand them. What the twin has up there, sq ft (built: with none below; not asked: the lock box, or off its squares): under the lidar's roof, {n(~o)}; ELSEWHERE, {n(o)}" + (f"; of these over 2 ft from anything those walks saw at that height, {n(o & (far > 2))}" if far is not None and (o & (far > 2)).any() else "") + ".")
    c = lambda s: dict(built=int((b & s).sum()), empty=int((x & s).sum()), plant=int((p & s).sum()), unsaid=int((u & s).sum()), not_asked=int((no & s).sum()))  # noqa: E731
    return dict(all=len(at), out=int(o.sum()), no_top=int((~top).sum()), under=c(~o), elsewhere=c(o))


def dealt(L, v, n=1000):
    """A number by foot, the walls dealt again, whole -> 5% and 95% of its sum"""
    f = np.unique(L.face, return_inverse=True)[1].ravel(); s = np.bincount(f, v); g = np.random.default_rng(6100); return [float(x) for x in np.percentile([s[g.integers(0, len(s), len(s))].sum() for _ in range(n)], (5, 95))]


def pair(a, b, L, ta, tb, say):
    """6: from a to b, one tie, one evidence"""
    A, B = ta["false"], tb["false"]; new, gone, both = B & ~A, A & ~B, A & B; q = lambda s: float(AREA * s.sum()); at = L.wl.at; D = AREA * (B.sum((1, 2)).astype(float) - A.sum((1, 2))); lo, hi = dealt(L, D); f = np.array([D[L.face == x].sum() for x in np.unique(L.face)])
    say(f"FROM {a.name} TO {b.name}, ONE TIE AND ONE EVIDENCE: {q(A):.0f} to {q(B):.0f} sq ft, {q(B) - q(A):+.0f} ({lo:+.0f} to {hi:+.0f} with the {len(f)} walls dealt again, 90%); new {q(new):.0f}, gone {q(gone):.0f}. It grew at {(f > 1).sum()} walls and shrank at {(f < -1).sum()}; the one that grew most has {f.max():.0f}.")
    sb, sa = b.step.ravel()[np.maximum(at, 0)], a.step.ravel()[np.maximum(at, 0)]; had = a.solid.ravel()[np.maximum(at, 0)]; k = np.nonzero(new); w = L.word(k); s = sb[k]; h = had[k]; O = {}
    for x in range(11):
        i = s == x; j = gone & (sa == x)
        if not i.any() and not j.any():
            continue
        O[STEPS[x]] = dict(new=float(AREA * i.sum()), joined=float(AREA * (i & h).sum()), gone=q(j), words=[float(AREA * (i & (w == y)).sum()) for y in range(6)]); say(f"   {STEPS[x]}: new {AREA * i.sum():.1f}" + (f" ({AREA * (i & h).sum():.1f} of it stood before and is only joined to the wall now)" if (i & h).any() else "") + f", gone {q(j):.1f}" + ("; the twin at the new: " + "; ".join(f"{WORDS[y]} {AREA * (i & (w == y)).sum():.1f}" for y in range(6) if (i & (w == y)).any()) if i.any() else "") + ".")
    m = [(q(both & (sa == x) & (sb == y)), x, y) for x in range(11) for y in range(11) if x != y and UNTOLD not in (x, y)]; m = [z for z in sorted(m, reverse=True) if z[0] >= .5][:6]; say("   CHANGED HANDS, false in both, by another step now: " + ("; ".join(f"{v:.1f} sq ft from [{STEPS[x]}] to [{STEPS[y]}]" for v, x, y in m) if m else "none to speak of" if a.dump and b.dump else "not told") + ".")
    G = {}; left = ", but left in where the other map has it solid without one" + (" or the walks' own wall cells stand under it" if a.dump and b.dump else "")
    for nm, no in (("the ceilings", CEILS), ("the filling", (FILL,)), ("the walks' own cells and planes", (OWNC, PLANE))) if a.dump and b.dump else (("the ceilings", CEILS),):
        x = [L.wl(z.open(o, not (a.dump and b.dump)) if no is CEILS else z.solid & ~np.isin(z.step, no))["join"] & (L.wl.cls == 1) for z, o in ((a, b), (b, a))]; d = AREA * (x[1].sum((1, 2)).astype(float) - x[0].sum((1, 2))); lo, hi = dealt(L, d); G[nm] = [q(x[0]), q(x[1])]; say(f"   THE GROWTH WITH {nm.upper()} OUT OF BOTH before anything is joined{left if no is CEILS else ''}: {q(x[0]):.0f} to {q(x[1]):.0f}, {q(x[1]) - q(x[0]):+.0f} ({lo:+.0f} to {hi:+.0f}).")
    add = [w_ for w_ in b.walks if w_ not in a.walks]; C = b.by(at[k]); brought = {}
    if add and C is not None and set(a.walks) <= set(b.walks):
        on = C >= FROM; new_ = np.array([w_ in add for w_ in b.walks]); mine, old = on[:, new_].any(1), on[:, ~new_].any(1)
        for nm, z in (("ceilings", np.isin(s, CEILS)), ("the rest", ~np.isin(s, CEILS))):
            if z.any() and not (nm == "ceilings" and b.planes is None):
                v = [float(AREA * (z & c).sum()) for c in (mine & ~old, mine & old, ~mine & old, ~mine & ~old)]; brought[nm] = v; what = ("the added walks' planes alone", "theirs over another walk's", "other walks' alone", "nobody's known") if nm == "ceilings" else ("only the added walks have cells there", "they and others", "others alone", "nobody has: drawn between or by the lidar's shape"); say(f"   WHO BROUGHT WHAT IS NEW, {nm}, sq ft: " + "; ".join(f"{x} {y:.1f}" for x, y in zip(what, v)) + (". By walk added: " + "; ".join(f"{w_} ({day(w_)}) in {AREA * (z & on[:, i]).sum():.1f}" for i, w_ in enumerate(b.walks) if w_ in add) if len(add) > 1 else "") + ".")
        if np.isin(s, CEILS).any() and b.planes is None:
            say("   WHO BROUGHT THE NEW CEILINGS: not told, the map was made before the dump said it.")
    else:
        say("   WHO BROUGHT WHAT IS NEW: not told, " + ("the one is not the other with walks added." if not add or not set(a.walks) <= set(b.walks) else "the map does not say whose cells are where.") + (f" The walks added: {', '.join(f'{w_} ({day(w_)})' for w_ in add)}." if add else ""))
    return dict(old=q(A), new_=q(B), new=q(new), gone=q(gone), steps=O, without=G, brought=brought, added=add)


def seen(m, L, t, G, ground, ids, say, new=None):
    """4 and 5: the looks through each false square and those that stopped, beside the squares the twin's walls run through"""
    wl = L.wl; k = np.nonzero(t["false"]); at = wl.at[k]; near = np.abs(wl.S)[None, None, :] <= .51; r = np.nonzero(near & (wl.at >= 0) & (wl.runs & m.solid.ravel() & ~m.ceil.ravel())[np.maximum(wl.at, 0)]); u, i1 = np.unique(np.r_[at, wl.at[r]], return_index=True); foot = np.r_[k[0], r[0]][i1]; c, rr = u % m.W, u // m.W; E = np.c_[c + m.frame[0] + .5, rr + m.frame[1] + .5] * FT; low = ground(E); ok = np.isfinite(low); low = np.where(ok, low, 1e6); ra = wl.at[r]; rc = np.c_[ra % m.W + m.frame[0] + .5, ra // m.W + m.frame[1] + .5] * FT; behind = wl.S[r[2]] * FT + ((rc - L.E[r][:, :2]) * L.N[r[0]]).sum(1) <= 0; edge = np.unique(ra[~behind]); right = np.setdiff1d(ra, edge); J = {}; st = m.step.ravel()[at]; f = np.searchsorted(u, at); q = ~np.isin(st, CEILS); g = np.searchsorted(u, right); O = {}
    for nm, on in (("ALL LOOKS", False), ("ONLY THOSE UNDER 60 DEGREES OFF THE WALL'S OWN FACING", True)):
        T, S = looks(G, E, low, L.N[foot], len(ids), on, m.top.ravel()[u]); a, b = T.sum(1), S.sum(1); more, stop, no = a > b, (b >= a) & (b > 0), a + b == 0; say(f"THE LOOKS, 2 to 6 ft up and under the top as drawn, {nm}, sq ft: " + "; ".join(f"{STEPS[s]}: {AREA * (more[f] & (st == s)).sum():.1f} more went through, {AREA * (stop[f] & (st == s)).sum():.1f} as many or more stopped, {AREA * (no[f] & (st == s)).sum():.1f} nobody" for s in range(11) if (st == s).any()) + ".")
        x, y = float((more[f] & q).sum()), float(q.sum()); seen_ = ~no[g]; h = float((more[g] & seen_).sum()), float(seen_.sum()); O[on] = (x / y if y else None, h[0] / h[1] if h[1] else None, int(h[1])); say(f"   What is no ceiling: more through than stopped on {pc(x, y)} of it. THE RIGHT SQUARES, those the twin's wall runs through with their middle behind its face: on {pc(*h)} of the {h[1]:.0f} that anybody looked at ({len(right)} asked).")
        if not on:
            J = dict(T=T, S=S)
    T, S = J["T"], J["S"]; D = days_of(ids); C = m.by(at); sq = lambda z: float(AREA * z.sum()); later = 0.  # noqa: E731
    if len(D) > 1:
        ga = [np.array([w in g_ for w in ids]) for _, g_ in D]; Th, Sh = (np.stack([V[:, x].sum(1) for x in ga], 1)[f] for V in (T, S)); say("   BY THE DAYS of the walks, what is no ceiling, sq ft: " + "; ".join(f"{nm} ({len(g_)} walks): stopped more {sq(q & (Sh[:, i] >= Th[:, i]) & (Sh[:, i] > 0)):.0f}, went through more {sq(q & (Th[:, i] > Sh[:, i])):.0f}, did not look {sq(q & (Th[:, i] + Sh[:, i] == 0)):.0f}" for i, (nm, g_) in enumerate(D)) + ".")
        n = np.array([next(i for i, (_, g_) in enumerate(D) if w in g_) for w in m.walks]) if C is not None and set(m.walks) <= set(ids) else None
        if n is not None:
            on = np.stack([(C[:, n == i] >= FROM).any(1) for i in range(len(D))], 1); first = np.where(on.any(1), on.argmax(1), 0); before = np.array([Th[i, :x].sum() >= 2 and Sh[i, :x].sum() == 0 for i, x in enumerate(first)]) if len(first) else np.zeros(0, bool); z = q & on.any(1) & (first > 0); later = sq(z & before); say(f"   A THING THAT CAME BETWEEN? Of what is no ceiling, {sq(z):.1f} sq ft has cells of later days alone; on {later:.1f} of it the earlier days looked through twice or more and never stopped (a thing that stands there now, or a later walk out of place: this cannot tell which)." + ("" if new is None else f" Of the solid that is NEW against the other map: {sq(z & new[k]):.1f} and {sq(z & before & new[k]):.1f}."))
    if m.planes is not None and m.ceil.any():
        cq = np.flatnonzero(m.ceil); E2 = np.c_[cq % m.W + m.frame[0] + .5, cq // m.W + m.frame[1] + .5] * FT; g2 = ground(E2); p = m.planes["low"][m.crow.ravel()[cq]]; h = np.array([np.median(v[v > 0]) if (v > 0).any() else np.nan for v in p]); T2, S2 = over(G, E2, np.where(np.isfinite(g2), g2, 1e6), h, len(ids)); a, b = T2.sum(1), S2.sum(1); x, y = overhead(L.tw, m, cq)[:2]; o = m.step.ravel()[cq] == CEIL_OUT; say(f"THE LOOKS UP AT THE CEILINGS, the whole lot, sq ft of {len(cq)}: more went through or to the sky on {(a > b).sum()}, as many or more stopped at it on {((b >= a) & (b > 0)).sum()}, nobody on {(a + b == 0).sum()}. Where the twin has something built up there: {(x & (a > b)).sum()}, {(x & (b >= a) & (b > 0)).sum()}, {(x & (a + b == 0)).sum()}; where it has empty air: {(y & (a > b)).sum()}, {(y & (b >= a) & (b > 0)).sum()}, {(y & (a + b == 0)).sum()}. ELSEWHERE THAN THE LIDAR'S ROOF, where the twin has empty air: {(o & y & (a > b)).sum()}, {(o & y & (b >= a) & (b > 0)).sum()}, {(o & y & (a + b == 0)).sum()}.")
    return dict(tell=O[False], tell_on=O[True], later=later, squares=[dict(at=[int(x % m.W + m.frame[0]), int(x // m.W + m.frame[1])], through=T[i].tolist(), stopped=S[i].tolist(), step=int(m.step.ravel()[x]), right=bool(np.isin(x, right))) for i, x in enumerate(u)])


# ---------------------------------------------------------------- 6.101: whose ceilings are seen through

def whose(m, L, G, ground, ids, say):
    """Every walk's ceiling asked at ITS OWN height, a look through only where it ended over it: does the walk that drew it see through it itself, do the others; and where two walks' lie, does their being of one height say which are real"""
    if m.planes is None or not m.ceil.any():
        say("WHOSE CEILINGS ARE SEEN THROUGH: not told, " + ("there is none." if not m.ceil.any() else "the map does not say whose they are (made without the word tops, or before 6.100).")); return {}
    at = np.flatnonzero(m.ceil); P = m.planes["low"][m.crow.ravel()[at]]; hi = m.planes["high"][m.crow.ravel()[at]]; r, w = np.nonzero(P > 0); E = np.c_[at % m.W + m.frame[0] + .5, at // m.W + m.frame[1] + .5] * FT; g = ground(E); g = np.where(np.isfinite(g), g, 1e6); T, S = over(G, E[r], g[r], P[r, w], len(ids), UP); mine = np.array([ids.index(x) if x in ids else -1 for x in m.walks])[w]; k = np.arange(len(r)); own = np.stack([np.where(mine >= 0, X[k, mine], 0) for X in (T, S)]); rest = np.stack([X.sum(1) for X in (T, S)]) - own; B, X = overhead(L.tw, m, at, True)[:2]; O = {}
    say3 = lambda t, z: f"through {(t > z).sum()}, stopped {((z >= t) & (z > 0)).sum()}, nobody {(t + z == 0).sum()}"  # noqa: E731
    say(f"WHOSE CEILINGS ARE SEEN THROUGH (6.101; each asked at its own height, and gone through only where the look ended {UP} ft over it), squares: " + "; ".join(f"walk {i + 1} ({x}) drew {(w == i).sum()}: its own looks {say3(*own[:, w == i])}; the others' {say3(*rest[:, w == i])}" for i, x in enumerate(m.walks) if (w == i).any()) + ".")
    n = len(at); a, b = T.sum(1), S.sum(1); thru, stop, none = np.ones(n, bool), np.zeros(n, bool), np.ones(n, bool); np.logical_and.at(thru, r, (a > b) | (a + b == 0)); np.logical_or.at(stop, r, (b >= a) & (b > 0)); np.logical_and.at(none, r, a + b == 0); thru &= ~none; d = np.full(n, np.inf)
    for i in range(P.shape[1]):
        for j in range(i):
            q = (P[:, i] > 0) & (P[:, j] > 0); d = np.where(q, np.minimum(d, np.maximum(0, np.maximum(P[:, i] - hi[:, j], P[:, j] - hi[:, i])) / FT), d)
    out = m.step.ravel()[at] == CEIL_OUT
    for nm, q in (("under the lidar's roof or a foot off it", ~out), ("elsewhere, two walks' within a foot of each other", out & (d <= 1)), ("elsewhere, 1 to 2 ft apart", out & (d > 1) & (d <= 2)), ("elsewhere, over 2 ft apart", out & (d > 2) & np.isfinite(d))):
        O[nm] = dict(n=int(q.sum()), through=int((q & thru).sum()), stopped=int((q & stop).sum()), nobody=int((q & none).sum()), built=int((q & B).sum()), empty=int((q & X).sum())); v = O[nm]; say(f"   {nm}: {v['n']} sq ft; the looks went through every ceiling there on {v['through']}, stopped at one on {v['stopped']}, nobody looked on {v['nobody']}; the twin has something built within a foot of one of them on {v['built']}, empty air on {v['empty']}" + (f"; built and gone through {(q & B & thru).sum()}, built and stopped at {(q & B & stop).sum()}" if (q & B).any() else "") + ".")
    say("   (Apart by the middle height of each outline over its own walk's ground, as this map kept them: on a slope two outlines of one level roof part by it too. ceil-agree asks by their levels.)"); return O


# ---------------------------------------------------------------- 6.101: walls drawn too thick, a print

def ask_walls(G, solid, at, top, low, frame, nw):
    """The solid squares `at` (low: the ground there, m; top: ft as drawn, 0 not known), each asked of the looks that came to it before anything else solid -> by band: spells by (ended behind it on what is solid, stopped in it, else), square and walk"""
    import square_looks as SQ
    H, W = solid.shape; E = np.c_[at % W + frame[0] + .5, at // W + frame[1] + .5] * FT; rows = tuple([] for _ in BANDS); step = np.arange(.25, REACH + 3, .25) * FT; tp = np.where(top > 0, top, 99.) - UNDER_TOP; sol = np.pad(solid, 1)
    inside = lambda x, y: sol[np.clip(np.floor(y / FT).astype(int) - frame[1] + 1, 0, H + 1), np.clip(np.floor(x / FT).astype(int) - frame[0] + 1, 0, W + 1)]  # noqa: E731
    for p in G:
        C = p["C"]; D = E - C[:2]; near = np.flatnonzero(np.hypot(*D.T) < REACH * FT)
        if not len(near):
            continue
        k, j, i, o = crossing(p, D[near]); U = np.c_[np.sin(p["az"]), np.cos(p["az"])]; hit = inside(C[0] + U[:, :1] * step, C[1] + U[:, 1:] * step); first = np.where(hit.any(1), step[hit.argmax(1)], 1e9); q = i <= first[j] + .25 * FT; k, j, i, o = k[q], j[q], i[q], o[q]      # (the first solid thing it meets, or it is no look at this one: what is seen through a window judges nothing indoors)
        if not len(k):
            continue
        z = (C[2] + ((i + o) / 2)[:, None] * np.tan(p["els"])[None] - low[near[k]][:, None]) / FT; F = p["f"][j]; R = F * np.cos(p["els"])[None]; past = (R - o[:, None]) / FT; ok = (F > 0) & (R >= i[:, None]); stop = ok & (past <= NEAR); deep = ok & (past > NEAR); beh = deep & (past <= FAR) & inside(C[0] + U[j][:, :1] * R, C[1] + U[j][:, 1:] * R)
        for n, (a, b) in enumerate(BANDS):
            on = (z >= a) & (z < np.minimum(b, tp[near[k]])[:, None]); v = np.stack([np.bincount(k, (on & x).sum(1), len(near)) for x in (beh, stop, deep & ~beh)], 1); y = np.flatnonzero(v.sum(1) >= CELLS)
            if len(y):
                rows[n].append((near[y], np.full(len(y), p["walk"]), np.full(len(y), int(p["t"] // SPELL_S)), v[y]))
    return [SQ.spells(x, len(at), nw, 3) for x in rows]


def thick(V, walks=slice(None)):
    """By square, of these walks: is it drawn before the wall (3 votes behind it from 2 walks, over half of all; of the low band alone 2, over half), and is it held: looked at, and half or more did not end behind it"""
    lo, hi = (v[:, :, walks] for v in V); b = lo[0] + hi[0]; n = (lo.sum(0) + hi.sum(0)).sum(1); t = b.sum(1); l, ln = lo[0].sum(1), lo.sum((0, 2)); return (t >= BEHIND) & ((b > 0).sum(1) >= WALKS) & (2 * t > n) & (l >= LOW_VOTES) & (2 * l > ln), (n >= 2) & (2 * t <= n)


def settle(cand, held):
    """No pane or door (a square on the straight line between two that stopped the looks, no more than PANE ft between them, stays), no piece under three squares"""
    from scipy import ndimage
    r = PANE + 1; h = np.argwhere(held).astype(float); shut = np.zeros_like(cand); S8 = np.ones((3, 3))
    for y, x in np.argwhere(cand):
        d = h - (y, x); d = d[(d * d).sum(1) <= r * r]
        if len(d) > 1:
            t = d[None] - d[:, None]; n = np.hypot(t[..., 0], t[..., 1]); between = (n > 0) & (n <= r) & ((d[:, None] * d[None]).sum(-1) < 0); shut[y, x] = (between & (np.abs(np.outer(d[:, 0], d[:, 1]) - np.outer(d[:, 1], d[:, 0])) <= .75 * n)).any()
    g = cand & ~shut; lab, _ = ndimage.label(g, S8); z = np.bincount(lab.ravel()); ok = z >= PIECE; ok[0] = False; return ok[lab], shut


def before_the_wall(G, solid, spare, top, ground, frame, nw):
    """The outer squares of what is solid, a foot at a time, three at most -> those that would go, by square the votes behind and all votes, those left as a pane or a door, the squares asked, by foot how many; and of the first foot, a walk left out: (askings it bears out, askings, squares)"""
    from scipy import ndimage
    s = solid.copy(); gone, held, seen_, shut = (np.zeros_like(s) for _ in range(4)); beh, votes = np.zeros(s.size, int), np.zeros(s.size, int); layers = []; J = [0, 0, set()]
    for turn in range(LAYERS):
        at = np.flatnonzero(s & ~spare & ~seen_ & ndimage.binary_dilation(~np.pad(s, 1, constant_values=True), np.ones((3, 3)))[1:-1, 1:-1])
        if not len(at):
            break
        low = ground(np.c_[at % s.shape[1] + frame[0] + .5, at // s.shape[1] + frame[1] + .5] * FT); V = ask_walls(G, s, at, top.ravel()[at], np.where(np.isfinite(low), low, 1e6), frame, nw); a, h = thick(V); c = np.zeros(s.size, bool); c[at[a]] = True; held.ravel()[at[h]] = True; seen_.ravel()[at] = True; beh[at] = (V[0][0] + V[1][0]).sum(1); votes[at] = (V[0].sum(0) + V[1].sum(0)).sum(1); g, x = settle(c.reshape(s.shape), held); shut |= x; layers.append(int(g.sum()))
        for y in range(nw) if turn == 0 else ():
            a, h = thick(V, np.arange(nw) != y); c, e = np.zeros(s.size, bool), np.zeros(s.size, bool); c[at[a]] = True; e[at[h]] = True; k = settle(c.reshape(s.shape), e.reshape(s.shape))[0].ravel()[at]; b, n = (V[0][0] + V[1][0])[:, y], (V[0].sum(0) + V[1].sum(0))[:, y]; k = k & (n > 0); J[0] += int((2 * b[k] > n[k]).sum()); J[1] += int(k.sum()); J[2] |= set(at[k].tolist())
        if not g.any():
            break
        s &= ~g; gone |= g
    return dict(gone=gone, beh=beh.reshape(s.shape), votes=votes.reshape(s.shape), shut=shut, asked=seen_, layers=layers, out=(J[0], J[1], len(J[2])))


def halves(L):
    """The walls dealt -> by foot: is its wall one of the first half"""
    f = np.unique(L.face); g = np.random.default_rng(DEAL).permutation(len(f)); return np.isin(L.face, f[g[:(len(f) + 1) // 2]])


def true_squares(m, L):
    """The squares the twin's walls run through with their middle behind the face, by the half of the walls they belong to; and how far each square's middle lies from the walls asked, ft"""
    from scipy.spatial import cKDTree
    wl = L.wl; h = halves(L); near = np.abs(wl.S)[None, None, :] <= .51; k = np.nonzero(near & (wl.at >= 0) & wl.runs[np.maximum(wl.at, 0)]); a = wl.at[k]; c = np.c_[a % m.W + m.frame[0] + .5, a // m.W + m.frame[1] + .5] * FT; back = wl.S[k[2]] * FT + ((c - L.E[k][:, :2]) * L.N[k[0]]).sum(1) <= 0; out = []
    for on in (h, ~h):
        q = np.zeros(m.n, bool); q[a[back & on[k[0]]]] = True; out.append(q)
    y, x = np.indices((m.H, m.W)); d = cKDTree(L.E[:, :, wl.i0, :2].reshape(-1, 2)).query(np.c_[(x.ravel() + m.frame[0] + .5) * FT, (y.ravel() + m.frame[1] + .5) * FT])[0] / FT; return out, d


def thick_word(sq, ratio, right, out, left):
    """right: {step: (looked through, asked)}. sq: sq ft of false solid that would go; left: the same without the steps left out -> the print's word"""
    C = WALL_PRINT; x, n = (sum(v[i] for v in right.values()) for i in (0, 1)); bad = x > C["harm"] * n or any(v[0] > C["harm"] * v[1] for v in right.values() if v[1] >= C["least"])
    return "STOP" if sq < C["stop"] or ratio < C["ratio"][1] else "CLOSED" if out and left < C["go"] else "GO" if sq >= C["go"] and ratio >= C["ratio"][0] and n >= C["least"] and not bad else "BETWEEN"


def thick_print(b, L, G, ground, ids, say):
    """WHAT WOULD GO of the walls drawn too thick, told of the first half of the walls alone, the ceilings out before anything is joined (they are asked by square_looks.py)"""
    from scipy import ndimage
    C = WALL_PRINT; h = halves(L); base_ = b.open(); own = np.isin(b.step, (OWNC, BOTH)) & (b.wall if b.wall is not None else True) | (b.stood if b.stood is not None else False); K = before_the_wall(G, base_, own & base_, b.top, ground, b.frame, len(ids)); gone = K["gone"]; (right, _), _ = true_squares(b, L); at = np.flatnonzero(right & base_.ravel()); v, w = K["votes"].ravel()[at], K["beh"].ravel()[at]; st = b.step.ravel()[at]; look = v > 0; T = {}; out = []
    for nm, s in (("the lidar's shape alone", (PASTR, ONR)), ("a wall plane", (PLANE,)), ("filled", (FILL,))):
        q = look & np.isin(st, s); x = int((2 * w[q] > v[q]).sum()); T[nm] = (x, int(q.sum())); out += list(s) if q.sum() >= C["least"] and x > C["out"] * q.sum() else []

    def of(g):
        t0, t1 = (AREA * (L.wl(x)["join"] & (L.wl.cls == 1))[h].sum() for x in (base_, base_ & ~g)); f = np.zeros(b.n, bool); k = L.wl(base_)["join"] & (L.wl.cls == 1); f[L.wl.at[h][k[h]]] = True; f &= ~right; return float(t0 - t1), int((f & g.ravel()).sum()), int((right & g.ravel()).sum())
    t = L.wl(base_)["join"] & (L.wl.cls == 1) & h.reshape(-1, *[1] * (L.wl.at.ndim - 1)); reach_, all_ = float(AREA * (t & ~own.ravel()[np.maximum(L.wl.at, 0)]).sum()), float(AREA * t.sum())
    sq, yes, no = of(gone); left = of(gone & ~np.isin(b.step, out)) if out else None; ratio = yes / max(no, 1); W = thick_word(sq, ratio, T, out, left[0] if left else 0.); f = lambda m: int(m.sum()); hole = f(ndimage.binary_fill_holes(base_ & ~gone) & gone)  # noqa: E731
    say(f"WALLS DRAWN TOO THICK (6.101), A PRINT: no map is made by it. The whole lot: of {f(base_)} sq ft solid with the ceilings out, {f(own & base_)} of it the walks' own walls and not asked, {f(K['asked'])} at an edge asked, {f(K['asked'] & (K['votes'] == 0))} of that looked at by nobody; {f(gone)} would go ({', '.join(map(str, K['layers']))} a foot at a time), {f(K['shut'])} left as a pane or a door between two that stopped the looks; {hole} would be a hole in what stays. A walk left out bears out {pc(*K['out'][:2])} of {K['out'][1]} askings on {K['out'][2]} squares.")
    say(f"   THE FIRST HALF OF THE WALLS ({f(h)} of {L.n} ft; the other half is not told: it would be the judge of a cure): of {all_:.1f} sq ft of false solid, {reach_:.1f} are no wall of the walks' own; {sq:.1f} would go ({C['go']:.0f} asked, under {C['stop']:.0f} stops), {yes} false squares to {no} right ones (4 to 1 asked, under 2 to 1 stops). THE RIGHT SQUARES looked through to something just behind, of those a look crossed: " + "; ".join(f"{k} {x} of {n}" for k, (x, n) in T.items()) + f" ({100 * C['harm']:.0f}% at most of them all, {C['least']} asked at least, and of each step that has {C['least']}; over {100 * C['out']:.0f}% such a step is left out for good" + (f"; without it {left[0]:.1f} sq ft go" if left else "") + f"). THE PRINT SAYS: {W}.")
    return dict(word=W, sqft=sq, false=yes, right=no, by=T, layers=K["layers"], hole=hole, left_out=K["out"], squares=[[int(x % b.W + b.frame[0]), int(x // b.W + b.frame[1])] for x in np.flatnonzero(gone)])


# ---------------------------------------------------------------- 6.101: the pass rules of ceil-agree and ceil-asked

def cure_ceilings(a, b, L, ta, tb, box, say):
    """A map made with the words, b, against a, the same without"""
    C = CEIL_CURE; acts = str(b.asked.get("ceil_acts", "ceil-asked")).split("+"); go = (b.asked["ceil_gone"] & a.solid & ~b.solid).ravel(); at = np.flatnonzero(go); (r0, r1), d = true_squares(a, L); far = d[at] > C["near"]; B, E, P, U, no = overhead(L.tw, a, at, True); n, e = int((B & far).sum()), int((E & far).sum()); W = {}; h = halves(L); f = lambda t, q: float(AREA * t["false"][q].sum())  # noqa: E731
    judged = {w: str(b.asked.get(k, "NOT TOLD")) for w, k in (("ceil-agree", "ceil_word_agree"), ("ceil-asked", "ceil_word")) if w in acts}; W["R1"] = "FAILS" if "FAILS" in judged.values() else "NOT TOLD" if "NOT TOLD" in judged.values() else "HOLDS"; W["R2"] = "NOT TOLD" if n + e < C["least"] else "HOLDS" if e >= C["empty"] * (n + e) else "FAILS"; lost = int(((r0 | r1) & a.solid.ravel() & ~b.solid.ravel()).sum()); real = int(B.sum()); W["R4"] = "HOLDS" if lost <= C["lost"] and real <= C["real"] else "FAILS"
    fill = float(AREA * ((tb["false"] & (b.step.ravel()[np.maximum(L.wl.at, 0)] == FILL)).sum() - (ta["false"] & (a.step.ravel()[np.maximum(L.wl.at, 0)] == FILL)).sum())); W["R5"] = "HOLDS" if all(f(ta, q) - f(tb, q) >= C["fall"] for q in (h, ~h)) and fill <= C["fill"] else "FAILS"; new = int((b.solid & ~a.solid).sum()); allb = int(overhead(L.tw, a, np.flatnonzero(a.ceil), True)[0].sum()); by = [int((b.asked[k].ravel()[at] & ~b.asked[o].ravel()[at]).sum()) for k, o in (("ceil_part", "ceil_saw"), ("ceil_saw", "ceil_part"))]
    say(f"6.101, CEILINGS LET GO OF BY {' AND '.join(acts)} ({b.name} against {a.name}): {len(at)} sq ft no longer solid ({by[0]} named by their heights alone, {by[1]} by the looks alone, {len(at) - sum(by)} by both), {new} new. R1, said at the making: " + ", ".join(f"{w} {v}" for w, v in judged.items()) + f". R2, what the twin has at those heights over {C['near']:.0f} ft from the walls asked: empty {e}, built {n}, plant {int((P & far).sum())}, nothing said {int((U & far).sum())}, the lock box or off its squares {int((no & far).sum())} ({100 * C['empty']:.0f}% of {C['least']} or more empty asked): {W['R2']}. The whole lot but the lock box, told only: empty {int(E.sum())}, built {int(B.sum())}.")
    say(f"   R4, nothing true lost: squares the twin's wall runs through {lost} ({C['lost']:.0f} at most), squares with something built up there {real} of the {allb} there were ({C['real']} at most): {W['R4']} (what the fused model lost is told by the score, against=). R5, the walls in two halves: false solid {f(ta, h):.1f} to {f(tb, h):.1f} and {f(ta, ~h):.1f} to {f(tb, ~h):.1f} sq ft, {C['fall']:.0f} fewer in each asked; filled {fill:+.1f} ({C['fill']:.0f} at most): {W['R5']}. In all {f(ta, h | True) / L.n:.2f} to {f(tb, h | True) / L.n:.2f} a foot, which passes nothing.")
    if box is not None:
        B, E = overhead(box, a, at, True)[:2]; n, e = int(B.sum()), int(E.sum()); W["R3"] = "NOT TOLD" if n + e < C["box"] else "HOLDS" if e >= C["empty"] * (n + e) else "FAILS"; say(f"   R3, THE LOCK BOX, opened: empty {e}, built {n} ({100 * C['empty']:.0f}% of {C['box']} or more empty asked): {W['R3']}.")
    else:
        say("   R3, the lock box: shut (lockbox=yes opens it, once, when R1 and R4 hold and nothing fails).")
    say(f"   THE WORDS OF 6.101: {W}. What each leads to is written there; none is moved by what it says."); return W


# ---------------------------------------------------------------- 6.104: a deck under a ceiling (surfaces.py's words deck-under, deck-under-cells)

def on_level(tw, m, at, up):
    """THE BOARDS OF THESE SQUARES (up: m over the ground) BY THE TWIN'S LEVELS: one of a deck, or raised, within a foot of their height: 1 (3 where only a raised one is, and no deck: a terrace or a patio of stone reads so too); there are levels and none is such a one: 0, or 2 where a deck or a raised one lies at another height (counted against them as well, told apart); none known within 9 in of the square's middle: -1. A half-metre cell of the evidence cannot tell boards 1.3 ft up from the ground under them"""
    from scipy.spatial import cKDTree
    out = np.full(len(at), -1)
    if "g" not in tw.C.T or not len(at):
        return out
    d = tw.of("ground", "level_height")
    if not len(d["y"]):
        return out
    P = tw.to_map(np.c_[(d["ix"] + .5) * FT, d["y"], (d["iz"] + .5) * FT]); E = np.c_[at % m.W + m.frame[0] + .5, at // m.W + m.frame[1] + .5] * FT; g = tw.g[np.maximum(tw.square(*E.T), 0)]
    for i, k in enumerate(cKDTree(P[:, :2]).query_ball_point(E, .75 * FT)):
        if len(k) and np.isfinite(g[i]):
            b = d["kind"][k] != 0; at_ = b & (np.abs(P[k, 2] - g[i] - up[i]) <= FT); out[i] = (1 if (d["kind"][k][at_] == 1).any() else 3) if at_.any() else 2 if b.any() else 0
    return out


def over_boards(tw, m, at):
    """THE TWIN'S CELLS OVER THE BOARDS' OWN LAYER, up to the old block's top -> built (any is), empty (none is, and one is empty), and of the built those that are so only in the layer where the ceiling's underside lies (which the fused model keeps)"""
    E = np.c_[at % m.W + m.frame[0] + .5, at // m.W + m.frame[1] + .5] * FT; q = tw.square(*E.T); G = tw.G; g = tw.g[np.maximum(q, 0)]; ok = (q >= 0) & tw.mine[np.maximum(q, 0)] & np.isfinite(g) & (m.top.ravel()[at] > 0); g = np.where(np.isfinite(g), g, 0.); up, lid, top = m.deck.ravel()[at], m.lid.ravel()[at], m.top.ravel()[at] * FT; l = np.arange(G["nz"]); z = G["z0"] + l * G["dz"]
    k = np.floor((g + up - .01 - G["z0"]) / G["dz"]); c = np.where(lid > 0, np.floor((g + lid + .01 - G["z0"]) / G["dz"]), -1); on = ok[:, None] & (l > k[:, None]) & (z < (g + top)[:, None]); v = tw.v.reshape(-1, G["nz"])[np.maximum(q, 0)]; b = on & (v == TS_BUILT); own = b & (l != c[:, None]); return b.any(1), ~b.any(1) & (on & (v == TS_EMPTY)).any(1), b.any(1) & ~own.any(1)


def deck_words(yes, no, today, built, empty, least):
    """D1 and D2 of 6.104 (or, with the lock box's fewer, D6) -> their words. today: (yes, no) of today's open decks"""
    n, t = yes + no, sum(today); a, b = yes / n if n else 0., today[0] / t if t else 0.; return "NOT TOLD" if n < least else "HOLDS" if a >= DECK["yes"] - 1e-9 and (t < DECK["least"] or a >= b - DECK["behind"] - 1e-9) else "FAILS", "NOT TOLD" if built + empty < least else "HOLDS" if built <= DECK["built"] * empty else "FAILS"


def differ(x, y, k, nm=""):
    """[] where two files hold the same under this key, else [its name and, of a layer packed by the square, on how many bytes]. Unpacked first: the packing may be another machine's"""
    p, q = x.get(k), y.get(k)
    if p == q:
        return []
    try:
        p, q = (np.frombuffer(zlib.decompress(base64.b64decode(v)), np.uint8) for v in (p, q)); n = int((p != q).sum()) if len(p) == len(q) else -1; return [] if n == 0 else [f"{nm}{k} ({n} bytes)" if n > 0 else f"{nm}{k} (another size)"]
    except Exception:
        return [nm + k]


def decks(a, b, tw, box, say):
    """D0 (against the map made without the word), D1, D2, and of the lock box, when it is opened, D6"""
    from scipy import ndimage
    W = {}; at = np.flatnonzero(b.deck > 0); up = b.deck.ravel()[at]; by = b.by_.ravel()[at] if b.by_ is not None else np.zeros(len(at), int); off = int((~b.ceil.ravel()[at]).sum()); lid = int((b.lid.ravel()[at] > 0).sum())
    say(f"6.104, A DECK UNDER A CEILING ({b.name}): {len(at)} sq ft in the layer, {int((by == 1).sum())} by the walks' own cells and {int((by == 2).sum())} by an ARCore floor plane alone; the ceiling's height known on {lid}; " + ("all on ceilings handed on as solid." if not off else f"MIND: {off} on NO ceiling handed on as solid."))
    if a is None or a.deck is not None:
        W["D0"] = "NOT TOLD"; say("   D0, NOTHING ELSE MOVED: NOT TOLD, no map made without the word stands beside it.")
    else:
        d = [q for i, nm in ((0, ""), (1, "surfaces-map ")) for k in (("i0", "j0", "w", "h", "kinds", "tops", "seenTops", "roofUnder") if not i else sorted(set(a.raw[1]) | set(b.raw[1]))) for q in differ(a.raw[i], b.raw[i], k, nm)]; W["D0"] = "HOLDS" if not d and not off and len(at) <= DECK["most"] else "FAILS"; say(f"   D0, NOTHING ELSE MOVED, against {a.name}: " + ("the squares, their tops, the walks' own tops, the roofs' undersides and the ground map are the same" if not d else "NOT THE SAME: " + ", ".join(d)) + f"; {len(at)} sq ft ({DECK['most']} at most): {W['D0']}" + ("." if W["D0"] == "HOLDS" else ". STOP: the runs are not to be read further."))
    k = np.flatnonzero(b.today > 0)
    for nm, T, least in (("", tw, DECK["least"]), ("D6, THE LOCK BOX, opened: ", box, DECK["box"])):
        if T is None:
            continue
        o = on_level(T, b, k, b.today.ravel()[k]); now = (int(np.isin(o, (1, 3)).sum()), int(np.isin(o, (0, 2)).sum())); zone = np.asarray(T.zone)[np.maximum(T.square(*(np.c_[at % b.W + b.frame[0] + .5, at // b.W + b.frame[1] + .5] * FT).T), 0)]; keeps = b.solid & ~b.ceil; near_w = (ndimage.binary_dilation(keeps, np.ones((3, 3)), iterations=2) if keeps.any() else keeps).ravel()[at]; L = on_level(T, b, at, up); x, e, c = over_boards(T, b, at)
        for w, s in (("", by >= 0), (" cells", by == 1), (" plane", by == 2)):
            y, n = int((s & np.isin(L, (1, 3))).sum()), int((s & np.isin(L, (0, 2))).sum()); q, z = int((s & x).sum()), int((s & e).sum()); d1, d2 = deck_words(y, n, now, q, z, least); W.update({("D6 " if nm else "") + "D1" + w: d1, ("D6 " if nm else "") + "D2" + w: d2})
            say(f"   {nm}{dict(zip(('', ' cells', ' plane'), ('ALL OF THEM', 'BY THE CELLS', 'BY A PLANE ALONE')))[w]}, {int(s.sum())} sq ft. D1, the boards are there: the twin has a deck or a raised level within a foot of their height on {y} (a raised one and no deck on {int((s & (L == 3)).sum())} of them), in {len(np.unique(zone[s & np.isin(L, (1, 3))]))} places 8 m wide, only ground on {int((s & (L == 0)).sum())}, a deck at another height on {int((s & (L == 2)).sum())} (against them as well), no level on {int((s & (L < 0)).sum())}" + (f" ({100 * y / max(1, y + n):.0f}%, {100 * DECK['yes']:.0f} asked of {least}; today's open decks {now[0]} of {sum(now)}, {100 * now[0] / max(1, sum(now)):.0f}%, {100 * DECK['behind']:.0f} points under at most): {d1}." if not w or y + n else f": {d1}.") + f" D2, nothing true lost: over the boards up to the old top built {q}, empty {z} (a quarter at most): {d2}" + (f"; {int((s & c).sum())} of the built only where the ceiling itself stays, {int((s & x & near_w).sum())} within 2 ft of a wall the map keeps" if q else "") + ".")
    if box is None:
        say("   D6, the lock box: shut (lockbox=yes opens it, once, after the other runs are read, when earned).")
    say(f"   THE WORDS OF 6.104 HERE: {W}. What each leads to is written there; none is moved by what it says."); return W


# ---------------------------------------------------------------- the words of 6.100 (4)

def words(O):
    """-> {row: word}"""
    x, W = O["map"], {}; e = x["else_"]; s = e["ceilings"] / e["all"] if e["all"] > 0 else None; W["1"] = "NOT TOLD" if not O["dump"] or s is None else "YES" if s >= ALL_OF else "NO" if s < SOME_OF else "PARTLY"
    if "pair" in O:
        p = O["pair"]; g = p["new_"] - p["old"]; a, b = p["without"]["the ceilings"]; c = (g - (b - a)) / g if g else 0; W["2"] = "NO GROWTH" if g < GROWTH else "CEILINGS" if c >= BY_CEIL[0] else "WALLS" if c <= BY_CEIL[1] else "BOTH"
    for k, w in (("3", "elsewhere"), ("3 under", "under")):
        c = O["ceilings"][w]; n = c["built"] + c["empty"]; s = c["built"] / n if n else 0; W[k] = "NOT TOLD" if n < OVER_LEAST else "REAL" if s >= REAL[0] else "PHANTOM" if s <= REAL[1] else "MIXED"
    r = x["rest"]; W["4"] = "NOT TOLD" if sum(r) <= 0 else "MEND THE MEASURE FIRST" if (r[THING] + r[EAVE]) / sum(r) >= OWN else "THE MEASURE STANDS"
    if "looks" in O:
        w = [("NOT TOLD" if t is None or h is None or n < 20 else "CAN" if t >= TELL[0] and h <= HARM[0] else "CANNOT" if t < TELL[1] or h > HARM[1] else "BETWEEN") for t, h, n in (O["looks"]["tell"], O["looks"]["tell_on"])]; W["5"] = "CAN" if "CAN" in w else w[0] if len(set(w)) == 1 else "BETWEEN" if "BETWEEN" in w else "CANNOT"
    return W


def say_words(O, W, say):
    e = O["map"]["else_"]; c = O["ceilings"]; r = O["map"]["rest"]; say("--------------------------------------------------------------"); say(f"6.100 (4). 1, IS \"ANYTHING ELSE\" THE CEILINGS: {W['1']}" + (f" ({pc(e['ceilings'], e['all'])} of {e['all']:.0f} sq ft; 80 asked, under 50 is no)" if W["1"] != "NOT TOLD" else "") + ".")
    if "2" in W:
        p = O["pair"]; g = p["new_"] - p["old"]; a, b = p["without"]["the ceilings"]; say(f"   2, WHAT GREW: {W['2']} (from {p['old']:.0f} to {p['new_']:.0f} sq ft; with the ceilings out of both, {a:.0f} to {b:.0f}: they carry at most {pc(g - (b - a), g)} of it; 60 asked, to 30 it is the walls; under {GROWTH:.0f} sq ft nothing is asked).")
    n = lambda q: f"built up there on {q['built']} of the {q['built'] + q['empty']} sq ft it finds built or empty"; say(f"   3, ARE THE CEILINGS ELSEWHERE THAN THE LIDAR'S ROOF REAL, the whole lot: {W['3']} ({n(c['elsewhere'])}; 60 in 100 asked, to 30 phantom; {OVER_LEAST:.0f} sq ft at least). Those under it, told apart: {W['3 under']} ({n(c['under'])})."); say(f"   4, THE MEASURE ON THE REST: {W['4']} (the twin itself has something there, or over it, on {pc(r[THING] + r[EAVE], sum(r))}; 25 asked. Only the rule of 2.5 ft counts {pc(r[RULE], sum(r))}, in no word).")
    if "5" in W:
        a, b = O["looks"]["tell"], O["looks"]["tell_on"]; f = lambda x: "none" if x is None else f"{100 * x:.0f}%"; say(f"   5, CAN THE LOOKS TELL IT, ceilings out: {W['5']} (more through than stopped on {f(a[0])} of the false and {f(a[1])} of the right squares; under 60 degrees {f(b[0])} and {f(b[1])}; 40 at least and 20 at most, by either; under 20 or over 30 cannot).")  # noqa: E731
    say("   What each word leads to is written in 6.100 (5). It is a print of walls that were asked before: it says where to look, and passes no cure.")


# ---------------------------------------------------------------- the whole

def told(made, beside, twin, evidence, other, G, ground, ids, say, lockbox=False, why=False):
    """All of it -> what is kept"""
    dirs = [made] + ([beside] if beside else []); fr = frame_of(dirs); b = Made(made, fr); a = Made(beside, fr) if beside else None; L = Lines(fr, twin, evidence, b.roof, say)
    if not L.n:
        say("NOT TOLD: no wall of the twin to ask."); return None
    O = dict(name=b.name, dump=b.dump, walks=b.walks, days=days_of(b.walks) if b.walks else []); say(f"{L.n} ft of {len(np.unique(L.face))} walls (6.16 had 214 of 20). THE WALKS of {b.name}: " + ("; ".join(f"{nm}: {', '.join(g)}" for nm, g in O["days"]) or "not kept with the map") + ("." if a is None or not a.walks else f". Of {a.name}: " + "; ".join(f"{nm}: {len(g)}" for nm, g in days_of(a.walks)) + "."))
    tb = L(b.solid); O["map"] = table(b, L, tb, say, b.name.upper()); O["who"] = who(b, L, tb, say); O["ceilings"] = ceilings(b, L, say)
    if a is not None:
        ta = L(a.solid); O["was"] = table(a, L, ta, say, a.name.upper()); O["was_who"] = who(a, L, ta, say); O["was_ceilings"] = ceilings(a, L, say); O["pair"] = pair(a, b, L, ta, tb, say)
    if "ceil_gone" in b.asked and a is not None and "ceil_gone" not in a.asked:
        import tune_shapes as TS
        O["cure"] = cure_ceilings(a, b, L, ta, tb, TS.Twin(*evidence, *twin, box="lock box") if lockbox else None, say)
    elif "ceil_gone" in b.asked:
        say("6.101: this map was made with a word of square_looks.py, and none made without it stands beside it: not judged.")
    if b.deck is not None:
        import tune_shapes as TS
        assert (TS.BUILT, TS.EMPTY) == (TS_BUILT, TS_EMPTY); O["decks"] = decks(a, b, L.tw, TS.Twin(*evidence, *twin, box="lock box") if lockbox else None, say)
    if b.dump and "why_made" in np.load(os.path.join(made, "square-tops.npz")):      # (surfaces.py's words deck-why, deck-own: 6.106)
        import deck_own_judge as DJ
        import tune_shapes as TS
        O["own_decks"] = DJ.judge(a, b, L.tw, (lambda: TS.Twin(*evidence, *twin, box="lock box")) if lockbox else None, (beside, made), say)
    if b.dump and "tilt_free" in np.load(os.path.join(made, "square-tops.npz")):      # (surfaces.py's word step-tilt: 6.107)
        import step_tilt_judge as SJ
        import tune_shapes as TS
        O["tilt"] = SJ.judge(a, b, L.tw, (lambda: TS.Twin(*evidence, *twin, box="lock box")) if lockbox else None, (beside, made), say)
    if b.dump and {"gwhy_g", "gund_arm"} & set(np.load(os.path.join(made, "square-tops.npz")).files):      # (surfaces.py's words ground-why, ground-under: 6.108)
        import own_ground_judge as GJ
        import tune_shapes as TS
        O["own_ground"] = GJ.judge(a, b, L, (lambda: TS.Twin(*evidence, *twin, box="lock box")) if lockbox else None, (beside, made), say, O.get("pair"))
    for key, word, file in (("small_solids", "small_acts", "small_judge"), ("deck_level", "lvl_arm", "deck_level_judge")):      # (surfaces.py's words small-why, small-seen and deck-level: 6.110, 6.111)
        if b.dump and word in np.load(os.path.join(made, "square-tops.npz")).files:
            import tune_shapes as TS
            O[key] = __import__(file).judge(a, b, L.tw, (lambda: TS.Twin(*evidence, *twin, box="lock box")) if lockbox else None, (beside, made), say)
    lid = AREA * float(L(b.roof)["false"].sum()); O["lidar"] = lid
    if other:
        X = Lines(fr, (twin[0], other[0]), other[1:], b.roof, say); O["other"] = {}; r = []
        for m in ([a] if a else []) + [b]:
            v = [AREA * float(Y(s)["false"].sum()) / max(Y.n, 1) for s in (m.solid, m.open()) for Y in (L, X)]; O["other"][m.name] = v; r.append(f"{m.name} {v[0]:.2f} and {v[1]:.2f} a foot, ceilings out {v[2]:.2f} and {v[3]:.2f}")
        z = AREA * float(X(b.roof)["false"].sum()) / max(X.n, 1); O["other"]["lidar"] = [lid / L.n, z]; say(f"THE SAME MAPS BY THIS TIE AND BY THE OTHER, each with its own evidence, sq ft a foot of wall ({L.n} and {X.n} ft): " + "; ".join(r) + f"; the lidar alone, that no walk moves, {lid / L.n:.2f} and {z:.2f}. What parts between the two is the measure's own.")
    else:
        say(f"THE LIDAR'S OWN BUILDINGS by the same lines, that no walk moves: {lid / L.n:.2f} sq ft a foot of wall, {lid:.0f} in all.")
    if G:
        new = tb["false"] & ~ta["false"] if a is not None else None; O["looks"] = seen(b, L, tb, G, ground, ids, say, new)
        if why:
            O["whose"] = whose(b, L, G, ground, ids, say); O["thick"] = thick_print(b, L, G, ground, ids, say) if b.dump else say("WALLS DRAWN TOO THICK: not told, the map does not say how its squares were made (the word tops).")
    else:
        say("THE LOOKS were not asked: " + ("none of the walks has a photo here that can be read." if ids else "no walk was given."))
    W = O["words"] = words(O); say_words(O, W, say); return O


def run(out, made, beside, twin, evidence, other, walks, stands, say=say, lockbox=False, why=False):
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); long = lambda s: [cut(x) for x in folded(s)]; ids = [re.sub("^raw-", "", base(w[0])) for w in walks]  # noqa: E731
    long(f"WHAT MADE THE FALSE SOLID PAST THE TWIN'S WALLS (docs/TWIN-TUNING.md 6.100; a print: nothing is moved, and no map reads it): {base(made).replace('maps-', '')}" + (f", set against {base(beside).replace('maps-', '')}" if beside else "") + (f"; the looks of {len(walks)} walks" if walks else "") + "."); G, ground = [], None
    if walks:
        import eaves as EV
        import sky_open as SO
        import walls_why as WW
        if stands:
            assert stands in ids, "the walk asked by name is not among the walks"; EV.STANDS.add(stands); cut(f"Walk {stands} is asked where the reference has it.")
        J = json.load(open(os.path.join(made, "lidar-built.json"))); w, h, cm = J["w"], J["h"], J["cellM"]; g = np.frombuffer(zlib.decompress(base64.b64decode(J["ground"])), "<i2").reshape(h, w).astype(float); g[g == -32768] = np.nan; g = g / 100 + J["groundBaseM"]

        def lidar(e, n):
            c, r = np.floor(e / cm).astype(int) - J["i0"], np.floor(n / cm).astype(int) - J["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
        raws = [x[0] for x in walks]; up = {r: o[0] for r, o in ((r, SO.ground_offset(r, lidar)) for r in raws) if o}; own = [(r, SO.own_ground(r)) for r in raws if r in up]; own = [np.stack([a[0], a[1], a[2] + up[r]]) for r, a in own if a is not None]; at = EV.grounds(*np.concatenate(own, 1)) if own else None      # (each walk's heights on one zero, as walls_why.py run)
        ground = lambda p: (lambda v: np.where(np.isfinite(v), v, lidar(*np.asarray(p, float).T)))(at(p) if at else np.full(len(p), np.nan))  # noqa: E731
        G = WW.photos_of(walks, up, cut); cut(f"{clock()} read.")
    O = told(made, beside, twin, evidence, other, G, ground, ids, long, lockbox, why)
    if O is None:
        O = dict(words={})
    json.dump(dict(v=1, tool="walls-split", made=base(made), beside=base(beside) if beside else None, looked=ids, **O), open(out + ".part", "w"), default=float); os.replace(out + ".part", out); cut(f"{clock()} done."); return O["words"]


def folded(s, most=860):
    """A line longer than the log takes, cut between two of its parts; what is told goes on in the next"""
    out = []
    while len(s) > most:
        i = max(s.rfind("; ", 0, most), s.rfind(". ", 0, most)); i = i if i > most // 3 else s.rfind(" ", 0, most); out.append(s[:i + 1].rstrip()); s = "      " + s[i + 1:].strip()
    return out + [s]


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import walls_split_yard as WY
        return WY.selftest(*a[1:], say=say)
    p = argparse.ArgumentParser(prog="walls_split.py", description="see the head of this file"); s = p.add_subparsers(dest="do", required=True); r = s.add_parser("run"); r.add_argument("out"); r.add_argument("made"); r.add_argument("--beside"); r.add_argument("--twin", nargs=2, required=True); r.add_argument("--evidence", nargs=2, required=True); r.add_argument("--other", nargs=3); r.add_argument("--walk", nargs=3, action="append", default=[]); r.add_argument("--stands"); r.add_argument("--lockbox", action="store_true"); r.add_argument("--why", action="store_true"); o = p.parse_args(a)
    import eave_show
    return eave_show.quietly(lambda: run(o.out, o.made, o.beside, o.twin, o.evidence, o.other, [tuple(w) for w in o.walk], o.stands, say, o.lockbox, o.why), say)      # (a failure says its class and its lines)


if __name__ == "__main__":
    main(sys.argv[1:])
