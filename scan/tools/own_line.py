#!/usr/bin/env python3
"""HOW A DOT STANDS ON ITS OWN LINE OF SIGHT (core session, 2027-01-01; docs/TWIN-TUNING.md 6.115: every number here is fixed there, before any run on a lot). Study word `own-line` of surfaces.py, OFF.

A depth's error runs along the line from the camera to what it saw, so the haze before and behind a wall lies on the same lines as the wall. A dot of ground or built is drawn strongly only if it stands at least HALF as well as the best place on its own line; else small and faint. Ground is weighed
against ground, built against built; trees, plants and the rest are as today. Nothing is dropped, moved or renamed; no lidar, no twin and no picture is read. What one walk alone saw with its raw depth is not held to half a voice where it stands itself: a fence nobody else looked at
is not made faint by a wall behind it that others bore out.

  levels(...)     the rule: what the map's making and the judge both call, with the numbers the finished file holds (whole centimetres, two hundredths of a share, tenths of a metre), so that both get the same answer for every dot
  of_walks(...)   what surfaces.py's write_cloud calls: a byte a dot, 0 faint, 1 half way, 2 full, 3 not asked
  judge(...)      the marks V, L1 to L5 and the two nulls against the clean twin, called by tune_dots.py. The twin judges, no map reads it
  its self-test, on made-up yards, is own_line_yard.py beside it
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IN_CM, FT_CM = 2.54, 30.48
SIDE, WIDE, REACH = 4.5, 6., 36.      # inches: to the side of the line; the place a dot stands in, along it; how far before and behind
STEP = 1.5                            # inches: the line is counted in pieces of this, so a place is four of them
HALF = 2                              # a dot stands if this many times what is here is no less than the best place on its line
NEAR10 = 30                           # tenths of a metre: a raw look from no farther (10 ft) is never made faint by its strength
NOBODY = 100                          # two hundredths: the worth, as a witness AGAINST another place, of a dot nobody else looked at; and the share from which a dot is borne out
WHOLE = 200                           # the worth, FOR the place it stands in, of a raw look nobody else had a word on (filled depth keeps a half)
LIGHT = (.28, 1.9 ** 2 * .62, 9.)     # what a faint, a half way and a full dot give the eye from near: the page's own sizes, squared, and colours (together-view.js)
SPELLS = 100_000                      # the numbers a walk has for its 10 s; the first is "not known"
_K = None


def kernel():
    """The loop, compiled once a run (numba is asked for here, not when the file is read)"""
    global _K
    if _K is not None:
        return _K
    import numba as nb
    from one_surface import GRID
    G, MID = GRID * 100, int(round(WIDE / STEP))

    @nb.njit(nogil=True, cache=False)
    def _K(i0, i1, P, U, W, own, spell, g, nx, ny, col, kz, reach, here, rival):
        side, step = SIDE * IN_CM, STEP * IN_CM; nb_ = int(round(2 * reach / STEP)); reach = reach * IN_CM; R = np.sqrt(side * side + reach * reach) + .1; hd = .7072 * G + .1; A, B = np.zeros(nb_, np.int64), np.zeros(nb_, np.int64)
        for i in range(i0, i1):
            u0, u1, u2 = U[i, 0], U[i, 1], U[i, 2]
            if u0 == 0 and u1 == 0 and u2 == 0:      # (no camera: no line, and so no word)
                continue
            A[:] = 0; B[:] = 0; x, y, z = P[i, 0], P[i, 1], P[i, 2]; uh = np.sqrt(u0 * u0 + u1 * u1)
            a0, a1 = max(0, int(np.floor((x - R - g[0]) / G))), min(nx - 1, int(np.floor((x + R - g[0]) / G))); b0, b1 = max(0, int(np.floor((y - R - g[1]) / G))), min(ny - 1, int(np.floor((y + R - g[1]) / G)))
            for a in range(a0, a1 + 1):
                for b in range(b0, b1 + 1):
                    lo, e = col[a * ny + b], col[a * ny + b + 1]
                    if lo == e:
                        continue
                    z0, z1 = -R, R                   # (what of this upright column the line's tube can touch: the rest is not looked at)
                    if uh > .2:
                        cx, cy = g[0] + (a + .5) * G - x, g[1] + (b + .5) * G - y
                        if abs(cx * u1 - cy * u0) > (side + hd) * uh:
                            continue
                        s = (cx * u0 + cy * u1) / uh; more = (side + hd * abs(u2)) / uh + .1; z0, z1 = max(z0, s * u2 / uh - more), min(z1, s * u2 / uh + more)
                    k0, k1 = int(np.floor((z + z0 - g[2]) / G)) - 1, int(np.floor((z + z1 - g[2]) / G)) + 1; h_ = e
                    while lo < h_:
                        m = (lo + h_) >> 1
                        if kz[m] < k0:
                            lo = m + 1
                        else:
                            h_ = m
                    j = lo
                    while j < e and kz[j] <= k1:
                        d0, d1, d2 = P[j, 0] - x, P[j, 1] - y, P[j, 2] - z; h = d0 * u0 + d1 * u1 + d2 * u2
                        if d0 * d0 + d1 * d1 + d2 * d2 - h * h < side * side:
                            t = int(np.floor(h / step)) + nb_ // 2
                            if 0 <= t < nb_:
                                A[t] += own[j]
                                if spell[j] != spell[i]:
                                    B[t] += W[j]
                        j += 1
            m = nb_ // 2 - MID // 2; here[i] = A[m:m + MID].sum(); best = 0; s_ = 0      # (the 6 in about the dot; and every 6 in of its line, the dots of its own 10 s left out)
            for t in range(nb_):
                s_ += B[t]
                if t >= MID:
                    s_ -= B[t - MID]
                best = max(best, s_)
            rival[i] = best
    return _K


def levels(P, cam, used, share, fill, rng, spell, turned="", reach=REACH):
    """P: the dots' places, m, from the file's own middle; cam: the camera from each dot, m; share: of the other looks that agree, NaN where nobody looked; fill: its depth was filled in; rng: how far its camera stood, m; spell: which 10 s of which walk.
    turned, a line that is not the sight's (the nulls): "along", upright for built and level for ground, so that it lies along a wall or a lawn and never leads from haze to the thing; "level", level and square to the sight, which a wall seen slantwise crosses all the same -> how strong each stands, 0 to 1, and its level: 0 faint, 1 half way, 2 full, 3 not asked"""
    from one_surface import grid, shared
    X, C = np.round(np.asarray(P, float) * 100), np.round(np.asarray(cam, float) * 100); used = np.asarray(used); n = len(X); none = np.isnan(share); s = np.where(none, NOBODY, np.round(np.nan_to_num(share) * 200)).astype(np.int64); spell = np.asarray(spell, np.int64)
    raw = ~(np.asarray(fill) > 0); own = np.where(none & raw, WHOLE, s).astype(np.int64)
    against = np.where(spell % SPELLS == 0, 0, s)      # (4c): of a picture asked.py does not hear (its depth put back at a wrong moment, or a part of the walk nothing tied) a dot counts for the place it stands in and against no other
    weak = ~none & (s < NOBODY); near = raw & (np.round(np.asarray(rng, float) * 10) <= NEAR10); strong, lev = np.ones(n, np.float32), np.full(n, 3, np.uint8)
    U = np.c_[-C[:, 1], C[:, 0], 0 * C[:, 0]] if turned else C
    if turned == "along":
        U = np.where((used != 1)[:, None] & (C != 0).any(1)[:, None], [0., 0., 1.], U)
    r = np.sqrt((U * U).sum(1)); U = U / np.where(r > 0, r, 1)[:, None]; K = kernel()
    for z in (0, 1):
        k = np.flatnonzero(used == 1 if z == 0 else (used == 2) | (used == 3))
        if not len(k):
            continue
        o, (g, nx, ny, col, kz) = grid(X[k] / 100); k = k[o]; here, rival = np.zeros(len(k), np.int64), np.zeros(len(k), np.int64); shared(K, len(k), X[k], U[k], against[k], own[k], spell[k], g * 100, nx, ny, col, kz, float(reach), here, rival)
        best = np.maximum(here, rival); strong[k] = np.where(best > 0, here / np.maximum(best, 1), 1.); stands = ~weak[k] & ((HALF * here >= rival) | near[k]); lev[k] = np.where(~stands, 0, np.where(none[k], 1, 2))      # (one nobody else looked at stays half way, as today: no dot is ever drawn stronger than it was)
    return strong, lev


def poorest(was, now, sort, share, fill, rng, seed=1):
    """A rule that knows no line: as many of today's strong dots made faint as `now` makes, by sort, the poorest looks first: nobody else looked, then filled depth, then the farthest. What it gains, the line need not be thanked for"""
    k, lot = was.copy(), np.random.default_rng(seed).random(len(was))
    for z in (0, 1):
        i = np.flatnonzero(was & (sort == z)); k[i[np.lexsort((lot[i], -np.asarray(rng, float)[i], ~(np.asarray(fill)[i] > 0), ~np.isnan(share[i])))][:int((was & ~now & (sort == z)).sum())]] = False
    return k


def today(used, share):
    """The same three levels as the page draws them without the word"""
    used = np.asarray(used); none = np.isnan(share); return np.where((used < 1) | (used > 3), 3, np.where(none, 1, np.where(np.round(np.nan_to_num(share) * 200) < NOBODY, 0, 2))).astype(np.uint8)


def spells(walk, spell):
    """One number a 10 s of a walk; the ones not known are one of their walk's"""
    return np.asarray(walk, np.int64) * SPELLS + np.asarray(spell, np.int64) + 1


def table(used, a, b):
    """The dots by sort and level, in one drawing and another -> words, and the numbers"""
    used = np.asarray(used); N = {nm: [np.bincount(v[k], minlength=4)[:3].tolist() for v in (a, b)] for nm, k in (("ground", used == 1), ("built", (used == 2) | (used == 3)))}; t = lambda v: " / ".join(f"{x:,}" for x in v)  # noqa: E731
    return "; ".join(f"{nm} faint / half way / full {t(p)} to {t(q)}" for nm, (p, q) in N.items()), N


def of_walks(walks, pos, used, share, say):
    """What surfaces.py's write_cloud calls once the file's places are settled. pos: whole centimetres, as the file holds them -> a byte a dot. Reads and changes nothing of what it is given"""
    from one_surface import looks_kept
    t = time.time()
    if share is None:
        raise ValueError("the points were not asked of the other looks (the word asked-share)")
    L = looks_kept(walks); pos = np.asarray(pos).reshape(-1, 3); assert len(pos) == len(used) == len(share) == len(L["look_cam"]), "the dots are not the walks'"
    _, v = levels(pos / 100., L["look_cam"] / 100., used, share, L["look_fill"], L["look_range"] / 10., spells(np.repeat(np.arange(len(walks)), [len(w["e"]) for w in walks]), L["look_spell"]))
    say(f"ITS OWN LINE: how each dot stands on its own line of sight (docs/TWIN-TUNING.md 6.115), of {len(v):,} dots: {table(used, today(used, share), v)[0]}; nothing dropped or moved, {int((v == 3).sum()):,} not asked. {time.time() - t:.0f} s."); return v


# ---- THE JUDGE (docs/TWIN-TUNING.md 6.115 (4): every number here is fixed there, before any run). The twin judges; no map reads it ----

LEAST = dict(feet=300, dots=5000, walls=10, cover=200, boxes=300, in_a_foot=5)
ASKS = dict(thin=.80, near=.85, middle=1.10, wall_in=.5, cover=.97, things=.95, things_floor=.85, over=1.25)
P3 = lambda v: " / ".join(f"{x:.1f}" for x in v)  # noqa: E731


def feet(sq, off):
    """Of each square foot with 5 dots or more: which, its middle and how thick its dots lie, 10th to 90th, in inches"""
    if not len(sq):
        return np.zeros(0, int), np.zeros(0), np.zeros(0)
    o = np.lexsort((off, sq)); u, st, n = np.unique(sq[o], return_index=True, return_counts=True); x = off[o]; at = lambda p: x[st + np.round(p * (n - 1)).astype(int)]; k = n >= LEAST["in_a_foot"]; return u[k], at(.5)[k], (at(.9) - at(.1))[k]  # noqa: E731


def drawn(T, M, D, strong):
    """A set of strong dots of ground and built by its own middles (tune_dots.held) -> by kind: its rows in the file, how far off, signed and not, its square foot and its piece; and what was taken out"""
    import tune_dots as TD
    i = np.flatnonzero(strong & (D["used"] >= 1) & (D["used"] <= 3)); H = TD.held(T, M, dict(P=D["P"][i], used=D["used"][i])); a = H["at"]
    return dict(walls=(i[H["walls"][0]], H["walls"][1], a["wall_off"], a["wall_sq"], a["wall"]), ground=(i[H["ground"][0]], H["ground"][1], a["ground_off"], a["tile_sq"], a["tile_key"][a["tile"]] if len(H["ground"][0]) else a["tile"]), at=a)


def thinner(a, b, z="walls"):
    """-> the middle thickness in a and in b, the middles of a square foot at 80, and of how many square feet with 5 strong dots in both"""
    (u, m, t), (v, p, q) = (feet(x[z][3], x[z][2]) for x in (a, b)); _, i, j = np.intersect1d(u, v, return_indices=True)
    return (float(np.median(t[i])), float(np.median(q[j])), *(float(np.percentile(np.abs(x), 80)) for x in (m[i], p[j])), len(i)) if len(i) else (0., 0., 0., 0., 0)


def off_by(a, b, z="walls"):
    """tune_dots.nearer over two drawings, and how many dots of each"""
    import tune_dots as TD
    x, y = a[z], b[z]; n, m = len(x[0]), len(y[0])
    return (*TD.nearer(np.r_[x[1], y[1]], np.unique(np.r_[x[4], y[4]], return_inverse=True)[1].ravel(), np.r_[np.ones(n, bool), np.zeros(m, bool)], np.r_[np.zeros(n, bool), np.ones(m, bool)]), n, m) if min(n, m) >= 50 else None


def first_two(a, b):
    """L1 and L2 of a drawing b beside a -> the words, and the numbers"""
    from tune_dots import word
    t, n = thinner(a, b), off_by(a, b); l1 = word(t[1] <= ASKS["thin"] * t[0], t[4] >= LEAST["feet"]); l2 = "NOT TOLD" if n is None else word(n[1][1] <= ASKS["near"] * n[0][1] and n[1][0] <= n[0][0] and n[1][2] <= n[0][2] and n[2] < 1, n[5] >= LEAST["dots"] and n[3] >= LEAST["walls"]); return l1, l2, t, n


def own_middles(a, b):
    """The walls' own middles, how far off the twin at 50 and 80, in, in two drawings, over the walls with 50 dots in both"""
    q = []
    for x in (a, b):
        u, i, c = np.unique(x["at"]["wall"], return_index=True, return_counts=True); q.append({int(k): abs(float(m)) / .0254 for k, m, n in zip(u, x["at"]["wall_mid"][i], c) if n >= 50})
    k = sorted(q[0].keys() & q[1].keys()); return [np.percentile([v[j] for j in k], (50, 80)) if k else np.zeros(2) for v in q], len(k)


def near_to(X, P, r=6 * .0254):
    from scipy.spatial import cKDTree
    return np.isfinite(cKDTree(X).query(P, distance_upper_bound=r, workers=-1)[0]) if len(X) and len(P) else np.zeros(len(P), bool)


def strongly(D, lev):
    """The dots drawn full or half way; those the rule does not ask, as today"""
    return np.where(lev < 3, lev > 0, np.isnan(D["share"]) | (np.nan_to_num(D["share"]) >= .5))


def marks(D, T, M, was, now, say, stands=None, others=()):
    """L1 to L5 of a drawing against today's -> {mark: word}, and the numbers what follows is read from. others: (name, its strong dots), told beside L5 and the cover"""
    from tune_clean import FACE, PHANTOM, SQ, place_of
    from tune_dots import bare_words, laid, thin_things, word
    O, N = {}, {}; a, b = drawn(T, M, D, was), drawn(T, M, D, now); O["L1"], O["L2"], t, n = first_two(a, b); N["today"], N["trial"] = a, b
    say(f"L1, WALLS THINNER: the strong dots of a square foot of wall, 10th to 90th in 100, the middle square: today {t[0]:.1f} in, the trial {t[1]:.1f}, {t[1] / max(t[0], 1e-9):.2f} of it ({ASKS['thin']:.2f} at most; {t[4]:,} sq ft with 5 strong dots in both, {LEAST['feet']} asked): {O['L1']}.")
    say("L2, WALLS NEARER: too few. NOT TOLD" if n is None else f"L2, WALLS NEARER: the strong dots off the twin's walls at 50 / 80 / 95 in 100, in: today {P3(n[0])} ({n[4]:,}), the trial {P3(n[1])} ({n[5]:,}, {n[3]} walls with 50); at 80 {n[1][1] / max(n[0][1], 1e-9):.2f} of today's ({ASKS['near']:.2f} at most, no farther at 50 or 95), at the bad end of 400 drawings of the walls {n[2]:.2f} (under 1): {O['L2']}.")
    g, ng = thinner(a, b, "ground"), off_by(a, b, "ground"); (m0, m1), nw = own_middles(a, b); far = lambda p, q: q / p if p > 0 else 1. if q <= 0 else 9.  # noqa: E731
    R = dict(wall_foot=far(t[2], t[3]), ground_foot=far(g[2], g[3]), ground_80=far(ng[0][1], ng[1][1]) if ng else 9., walls_own=max((far(p, q) for p, q in zip(m0, m1) if q - p > ASKS["wall_in"]), default=1.)); N["over"] = max(R.values()); enough = min(t[4], g[4]) >= LEAST["feet"] and ng is not None and nw >= LEAST["walls"]
    O["L3"] = word(R["wall_foot"] <= ASKS["middle"] and R["ground_foot"] <= ASKS["middle"] and R["ground_80"] <= 1 and (m1 <= m0 + ASKS["wall_in"]).all(), enough)
    say(f"L3, NOTHING WORSE: the middle of a square foot at 80 in 100, today and the trial, in: wall {t[2]:.1f} and {t[3]:.1f}, ground {g[2]:.1f} and {g[3]:.1f} ({g[4]:,} sq ft; a tenth farther at most, each); ground dots at 50 / 80 / 95 " + ("too few" if ng is None else f"{P3(ng[0])} and {P3(ng[1])} (no farther at 80)") + f"; the walls' own middles off the twin at 50 / 80 {P3(m0)} and {P3(m1)} ({nw} walls; {ASKS['wall_in']} in farther at most): {O['L3']}. Ground's thickness, in no rule: {g[0]:.1f} to {g[1]:.1f}.")
    sort = np.where(D["used"] == 1, 0, np.where((D["used"] == 2) | (D["used"] == 3), 1, 9)); X = laid(D, M, a["at"]); N["X"], N["sort"] = X, sort; c = [(nm, *bare_words(T, X, sort, was, k, a["at"], FACE, PHANTOM, SQ, place_of)) for nm, k in (("the trial", now), *others)]; w = c[0][1]; O["L4"] = "FAILS" if "FAILS" in w else "NOT TOLD" if "NOT TOLD" in w else "HOLDS"
    say("L4, COVER, a floor and no evidence: the twin's square feet with a strong dot of their own sort within 1 ft today that keep one: " + "; ".join(f"{nm} {' and '.join(b_)}" for nm, _, b_ in c) + f" (97% of {LEAST['cover']}, each): {O['L4']}.")
    if stands is None:
        return O, N
    B = thin_things(T, stands); asked = sort < 9; B = B[near_to(X[was & asked], B) & ~near_to(X[was & ~asked], B)] if len(B) else B; kept = {nm: float(near_to(X[k & asked], B).mean()) if len(B) else 0. for nm, k in (("the trial", now), *others)}; N["things"] = kept["the trial"]; O["L5"] = word(kept["the trial"] >= ASKS["things"], len(B) >= LEAST["boxes"])
    say(f"L5, THIN THINGS: 4 in boxes with a sure matched point, 1.25 ft up or more, off walls, decks, ground and trunks, whose strong dots within 6 in today are all ground or built: {len(B):,}; that keep a strong dot: " + ", ".join(f"{nm} {100 * v:.1f}%" for nm, v in kept.items()) + f" (the trial 95% of {LEAST['boxes']}; under 85% it is not shown): {O['L5']}."); return O, N


def looks_right(D, S):
    """V: are the looks this file's, and how many of the dots that are asked have a camera and a spell -> word, words"""
    n = len(D["P"]); missing = [k for k in ("look_range", "look_fill", "look_spell", "look_cam") if k not in S]
    if missing:
        return "FAILS", "the map holds no look of its dots (made before 6.114)"
    counts = {len(S[k]) for k in ("look_range", "look_fill", "look_spell", "look_cam")} | {len(D["share"])} | ({json.loads(str(S["said"]))["n"]} if "said" in S else set())
    if counts != {n}:
        return "FAILS", "share, looks and dots are not of one file"
    k = (D["used"] >= 1) & (D["used"] <= 3); c = (S["look_cam"] != 0).any(1); part = float(c[k].mean()) if k.any() else 0.; no = k & (S["look_spell"] < 0); f = S["look_fill"] > 0
    return "HOLDS" if part >= .99 else "FAILS", (f"{n:,} dots, shares and looks; {100 * part:.1f}% of the {int(k.sum()):,} asked have a camera (99); {100 * no.sum() / max(1, k.sum()):.1f}% are of pictures whose depth is no witness in asked.py either, and speak against no other place (4c): "
                                                f"ground {int((no & (D['used'] == 1)).sum()):,}, built {int((no & (D['used'] > 1)).sum()):,}, {100 * f[no].mean() if no.any() else 0:.0f}% filled (the rest {100 * f[k & ~no].mean() if (k & ~no).any() else 0:.0f}%)")


def judge(nm, D, S, T, M, A, stands, say=print):
    """6.115 (4) on one kept map, before anything is made: today's strong dots, the trial's, the two nulls, and what is told beside them -> {mark: word}, and what follows"""
    import tune_dots as TD
    from one_surface import in_lines
    tell = lambda v: [say(f"  {nm}: OWN LINE, {x}") for x in in_lines(v, 850 - len(nm))]; t0 = time.time(); O = {}  # noqa: E731
    O["V"], v = looks_right(D, S); tell(f"V, one file: {v}: {O['V']}.")
    if O["V"] != "HOLDS":
        tell("WHAT FOLLOWS: nothing is read."); O["next"] = "NOTHING READ"; return O
    who = np.repeat(np.arange(len(D["walks"])), [k for _, k in D["walks"]]); P = D["P"] - [*D["mid"], 0]; rng = S["look_range"] / 10.; a = (P, S["look_cam"] / 100., D["used"], D["share"], S["look_fill"], rng, spells(who, S["look_spell"])); t1 = time.time(); lev = levels(*a)[1]; t1 = time.time() - t1; old = today(D["used"], D["share"]); was, now = strongly(D, old), strongly(D, lev)
    tell(f"the levels: {table(D['used'], old, lev)[0]}; {t1:.0f} s." + ("" if D.get("line") is None else f" The file's own levels differ from these on {int((D['line'] != lev).sum()):,} dots."))
    sort = np.where(D["used"] == 1, 0, np.where((D["used"] == 2) | (D["used"] == 3), 1, 9)); lot = []
    for seed in (1, 2, 3):
        r = np.random.default_rng(seed); k = was.copy()
        for z in (0, 1):
            i = np.flatnonzero(was & (sort == z)); k[r.permutation(i)[:int((was & ~now & (sort == z)).sum())]] = False
        lot.append(k)
    quiet = was & ~TD.quiet(D["P"], sort, D["used"], D["share"]); poor = poorest(was, now, sort, D["share"], S["look_fill"], rng); L, N = marks(D, T, M, was, now, tell, stands, (("by lot", lot[0]), ("the poorest looks", poor), ("neighbours alone (G26)", quiet))); O.update(L); base = N["today"]
    nulls = [(f"N1, AS MANY BY LOT, drawing {i + 1}", k) for i, k in enumerate(lot)] + [("N2, THE LINE LAID ALONG THE WALL, UPRIGHT", strongly(D, levels(*a, turned="along")[1]))]; gone = set()
    say_ = lambda t, n: f"thick {t[0]:.1f} to {t[1]:.1f} in ({t[1] / max(t[0], 1e-9):.2f}), " + ("dots off: too few" if n is None else f"dots at 80 {n[0][1]:.1f} to {n[1][1]:.1f} ({n[1][1] / max(n[0][1], 1e-9):.2f})")  # noqa: E731
    for w, k in nulls:
        l1, l2, t, n = first_two(base, drawn(T, M, D, k)); gone |= {m for m, v in (("L1", l1), ("L2", l2)) if v == "HOLDS"}; tell(f"{w}: {say_(t, n)}: it {'PASSES' if l1 == 'HOLDS' else 'does not pass'} L1 and {'PASSES' if l2 == 'HOLDS' else 'does not pass'} L2.")
    for m in sorted(gone):
        tell(f"{m} PROVES NOTHING: a null passes it too. It is struck."); O[m] = "STRUCK"
    # in no rule
    for w, k in (("AS MANY, THE POOREST LOOKS, which knows no line (what it gains is not the line's)", poor), ("neighbours alone (G26)", quiet), ("the line level and square to the sight, which a wall seen slantwise crosses too", strongly(D, levels(*a, turned="level")[1])), ("a reach of 60 in", strongly(D, levels(*a, reach=60.)[1])), ("the full ones alone", np.where(lev < 3, lev == 2, was))):
        l1, l2, t, n = first_two(base, drawn(T, M, D, k)); tell(f"in no rule: {w}: {say_(t, n)}; L1 {l1}, L2 {l2}.")
    newest = max(range(len(D["walks"])), key=lambda j: D["walks"][j][0], default=-1); none = np.isnan(D["share"]); three = lambda e: P3(np.percentile(e, (50, 80, 95))) + f" ({len(e):,})" if len(e) >= 50 else "too few"  # noqa: E731
    tell("in no rule: walls off the twin's at 50 / 80 / 95, today and the trial: " + "; ".join(f"{w} {three(N['today']['walls'][1][k[N['today']['walls'][0]]])} and {three(N['trial']['walls'][1][k[N['trial']['walls'][0]]])}" for w, k in (("the newest walk alone", who == newest), ("nobody else looked", none), ("borne out", ~none))) + ".")
    lost = was & ~now; mid = (S["look_fill"] == 0) & (S["look_range"] > NEAR10) & (S["look_range"] <= 40); there = np.zeros(len(was), bool); there[np.r_[N["today"]["walls"][0], N["today"]["ground"][0]]] = True
    tell(f"in no rule: of {int((was & mid & (sort < 9)).sum()):,} strong dots by a raw look from 10 to 13 ft {int((lost & mid).sum()):,} went faint. Of the {int(lost.sum()):,} that went faint {int((lost & ~there).sum()):,} lie where the clean twin has no wall and no ground: NOT KNOWN, and never counted false.")
    alone = (sort == 1) & none & (S["look_fill"] == 0); c = np.floor(P / .3048).astype(np.int64) + (1 << 20); c = (c[:, 0] << 42) | (c[:, 1] << 21) | c[:, 2]; u, n_ = np.unique(c[was & alone], return_counts=True); u = u[n_ >= 3]; keeps = np.isin(u, c[now & (sort == 1)])
    tell(f"in no rule, WHAT ONE WALK ALONE SAW: of {int((was & alone).sum()):,} strong built dots by a raw look that nobody else had a word on {int((lost & alone).sum()):,} went faint; of the {len(u):,} 1 ft cubes with three or more of them {int((~keeps).sum()):,} have no strong built dot left.")
    a_ = drawn(T, M, D, np.ones(len(was), bool)); glow = []
    for z, far in (("walls", 12), ("ground", 6)):
        i, e = a_[z][:2]; glow.append(f"{z} " + " to ".join("none" if not len(i) else f"{100 * (w_ := np.array(LIGHT)[v[i]])[e > far].sum() / w_.sum():.0f}%" for v in (old, lev)) + f" from dots over {far} in off")
    tell("in no rule, WHAT THE EYE GETS from near, each dot by its size and its colour as the page draws it, the faint ones too, of the light within reach of the thing: " + "; ".join(glow) + ".")
    near = []
    for w, k in (("today", was), ("the trial", now)):
        i = np.flatnonzero(k & (sort < 9)); i = np.sort(np.random.default_rng(1).permutation(i)[:300_000]); i = i[~TD.closed(N["X"][i], .1524)]; s = TD.stand(N["X"][i], A, .1525); near.append(f"{w} {100 * (s == 1).sum() / max(1, (s > 0).sum()):.1f}% of {int((s > 0).sum()):,}")
    tell("in no rule: strong dots within 6 in of anything the twin saw stand, of those it can judge: " + ", ".join(near) + "."); O["next"], why = follows(O, N)
    _, _, t, n = first_two(drawn(T, M, D, poor), N["trial"]); O["line"] = "NOT TOLD" if n is None or t[4] < LEAST["feet"] else "HELPS" if t[1] < t[0] and n[1][1] < n[0][1] else "NOT SHOWN TO HELP"
    tell(f"THE LINE ITSELF, in no rule: by it and by as many of the poorest looks, a square foot of wall is {t[1]:.1f} and {t[0]:.1f} in thick" + ("" if n is None else f", the dots {n[1][1]:.1f} and {n[0][1]:.1f} off at 80") + f": {O['line']} (it helps if both are less).")
    tell("THE WORDS: " + ", ".join(f"{k} {O[k]}" for k in ("V", "L1", "L2", "L3", "L4", "L5")) + f". WHAT FOLLOWS (6.115 (4)): {why}. {time.time() - t0:.0f} s."); return O


def follows(O, N):
    """The table of 6.115 (4), read out -> a word, and what it means"""
    two = [O[k] == "HOLDS" for k in ("L1", "L2")]; miss = [k for k in ("L3", "L4", "L5") if O[k] != "HOLDS"]; and_ = f"; {', '.join(miss)} {'does' if len(miss) == 1 else 'do'} not hold, and the owner is told so with the link" if miss else ""
    if O["L1"] == O["L2"] == "STRUCK":
        return "NOTHING", "both marks are struck: nothing follows from them, and it is not made"
    if not any(two) and "NOT TOLD" in (O["L1"], O["L2"]):
        return "NOT TOLD", "too little to say: it is not made, and no row is closed by it"
    if not any(two):
        return "NOT MADE", "neither L1 nor L2 holds: it is not made, and G26's row is closed with these numbers"
    if O["L5"] == "FAILS" and N.get("things", 1.) < ASKS["things_floor"] or O["L3"] == "FAILS" and N["over"] > ASKS["over"]:
        return "NOT SHOWN", "L1 or L2 holds, but " + ("it hides thin things (L5 under 85%)" if O["L5"] == "FAILS" and N.get("things", 1.) < ASKS["things_floor"] else "it is thin and wrong (L3 over by a quarter)") + ": it is not shown"
    return ("GOES", "L1 and L2 hold: it is made, and then the owner's eyes" + and_) if all(two) else ("ONE HOLDS", f"{'L1' if two[0] else 'L2'} alone holds: it is made and shown, and that is told" + and_)


def by_the_file(nm, D, T, M, say=print):
    """The plain task `dots` on a map that carries the levels already: L1 to L4 by what the file says. The nulls and the thin things want each dot's own look and the air (surface=yes), so no word follows here"""
    from one_surface import in_lines
    tell = lambda v: [say(f"  {nm}: OWN LINE, by the file's own levels, {x}") for x in in_lines(v, 820 - len(nm))]; old = today(D["used"], D["share"]); tell(f"the levels: {table(D['used'], old, D['line'])[0]}."); O, _ = marks(D, T, M, strongly(D, old), strongly(D, D["line"]), tell); tell("no null was asked here, so no word of these decides anything."); return O


def judged(f, say=print):
    """Runs one of the two, and if it falls says so in one line, a number alone: what was printed before it stands"""
    sys.stdout.flush()
    try:
        return f()
    except Exception as e_:  # noqa: BLE001
        from tune_dots import line_of
        say(f"  6.115: not done ({type(e_).__name__}, line {line_of(e_)}). NOT TOLD"); return None
