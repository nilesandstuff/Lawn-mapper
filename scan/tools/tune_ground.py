"""
THE WALKS' GROUND HELD AGAINST THE TWIN'S: HOW FAR OFF, WHY, AND WHAT TO BELIEVE (core session, 2026-12-23;
docs/TWIN-TUNING.md M4 and M8). The owner: "Ground accuracy should be the easiest thing, and it's one of the more important
things to get right"; "we don't need to tell the ar it's wrong for placing ground below true ground, if it also placed ground
in the same spot but at the correct height. (We just need to be able to determine which is the right ground every time... Or
atleast figure out how to score it to know when it's probably right vs when we aren't sure)".

  1. one look, one pass (10 s), one walk: how far off, and how much of it is the PHONE'S OWN HEIGHT wandering (its path by its
     photos, tune_place.py, against the app's), the DEPTH, and the PLACE a height was put down at on a slope;
  2. what the walks OFFER on a square foot, less luck, and what today's rule (public/lib/walk-ground.js, run as it is by
     tune-ground.mjs) believes;
  3. THE CHOICE: a small score, "the chance that this height is within 2 in", fitted on some places and walks and judged on
     others, and the area it lets be believed at 10% over 2 in and 1% over 6 in;
  4. the faults the code's reader suspected, each found or not, with the area it costs;
  5. the lidar's own ground on the same squares, the thing to beat; 6. one walk alone.

    python -I scan/tools/tune_ground.py <clean.npz> <twin-map.json> <m1-lidar.json> <out.json> --walks <m1-walk>... [--raw <raw-walk>...]
        [--placed <walk-*-run.npz>...] [--mend <mend-walk>...] [--passes ground-passes.json] [--map surfaces-map.json]
        [--aside aside.json] [--sure <inches>] [--level] [--lockbox --rule <an earlier out.json>]
    python -I scan/tools/tune_ground.py --selftest           (needs node, for the live rule)

--walks: the study pack's folders, MOVED onto the map (twin-onref.mjs), because the shipped ground is made of those: their near
looks (near-*.json, track-*.bin), or, for a walk from before the near looks, its pictures (keys-*.json, .rdepth, .sem). A walk
given by --raw alone is put on the map by its onref.json. --raw is needed beside --placed: the phone's own frame is where its
photos' path is known. The passes are built here as surfaces.py builds them (--passes: its own file, only to check that). --mend:
tune_lag.py's folders of the old pictures' grids put right. --map: only for the names of the squares (decks, pools, roofs) as a
signal. --sure: inches, the twin's own error past which a square judges nothing (the marks are 2 and 6); not given, the tightest of
1.0, 1.5 and 2.0 that leaves 800 sq ft of what was walked. A walk and its replay are one walk: the replay is left out when both are given.

IS IT THE TWIN? Two things of the twin's own would be read as the walks' errors, so each is asked and said. Its ERROR square by square
widens every difference: beside each share over 2 in stands what it would be without (bare). A LEAN of the twin on the map (0.2 deg is
2 in at 50 ft) reads as the phone's height wandering and as held ground gone wrong, for a held walk follows the lidar: the walks' own
leans are compared with each other and with the lidar's (whose_lean), today's rule is judged again with the twin set on the lidar by a
number, a lean, a slow bend ("were it the twin"), and --level lays the twin on the lidar by its best lean before anything is asked.

TWO LEDGERS. PRODUCT: every height where the map puts it, less ONE number a walk, and again held on the lidar as the live rule
does. DEPTH: every look put in the twin by its own moment's place, only to say why. Fold 3 (the lock box) is in no number and
no fit; --lockbox prints it alone, for a rule already frozen in an earlier out.json. The log holds counts, inches and shares;
out.json the same and the rule's numbers, no places.
"""
import argparse
import base64
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zlib

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):           # (many small sums: one thread is the quicker)
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloud_study as CS  # noqa: E402
import segment_study as SS  # noqa: E402
import tune_common as TC  # noqa: E402
import tune_place as TP  # noqa: E402
from tune_clean import DECK, GROUND, RAISED, Clean, gmedian, in_square, square_key  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
IN, CELL = 0.0254, 0.3048
GOOD, GROSS, MAY2, MAY6 = 2 * IN, 6 * IN, 0.10, 0.01          # the plan's marks: within 2 in; at most 10% over 2 in and 1% over 6 in
AGREE, WINDOW, SHARE, LONE, MANY, SEM = 0.05, 20, 0.15, 2, 4, 0.025      # poolPasses' own numbers (the port below is held against the real one at every run)
LIMITS, ENOUGH = (1., 1.5, 2.), 800                             # inches: how sure the twin must be of a square to judge there, the tightest of these that leaves this many sq ft
NEAR_S = 3.0                                                   # a look is put in the twin only within this of a solved photo (tune_place.py)
RUNS = (180, 90, 60, 30, 10)                                   # seconds: the windows of the walk tried for holding its height
T0, SAID = time.time(), []


def say(s):
    """A line of the log; a longer one is broken between two of its parts, none over 880 characters"""
    while len(s) > 880:
        i = max(s.rfind(b, 200, 870) for b in ("; ", ". ", ", ")) + 1 or 870; print(s[:i], flush=True); SAID.append(s[:i]); s = "      " + s[i:].lstrip()
    print(s, flush=True); SAID.append(s)


def pcts(v, w=None):
    v = np.asarray(v, float); k = np.isfinite(v); return TC.spread_in(v[k], None if w is None else np.asarray(w)[k])


def a_tile(f, x, z):
    """tune_common's word for a place, asked once an 8 m tile and not once a cell (a walk has a million)"""
    x, z = np.asarray(x, float), np.asarray(z, float); _, j, i = np.unique(np.floor(x / 8) * 1e6 + np.floor(z / 8), return_index=True, return_inverse=True); return f(x[j], z[j])[i.ravel()]


opened = lambda x, z, box="": a_tile(lambda a, b: TC.open_only(a, b, box), x, z)
folds = lambda x, z: a_tile(lambda a, b: TC.fold(a, b)[1], x, z)


def units(walk, t, x, z):
    """tune_common.units: -> (ten-second stretch, tile), a piece of evidence"""
    t = np.asarray(t, float); _, j, i = np.unique(np.floor(t / TC.STRETCH_S), return_index=True, return_inverse=True)
    return TC.units(walk, t[j], 0 * t[j], 0 * t[j])[0][i.ravel()], a_tile(lambda a, b: TC.units("0", 0 * a, a, b)[1], x, z)


def q_of(v, q=0.8):
    """-> stat(w): the weighted quantile of |v| (sorted once, for the drawing again and again)"""
    v = np.abs(np.asarray(v, float)); o = np.argsort(v); s = v[o]

    def stat(w):
        c = np.cumsum(w[o]); return np.interp(q * c[-1], c - 0.5 * w[o], s)
    return stat


# ---------------------------------------------------------------- the squares, the lidar, the twin on them

class Lot:
    """The map's square feet (lidar-built.mjs's file): which square a place lies in, the lidar's ground and its slope there."""

    def __init__(self, path):
        j = json.load(open(path))
        if not j.get("ground"):
            raise SystemExit("the lidar file has no ground: make it again with lidar-built.mjs")
        if abs(j["cellM"] - CELL) > 1e-6:
            raise SystemExit("the lidar file is not on 1 ft squares")
        self.i0, self.j0, self.w, self.h = (int(j[k]) for k in ("i0", "j0", "w", "h"))
        g = np.frombuffer(zlib.decompress(base64.b64decode(j["ground"])), "<i2").astype(float)
        self.g = np.where(g > -32768, g / 100 + float(j.get("groundBaseM") or 0), np.nan)
        G = self.g.reshape(self.h, self.w); d = np.full((2, self.h, self.w), np.nan)
        d[0][:, 2:-2] = (G[:, 4:] - G[:, :-4]) / (4 * CELL); d[1][2:-2] = (G[4:] - G[:-4]) / (4 * CELL)
        self.slope = np.nan_to_num(np.hypot(*d)).ravel()
        c, r = np.meshgrid(np.arange(self.w), np.arange(self.h)); self.e, self.n = ((c + self.i0 + .5) * CELL).ravel(), ((r + self.j0 + .5) * CELL).ravel()

    def square(self, e, n):
        """-> the square's number, -1 off the map"""
        with np.errstate(invalid="ignore"):
            c, r = np.floor(np.asarray(e) / CELL) - self.i0, np.floor(np.asarray(n) / CELL) - self.j0; ok = (c >= 0) & (r >= 0) & (c < self.w) & (r < self.h)
        return np.where(ok, np.where(ok, r, 0) * self.w + np.where(ok, c, 0), -1).astype(np.int64)

    def around(self, k, v, reach=2):
        """The values of a map layer v on the squares round k: (len(k), n)"""
        r, c = k // self.w, k % self.w; out = []
        for dr in range(-reach, reach + 1):
            for dc in range(-reach, reach + 1):
                if dr or dc:
                    ok = (r + dr >= 0) & (r + dr < self.h) & (c + dc >= 0) & (c + dc < self.w)
                    out.append(np.where(ok, v[np.where(ok, (r + dr) * self.w + c + dc, 0)], np.nan if v.dtype.kind == "f" else 0))
        return np.stack(out, 1)


class Truth:
    """THE TWIN'S GROUND, asked at any place of the map. A square's ground is its GROUND level (never a deck's or a raised
    thing's); a step's square is right anywhere between its low and its high, an inch over and under. Only what the clean twin
    says may judge a height judges one."""

    def __init__(self, clean, M, box="", aside=None, sure=IN):
        G = clean.T["g"]; may, rule = clean.may("ground", "ground_height"), clean.may("ground", "ground_rule"); self.M, self.box = M, box; self.inv = np.linalg.inv(M)
        if box:                                                  # (opened, the clean twin lets every fold judge: here the lock box's own squares alone, those across its edge by a foot too)
            lock = np.asarray(G["fold"]) == TC.LOCK_BOX; may, rule = may & lock, rule & lock
        key = square_key(G["ix"], G["iz"]); g = np.flatnonzero(G["kind"] == GROUND); o = g[np.lexsort((G["y"][g], ~may[g], key[g]))]; o = o[np.r_[True, np.diff(key[o]) > 0]] if len(o) else o
        if not len(o):
            raise SystemExit("the clean twin holds no ground")
        z = lambda a: np.nan_to_num(np.asarray(G[a], float)[o]); self.key, self.y, self.gx, self.gz, self.may, self.rule = key[o], G["y"][o].astype(float), z("gx"), z("gz"), may[o], rule[o]
        st = np.asarray(G["step"], bool)[o]; self.lo, self.hi = np.where(st, G["lo"][o] - self.y - IN, 0.), np.where(st, G["hi"][o] - self.y + IN, 0.)
        self.e = np.hypot(z("e_rand"), z("e_shared"))
        self.may &= self.e <= sure; self.rule &= self.may
        # A SQUARE WITH MORE THAN ONE LEVEL OF GROUND (the top and the foot of a wall): a height on any level that may judge is right, and one on
        # a level that may not is not judged at all, for the twin cannot say which of the two is there. Up to three more a square
        q = g[np.lexsort((G["y"][g], ~may[g], key[g]))]; first = np.r_[True, np.diff(key[q]) > 0]; at, no = np.cumsum(first) - 1, np.arange(len(q)); no = no - no[first][at]; m = (no > 0) & (no < 4)
        self.more, self.more_may = np.full((len(o), 3), np.nan), np.zeros((len(o), 3), bool); self.more[at[m], no[m] - 1], self.more_may[at[m], no[m] - 1] = G["y"][q[m]], may[q[m]]
        snow = np.where(np.asarray(G["p2"])[o] > 0, np.asarray(G["snow"], float)[o], np.nan) if "snow" in G and "p2" in G else np.full(len(o), np.nan)
        self.snow = snow - (np.nanmedian(snow) if np.isfinite(snow).any() else 0)       # the second capture's ground (no snow) less the locked's, the whole's middle taken out: M was fitted on the locked's
        # BESIDE A STEP: a step's own square, or one with any level in it or next to it that its own slope does not lead to (4 in)
        # (asked of this side of the lock box alone)
        s = np.argsort(key, kind="stable"); s = s[(np.asarray(G["fold"])[s] == TC.LOCK_BOX) == bool(box)]; ks, ys, near = key[s], np.asarray(G["y"], float)[s], st.copy()
        for dx in (-1, 0, 1) if len(ks) else ():
            for dz in (-1, 0, 1):
                for j, ok in in_square(ks, square_key(G["ix"][o] + dx, G["iz"][o] + dz)):
                    near |= ok & (np.abs(ys[j] - self.y - (self.gx * dx + self.gz * dz) * CELL) > 4 * IN)
        self.beside = near; d = np.flatnonzero((G["kind"] == DECK) | (G["kind"] == RAISED)); d = d[np.lexsort((-G["y"][d], key[d]))]; d = d[np.r_[True, np.diff(key[d]) > 0]] if len(d) else d
        self.dkey, self.dy, self.isdeck = key[d], G["y"][d].astype(float), (G["kind"][d] == DECK) & clean.may("ground", "deck_height")[d]; dk = d[G["kind"][d] == DECK]
        self.deck_xz = np.stack([(G["ix"][dk] + .5) * CELL, (G["iz"][dk] + .5) * CELL], 1)
        self.aside = [t for t in (json.load(open(aside))["things"] if aside else [])]

    def twin_of(self, e, n, u):
        return np.stack([e, n, u, np.ones_like(e)], -1) @ self.inv[:3].T

    def at(self, P):
        """Places in the twin -> the ground there as the MAP's height u, the reach of a step round it (lo, hi), and the row (-1 none)"""
        P = np.asarray(P, float); q = P[:, [0, 2]] / CELL; ok = np.isfinite(q).all(1); q = np.floor(np.where(ok[:, None], q, 0)).astype(np.int64)
        f = np.where(ok[:, None], P[:, [0, 2]], 0) - (q + .5) * CELL
        k = square_key(q[:, 0], q[:, 1]); i = np.minimum(np.searchsorted(self.key, k), len(self.key) - 1); i = np.where(ok & (self.key[i] == k), i, -1); j = np.maximum(i, 0)
        y = self.y[j] + self.gx[j] * f[:, 0] + self.gz[j] * f[:, 1]; u = np.stack([P[:, 0], y, P[:, 2]], 1) @ self.M[2, :3] + self.M[2, 3]
        return np.where(i >= 0, u, np.nan), self.lo[j], self.hi[j], i

    def others(self, i, u):
        """The other levels of the squares in rows i, as heights beside theirs (u) -> (n, 3) heights, (n, 3) may they judge"""
        j = np.maximum(i, 0); return np.where((i >= 0)[:, None], u[:, None] + (self.more[j] - self.y[j][:, None]) * self.M[2, 1], np.nan), self.more_may[j] & (i >= 0)[:, None]

    def squares(self, lot):
        """Everything of the lot's squares: x, z in the twin, u, lo, hi, may (judge), rule, e, beside, deck (ft to one; and its height u), zone, open, fold, near (of each fold: within 6 ft)"""
        up = np.where(np.isfinite(lot.g), lot.g, np.nanmedian(lot.g)); P = self.twin_of(lot.e, lot.n, up); S = type("Squares", (), {})(); S.x, S.z = P[:, 0], P[:, 2]
        S.u, S.lo, S.hi, i = self.at(P); j = np.maximum(i, 0); S.may, S.rule, S.beside = (i >= 0) & self.may[j], (i >= 0) & self.rule[j], (i >= 0) & self.beside[j]
        S.more, S.more_may = self.others(i, S.u); S.e = np.where(i >= 0, self.e[j], np.nan); S.snow = np.where(i >= 0, self.snow[j], np.nan)
        k = square_key(np.floor(S.x / CELL), np.floor(S.z / CELL)); j = np.minimum(np.searchsorted(self.dkey, k), max(0, len(self.dkey) - 1))
        on = self.dkey[j] == k if len(self.dkey) else np.zeros(len(k), bool)
        S.deck_u = np.where(on, np.stack([S.x, self.dy[j] if len(self.dkey) else 0 * S.x, S.z], 1) @ self.M[2, :3] + self.M[2, 3], np.nan)
        S.on_deck = on & (self.isdeck[j] if len(self.dkey) else False)
        from scipy.spatial import cKDTree
        S.deck_ft = cKDTree(self.deck_xz).query(np.stack([S.x, S.z], 1))[0] / CELL if len(self.deck_xz) else np.full(len(k), np.inf)
        S.fold = folds(S.x, S.z); S.open = opened(S.x, S.z, self.box); S.zone = units("0", 0 * S.x, S.x, S.z)[1]; S.aside = np.zeros(len(k), bool)
        for t in self.aside:
            S.aside |= (S.x >= t["x"][0]) & (S.x <= t["x"][1]) & (S.z >= t["z"][0]) & (S.z <= t["z"][1])
        S.near = np.stack([S.fold == f for f in range(4)], 1)
        for a in np.arange(8) * np.pi / 4:
            f = folds(S.x + 6 * CELL * np.cos(a), S.z + 6 * CELL * np.sin(a)); S.near |= np.stack([f == q for q in range(4)], 1)
        # A DECK TAKEN FOR GROUND is as wrong as ground can be, and the twin has no ground under one to say so by: a height more than half way
        # up from the lidar's ground to the boards is one (a deck under 8 in is ground: tune_clean.py calls it so)
        up = S.deck_u - lot.g; S.deck_half = np.where(S.on_deck & S.open & (up > 8 * IN) & ~S.may, lot.g + up / 2, np.inf); S.judge = S.may & S.open; return S


def mark(S, k, h, snow=False):
    """Heights h on squares k -> which can be judged, how far off, over 2 in, over 6 in"""
    d, no = off(S, k, h - (np.nan_to_num(S.snow[k]) if snow else 0)); deck = h > S.deck_half[k]
    return S.judge[k] & ~no | deck, np.where(deck, 9., d), (np.abs(d) > GOOD) | deck, (np.abs(d) > GROSS) | deck


def miss(u, tu, lo, hi):
    """How far a height is off the twin's ground, m, + over it; none inside a step's reach"""
    d = u - tu; return d - np.clip(d, lo, hi)


def nearest(h, u, lo, hi, more, may):
    """The same against the nearest of a square's levels that may judge; and whether it stands on one that may not (then it is not judged)"""
    d = miss(h, u, lo, hi); has = np.flatnonzero(np.isfinite(more).any(1)); no = np.zeros(len(d), bool)
    if len(has):
        e = h[has, None] - more[has]; far = np.where(may[has] & np.isfinite(e), np.abs(e), np.inf); c = far.argmin(1); r = np.arange(len(has)); near = far[r, c] < np.abs(d[has])
        d[has] = np.where(near, e[r, c], d[has]); no[has] = (np.abs(d[has]) > GOOD) & (~may[has] & (np.abs(e) <= GOOD)).any(1)
    return d, no


def off(S, k, h):
    return nearest(np.asarray(h, float), S.u[k], S.lo[k], S.hi[k], S.more[k], S.more_may[k])


def broadly(S, lot, on, how):
    """WHERE THE TWIN AND THE LIDAR PART BROADLY: (lidar - twin) over the squares `on`, a vote a 5 m tile (its middle), fitted by one number,
    a plane or a slow bend, a tile far off given less say. -> what to add to the twin on every square (m), the plane's lean (rise over run, east and north) and its give or take (deg)"""
    k = np.flatnonzero(on & np.isfinite(lot.g) & np.isfinite(S.u) & ~S.beside); e0, n0 = lot.e[k].mean() if len(k) else 0., lot.n[k].mean() if len(k) else 0.
    x = lambda e, n: np.stack([np.ones_like(e), (e - e0) / 10, (n - n0) / 10, ((e - e0) / 10) ** 2, ((n - n0) / 10) ** 2, (e - e0) * (n - n0) / 100][:dict(number=1, plane=3, bend=6)[how]], 1)
    t = np.unique(np.floor(lot.e[k] / 5).astype(np.int64) * 10 ** 6 + np.floor(lot.n[k] / 5).astype(np.int64), return_inverse=True)[1].ravel(); n = np.bincount(t) if len(k) else np.zeros(0); g = np.flatnonzero(n >= 8)
    if len(g) < 10:
        return None, np.zeros(2), np.nan
    m = lambda v: gmedian(v, t, len(n))[g]; y, X = m(lot.g[k] - S.u[k]), x(m(lot.e[k]), m(lot.n[k]))

    def solve(w0):
        w = w0
        for _ in range(20):
            co = np.linalg.solve((X * w[:, None]).T @ X + 1e-9 * np.eye(X.shape[1]), X.T @ (w * y)); r = np.abs(y - X @ co); w = w0 / np.maximum(1, r / max(1.5 * np.median(r[w0 > 0]), 1e-4))
        return co
    co = solve(np.ones(len(g))); r = np.random.default_rng(1); sd = np.nan
    if how == "plane":
        D = np.array([solve(r.multinomial(len(g), np.full(len(g), 1 / len(g))).astype(float))[1:3] for _ in range(60)]) - co[1:3]; sd = float(np.degrees(np.sqrt(np.mean(np.sum(D ** 2, 1))) / 10))
    return x(lot.e, lot.n) @ co, co[1:3] / 10 if how == "plane" else np.zeros(2), sd


def odd_one(S, lot, k, h, O):
    """THREE WITNESSES OF THE BROAD SHAPE: the twin, the lidar, and the walks each by one number. The middles of 5 m tiles, each pair less its own
    one number: where two agree and the third stands off from both, it is the third that is out"""
    f = S.judge[k] & np.isfinite(lot.g[k]) & ~S.beside[k]; k, h = k[f], h[f]; t = np.unique(np.floor(lot.e[k] / 5).astype(np.int64) * 10 ** 6 + np.floor(lot.n[k] / 5).astype(np.int64), return_inverse=True)[1].ravel(); n = np.bincount(t) if len(k) else np.zeros(0, int); g = n >= 8
    if g.sum() < 10:
        return
    far = lambda d: float(np.quantile(np.abs((lambda m: m - np.median(m))(gmedian(d, t, len(n))[g])), .8)) / IN
    a, b, c = far(lot.g[k] - S.u[k]), far(h - S.u[k]), far(h - lot.g[k]); low, mid = sorted((a, b, c))[:2]; O["odd"] = {a: "the walks", b: "the lidar", c: "the twin"}[low] if low < .75 * mid and mid > 1.5 else None; O["pairs apart"] = [a, b, c]
    say(f"   THREE WITNESSES OF THE BROAD SHAPE ({int(g.sum())} tiles of 5 m, each pair less one number, 80%): the lidar and the twin {a:.1f} in apart, the walks (each by one number) and the twin {b:.1f}, the walks and the lidar {c:.1f}: " + (f"{O['odd'].upper()} {'are' if O['odd'] == 'the walks' else 'is'} the odd one out" if O["odd"] else "no one of them stands off from the other two") + ". (The twin was stood upright by the walks' own sense of down, so in a lean those two are not strangers.)")


def shifted(S, by):
    """The twin on the squares with `by` (m, a square each) added to its heights"""
    T = copy.copy(S); T.u, T.more = S.u + by, S.more + by[:, None]; return T


def bare(d, deck, e, w, lim):
    """WHAT SHARE WOULD BE OVER `lim` HAD THE TWIN NO ERROR OF ITS OWN? The twin's error widens every difference, so a share over a mark reads too
    high. It is put on once more, by half, once, one and a half and twice its size (each square's own e), and the shares that gives are followed back
    to none (their logarithms, by a curve). About: on made-up errors of seven shapes it is out by 2 points at most where the twin's error is 0.8 in and the mark 2, and
    where next to nothing is over the mark it says too much and not too little"""
    from scipy.special import erf
    if not w.sum():
        return np.nan
    L = np.array([0, .5, 1, 1.5, 2]); p = []
    for q in L:
        s = np.maximum(e, 1e-6) * np.sqrt(2 * max(q, 1e-12)); out = 1 - .5 * (erf((lim - d) / s) + erf((lim + d) / s)); p.append(np.sum(w * np.where(deck, 1., out)) / w.sum())
    return float(min(p[0], np.exp(np.polyval(np.polyfit(L, np.log(np.maximum(p, 1e-6)), 2), -1)))) if p[0] > 0 else 0.


# ---------------------------------------------------------------- a walk's looks at the ground near the feet

class LeftOut(Exception):
    pass


def track_of(d):
    a = [np.fromfile(p, "<f4") for p in TP.TL._parts(d, "track", "bin")]
    a = np.concatenate([x[:len(x) // 10 * 10].reshape(-1, 10) for x in a]).astype(float) if a else np.zeros((0, 10))
    return a[np.argsort(a[:, 0], kind="stable")]


def near_of(d):
    """-> its near looks [t ms, camera x, y, z, squares], moved onto the map or not"""
    L, moved = [], False
    for p in TP.TL._parts(d, "near", "json"):
        j = json.load(open(p)); L += j.get("looks") or []; moved |= bool(j.get("moved"))
    return L, moved


def clock_of(looks, tr):
    """The page's seconds less the frame's (twin-onref.mjs's way): a look's camera within 2 in of a track record votes."""
    from scipy.spatial import cKDTree
    ok = np.isfinite(tr[:, 2:5]).all(1) & (tr[:, 9] < 2); L = looks[::max(1, len(looks) // 400)]
    if ok.sum() < 10 or not L:
        return None
    T = tr[ok]; C = np.array([r[1:4] for r in L], float); ms = np.array([r[0] for r in L], float)
    v = [T[j, 0] - ms[i] / 1000 for i, js in enumerate(cKDTree(T[:, 2:5]).query_ball_point(np.nan_to_num(C, nan=1e9), .05, p=np.inf)) for j in js]
    v = np.sort(v); n = np.searchsorted(v, v + 1, side="right") - np.arange(len(v)) if len(v) else np.zeros(1, int); i = int(n.argmax())
    return float(np.median(v[i:i + n[i]])) if n[i] >= 20 else None


class Mover:
    """onref.json: each stretch's similarity onto the map, by the metres walked"""

    def __init__(self, j):
        w_ = j.get("windows") or []; self.c = np.array([w["c"] for w in w_], float); self.T = np.array([[w["M"][k] for k in ("theta", "tx", "ty", "s")] for w in w_], float).reshape(-1, 4)
        self.reach = j.get("reachM", 30)
        f = j.get("fallback"); self.f = np.array([f["theta"], f["tx"], f["ty"], f.get("s") or 1], float) if f else np.full(4, np.nan)

    def at(self, odo):
        if not len(self.c):
            if not np.isfinite(self.f).all():
                raise LeftOut("its onref.json holds no stretch placed on the map")
            return np.tile(self.f, (len(odo), 1))
        d = np.abs(np.asarray(odo, float)[:, None] - self.c[None]); i = d.argmin(1); return np.where((d[np.arange(len(i)), i] <= self.reach)[:, None], self.T[i], self.f)


def put(T, P):
    """Session places through similarities T (n,4) -> east, north, height in the walk's own zero"""
    c, s = np.cos(T[:, 0]) * T[:, 3], np.sin(T[:, 0]) * T[:, 3]; u, v = P[:, 0], -P[:, 2]; return np.stack([c * u - s * v + T[:, 1], s * u + c * v + T[:, 2], P[:, 1] * T[:, 3]], 1)


COLS = ("look", "e", "n", "h", "own", "yp", "x", "y", "z", "px", "r")


def gathered(cells, looks):
    c = {k: np.concatenate([a[k] for a in cells]) for k in COLS}; L = {k: np.array([a[k] for a in looks], float) for k in looks[0]}; L["stretch"] = L["stretch"].astype(np.int64); return c, L


def one_look(i, E, P, cam, px, min_n, plane):
    """One look's squares, fitted as the live rule fits them (cloud_study.local_ground_fit): E (k,3) on the map (east, north, height),
    P (k,3) the same in the session. -> the cells kept, the look's own numbers, or None"""
    f = CS.local_ground_fit(np.c_[E[:, 0], E[:, 2], -E[:, 1]], min_n=min_n)
    if f is None:
        return None
    a, b, c, mid, k, rms = f; yp = a * (E[k, 0] - mid[0]) + b * (-E[k, 1] - mid[1]) + c; m = int(k.sum()); own = E[k, 2]; r = np.hypot(E[k, 0] - cam[0], E[k, 1] - cam[1])
    h = yp if plane else own
    # (a plane's height in the session: its own cell's, moved by as much as the plane stands off it)
    s = np.median(own / np.where(np.abs(P[k, 1]) > .3, P[k, 1], np.nan)) if np.isfinite(P[k, 1]).any() and (np.abs(P[k, 1]) > .3).any() else 1.
    s = s if np.isfinite(s) and .8 < s < 1.25 else 1.
    return dict(look=np.full(m, i), e=E[k, 0], n=E[k, 1], h=h, own=own, yp=yp, x=P[k, 0], y=P[k, 1] + (h - own) / s, z=P[k, 2], px=px[k], r=r), \
        dict(camh=(cam[2] - (a * (cam[0] - mid[0]) + b * (-cam[1] - mid[1]) + c)) / np.sqrt(1 + a * a + b * b), rms=rms, slope=np.hypot(a, b), rej=1 - m / len(E))


def near_walk(mapd, rawd, tr_raw):
    """A walk's near looks -> cells, looks (its ms, stretch), or None where it has none"""
    Lm, moved = near_of(mapd) if mapd else ([], False); Lr = near_of(rawd)[0] if rawd else []
    if not Lm and not Lr:
        return None
    raw = {float(r[0]): r for r in Lr}; cells, looks, kept = [], [], []
    if not Lm:
        p = os.path.join(rawd, "onref.json")
        if not os.path.exists(p):
            raise LeftOut("no folder of it on the map, and no onref.json in its raw one")
        off = clock_of(Lr, tr_raw)
        if off is None:
            raise LeftOut("its near looks' clock could not be set on the track's")
        mv = Mover(json.load(open(p))); T = tr_raw; i = np.clip(np.searchsorted(T[:, 0], [r[0] / 1000 + off for r in Lr]), 1, len(T) - 1); t = np.array([r[0] / 1000 + off for r in Lr])
        i = np.where(np.abs(T[i - 1, 0] - t) < np.abs(T[i, 0] - t), i - 1, i)
        A = mv.at(T[i, 1]); fit = None
    else:
        A = None; fit = None if moved else json.load(open(os.path.join(mapd, "fit.json")))["T"]
    for i, r in enumerate(Lm or Lr):
        a = np.asarray(r[4], float).reshape(-1, 4)
        if len(a) < 20:
            continue
        q = raw.get(float(r[0])); s = np.asarray(q[4], float).reshape(-1, 4) if q is not None else None
        P = np.stack([(s[:, 0] + .5) * .25, s[:, 2] / 1000, (s[:, 1] + .5) * .25], 1) if s is not None and len(s) == len(a) else np.full((len(a), 3), np.nan)
        if Lm and moved:
            E = np.stack([a[:, 0] / 1000, -a[:, 1] / 1000, a[:, 2] / 1000], 1); cam = np.array([r[1], -r[3], r[2]], float)
        else:
            if not np.isfinite(P).all():
                P = np.stack([(a[:, 0] + .5) * .25, a[:, 2] / 1000, (a[:, 1] + .5) * .25], 1)
            U = np.tile([fit["theta"], fit["tx"], fit["ty"], 1.], (len(P) + 1, 1)) if fit else np.repeat(A[i:i + 1], len(P) + 1, 0)       # (surfaces.py turns and shifts a walk's one fit, and leaves its size)
            E = put(U, np.r_[P, [r[1:4]]]); cam, E = E[-1], E[:-1]
        if not np.isfinite(E).all():
            continue
        f = one_look(len(looks), E, P, cam, a[:, 3], 20, False)
        if f:
            cells.append(f[0]); looks.append({**f[1], "ms": float(r[0]), "t": np.nan, "stretch": 0, "pic": -1}); kept.append(float(r[0]))
    if not cells:
        return None
    c, L = gathered(cells, looks); L["stretch"] = np.floor((L["ms"] - L["ms"].min()) / 1e4).astype(np.int64)
    off = clock_of(Lr, tr_raw) if rawd else clock_of(Lm, track_of(mapd))
    if off is None:
        raise LeftOut("its near looks' clock could not be set on the track's")
    L["t"] = L["ms"] / 1000 + off; return c, L


def picture_walk(mapd, rawd, grids, names=None):
    """A walk from before the near looks: each picture's plane through its own sure ground near the feet, as surfaces.py fits it.
    grids: the folder of the .rdepth and .sem (the walk's own, or tune_lag.py's mended ones). -> cells, looks, or None"""
    j = [k for p in TP.TL._parts(mapd, "keys", "json") for k in json.load(open(p))]; tr = SS.read_track(mapd); whole = np.isfinite(tr).all(1); said = SS.pose_keys(j, tr[whole])
    # (until 2026-12-23 a record no stretch could place, which is not a number, turned every picture of the walk inside out when it lay
    # beside one of them: segment_study.pose_keys, since mended. `bad`: a walk whose maps of before then have that in them)
    bad = bool((~whole).any() and len(j) and (~np.isfinite(SS.cam_at(tr, np.array([k["t"] for k in j]))).all(1)).any())
    raw = {}
    if rawd:
        q = [k for p in TP.TL._parts(rawd, "keys", "json") for k in json.load(open(p))]; SS.pose_keys(q, SS.read_track(rawd)); raw = {k["name"]: k for k in q}
    fit = json.load(open(os.path.join(mapd, "fit.json"))) if os.path.exists(os.path.join(mapd, "fit.json")) else {}
    cast, one = float(fit.get("castScale") or 1), fit.get("T") or dict(theta=0., tx=0., ty=0.); cut = 0.
    for f in ("view.json", "start.json"):
        p = os.path.join(mapd, f); cut = max(cut, float((json.load(open(p)) if os.path.exists(p) else {}).get("startCutS") or 0))
    cells, looks = [], []
    for no, k in enumerate(j):
        stem = os.path.join(grids, k["name"].rsplit(".", 1)[0])
        if k.get("t", 0) < cut or (names is not None and k["name"] not in names) or not (os.path.exists(stem + ".sem") and os.path.exists(stem + ".rdepth")):
            continue
        b, r = np.fromfile(stem + ".sem", "u1"), np.fromfile(stem + ".rdepth", "<u2"); nx, ny = int(r[0]), int(r[1]); m = nx * ny
        if len(r) < 2 + 2 * m or len(b) < 4 + 2 * m:
            continue
        d, conf = r[2:2 + m] / 1000., r[2 + m:2 + 2 * m] / 255.; on = np.flatnonzero((d > .4) & (conf >= .5) & np.isin(b[4:4 + m], (4, 5, 6)) & (b[4 + m:4 + 2 * m] >= 128))
        if len(on) < 60:
            continue
        Pi = np.linalg.inv(np.asarray(k["proj"], float).reshape(4, 4).T); jj, ii = np.divmod(on, nx); u, v, o = 2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny, np.ones(len(on))
        a4, b4 = np.stack([u, v, -o, o], 1) @ Pi.T, np.stack([u, v, o, o], 1) @ Pi.T; dc = b4[:, :3] / b4[:, 3:] - a4[:, :3] / a4[:, 3:]; dc /= np.linalg.norm(dc, axis=1, keepdims=True)

        def out(V, size):
            R = V[:3, :3] / np.cbrt(np.linalg.det(V[:3, :3])); return V[:3, 3] + (dc @ R.T) * (d[on] * size)[:, None]
        P = out(k["c2w"], cast); C = k["c2w"][:3, 3]; near = (np.hypot(P[:, 0] - C[0], P[:, 2] - C[2]) <= 3.) & (C[1] - P[:, 1] > .4) & (C[1] - P[:, 1] < 2.6)
        if near.sum() < 60:
            continue
        S = out(raw[k["name"]]["c2w"], 1.) if k["name"] in raw else np.full(P.shape, np.nan); U = np.tile([one["theta"], one["tx"], one["ty"], 1.], (int(near.sum()) + 1, 1))
        E = put(U, np.r_[P[near], C[None]]); f = one_look(len(looks), E[:-1], S[near], E[-1], np.ones(int(near.sum())), 60, True)
        if f:
            cells.append(f[0]); looks.append({**f[1], "ms": np.nan, "t": float(k["t"]), "stretch": no // 10, "pic": no})
    return (*gathered(cells, looks), bad, said) if cells else None


def read_walk(wid, mapd, rawd, placed, lot):
    """-> dict(id, kind, c (cells), L (looks), path (t, e, n, h of the phone on the map), z (its placing in the twin))"""
    tr = track_of(rawd or mapd); W = dict(id=wid, map=mapd, raw=rawd, bad=False)
    if not len(tr):
        raise LeftOut("no track")
    got = near_walk(mapd, rawd, tr)
    if got and len(got[0]["look"]) >= 30:
        W.update(kind="near looks", c=got[0], L=got[1])
    else:
        got = picture_walk(mapd, rawd, mapd) if mapd else None
        if not got or len(got[0]["look"]) < 30:
            raise LeftOut("no near looks" + ("" if mapd else ", and its pictures' depth is only in the study pack's folder") + ("; no picture with 60 sure ground cells near the feet" if mapd else ""))
        W.update(kind="its pictures' planes", c=got[0], L=got[1], bad=got[2])
    W["c"]["k"] = lot.square(W["c"]["e"], W["c"]["n"])
    if mapd:
        a = track_of(mapd); f = json.load(open(os.path.join(mapd, "fit.json")))["T"] if os.path.exists(os.path.join(mapd, "fit.json")) else dict(theta=0., tx=0., ty=0.)
        m = put(np.tile([f["theta"], f["tx"], f["ty"], 1.], (len(a), 1)), a[:, 2:5])
    else:
        a = tr; m = put(Mover(json.load(open(os.path.join(rawd, "onref.json")))).at(tr[:, 1]), tr[:, 2:5])
    W["path"] = dict(t=a[:, 0], e=m[:, 0], n=m[:, 1], h=m[:, 2]); W["z"] = TP.load(placed) if placed else None
    if placed and not rawd:
        say(f"  walk {wid}: its photos' path is of no use without its raw folder (--raw): why it is off cannot be said."); W["z"] = None
    return W


def passes_of(W):
    """A walk's passes as surfaces.py keeps them (terrain_of, "looks"): a height a square a stretch, and what each pass knows of itself.
    -> dict of rows; and the walk's own ground (k, z), which the live rule holds on the lidar"""
    c, L = W["c"], W["L"]; ok = c["k"] >= 0; k, s = c["k"][ok], L["stretch"][c["look"][ok]]; S = int(s.max()) + 1; u, i, n = np.unique(k * S + s, return_inverse=True, return_counts=True)
    i = i.ravel()
    mean = lambda v: np.bincount(i, v[ok] if len(v) == len(ok) else v, len(u)) / n; by = lambda v: mean(L[v][c["look"]]); z = mean(c["h"]); own = mean(c["own"])
    P = dict(k=u // S, s=u % S, z=z, n=n, t=by("t"), r=mean(c["r"]), sp=np.sqrt(np.maximum(0, mean((c["own"] - c["yp"]) ** 2))), rej=by("rej"), rms=by("rms"), camh=by("camh"), plane=mean(c["yp"]), own=own, px=mean(c["px"]))
    if W["kind"] == "near looks":
        o = np.lexsort((P["z"], P["k"])); g, st, m = np.unique(P["k"][o], return_index=True, return_counts=True); zz = P["z"][o]; med = (zz[st + (m - 1) // 2] + zz[st + m // 2]) / 2
    else:                                                       # (three cells or more a pass; the walk's own: the middle of all its cells)
        keep = n >= 3; P = {a: v[keep] for a, v in P.items()}; o = np.lexsort((c["h"][ok], k)); g, st, m = np.unique(k[o], return_index=True, return_counts=True); zz = c["h"][ok][o]
        med = (zz[st + (m - 1) // 2] + zz[st + m // 2]) / 2; g, med = g[m >= 3], med[m >= 3]
    return P, (g, med)


# ---------------------------------------------------------------- holding a walk's height

def box_hold(lot, k, z, window=WINDOW):
    """walk-ground.js holdDrift: (lidar - walk) averaged over a window of squares, for the whole walk at once"""
    w, h, r = lot.w, lot.h, window // 2; d, m = np.zeros(w * h), np.zeros(w * h); v = lot.g[k].astype("f4").astype(float) - np.asarray(z).astype("f4"); f = np.isfinite(v)
    d[k[f]], m[k[f]] = v[f], 1

    def box(a):
        s = np.zeros((h + 1, w + 1)); s[1:, 1:] = a.reshape(h, w).cumsum(0).cumsum(1); y, x = np.arange(h), np.arange(w)
        y0, y1, x0, x1 = np.maximum(0, y - r), np.minimum(h, y + r + 1), np.maximum(0, x - r), np.minimum(w, x + r + 1)
        return s[y1][:, x1] - s[y0][:, x1] - s[y1][:, x0] + s[y0][:, x0]
    c = box(m); return np.where(c >= SHARE * (2 * r + 1) ** 2, box(d) / np.maximum(c, 1), np.nan).astype("f4").ravel()


def stretch_diff(P, ref):
    """Each stretch's middle of (ref - pass) over its squares -> stretch numbers, that middle, how many squares, its time, its spread"""
    d = ref[P["k"]] - P["z"]; f = np.isfinite(d); s, i, n = np.unique(P["s"][f], return_inverse=True, return_counts=True); i = i.ravel(); m = gmedian(d[f], i, len(s))
    return s, m, n, np.bincount(i, P["t"][f]) / np.maximum(n, 1), gmedian(np.abs(d[f] - m[i]), i, len(s))


def run_hold(P, ref, T, least=60):
    """THE WALK HELD ALONG ITS OWN TIME: a stretch takes the mean of (lidar - walk) over the stretches within T / 2 seconds of it,
    each by its middle and weighed by its squares; none where under `least` squares speak. -> an offset a pass, and its own doubt (m)"""
    s, m, n, t, _ = stretch_diff(P, ref); a = np.abs(t[:, None] - t[None]) <= max(T / 2, 5); w = a * n; tot = w.sum(1); o = (w * m).sum(1) / np.maximum(tot, 1)
    dev = np.sqrt((w * (m[None] - o[:, None]) ** 2).sum(1) / np.maximum(tot, 1)) / np.sqrt(np.maximum(1, a.sum(1)))
    o = np.where(tot >= least, o, np.nan); j = np.searchsorted(s, P["s"]); j = np.minimum(j, len(s) - 1); ok = s[j] == P["s"]
    return np.where(ok, o[j], np.nan), np.where(ok, np.hypot(dev[j], IN), np.nan)


def tied_hold(Ps, lot, lidar_sd=3 * IN, tie=1 * IN, drift=.5 * IN):
    """THE STRETCHES TIED TO ONE ANOTHER WHERE THEY CROSS (all the walks' at once), and loosely to the lidar: one height a stretch.
    A stretch stands on the lidar within `lidar_sd` whatever its size, on the next of its walk within `drift` a root second, and
    on any stretch sharing 4 squares or more within `tie`. Least squares, a tie that will not fit (a deck under one of the two)
    given less say each round. -> for each walk an offset a pass, and its doubt"""
    from scipy.sparse import coo_matrix, csc_matrix
    from scipy.sparse.linalg import splu
    A = [stretch_diff(P, lot.g) for P in Ps]; off = np.cumsum([0] + [len(a[0]) for a in A]); N = off[-1]
    row, I, J, D, V = np.concatenate([off[q] + np.minimum(np.searchsorted(A[q][0], P["s"]), len(A[q][0]) - 1) for q, P in enumerate(Ps)]), [], [], [], []
    good = np.concatenate([np.isin(P["s"], A[q][0]) for q, P in enumerate(Ps)]); k, z = np.concatenate([P["k"] for P in Ps])[good], np.concatenate([P["z"] for P in Ps])[good]; r = row[good]
    o = np.lexsort((r, k)); k, z, r = k[o], z[o], r[o]
    pi, pj, pd = [], [], []
    for g in range(1, int(np.unique(k, return_counts=True)[1].max())):
        m = np.flatnonzero(k[g:] == k[:-g])
        if not len(m):
            break
        pi.append(r[m]); pj.append(r[m + g]); pd.append(z[m] - z[m + g])
    if pi:
        pi, pj, pd = map(np.concatenate, (pi, pj, pd)); u, i, n = np.unique(pi * N + pj, return_inverse=True, return_counts=True); d = gmedian(pd, i.ravel(), len(u)); f = n >= 4
        I.append(u[f] // N); J.append(u[f] % N); D.append(d[f]); V.append(tie ** 2 + (2 * IN) ** 2 / n[f])      # o_j - o_i = z_i - z_j
    for q, a in enumerate(A):
        dt = np.diff(a[3]); I.append(off[q] + np.arange(len(dt))); J.append(off[q] + 1 + np.arange(len(dt))); D.append(np.zeros(len(dt))); V.append(drift ** 2 * np.maximum(dt, 1))
    I, J, D, V = map(np.concatenate, (I, J, D, V)); L = np.concatenate([a[1] for a in A]); n = np.concatenate([a[2] for a in A]); vl = lidar_sd ** 2 + (6 * IN) ** 2 / np.maximum(1, n / 10)
    w, wl = np.ones(len(D)), np.ones(N); e = np.arange(len(D))
    for _ in range(6):
        B = coo_matrix((np.r_[-np.ones(len(D)), np.ones(len(D))], (np.r_[e, e], np.r_[I, J])), shape=(len(D), N)).tocsr()
        H = csc_matrix(B.T @ B.multiply((w / V)[:, None]) + coo_matrix((wl / vl, (np.arange(N), np.arange(N))), shape=(N, N))); x = splu(H).solve(B.T @ (w / V * D) + wl / vl * L)
        w = 1 / np.maximum(1, np.abs(B @ x - D) / np.sqrt(V) / 1.5) ** 2; wl = 1 / np.maximum(1, np.abs(x - L) / np.sqrt(vl) / 2)
    sd = 1 / np.sqrt(H.diagonal()); out = []
    for q, P in enumerate(Ps):
        j = np.minimum(np.searchsorted(A[q][0], P["s"]), len(A[q][0]) - 1); ok = A[q][0][j] == P["s"]; out.append((np.where(ok, x[off[q] + j], np.nan), np.where(ok, sd[off[q] + j], np.nan)))
    return out


HOLDS = ("walk", "40 ft", "one") + tuple(f"{t} s" for t in RUNS) + ("tied",)      # (the plainest change first)
HOLD_SAID = {"walk": "a walk at once, 21 ft squares (today)", "40 ft": "a walk at once, 41 ft squares (poolPasses' window 40)", "one": "a walk at once by ONE number, its middle off the lidar", "tied": "stretches tied where they cross", "none": "ONE number a walk", "twin": "EVERY PASS SET BY THE TWIN (no rule: what a perfect hold would leave)"}


held_as = lambda h: "held " + {"tied": "by ties", "40 ft": "in 41 ft squares", "one": "by one number"}.get(h, h)


def pool(walks, use, hold, lot, S=None):
    """The passes of the walks `use` on the map with their heights held one way -> rows: k, h (m in the lidar's datum), hd (the hold's own doubt), w, t, and the pass's own numbers"""
    Ps = [walks[q]["P"] for q in use]; out = []; T = tied_hold(Ps, lot) if hold == "tied" else None
    for a, (q, P) in enumerate(zip(use, Ps)):
        if hold in ("walk", "40 ft"):
            d = box_hold(lot, *walks[q]["own"], WINDOW if hold == "walk" else 40); o = d[P["k"]].astype(float); g = lot.around(P["k"], d.astype(float), 2)
            hd = np.hypot(np.nan_to_num(np.nanmax(np.where(np.isfinite(g), g, -np.inf), 1) - np.nanmin(np.where(np.isfinite(g), g, np.inf), 1), nan=0, posinf=0, neginf=0), IN)
            h = P["z"].astype("f4").astype(float) + o
        else:
            if hold == "tied":
                o, hd = T[a]
            elif hold == "one":
                k, z = walks[q]["own"]; d = lot.g[k] - z; o = np.full(len(P["k"]), np.nanmedian(d) if np.isfinite(d).any() else np.nan); hd = 0 * o + 2 * IN
            elif hold == "none":
                d = S.u[P["k"]] - P["z"]; f = S.judge[P["k"]]; o = np.full(len(d), np.median(d[f]) if f.any() else np.nan); hd = 0 * o + IN
            elif hold == "twin":
                s, m, n, _, _ = stretch_diff({k: v[S.judge[P["k"]]] for k, v in P.items()}, S.u); j = np.minimum(np.searchsorted(s, P["s"]), max(0, len(s) - 1))
                o = np.where((s[j] == P["s"]) & (n[j] >= 10), m[j], np.nan) if len(s) else np.full(len(P["k"]), np.nan); hd = 0 * o + IN
            else:
                o, hd = run_hold(P, lot.g, float(hold.split()[0]))
            h = P["z"] + o
        f = np.isfinite(h) & np.isfinite(lot.g[P["k"]])
        out.append(dict({k: v[f] for k, v in P.items()}, pl=np.full(int(f.sum()), float(walks[q]["kind"] != "near looks")), h=h[f], hd=np.nan_to_num(hd[f], nan=IN), w=np.full(int(f.sum()), q)))
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]}


def no_lidar(walks, use, lot, S):
    """--beside (2026-12-25): WHAT IS LEFT OUT OF EVERY RULE HERE BECAUSE THE LIDAR HAS NO GROUND THERE: the passes on such squares (pool, and walk-ground.js the same), and those whose height cannot be held because too little of the lidar's ground lies about them -> dict, counts"""
    O = dict(passes=0, bare=0, unheld=0); at, held, walks_ = [], [], []
    for q in use:
        P = walks[q]["P"]; none = ~np.isfinite(lot.g[P["k"]]); far = ~none & ~np.isfinite(box_hold(lot, *walks[q]["own"])[P["k"]]); O["passes"] += len(none); O["bare"] += int(none.sum()); O["unheld"] += int(far.sum()); u = np.unique(P["k"][none]); at.append(u); held.append(np.unique(P["k"][far])); walks_.append(np.full(len(u), q))
    k, w = np.concatenate(at), np.concatenate(walks_); u, n = np.unique(k, return_counts=True); O.update(squares=len(u), two=int((n >= 2).sum()), twin=int(S.judge[u].sum()), squares_unheld=len(np.setdiff1d(np.concatenate(held), u)), stood=len(np.unique(np.concatenate([walks[q]["P"]["k"] for q in use]))))
    say(f"  BESIDE IT, LEFT OUT FOR WANT OF THE LIDAR and in none of the numbers here: {O['squares']:,} of the {O['stood']:,} sq ft the walks stood on have no ground of the lidar's ({O['bare']:,} of {O['passes']:,} passes); {O['two']:,} of them were stood on by two walks or more, and on {O['twin']:,} the twin could judge. Of {O['squares_unheld']:,} more, one walk or another cannot be held in height, too little of the lidar's ground about them ({O['unheld']:,} passes)."); return O


def visits(R, gap):
    """Passes of one walk within `gap` seconds of each other on a square are ONE visit (they share the phone's error): their mean."""
    o = np.lexsort((R["t"], R["w"], R["k"])); k, w, t = R["k"][o], R["w"][o], R["t"][o]; g = np.cumsum(np.r_[True, (np.diff(k) != 0) | (np.diff(w) != 0) | (np.diff(t) > gap)]) - 1
    n = np.bincount(g); out = {a: np.bincount(g, R[a][o].astype(float)) / n for a in ("h", "t", "r", "sp", "rej", "rms", "hd", "pl")}
    first = np.r_[True, np.diff(g) > 0]; return {**out, "n": np.bincount(g, R["n"][o]), "k": k[first], "w": w[first]}


class Heaps:
    """The heights on every square, in order: H (squares, most), inf where there is no more; n; k; and any column in that order"""

    def __init__(self, R):
        o = np.lexsort((R["h"], R["k"])); self.k, st, self.n = np.unique(R["k"][o], return_index=True, return_counts=True); K = int(self.n.max()); self.i = st[:, None] + np.arange(K)
        self.on = np.arange(K) < self.n[:, None]; self.i = np.where(self.on, self.i, 0); self.o, self.R = o, R; self.H = np.where(self.on, R["h"][o][self.i], np.inf)

    def col(self, a, none=0.):
        return np.where(self.on, np.asarray(a)[self.o][self.i], none)

    def mid(self):
        S = np.arange(len(self.n)); return (self.H[S, (self.n - 1) // 2] + self.H[S, self.n // 2]) / 2

    def group(self, agree, end=None):
        """The most heights within `agree` of one another (of equals the tightest) -> its first, how many, its width.
        end (squares, most): no group may run past it"""
        K = self.H.shape[1]; ar = np.arange(K); up = np.triu(np.ones((K, K), bool)); c = np.zeros(self.H.shape, np.int64); step = max(1, 30_000_000 // (K * K))
        for a in range(0, len(self.n), step):                      # (a square passed a hundred times makes the sums large)
            H = self.H[a:a + step]
            with np.errstate(invalid="ignore"):
                c[a:a + step] = ((H[:, None, :] - H[:, :, None] <= agree) & up).sum(2)
        c = np.where(self.on, c, 0)
        if end is not None:
            c = np.clip(np.minimum(c, end - ar), 0, None)
        S = np.arange(len(self.n)); wd = np.where(c > 0, self.H[S[:, None], np.maximum(0, ar + c - 1)], 0) - np.where(c > 0, self.H, 0)
        i = np.argmax(np.where(c > 0, c * 1e3 - wd, -1), 1); return i, c[S, i], wd[S, i]

    def mean(self, i, c, a=None):
        s = np.c_[np.zeros(len(self.n)), np.cumsum(np.where(self.on, self.H, 0) if a is None else a, 1)]; S = np.arange(len(self.n)); return (s[S, i + c] - s[S, i]) / np.maximum(c, 1)


def believe(R, lot, agree=AGREE, many=MANY, sem=SEM, lone=LONE):
    """walk-ground.js poolPasses' belief, told again so that its numbers and what goes into it can be changed one at a time
    -> squares k, ground, trust (0 not believed)"""
    B = Heaps(R); g = B.mid(); i, c, _ = B.group(agree); yes = (c >= 2) & (3 * c >= 2 * B.n); dev = np.sort(np.where(B.on, np.abs(B.H - g[:, None]), np.inf), 1); S = np.arange(len(g))
    mad = (dev[S, (B.n - 1) // 2] + dev[S, B.n // 2]) / 2
    by = ~yes & (B.n >= many) & (1.25 * 1.4826 * mad / np.sqrt(B.n) <= sem); g = np.where(yes, B.mean(i, c), g); trust = np.where(yes, c, np.where(by, B.n, 0))
    if lone:
        a = np.zeros(lot.w * lot.h, np.int64); a[B.k] = trust > 0; trust = np.where(lot.around(B.k, a, 1).sum(1) >= lone, trust, 0)
    return B.k, g, trust


ONE_WAY = {"by one number a walk": "walk", "by one number for all": "all"}      # poolPasses' `held`


def live(runs, lot):
    """The real rule on these runs: {name: [(P, own)...] or (ground, trust) of the whole map} -> name: dict(ground, trust, fused, from) of the whole map"""
    e = lambda a, t: base64.b64encode(np.ascontiguousarray(a, t).tobytes()).decode(); job = dict(w=lot.w, h=lot.h, lidar=e(lot.g, "<f4"), runs=[])
    for nm, r in runs.items():
        opts, fuse = {}, None
        if isinstance(r, dict):
            opts, fuse, r = r.get("opts", {}), r.get("fuse"), r["walks"]
        job["runs"].append(dict(name=nm, fuse=fuse, ground=e(r[0], "<f4"), trust=e(r[1], "u1")) if isinstance(r, tuple) else dict(name=nm, opts=opts, fuse=fuse, walks=[dict(k=e(own[0], "<i4"), z=e(own[1], "<f4"), sk=e(P["k"], "<i4"), sz=e(P["z"], "<f4")) for P, own in r]))
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "job.json"), os.path.join(d, "out.json"); json.dump(job, open(a, "w"))
        try:
            q = subprocess.run(["node", os.path.join(HERE, "tune-ground.mjs"), a, b], capture_output=True, text=True, check=False)
        except FileNotFoundError:
            raise SystemExit("node is needed: today's rule is run as it is (tune-ground.mjs)")
        if q.returncode or not os.path.exists(b):
            raise SystemExit(f"the live rule did not run: {(q.stderr or q.stdout).strip()[-300:]}")
        r = json.load(open(b))["runs"]
    f = lambda s, t: np.frombuffer(base64.b64decode(s), t)
    return {n: dict(ground=f(x["ground"], "<f4").astype(float), trust=f(x["trust"], "u1"), fused=f(x["fused"], "<f4").astype(float), was=f(x["from"], "u1")) for n, x in r.items()}


# ---------------------------------------------------------------- 1. how far off, and why

def cell_truth(W, lot, TT):
    """Every kept cell of a walk against the twin at the very place the map puts it -> off (m, less nothing), judged, row, x, z"""
    c = W["c"]; P = TT.twin_of(c["e"], c["n"], np.where(c["k"] >= 0, np.nan_to_num(lot.g[c["k"]], nan=np.nanmedian(lot.g)), np.nanmedian(lot.g)))
    u, lo, hi, i = TT.at(P); d, no = nearest(c["h"], u, lo, hi, *TT.others(i, u)); ok = (i >= 0) & TT.may[np.maximum(i, 0)] & opened(P[:, 0], P[:, 2], TT.box) & ~no; return d, ok, u, i, P[:, 0], P[:, 2]


def by_look(look, ok, *vs, least=5):
    """The means of the columns over each look's judged cells -> looks, columns"""
    n = np.bincount(look[ok], minlength=look.max() + 1); g = np.flatnonzero(n >= least); return (g,) + tuple(np.bincount(look[ok], v[ok], len(n))[g] / n[g] for v in vs)


def how_far(W, lot, TT, out, lean=(0., 0.)):
    """One walk's looks: the product's error, and by the photos what of it is the phone's height, the depth and the place."""
    c, L = W["c"], W["L"]; d, ok, u, row, x, z = cell_truth(W, lot, TT); o = out.setdefault(W["id"], {}); o["kind"] = W["kind"]; o["looks"] = len(L["t"]); o["cells"] = int(ok.sum())
    if ok.sum() < 200:
        say(f"  walk {W['id']}: {len(L['t']):,} looks by {W['kind']}, only {int(ok.sum())} cells on ground the twin may judge: CANNOT SAY"); return
    st, zn = units(W["id"], L["t"][c["look"]], x, z); zero = TC.middle(d[ok], TC.even(st[ok], zn[ok])); d = d - zero
    g, dl, xl, zl = by_look(c["look"], ok, d, x, z); sl, zl = units(W["id"], L["t"][g], xl, zl); w = TC.even(sl, zl)
    o["look"] = [float(v) for v in TC.quantile(np.abs(dl), w, [.5, .8, .95])]
    line = f"  walk {W['id']} ({W['kind']}, {len(L['t']):,} looks, {len(np.unique(sl))} stretches of ten seconds judged): ONE LOOK, less one number for the walk, is off {pcts(dl, w)}"
    if W["z"] is None:
        say(line + ". Its photos' path was not given: why, CANNOT SAY."); return
    zz = W["z"]; t = L["t"][c["look"]]; P = np.stack([c["x"], c["y"], c["z"]], 1); near = TP.moment(zz, t)[3]; j = np.clip(np.searchsorted(zz["t"], t), 1, len(zz["t"]) - 1)
    j = np.where(t - zz["t"][j - 1] < zz["t"][j] - t, j - 1, j)
    A = TP.put(zz, np.nan_to_num(P, nan=0), t); good = (near < NEAR_S) & ~zz["doubt"][j] & np.isfinite(P).all(1) & np.isfinite(A).all(1); A = np.where(good[:, None], A, 0)
    ua = A @ TT.M[2, :3] + TT.M[2, 3]
    tu, _, _, i = TT.at(A); ii, rr = np.maximum(i, 0), np.maximum(row, 0)
    flat = good & ok & (i >= 0) & TT.may[ii] & ~TT.beside[ii] & ~TT.beside[rr] & opened(A[:, 0], A[:, 2], TT.box)
    if flat.sum() < 200 or len(np.unique(st[flat])) < 8:
        say(line + f". Only {int(flat.sum())} of its cells were seen within {NEAR_S:.0f} s of a solved photo: why, CANNOT SAY."); return
    wander, depth, place = c["h"] - ua - (c["e"] - c["e"].mean()) * lean[0] - (c["n"] - c["n"].mean()) * lean[1], ua - tu, tu - u; g, a, b, p, xl, zl = by_look(c["look"], flat, wander, depth, place, x, z); sl, zl = units(W["id"], L["t"][g], xl, zl)
    w = TC.even(sl, zl); a = a - TC.middle(a, w); tot = a + b + p
    q80 = lambda v: float(TC.quantile(np.abs(v - TC.middle(v, w)), w, .8))
    o.update(all80=q80(tot), wander80=q80(a), depth80=q80(b), place80=q80(p), no_wander=q80(b + p), no_depth=q80(a + p), no_place=q80(a + b), depth_mid=TC.middle(b, w), pose_sd=float(np.median(zz["sd_axis"][j[flat], 1])), twin80=1.28 * float(np.median(TT.e[ii[flat]])))
    s = TC.sure(q_of(a - TC.middle(a, w)), sl, zl, w, n=200); o["thin"] = s["thin"]
    inl = depth[flat] - np.bincount(c["look"][flat], depth[flat], len(L["t"]))[c["look"][flat]] / np.bincount(c["look"][flat], minlength=len(L["t"]))[c["look"][flat]]
    o["within80"] = float(TC.quantile(np.abs(inl), np.ones(len(inl)), .8))
    say(line + f". Where a photo was solved within {NEAR_S:.0f} s ({len(g):,} looks, steps left out) {o['all80'] / IN:.1f} in on 80%.")
    say(f"    of which, each alone on 80%: THE PHONE'S HEIGHT {TC.said(s)}, THE DEPTH {o['depth80'] / IN:.1f}, THE PLACE it was put at {o['place80'] / IN:.1f}. Taken away one at a time {o['all80'] / IN:.1f} becomes {o['no_wander'] / IN:.1f} without the phone's height, {o['no_depth'] / IN:.1f} without the depth, {o['no_place'] / IN:.1f} without the place. "
        f"The depth puts the ground {o['depth_mid'] / IN:+.1f} in off in the middle; a square about its own look {pcts(inl)}. (The photos' own say of the phone's height: give or take {o['pose_sd'] / IN:.1f} in; it goes into both the first two; the twin's own error, {o['twin80'] / IN:.1f} on 80%, into the depth.)")
    # what the depth's error follows: the distance from the foot (all within 8 ft), within a look so that no shared error counts
    r = c["r"][flat]; lk = c["look"][flat]; n = np.bincount(lk, minlength=len(L["t"])); rm = np.bincount(lk, r, len(n))[lk] / n[lk]
    lean = TC.sure(lambda w_: np.sum(w_ * (r - rm) * inl) / max(1e-9, np.sum(w_ * (r - rm) ** 2)), st[flat], zn[flat], n=200)
    cam = L["camh"][g]; size = TC.sure(lambda w_: np.sum(w_ * b * cam) / max(1e-9, np.sum(w_ * cam ** 2)), sl, zl, w, n=200)
    o.update(lean=float(lean["at"]), lean_lo=float(lean["lo"]), lean_hi=float(lean["hi"]), short=float(size["at"]))
    say(f"    the depth's ground leans {TC.said(lean, '% up with distance from the foot', 100)}; as a share of the phone's height over it {TC.said(size, '% high', 100)}.")


def path_wander(W, TT, out):
    """THE PHONE'S OWN HEIGHT along the walk: the app's (as the map has it) less its photos'. How slowly does it change, would a tilt or a size take it out?"""
    zz, p = W["z"], W["path"]
    if zz is None:
        return
    C, _, _, near, _, _ = TP.moment(zz, p["t"]); j = np.clip(np.searchsorted(zz["t"], p["t"]), 0, len(zz["t"]) - 1); up = C @ TT.M[2, :3] + TT.M[2, 3]
    ok = (near < NEAR_S) & ~zz["doubt"][j] & np.isfinite(up) & np.isfinite(p["h"]) & opened(np.nan_to_num(C[:, 0]), np.nan_to_num(C[:, 2]), TT.box)
    t, a, up, h, e, n, C = p["t"][ok], (p["h"] - up)[ok], up[ok], p["h"][ok], p["e"][ok], p["n"][ok], C[ok]; o = out.setdefault(W["id"], {})
    if len(t) < 300:
        say(f"  walk {W['id']}: its path is known by photos at {len(t)} of {len(p['t']):,} moments: its height's wander CANNOT be said"); return
    w = np.minimum(np.gradient(t), 1.); q = lambda v, k=slice(None): float(TC.quantile(np.abs(v[k] - TC.middle(v[k], w[k])), w[k], .8)); s = {None: q(a)}
    for T in (300, 180, 90, 60, 30, 10):
        cw, cv = np.r_[0, np.cumsum(w)], np.r_[0, np.cumsum(w * a)]; i0, i1 = np.searchsorted(t, t - T / 2), np.searchsorted(t, t + T / 2, side="right")
        s[T] = float(TC.quantile(np.abs(a - (cv[i1] - cv[i0]) / (cw[i1] - cw[i0])), w, .8))
    # a tilt, asked of minutes it was not fitted on
    b = np.floor(t / 120).astype(int); X = np.c_[np.ones(len(t)), e - e.mean(), n - n.mean()]; res = np.full((2, len(t)), np.nan)
    for m in range(4):
        te = b % 4 == m
        if te.any() and (~te).sum() > 200:
            for f, cols in enumerate((1, 3)):
                co = np.linalg.lstsq(X[~te, :cols] * w[~te, None] ** .5, a[~te] * w[~te] ** .5, rcond=None)[0]; res[f, te] = a[te] - X[te, :cols] @ co
    f = np.isfinite(res).all(0); flat, tilt = (float(TC.quantile(np.abs(r[f]), w[f], .8)) if f.any() else np.nan for r in res)
    co = np.linalg.lstsq(X * w[:, None] ** .5, a * w ** .5, rcond=None)[0][1:]; deg = np.degrees(np.hypot(*co)); W["lean"] = co
    # its size upward: the climb over a minute by the photos against the map's
    k = np.searchsorted(t, t + 60); m = (k < len(t)); m[m] &= np.abs(t[k[m]] - t[m] - 60) < 5; dh, du = h[k[m]] - h[m], up[k[m]] - up[m]
    rel = float(np.sqrt(np.mean(dh ** 2))) if m.any() else 0.; st, zn = np.floor(t[m] / 60).astype(int), units("0", t[m], C[m, 0], C[m, 2])[1] if m.any() else np.zeros(0, int)
    o.update(hold={str(T): v for T, v in s.items()}, tilt_deg=float(deg), tilt_from=flat, tilt_to=tilt, relief60=rel)
    line = f"  walk {W['id']}: its height about ONE number wanders {s[None] / IN:.1f} in on 80%; about its own mean over 5 min {s[300] / IN:.1f}, 3 min {s[180] / IN:.1f}, 90 s {s[90] / IN:.1f}, 60 s {s[60] / IN:.1f}, 30 s {s[30] / IN:.1f}, 10 s {s[10] / IN:.1f}. One tilt for the walk ({deg:.2f} deg) would make {flat / IN:.1f} into {tilt / IN:.1f} on minutes it was not fitted on"
    if rel > 8 * IN and m.sum() > 300:
        Y = np.c_[dh, e[k[m]] - e[m], n[k[m]] - n[m]]          # (a leaning walk climbs too, the way it leans: its lean asked along with its size)
        r = TC.sure(lambda w_: np.linalg.solve((Y * w_[:, None]).T @ Y + 1e-9 * np.eye(3), (Y * w_[:, None]).T @ du)[0], st, zn, n=200)
        if not r["thin"]:
            o["up_size"], o["up_lo"], o["up_hi"] = float(r["at"]), float(r["lo"]), float(r["hi"])
        line += f". Its climbs want {TC.said(r, 'times the size the map gave them', 1, 3)}"
    else:
        line += ". Too little rise and fall in a minute to ask the heights' own size"
    say(line + ".")


def whose_lean(g, lidar, O):
    """What the walks' leans have in common is no walk's wander: the TWIN's lean on the map where the lidar's ground wants it leaned the same way;
    else the walks' own (their heights' size on a lot that slopes, their sense of down). -> the twin's lean (rise over run), nought where it has none"""
    if len(g) < 2:
        return np.zeros(2)
    c, e_ = g.mean(0), float(np.sqrt(np.sum(np.var(g, 0, ddof=1)) / len(g))); a, sa, sb = float(np.degrees(np.hypot(*c))), float(np.degrees(e_)), O["twin_lean_sd"]; O["walks_lean"], O["walks_lean_sd"] = a, sa
    there = a > .1 and a > 2.5 * sa; same = there and np.degrees(np.hypot(*(c - lidar))) < max(.5 * a, 2 * np.hypot(sa, np.nan_to_num(sb))); O["whose_lean"] = "the twin" if same else "the walks" if there else None
    say(f"   What the {len(g)} walks' leans have IN COMMON: {a:.2f} deg (give or take {sa:.2f}): " + ("the lidar's ground wants the same of the twin, so THE TWIN LEANS ON THE MAP; it is taken out of the phone's height below." if same else
        "the lidar's ground does not want it of the twin, so it is THE WALKS' OWN, all alike (on a lot that slopes their heights' size does this: see 4 (7))." if there else "not surely any."))
    return c if same else np.zeros(2)


def pairs_apart(R, S, out):
    """HOW FAR APART IN TIME must two passes be to be two witnesses? Of the pairs within 2 in of one another, how many are both over 2 in off."""
    o = np.lexsort((R["t"], R["w"], R["k"])); k, w, t, h = (R[a][o] for a in ("k", "w", "t", "h")); d, no = off(S, k, h); ok = S.judge[k] & ~no; rows = []
    I, J = [], []
    for g in range(1, int(np.unique(k, return_counts=True)[1].max())):
        m = np.flatnonzero((k[g:] == k[:-g]) & ok[g:]); I.append(m); J.append(m + g)
    if not I:
        return rows
    I, J = np.concatenate(I), np.concatenate(J); gap = np.abs(t[J] - t[I]); same = w[I] == w[J]; agree = np.abs(h[I] - h[J]) <= AGREE; both = agree & (np.abs(d[I] + d[J]) / 2 > GOOD)
    for nm, m in ([(f"{a}-{b} s" if b < 1e8 else f"over {a} s", same & (gap >= a) & (gap < b)) for a, b in ((0, 20), (20, 40), (40, 90), (90, 300), (300, 1e9))] + [("two walks", ~same)]):
        if (m & agree).sum() >= 30:
            rows.append((nm, int(m.sum()), float(agree[m].mean()), float(both[m & agree].mean()), float(np.quantile(np.abs(h[I] - h[J])[m], .8))))
    out["pairs"] = {r[0]: r[1:] for r in rows}; return rows


# ---------------------------------------------------------------- 3. which height, and how sure

FEATS = (("visits", "ln(visits within 2 in of it)"), ("share", "that as a share of all the square's visits"), ("walks", "walks among them, 1 to 3, less 1"),
         ("cells", "ln(quarter-metre cells behind them)"), ("rough", "ln(1 + inches a square stands off its look's plane)"), ("foot", "feet from the phone's foot"),
         ("rejected", "share of the look its plane left out"), ("rms", "ln(1 + inches the look scatters about its plane)"), ("hold", "ln(inches of doubt in the hold)"),
         ("beside", "ln(1 + inches off a plane through the walks' own heights on the 24 squares round it)"), ("alone", "share of the 24 squares round it with no height"),
         ("below", "share of visits 3 in or more under it"), ("above", "share of visits 3 in or more over it"), ("slope", "the lidar's slope, rise over run"),
         ("planes", "share of the visits by a walk's pictures and not its near looks"), ("named", "1 where the walks' own names call the square a deck, a pool, a roof or solid"))
SIGN = dict(visits=1, share=1, walks=1, cells=1)               # the way each signal may speak: these for a height, all the rest against it (a fit that says otherwise has found an accident)
LIDAR = ("lidar", "ln(1 + inches off the lidar's ground)")
BUILT = (4, 5, 6, 7)                                           # surfaces.py's kinds of a square that are no ground: solid, a deck, a pool, a roof
LEAST = .04                                                    # a signal whose spread here is under this is not offered: a fit on so little change gives a number that means nothing on another lot


def candidates(R, lot, kinds, gap):
    """THE HEIGHTS A SQUARE OFFERS (its largest group within 2 in, the next one, the middle of all) and what is known of each -> rows"""
    V = visits(R, gap); B = Heaps(V); S, K = len(B.n), B.H.shape[1]; ar = np.arange(K); mid = B.mid(); i, c, _ = B.group(AGREE)
    i2, c2, _ = B.group(AGREE, np.where(ar < i[:, None], i[:, None], np.where(ar < (i + c)[:, None], ar, 10 ** 6)))
    h1, h2 = B.mean(i, c), B.mean(i2, c2); s = np.concatenate([np.arange(S), np.flatnonzero(c2 > 0), np.flatnonzero((B.n >= 3) & (np.abs(mid - h1) > .5 * IN))])
    h = np.concatenate([h1, h2[c2 > 0], mid[(B.n >= 3) & (np.abs(mid - h1) > .5 * IN)]])
    H = B.H[s]; a, b = (H < h[:, None] - AGREE - 1e-9).sum(1), (H <= h[:, None] + AGREE + 1e-9).sum(1); m = b - a; q = m > 0
    s, h, a, b, m, H = s[q], h[q], a[q], b[q], m[q], H[q]; r = np.arange(len(s)); k = B.k[s]

    def tot(col):
        t = np.c_[np.zeros(S), np.cumsum(B.col(col), 1)][s]; return t[r, b] - t[r, a]
    # the walks' own ground round it: a plane through the middles of the 24 squares about it, twice, the second time with those off it by
    # inches given less say (under 6 of them: not known, taken as 4 in off). Nothing of the lidar in it
    base = np.full(lot.w * lot.h, np.nan); base[B.k] = mid; near = lot.around(k, base); ok = np.isfinite(near); have = ok.sum(1)
    A = np.array([(1., dr, dc) for dr in range(-2, 3) for dc in range(-2, 3) if dr or dc]); y = np.where(ok, near - h[:, None], 0.); v = ok.astype(float)
    for _ in range(2):
        co = np.linalg.solve(np.einsum("ni,ij,ik->njk", v, A, A) + 1e-3 * np.eye(3), np.einsum("ni,ij,ni->nj", v, A, y)[..., None])[..., 0]; v = ok / (1 + ((y - co @ A.T) / (2 * IN)) ** 2)
    side = np.where(have < 6, 4 * IN, np.abs(co[:, 0])); n = B.n[s]; ws = sum((tot(V["w"] == w) > 0).astype(int) for w in np.unique(V["w"]))
    X = dict(visits=np.log(m), share=m / n, walks=np.minimum(ws, 3) - 1., cells=np.log(np.maximum(1, tot(V["n"]))), rough=np.log1p(tot(V["sp"]) / m / IN), foot=tot(V["r"]) / m / CELL, rejected=tot(V["rej"]) / m, rms=np.log1p(tot(V["rms"]) / m / IN),
             hold=np.log(np.maximum(.5, tot(V["hd"]) / m / IN)), beside=np.log1p(side / IN), alone=1 - have / 24, below=(H < h[:, None] - 3 * IN).sum(1) / n, above=((H > h[:, None] + 3 * IN) & np.isfinite(H)).sum(1) / n, slope=lot.slope[k],
             planes=tot(V["pl"]) / m, named=(np.isin(kinds[k], BUILT).astype(float) if kinds is not None else np.zeros(len(k))), lidar=np.log1p(np.abs(h - lot.g[k]) / IN))
    # whose square it is: the walk with the most visits there, and when it first came (its piece of evidence)
    u, j, c = np.unique(np.searchsorted(B.k, V["k"]) * 1000 + V["w"].astype(int), return_index=True, return_counts=True); o = np.lexsort((-c, u // 1000))
    f = o[np.r_[True, np.diff(u[o] // 1000) > 0]]
    return dict(s=s, k=k, h=h, n=n, m=m, X=X, main=(u[f] % 1000)[s], t=V["t"][j[f]][s])


def fit(X, y, w, feats=(), ridge=2.):
    """A logistic fit -> (b0, b) in the columns' own units. feats: the columns' names; one that speaks the wrong way (SIGN) is given no say"""
    use = np.ones(X.shape[1], bool)
    while True:
        b0, b = fit_free(X[:, use], y, w, ridge); full = np.zeros(X.shape[1]); full[use] = b; bad = np.array([full[i] * SIGN.get(f, -1) for i, f in enumerate(feats)] or [0.])
        if bad.min(initial=0) >= -1e-12 or not use.any():
            return b0, full
        use[int(np.argmin(bad * (np.std(X, axis=0) if len(feats) else 1)))] = False


def fit_free(X, y, w, ridge):
    mu, sd = np.average(X, axis=0, weights=w), np.sqrt(np.average((X - np.average(X, axis=0, weights=w)) ** 2, axis=0, weights=w)); sd = np.where(sd > 1e-6, np.maximum(sd, LEAST), 1e9)
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]; b = np.zeros(Z.shape[1]); P = np.diag(np.r_[1e-6, np.full(X.shape[1], ridge)])
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30))); v = np.maximum(w * p * (1 - p), 1e-9); step = np.linalg.solve((Z * v[:, None]).T @ Z + P, Z.T @ (w * (y - p)) - P @ b); b += step
        if np.abs(step).max() < 1e-6:
            break
    return float(b[0] - (b[1:] * mu / sd).sum()), b[1:] / sd


def chance(X, co):
    return 1 / (1 + np.exp(-np.clip(co[0] + X @ co[1], -30, 30)))


def cols(T, feats):
    return np.stack([T["X"][f] for f in feats], 1) if len(feats) else np.zeros((len(T["k"]), 0))


def loss(p, y, w):
    p = np.clip(p, 1e-4, 1 - 1e-4); return float(-np.sum(w * (y * np.log(p) + (1 - y) * np.log(1 - p))) / np.sum(w))


def best_of(T, p):
    """Each square's likeliest height -> rows"""
    o = np.lexsort((-p, T["k"])); return o[np.r_[True, np.diff(T["k"][o]) > 0]]


def area_at(p, b2, b6, w, lim2=MAY2, lim6=MAY6, blocks=None):
    """The most area that may be believed, the surest first, with no more than lim2 of it over 2 in and lim6 over 6 in (with blocks:
    the review's bound, (blocks x risk + 1) / (blocks + 1), held under them instead) -> area, the least chance believed"""
    if not len(p) or w.sum() <= 0:
        return 0., np.inf
    o = np.argsort(-p, kind="stable"); c = np.cumsum(w[o]); d = np.maximum(c, 1e-12); r2, r6 = np.cumsum((w * b2)[o]) / d, np.cumsum((w * b6)[o]) / d
    if blocks:
        r2, r6 = (blocks * r2 + 1) / (blocks + 1), (blocks * r6 + 1) / (blocks + 1)
    ok = np.flatnonzero((r2 <= lim2 + 1e-12) & (r6 <= lim6 + 1e-12) & np.r_[np.diff(p[o]) < 0, True] & (c > 0)); return (float(c[ok[-1]]), float(p[o][ok[-1]])) if len(ok) else (0., np.inf)


class Judge:
    """What a set of heights on squares is worth against the twin: k, h, and a score p (the surest first)"""

    def __init__(self, S, k, h, walk_ids, main, t, snow=False):
        self.k, self.h = k, h; self.ok, self.d, self.b2, self.b6 = mark(S, k, h, snow); self.w = self.ok.astype(float); self.deck = h > S.deck_half[k]; self.e = np.nan_to_num(S.e[k])
        self.st = np.zeros(len(k), np.int64); self.zn = S.zone[k]; self.main = main
        for q, wid in enumerate(walk_ids):
            m = main == q; self.st[m] = units(wid, t[m], S.x[k][m], S.z[k][m])[0]


def risk(J, on):
    """Of what is believed: sq ft judged, the share over 2 in and over 6 in"""
    n = float((J.w * on).sum()); return n, float((J.w * on * J.b2).sum() / max(n, 1)), float((J.w * on * J.b6).sum() / max(n, 1))


def without(J, on):
    """The same two shares with the twin's own error taken out of them (about)"""
    f = J.ok & on
    if f.sum() < 100:
        return [np.nan, np.nan]
    return [bare(J.d[f], J.deck[f], J.e[f], np.ones(int(f.sum())), lim) for lim in (GOOD, GROSS)]


about = lambda b: f"{'under 1%' if b[0] < .01 else format(b[0], '.0%')} and {'under 0.1%' if b[1] < .001 else format(b[1], '.1%')}"
bare_said = lambda b: f" The twin's own error widens these: without it {about(b)}, about." if np.isfinite(b).all() else ""


def bounds(J, on, n=300):
    f = J.ok & on
    if f.sum() < 30:
        return "THIN: cannot say", dict(thin=True, lo=[0, 0], hi=[1, 1])
    s = TC.sure(lambda w: np.array([np.sum(w * J.b2[f]), np.sum(w * J.b6[f])]) / w.sum(), J.st[f], J.zn[f], n=n)
    return f"over 2 in {s['at'][0]:.0%} ({s['lo'][0]:.0%} to {s['hi'][0]:.0%}), over 6 in {s['at'][1]:.1%} ({s['lo'][1]:.1%} to {s['hi'][1]:.1%}; {s['stretches']} stretches, {s['zones']} zones{'; THIN: cannot say' if s['thin'] else ''})", dict(thin=s["thin"], lo=s["lo"].tolist(), hi=s["hi"].tolist())


def learn(tabs, S, feats, folds, kinds):
    """THE CHANCE, FITTED OUT OF PLACE AND OUT OF WALK. tabs: the candidates of the pool of all the walks ("all"), of all but one
    (("without", w)) and of each alone (("alone", w)). A height in fold F on a square mostly walk w's is judged by a fit on squares 6 ft and
    more outside F from pools without w. kinds: each walk's (near looks, or pictures).
    -> the fits {(F, w)}: (coefficients, the least chance to believe, whether a walk of w's kind was among those fitted on)"""
    out = {}
    for F in folds:
        for w in range(len(kinds)):
            use = [tabs[n] for n in ([("without", w)] if ("without", w) in tabs else []) + [("alone", q) for q in range(len(kinds)) if q != w and ("alone", q) in tabs]] or [tabs["all"]]
            out[F, w] = (*fitted(use, S, feats, F), len(kinds) == 1 or kinds[w] in [k for q, k in enumerate(kinds) if q != w])
    return out


def fitted(use, S, feats, F=None):
    X, y, W = [], [], []
    for T in use:
        ok, _, b2, _ = mark(S, T["k"], T["h"]); m = ok & (~S.near[T["k"], F] if F is not None else True)
        X.append(cols(T, feats)[m]); y.append(~b2[m]); W.append(np.full(int(m.sum()), 1. / len(use)))
    X, y, W = np.concatenate(X), np.concatenate(y), np.concatenate(W)
    if len(y) < 60 or y.mean() in (0, 1):
        return (30. if len(y) and y.all() else -30., np.zeros(len(feats))), 0.5
    co = fit(X, y.astype(float), W, feats); T = use[0]; p = chance(cols(T, feats), co); j = best_of(T, p); ok, _, b2, b6 = mark(S, T["k"][j], T["h"][j])
    m = ok & (~S.near[T["k"][j], F] if F is not None else True); return co, area_at(p[j][m], b2[m], b6[m], np.ones(int(m.sum())))[1]


def apply(T, fits, S, feats, one=None):
    """-> each candidate's chance by the fit that saw neither its place nor its square's main walk (none, where it saw no walk of that
    kind), and the least chance that fit believes"""
    p, least = np.full(len(T["k"]), np.nan), np.full(len(T["k"]), np.inf); X = cols(T, feats); main = T["main"] if one is None else np.full(len(T["k"]), one)
    for (F, w), (co, thr, kin) in fits.items():
        m = (S.fold[T["k"]] == F) & (main == w); p[m], least[m] = chance(X[m], co) if kin else 0., thr
    return p, least


def choose_feats(T, S, names, folds):
    """The signals that earn their place: each dropped in turn, the cheapest to lose first, while the chance of what was not fitted on
    (by place) is said no worse by half a per cent -> those kept; the surprise with all, with those, and with those less each"""
    m, _, b2, _ = mark(S, T["k"], T["h"]); y = (~b2).astype(float)

    def held(fs):
        p = np.full(len(y), np.nan); X = cols(T, fs)
        for F in folds:
            tr, te = m & ~S.near[T["k"], F], m & (S.fold[T["k"]] == F)
            if tr.sum() > 50 and te.any():
                p[te] = chance(X[te], fit(X[tr], y[tr], np.ones(int(tr.sum())), fs))
        f = np.isfinite(p); return loss(p[f], y[f], np.ones(int(f.sum()))) if f.any() else np.inf
    fs = [f for f in names if np.std(T["X"][f][m]) > LEAST] if m.any() else []; first = best = held(fs)
    while fs:
        a, f = min((held([g for g in fs if g != f]), f) for f in fs)
        if a > best * 1.005 or a > first * 1.01:
            break
        fs.remove(f); best = min(best, a)
    return fs, first, held(fs), {f: held([g for g in fs if g != f]) for f in fs}, loss(np.full(int(m.sum()), y[m].mean()), y[m], np.ones(int(m.sum())))


# ---------------------------------------------------------------- the run

def same_as_kept(path, walks, lot):
    """ground-passes.json, only to check that the passes built here are those the map was made of"""
    j = json.load(open(path)); un = lambda s, t: np.frombuffer(zlib.decompress(base64.b64decode(s)), t); W, off = int(j["w"]), (int(j["i0"]) - lot.i0, int(j["j0"]) - lot.j0); kept = []
    for d in j["walks"]:
        k = un(d.get("sk") or d["k"], "<i4"); z = un(d.get("sz") or d["z"], "<f4"); c, r = k % W + off[0], k // W + off[1]; f = (c >= 0) & (r >= 0) & (c < lot.w) & (r < lot.h)
        kept.append(np.unique(np.stack([(r * lot.w + c)[f], np.round(z[f] / .002)], 1).astype(np.int64), axis=0))
    said = []
    for W_ in walks:
        P = W_["P"]; m = np.stack([P["k"], np.round(P["z"] / .002)], 1).astype(np.int64); best = 0.
        for q in kept:
            code = lambda a, d: a[:, 0] * 10 ** 7 + a[:, 1] + d + 5 * 10 ** 6; hit = np.zeros(len(m), bool)
            for d in (-1, 0, 1):
                hit |= np.isin(code(m, d), code(q, 0))
            best = max(best, float(hit.mean()))
        said.append(best)
    say(f"  the passes built here against the map's own ({len(kept)} walks kept): the same to 0.1 in on " + ", ".join(f"{b:.0%}" for b in said) + (". NOT THE SAME: what follows is then not of the ground that ships" if min(said) < .95 else "."))
    return said


def offers(R, S):
    """How often one of a square's heights is within 2 in of the twin's, and how often one would be by luck (the twin's moved 4 to 8 in) -> per square: R, R0, visits"""
    B = Heaps(R); f = S.judge[B.k]; H, k = B.H[f], B.k[f]; r, c = np.nonzero(np.isfinite(H)); h = H[r, c]
    hit = lambda d: np.bincount(r, np.abs(off(S, k[r], h - d)[0]) <= GOOD, len(k)).clip(0, 1)
    return hit(0.), np.mean([hit(s * d * IN) for s in (-1, 1) for d in (4, 5.3, 6.7, 8)], 0), B.n[f], k


def table(rows):
    """Lines of a rule each: name, judged sq ft believed, over 2 in, over 6 in"""
    line = "    "
    for nm, (n, a, b) in rows:
        s = f"{nm}: {n:,.0f} sq ft, {a:.0%} over 2 in, {b:.1%} over 6 in"; line = line + ("; " if line.strip() else "") + s if len(line) + len(s) < 820 else (say(line + "."), "    " + s)[1]
    say(line + ".")


def run(clean, twin_map, lidar, out, walks, raw=(), placed=(), mend=(), passes=None, kinds=None, aside=None, lockbox=False, rule=None, sure=None, level=False, beside=False):
    box = "lock box" if lockbox else ""; O = dict(v=1, lockbox=lockbox, walks={})
    name = lambda p: (re.search(r"\d{13}", os.path.basename(os.path.normpath(p))) or [sys.exit(f"no walk's number in the name {os.path.basename(os.path.normpath(p))}")])[0]
    frozen = json.load(open(rule))["rule"] if rule else None
    if lockbox and not frozen:
        raise SystemExit("the lock box is opened for a rule already frozen: --rule <the out.json it was written in>")
    j = json.load(open(twin_map)); M = np.array(j["M"], float).reshape(4, 4)
    if not j.get("ok"):
        raise SystemExit(f"the twin is not on the map (twin-map.json says ok: false; {j.get('why') or j.get('reason') or 'no reason kept'})")
    if frozen:                                                   # (a frozen rule is judged as it was fitted)
        sure, level = sure or frozen.get("sure"), level or frozen.get("level", False)
    C, lot, limits, sd = Clean(clean, box=box), Lot(lidar), (sure,) if sure else LIMITS, j.get("sd") or {}; O["level"] = bool(level)

    def laid(M, lim):
        T = Truth(C, M, box, aside, lim * IN); return T, T.squares(lot)
    TT, S = laid(M, limits[-1]); say(f"THE WALKS' GROUND AGAINST THE TWIN'S{': THE LOCK BOX ALONE' if lockbox else ' (the lock box left out of every number)'}. A number with no range beside it has not been asked how sure it is: it ranks, and proves nothing. The twin's place on the map: height sure to {float(sd.get('height_m') or np.nan) / IN:.1f} in, tilt to {float(sd.get('tilt_deg') or np.nan):.2f} deg.")
    if S.judge.sum() < 200:
        say(f"  The twin may judge only {int(S.judge.sum()):,} sq ft there (its own error under {limits[-1]:.1f} in): UNDER 200, nothing can be said."); json.dump({**O, "why": "the twin judges too little"}, open(out, "w")); return O
    K = None
    if kinds:
        m = json.load(open(kinds)); a = np.frombuffer(zlib.decompress(base64.b64decode(m["kinds"])), "u1"); K = np.zeros(lot.w * lot.h, np.uint8)
        r, c = np.divmod(np.arange(len(a)), int(m["w"])); r, c = r + int(m["j0"]) - lot.j0, c + int(m["i0"]) - lot.i0; f = (r >= 0) & (c >= 0) & (r < lot.h) & (c < lot.w)
        K[(r * lot.w + c)[f]] = a[f]
    if frozen and "named" in frozen["feats"] and K is None:
        raise SystemExit("the frozen rule asks the squares' names: --map <the same surfaces-map.json>")
    dirs = {name(p): [p, None, None, None] for p in walks}
    for at, ps in ((1, raw), (2, placed), (3, mend)):
        for p in ps:
            dirs.setdefault(name(p), [None] * 4)[at] = p
    for a, b in TC.REPLAY_OF.items():
        if a in dirs and b in dirs:
            dirs.pop(a); say(f"  walk {a} is a replay of walk {b}: left out of the pool (one walk is not two).")
    Ws = []
    for wid, (mapd, rawd, pl, md) in dirs.items():
        if not mapd and not rawd:
            say(f"  walk {wid}: no folder of it given: LEFT OUT."); continue
        try:
            W = read_walk(wid, mapd, rawd, pl, lot)
        except LeftOut as e:
            say(f"  walk {wid}: LEFT OUT ({e})."); O["walks"][wid] = dict(left_out=str(e)); continue
        W["P"], W["own"] = passes_of(W); W["mend"] = md
        if len(W["own"][0]) < 30:
            say(f"  walk {wid}: LEFT OUT ({len(W['own'][0])} squares with a height: the live rule asks 30)."); continue
        Ws.append(W)
        say(f"  walk {wid}: {len(W['L']['t']):,} looks by {W['kind']}, {len(W['own'][0]):,} sq ft in {len(np.unique(W['P']['s']))} stretches" + (f" (the whole walk); put on the map from {'its folder there' if mapd else 'its raw parts by onref.json'}") + ("" if pl else "; its photos' path not given") + ".")
        if W["bad"]:
            say("    A FAULT MENDED 2026-12-23: a track record no stretch could place made segment_study.pose_keys read this walk's pictures INSIDE OUT; maps made before then have that in them, here they are read the right way.")
    if not Ws:
        say("  No walk could be read: nothing done."); json.dump(O, open(out, "w")); return O
    ids, Q = [W["id"] for W in Ws], list(range(len(Ws))); O["order"] = ids; stood = np.unique(np.concatenate([W["P"]["k"] for W in Ws])); on = np.zeros(len(lot.g), bool); on[stood] = True
    # HOW SURE MUST THE TWIN BE TO JUDGE: the tightest limit that leaves enough to say anything by (chosen by counting squares, before any height is looked at)
    m = S.judge & on; had = [int((m & (S.e <= x * IN)).sum()) for x in (.7,) + LIMITS]; sure = next((x for x in limits if (m & (S.e <= x * IN)).sum() >= ENOUGH and len(np.unique(S.zone[m & (S.e <= x * IN)])) >= 6), limits[-1]); O["sure"] = float(sure)
    TT, S = laid(M, sure); B, lidar_lean, O["twin_lean_sd"] = {}, np.zeros(2), np.nan
    for how in ("number", "plane", "bend"):
        by, lean, give = broadly(S, lot, S.judge, how)
        if by is None:
            break
        B[how] = by; O[f"left {how}"] = float(np.quantile(np.abs((lot.g - S.u - by)[S.judge & np.isfinite(lot.g) & ~S.beside]), .8))
        if how == "plane":
            lidar_lean, O["twin_lean"], O["twin_lean_sd"] = lean, float(np.degrees(np.hypot(*lean))), give
    if level:                                                    # (a frozen rule's lean is the one it was fitted by; metres and rise over run from the map file's own corner)
        if not frozen and "plane" not in B:
            raise SystemExit("--level: too few places where both the twin and the lidar have ground to lay the one on the other")
        f = np.flatnonzero(np.isfinite(lot.g)); O["level_by"] = a, b, c = frozen["level_by"] if frozen else np.linalg.lstsq(np.c_[lot.e[f] - lot.e[0], lot.n[f] - lot.n[0], np.ones(len(f))], B["plane"][f], rcond=None)[0].tolist()
        T = np.eye(4); T[2] = [a, b, 1, c - a * lot.e[0] - b * lot.n[0]]; M = T @ M; TT, S = laid(M, sure); went = a * (lot.e - lot.e[0]) + b * (lot.n - lot.n[0]) + c; B = {k: v - went for k, v in B.items()}; lidar_lean = lidar_lean - [a, b]
    S.by, S.named = B, np.isin(K, BUILT) if K is not None else None; say(f"  Of the {int((on & S.open).sum()):,} sq ft the walks stood on{'' if lockbox else ' outside the lock box'} the twin may judge {had[0]:,} where its own error is under 0.7 in, {had[1]:,} under 1.0, {had[2]:,} under 1.5, {had[3]:,} under 2.0. JUDGED HERE: UNDER {sure:.1f}{'' if len(limits) == 1 else (' (the tightest that leaves %d sq ft in 6 tiles)' if int((S.judge & on).sum()) >= ENOUGH else ' (the loosest: not even that leaves %d sq ft)') % ENOUGH}: {int((S.judge & on).sum()):,} sq ft, {int((S.judge & on & S.beside).sum()):,} of them at or beside a step, {int((S.rule & S.open & on).sum()):,} SURE enough to set a rule; its error on them {pcts(S.e[S.judge & on])}.")
    if not B:
        say("  THE TWIN AND THE LIDAR, BROADLY: under 10 tiles of 5 m where both have ground: whether the twin leans CANNOT be said.")
    else:
        say(f"  THE TWIN AND THE LIDAR, BROADLY (5 m tiles): the lidar's ground stands from the twin's {O['left number'] / IN:.1f} in on 80% after one number, {O['left plane'] / IN:.1f} after one lean of {O['twin_lean']:.2f} deg (give or take {O['twin_lean_sd']:.2f}), {O['left bend'] / IN:.1f} after a slow bend." + (" --level: THE TWIN WAS LAID ON THE LIDAR BY THAT LEAN before anything below." if level else ""))
    if passes and not lockbox:
        O["same"] = same_as_kept(passes, Ws, lot)
    L = live({"today": [(W["P"], W["own"]) for W in Ws], **{n: dict(opts=dict(held=v), walks=[(W["P"], W["own"]) for W in Ws]) for n, v in ONE_WAY.items()}, **({f"alone {q}": [(Ws[q]["P"], Ws[q]["own"])] for q in Q} if len(Ws) > 1 else {})}, lot)
    lot.ways = {n: L[n] for n in ONE_WAY}
    memo = {}

    def pooled(use, hold):
        k = (tuple(use), hold)
        if k not in memo:
            memo[k] = pool(Ws, use, hold, lot, S)
        return memo[k]
    if beside:
        O["no lidar"] = no_lidar(Ws, Q, lot, S)
    # the port against the real rule
    R0 = pooled(Q, "walk"); k, g, tr = believe(R0, lot); t = L["today"]; bad = int((t["trust"][k] != np.minimum(tr, 255)).sum()) + int((np.abs(t["ground"][k] - g) > 1e-4).sum())
    O["port_off"] = bad
    if bad > .001 * len(k):                                      # (a square in thousands lies on the very edge of a number and falls by rounding)
        say(f"  THE RULE TOLD AGAIN HERE IS NOT walk-ground.js's on {bad} of {len(k):,} squares: today's numbers are the real rule's, the changed ones below are to be read with care.")
    first = {}
    for q in Q:                                                  # (whose square it is, and when it first came: the piece of evidence)
        o = np.argsort(Ws[q]["P"]["t"], kind="stable"); kk, i, c = np.unique(Ws[q]["P"]["k"][o], return_index=True, return_counts=True); first[q] = (kk, Ws[q]["P"]["t"][o][i], c)
    main, mt, mc = np.zeros(lot.w * lot.h, int), np.zeros(lot.w * lot.h), np.zeros(lot.w * lot.h, int)
    for q, (kk, tt, c) in first.items():
        m = c > mc[kk]; main[kk[m]], mt[kk[m]], mc[kk[m]] = q, tt[m], c[m]
    judge = lambda k, h, snow=False: Judge(S, k, h, ids, main[k], mt[k], snow); stood = np.unique(R0["k"]); stood_open = stood[S.open[stood]]; can = float(S.judge[stood].sum())
    O["stood"], O["judged"] = int(len(stood_open)), int(can)
    if can < 200:
        say(f"  The twin can judge only {can:,.0f} of the {len(stood_open):,} sq ft the walks stood on: nothing can be said."); json.dump({**O, "why": "the twin judges too little of what was walked"}, open(out, "w")); return O
    J0 = judge(k, t["ground"][k]); on0 = t["trust"][k] > 0; n0, a0, b0 = risk(J0, on0); O["today"] = dict(sqft=n0, over2=a0, over6=b0, all=int((on0 & S.open[k]).sum()))
    O["evidence"] = int(len(np.unique(np.stack([J0.st[J0.ok], J0.zn[J0.ok]], 1), axis=0)))

    if not lockbox:
        say("1. HOW FAR OFF, AND WHY. THE PHONE'S OWN HEIGHT along the walk first, its app's path against its photos':"); [path_wander(W, TT, O["walks"]) for W in Ws]
        lean = whose_lean(np.array([W["lean"] for W in Ws if "lean" in W]).reshape(-1, 2), lidar_lean, O)
        say("   A LOOK, A PASS, A WALK (50 / 80 / 95% of looks, a ten-second stretch in an 8 m tile counting once):"); [how_far(W, lot, TT, O["walks"], lean) for W in Ws]
        for nm, hold in (("less ONE number a walk", "none"), ("held on the lidar as today", "walk")):
            R = pooled(Q, hold); e, no = off(S, R["k"], R["h"]); f = S.judge[R["k"]] & ~no
            u = [units(ids[q], R["t"][f & (R["w"] == q)], S.x[R["k"]][f & (R["w"] == q)], S.z[R["k"]][f & (R["w"] == q)]) for q in Q]
            st, zn = (np.concatenate([a[i] for a in u]) for i in (0, 1)); o = np.concatenate([np.flatnonzero(f & (R["w"] == q)) for q in Q]); ee = e[o]; w = TC.even(st, zn)
            c = np.unique(st, return_inverse=True)[1].ravel(); whole = gmedian(ee, c, c.max() + 1)[c] if len(c) else ee
            O[f"pass {hold}"] = [float(v) for v in TC.quantile(np.abs(ee), w, [.5, .8, .95])]
            O[f"pass {hold} whole80"], O[f"pass {hold} own80"] = float(TC.quantile(np.abs(whole), w, .8)), float(TC.quantile(np.abs(ee - whole), w, .8))
            one = {}
            for q in Q:
                m = {k: v[R["w"] == q] for k, v in R.items()}
                if len(m["k"]):
                    b = Heaps(m); one[q] = (b.k, b.mid())
            wk = np.concatenate([(lambda d_, no_: d_[S.judge[k_] & ~no_])(*off(S, k_, h)) for k_, h in one.values()]) if one else np.zeros(0)
            if hold == "none" and one:
                a = {"k": np.concatenate([v[0] for v in one.values()]), "h": np.concatenate([v[1] for v in one.values()])}; b = Heaps(a); witness = (b.k, b.mid())
            say(f"   ALL WALKS, {nm}: ONE PASS on a square foot is off {pcts(ee, w)}; the pass as a whole {pcts(whole, w)}, a square about its own pass {pcts(ee - whole, w)}. ONE WALK (the middle of its passes there) is off {pcts(wk)}.")
        odd_one(S, lot, *witness, O)
        # what the walks offer
        r, rl, n, kk = offers(R0, S); lead = []
        for a, b in ((1, 1), (2, 2), (3, 3), (4, 5), (6, 10), (11, 999)):
            m = (n >= a) & (n <= b)
            if m.sum() >= 30:
                lead.append(f"{a if a == b else f'{a}-{b}' if b < 999 else f'{a} or more'} pass{'es' if b > 1 else ''} ({int(m.sum()):,} sq ft) {r[m].mean():.0%}, by luck {rl[m].mean():.0%}, so {(r[m].mean() - rl[m].mean()) / max(1e-9, 1 - rl[m].mean()):.0%}")
        O["offered"] = dict(R=float(r.mean()), luck=float(rl.mean()), net=float((r.mean() - rl.mean()) / max(1e-9, 1 - rl.mean())))
        say(f"2. WHAT THE WALKS OFFER: {len(stood_open):,} sq ft stood on outside the lock box, the twin can judge {int(can):,}. One of a square's passes is within 2 in on {r.mean():.0%} of them; the twin's height moved 4 to 8 in would find one on {rl.mean():.0%}; so past luck {O['offered']['net']:.0%}. By passes: " + "; ".join(lead) + ".")
    said, bd = bounds(J0, on0); O["today"]["bounds"] = bd; O["today"]["bare"] = without(J0, on0)
    say(f"   TODAY'S RULE (walk-ground.js itself) believes {O['today']['all']:,} sq ft; of the {n0:,.0f} the twin can judge {said}.{bare_said(O['today']['bare'])}")
    sure_sq = S.rule[k] & S.open[k]
    if (sure_sq & on0).sum() >= 30:
        f = sure_sq & on0; say(f"   On the {int(f.sum()):,} of them where the twin is SURE: over 2 in {J0.b2[f].mean():.0%}, over 6 in {J0.b6[f].mean():.1%}.")
        O["today"]["sure"] = [int(f.sum()), float(J0.b2[f].mean()), float(J0.b6[f].mean())]
    J1 = judge(k, t["ground"][k], True); m1 = risk(J1, on0); m2 = risk(judge(k, t["ground"][k]), on0 & ~S.aside[k]); O["today"]["snowless"], O["today"]["aside"] = m1, m2
    say(f"   The same against the second capture's snowless ground where it has one: over 2 in {m1[1]:.0%}, over 6 in {m1[2]:.1%}" + (f"; with the set-aside things out: {m2[1]:.0%}, {m2[2]:.1%} on {m2[0]:,.0f}" if TT.aside else "") + ".")
    if not lockbox:
        holds_and_rules(Ws, ids, lot, S, pooled, Q, O, judge)
    J, on = the_choice(Ws, lot, S, pooled, Q, O, K, judge, frozen)
    against(lot, S, O, t, k, on0, J0, J, on, stood)
    if not lockbox:
        faults(Ws, ids, lot, S, TT, pooled, Q, O, k, on0, J0)
        if len(Ws) > 1:
            alone(ids, S, O, L, J)
    in_short(O, lockbox); json.dump(O, open(out, "w"), indent=1, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)); return O


def holds_and_rules(Ws, ids, lot, S, pooled, Q, O, judge):
    """Today's rule with one thing changed at a time"""
    O["holds"], kept = {}, {}; say("   THE HOLD, a way at a time (each pass's height against the twin's, 50 / 80 / 95%; how much of the walks' passes it can hold at all):")
    for h in HOLDS + ("twin",):
        R = pooled(Q, h); e, no = off(S, R["k"], R["h"]); f = S.judge[R["k"]] & ~no; e = e[f]; st = np.zeros(int(f.sum()), np.int64)
        for q in Q:
            m = R["w"][f] == q; st[m] = units(ids[q], R["t"][f][m], S.x[R["k"]][f][m], S.z[R["k"]][f][m])[0]
        zn = S.zone[R["k"]][f]; w = TC.even(st, zn); fd = S.fold[R["k"]][f]; have = len(R["k"]) / sum(len(W["P"]["k"]) for W in Ws)
        O["holds"][h] = dict(q=[float(v) for v in TC.quantile(np.abs(e), w, [.5, .8, .95])] if len(e) else [np.nan] * 3, have=have, fold={str(F): float(TC.quantile(np.abs(e[fd != F]), w[fd != F], .8)) if (fd != F).sum() > 30 else np.nan for F in range(3)})
        say(f"     {HOLD_SAID.get(h, 'the walk held along its own time, ' + h)}: {pcts(e, w)}; holds {have:.0%}."); kept[h] = (((R["w"] * 10 ** 5 + R["s"]) * lot.w * lot.h + R["k"])[f], e, st, zn)
    b = best_hold({h: v["q"][1] for h, v in O["holds"].items()}, {h: v["have"] for h, v in O["holds"].items()})
    if b != "walk":
        _, i, j = np.intersect1d(kept["walk"][0], kept[b][0], return_indices=True); (x, st, zn), y = (kept["walk"][n][i] for n in (1, 2, 3)), kept[b][1][j]; w = TC.even(st, zn); qx, qy = q_of(x), q_of(y)
        d = TC.sure(lambda v: qx(v) - qy(v), st, zn, w, n=200); O["hold gain"] = [float(d[a]) for a in ("at", "lo", "hi")]; say(f"     '{b}' against today's on the same passes, on 80%: nearer by {TC.said(d)}.")
    base = [("today", dict()), ("agreeing within 1 in", dict(agree=.0254)), ("within 3 in", dict(agree=.0762)), ("no belief by many passes", dict(many=10 ** 6)), ("4 believed neighbours, not 2", dict(lone=4)), ("a believed square may stand alone", dict(lone=0))]
    rows, js = [], {}; O["rules"] = {}

    def one(nm, R, kw, never=None):
        k, g, tr = believe(R, lot, **kw); tr = np.where(never[k], 0, tr) if never is not None else tr; J = judge(k, g); on = tr > 0; r = risk(J, on); js[nm] = J, on
        O["rules"][nm] = dict(sqft=r[0], over2=r[1], over6=r[2], all=int((on & S.open[k]).sum()), at=area_at(tr.astype(float) * on, J.b2, J.b6, J.w * on)[0]); rows.append((nm, r))
    for nm, kw in base:
        one(nm, pooled(Q, "walk"), kw)
    if S.named is not None:
        one("never where the walks' own names say a deck, a pool, a roof or solid", pooled(Q, "walk"), {}, S.named)
        out_ = [dict(W, P={a: v[~S.named[W["P"]["k"]]] for a, v in W["P"].items()}, own=tuple(v[~S.named[W["own"][0]]] for v in W["own"])) for W in Ws]
        if all(len(W["own"][0]) for W in out_):
            one("the same, and such squares left out of the hold too", pool(out_, Q, "walk", lot, S), {})
    for g in (20, 60):
        one(f"passes under {g} s apart counted once", visits(pooled(Q, "walk"), g), {})
    for h in HOLDS[1:]:
        one(held_as(h), pooled(Q, h), {}); one(held_as(h) + ", 60 s one visit", visits(pooled(Q, h), 60), {})
    one("EVERY PASS SET BY THE TWIN", pooled(Q, "twin"), {})
    say("   TODAY'S RULE WITH ONE THING CHANGED (sq ft it believes that the twin can judge, and how much of that is wrong):"); table(rows)
    # the three that give the most ground rightly believed at no more risk than today's, and how sure of it (the same squares, both rules, drawn again and again)
    right = lambda r: r["sqft"] * (1 - r["over2"]); q = O["rules"]["today"]; N = len(lot.g); J0, on0 = js["today"]; put_ = lambda J, on, bad: (lambda a: (a.__setitem__(J.k, J.w * on * (J.b2 if bad else ~J.b2)), a)[1])(np.zeros(N))
    top = sorted((nm for nm, r in O["rules"].items() if nm != "today" and "BY THE TWIN" not in nm and r["over2"] <= q["over2"] and r["over6"] <= q["over6"] and right(r) > right(q)), key=lambda nm: -right(O["rules"][nm]))[:3]; O["singles"] = []
    for nm in top:
        J, on = js[nm]; st = np.zeros(N, np.int64); st[J0.k] = J0.st; st[J.k] = J.st; a, b = put_(J, on, 0) - put_(J0, on0, 0), put_(J, on, 1) - put_(J0, on0, 1); f = S.judge | (a != 0) | (b != 0); f &= st > 0; W = float(f.sum())
        d = TC.sure(lambda v: np.array([np.sum(v * a[f]), np.sum(v * b[f])]) * W / max(1e-9, v.sum()), st[f], S.zone[f], n=200); O["singles"].append(dict(name=nm, right=right(O["rules"][nm]), over2=O["rules"][nm]["over2"], over6=O["rules"][nm]["over6"], more=[float(d[x][0]) for x in ("at", "lo", "hi")], wrong=[float(d[x][1]) for x in ("at", "lo", "hi")], thin=d["thin"]))


def best_hold(q80, have):
    """The hold whose passes lie nearest the twin's; a plainer one (earlier in HOLDS) within a tenth of it is taken before it"""
    v = {h: q80[h] for h in HOLDS if np.isfinite(q80[h]) and have[h] > .5 * have["walk"]}; return next(h for h in HOLDS if h in v and v[h] <= 1.1 * min(v.values())) if v else "walk"


def the_choice(Ws, lot, S, pooled, Q, O, K, judge, frozen, gap=60):
    """3. The chance that a height is within 2 in, and the area it lets be believed"""
    folds = [f for f in range(4) if f != TC.LOCK_BOX]; tabs, kinds = {}, [W["kind"] for W in Ws]

    def tables(h):
        if h not in tabs:
            tabs[h] = {"all": candidates(pooled(Q, h), lot, K, gap)}
            for w in Q if len(Q) > 1 else ():
                for n, use in ((("without", w), [q for q in Q if q != w]), (("alone", w), [w])):
                    R = pooled(use, h)
                    if len(R["k"]):
                        tabs[h][n] = candidates(R, lot, K, gap)
        return tabs[h]

    def scored(feats, fav, keep=None):
        """Every square's likeliest height by the fits that saw neither its place nor its main walk"""
        got = []
        for F in folds:
            T = tables(fav[F]); fits = learn(T, S, feats, [F], kinds); p, least = apply(T["all"], fits, S, feats); f = np.flatnonzero(np.isfinite(p))
            j = f[best_of({"k": T["all"]["k"][f]}, p[f])]; got.append((T["all"]["k"][j], T["all"]["h"][j], p[j], least[j], T["all"]["m"][j]))
            if keep is not None:
                keep[F] = fits
        return [np.concatenate([g[i] for g in got]) for i in range(5)]
    if frozen:
        T = candidates(pooled(Q, frozen["hold"]), lot, K, frozen["gap"]); p = chance(cols(T, frozen["feats"]), (frozen["b0"], np.array(frozen["b"]))); j = best_of(T, p)
        J = judge(T["k"][j], T["h"][j]); J.p, J.m = p[j], T["m"][j]; O["rule"] = frozen
        say(f"3. THE FROZEN RULE (held '{frozen['hold']}'; {', '.join(frozen['feats'])}), nothing fitted here:"); return J, J.p >= frozen["least"]
    holds = {h: O["holds"][h] for h in HOLDS}; have = {h: v["have"] for h, v in holds.items()}; fav = {F: best_hold({h: v["fold"][str(F)] for h, v in holds.items()}, have) for F in folds}
    hold = best_hold({h: v["q"][1] for h, v in holds.items()}, have)
    T = tables(hold); names = [f for f, _ in FEATS if f != "named" or K is not None]; feats, first, now, drop, nothing = choose_feats(T["all"], S, names, folds)
    say(f"3. THE CHOICE. The hold that does best on the other places: {', '.join(f'fold {F}: {h}' for F, h in fav.items())}. A square's candidates: its largest group within 2 in, the next, the middle of all; passes of a walk under {gap} s apart are one visit.")
    say(f"   Signals tried {len(names)}, kept {len(feats)} (the surprise a height, its log loss held out by place: {nothing:.3f} knowing nothing, {first:.3f} with all, {now:.3f} with those). What each is worth (what the surprise grows by without it): " + ", ".join(f"{f} {v - now:+.3f}" for f, v in sorted(drop.items(), key=lambda a: -a[1])) + ".")
    fits = {}; k, h, p, least, m = scored(feats, fav, fits); J = judge(k, h); J.p, J.m = p, m; J.fits, J.tabs, J.feats, J.fav = fits, tables, feats, fav
    none = [Ws[w]["id"] for w in Q if len(Q) > 1 and kinds.count(kinds[w]) == 1]
    if none:
        say(f"   walk {', '.join(none)}: the only one of its kind here (by {kinds[ids_of(Ws, none[0])]}), so nothing was learnt of such a walk without it: where a square is mostly its own the score believes nothing.")
    J.R = visits(pooled(Q, hold), gap)
    (b0, b), thr = fitted([T["all"]] + [v for n, v in T.items() if n != "all"], S, feats)
    O["rule"] = dict(sure=O["sure"], level=O["level"], level_by=O.get("level_by"), hold=hold, gap=gap, feats=feats, b0=b0, b=np.asarray(b).tolist(), least=thr, fav={str(F): v for F, v in fav.items()})
    # and were the lidar's own distance let in as a signal?
    k, h, p = scored(feats + ["lidar"], fav)[:3]; Jl = judge(k, h); O["with_lidar"] = area_at(p, Jl.b2, Jl.b6, Jl.w)[0]
    # one change at a time: the score with today's hold left as it is (today's belief with the new hold is among the rules above)
    k, h, p = scored(feats, {F: "walk" for F in folds})[:3]; Jl = judge(k, h); O["old_hold"] = area_at(p, Jl.b2, Jl.b6, Jl.w)[0]; return J, J.p >= least


def ids_of(Ws, wid):
    return next(q for q, W in enumerate(Ws) if W["id"] == wid)


def against(lot, S, O, t, k, on0, J0, J, on, stood):
    """The score beside today's rule and the lidar"""
    n, a, b = risk(J, on); said, bd = bounds(J, on); at_new = area_at(J.p, J.b2, J.b6, J.w)[0]; tr = t["trust"][k].astype(float)
    at_old = area_at(np.where(on0, tr, 0), J0.b2, J0.b6, J0.w * on0)[0]; n0, a0, b0 = risk(J0, on0); same = area_at(J.p, J.b2, J.b6, J.w, a0, b0)[0]
    B = len(np.unique(J.st[J.ok & on] // 10_000 * 10 ** 9 + J.zn[J.ok & on])); held = area_at(J.p, J.b2, J.b6, J.w, blocks=max(1, B))[0]
    held2 = area_at(J.p, J.b2, J.b6, J.w, lim6=1., blocks=max(1, B))[0]
    O["new"] = dict(sqft=n, over2=a, over6=b, all=int((on & S.open[J.k]).sum()), bounds=bd, at=at_new, at_today=at_old, at_todays_risk=same, bounded=held, bounded2=held2, blocks=B)
    say(f"   THE SCORE, judged where it was not fitted: it believes {O['new']['all']:,} sq ft; of the {n:,.0f} the twin can judge {said}.{bare_said(without(J, on))} (Its mark was set on the other places and walks to keep 10% and 1%.)")
    O["new"]["bare"] = without(J, on)
    if getattr(J, "m", None) is not None:
        one = on & (J.m <= 1.5); n1, a1, b1 = risk(J, one); n2_, a2_, b2_ = risk(J, on & ~one); O["new"]["one visit"] = [n1, a1, b1]
        say(f"   Of that, {n1:,.0f} sq ft rest on ONE visit alone{f' ({a1:.0%} over 2 in, {b1:.1%} over 6 in)' if n1 >= 30 else ''} and {n2_:,.0f} on two or more that agree{f' ({a2_:.0%}, {b2_:.1%})' if n2_ >= 30 else ''}. Today's rule believes no square on one pass.")
    f = S.rule[J.k] & S.open[J.k] & on; few = int((S.rule & S.open).sum())
    if f.sum() >= 30:
        O["new"]["sure"] = [int(f.sum()), float(J.b2[f].mean()), float(J.b6[f].mean())]
        say(f"   On the {int(f.sum()):,} of them where the twin is SURE: over 2 in {J.b2[f].mean():.0%}, over 6 in {J.b6[f].mean():.1%}.")
    if few < 500:
        say(f"   ONLY {few:,} sq ft ARE SURE: by the clean twin's own word these numbers may rank rules, not set a mark.")
    # is a chance of 80% right eight times in ten?
    f = J.ok & np.isfinite(J.p); y = ~J.b2[f]; p = np.clip(J.p[f], .001, .999); edges = np.quantile(p, np.linspace(0, 1, 6)); q = np.clip(np.searchsorted(edges, p, side="right") - 1, 0, 4)
    cal = [(float(p[q == i].mean()), float(y[q == i].mean()), int((q == i).sum())) for i in range(5) if (q == i).sum() >= 20]
    c0, c1 = fit(np.log(p / (1 - p))[:, None], y.astype(float), np.ones(len(p)), ridge=1e-6) if 0 < y.mean() < 1 and np.ptp(p) > 1e-6 else (np.nan, [np.nan])
    O["calibration"] = dict(a=float(c0), b=float(c1[0]), bins=cal)
    say("   Is its chance to be believed? Said / right, in five parts: " + ("; ".join(f"{a_:.0%} / {b_:.0%} ({n_:,})" for a_, b_, n_ in cal) or "too few") + (f". (A straight answer is slope 1, start 0: slope {float(c1[0]):.2f}, start {float(c0):+.2f}.)" if np.isfinite(c0) else ". (All of one kind: how straight it answers cannot be asked.)"))
    # the plan's measure: the area at 10% over 2 in and 1% over 6 in, the score's against today's, both drawn again and again on the same squares
    ks, _, i1 = np.unique(np.r_[k, J.k], return_index=True, return_inverse=True); i1 = i1.ravel()
    lay = lambda v, i, none: (lambda a_: (a_.__setitem__(i, v), a_)[1])(np.full(len(ks), none, float)); a_, b_ = i1[:len(k)], i1[len(k):]
    pn, po = lay(J.p, b_, -1.), lay(np.where(on0, tr, 0), a_, 0.)
    n2, n6, o2, o6 = lay(J.b2, b_, 1.), lay(J.b6, b_, 1.), lay(J0.b2, a_, 1.), lay(J0.b6, a_, 1.); st, zn = lay(J.st, b_, 0), S.zone[ks]; st = np.where(st == 0, lay(J0.st, a_, 0), st)
    vn, vo = lay(J.w, b_, 0.), lay(J0.w * on0, a_, 0.); g = S.judge[ks] | (vn > 0) | (vo > 0); W = float(g.sum())
    d = TC.sure(lambda v: (lambda x, y_: np.array([x - y_, x - 1.15 * y_, x, y_]) * W / max(1e-9, v.sum()))(area_at(pn[g], n2[g], n6[g], v * vn[g])[0], area_at(po[g], o2[g], o6[g], v * vo[g])[0]), st[g], zn[g], n=200)
    O["gain"] = dict(at=d["at"].tolist(), lo=d["lo"].tolist(), hi=d["hi"].tolist(), thin=d["thin"])
    say(f"   THE PLAN'S MEASURE, sq ft (that the twin can judge) at no more than 10% over 2 in and 1% over 6 in: the score {at_new:,.0f} ({d['lo'][2]:,.0f} to {d['hi'][2]:,.0f}), today's rule (by how many passes agree) {at_old:,.0f} ({d['lo'][3]:,.0f} to {d['hi'][3]:,.0f}); the score less today's {d['at'][0]:+,.0f} ({d['lo'][0]:+,.0f} to {d['hi'][0]:+,.0f}){'; THIN: cannot say' if d['thin'] else ''}. "
        f"At today's own risk ({a0:.0%} and {b0:.1%}) the score believes {same:,.0f} against {n0:,.0f}. Held to the review's bound on {B} separate walk-and-tile blocks: {held2:,.0f} by the 10% mark, {held:,.0f} by both{' (the 1% mark cannot be shown with fewer than 100 blocks)' if B < 100 else ''}.")
    if "with_lidar" in O:
        h = O["rule"]["hold"]; nm = "today" if h == "walk" else held_as(h); O["new_hold"] = O["rules"][nm]["at"]
        say(f"   ONE CHANGE AT A TIME, the same measure: the hold alone ('{h}', today's belief) {O['new_hold']:,.0f}; the score alone (today's hold) {O['old_hold']:,.0f}; both {at_new:,.0f}.")
        say(f"   (Were its distance from the LIDAR let in as a signal: {O['with_lidar']:,.0f} sq ft. That picks the squares where the lidar is right already, and the owner's word is that the lidar is a loose check and never a rule: not in the score.)")
    # (the plan's G4 and G5: is it any one walk's doing, or the set-aside things'?)
    whose = lay(J.main, b_, -1); whose = np.where(whose < 0, lay(J0.main, a_, -1), whose); lead = lambda m: area_at(pn, n2, n6, vn * m)[0] - area_at(po, o2, o6, vo * m)[0]
    less = [lead(whose != q) for q in np.unique(whose[g])]; put_aside = lead(~S.aside[ks]); O["gain"]["less a walk"], O["gain"]["set aside"] = less, put_aside
    now = lay(on, b_, 0.) > 0; was, bad = (po > 0) & (vo > 0), o2 > 0
    O["dropped"] = [int((was & ~bad & ~now).sum()), int((was & bad & ~now).sum()), int((was & ~bad).sum()), int((was & bad).sum())]
    say(f"   WHAT IS LOST: of the {O['dropped'][2]:,} sq ft today's rule believes rightly the score drops {O['dropped'][0]:,}; of the {O['dropped'][3]:,} it believes wrongly it drops {O['dropped'][1]:,}." + (f" Its lead with any one walk's squares left out: {min(less):+,.0f} to {max(less):+,.0f}" if len(less) > 1 else "") + (f"; with the set-aside things out {put_aside:+,.0f}" if S.aside.any() else "") + ".")
    if S.named is not None:
        r = risk(J, on & ~S.named[J.k]); O["new"]["not named"] = list(r); say(f"   THE SCORE, and never where the walks' own names say a deck, a pool, a roof or solid: {r[0]:,.0f} sq ft judged, {r[1]:.0%} over 2 in, {r[2]:.1%} over 6 in.")
    # THE PICK ALONE, believed or not: where one of a square's passes (held as the score has them) is within 2 in, does the height chosen stand within 2 in?
    if hasattr(J, "R"):
        r_, _, _, kk = offers(J.R, S); has = np.zeros(len(lot.g), bool); has[kk[r_ > 0]] = True; ho, hn = J0.ok & has[k], J.ok & has[J.k]
        if min(ho.sum(), hn.sum()) >= 30:
            O["pick"] = [float((~J0.b2[ho]).mean()), float((~J.b2[hn]).mean())]
            say(f"   THE PICK ALONE, believed or not, where one of the passes (held as the score holds them) was within 2 in ({int(has[S.judge].sum()):,} sq ft): today's height is within 2 in on {O['pick'][0]:.0%}, the score's likeliest on {O['pick'][1]:.0%}.")
    # is it the twin that leans, and not the walks?
    r = {}
    for nm, by in S.by.items():
        S2 = shifted(S, by); a2, c2 = risk(Judge(S2, k, J0.h, O["order"], J0.main, 0 * J0.h), on0), risk(Judge(S2, J.k, J.h, O["order"], J.main, 0 * J.h), on); el = off(S2, stood, lot.g[stood])[0]; f = S.judge[stood] & np.isfinite(el); r[nm] = [a2[1], c2[1], float((np.abs(el[f]) > GOOD).mean())]
    O["were it the twin"] = r
    if r:
        say(f"   WERE IT THE TWIN AND NOT THE WALKS: over 2 in, today's rule / the score / the lidar, as the twin lies {a0:.0%} / {a:.0%} / {np.mean(np.abs(off(S, stood, lot.g[stood])[0][S.judge[stood] & np.isfinite(lot.g[stood])]) > GOOD):.0%}; the twin's height set on the lidar here " + "; ".join(f"{dict(number='by one number', plane='and leaned', bend='and slowly bent')[nm]} {v[0]:.0%} / {v[1]:.0%} / {v[2]:.0%}" for nm, v in r.items()) + ". (A held walk follows the lidar in all that is broad, so what these take away is the twin and the lidar parting, and which of them is right is not known.)")
    # 5. the lidar on the same squares
    e, no = off(S, np.arange(len(lot.g)), lot.g); f = S.judge & np.isfinite(e) & ~no; st = np.zeros(len(e), bool); st[stood] = True; g = f & st
    O["lidar"] = dict(over2=float((np.abs(e[g]) > GOOD).mean()), over6=float((np.abs(e[g]) > GROSS).mean())); rows = []
    say(f"5. THE LIDAR'S OWN GROUND on the {int(g.sum()):,} sq ft stood on that the twin can judge: off {pcts(e[g])}; over 2 in {O['lidar']['over2']:.0%}, over 6 in {O['lidar']['over6']:.1%}.{bare_said([bare(e[g], np.zeros(int(g.sum()), bool), S.e[g], np.ones(int(g.sum())), x) for x in (GOOD, GROSS)])} (A loose check both ways: it is good to about 4 in, averages each 1 m, and the twin's height on the map was set by it.)")
    for nm, m in (("level (slope under 5%)", (lot.slope < .05) & ~S.beside), ("5-10%", (lot.slope >= .05) & (lot.slope < .1) & ~S.beside), ("10-20%", (lot.slope >= .1) & (lot.slope < .2) & ~S.beside), ("over 20%", (lot.slope >= .2) & ~S.beside), ("AT OR BESIDE A STEP", S.beside)):
        lay_ = np.full(len(e), np.nan); lay_[k[on0]] = J0.d[on0]; new = np.full(len(e), np.nan); new[J.k[on]] = J.d[on]; m = m & g; bo, bn = m & np.isfinite(lay_), m & np.isfinite(new)
        if m.sum() >= 30:
            p_ = lambda v: f"{(np.abs(v) > GOOD).mean():.0%} / {(np.abs(v) > GROSS).mean():.0%}" if len(v) >= 20 else "too few"
            rows.append(f"{nm}, {int(m.sum()):,} sq ft: the lidar {p_(e[m])}; where today's rule believes ({int(bo.sum()):,}) it {p_(lay_[bo])}, the lidar there {p_(e[bo])}; where the score does ({int(bn.sum()):,}) it {p_(new[bn])}, the lidar {p_(e[bn])}")
            O["lidar"][nm] = dict(n=int(m.sum()), lidar=float((np.abs(e[m]) > GOOD).mean()), today=[int(bo.sum()), float((np.abs(lay_[bo]) > GOOD).mean()) if bo.any() else None, float((np.abs(e[bo]) > GOOD).mean()) if bo.any() else None], new=[int(bn.sum()), float((np.abs(new[bn]) > GOOD).mean()) if bn.any() else None, float((np.abs(e[bn]) > GOOD).mean()) if bn.any() else None])
    say("   Over 2 in / over 6 in, by the lidar's slope:"); [say("     " + r + ".") for r in rows]
    # what the maps then get, eased squares too
    gd, tr2 = np.full(lot.w * lot.h, np.nan, "f4"), np.zeros(lot.w * lot.h, "u1"); gd[J.k] = J.h; tr2[J.k[on]] = 2; new = live({"new": (gd, tr2)}, lot)["new"]; O["maps"] = {}
    for nm, x in (("today's rule", t), *getattr(lot, "ways", {}).items(), ("the score", new)):
        r = {}
        for what, m in (("taken from the walks", x["was"] == 2), ("eased beside them", x["was"] == 3)):
            m = m & f; x_, y_ = np.abs(off(S, np.arange(len(lot.g)), x["fused"])[0])[m], np.abs(e)[m]
            r[what] = (int(m.sum()), float(np.mean(x_ < y_ - .5 * IN)) if m.any() else 0, float(np.mean(x_ > y_ + .5 * IN)) if m.any() else 0, float(np.quantile(x_, .8)) if m.any() else np.nan, float(np.quantile(y_, .8)) if m.any() else np.nan)
        O["maps"][nm] = r
        if x is not t and nm in ONE_WAY:                       # the real rule with its walks held another way: what it believes, and the lidar on the same squares
            b_ = (x["was"] == 2) & f; z_, l_ = off(S, np.arange(len(lot.g)), x["ground"])[0][b_], e[b_]; O["maps"][nm]["believes"] = [int((x["was"] == 2).sum()), int(b_.sum()), float((np.abs(z_) > GOOD).mean()), float((np.abs(z_) > GROSS).mean()), float((np.abs(l_) > GOOD).mean()), float((np.abs(l_) > GROSS).mean())]
            say(f"   THE REAL RULE, THE WALKS HELD {nm.upper()} (poolPasses held '{ONE_WAY[nm]}'): believes {int((x['was'] == 2).sum()):,} sq ft; of the {int(b_.sum()):,} the twin can judge over 2 in {(np.abs(z_) > GOOD).mean():.0%}, over 6 in {(np.abs(z_) > GROSS).mean():.1%}; the lidar on the same squares {(np.abs(l_) > GOOD).mean():.0%} and {(np.abs(l_) > GROSS).mean():.1%}.")
        say(f"   WHAT THE MAPS THEN GET (fuseGround), {nm}: " + "; ".join(f"{w} {v[0]:,} sq ft judged, half an inch or more nearer the twin than the lidar on {v[1]:.0%} and farther on {v[2]:.0%}, {v[3] / IN:.1f} in on 80% against the lidar's {v[4] / IN:.1f}" for w, v in r.items() if w != "believes") + ".")
        if nm in ONE_WAY or nm == "today's rule":
            O["maps"][nm]["easing"] = easing(S, lot, x, say, f", {nm}")
            on2 = (x["was"] == 2).astype("u1") * 2; ways = live({f"whole for {a_} ft and in gaps to {2 * g_}, let go over {b_} more": dict(fuse=dict(gap=g_, hold=a_, feather=b_), walks=(x["ground"].astype("f4"), on2)) for g_, a_, b_ in EASE}, lot); O["maps"][nm]["ways"] = {}
            for w, y in ways.items():
                m = (y["was"] == 3) & f; wide = (~np.isin(x["was"], (0, 2))) & f & by_a_believed(x, lot, 9); z_ = off(S, np.arange(len(lot.g)), y["fused"])[0]
                O["maps"][nm]["ways"][w] = r_ = [int(m.sum()), *(float(np.quantile(np.abs(v), .8)) if len(v) else np.nan for v in (z_[m], e[m], z_[wide], e[wide]))]
                say(f"     eased {w}: {r_[0]:,} sq ft judged, {r_[1] / IN:.1f} in on 80% (the lidar {r_[2] / IN:.1f}); over every square within 9 ft of a believed one {r_[3] / IN:.2f} (the lidar {r_[4] / IN:.2f}).")


EASE = ((0, 2, 6), (2, 0, 6), (2, 0, 5), (2, 0, 4), (2, 0, 3), (3, 0, 4))       # fuseGround's gap, hold and feather, tried; the first is that of before 2026-12-23


def by_a_believed(x, lot, ft):
    from scipy import ndimage as nd
    return (nd.distance_transform_edt((x["was"] != 2).reshape(lot.h, lot.w)) <= ft).ravel()


def easing(S, lot, x, say, nm=""):
    """HOW FAR FROM A BELIEVED SQUARE ITS CORRECTION IS STILL WORTH HAVING. fuseGround gives a square nobody's walk decided the lidar's ground plus
    the correction (walk less lidar) of the nearest believed square, let go over a few squares (walk-ground.js EASE). Here each such square the twin
    can judge gets 0, a quarter, half, three quarters and all of it, by how far off it is; the nearest square's own, and the mean of the believed
    squares within 2 of that one (one square's own error is not the ground's)."""
    from scipy import ndimage as nd
    W = ((x["was"] == 2) & np.isfinite(lot.g) & np.isfinite(x["ground"])).reshape(lot.h, lot.w); c = np.where(W, (x["ground"] - lot.g).reshape(W.shape), 0.)
    if W.sum() < 30:
        return None
    d, (r, q) = nd.distance_transform_edt(~W, return_indices=True); disc = np.hypot(*np.mgrid[-2:3, -2:3]) <= 2.3
    mean = nd.convolve(c, disc.astype(float), mode="constant") / np.maximum(1, nd.convolve(W.astype(float), disc.astype(float), mode="constant")); inside = nd.binary_closing(np.pad(W, 4), disc, iterations=1)[4:-4, 4:-4] & ~W
    d, one, many, inside = d.ravel(), c[r, q].ravel(), mean[r, q].ravel(), inside.ravel(); k0 = np.arange(len(lot.g)); e0, no = off(S, k0, lot.g); f = S.judge & np.isfinite(e0) & ~no & ~W.ravel(); out = {}
    p8 = lambda v: float(np.quantile(np.abs(v), .8)) / IN; T = (0, .25, .5, .75, 1); say(f"   HOW FAR A BELIEVED SQUARE'S CORRECTION CARRIES{nm}: off the twin on 80%, in, with none / a quarter / half / three quarters / all of it added to the lidar:")
    for what, m in (("in a gap among them", inside), *((f"{a:g}-{b:g} ft off" if a else f"next to one", ~inside & (d > a) & (d <= b)) for a, b in ((0, 1.5), (1.5, 2.5), (2.5, 4), (4, 6), (6, 9), (9, 14), (14, 25)))):
        k = k0[m & f]
        if len(k) < 60:
            continue
        r_ = [[p8(off(S, k, lot.g[k] + t * v[k])[0]) for t in T] for v in (one, many)]; out[what] = [len(k), *r_]
        say(f"     {what} ({len(k):,} sq ft): the nearest one's " + " / ".join(f"{v:.1f}" for v in r_[0]) + "; the mean of those round it " + " / ".join(f"{v:.1f}" for v in r_[1]) + ".")
    return out


def faults(Ws, ids, lot, S, TT, pooled, Q, O, k, on0, J0):
    """4. What the code's reader suspected: found or not, and what it costs"""
    say("4. THE FAULTS SUSPECTED IN THE CODE, each found or not:"); F = O["faults"] = {}; op = S.open[k]; R0 = pooled(Q, "walk")
    # the old pictures' lag
    for q, W in enumerate(Ws):
        if W["kind"] == "near looks" or not W["mend"]:
            continue
        ks = {x["name"] for p in TP.TL._parts(W["mend"], "keys", "json") for x in json.load(open(p)) if x.get("re") == 1 and "rdepth" not in (x.get("left") or [])}
        a, b = picture_walk(W["map"], W["raw"], W["map"], ks), picture_walk(W["map"], W["raw"], W["mend"], ks)
        if not a or not b:
            say(f"   (1) THE OLD PICTURES' LAG, walk {W['id']}: no picture both ways: CANNOT SAY."); continue
        r = {}
        for nm, (c, L_, *_x) in (("old", a), ("mended", b)):
            c["k"] = lot.square(c["e"], c["n"]); V = dict(W, c=c, L=L_); d, ok, _, _, x, z = cell_truth(V, lot, TT); both = np.intersect1d(a[1]["pic"], b[1]["pic"])
            ok &= np.isin(L_["pic"][c["look"]], both)
            if ok.sum() < 200:
                break
            lk, dm, xl, zl = by_look(c["look"], ok, d, x, z); st, zn = units(W["id"], L_["t"][lk], xl, zl); w = TC.even(st, zn)
            inl = d[ok] - np.bincount(c["look"][ok], d[ok])[c["look"][ok]] / np.bincount(c["look"][ok])[c["look"][ok]]
            r[nm] = (float(TC.quantile(np.abs(dm - TC.middle(dm, w)), w, .8)), float(np.quantile(np.abs(inl), .8)), len(lk))
        if len(r) < 2:
            say(f"   (1) THE OLD PICTURES' LAG, walk {W['id']}: under 200 cells of the same pictures on ground the twin may judge: CANNOT SAY."); continue
        if len(r) == 2:
            F[f"lag {W['id']}"] = r; gain = r["mended"][1] < .8 * r["old"][1]; P2, own2 = passes_of(dict(W, c=b[0], L=b[1])); P1, own1 = passes_of(dict(W, c=a[0], L=a[1])); x = {}
            for nm, (P_, own_) in (("old", (P1, own1)), ("mended", (P2, own2))):
                r_ = live({"x": [(P_, own_) if i == q else (V["P"], V["own"]) for i, V in enumerate(Ws)]}, lot)["x"]; kk = np.flatnonzero(np.isfinite(r_["ground"]))
                x[nm] = risk(Judge(S, kk, r_["ground"][kk], ids, np.zeros(len(kk), int), np.zeros(len(kk))), r_["trust"][kk] > 0)
            say(f"   (1) THE OLD PICTURES' LAG, walk {W['id']}, {r['old'][2]} pictures both ways: a picture's ground is off {r['old'][0] / IN:.1f} in on 80% as it was, {r['mended'][0] / IN:.1f} mended; a cell about its own picture {r['old'][1] / IN:.1f} and {r['mended'][1] / IN:.1f}: {'FOUND' if gain else 'not found'}. Today's rule with those pictures' planes mended believes {x['mended'][0]:,.0f} sq ft judged ({x['mended'][1]:.0%} over 2 in), as they were {x['old'][0]:,.0f} ({x['old'][1]:.0%}).")
    if not any(W["mend"] and W["kind"] != "near looks" for W in Ws):
        say("   (1) THE OLD PICTURES' LAG: " + ("no walk here takes its ground from its pictures." if all(W["kind"] == "near looks" for W in Ws) else "no mended pictures given (--mend): CANNOT SAY."))
    h = O["holds"]; best = O["rule"]["hold"]; nm = "today" if best == "walk" else held_as(best)
    r0, r1, r2 = O["rules"]["today"], O["rules"][nm], O["rules"]["passes under 60 s apart counted once" if best == "walk" else nm + ", 60 s one visit"]
    right = lambda r: r["sqft"] * (1 - r["over2"]); F["hold"] = dict(best=best, walk80=h["walk"]["q"][1], best80=h[best]["q"][1], right=[right(r0), right(r1), right(r2)])
    more = max(right(r1), right(r2)) > 1.1 * right(r0); F["hold"]["sure"] = O.get("hold gain", [0, 0])[1] > 0; F["hold"]["found"] = bool(h[best]["q"][1] < .85 * h["walk"]["q"][1] and more and F["hold"]["sure"])
    say(f"   (2) THE HEIGHT HELD ONCE FOR THE WHOLE WALK: a pass is off {h['walk']['q'][1] / IN:.1f} in on 80%, held the way that did best ('{best}') {h[best]['q'][1] / IN:.1f}, were every pass's height known {h['twin']['q'][1] / IN:.1f}: {'FOUND' if F['hold']['found'] else 'held better, but ' + ('no more ground comes of it' if F['hold']['sure'] else 'not surely') if h[best]['q'][1] < .85 * h['walk']['q'][1] else 'not found (nothing tried here holds it better by 15%)'}. Rightly believed ground {right(r0):,.0f} sq ft as it is, {right(r1):,.0f} held that way ({right(r2):,.0f} if passes of a walk within a minute count once), {right(O['rules']['EVERY PASS SET BY THE TWIN']):,.0f} at the very best.")
    # passes split by the clock
    rows = pairs_apart(R0, S, O); d = {r[0]: r for r in rows}; V = visits(R0, 20); B = Heaps(V); few = np.isin(k, B.k[B.n < 2]) & on0; n1, a1, _ = risk(J0, few)
    _, a2, _ = risk(J0, on0 & ~few); F["split"] = dict(sqft=n1, over2=a1, rest=a2, all=int((few & op).sum()))
    say("   (3) TWO PASSES THAT AGREE WITHIN 2 IN, how often are both over 2 in off, by how far apart they came: " + "; ".join(f"{r[0]} {r[3]:.0%} (they agree {r[2]:.0%} of the time)" for r in rows) + f". So believed on ONE visit cut in two by the clock (all passes within 20 s): {F['split']['all']:,} sq ft, {f'{a1:.0%} of it over 2 in against {a2:.0%} of the rest' if n1 >= 30 else 'too few judged to say how good'}.")
    # decks
    F["deck"] = deck_n = int((on0 & J0.deck).sum()); F["deck stood"] = deck_m = int(np.isfinite(S.deck_half[k]).sum()); o = J0.d; ring = [(a, b, on0 & J0.ok & ~J0.deck & (S.deck_ft[k] > a) & (S.deck_ft[k] <= b)) for a, b in ((0, 3), (3, 10), (10, 1e9))]
    F["deck ring"] = [(int(m.sum()), float(np.median(o[m])) if m.sum() >= 20 else None) for _, _, m in ring]
    say(f"   (4) DECKS: {'the twin has none here' if not len(TT.deck_xz) else f'only {deck_m} sq ft of deck stood on outside the lock box that the twin may judge: CANNOT SAY' if deck_m < 20 else f'{deck_n:,} of the {deck_m:,} sq ft of deck the walks stood on (that the twin may judge) are believed as ground at the height of the boards: ' + ('FOUND' if deck_n >= max(10, .1 * deck_m) else 'not found')}" + ("" if not len(TT.deck_xz) else "; the believed lawn " + ", ".join(f"{'within ' + str(b) if a == 0 else str(a) + ' to ' + str(b) if b < 1e8 else 'past ' + str(a)} ft of one {('stands %+.1f in off in the middle (%s sq ft)' % (v[1] / IN, format(v[0], ','))) if v[1] is not None else 'too little to say'}" for (a, b, _), v in zip(ring, F['deck ring']))) + ".")
    # plants and chairs under the plane's 2.5 spreads: more of a look stands over its own ground than under it
    hi, lo, n = 0, 0, 0
    for W in Ws:
        if W["kind"] == "near looks":
            c = W["c"]; d_, ok, _, _, _, _ = cell_truth(W, lot, TT); ok &= np.isin(c["k"], np.flatnonzero(~S.beside)); m = gmedian(d_[ok], c["look"][ok], len(W["L"]["t"]))[c["look"][ok]]
            v = d_[ok] - m; hi, lo, n = hi + (v > GOOD).sum(), lo + (v < -GOOD).sum(), n + len(v)
    if n > 500:
        F["plants"] = [float(hi / n), float(lo / n)]; e_ = J0.d; m = on0 & J0.ok & ~J0.deck
        F["high"] = [float((e_[m] > GOOD).mean()) if m.any() else np.nan, float((e_[m] < -GOOD).mean()) if m.any() else np.nan]
        say(f"   (5) PLANTS AND CHAIRS KEPT AS GROUND: of the near looks' squares {hi / n:.1%} stand 2 in or more over their own look's ground and {lo / n:.1%} as far under it, so about {max(0, hi - lo) / n:.1%} is something standing on it: {'FOUND' if hi - lo > .005 * n and hi > 2 * lo else 'not found'}. Of what is believed {F['high'][0]:.0%} is over 2 in too high, {F['high'][1]:.0%} too low.")
    # the plane's heights at steps
    P = [W["P"] for W in Ws if W["kind"] == "near looks"]
    if P:
        a = {n: np.concatenate([p[n] for p in P]) for n in ("k", "plane", "own", "z", "s")}; wq = np.concatenate([np.full(len(p["k"]), i) for i, p in enumerate(P)])
        key = wq * 10 ** 6 + a["s"]; f = S.judge[a["k"]]; c = np.unique(key[f], return_inverse=True)[1].ravel(); r = {}
        for nm in ("own", "plane"):
            v = (a[nm][f] - S.u[a["k"]][f]); v = v - gmedian(v, c, c.max() + 1)[c]; v = off(S, a["k"][f], v + S.u[a["k"]][f])[0]; b = S.beside[a["k"]][f]
            r[nm] = [float(np.quantile(np.abs(v[m]), .8)) if m.sum() >= 30 else np.nan for m in (b, ~b)]
        F["steps"] = r
        say(f"   (6) A SQUARE'S OWN HEIGHT OR ITS LOOK'S PLANE (about the pass's own middle, 80%): at or beside a step {r['own'][0] / IN:.1f} in by its own, {r['plane'][0] / IN:.1f} by the plane; elsewhere {r['own'][1] / IN:.1f} and {r['plane'][1] / IN:.1f}.")
    z = [(i, v["up_size"], v["up_lo"], v["up_hi"]) for i, v in O["walks"].items() if "up_size" in v]; F["up"] = z
    say("   (7) HEIGHTS STRETCHED BY THE SIZE ACROSS THE GROUND: " + ("; ".join(f"walk {i}'s climbs want {a:.3f} times what they were given ({b:.3f} to {c:.3f}): {'FOUND' if b > 1.005 or c < .995 else 'not found'}" for i, a, b, c in z) if z else "no walk with its photos' path and enough rise and fall: CANNOT SAY") + ". (8) The vertical shift placeOnShape solves a stretch is not kept by any file: CANNOT SAY here.")


def alone(ids, S, O, L, J_):
    """6. What a map of one walk gets"""
    say("6. ONE WALK ALONE, as a new user has (sq ft the twin can judge that are believed, over 2 in / over 6 in):"); O["alone"] = {}
    for q, wid in enumerate(ids):
        x = L[f"alone {q}"]; k = np.flatnonzero(np.isfinite(x["ground"])); jd = lambda k, h: Judge(S, k, h, [wid], np.zeros(len(k), int), np.zeros(len(k)))
        r = risk(jd(k, x["ground"][k]), x["trust"][k] > 0); st = float(S.judge[k].sum()); s = None
        if hasattr(J_, "fits"):
            got = []
            for F, fits in J_.fits.items():
                T = J_.tabs(J_.fav[F]).get(("alone", q))
                if T is not None:
                    p, least = apply(T, fits, S, J_.feats, one=q); f = np.flatnonzero(np.isfinite(p)); jj = f[best_of({"k": T["k"][f]}, p[f])] if len(f) else f
                    got.append((T["k"][jj], T["h"][jj], p[jj], least[jj]))
            if got:
                kk, h, p, least = (np.concatenate([g[i] for g in got]) for i in range(4)); s = risk(jd(kk, h), p >= least)
        O["alone"][wid] = dict(stood=st, today=r, score=s)
        say(f"   walk {wid}: stood on {st:,.0f}; today's rule {r[0]:,.0f} ({r[1]:.0%} / {r[2]:.1%})" + (f"; the score {s[0]:,.0f} ({s[1]:.0%} / {s[2]:.1%})" if s else "") + ".")


CAUSE = {"no_wander": "MOSTLY THE PHONE'S OWN HEIGHT (a better hold is its cure)", "no_depth": "MOSTLY THE DEPTH (its own error, or a depth picture of another moment: tune_depth.py's to tell apart; no hold cures it)", "no_place": "MOSTLY THE PLACE it was put at (the placing of a stretch, scan/lib/refkeep.js, not the ground's rule)", "little": "TOO LITTLE TO ASK WHY", "no one thing": "NO ONE OF THEM ALONE"}


def cause_of(vs):
    """What a look's error is made of, over some walks: the middle of each walk's 80% as it is and with each part taken away -> the cause, those middles (in)"""
    a = {x: float(np.median([v[x] for v in vs])) / IN for x in ("all80", "no_wander", "no_depth", "no_place")}; big = min(("no_wander", "no_depth", "no_place"), key=lambda x: a[x])
    return "little" if a["all80"] < np.hypot(1, np.median([v["twin80"] for v in vs]) / IN) else big if a[big] < .8 * a["all80"] else "no one thing", a


def in_short(O, lockbox):
    say("IN SHORT"); t, n, g = O["today"], O["new"], O["gain"]; f = lambda r: f"{r['sqft']:,.0f} sq ft judged, {r['over2']:.0%} over 2 in, {r['over6']:.1%} over 6 in" + (f" (without the twin's own error {about(r['bare'])})" if np.isfinite(r["bare"]).all() else "")
    say(f"  - TODAY'S RULE: {f(t)}. THE SCORE: {f(n) if n['sqft'] >= 1 else 'believes nothing the twin can judge'}. THE LIDAR on all that was stood on: {O['lidar']['over2']:.0%} and {O['lidar']['over6']:.1%}.")
    one = len(O["order"]) < 2; much = n["at"] >= .05 * O["judged"]; ok = g["lo"][1] > 0 and not g["thin"] and not one and much; O["passes_mark"] = bool(ok)
    G = [("its own mark, set elsewhere, kept 10% and 1%", n["sqft"] > 0 and n["over2"] <= MAY2 and n["over6"] <= MAY6), ("no more over 6 in than today", n["over6"] <= t["over6"] + .002), ("ahead with any one walk left out", min(g["less a walk"]) > 0), ("ahead with the set-aside things out", g["set aside"] > 0)]
    O["guards"] = {a: bool(b) for a, b in G}; O["may_go"] = bool(ok and all(b for _, b in G))
    say(f"  - THE PLAN'S MARK (15% more sq ft at 10% over 2 in and 1% over 6 in, 95% sure, on places and walks not fitted on): {'MET' if ok else 'CANNOT SAY: one walk alone cannot be held out of its own fit' if one else 'CANNOT SAY: too few places or stretches' if g['thin'] else 'not met' if much else 'not met (under a twentieth of the ground that can be judged)'} ({n['at']:,.0f} against {n['at_today']:,.0f}; the score less 1.15 times today's lies {g['lo'][1]:+,.0f} to {g['hi'][1]:+,.0f}). THE PLAN'S OTHER GUARDS: "
        + "; ".join(f"{a}: {'yes' if b else 'NO'}" for a, b in G) + ". (The first lot's walks are asked elsewhere.)")
    w = O["were it the twin"] or {"plane": [1.], "bend": [1.]}; best = "bend" if w["bend"][0] < .8 * w["plane"][0] and w["plane"][0] >= .67 * t["over2"] else "plane"
    if w[best][0] < .67 * t["over2"] and t["over2"] - w[best][0] > .05 and t["sqft"] >= 100:
        O["caution"] = True; say(f"  - CAUTION: laid on the lidar with a {'lean' if best == 'plane' else 'slow bend'}, the twin would call {w[best][0]:.0%} of today's believed ground over 2 in off and not {t['over2']:.0%}. So much of what is read as the walks' error is the twin and the lidar parting broadly" + (f", and by the walks' own say {O['odd']} {'are' if O['odd'] == 'the walks' else 'is'} the odd one out" if O.get("odd") else ", and which of the two is right is not known") + (". Run it again with --level before a mark is set by it." if best == "plane" else ". No lean cures it: no mark is to be set by these numbers."))
    if lockbox:
        return
    why = [(i, v) for i, v in O["walks"].items() if "all80" in v]; O["causes"] = {}
    for kind in sorted({v["kind"] for _, v in why}):
        vs = [v for _, v in why if v["kind"] == kind]; c, a = cause_of(vs); O["causes"][kind] = c; each = {cause_of([v])[0] for v in vs}
        say(f"  - WHY A LOOK IS OFF, walks by {kind} ({len(vs)} with their photos' path{'; THIN' if all(v['thin'] for v in vs) else ''}): {a['all80']:.1f} in on 80%; {a['no_wander']:.1f} without the phone's own height, {a['no_depth']:.1f} without the depth's error, {a['no_place']:.1f} without the place: {CAUSE[c]}{'' if len(each) < 2 else '; the walks one by one do not all say so'}."
            + (f" (The twin's own lean on the map, {O['walks_lean']:.2f} deg, is taken out of this.)" if O.get("whose_lean") == "the twin" else "") + (" But broadly THE TWIN is the odd one out of the three witnesses: some of this is its own." if O.get("odd") == "the twin" and O.get("whose_lean") != "the twin" and c != "little" else "") + (" Their heights are not of the ground's size: see 4 (7)." if 2 * sum(v.get("up_lo", 0) > 1.005 or v.get("up_hi", 9) < .995 for v in vs) >= len(vs) else ""))
    if not why:
        say("  - WHY A LOOK IS OFF: CANNOT SAY without --placed and --raw.")
    h = O["faults"]["hold"]
    say("  - IN public/lib/walk-ground.js poolPasses, WHAT WOULD CHANGE FIRST: " + (f"not the hold: no way tried holds a pass better than today's ({h['walk80'] / IN:.1f} in on 80%)." if h["best"] == "walk" else f"not the hold: '{h['best']}' puts a pass {h['best80'] / IN:.1f} in off on 80% and not {h['walk80'] / IN:.1f}, but {'that is not sure' if not h['sure'] else 'no more ground comes of it'}." if not h["found"] else f"the hold ({h['walk80'] / IN:.1f} in on 80% a pass as it is, {h['best80'] / IN:.1f} by '{h['best']}'); rightly believed ground {h['right'][0]:,.0f} sq ft, {h['right'][1]:,.0f} with that alone."))
    q = O["rules"]["today"]; say(f"  - OF THE {len(O['rules']) - 2} SINGLE CHANGES TO TODAY'S RULE TRIED, the most ground rightly believed at no more risk than today's ({q['sqft'] * (1 - q['over2']):,.0f} sq ft rightly, {q['over2']:.0%} and {q['over6']:.1%} wrong): " + ("; ".join(f"{a['name']}: {a['right']:,.0f}, {a['over2']:.0%} and {a['over6']:.1%} (rightly {a['more'][0]:+,.0f}, {a['more'][1]:+,.0f} to {a['more'][2]:+,.0f}; wrongly {a['wrong'][0]:+,.0f}, {a['wrong'][1]:+,.0f} to {a['wrong'][2]:+,.0f}{'; THIN' if a['thin'] else ''})" for a in O["singles"]) or "none") + ". (Picked from many, so EXPLORATORY.)")
    r = O["rule"]; no = not np.isfinite(r["least"]) or n["sqft"] < 1
    say(f"  - THE SCORE AS IT WOULD BE WRITTEN{'' if O['may_go'] else ' (NOT TO BE WRITTEN YET: the mark and its guards are not all met)'}, fitted on every open place; hold '{r['hold']}', passes of a walk under {r['gap']} s apart one visit; {'NO CHANCE IT GIVES IS HIGH ENOUGH: believe nothing' if no else 'a height is believed at a chance of %.2f or more' % r['least']}: chance = 1 / (1 + exp(-({r['b0']:+.3f}" + "".join(f" {b:+.3f} {f_}" for f_, b in zip(r["feats"], r["b"])) + "))).")
    if r["feats"]:
        say("    where " + "; ".join(f"{a} = {b}" for a, b in FEATS if a in r["feats"]) + ".")
    say(f"  ({time.time() - T0:.0f} s)")


# ---------------------------------------------------------------- a made-up yard

def _yard(d, seed=0, lot=(17., 14.), walks=3, mins=4.5, wander=.3, lift=4., deck=True, plants=True, bias=.6, tau=3., murk=0., cell=.4, up=1., tilt=0., put_off=2.4, pictures=0, lag=4.8):
    """A yard whose ground is known (a lawn on a slope, a bank, a terrace's 8 in step, a deck), its lidar, its clean twin, and walks over
    it as the phone and twin-onref.mjs write them. WHAT IS PLANTED: wander, inches a root second the phone's height wanders; lift,
    inches the second half of the second walk reads high; bias and tau, a look's depth, inches and how many seconds one error lasts;
    murk, inches the ground is off on each pass by another smooth swell of some 8 ft every time (nothing to know it by); cell, a
    quarter-metre square's own inches; up, the heights' size over the ground's; tilt, how far the walks lean on the map, rise over
    run; put_off, inches a walk is put off its place, each way; pictures, one more walk by so many pictures, their grids `lag`
    degrees out (and the same mended)."""
    from scipy.ndimage import gaussian_filter, uniform_filter
    from scipy.signal import lfilter
    from tune_onmap import laid, matrix
    import tune_clean as TW
    keep = lambda j, f: open(f, "w").write(json.dumps(j))
    rng = np.random.default_rng(seed); X, Z = lot; os.makedirs(d, exist_ok=True); M = matrix(.6, (3., -5.), 100., (.8 * tilt, -.6 * tilt), np.zeros(3)); inv = np.linalg.inv(M)

    def soil(x, z):
        return .04 * x + .22 * np.sin(x / 5) * np.cos(z / 6) + .9 * np.clip((z - 5) / 3, 0, 1) + .2 * ((x < -9) & (z < -1))
    on_deck = lambda x, z: deck * ((x > 2) & (x < 6.5) & (z > -7) & (z < -3)); bump = gaussian_filter(rng.normal(size=(200, 200)), 1.2); bump = bump > np.quantile(bump, .86)
    top = lambda x, z: np.where(on_deck(x, z), soil(4., -5.) + .6, soil(x, z)) + (.15 * bump[np.clip((x * 4 + 90).astype(int), 0, 199), np.clip((z * 4 + 90).astype(int), 0, 199)] * (x > 7) if plants else 0)
    # the clean twin: every square foot of ground, a deck instead of the ground where one stands
    ix, iz = (a.ravel() for a in np.meshgrid(np.arange(-int(X / CELL), int(X / CELL)), np.arange(-int(Z / CELL), int(Z / CELL)))); x, z = (ix + .5) * CELL, (iz + .5) * CELL
    dk = on_deck(x, z).astype(bool); h = .02; sub = np.stack([soil(x + a, z + b) for a in (-.12, .12) for b in (-.12, .12)]); step = np.ptp(sub, 0) > 3 * IN
    y = np.where(dk, soil(4., -5.) + .6, soil(x, z)); g = dict(ix=ix, iz=iz, y=y + rng.normal(0, .25 * IN, len(x)), gx=np.where(step, np.nan, (soil(x + h, z) - soil(x - h, z)) / 2 / h), gz=np.where(step, np.nan, (soil(x, z + h) - soil(x, z - h)) / 2 / h), lo=sub.min(0), hi=sub.max(0), rough=np.where(step, .1, .01), step=step,
        kind=np.where(dk, DECK, GROUND).astype("u1"), sure=~dk & ~step, flags=np.zeros(len(x), "u1"), snow=np.full(len(x), -.5 * IN), weak=np.zeros(len(x), bool), p1=np.full(len(x), 2), p2=np.full(len(x), 2), passes=np.full(len(x), 4), e_rand=np.full(len(x), .3 * IN), e_shared=np.full(len(x), .4 * IN), prov=np.full(len(x), 3), comp=dk.astype(int))
    may = rng.uniform(size=len(x)) > .4; g["zone"], g["fold"] = TW.fold_of(x, z)
    g["judges"] = (np.where(may & ~dk, TW.BIT["ground_height"], 0) | np.where(may & ~dk & ~step, TW.BIT["ground_rule"], 0) | np.where(may & dk, TW.BIT["deck_height"], 0)).astype(np.uint32)
    TW.write_clean(f"{d}/clean.npz", dict(g=g), dict(v=1))
    keep(dict(v=1, M=M.ravel().tolist(), ok=True, sd=dict(shift_m=.05, turn_deg=.1, height_m=.01, tilt_deg=.05)), f"{d}/twin-map.json")
    # the lidar: a metre's mean of the ground (never of the deck), an inch and a half out from place to place
    c = laid(M, np.array([[a, 0, b] for a in (-X, X) for b in (-Z, Z)])); i0, j0 = (np.floor(c[:, :2].min(0) / CELL) - 3).astype(int)
    w, hh = (np.ceil(c[:, :2].max(0) / CELL) + 3).astype(int) - [i0, j0]; C_, R_ = np.meshgrid(np.arange(w), np.arange(hh))
    P = np.stack([(C_ + i0 + .5) * CELL, (R_ + j0 + .5) * CELL, np.full(C_.shape, 100.), np.ones(C_.shape)], -1) @ inv[:3].T
    U = laid(M, np.stack([P[..., 0], soil(P[..., 0], P[..., 2]), P[..., 2]], -1).reshape(-1, 3))[:, 2].reshape(hh, w); n = gaussian_filter(rng.normal(size=U.shape), 3.)
    U = uniform_filter(U, 3, mode="nearest") + n / n.std() * 1.5 * IN
    keep(dict(cellM=CELL, i0=int(i0), j0=int(j0), w=int(w), h=int(hh), groundBaseM=90., ground=base64.b64encode(zlib.compress(np.round((U - 90) * 100).astype("<i2").tobytes())).decode()), f"{d}/lidar.json")
    out = dict(walks=[], raw=[], placed=[], mend=[])
    for q in range(walks + (pictures > 0)):
        wid, pic = f"{1796000000000 + q}", q == walks; dt = .05; n = int(mins * 60 / dt); T = 4 + np.arange(n) * dt
        ou = lambda tau, sd: lfilter([1], [1, -np.exp(-dt / tau)], sd * np.sqrt(1 - np.exp(-2 * dt / tau)) * rng.normal(size=n)); a, p, tw = rng.uniform(0, 6), np.zeros(2), ou(3., 30.)
        H, XZ = np.zeros(n), np.zeros((n, 2))
        for i in range(n):
            a += np.radians(tw[i]) * dt
            if (np.abs(p) > [X - 4, Z - 4]).any():
                a += dt * 1.6 * np.sin(np.arctan2(p[0], p[1]) - a)
            p = p + .95 * dt * np.array([-np.sin(a), -np.cos(a)]); H[i], XZ[i] = a, p
        C = np.stack([XZ[:, 0], soil(*XZ.T) + 1.5 + ou(6., .05), XZ[:, 1]], 1); size, psi = 1.02, rng.uniform(0, 6); Rm = TP.ry(np.array([psi]))[0]
        W = np.cumsum(rng.normal(0, wander * IN * np.sqrt(dt), n)) + (lift * IN * (T > T[n // 2]) if q == 1 else 0); cs = (C - C[0]) @ Rm / size; cs[:, 1] = (cs[:, 1] + W / size) / up
        raw, mp = f"{d}/raw-{wid}", f"{d}/m1-{wid}"; os.makedirs(raw); os.makedirs(mp); odo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cs[:, [0, 2]], axis=0), axis=1))]
        i5 = np.arange(0, n, 4)
        # onto the map: one turn, size and shift of the whole walk (its middle a few inches wrong), heights stretched by the size
        E = laid(M, C); u, v = cs[:, 0], -cs[:, 2]; Y = np.r_[E[:, 0], E[:, 1]]; A = np.r_[np.c_[u, -v, np.ones(n), np.zeros(n)], np.c_[v, u, np.zeros(n), np.ones(n)]]
        s = np.linalg.lstsq(A, Y, rcond=None)[0]; th = [float(np.arctan2(s[1], s[0])), float(s[2] + rng.normal(0, put_off * IN)), float(s[3] + rng.normal(0, put_off * IN)), float(np.hypot(s[0], s[1]))]
        put1 = lambda P: put(np.tile(th, (len(P), 1)), P)
        def track(folder, P):
            np.c_[T[i5], odo[i5], P, np.tile([0, 0, 0, 1, 0], (len(i5), 1))].astype("<f4").tofile(f"{folder}/track-0000.bin")
        track(raw, np.round(cs[i5], 3)); m = put1(cs[i5]); track(mp, np.stack([m[:, 0], m[:, 2], -m[:, 1]], 1))
        keep(dict(v=1, reachM=30, windows=[dict(c=float(o), M=dict(theta=th[0], tx=th[1], ty=th[2], s=th[3])) for o in np.arange(0, odo[-1] + 20, 20)], fallback=None), f"{raw}/onref.json")
        keep(dict(ok=True, T=dict(theta=0, tx=0, ty=0, s=1), castScale=th[3]), f"{mp}/fit.json")
        b = ou(tau, bias * IN); fog = np.stack([gaussian_filter(rng.normal(size=(128, 128)), 3.5, mode="wrap") for _ in range(int(mins * 6) + 9)]) if murk else None
        fog = fog / fog.std() * murk * IN if murk else None; near = np.where((T[i5] % 40) < 30, 1., 8.)
        np.savez(f"{d}/walk-{wid}-a.npz", t=T[i5], C=C[i5] + rng.normal(0, .3 * IN, (len(i5), 3)), R=np.tile(Rm, (len(i5), 1, 1)), cs=cs[i5], size=size, sd_m=np.full(len(i5), .4 * IN), sd_deg=np.full(len(i5), .1), near_s=near, broken=np.zeros(len(i5), bool), doubt=np.zeros(len(i5), bool), sd_axis=np.full((len(i5), 3), .3 * IN))
        out["walks"].append(mp); out["raw"].append(raw); out["placed"].append(f"{d}/walk-{wid}-a.npz")
        into = lambda i, P: C[i] + size * (P * [1, up, 1] - cs[i] * [1, up, 1]) @ Rm.T                       # a session place at that moment, in the twin (its height by the phone's true one)
        if not pic:
            L, Lm = [], []
            for i in range(20, n, 9):
                c0 = np.floor(cs[i, [0, 2]] / .25).astype(int); sq = np.stack(np.meshgrid(np.arange(-10, 11), np.arange(-10, 11)), -1).reshape(-1, 2) + c0
                P = np.stack([(sq[:, 0] + .5) * .25, np.zeros(len(sq)), (sq[:, 1] + .5) * .25], 1); Q = into(i, P); v = Q[:, [0, 2]] - C[i, [0, 2]]; r = np.hypot(*v.T)
                f = (r < 2.5) & (r > .3) & (v @ [-np.sin(H[i]), -np.cos(H[i])] > .35 * r) & (np.abs(Q[:, 0]) < X) & (np.abs(Q[:, 2]) < Z)
                if f.sum() < 25:
                    continue
                y_ = top(Q[f, 0], Q[f, 2]) + b[i] + rng.normal(0, cell * IN, int(f.sum())) + (fog[int(T[i] // 10)][tuple((np.floor(Q[f][:, [0, 2]] / CELL).astype(int) % 128).T)] if murk else 0)
                ys = cs[i, 1] + (y_ - C[i, 1]) / size / up; P = P[f]; P[:, 1] = ys; ms = float(round((T[i] + 37.2) * 1000, 2)); px = rng.integers(3, 40, len(P))
                L.append([ms, *np.round(cs[i], 4).tolist(), np.c_[sq[f], np.round(ys * 1000), px].astype(int).ravel().tolist()]); m = put1(np.r_[P, cs[i][None]])
                mm = np.round(m * 1000).astype(int); Lm.append([ms, *np.round([m[-1, 0], m[-1, 2], -m[-1, 1]], 3).tolist(), np.c_[mm[:-1, 0], -mm[:-1, 1], mm[:-1, 2], px].ravel().tolist()])
            keep(dict(v=1, cellM=.25, looks=L), f"{raw}/near-0000.json"); keep(dict(v=1, moved=True, looks=Lm), f"{mp}/near-0000.json"); continue
        # a walk by its pictures: what the grid's rays met, along rays a few degrees off the picture's own, and mended
        TL, md = TP.TL, f"{d}/mend-{wid}"; os.makedirs(md); out["mend"].append(md); lens = np.array([1.54, .7, .5, .5]); Pm = TL.proj_of(lens); keys, km = [], []
        dr = TL.rays(TL.CELL_UV, lens); dr /= np.linalg.norm(dr, axis=1, keepdims=True); a_, s_ = th[0], th[3]
        m4 = np.array([[np.cos(a_) * s_, 0, np.sin(a_) * s_, th[1]], [0, s_, 0, 0], [-np.sin(a_) * s_, 0, np.cos(a_) * s_, -th[2]], [0, 0, 0, 1.]])
        for no, i in enumerate(np.linspace(30, n - 30, pictures).astype(int)):
            Rt = TP.ry(np.array([H[i]]))[0] @ TL.turn(np.array([-.7, 0, 0])); nm = f"key-{no:04d}.jpg"; V = np.eye(4); V[:3, :3] = (Rm.T @ Rt).T; V[:3, 3] = -V[:3, :3] @ cs[i]
            keys.append(dict(name=nm, t=float(T[i]), proj=Pm.T.ravel().tolist(), view=V.T.ravel().tolist())); km.append(dict(keys[-1], view=(V @ np.linalg.inv(m4)).T.ravel().tolist()))
            for folder, out_of in ((mp, lag), (md, 0.)):
                D = dr @ (Rt @ TL.turn(np.radians(out_of) * np.array([rng.choice([-1, 1]), .5, 0]))).T; t_ = np.full(len(D), 2.)
                for _ in range(25):
                    q_ = C[i] + D * t_[:, None]; t_ = np.clip(t_ + .6 * (q_[:, 1] - top(q_[:, 0], q_[:, 2])) / np.maximum(-D[:, 1], .15), .2, 9)
                ok = (D[:, 1] < -.25) & (t_ < 8); r_ = np.where(ok, t_ / size + b[i] / np.maximum(-D[:, 1], .3) + rng.normal(0, .01, len(D)), 0); st = f"{folder}/{nm[:-4]}"
                np.r_[72, 128, np.round(np.maximum(r_, 0) * 1000), np.where(ok, 255, 0)].astype("<u2").tofile(st + ".rdepth")
                np.r_[[72, 0, 128, 0], np.full(len(D), 6), np.full(len(D), 255)].astype("u1").tofile(st + ".sem")
        keep(keys, f"{raw}/keys-0000.json"); keep(km, f"{mp}/keys-0000.json"); keep([dict(k, re=1) for k in keys], f"{md}/keys-0000.json")
    return out


def _by_surfaces(dirs, lot, out):
    """ground-passes.json as surfaces.py itself makes it from these folders (its own readers, its own terrain_of)"""
    import surfaces as SF
    from scipy.spatial import cKDTree
    L = []
    for d in dirs:
        near, moved = near_of(d); w = dict(looks=None, fit=None)
        if near:
            c = CS.near_cells(near, moved=moved); w["looks"] = (c["x"], -c["z"], c["y"], c["stretch"])
        else:
            SF.cast_pictures(d, 0., cKDTree(np.zeros((1, 2))), np.zeros(1), json.load(open(f"{d}/fit.json"))["castScale"], 12.); f = SF.FIT_CELLS
            x, z, y = (np.concatenate([a[i] for a in f]).astype(float) for i in range(3)); w["fit"] = (x, -z, y, None, None, None, np.concatenate([np.full(len(a[0]), a[5]) for a in f]))
        L.append(w)
    po = {}; SF.terrain_of(L, lot.i0, lot.j0, lot.w, lot.h, mode="looks", out=po); e = lambda a, t: base64.b64encode(zlib.compress(np.ascontiguousarray(a, t).tobytes())).decode()
    json.dump(dict(v=1, cellM=CELL, i0=lot.i0, j0=lot.j0, w=lot.w, h=lot.h, walks=[dict(k=e(u, "<i4"), z=e(m, "<f4"), sk=e(po["stretch"][q][0], "<i4"), sz=e(po["stretch"][q][1], "<f4")) for q, (u, m) in sorted(po["per"].items())]), open(out, "w"))


def selftest():
    t0 = time.time(); right = lambda r: r["sqft"] * (1 - r["over2"])
    with tempfile.TemporaryDirectory() as d:
        def go(nm, more=None, **kw):
            Y = _yard(f"{d}/{nm}", **kw); Y = {**Y, **(more(Y) if more else {})}; print(f"---- {nm}")
            return run(f"{d}/{nm}/clean.npz", f"{d}/{nm}/twin-map.json", f"{d}/{nm}/lidar.json", f"{d}/{nm}/out.json", **Y), Y
        # 1. EVERYTHING PLANTED: the phone's height wanders and one walk's second half reads 4 in high; a deck walked over; plants;
        # one more walk by its pictures, their grids 4.8 deg out. And the passes held against surfaces.py's own
        def kept(Y):
            L = Lot(f"{d}/all/lidar.json"); _by_surfaces(Y["walks"], L, f"{d}/all/passes.json"); q = Truth(Clean(f"{d}/all/clean.npz"), np.reshape(json.load(open(f"{d}/all/twin-map.json"))["M"], (4, 4))).squares(L)
            json.dump(dict(i0=L.i0, j0=L.j0, w=L.w, h=L.h, kinds=base64.b64encode(zlib.compress(np.where(np.isfinite(q.deck_u), 5, 1).astype("u1").tobytes())).decode()), open(f"{d}/all/map.json", "w")); return dict(passes=f"{d}/all/passes.json", kinds=f"{d}/all/map.json")
        A, YA = go("all", kept, pictures=70, tilt=.004); W = [v for v in A["walks"].values() if v["kind"] == "near looks"]; F = A["faults"]
        assert min(A["same"]) > .995, "the passes built here are not surfaces.py's"
        assert A["port_off"] == 0, "the rule told again here is not walk-ground.js's"
        assert A["causes"]["near looks"] == "no_wander" and A["causes"]["its pictures' planes"] == "no_depth" and all(v["no_wander"] < .6 * v["all80"] and v["wander80"] > 1.5 * v["depth80"] for v in W), "the phone's height was not named as the cause"
        assert all(v["hold"]["None"] > 1.5 * v["hold"]["30"] for v in W), "its wander was not seen to be slow"
        assert F["hold"]["found"] and F["hold"]["best"] != "walk" and F["hold"]["best80"] < .7 * F["hold"]["walk80"] and F["hold"]["right"][1] > 1.2 * F["hold"]["right"][0], "the hold once a walk was not found out"
        lag = next(v for k, v in F.items() if k.startswith("lag")); assert lag["mended"][1] < .6 * lag["old"][1], "the old pictures' lag was not found"
        assert F["deck"] >= 30 and F["deck ring"][0][1] < -2 * IN and abs(F["deck ring"][2][1]) < IN, "the deck was not found"
        r = A["rules"]["the same, and such squares left out of the hold too"]; assert r["over6"] < .5 * A["today"]["over6"] and right(r) > right(A["today"]), "the squares' names did not help"
        assert F["plants"][0] > 2 * F["plants"][1], "the plants were not found"
        assert A["new"]["over2"] <= .12 and right(A["new"]) > 1.3 * right(A["today"]) and A["gain"]["lo"][0] > 0, "the score does no better than today's rule"
        b = [v for v in A["calibration"]["bins"] if v[0] > .75]; assert b and all(abs(x - y) < .12 for x, y, _ in b), "its chances are not to be believed"
        assert all(v["score"][1] < .2 for v in A["alone"].values()) and A["alone"][YA["walks"][3][-13:]]["score"][0] == 0, "a walk of a kind never learnt was believed"
        # the lock box, by the frozen rule: other squares than before, and none of the same
        print("---- the lock box")
        B = run(f"{d}/all/clean.npz", f"{d}/all/twin-map.json", f"{d}/all/lidar.json", f"{d}/all/lock.json", lockbox=True, rule=f"{d}/all/out.json", **{k: YA[k] for k in ("walks", "raw", "placed", "kinds")})
        assert 0 < B["stood"] < .6 * A["stood"] and B["new"]["over2"] < .2 and B["rule"] == A["rule"]
        try:
            run(f"{d}/all/clean.npz", f"{d}/all/twin-map.json", f"{d}/all/lidar.json", f"{d}/all/lock.json", lockbox=True, walks=YA["walks"])
            raise AssertionError("the lock box opened without a frozen rule")
        except SystemExit:
            pass
        # a square with the foot and the top of a wall: right at either, not judged on a level the twin is unsure of
        S = type("S", (), dict(u=np.full(4, 1.), lo=np.zeros(4), hi=np.zeros(4), more=np.array([[1.5, np.nan]] * 2 + [[1.2, np.nan], [np.nan] * 2]), more_may=np.array([[True, False]] * 2 + [[False] * 2] * 2), judge=np.ones(4, bool), deck_half=np.full(4, np.inf), snow=np.zeros(4)))
        a = mark(S, np.arange(4), np.array([1.51, 1.25, 1.21, 1.21])); assert a[0].tolist() == [True, True, False, True] and a[2].tolist()[:2] == [False, True] and a[2][3] and abs(a[1][0] - .01) < 1e-9
        # --beside: a hole in the lidar's ground, 12 squares by 12 under two walks, one of them round it alone: counted, and what the rules leave out of it is just that
        L_ = type("L", (), dict(w=60, h=60, g=np.full(3600, 100.))); y_, x_ = np.divmod(np.arange(3600), 60); hole = (x_ >= 20) & (x_ < 32) & (y_ >= 20) & (y_ < 32); L_.g[hole] = np.nan; k_ = np.arange(3600); one_ = np.flatnonzero(x_ < 26); w_ = [dict(P=dict(k=q), own=(q, np.full(len(q), 99.))) for q in (k_, one_)]; o = no_lidar(w_, [0, 1], L_, type("S", (), dict(judge=x_ < 23)))
        assert o == dict(passes=3600 + len(one_), bare=144 + 72, unheld=0, squares=144, two=72, twin=36, squares_unheld=0, stood=3600) and len(SAID[-1]) < 890, o
        # the lock box is in nothing: its heights moved a yard, every open square's truth stays what it was, and the other way about
        G = Clean(f"{d}/all/clean.npz"); L_, M_ = Lot(f"{d}/all/lidar.json"), np.reshape(json.load(open(f"{d}/all/twin-map.json"))["M"], (4, 4)); y0 = G.T["g"]["y"].copy()
        for box in ("", "lock box"):
            G = Clean(f"{d}/all/clean.npz", box=box); a = Truth(G, M_, box).squares(L_); G.T["g"]["y"] = y0 + ((G.T["g"]["fold"] == TC.LOCK_BOX) == (box == "")); b = Truth(G, M_, box).squares(L_); j_ = a.judge | np.isfinite(a.deck_half)
            assert j_.sum() > 500 and (a.judge == b.judge).all() and np.array_equal(a.u[a.judge], b.u[a.judge]) and (a.beside[a.judge] == b.beside[a.judge]).all() and np.array_equal(a.deck_half, b.deck_half), "the lock box leaks"
        # what the twin's own error adds to a share is told from the walks' (7% over the mark, read as 14% through an error of 0.8 in)
        r = np.random.default_rng(1); e_ = np.full(60000, .8 * IN); x = r.normal(0, 1.1 * IN, 60000); y = x + r.normal(0, .8 * IN, 60000); assert np.mean(np.abs(y) > GOOD) > .13 and abs(bare(y, np.zeros(60000, bool), e_, np.ones(60000), GOOD) - np.mean(np.abs(x) > GOOD)) < .025
        # a track record no stretch could place, beside a picture: surfaces.py's reader turned the walk inside out until 2026-12-23; read rightly now, and said
        m = YA["walks"][3]; f = f"{m}/track-0000.bin"; a = np.fromfile(f, "<f4").reshape(-1, 10); t = json.load(open(f"{m}/keys-0000.json"))[5]["t"]; was = picture_walk(m, None, m)
        a[np.abs(a[:, 0] - t) < .16, 2:5] = np.nan; a.tofile(f); now = picture_walk(m, None, m); assert not was[2] and now[2] and np.allclose(was[0]["h"], now[0]["h"])
        # 2. NOTHING PLANTED, and the walks put on the map from their raw parts by onref.json
        N, YN = go("nothing", lambda Y: dict(walks=[]), mins=3., seed=1, wander=0., lift=0., deck=False, plants=False, bias=.3); F = N["faults"]
        assert N["causes"]["near looks"] == "little" and all(v["wander80"] < .6 * IN for v in N["walks"].values()) and not F["hold"]["found"], "a wander was found where there is none"
        assert N["today"]["over2"] < .05 and F["deck"] == 0 and F["plants"][0] < .005 and not any(lo > 1.005 or hi < .995 for _, _, lo, hi in F["up"]), "a fault was found where there is none"
        assert N["whose_lean"] is None and "caution" not in N and N["odd"] is None and N["sure"] == 1., "the twin was blamed where it is right"
        # THE TWIN PUT ON THE MAP LEANING 0.4 deg: the fault is the twin's and not the walks', and --level takes it out
        j = json.load(open(f"{d}/nothing/twin-map.json")); g = Lot(f"{d}/nothing/lidar.json"); T = np.eye(4); T[2, :2] = .007, 0; T[2, 3] = -.007 * g.e.mean(); json.dump({**j, "M": (T @ np.reshape(j["M"], (4, 4))).ravel().tolist()}, open(f"{d}/lean.json", "w"))
        for lv in (False, True):
            print("---- the twin leaning" + (", --level" if lv else "")); E = run(f"{d}/nothing/clean.npz", f"{d}/lean.json", f"{d}/nothing/lidar.json", f"{d}/lean-out.json", level=lv, **{k: YN[k][:3 - lv] for k in ("walks", "raw", "placed")})
            if lv:
                assert E["today"]["over2"] < .05 and "caution" not in E, "the twin was not laid level"
            else:
                assert E["today"]["over2"] > .1 and E["whose_lean"] == "the twin" and E["odd"] == "the twin" and E["caution"] and E["causes"]["near looks"] == "little" and E["were it the twin"]["plane"][0] < .05, "the twin's own lean was not told from the walks' errors"
        # 3. THE DEPTH AT FAULT, and the heights 6% short of the ground's size
        D, _ = go("depth", mins=2.8, seed=2, wander=.03, lift=0., deck=False, plants=False, bias=4., tau=1.5, up=1.06); up = [v for v in D["faults"]["up"]]
        assert D["causes"]["near looks"] == "no_depth" and all(v["depth80"] > 1.5 * v["wander80"] for v in D["walks"].values() if "hold" in v), "the depth was not named as the cause"
        assert up and all(1.02 < a < 1.10 for _, a, _, _ in up) and any(lo > 1.005 for _, _, lo, _ in up), "the heights' size was not found"
        assert not [x for x in SAID if len(x) > 890] and not [x for x in SAID if re.search(r"\bnan\b|\binf\b", x)], "a line too long for the log, or one that says nan"
        # 4. NOTHING TO KNOW IT BY: every pass wrong by itself on every square. The score must believe next to nothing
        K, _ = go("murk", mins=2.6, seed=3, wander=0., lift=0., deck=False, plants=False, bias=.3, murk=7.)
        assert K["today"]["over2"] > .3 and K["new"]["sqft"] < .05 * K["judged"] and not K["passes_mark"], "a score was made of nothing"
    print(f"tune_ground: ok ({time.time() - t0:.0f} s)")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    p = argparse.ArgumentParser(); [p.add_argument(a) for a in ("clean", "twin_map", "lidar", "out")]
    [p.add_argument(f"--{a}", nargs="+", default=[]) for a in ("walks", "raw", "placed", "mend")]; p.add_argument("--passes"); p.add_argument("--map", dest="kinds")
    p.add_argument("--aside"); p.add_argument("--rule"); p.add_argument("--sure", type=float); p.add_argument("--level", action="store_true"); p.add_argument("--lockbox", action="store_true"); p.add_argument("--beside", action="store_true"); a = vars(p.parse_args())
    for f in [a[k] for k in ("clean", "twin_map", "lidar", "passes", "kinds", "aside", "rule") if a[k]] + a["walks"] + a["raw"] + a["placed"] + a["mend"]:
        if not os.path.exists(f):
            raise SystemExit(f"not there: {os.path.basename(os.path.normpath(f))}")
    run(**a)


if __name__ == "__main__":
    main()
