#!/usr/bin/env python3
"""
HOW MUCH OF A MAP IS CHANCE, AND THE JUDGE OF own-heights (core session, 2026-12-31; docs/TWIN-TUNING.md 6.109: every number here is fixed there, before any run). Bench only; the twin judges and is no input; no lidar.

  by_the_twin, thin_both     what tune_dots.py prints more, for any maps; the words B1 to B7 only where today's map and its seven draws stand in the same run
  python -I scan/tools/own_heights_judge.py table <log> [<log> ...]     THE TABLE OF THE EIGHT DRAWS out of the printed numbers of the bench's own logs (tasks make, dots, dots hang=yes, score, shapes; a log may be of several maps): each number in each draw, their mean m, their spread s, C, and today's rank.
                             A number that is not in the logs is said to be wanting and never filled in. Maps that are no draw are set beside m, with no word
  python -I scan/tools/own_heights_judge.py --selftest
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, IN = .3048, 39.37
DRAWS = ("at00", "at13", "at26", "at31", "at44", "at57", "at62", "at75")      # (k, 3k) of eight: moving all by any one of them gives the same eight back
T_ONE, T_PAIR = 2.01, 2.35                                         # one more map against the mean of eight, 1 time in 20 by chance (t 1.895 x root of 1 + 1/8); four pairs (t, over root of 4)
LIMIT = "the chance of the METRE GRID alone, a floor"              # (stands beside every C)
B1_80, B1_MORE, B1_GONE, B2_80, B2_LEAST, B3_MORE, B4_MORE, B5_LOST, B5_LEAST, DOTS, TIMES = .90, .1, .01, .85, 3000, .3, .3, .03, 300, 5, 400      # (B1_GONE: the twin is asked of a dot within a metre of its ground alone, so a map could come nearer by pushing its worst dots out of reach)
three = lambda v: " / ".join("-" if v_ is None or not np.isfinite(v_) else f"{v_:.2f}" for v_ in v)  # noqa: E731
word = lambda ok, enough=True: "NOT TOLD" if not enough else "HOLDS" if ok else "FAILS"  # noqa: E731


# ---------------------------------------------------------------- the formula (4), and how a later rule uses it (5)

def chance(x):
    """Eight draws of a number -> (their mean, their spread over 7, C)"""
    x = np.asarray(x, float); assert len(x) == 8 and np.isfinite(x).all(), "eight draws, all told"; s = float(x.std(ddof=1)); return float(x.mean()), s, T_ONE * s


def gain(new, m, C, least, up=False):
    """(5) b: better than m by more than C AND by the rule's own least"""
    d = (new - m) * (1 if up else -1); return word(d > C and d >= least)


def harm(new, m, C, H, up=False):
    """(5) c: H, how much worse is allowed. up: more of it is better"""
    d = (new - m) * (-1 if up else 1); return "HOLDS" if d + C <= H else "FAILS" if d > H or d - C > 0 else "NOT TOLD"


def pairs(d, up=False):
    """(5) d: new less old at shifts 0, 2, 4, 6 -> (the mean gain, how much chance alone gives, the word)"""
    d = np.asarray(d, float) * (1 if up else -1); assert len(d) == 4 and np.isfinite(d).all(), "four pairs"; c = T_PAIR * float(d.std(ddof=1)) / 2; return float(d.mean()), c, word(d.mean() > c)


# ---------------------------------------------------------------- by the twin (tune_dots.py)

def groups(key, *cols):
    """-> the keys, how many of each, and for each column the rows' places in it, sorted within the key"""
    u, i, n = np.unique(key, return_inverse=True, return_counts=True); i = i.ravel(); st = np.cumsum(n) - n; return u, n, st, [np.lexsort((c, i)) for c in cols]


def ground(H):
    """The ground dots of one map, a square foot of the twin at a time -> its numbers"""
    at = H["at"]; o, sq = at["ground_off"], at["tile_sq"]; tk = at["tile_key"][at["tile"]] if len(o) else np.zeros(0, int); u, n, st, (r,) = groups(sq, o); v = o[r]; mid = (v[st + (n - 1) // 2] + v[st + n // 2]) / 2 if len(u) else np.zeros(0); k = n >= DOTS; first = np.unique(sq, return_index=True)[1]
    th = v[st + np.round(.9 * (n - 1)).astype(int)] - v[st + np.round(.1 * (n - 1)).astype(int)] if len(u) else np.zeros(0); big = at["tile_n"] >= 50; t = at["tile_mid"][big] * IN; t = t - np.median(t) if len(t) else t
    return dict(sq=u[k], mid=mid[k], thick=th[k], tile=tk[first][k], tiles=np.abs(t), dots=tk)


def three_of(v, q=(50, 80, 95)):
    return np.percentile(v, q) if len(v) else np.full(len(q), np.nan)


def by_steps(T, sq):
    """Which of these square feet lie within 3 ft of a step of a foot or more in the twin's ground"""
    import own_ground_judge as OJ
    from scipy import ndimage
    from tune_clean import SQ
    G = T.T["g"]; may = T.may("ground", "ground_height"); x, z, y = (np.asarray(G[c])[may] for c in ("ix", "iz", "y"))
    if not len(x) or not len(sq):
        return np.zeros(len(sq), bool)
    a, b = x.min(), z.min(); Y = np.full((z.max() - b + 1, x.max() - a + 1), np.nan); Y[z - b, x - a] = y; S = OJ.steps(Y) >= FT; far = ndimage.distance_transform_edt(~S) * SQ if S.any() else np.full(S.shape, 1e9); q = np.floor((sq + 500000) / 1000003).astype(np.int64); r = sq - q * 1000003; ok = (r >= b) & (r < b + S.shape[0]) & (q >= a) & (q < a + S.shape[1]); out = np.zeros(len(sq), bool); out[ok] = far[r[ok] - b, q[ok] - a] <= 3 * FT; return out


def bold_of(D):
    return np.isnan(D["share"]) | (np.nan_to_num(D["share"]) >= .5)


def bold_squares(maps, T, M):
    """The twin's square feet of wall and of ground, and for each map which have a bold dot of their own sort within a foot, each map held in ITS OWN frame (its own middles) -> {"wall": [a row a map], "ground": ..}"""
    import tune_dots as TD
    from scipy.spatial import cKDTree
    from tune_clean import FACE, PHANTOM, SQ, place_of
    F, C, G = T.T["f"], T.T["c"], T.T["g"]; w = np.flatnonzero(C["state"] == FACE); f = np.asarray(C["face"])[w].astype(int); c = w - T._cells[f]; ok = T.may("wall", "wall_place")[f] & (F["mark"][f] != PHANTOM); f, c = f[ok], c[ok]; g = T.may("ground", "ground_height"); Q = np.c_[(G["ix"][g] + .5) * SQ, G["y"][g], (G["iz"][g] + .5) * SQ]; O = dict(wall=[], ground=[])
    for _, D, H, _ in maps:
        at = H["at"]; X = TD.laid(D, M, at); s, b = TD.sort_of(D), bold_of(D); shift = np.zeros(len(F["nu"])); shift[at["wall"]] = at["wall_mid"]; P = np.zeros((len(f), 3))
        for i in np.unique(f):
            k = f == i; P[k] = place_of(F, i, (c[k] // F["nv"][i] + .5) * SQ, (c[k] % F["nv"][i] + .5) * SQ, shift[i])
        for nm, z, S in (("wall", 1, P), ("ground", 0, Q)):
            k = (s == z) & b; O[nm].append(np.isfinite(cKDTree(X[k]).query(S, distance_upper_bound=FT, workers=-1)[0]) if len(S) and k.any() else np.zeros(len(S), bool))
    return O


def both_ways(names, had, what, say, of_draws):
    """What a map has that another has not, both ways: each beside the first, and the draws' own 28 pairs"""
    n = [int(h.sum()) for h in had]; say(f"  6.109, {what}, in each map: " + ", ".join(f"{a} {b:,}" for a, b in zip(names, n)) + ". Beside the first, lost / won: " + ", ".join(f"{a} {int((had[0] & ~h).sum()):,} / {int((h & ~had[0]).sum()):,}" for a, h in zip(names[1:], had[1:])) + ".")
    if len(of_draws) > 1:
        p = [((had[i] & ~had[j]).sum() / max(1, n[i]), (had[j] & ~had[i]).sum() / max(1, n[i])) for a, i in enumerate(of_draws) for j in of_draws[a + 1:]]; q = 100 * np.array(p); say(f"  6.109, {what}: {len(p)} pairs of {len(of_draws)} draws, lost and won in 100 of the pair's first: lost {q[:, 0].mean():.1f} ({q[:, 0].min():.1f} to {q[:, 0].max():.1f}), won {q[:, 1].mean():.1f} ({q[:, 1].min():.1f} to {q[:, 1].max():.1f}). A second map that is no worse loses as much as it wins.")


def set_of(maps):
    """Which of the maps are the eight draws, in their order, by the marks the files themselves carry; None where one is wanting or stands twice"""
    at = {}
    for i, m in enumerate(maps):
        if not m[1].get("heights"):
            at.setdefault(m[1].get("under") or "at00", []).append(i)
    k = [at.get(a, []) for a in DRAWS]; return [v[0] for v in k] if all(len(v) == 1 for v in k) and k[0] == [0] else None


def told_of(name, e, g, S, step, say):
    w = S["walls"]; row = dict(ground=three_of(e), walls=three_of(w), middle=three_of(np.abs(g["mid"])), tiles=three_of(g["tiles"], (50, 80)), thick=float(np.median(g["thick"])) if len(g["thick"]) else np.nan, step=three_of(np.abs(g["mid"][step])), n=(len(e), len(w), len(g["sq"]), len(g["tiles"]), int(step.sum())))
    say(f"  {name}: 6.109, in at 50 / 80 / 95 of 100: every ground dot {three(row['ground'])} ({row['n'][0]:,}); every wall dot {three(row['walls'])} ({row['n'][1]:,}); THE MIDDLE A SQUARE FOOT of ground, {DOTS} dots or more in it {three(row['middle'])} ({row['n'][2]:,} squares), of them within 3 ft of a step of 1 ft or more {three(row['step'])} ({row['n'][4]:,}); how far each 12 ft tile's own middle lies from the lot's, 50 / 80 {three(row['tiles'])} ({row['n'][3]} tiles); a square foot's dots thick, 10th to 90th, {row['thick']:.2f}."); return row


def drawn(a, b, ga, gb):
    """b's numbers against a's at 80, whole tiles drawn anew 400 times, the same tiles for both -> the ratio, and its bad end (95 of 100 drawings lie under it)"""
    import tune_dots as TD
    if len(a) < 50 or len(b) < 50:
        return np.nan, np.nan
    g = np.unique(np.r_[ga, gb], return_inverse=True)[1].ravel(); e = np.r_[a, b]; k = np.arange(len(e)) < len(a); u, v, end, _ = TD.nearer(e, g, k, ~k, TIMES); return v[1] / max(u[1], 1e-9), end


def walls_both(H, K):
    """The wall dots that both maps are asked of (a dot's height says which part of a wall it is held to, so another height changes who is asked): their numbers at 80"""
    (r, e, _), (s, f, _) = H["walls"], K["walls"]; _, i, j = np.intersect1d(r, s, return_indices=True); return "no wall dot asked in both" if not len(i) else f"walls at 80 by the {len(i):,} dots asked in both alone {np.percentile(f[j], 80):.2f} of {np.percentile(e[i], 80):.2f}"


def by_the_twin(maps, T, M, say=print):
    """maps: [(name, read()'s dots, held()'s, told()'s)], the first of them today's -> {name: {word: what it says}}"""
    names = [m[0] for m in maps]; G = [ground(m[2]) for m in maps]; st = by_steps(T, np.unique(np.concatenate([g["sq"] for g in G]))) if G else []; al = np.unique(np.concatenate([g["sq"] for g in G])) if G else []; R = []; O = {}
    say(f"THE GROUND A SQUARE FOOT AT A TIME, AND WHAT IS LOST AND WON (docs/TWIN-TUNING.md 6.109; the twin judges, no map reads it): {len(maps)} maps.")
    for m, g in zip(maps, G):
        R.append(told_of(m[0], m[2]["ground"][1], g, dict(walls=m[2]["walls"][1]), st[np.searchsorted(al, g["sq"])], say))
    if len(maps) < 2:
        return O
    D8 = set_of(maps); dr = D8 or [i for i, m in enumerate(maps) if not m[1].get("heights")]
    for nm, h in bold_squares(maps, T, M).items():
        both_ways(names, h, f"the twin's square feet of {nm} with a bold dot of its own sort within 1 ft", say, D8 or [])
    B = [i for i, m in enumerate(maps) if m[1].get("heights")]
    if D8 is None:
        say(f"  6.109: THE EIGHT DRAWS ARE NOT ALL HERE ({len(dr)} maps that are no own-heights): no C, and no word of B." if not B else f"  6.109: B: NOT TOLD, for the eight draws ({', '.join(DRAWS)}; today's first) are not all here, each once: there is no C to hold it to.")
        return O
    C = {k: [chance([np.atleast_1d(R[i][k])[j] for i in D8]) if np.isfinite([np.atleast_1d(R[i][k])[j] for i in D8]).all() else (np.nan,) * 3 for j in range(len(np.atleast_1d(R[0][k])))] for k in ("ground", "walls", "middle", "tiles", "thick")}
    say("  6.109, C (one more map against the mean of the eight, 1 time in 20; " + LIMIT + "), in: " + "; ".join(f"{n_} {three([c[2] for c in C[k]])}" for k, n_ in (("ground", "ground dots"), ("walls", "wall dots"), ("middle", "middle a square foot"), ("tiles", "tiles"), ("thick", "thick"))) + "; the eight's mean: " + "; ".join(f"{k} {three([c[0] for c in C[k]])}" for k in ("ground", "walls", "middle")) + ".")
    e0, g0, r0 = maps[0][2]["ground"][1], G[0], R[0]; by = {m[1]["heights"]: i for i, m in enumerate(maps) if m[1].get("heights")}; plain, one, null = (by.get(k) for k in ("own-heights", "own-heights=one", "own-heights=against")); c80 = C["ground"][1][2]
    for i in B:
        W = O[names[i]] = {}; r, g, e = R[i], G[i], maps[i][2]["ground"][1]; u, end = drawn(e0, e, g0["dots"], g["dots"]); k0, k = np.isin(g0["sq"], g["sq"]), np.isin(g["sq"], g0["sq"]); v, end2 = drawn(np.abs(g0["mid"][k0]), np.abs(g["mid"][k]), g0["tile"][k0], g["tile"][k]); q, end3 = drawn(g0["thick"][k0], g["thick"][k], g0["tile"][k0], g["tile"][k])
        gone = (len(e0) - len(e)) / max(1, len(e0)); W["B1"] = word(r["ground"][1] <= B1_80 * r0["ground"][1] and r0["ground"][1] - r["ground"][1] > c80 and end < 1 and gone <= B1_GONE and r["ground"][0] <= r0["ground"][0] + B1_MORE and r["ground"][2] <= r0["ground"][2] + B1_MORE, np.isfinite(end) and np.isfinite(c80))
        W["B2"] = word(r["middle"][1] <= B2_80 * r0["middle"][1] and r0["middle"][1] - r["middle"][1] > C["middle"][1][2] and end2 < 1, min(r["n"][2], r0["n"][2]) >= B2_LEAST and np.isfinite(end2)); W["B3"] = word(r["tiles"][1] <= r0["tiles"][1] + B3_MORE, r["n"][3] > 0); W["B4"] = word(r["walls"][1] <= r0["walls"][1] + B4_MORE, r["n"][1] >= 50)
        say(f"  {names[i]} ({maps[i][1]['heights']}) beside {names[0]}: ground dots at 80 {r['ground'][1]:.2f} of {r0['ground'][1]:.2f} in, {u:.2f} of it, at the bad end of {TIMES} drawings of whole tiles {end:.2f} (asked {B1_80:.2f}, over C {c80:.2f}, the drawings under 1, at 50 and 95 {B1_MORE} in farther at most, {100 * gone:+.1f}% fewer dots in the twin's reach where {100 * B1_GONE:.0f} is let pass): B1 {W['B1']}. The middle a square foot at 80 {r['middle'][1]:.2f} of {r0['middle'][1]:.2f}, {v:.2f}, bad end {end2:.2f} (asked {B2_80:.2f} of {B2_LEAST:,} squares, over C {C['middle'][1][2]:.2f}): B2 {W['B2']}. Tiles at 80 {r['tiles'][1]:.2f} of {r0['tiles'][1]:.2f}: B3 {W['B3']}. Walls at 80 {r['walls'][1]:.2f} of {r0['walls'][1]:.2f}: B4 {W['B4']}. No word: how thick a square foot is at 80, {q:.2f} of it, bad end {end3:.2f}; {walls_both(maps[0][2], maps[i][2])}.")
        a, b = (np.repeat(np.arange(len(D["walks"])), [n for _, n in D["walks"]])[H["ground"][0]] for _, D, H, _ in (maps[0], maps[i])); L = [np.percentile(e[b != w], 80) / max(np.percentile(e0[a != w], 80), 1e-9) for w in range(len(maps[0][1]["walks"])) if (a != w).sum() >= 50 and (b != w).sum() >= 50]
        if L:
            say(f"  {names[i]}, no word: ground dots at 80 against today's with each walk's dots left out in turn: " + ", ".join(f"{x:.2f}" for x in L) + ".")
    if null is not None:
        W = O[names[null]]; d = R[null]["ground"][1] - r0["ground"][1]; end = drawn(maps[null][2]["ground"][1], e0, G[null]["dots"], g0["dots"])[1]; w = "HOLDS" if d > c80 and end < 1 else "VOID"; say(f"  B6, THE NULL ({names[null]}): at 80 {d:+.2f} in farther than today, C {c80:.2f}; today's of it at the bad end of the drawings {end:.2f} (under 1): " + ("this judge can see such a change: HOLDS." if w == "HOLDS" else "NOT farther past chance: the judge cannot see this change, and B IS VOID, not failed.")); [O[names[i]].__setitem__("B6", w) for i in B]
    if plain is not None and one is not None:
        d = R[one]["ground"][1] - R[plain]["ground"][1]; end = drawn(maps[one][2]["ground"][1], maps[plain][2]["ground"][1], G[one]["dots"], G[plain]["dots"])[1]; w = word(d > c80 and end < 1); O[names[plain]]["B7"] = w; say(f"  B7, WHY ({names[plain]} against {names[one]}): the slow difference taken off is worth {d:+.2f} in at 80, C {c80:.2f}; of it at the bad end of the drawings {end:.2f} (under 1): {w}." + ("" if w == "HOLDS" else f" The simpler arm, {names[one]}, is the one judged on, by B1 to B5 as they stand."))
    arm = plain if plain is not None and O[names[plain]].get("B7") != "FAILS" else one if one is not None else plain
    if arm is not None:
        need = [k for k, i in (("own-heights", plain), ("own-heights=one", one), ("own-heights=against", null)) if i is None]; say(f"  THE WORDS OF 6.109 B HERE, the arm judged on {names[arm]}: " + ", ".join(f"{k} {v}" for k, v in O[names[arm]].items()) + (f". WANTING: {', '.join(need)}: B6 or B7 is not told" if need else "") + ". B0 is the making's own line, B5 is dots hang=yes. It goes on only if B0 to B6 all hold; a B2 not told is not held.")
    return O


def thin_by_height(maps, TD, M, P, had, say):
    """NO WORD (added 2026-12-31 after B5 was read): are the thin things lost because a map stands a little high or low as a whole, or place by place? Each map's bold dots put up or down by some inches, and how many of the thin things then have one within 6 in; of those the first map had and
    this one has not, how far off its nearest bold dot is, up and sideways"""
    from scipy.spatial import cKDTree
    if not len(P):
        return
    X0 = {}
    for i, (nm, D, H, _) in enumerate(maps):
        X = TD.laid(D, M, H["at"])[bold_of(D)]
        if not len(X):
            continue
        t = cKDTree(X); up = {q: int(np.isfinite(t.query(P - np.array([0, q / IN, 0]), distance_upper_bound=6 / IN, workers=-1)[0]).sum()) for q in (-4, -2, 0, 2, 4)}; lost = had[0] & ~had[i]; more = ""
        if lost.any():
            d, k = t.query(P[lost], workers=-1); v = X[k] - P[lost]; q = lambda z: " / ".join(f"{np.percentile(z * IN, p_):.1f}" for p_ in (20, 50, 80)); more = f"; the {int(lost.sum())} lost: its nearest bold dot now {q(d)} in off at 20 / 50 / 80 of 100, over it (+) or under (-) {q(v[:, 1])}, sideways {q(np.hypot(v[:, 0], v[:, 2]))}"
        X0[nm] = up; say(f"  6.109, no word, {nm}: thin things with a bold dot within 6 in were this map put lower or higher as a whole, -4 / -2 / 0 / +2 / +4 in: " + " / ".join(f"{up[z]:,}" for z in (-4, -2, 0, 2, 4)) + more + ".")


def thin_both(maps, T, M, stands, say=print):
    """The twin's thin things with a bold dot within 6 in, lost and won, each map in its own frame; B5 for a map made with own-heights"""
    import tune_dots as TD
    from scipy.spatial import cKDTree
    names = [m[0] for m in maps]; P = TD.thin_things(T, stands); had = []; O = {}
    for _, D, H, _ in maps:
        X, b = TD.laid(D, M, H["at"]), bold_of(D); had.append(np.isfinite(cKDTree(X[b]).query(P, distance_upper_bound=6 / IN, workers=-1)[0]) if len(P) and b.any() else np.zeros(len(P), bool))
    both_ways(names, had, "the twin's thin things (4 in boxes) with a bold dot within 6 in", say, set_of(maps) or [])
    thin_by_height(maps, TD, M, P, had, say)
    for i, m in enumerate(maps):
        if i and m[1].get("heights"):
            n, lost, won = int(had[0].sum()), int((had[0] & ~had[i]).sum()), int((had[i] & ~had[0]).sum()); O[m[0]] = dict(B5=word(lost - won <= B5_LOST * n, int((had[0] | had[i]).sum()) >= B5_LEAST)); say(f"  B5 of 6.109, {m[0]} ({m[1]['heights']}) beside {names[0]}: {n:,} thin things there, {lost:,} lost, {won:,} won, {100 * (lost - won) / max(1, n):+.1f}% less ({100 * B5_LOST:.0f} at most, of {B5_LEAST}): {O[m[0]]['B5']}.")
    return O


# ---------------------------------------------------------------- the table of the eight, out of the logs

num = lambda s: float(s.replace(",", ""))  # noqa: E731
N3 = r"([\d.]+) / ([\d.]+) / ([\d.]+)"
# what a line gives: (the pattern, with the map's name first where the line has it; the numbers' names; better is: -1 less, 1 more, 0 neither)
LINES = ((None, r"THE FUSED MODEL, everything it holds but roofs: .*?: right ([\d,]+), FALSE ([\d,]+) =", (("fused right", 1), ("fused false", -1))),
         (None, r"^\s+the fused model: June .*?, ([\d.]+)% of the lawn off by 3 or more; April .*?, ([\d.]+)% of the lawn off by 3 or more", (("lawn light off by 3 or more, June, %", -1), ("the same, April, %", -1))),
         (None, r"ground-under=\S+ told .*?; solid [\d,]+ -> ([\d,]+)", (("solid, sq ft", 0),)),
         (None, r" ([\d,]+) BELIEVED \(", (("ground squares believed", 0),)),
         (r"^\s+(\S+): 6\.109, in at", r"every ground dot " + N3 + r" .*?every wall dot " + N3 + r" .*?more in it " + N3 + r" .*?50 / 80 ([\d.]+) / ([\d.]+) .*?10th to 90th, ([\d.]+)\.", tuple((f"{a} at {b}, in", -1) for a in ("ground dots", "wall dots", "middle a square foot") for b in (50, 80, 95)) + (("tiles at 50, in", -1), ("tiles at 80, in", -1), ("a square foot's dots thick, in", -1))),
         ("shapes", r"M4, THE WALLS: false solid past them [\d,]+ -> ([\d,]+) sq ft .*? solid [\d,]+ -> ([\d,]+) \(", (("false solid past walls, sq ft", -1), ("solid on true wall, squares", 1))),
         ("shapes", r"M5, THE OPEN DECKS: .*?; false [\d,]+ -> ([\d,]+) .*?yes there now ([\d,]+)", (("open deck false, sq ft", -1), ("open deck true, sq ft", 1))))
FIRST = ((r"ground-under=\S+ told .*?; solid ([\d,]+) -> [\d,]+", ("solid, sq ft",)), (r"M4, THE WALLS: false solid past them ([\d,]+) -> [\d,]+ sq ft .*? solid ([\d,]+) -> [\d,]+ \(", ("false solid past walls, sq ft", "solid on true wall, squares")))      # (what the lines of a later map say of the first; the open decks' yes there is told by the count of yes)
KEY = "fused false share, %"


def gather(logs):
    """-> {map: {number: value}}, {map: the shift it was made with, or None}, which way is better, what is odd"""
    V, S, W, odd = {}, {}, {KEY: -1}, []
    for text in logs:
        sec = beside = first = None
        for l_ in text.splitlines():
            l_ = re.sub(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l_)
            if m := re.match(r"== ([a-z0-9]{1,20})$", l_):
                sec = m[1]; continue
            if (m := re.match(r"MADE WITH: turned back \[(.*?)\].*?study words \[(.*?)\]", l_)) and sec:
                w = m[2].split(); u = [x[13:] for x in w if x.startswith("ground-under=")]; other = [x for x in w if x.split("=")[0] == "own-heights"]; S[sec] = (None if other or u and u[0] not in DRAWS else u[0] if u else "at00", tuple(sorted(x for x in w if not x.startswith("ground-under=") and x.split("=")[0] != "own-heights")), m[1]); first = first or sec; continue
            if (m := re.search(r": ([a-z0-9]{1,20}), set against ([a-z0-9]{1,20})\.", l_)):
                sec, beside = m[1], m[2]; continue
            if (m := re.search(r"ground-under=(\S+?),? told (\d+) of (\d+) walks", l_)) and sec and m[2] != m[3]:
                odd.append(f"{sec}: only {m[2]} of {m[3]} walks were told by its grid"); S[sec] = (None, *S.get(sec, (None, (), ""))[1:])
            for own, pat, cols in LINES:
                l2 = re.sub(r"(ground-under=\w+), told", r"\1 told", l_)
                nm = re.match(own, l2) if own and own != "shapes" else None
                if own and own != "shapes" and not nm or own == "shapes" and not beside:
                    continue
                if (m := re.search(pat, l2)) and (who := nm[1] if nm else sec):
                    for (c, way), x in zip(cols, m.groups()):
                        W[c] = way; V.setdefault(who, {}).setdefault(c, num(x))
            for pat, cols in FIRST:
                if (m := re.search(pat, re.sub(r"(ground-under=\w+), told", r"\1 told", l_))) and (who := beside or first):
                    for c, x in zip(cols, m.groups()):
                        V.setdefault(who, {}).setdefault(c, num(x))
            if (m := re.search(r"M5, THE OPEN DECKS: yes by the twin ([\d,]+), .*?; false ([\d,]+) ->", l_)) and beside:
                V.setdefault(beside, {}).setdefault("open deck false, sq ft", num(m[2])); V[beside].setdefault("open deck true, sq ft", num(m[1]))
            for what in ("square feet of wall", "square feet of ground", "thin things"):
                if m := re.search(rf"6\.109, the twin's {what}.*?, in each map: (.*?)\. Beside", l_):
                    W[f"bold dots at {what}"] = 1
                    for p in m[1].split(", "):
                        a, b = p.rsplit(" ", 1); V.setdefault(a, {}).setdefault(f"bold dots at {what}", num(b)) if re.match(r"[a-z0-9]+$", a) else None
    for v in V.values():
        if "fused right" in v and "fused false" in v:
            v[KEY] = 100 * v["fused false"] / max(1., v["fused right"] + v["fused false"])
    return V, S, W, odd


def table(logs, say=print):
    """(4)'s table -> {number: (m, s, C, today's rank)}, and the leaning"""
    V, S, W, odd = gather(logs); at = {d: [k for k, v in S.items() if v[0] == d] for d in DRAWS}; say("HOW MUCH OF A MAP IS CHANCE (docs/TWIN-TUNING.md 6.109 (4)), out of the bench's own logs: " + ", ".join(f"{d} {'+'.join(at[d]) or 'WANTING'}" for d in DRAWS) + ".")
    bad = odd + [f"no making that says {d}" for d in DRAWS if not at[d]] + [f"{d} made more than once" for d in DRAWS if len(at[d]) > 1]; names = [at[d][0] for d in DRAWS if at[d]]
    if len({S[k][1:] for k in names}) > 1:
        bad.append("the draws were not made with the same other words")
    if bad:
        say("  VOID: " + "; ".join(bad) + ". Nothing is read from the rest, and no other shift stands in."); return {}, "VOID"
    T, late = {}, [k for k in V if k not in names and k in S]; say(f"  the draws in their order: {', '.join(names)}; C = {T_ONE} x s, {LIMIT}; s itself is known only to between 0.66 and 2.04 of itself.")
    for c in sorted({c for v in V.values() for c in v}, key=lambda c: (c != KEY, c)):
        x = [V.get(k, {}).get(c) for k in names]; w = [k for k, v in zip(names, x) if v is None]; p = lambda v: f"{v:,.2f}" if abs(v) < 100 else f"{v:,.0f}"  # noqa: E731
        if w:
            say(f"  {c}: WANTING in {', '.join(w)}: no C."); continue
        m, s, C = chance(x); way = W.get(c, 0); y = np.array(x) * (way or 1); better, level = int((y[1:] > y[0]).sum()), int((y[1:] == y[0]).sum()); T[c] = (m, s, C, better + 1, level); say(f"  {c}{'' if way else ' (neither way is better)'}: " + " ".join(p(v) for v in x) + f"; m {p(m)}, s {p(s)}, C {p(C)} (metre grid's chance only)" + (f"; today is {better + 1} of 8 from the best" + (f", level with {level}" if level else "") if way else ""))
        [say(f"      {k}: {p(V[k][c])}, {V[k][c] - m:+.2f} from m, " + ("within chance" if abs(V[k][c] - m) <= C else "past the metre grid's chance, " + ("no way is better" if not way else "better" if (V[k][c] - m) * way > 0 else "worse"))) for k in late if c in V[k]]
    if KEY not in T:
        say("  LUCKY OR NOT: NOT TOLD, the fused model's false share is wanting."); return T, "NOT TOLD"
    r, lv = T[KEY][3:]; w = "ORDINARY" if lv or 1 < r < 8 else "LUCKY" if r == 1 else "UNLUCKY"; say(f"  TODAY'S MAP BY ITS FALSE SHARE IS {w}" + ("" if w == "ORDINARY" else ", a leaning and no proof: 1 in 8 by chance alone, 1 in 4 if half is the worse") + ". Nothing is mended by it. " + (f"C is {T[KEY][2]:.2f} points: OVER 1.2, so no single map can prove a gain under that; use pairs, (5) d." if T[KEY][2] > 1.2 else f"C is {T[KEY][2]:.2f} points.")); return T, w


# ---------------------------------------------------------------- self-test

def twin_of(d, zones=2):
    """A made-up clean twin with every column shaped as the real file's: ground 40 ft each way with a step of 2 ft across it, one wall; its places TWO numbers a row"""
    import tune_clean as TC
    SQ = TC.SQ; g = dict(ix=np.repeat(np.arange(-30, 30), 60), iz=np.tile(np.arange(-30, 30), 60)); k = len(g["ix"]); z = np.zeros(k); y = np.where(g["ix"] >= 10, 2 * FT, 0.); zone = np.c_[np.floor(g["ix"] * SQ / 8), np.floor(g["iz"] * SQ / 8)].astype(np.int64); F = dict(centre=np.array([[0., 10 * SQ, 3.]]), along=np.array([[1., 0, 0]]), up=np.array([[0, 1., 0]]), normal=np.array([[0, 0, -1.]]), half_l=np.array([10 * SQ]), half_h=np.array([5 * SQ]), nu=np.array([20]), nv=np.array([10]), mark=np.zeros(1, "u1"), judges=np.array([TC.BIT["wall_place"]], np.uint32), fold=np.zeros(1, "u1"), zone=np.zeros((1, 2), np.int64))
    TC.write_clean(f"{d}/clean.npz", dict(g=dict(g, y=y, gx=z, gz=z, lo=y, hi=y, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=np.zeros(k, "u1"), zone=zone if zones == 2 else zone[:, 0]), f=F, c=dict(face=np.zeros(200, int), state=np.full(200, TC.FACE, "u1"), lo=np.zeros(200), hi=np.zeros(200))), dict(v=1)); return TC.Clean(f"{d}/clean.npz")


def selftest(say=print):
    import tempfile

    import tune_dots as TD
    # the formula: two sides of each number, and how often chance alone passes it
    x = np.arange(8.); m, s, C = chance(x); assert abs(m - 3.5) < 1e-12 and abs(s - 2.449489742783178) < 1e-12 and abs(C - 2.01 * s) < 1e-12; assert [gain(v, 10, 1, 1.5) for v in (8.6, 8.4, 9.5)] == ["FAILS", "HOLDS", "FAILS"] and gain(11.6, 10, 1, 1.5, True) == "HOLDS" and [harm(v, 10, 1, .5) for v in (9.4, 10, 10.6, 11.1)] == ["HOLDS", "NOT TOLD", "FAILS", "FAILS"] and harm(9., 10, .5, 2., True) == "HOLDS" and harm(10, 10, 2, .5) == "NOT TOLD" and harm(10.4, 10, .3, .5) == "FAILS" and pairs([-1, -1.1, -.9, -1])[2] == "HOLDS" and pairs([-1, 1.1, -.9, 1])[2] == "FAILS" and pairs([1, 1.1, .9, 1])[2] == "FAILS"
    r = np.random.default_rng(1); y = r.normal(0, 1, (40000, 9)); f = float((y[:, 8] - y[:, :8].mean(1) > T_ONE * y[:, :8].std(1, ddof=1)).mean()); y = r.normal(0, 1, (40000, 4)); g = float((y.mean(1) > T_PAIR * y.std(1, ddof=1) / 2).mean()); assert .045 < f < .055 and .045 < g < .055, (f, g); say(f"  by chance alone a map passes C {100 * f:.1f} times in 100, four pairs {100 * g:.1f}")
    # the table out of logs as they are printed
    def logs(fake, told="7", skip=None, more=""):
        mk, sc, dt = [], [], []; sh = []
        for i, (a, (rt, fl)) in enumerate(zip(DRAWS, fake)):
            if a == skip:
                continue
            mk += [f"2026-12-31T01:02:03.0000000Z == zz{i}", f"MADE WITH: turned back [nothing], on trial [nothing], grids mended [yes], study words [default asked-share tops{' ground-under=' + a if i else ''}], 7 walks", f"  squares stood on, 4,507 by two passes or more, 3,1{i}3 BELIEVED (38%): 2,527 where"] + ([f"  M0 (6.108; built things for the fused model), ground-under={a}, told {told} of 7 walks: the walks' believed ground is the same: HOLDS. Open decks: 361 sq ft in the first map, 151 of them lost, 114 new; solid 10,013 -> 8,17{i} (M8)."] if i else [])
            sc += [f"== zz{i}", f"  THE FUSED MODEL, everything it holds but roofs: 522,522 cells, 1.1% seen by the twin (in 47 zones, 10% of those there): right {rt:,}, FALSE {fl:,} = 13% give or take 5", "  THE LIDAR ALONE, everything it holds but roofs: 517,363 cells: right 2,452, FALSE 718 = 23%", f"    the fused model: June 37.0% (put right 36.6%), a cell off by 1.1 (sure cells only 0.9), 8.{i}% of the lawn off by 3 or more; April 53.1% (put right 53.2%), a cell off by 1.0 (sure), 6.{i}% of the lawn off by 3 or more."]
            if i:
                sh.append(f"WHAT MADE THE FALSE SOLID (a print): zz{i}, set against zz0.\n   M4, THE WALLS: false solid past them 285 -> 27{i} sq ft (5 more at the most); of the squares the twin's walls stand on, solid 123 -> 11{i} (2% lost at the most): FAILS.\n   M5, THE OPEN DECKS: yes by the twin 8, of them lost 7 (2 at the most); false 106 -> 10{i} (not up); yes there now {i}: FAILS.")
        return ["\n".join(mk) + more, "\n".join(sc), "\n".join(dt), *sh]
    fake = [(5040, 691), (5058, 748), (5035, 737), (5041, 700), (5010, 720), (5044, 733), (5050, 712), (5043, 729)]; out = []; T, w = table(logs(fake), out.append); assert w == "LUCKY" and abs(T[KEY][0] - np.mean([100 * b / (a + b) for a, b in fake])) < 1e-9 and T["false solid past walls, sq ft"][3] == 8 and T["solid on true wall, squares"][3] == 1 and T["open deck true, sq ft"][3] == 1 and "solid, sq ft" in T and "ground squares believed" in T and max(map(len, out)) < 890, (w, T, out)
    assert table(logs([fake[1], fake[0], *fake[2:]]), out.append)[1] == "UNLUCKY" and table(logs([fake[3], fake[0], *fake[1:3], *fake[3:7]]), out.append)[1] == "ORDINARY" and table(logs(fake, skip="at57"), out.append) == ({}, "VOID") and "no making that says at57" in out[-1] and table(logs(fake, told="6"), out.append)[1] == "VOID"; L = logs(fake); L[1] = L[1].replace("right 5,010, FALSE 720", "right"); assert table(L, out.append)[1] == "NOT TOLD" and any("fused false: WANTING in zz4" in x for x in out), "a number wanting is said, never filled in"
    late = "\n== zz9\nMADE WITH: turned back [nothing], on trial [nothing], grids mended [yes], study words [default asked-share tops ground-under=sheet], 7 walks\n  3,143 BELIEVED (38%): x"; table(logs(fake, more=late), out.append); assert any("zz9: 3,143" in x and "within chance" in x for x in out), out[-8:]
    # the judge on dots, with a twin shaped as the real one: the heights told better, not at all, the wrong way; the walk's slow difference
    n, W = 30000, 5; M = np.eye(4); a = .5; M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]; M[:3, 3] = 4, 7, 50; r = np.random.default_rng(3); x, z = r.uniform(-7.5, 8.5, n), r.uniform(-7.5, 2.4, n); who = np.repeat(np.arange(W), n // W); true = np.where(x >= 10 * .3048, 2 * FT, 0.); slow = .11 * np.sin(x / 2.5 + who) + .08 * np.cos(z / 3 - who); noise = r.normal(0, .02, n); nw = 4000; wall = np.c_[r.uniform(-2.9, 2.9, nw), r.uniform(1.7, 4.3, nw), 3 + r.normal(0, .05, nw)]

    def made(k, under="", heights="", rough=0., seed=0):
        q = np.random.default_rng(seed); y = true + k * slow + noise + q.normal(0, .01 + rough, n); P = np.r_[np.c_[x, y, z], wall] @ M[:3, :3].T + M[:3, 3] + [0, 0, .7]; return dict(P=P, used=np.r_[np.ones(n), np.full(nw, 2)], share=np.full(n + nw, .9), kind=np.zeros(n + nw), walks=[(f"w{i}", n // W + (nw if i == W - 1 else 0)) for i in range(W)], under=under, heights=heights)
    with tempfile.TemporaryDirectory() as d:
        for zones in (2, 1):
            tw = twin_of(d, zones); put = lambda nm, D: (nm, D, (H := TD.held(tw, M, D)), TD.told(nm, D, H, lambda *_: None))  # noqa: E731
            eight = [put(f"z{i}", made(1, "" if i == 0 else a_, seed=i)) for i, a_ in enumerate(DRAWS)]; arms = [put("own", made(.2, heights="own-heights")), put("null", made(1.8, heights="own-heights=against")), put("one", made(.8, heights="own-heights=one"))]; out = []; O = by_the_twin(eight + arms, tw, M, out.append); w = O["own"]; assert w["B1"] == w["B3"] == w["B4"] == w["B6"] == w["B7"] == "HOLDS" and w["B2"] in ("HOLDS", "NOT TOLD") and max(map(len, out)) < 890, (O, max(out, key=len))
            if zones == 1:
                break
            [say("    |" + v[:300]) for v in out[1:2] + out[-1:]]; assert O["null"]["B1"] == "FAILS" and any("step of 1 ft or more" in v and not re.search(r"\(0\); how far", v) for v in out), out[1]
            D = made(.2, heights="own-heights"); D["P"][:n // 20, 2] += 9; v = by_the_twin(eight + [put("own", D)], tw, M, out.append); assert v["own"]["B1"] == "FAILS" and "+5.0% fewer dots" in out[-3], ("dots pushed out of the twin's reach are no gain", out[-4:])
            v = by_the_twin(eight + arms[:1] + [put("null", made(1, heights="own-heights=against"))], tw, M, out.append); assert v["own"]["B6"] == "VOID" and by_the_twin(eight[:3] + arms, tw, M, out.append) == {} and by_the_twin([eight[1], *eight[1:], arms[0]], tw, M, out.append) == {} and "NOT TOLD" in out[-1] and by_the_twin(eight[:1], tw, M, out.append) == {}
            v = by_the_twin(eight + [arms[0], put("one", made(.2, heights="own-heights=one")), arms[1]], tw, M, out.append); assert v["own"]["B7"] == "FAILS" and "the arm judged on one" in out[-1], out[-1]
            # thin things: 600 stand clear of the ground; a map that lost some and won as many is no worse, one that only lost is
            k = 600; tx = np.c_[r.uniform(-7, -4, k), r.uniform(.8, 1.6, k), r.uniform(-7, -2, k)]; tx = tx[np.unique(np.floor(tx / (4 * .0254)), axis=0, return_index=True)[1]]; tx = tx[np.linspace(0, len(tx) - 1, 500).astype(int)]

            def thin(on, heights=""):
                D = made(1, heights=heights); P = tx[on] @ M[:3, :3].T + M[:3, 3] + [0, 0, .7]; j = len(P); return dict(D, P=np.r_[D["P"], P], used=np.r_[D["used"], np.zeros(j)], share=np.r_[D["share"], np.full(j, .9)], kind=np.r_[D["kind"], np.full(j, 6)])
            i = np.arange(500); far = tx[:, 2] < -4.5; L = [put("a", thin(~far | (i % 2 == 0))), put("b", thin(~far | (i % 2 == 1), "own-heights")), put("c", thin(~far & (i % 3 > 0), "own-heights"))]; v = thin_both(L, tw, M, tx, out.append); assert (v["b"]["B5"], v["c"]["B5"]) == ("HOLDS", "FAILS") and thin_both(L, tw, M, tx[:100], out.append)["b"]["B5"] == "NOT TOLD" and max(map(len, out)) < 890, (v, out[-6:])
    say("own_heights_judge selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif sys.argv[1:2] == ["table"] and len(sys.argv) > 2:
        table([open(f, errors="replace").read() for f in sys.argv[2:]])
    else:
        raise SystemExit(__doc__)
