#!/usr/bin/env python3
"""
GROUND DOTS ASKED ALIKE FROM OVER AND FROM UNDER (core session, 2027-01-02; the rule, frozen before any run: docs/TWIN-TUNING.md 6.129). A study word of surfaces.py, OFF.

The 3D view draws a dot faint where the other looks refuse it (asked.py, 6.71). One OVER another look's ground is refused from every side; one UNDER it only from its own side. So the doubted ground dots lie mostly high, and what is left whole lies low. The word
ground-even has such a look speak against a ground dot under it from any side where its OWN GROUND stands at that very place, all round the dot and less than a foot over it (asked.py hides()). It sets how 3D dots are drawn and which one of a 3 in cube is kept:
no dot is dropped, no wall's or plant's dot is asked otherwise, no height, map or reference reads it, and neither the lidar nor the twin has a say.

  ground-even   the change                                          turned back by TUNE_OLD `groundeven`, as every study word
  even-why      a print: each walk left out says whether the dots newly doubted are really low. The map is the same

  python -I scan/tools/ground_even.py beside <A>=<mapcloud.bin> <B>=<mapcloud.bin> [--twin clean.npz twin-map.json]      A made without the word, B with it and all else the same: the bars of 6.129
  python -I scan/tools/ground_even.py --selftest                                                                         on drawn yards (ground_even_yard.py)
"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asked as ASK  # noqa: E402

TAG = "built things for the fused model"      # (tune-make.sh lets lines with these words through)
FT, IN, SQ, TILE = .3048, .0254, .3048, 12
OFF, TRUE, LOW = 4 * IN, 3 * IN, 6 * IN       # a dot this far off the floor of the walk left out is off it; one this near is true; how much lower than both its sides a low place lies, the two added
RATE, AGAIN, MORE, LOWS, AT80, AT_ENDS, COVER, WALK, OWN, COIN = (3 / 4, 4 / 3), .9, .05, .05, .13, .2, .99, .10, .8, .75      # the bars of 6.129 (4)
UNREAD = "1798409126535"                      # the walk kept unread: no file that holds it is read here
LEAST = 1000                                  # dots, or the bar is NOT TOLD


def is_ground(kind, used):
    """The dots that are asked so: those the map used as ground and that carry no other thing's name"""
    return (np.asarray(used) == 1) & ~np.isin(kind, ASK.NO_GROUND)


class Floor:
    """The middle height of the dots of each square foot, and how the floor falls there: along each way the smaller of its two sides' falls, none where they part"""
    def __init__(self, P, spell=None, least=5):
        k = np.floor(np.asarray(P)[:, :2] / SQ).astype(np.int64); key = self.key(k); o = np.lexsort((P[:, 2], key)); u, a, n = np.unique(key[o], return_index=True, return_counts=True); h = P[o, 2][a + n // 2]; ok = n >= least
        if spell is not None:      # (and by two spells of walking at least)
            s = np.asarray(spell)[o]; ok &= np.maximum.reduceat(s, a) != np.minimum.reduceat(s, a) if len(a) else ok
        self.set(u[ok], h[ok])

    @staticmethod
    def key(k): return (k[..., 0] + (1 << 30) << 32) + k[..., 1] + (1 << 30)  # noqa: E704

    @classmethod
    def of_grid(cls, Y, i0, j0):
        """Y (rows north, columns east) on the map's own square feet"""
        f = cls(np.zeros((0, 3))); r, c = np.nonzero(np.isfinite(Y)); k = cls.key(np.c_[c + i0, r + j0].astype(np.int64)); o = np.argsort(k); f.set(k[o], Y[r, c][o]); return f

    def set(self, k, h):
        self.k, self.h = k, h; fall = []
        for a, b in ((1, 0), (0, 1)):
            x, y = self.near(a, b) - h, h - self.near(-a, -b); fall.append(np.where(x * y > 0, np.where(np.abs(x) < np.abs(y), x, y), 0.))
        self.fall = np.stack(fall, 1) if len(k) else np.zeros((0, 2)); d = [self.near(a, b) + self.near(-a, -b) - 2 * h for a, b in ((2, 0), (0, 2), (2, 2), (2, -2))]; self.low = np.nanmax(np.nan_to_num(np.stack(d), nan=-9.), 0) >= LOW if len(k) else np.zeros(0, bool)

    def find(self, k):
        i = np.minimum(np.searchsorted(self.k, k), max(0, len(self.k) - 1)); return np.where(self.k[i] == k, i, -1) if len(self.k) else np.full(len(k), -1)

    def near(self, a, b):
        i = self.find(self.k + (a << 32) + b); return np.where(i >= 0, self.h[i], np.nan) if len(self.k) else self.h

    def at(self, P):
        """-> which square each point falls in (-1: no floor there), and the floor's height at it"""
        e = P[:, :2] / SQ; k = np.floor(e).astype(np.int64); i = self.find(self.key(k)); return i, np.where(i >= 0, self.h[i] + (self.fall[i] * (e - k - .5)).sum(1), np.nan) if len(self.k) else np.full(len(P), np.nan)


def tiles(P):
    k = np.floor(P[:, :2] / (TILE * FT)).astype(np.int64); return np.unique(Floor.key(k), return_inverse=True)[1].ravel()


def less_middle(x, t, least=30):
    """x less the middle of its tile; nan in a tile of fewer"""
    if not len(x):
        return x
    o = np.lexsort((x, t)); n = np.bincount(t); s = np.cumsum(n) - n; return np.where(n[t] >= least, x - x[o][s + n // 2][t], np.nan)


pc = lambda m: 100 * float(np.mean(m)) if len(m) else float("nan")  # noqa: E731
word = lambda ok, told=True: "NOT TOLD" if not told else "HOLDS" if ok else "FAILS"  # noqa: E731


def left_out(P, C, walk, spell, looks, ground, say, most=600000, lots=3):
    """Each walk in turn left out: its own ground, from its dots under 13 ft, is the floor the OTHERS' dots are held to, and their shares are told without it. Over and under are asked alike here: no look of the walk left out is asked what it sees past or stops at.
    Each dot's height off that floor is told twice: less the middle of all the dots of its 12 ft place (off), and less the middle of its OWN WALK'S dots there (own: a walk that stands low as a whole is then no witness for the rule). lots: so many askings at most, to have as many
    dots newly doubted by lot, by the same looks (E10's null). -> {bar: word}, and the numbers"""
    t0 = time.time(); g = np.flatnonzero(ground); near = g[np.linalg.norm(P[g] - C[g], axis=1) <= ASK.NEAR]; i = np.sort(np.random.default_rng(6129).choice(g, min(len(g), most), replace=False)); W = len(looks); seen = [0, 0]; E = ("eyes", "ethrough", "eshort"); K = ("yes", "through", "short", *E)
    def rule(k, F, X, up):  # noqa: E306
        h = ASK.hides(k, F, X, up); seen[0] += int(h.sum()); seen[1] += len(h); return h
    def asked(f, K):  # noqa: E306
        R = ASK.ask(P[i], C[i], walk[i], spell[i], looks, by=True, ground=np.ones(len(i), bool), rule=f); return {k: R[k] for k in K}
    def less(R, q, j): return {k: (v.sum(0) - v[q])[j] for k, v in R.items()}  # noqa: E306, E704
    R = asked(rule, K); rows, of = [], []
    for q in range(W):
        m = near[walk[near] == q]; F = Floor(P[m], spell[m]); at, h = F.at(P[i]); j = np.flatnonzero((walk[i] != q) & (at >= 0))
        if len(j) < 200:
            continue
        p = P[i[j]]; up = p[:, 2] - h[j]; t = tiles(p); off = less_middle(up, t); own = less_middle(up, np.unique(t * (W + 1) + walk[i[j]], return_inverse=True)[1].ravel()); m = g[walk[g] != q]; r = p[:, 2] - Floor(P[m]).at(p)[1]; k = np.isfinite(off); x = less(R, q, j)
        rows.append(np.c_[off, r, ASK.share(x) < .5, ASK.evenly(x) < .5, x["through"] > x["short"], F.low[at[j]], np.full(len(j), q), own, walk[i[j]]][k]); of.append((q, j[k]))
    X = np.concatenate(rows) if rows else np.zeros((0, 9)); off, r, own, by = X[:, 0], X[:, 1], X[:, 7], X[:, 8]; was, now, past, low = (X[:, z] > 0 for z in (2, 3, 4, 5)); new = now & ~was; over = was & past; kept = ~now; W_, N = {}, {}; can = np.isfinite(own)
    # as low, and kept: the dots not doubted that lie as far under the others' own middle, an inch at a time and by the walk left out. What those are off by is what "low" alone says
    b = np.clip(np.nan_to_num(np.round(r / IN), nan=99.), -99, 99) * 100 + X[:, 6]; u, at = np.unique(b, return_inverse=True); at = at.ravel(); n, c = np.bincount(at, kept, len(u)), np.bincount(at, kept & (off <= -OFF), len(u)); t = new & (n[at] >= 20); luck = c[at] / np.maximum(n[at], 1); alike = float(luck[t].mean()) if t.any() else np.nan
    byq = [(pc(off[m] <= -OFF) - 100 * float(luck[m].mean())) for q in range(W) if (m := t & (X[:, 6] == q)).sum() >= 200]; often = 3 * sum(v > 0 for v in byq) >= 2 * len(byq)
    N |= dict(new=int(new.sum()), new_low=pc(off[new] <= -OFF), over_high=pc(off[over] >= OFF), kept_off=pc(np.abs(off[kept]) >= OFF), same=pc(off[t] <= -OFF), alike=100 * alike, matched=int(t.sum()), new_own=pc(own[new & can] <= -OFF), over_own=pc(own[over & can] >= OFF)); true = np.abs(off) <= TRUE
    for nm, m in (("low", true & low), ("rest", true & ~low)):
        N |= {nm + "_n": int(m.sum()), nm + "_was": pc(was[m]), nm + "_now": pc(now[m])}
    # each walk's own true ground, by its own middle, and how high the walk stands over the others there
    walks = [(w + 1, 39.37 * float(np.median(off[m & (by == w)])), pc(was[m & (by == w)]), pc(now[m & (by == w)]), int((m & (by == w)).sum())) for m in (can & (np.abs(np.nan_to_num(own, nan=9.)) <= TRUE),) for w in range(W) if (m & (by == w)).sum() >= 300]; N["walks"] = walks; N["rise"] = max((v[3] - v[2] for v in walks), default=np.nan)
    # by lot: the same looks, each against the dot by a coin; the coin's weight is sought that doubts as many more as the rule
    N |= dict(lot_new=0, lot_low=np.nan, lot_own=np.nan, lot_p=np.nan); coin = np.random.default_rng(61290); p = seen[0] / max(1, seen[1]); runs = 0
    while runs < lots and len(X) and N["new"] and abs(N["lot_new"] / N["new"] - 1) > .1 and p != N["lot_p"]:
        N["lot_p"] = p; runs += 1; T = {k: R[k] for k in K[:3]} | asked(lambda k, F, X, up: coin.random(len(X)) < p, E); l = np.concatenate([ASK.evenly(less(T, q, j)) < .5 for q, j in of]) & ~was; N |= dict(lot_new=int(l.sum()), lot_low=pc(off[l] <= -OFF), lot_own=pc(own[l & can] <= -OFF)); p = min(.97, p * N["new"] / max(1, N["lot_new"]))
    W_["E2"] = word(N["new_low"] >= AGAIN * N["over_high"] - 1e-9, min(new.sum(), over.sum()) >= LEAST); W_["E3"] = word(N["same"] - N["alike"] >= 100 * MORE - 1e-9 and often, N["matched"] >= LEAST and len(byq) > 1); W_["E4"] = word(N["low_now"] - N["low_was"] <= 100 * LOWS + 1e-9, N["low_n"] >= LEAST)
    W_["E10"] = word(N["new_own"] >= OWN * N["over_own"] - 1e-9, min((new & can).sum(), (over & can).sum()) >= LEAST); W_["E11"] = word(N["new_low"] - N["lot_low"] >= 100 * MORE - 1e-9, min(N["new"], N["lot_new"]) >= LEAST and .8 <= N["lot_new"] / max(1, N["new"]) <= 1.25 and N["lot_p"] <= COIN); W_["E12"] = word(N["rise"] <= 100 * WALK + 1e-9, len(walks) > 1)      # (E11: a coin that falls against nearly always is the rule itself)
    say(f"THE NEWLY DOUBTED GROUND DOTS, BY A WALK LEFT OUT ({TAG}; 6.129; {len(X):,} times one of the others' ground dots lay on the floor of a walk left out; a print): E2 ARE THEY REALLY LOW: of {N['new']:,} newly doubted {N['new_low']:.0f}% lie 4 in or more under that walk's floor; of {int(over.sum()):,} doubted today for lying over, "
        f"{N['over_high']:.0f}% lie 4 in or more over it (must: {AGAIN} of that or more): {W_['E2']}. Of those not doubted {N['kept_off']:.0f}% are 4 in off either way.")
    say(f"THE NEWLY DOUBTED GROUND DOTS, 2 ({TAG}): E3 MORE THAN BEING LOW: beside dots that lie as low under the others' own middle and are not doubted: {N['same']:.0f}% against {N['alike']:.0f}% of {N['matched']:,} lie 4 in or more under the walk left out (must: {100 * MORE:.0f} points more, and more in two thirds of the walks left out; by walk {', '.join(f'{v:+.0f}' for v in byq) or 'none with 200'}): {W_['E3']}. "
        f"E4 TRUE LOW GROUND KEPT: of the dots within 3 in of that walk's floor, doubted today and now: where the floor is a hollow or the foot of a step, 6 in, {N['low_was']:.1f}% and {N['low_now']:.1f}% of {N['low_n']:,} (must: {100 * LOWS:.0f} points more at most): {W_['E4']}; elsewhere {N['rest_was']:.1f}% and {N['rest_now']:.1f}% of {N['rest_n']:,}.")
    say(f"THE NEWLY DOUBTED GROUND DOTS, 3 ({TAG}): E10 LOW IN THEIR OWN WALK, its own middle taken off in each 12 ft place, so that a walk standing low as a whole proves nothing: {N['new_own']:.0f}% of the newly doubted 4 in or more under, {N['over_own']:.0f}% of today's doubted for over as far over (must: {OWN} of that or more): {W_['E10']}. "
        f"E12 NO WALK'S TRUE GROUND LOST, its dots within 3 in so told, by walk in the map's order: how high it stands over the rest, in, and doubted today and now: " + ("; ".join(f"{w}: {h:+.1f}, {a:.0f}% {b:.0f}%" for w, h, a, b, _ in walks) or "none with 300") + f" (must: {100 * WALK:.0f} points more at most in any): {W_['E12']}.")
    say(f"THE NEWLY DOUBTED GROUND DOTS, 4 ({TAG}): E11 BETTER THAN BY LOT: the same looks against the same dots by a coin ({N['lot_p']:.2f} a look, {runs} tries), {N['lot_new']:,} newly doubted, of them {N['lot_low']:.0f}% lie 4 in or more under the walk left out, where the rule has {N['new_low']:.0f}% (must: {100 * MORE:.0f} points more; not told over {COIN} a look): {W_['E11']}. In their own walk {N['lot_own']:.0f}% and {N['new_own']:.0f}%. The rule spoke in {100 * seen[0] / max(1, seen[1]):.0f}% of {seen[1]:,} looks that could. {time.time() - t0:.0f} s.")
    return W_, N


def read(path):
    """tune_dots.py's own reading of the 3D file, and whether it was made with the word"""
    import gzip
    import json
    TD = __import__("tune_dots")      # (the judges are the bench's alone, 3.12: named so, the live update, which comes to this file by surfaces.py, is not taken to read them; tools/py311.test.js)
    with gzip.open(path) as f:
        b = f.read(8); h = json.loads(f.read(int.from_bytes(b[4:8], "little")))
    return dict(TD.read(path), even=h.get("even", ""), grid=h["grid"])


def of_file(D):
    """E1's and E5's numbers of one 3D file: its ground dots against the middle of their own square foot, all of them counted alike. rate: over the dots that somebody else looked at, as 6.128's prints were read; rate_all: over every one"""
    g = np.flatnonzero(is_ground(D["kind"], D["used"])); P = D["P"][g]; F = Floor(P); at, h = F.at(P); r = (P[:, 2] - h) / IN; f = D["share"][g] < .5; k = at >= 0; o, u = (k & (s * r >= 3) & (s * r <= 12) for s in (1, -1)); q = np.isfinite(D["share"][g]); a = lambda m, n: pc(f[m]) / max(pc(f[n]), 1e-9); sq = Floor.key(np.floor(P[:, :2] / SQ).astype(np.int64))
    return dict(rows=g, n=len(g), faint=pc(f), nobody=pc(np.isnan(D["share"][g])), over=int((o & f).sum()), under=int((u & f).sum()), over_all=int((o & q).sum()), under_all=int((u & q).sum()), over_none=int((o & ~q).sum()), under_none=int((u & ~q).sum()), rate=a(o & q, u & q), rate_all=a(o, u), squares=len(np.unique(sq)), bold=len(np.unique(sq[~f])), sure=len(np.unique(sq[D["share"][g] >= .5])), lift=float(np.nanmedian(r[k & ~f]) - np.nanmedian(r[k])))


def others(D):
    """Every dot that is not asked so -> where it is on the map (m; its height left out: own-heights' slow sheet moves by a hair with which ground dots were kept), and its name, use and share in one number"""
    k = ~is_ground(D["kind"], D["used"]); return D["P"][k, :2], (D["kind"][k].astype(np.int64) << 12) | (D["used"][k].astype(np.int64) << 9) | np.where(np.isnan(D["share"][k]), 255, np.round(np.nan_to_num(D["share"][k]) * 200)).astype(np.int64)


def not_in(a, b, near=.0125):
    """How many of the dots a (others()) have no dot of b at their place with the same name, use and share. Each file counts whole centimetres from its OWN middle, and which dots are kept moves that middle by a hair: so a place is the same within one rounding"""
    from scipy.spatial import cKDTree
    if not len(a[1]) or not len(b[1]):
        return len(a[1])
    return int((~np.isfinite(cKDTree(np.c_[b[0], b[1]]).query(np.c_[a[0], a[1]], distance_upper_bound=near)[0])).sum())


def by_twin(D, T, M):
    """Off the twin: the ground dots drawn whole and every one (tune_dots.py `held`), and of those within 3 in of it, how many are doubted in the twin's low places and elsewhere"""
    GJ, TD = __import__("ground_sheet_judge"), __import__("tune_dots")
    g = np.flatnonzero(is_ground(D["kind"], D["used"])); f = D["share"][g] < .5; H = TD.held(T, M, dict(P=D["P"][g], used=np.ones(len(g), np.uint8))); r, e = H["ground"]; p3 = lambda x: np.percentile(x, (50, 80, 95)) if len(x) >= 50 else np.full(3, np.nan)  # noqa: E731
    G = D["grid"]; zero = H["at"]["zero"]; P = D["P"][g] - [0, 0, zero]; F = Floor(P); Y = np.full((G["h"], G["w"]), np.nan); c, q = (F.k >> 32) - (1 << 30) - G["i0"], (F.k & 0xffffffff) - (1 << 30) - G["j0"]; k = (c >= 0) & (q >= 0) & (c < G["w"]) & (q < G["h"]); Y[q[k], c[k]] = F.h[k]
    if not np.isfinite(Y).any():
        return dict(bold=p3(e[:0]), every=p3(e[:0]), low=(0, np.nan), rest=(0, np.nan), n=0)
    F = Floor.of_grid(GJ.twin_on(T, M, G, Y)[0], G["i0"], G["j0"]); at, h = F.at(P); k = np.flatnonzero(at >= 0); off = less_middle(P[k, 2] - h[k], tiles(P[k])); k = k[np.abs(np.nan_to_num(off, nan=9.)) <= TRUE]; low = F.low[at[k]]
    return dict(bold=p3(e[~f[r]]), every=p3(e), low=(int(low.sum()), pc(f[k][low])), rest=(int((~low).sum()), pc(f[k][~low])), n=int((~f[r]).sum()))


def beside(a, b, twin=None, say=print):
    """A and B, the 3D files of two maps made alike but for the word -> {bar: word}"""
    (na, A), (nb, B) = ((n, read(f)) for n, f in (a, b)); W = {}; say(f"GROUND DOTS ASKED ALIKE FROM OVER AND UNDER (docs/TWIN-TUNING.md 6.129): {nb} beside {na}, made without the word. Nothing of the lidar or the twin had a say in which dots are doubted.")
    if A["even"] or not B["even"]:
        raise SystemExit(f"{na} must be made without ground-even and {nb} with it: NOTHING READ")
    if any(n == UNREAD for D in (A, B) for n, _ in D["walks"]):
        raise SystemExit("a file holds the walk kept unread: NOTHING READ")
    x, y = others(A), others(B); lost, won = not_in(x, y), not_in(y, x)
    W["E0"] = word(not lost); say(f"  E0 WALLS, PLANTS AND THE REST: of {len(x[1]):,} dots that are not ground dots, {lost:,} lost or with another share (must: 0), {won:,} more (a cube that a ground dot, now doubted, gave up): {W['E0']}.")
    F, G = of_file(A), of_file(B); nr = lambda v: abs(np.log(max(v, 1e-9)))  # noqa: E731
    W["E1"] = word(RATE[0] <= G["rate"] <= RATE[1] and nr(G["rate"]) < nr(F["rate"]), min(G["over_all"], G["under_all"]) >= LEAST)
    for nm, v in ((na, F), (nb, G)):
        say(f"  {nm}: {v['n']:,} ground dots, doubted {v['faint']:.1f}%, nobody else looked {v['nobody']:.1f}%; 3 to 12 in over their square foot's middle and looked at by somebody else {v['over_all']:,}, of them doubted {v['over']:,}; under it {v['under_all']:,}, doubted {v['under']:,}: {v['over'] / max(1, v['under']):.2f} to 1, and by the rate of doubting {v['rate']:.2f} to 1 (with the {v['over_none']:,} over and {v['under_none']:,} under that nobody else looked at counted as not doubted {v['rate_all']:.2f}, in no word). The dots drawn whole lie {v['lift']:+.2f} in off all of them, in the middle.")
    say(f"  E1 THE DOUBT AS READY OVER AS UNDER: the rate of doubting, over against under, of the dots somebody else looked at, {F['rate']:.2f} -> {G['rate']:.2f} (must: {RATE[0]:.2f} to {RATE[1]:.2f}, and nearer 1 than it was): {W['E1']}.")
    W["E5"] = word(G["bold"] >= COVER * F["bold"] and G["sure"] >= COVER * F["sure"]); say(f"  E5 COVER: square feet with a ground dot drawn whole {F['bold']:,} -> {G['bold']:,} and with one that half or more of the looks bear out {F['sure']:,} -> {G['sure']:,} (must: {100 * COVER:.0f}% or more of each): {W['E5']}; of {F['squares']:,} and {G['squares']:,} with any.")
    if twin:
        import json
        T, M = __import__("tune_clean").Clean(twin[0]), np.array(json.load(open(twin[1]))["M"], float).reshape(4, 4); f, g = (by_twin(D, T, M) for D in (A, B)); s = lambda v: " / ".join(f"{z:.2f}" for z in v); u = g["bold"] - f["bold"]  # noqa: E731
        W["E6"] = word(u[1] <= AT80 + 1e-9 and max(u[0], u[2]) <= AT_ENDS + 1e-9, min(f["n"], g["n"]) >= 3000); say(f"  E6 OFF THE TWIN'S GROUND, 50 / 80 / 95 in: drawn whole {s(f['bold'])} -> {s(g['bold'])} (must: at 80 no more than {AT80} farther, its own chance, and {AT_ENDS} at 50 and 95): {W['E6']}. Every one {s(f['every'])} -> {s(g['every'])}.")
        W["E8"] = word((g["bold"] < g["every"]).all(), g["n"] >= 3000); say(f"  E8 6.71's rule 3 again: those drawn whole nearer the twin than every ground dot, at all three: {W['E8']}.")
        W["E7"] = word(g["low"][1] - f["low"][1] <= 100 * LOWS + 1e-9, min(f["low"][0], g["low"][0]) >= LEAST); say(f"  E7 TRUE LOW GROUND KEPT, by the twin: of the ground dots within 3 in of it, doubted: in a hollow or at the foot of a step, 6 in, {f['low'][1]:.1f}% -> {g['low'][1]:.1f}% of {g['low'][0]:,} (must: {100 * LOWS:.0f} points more at most): {W['E7']}; elsewhere {f['rest'][1]:.1f}% -> {g['rest'][1]:.1f}% of {g['rest'][0]:,}.")
    v = list(W.values()); say(f"THE BARS OF 6.129 THIS PRINT CAN READ: {', '.join(f'{k} {w}' for k, w in W.items())}: {'VOID, a fault of the code' if W['E0'] == 'FAILS' else 'ALL HOLD' if set(v) == {'HOLDS'} else 'NOT ALL HOLD'}. E2, E3, E4 and E10 to E12 are in the making's log (THE NEWLY DOUBTED GROUND DOTS), E9 too (the left-out walk's ground line); what follows is 6.129 (5).")
    return W


def against(a, b):
    """solids_beside.py, in the making: two maps' folders, the second made with ground-even -> E0 over every file but the 3D view's, and its line; None where that is not what they are"""
    OJ = __import__("own_ground_judge")
    try:
        if any(read(os.path.join(d, "mapcloud.bin"))["even"] != e for d, e in ((a, ""), (b, "ground-even"))):
            return None
    except (OSError, ValueError, KeyError):
        return None
    bad = [x for x in OJ.same(a, b) if x != "mapcloud.bin"]; return word(not bad), f"6.129 E0, THE MAP'S OTHER FILES ({TAG}): beside the run's first map what differs but the 3D view's own file: {', '.join(bad[:8]) or 'nothing'} ({OJ.held_files(a, b)}): {word(not bad)}."


def main(a):
    if "--selftest" in a:
        __import__("ground_even_yard").selftest(); print("ground_even selftest: ok"); return
    if not a or a[0] != "beside":
        raise SystemExit(__doc__)
    i = a.index("--twin") if "--twin" in a else len(a); m = [tuple(x.split("=", 1)) for x in a[1:i]]
    if len(m) != 2 or any(len(x) != 2 for x in m) or len(a) not in (i, i + 3):
        raise SystemExit("beside <A>=<mapcloud.bin> <B>=<mapcloud.bin> [--twin clean.npz twin-map.json]")
    sys.exit(1 if beside(*m, a[i + 1:] or None)["E0"] == "FAILS" else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
