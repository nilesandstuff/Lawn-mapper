#!/usr/bin/env python3
"""
A SLOPE TAKEN FOR A STEP (core session, 2026-12-31; docs/TWIN-TUNING.md 6.107). The map takes an open deck off where the walks saw the ground down through its boards' height, but not where "the walks' own ground stands a deck's height over the yard beside it"
(cloud_study.ground_step: a walk that took a deck's boards for its ground). That holds a square against the plain mean of the yard within 10 ft, and beside a house on a slope plain ground stands feet over that mean. The study word `step-tilt` of surfaces.py, OFF, holds it against the yard AS IT SLOPES. Nothing of the lidar's and nothing of the twin's is read here.

  the yard      a plane through one walk's own ground on the yard's squares within 10 ft, its lean starting from level: what the squares do not tell (they lie in a line, or are few) stays in the doubt
  from its edge to the square nobody can say from the yard how the ground runs: it leans on as the yard does, or as that walk's ground does round the square itself (level, where that is no even sheet: boards are level, a lawn that goes on is not; and never climbing more than the yard does, for a walk that slid up onto the boards climbs too)
  none          by BOTH ways the square stands less than half the boards' height over (8 in at the least), the doubt added, and the yard without its 4 ft next to the structures calls no step there or close by (walk()). step: by both that much or more, the doubt taken off. Else it cannot tell
  Only `none` does anything: a square seen through, spared by today's test alone and made by no cells of the walks' own, is no deck. The rest is as today's test has it

  walk(...)         one walk, some squares, and its words; vote(...): what the walks say together
  ask(S)            what surfaces.py calls beside today's test -> `free`, the squares that are no deck, and what is told of all of them; it prints
  dump(J)           what tune_tops.py puts beside the map, tilt_*
  against(a, b)     O0 and O3 of the pass rules: two made maps' folders, the second with the word -> (word, word, line)
  python -I scan/tools/step_tilt_yard.py            the self-test, through surfaces.py
"""
import os
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_own as DO  # noqa: E402
from scipy import ndimage  # noqa: E402

FT = .3048
# THE NUMBERS (6.107 (3)). None is a word of a run, and none is moved after the first one on a real lot. The 10 ft, the 8 squares and the 8 in are cloud_study.ground_step's own and its caller's
REACH, LEAST, NEED = 10, 8, .2 / FT                                # squares about it that are the yard; the fewest of them; ft, the least step that is one
BUMP, LUMP, LEAN = .12, 9., .3                                     # ft: the least a walk's ground is off its own plane; squares that say one thing together (3 by 3 ft); how much yards lean, rise over run (told to nobody but the doubt)
ROUND, ROUND_LEAST, EVEN = 3, 8, .12                               # squares about the asked one whose own lean is taken, how many at least, and ft: how far off their own plane they may lie to be one sheet
BACK, ROUND_BACK = 4, 6                                            # ft of the yard next to the structures that may not alone say that there is no step; and how far a step told without them speaks
NONE, STEP, UNSURE, UNSEEN = 1, 2, 3, 4                            # tilt_word (0: not asked; UNSEEN: no walk has its ground there and the yard's too)
ASKED_UP, RAMP, M_LEAST = .9, 3, 100                                # (the lot's own yard, 6.107 M, written before any run) ft: the plane asked over it as it is; how far out into the yard the ramp of the made-up boards runs; squares at least
MADE_UP = ((1., 0, .1), (2., 0, .05), (1., RAMP, .2), (2., RAMP, .1))      # the made-up boards: how high, ft; their ramp; the share of those today spares that may be let go of
YARD, HIDE = 300, 3                                                # squares of open yard asked, and how far past them the yard is hidden, as the 2 squares about a structure are
O3_MOST, O3_BORNE, O3_STAKE, O3_SHARE = 20, 3, 10, .25              # (O3) sq ft of open deck the first lot may lose; squares of them where the walks' own cells lie at the boards' height; how many the word could take there at all, or O3 has nothing to say; and the share of those that may go
TAG = "step-tilt; built things for the fused model"
WIN = 2 * REACH + 1


def windows(a, at, fill):
    """The 21 by 21 squares about each asked one -> (n, 21, 21); what lies off the map is `fill`"""
    p = np.pad(a, REACH, constant_values=fill); y, x = np.asarray(at).T; d = np.arange(WIN); return p[y[:, None, None] + d[:, None], x[:, None, None] + d]


_y, _x = np.mgrid[-REACH:REACH + 1, -REACH:REACH + 1]
PRIOR = np.diag([1e-6, LEAN ** -2, LEAN ** -2])


def one(z, yard, boards):
    """One square, one walk. z (21, 21): its ground, ft, nan where it saw none; yard, boards: which squares are the yard, and which lie under the boards asked -> (how high it stands over the yard by the way that says least, by the one that says most, the doubt, the yard's lean, ft to its nearest square), all nan where it cannot be asked"""
    seen = np.isfinite(z); own = z[REACH, REACH]; m = yard & seen
    if not np.isfinite(own) or m.sum() < LEAST:
        return (np.nan,) * 5
    x, y, v = _x[m], _y[m], z[m]; c = x.mean(), y.mean(); mid = v.mean(); X = np.c_[np.ones(len(v)), x - c[0], y - c[1]]; w = np.ones(len(v)); s = LEAN
    for _ in range(6):                                              # (what lies far off the plane counts less, and is never thrown out)
        k = 1 / (s * s * LUMP); b = np.linalg.solve(X.T @ (X * w[:, None]) * k + PRIOR, X.T @ (w * (v - mid)) * k); r = np.abs(v - mid - X @ b); s = max(BUMP, 1.4826 * np.median(r)); w = np.minimum(1, 1.5 * s / np.maximum(r, 1e-9))
    s = max(BUMP, float(np.sqrt(np.mean(r * r)))); C = np.linalg.inv(X.T @ (X * w[:, None]) / (s * s * LUMP) + PRIOR); h = np.array([1, -c[0], -c[1]]); doubt = float(np.sqrt(h @ C @ h + s * s)); on = own - (mid + h @ b)      # (the yard's own scatter in full: the square's ground is one look too)
    j = np.argmin(x * x + y * y); ex, ey = x[j], y[j]; edge = mid + b[0] + b[1] * (ex - c[0]) + b[2] * (ey - c[1]); lean = np.zeros(2); q = slice(REACH - ROUND, REACH + ROUND + 1); m = (boards & seen)[q, q]
    if m.sum() >= ROUND_LEAST:
        X = np.c_[np.ones(int(m.sum())), _x[q, q][m], _y[q, q][m]]; v = z[q, q][m]; t, _, rank, _ = np.linalg.lstsq(X, v, rcond=None)
        if rank == 3 and np.sqrt(np.mean((v - X @ t) ** 2)) <= EVEN:
            lean = t[1:]
    rise, yards = -(lean[0] * ex + lean[1] * ey), -(b[1] * ex + b[2] * ey); by = own - (edge + min(rise, max(yards, 0.))); return min(on, by), max(on, by), doubt, float(np.hypot(b[1], b[2])), float(np.hypot(ex, ey))


def even(z, *kinds):
    """A walk's ground with the steps of its own making taken out: surfaces.py gives every cell the middle height of its 1 m of ground, so a lawn that falls 30% comes in flats of 3 ft with a foot between them. Each square is the mean of the 3 by 3 about it, of its own kind (yard with yard, the boards' squares with each other), nan where it saw none"""
    o = np.full(z.shape, np.nan); size = (1,) * (z.ndim - 2) + (3, 3)
    for m in kinds:
        k = m & np.isfinite(z); n = ndimage.uniform_filter(k.astype(float), size, mode="constant"); v = ndimage.uniform_filter(np.where(k, z, 0.), size, mode="constant"); o[k] = v[k] / n[k]
    return o


def tilt(g, yard, boards, at):
    """One walk's ground g (H, W), ft, against its own yard, at these squares (n, 2) -> (n, 5): one()"""
    if not len(at):
        return np.zeros((0, 5))
    g = even(g, yard, boards)
    return np.array([one(*q) for q in zip(windows(g, at, np.nan), windows(yard, at, False), windows(boards, at, False))])


def mean_step(g, yard, at):
    """What cloud_study.ground_step says of one walk there, ft: the square less the mean of the yard's"""
    if not len(at):
        return np.zeros(0)
    z = windows(g, at, np.nan); m = windows(yard, at, False) & np.isfinite(z); n = m.sum((1, 2)); return np.where(n >= LEAST, z[:, REACH, REACH] - np.where(m, z, 0).sum((1, 2)) / np.maximum(n, 1), np.nan)


def word(o, need):
    """What one walk says of a step of `need` ft or more: NONE, STEP or UNSURE; 0 where it cannot be asked"""
    lo, hi, u = o.T[:3]
    with np.errstate(invalid="ignore"):
        return np.where(np.isnan(lo), 0, np.where(hi + u < need, NONE, np.where(lo - u >= need, STEP, UNSURE)))


def walk(g, yard, boards, at, need):
    """One walk -> (one() of each square, its word). `none` is taken back to `cannot tell` where the yard WITHOUT its BACK ft next to the structures calls a step, there or on more of the squares within ROUND_BACK ft than it calls none: a true deck's edge run out into the yard is a slope there and nowhere else; a lawn leans farther off as well"""
    at = np.asarray(at).reshape(-1, 2); o = tilt(g, yard, boards, at); w = word(o, need)
    if (w == NONE).any():
        far = word(tilt(g, ndimage.binary_erosion(yard, np.ones((3, 3)), iterations=BACK, border_value=1), boards, at), need); n = []
        for k in (far == STEP, far == NONE):
            m = np.zeros(g.shape); m[tuple(at.T)] = k; n.append(np.rint(ndimage.uniform_filter(m, 2 * ROUND_BACK + 1, mode="constant") * (2 * ROUND_BACK + 1) ** 2)[tuple(at.T)])
        w[(w == NONE) & ((far == STEP) | (n[0] > n[1]))] = UNSURE
    return o, w


def vote(W):
    """(walks, squares) of words -> what they say together: half or more of those that can be asked, and a quarter at most the other way"""
    W = np.asarray(W); n = (W > 0).sum(0); a, b = (W == NONE).sum(0), (W == STEP).sum(0)
    return np.where(n == 0, UNSEEN, np.where((2 * a >= n) & (4 * b <= n), NONE, np.where((2 * b >= n) & (4 * a <= n), STEP, UNSURE)))


def middle(a):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); return np.nanmedian(a, 0) if len(a) else np.zeros(np.shape(a)[1:])


def need_of(top):
    """How high the walks' ground must stand to be a deck's boards, ft, from the boards' height there, ft (surfaces.py's own: half of it, 8 in at the least)"""
    return np.maximum(NEED, .5 * np.asarray(top, float))


def own_yard(G, yard):
    """THE LOT'S OWN YARD, no twin asked (6.107 M): squares of it with the yard on one side alone, as beside a house. As it is, under a plane .9 ft up; and with made-up boards laid level on the walks' own ground, their bumps left in, their edge sharp or run out into the yard as a ramp -> [(asked, a step by today's, of those let go of)], one for the plane and one for each of MADE_UP"""
    n = np.sum([np.isfinite(g) for g in G], 0) if G else np.zeros_like(yard); at = np.argwhere(yard & (n > 0)); at = at[np.linspace(0, len(at) - 1, min(YARD, len(at))).round().astype(int)] if len(at) else at; out = []
    if not len(at):
        return [(0, 0, 0)] * (1 + len(MADE_UP))
    Z = [windows(g, at, np.nan) for g in G]; Y = windows(yard, at, False); side = np.stack([_x, -_x, _y, -_y])[np.arange(len(at)) % 4]; near, back, under = Y & (side <= -HIDE), Y & (side <= -HIDE - BACK), side > -HIDE + 1; q = slice(REACH - ROUND, REACH + ROUND + 1)
    for h, ramp, _ in ((None, 0, 0), *MADE_UP):
        old, new, up = [], [], []
        for z in Z:
            z = z.copy(); t = np.full(len(at), ASKED_UP)
            if h is not None:
                for i in range(len(at)):
                    m = np.zeros((WIN, WIN), bool); m[q, q] = (under[i] & np.isfinite(z[i]))[q, q]
                    if not m[REACH, REACH] or m.sum() < 4:
                        z[i][m] = np.nan; continue
                    X = np.c_[np.ones(int(m.sum())), _x[m], _y[m]]; f = X @ np.linalg.lstsq(X, z[i][m], rcond=None)[0]; lev = np.percentile(z[i][m], 90) + h; t[i] = lev - z[i, REACH, REACH]; z[i][m] = lev + z[i][m] - f
                    if ramp:      # (the yard next to the boards drawn up to them, less with every foot, none of it past `ramp` ft; what lies higher already stays)
                        k = near[i] & (side[i] > -HIDE - ramp); z[i][k] += np.maximum(lev - z[i][k], 0) * (1 + (side[i][k] + HIDE - 1) / (ramp + 1))
            m = near & np.isfinite(z); c = m.sum((1, 2)); old.append(np.where(c >= LEAST, z[:, REACH, REACH] - np.where(m, z, 0).sum((1, 2)) / np.maximum(c, 1), np.nan)); e = even(z, near, under); new.append([np.array([one(*k) for k in zip(e, y, under)]) for y in (near, back)]); up.append(np.where(np.isfinite(z[:, REACH, REACH]), t, np.nan))
        need = need_of(np.nan_to_num(middle(up), nan=ASKED_UP)); st = middle(old); k = np.isfinite(st); spared = k & (np.nan_to_num(st, nan=-9) >= need); v = vote([np.where((word(a, need) == NONE) & (word(b, need) == STEP), UNSURE, word(a, need)) for a, b in new]); out.append((int(k.sum()), int(spared.sum()), int((spared & (v == NONE)).sum())))
    return out


def m_word(T):
    """M: of the made-up boards today's test spares, how many the new one lets go of"""
    return "FAILS" if any(n >= M_LEAST and x > most * n for (_, n, x), (*_h, most) in zip(T[1:], MADE_UP)) else "NOT TOLD" if any(n < M_LEAST for _, n, _ in T[1:]) else "HOLDS"


def m_said(T):
    pc = DO.pc; return "; ".join(f"{h:.0f} ft up{f', a ramp of {ramp} ft before them' if ramp else ''}, today spares {n} of {a}, let go of {x} ({pc(x, n)}, {100 * most:.0f}% at most)" for (h, ramp, most), (a, n, x) in zip(MADE_UP, T[1:]))


def ask(S, say=print):
    """S: surfaces.py's names at its test for the ground seen through a deck's boards, today's answer made (raised_) and not yet taken -> what is known of the squares, `free` the ones that are no deck"""
    t0 = time.time(); H, W, i0, j0, cell = int(S["H"]), int(S["W"]), int(S["i0"]), int(S["j0"]), float(S["CELL"]); sq = (cell / FT) ** 2; f = lambda m: f"{int(np.sum(m)) * sq:,.0f}"; no = np.zeros((H, W), bool); bst = S["bstat"]; walks = S["CLOUD_MAP"]  # noqa: E731
    deck, top = S["deck_sq"], np.asarray(S["top_deck"], float) / FT; inside = deck | S["solid_sq"] | S["let_sq"]; yard = ~ndimage.binary_dilation(inside, np.ones((3, 3)), iterations=2); seen = deck & S["thr_"] & ~S["boards_"]; today = S["raised_"]; flat = bst["_flat"]
    G = [g / FT for g in (DO.seen_ground(w, i0, j0, W, H, cell) for w in walks if len(w["e"])) if np.isfinite(g).any()]; at = np.argwhere(seen); need = need_of(top)[seen]; R = [walk(g, yard, deck, at, need) for g in G]; O = [o for o, _ in R]; votes = np.array([w for _, w in R]).reshape(len(G), len(at)); v = vote(votes) if len(G) else np.full(len(at), UNSEEN)
    put = lambda a, fill=np.nan, t=float: _put(a, seen, fill, t); lo, hi, doubt, lean, off = (put(middle([o[:, k] for o in O]) if O else np.full(len(at), np.nan)) for k in range(5)); said = put(v, 0, np.uint8); reach = seen & today & ~flat; free = reach & (said == NONE); anew = seen & ~today & (said == STEP)  # noqa: E731
    l_deck = S["l_deck"] if S.get("lidar_b") is not None and S.get("l_deck") is not None else no; made = np.select([l_deck, flat & bst["_ld"], flat, bst["_boards"]], (DO.LIDAR, DO.NAME, DO.SHAPE, DO.PLANE), 0).astype(np.uint8); plane = np.full((H, W), -1, np.int16)
    for i, (_q, _j, on) in enumerate(bst["_floors"]):
        plane[on] = i
    key, BH, BK, BS = (np.asarray(S[k]) for k in ("bkey", "BH", "BK", "BS")); k = np.flatnonzero(S["bok"] & np.isin(BK, (8, 9)) & S["bin_"]); k = k[seen.ravel()[key[k]] & (np.abs(BH[k] / FT - top.ravel()[key[k]]) <= DO.WITHIN)]; borne = ((np.bincount(key[k], minlength=H * W) >= DO.CELLS) & (DO.pictures(key[k], BS[k], H * W) >= DO.PICS)).reshape(H, W)
    who = lambda m: ", ".join(f"{DO.MADE[q]} {f(m & (made == q))}" for q in (DO.PLANE, DO.NAME, DO.SHAPE, DO.LIDAR) if (m & (made == q)).any()) or "none"; t = lambda a, m, p="{:.1f}": DO.at_(a[m & np.isfinite(a)], p); old = put(middle([mean_step(g, yard, at) for g in G]) if G else np.full(len(at), np.nan)); spared = seen & today; stay = spared & ~free  # noqa: E731
    say(f"  A SLOPE TAKEN FOR A STEP, 1 ({TAG}): of {f(deck)} sq ft of open deck the ground was seen through on {f(seen)} where no boards lie flat by their shape. Today's test spares {f(spared)} of it: the walks' ground a deck's height over the middle of the yard within {REACH} ft. Held against the yard AS IT SLOPES that is no step on {f(spared & (said == NONE))}, "
        f"a step on {f(spared & (said == STEP))}, and it cannot tell on {f(spared & (said == UNSURE))}. LET GO OF, no deck and nothing solid: {f(free)}; {f(spared & (said == NONE) & flat)} more would be, but cells of the walks' own made those boards. {time.time() - t0:.1f} s.")
    say(f"     2 ({TAG}) BY WHO MADE THEM. Let go of: {who(free)}. Stay, a step: {who(stay & (said == STEP))}; stay, it cannot tell: {who(stay & (said == UNSURE))}; stay, for their own cells: {who(stay & (said == NONE))}. WOULD BE SPARED ANEW, told and not done (taken off today, and a step by the yard as it slopes): {who(anew)}, of {f(seen & ~today)} taken off.")
    for nm, m in (("3", "LET GO OF"), ("4", "CANNOT TELL")):
        q = free if nm == "3" else spared & (said == UNSURE); n = put((votes == NONE).sum(0) if len(G) else np.zeros(len(at)), 0, int); a = put((votes > 0).sum(0) if len(G) else np.zeros(len(at)), 0, int)
        say(f"     {nm} ({TAG}) {m}, {f(q)} sq ft in {ndimage.label(q, np.ones((3, 3)))[1]} pieces, at 20/50/80%, ft: over the yard's middle, as today {t(old, q)}; over the yard as it slopes, the way that says least {t(lo, q)}, the one that says most {t(hi, q)}, the doubt {t(doubt, q)}; the boards' height in the map {t(top, q)}; the yard leans {t(100 * lean, q, '{:.0f}')}%, its nearest square {t(off, q)} ft off; "
            f"walks that can be asked {t(a.astype(float), q, '{:.0f}')}, that say none {t(n.astype(float), q, '{:.0f}')}. Built cells at the boards' height, 3 of 2 pictures, on {f(q & borne)}.")
    T = own_yard(G, yard); mw = m_word(T); pc = DO.pc; say(f"     5 ({TAG}) THE LOT'S OWN OPEN YARD, one side of it alone in sight, as beside a house: a plane {ASKED_UP} ft up over it as it is, {T[0][0]} squares: today calls {T[0][1]} ({pc(T[0][1], T[0][0])}) a step, and of those the new test lets go of {T[0][2]} ({pc(T[0][2], T[0][1])}). With MADE-UP BOARDS on the walks' own ground, "
        + m_said(T) + f". 6.107 M: {mw}.")
    if S.get("lidar_b") is not None and S.get("LK") is not None:      # (told, and nothing done: sight_lines() reads every line that much higher over the lidar's low shapes, and the tall ones too far off to be decks)
        low = (S["LK"] > 0) & (S["LT"] <= S["DECK_TOP_M"]); far = ~ndimage.binary_dilation(S["LK"] > 0, np.ones((3, 3)), iterations=2); p = np.argwhere(low); o = middle([mean_step(g, far, p) for g in G]) if G and len(p) else np.full(len(p), np.nan); k = np.nan_to_num(o) >= NEED; q = p[k]; v2 = vote([walk(g, far, low, q, np.full(len(q), NEED))[1] for g in G]) if len(q) else np.zeros(0, int)
        say(f"     6 ({TAG}) THE SIGHT LINES OVER THE LIDAR'S LOW SHAPES, told and not touched: of {len(p) * sq:,.0f} sq ft today's step lifts them 8 in or more on {k.sum() * sq:,.0f}; by the yard as it slopes that is no step on {(v2 == NONE).sum() * sq:,.0f}, a step on {(v2 == STEP).sum() * sq:,.0f}, not told on {(v2 == UNSURE).sum() * sq:,.0f}.")
    return dict(free=free, reach=reach, word=said, new=anew, made=made, plane=plane, borne=borne, old=old, low=lo, high=hi, doubt=doubt, up=top, seen=seen, lean=lean, off=off, m=mw, table=T, said=time.time() - t0)


def _put(a, where, fill, kind):
    o = np.full(where.shape, fill, kind); o[where] = a; return o


def dump(J):
    """For square-tops.npz: every square of the map, and M's word"""
    return {**{f"tilt_{k}": J[k] for k in ("free", "reach", "word", "new", "made", "plane", "borne", "seen")}, **{f"tilt_{k}": J[k].astype(np.float32) for k in ("old", "low", "high", "doubt", "up", "lean", "off")}, "tilt_m": np.array(J["m"]), "tilt_table": np.array(J["table"])}


def against(a, b):
    """O0: is the map made with step-tilt (its folder, b) the one made without it (a) but for the squares let go of? And O3, what was lost of it -> (O0's word, O3's word, the line), or None where b was not made with the word"""
    f = os.path.join(b, "square-tops.npz"); D = np.load(f) if os.path.exists(f) else {}
    if "tilt_free" not in D:
        return None
    P = DO.parts(a, b, D["tilt_free"], D["tilt_made"], (DO.SHAPE, DO.NAME))
    if P is None:
        return "FAILS", "NOT TOLD", "O0: the two maps are not on the same squares: FAILS."
    x, y, lost, ground, bad = (P[k] for k in ("x", "y", "lost", "ground", "bad")); n = lambda m: int(m.sum()); borne = n(lost & D["tilt_borne"]); stake = n((x == 5) & D["tilt_reach"]); still = n((y == 5) & D["tilt_free"])  # noqa: E731
    if still:
        bad = [f"let go of and open all the same {still}", *bad]
    w0 = "FAILS" if bad else "HOLDS"; w3 = "FAILS" if n(lost) > O3_MOST or borne > O3_BORNE or stake >= O3_STAKE and n(lost) > O3_SHARE * stake else "NOT TOLD" if stake < O3_STAKE else "HOLDS"
    return w0, w3, (f"STEP-TILT BESIDE THE MAP WITHOUT IT (6.107 O0, built things for the fused model): solid {n(x == 4)} -> {n(y == 4)} sq ft, open {n(x == 5)} -> {n(y == 5)}: {n(lost)} let go of ({n(lost & (y == 255))} never looked at, {n(lost & (y == 6))} where the lidar's thing was seen not to be), {n((y == 5) & (x != 5))} new. In the ground map they are now turf {ground((1, 9))}, paving {ground((2, 10))}, porous {ground((3,))}, nothing {ground((0,))}; "
                    f"ground kinds changed beside them {n(P['beside'])}. O0: " + ("nothing else moved, HOLDS" if not bad else "FAILS, " + "; ".join(bad)[:260]) + f". O3, of the first lot alone: {n(lost)} lost ({O3_MOST} at most) of the {stake} it could take ({100 * O3_SHARE:.0f}% at most, {O3_STAKE} asked), {borne} with built cells at the boards' height ({O3_BORNE} at most): {w3}. M there: {D['tilt_m']}.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["against"] and len(sys.argv) == 4:
        print((against(*sys.argv[2:]) or ("", "", "the second map was not made with step-tilt"))[2])
    else:
        raise SystemExit(__doc__)
