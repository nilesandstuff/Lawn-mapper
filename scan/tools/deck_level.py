#!/usr/bin/env python3
"""
A DECK'S FLOOR AT ITS OWN LEVEL (core session, 2026-12-31; docs/TWIN-TUNING.md 6.111). A study word of surfaces.py, OFF:

  deck-level          an open deck that an ARCore floor plane holds is written the plane's own level less the ground under it, square by square, where its walk saw that ground on all four sides; else today's one height for the whole of it
  deck-level=one      the middle of those heights over the whole plane, one number: the rival
  deck-level=against  today's height less the correction: the null
  deck-level=why      a print: the map to the byte, and the heights of every arm in square-tops.npz (lvl_*)

The ground: a tilted plane laid through what THAT WALK saw as ground (deck_own.seen_ground) within RING ft of the outline and inside it. Only `tops` and `seenTops` of structures.json are written otherwise: no square changes kind, and every test that reads a deck's height reads
today's. The lidar is in it for one thing: a deck that is the lidar's own shape is left alone.

  python scan/tools/deck_level.py --selftest
"""
import os
import sys
import time

import numpy as np
from scipy import ndimage

FT, S8 = .3048, np.ones((3, 3), bool)
RING, LEAST, ROUNDS, OFF_M, FLOOR = 6, 12, 8, .03, .1      # ft round the outline; squares of seen ground asked of each half; rounds of the laying; m off it under which a square's say grows no more; m, the least that is written (0 is "not known")
ARMS = {"deck-level": "level", "deck-level=one": "one", "deck-level=against": "against", "deck-level=why": "why"}
CELLS = 3                                                  # floor cells another walk must have on a square to be asked of it (a print)


def arm_of(words):
    """The words of SURF_STUDY that are this file's -> which arm; a word it does not know, or two of them, stops the making"""
    w = [x for x in words if x.split("=")[0] == "deck-level"]
    if len(w) > 1 or any(x not in ARMS for x in w):
        raise SystemExit(f"Error: {' '.join(sorted(w))}: one of {', '.join(ARMS)}")
    return ARMS[w[0]] if w else None


def halves(y, x, my, mx):
    """How many of these squares lie on each side of a plane's middle: north, south, east, west"""
    return [int(v.sum()) for v in (y > my, y < my, x > mx, x < mx)]


def sheet(g, m, cell=FT):
    """g: the ground seen, by square (nan: not); m: the plane's squares -> (the ground under it as a tilted plane, on every square; or None where it was not seen on four sides), what was asked: squares by side, how much it leans (%), how far off it the seen ground lies at 80, in"""
    b = ndimage.binary_dilation(m, S8, iterations=max(1, round(RING * FT / cell))) & np.isfinite(g); y, x = np.nonzero(b); my, mx = np.array(np.nonzero(m)).mean(1); n = halves(y, x, my, mx)
    if min(n) < LEAST:
        return None, dict(sides=n, lean=np.nan, off=np.nan)
    z = g[y, x]; cx, cy = x.mean(), y.mean(); A = np.c_[x - cx, y - cy, np.ones(len(x))]; w = np.ones(len(z))
    for _ in range(ROUNDS):
        c = np.linalg.lstsq(A * w[:, None], z * w, rcond=None)[0]; d = np.abs(z - A @ c); w = np.sqrt(1 / np.maximum(d, OFF_M))
    yy, xx = np.indices(g.shape); return c[0] * (xx - cx) + c[1] * (yy - cy) + c[2], dict(sides=n, lean=float(np.hypot(c[0], c[1]) / cell * 100), off=float(np.percentile(np.abs(z - A @ c), 80) / FT * 12))


def heights(level, ground, hm, m):
    """A plane's level and the ground under it, m; today's one height -> what each arm writes on its squares, m"""
    up = level - ground; return dict(level=np.maximum(up, FLOOR), one=np.full(up.shape, max(float(np.median(up[m])), FLOOR)), against=np.maximum(2 * hm - up, FLOOR))


def lay(S, arm, say=print):
    """S: every name of surfaces.py's main as they stand when structures.json is written -> what is to be written and dumped, or None where nothing can be asked"""
    t0 = time.time(); walks, floors, plane = S.get("CLOUD_MAP") or [], S["bstat"].get("_floors") or [], S["own_floor"]; H, W, i0, j0, cell = int(S["H"]), int(S["W"]), int(S["i0"]), int(S["j0"]), float(S["CELL"]); sq = (cell / FT) ** 2; f = lambda n: f"{n * sq:,.0f}"; head = f"  A DECK'S FLOOR AT ITS OWN LEVEL (deck-level{'' if arm == 'level' else '=' + arm}; built things for the fused model; 6.111)"  # noqa: E731
    if len(walks) != len(S["Ps"]) or not any(len(w["e"]) for w in walks):
        say(f"{head}: NOT DONE, the walks' cells are not kept in this making (--cloud): the map is as without the word."); return None
    from deck_own import seen_ground
    l_deck = S["l_deck"] if S.get("lidar_b") is not None else np.zeros((H, W), bool); mine = (S["sk_"] == 5) & (plane > 0) & ~l_deck; up = {k: np.full((H, W), np.nan, np.float32) for k in ("level", "one", "against")}; last = np.zeros((H, W), np.int32); told, seen = [], {}
    for i, (q, j, on) in enumerate(floors):      # (in the order they were painted: the last one laid over a square is the one whose height it has)
        m, hm = S["PM"][q][1][j]; y = S["FLOOR_OF"][q][j][0]; asc = walks[q].get("asc", 1.)
        if q not in seen:
            seen[q] = seen_ground(walks[q], i0, j0, W, H, cell) * asc
        g, a = sheet(seen[q], m, cell); last[on] = i + 1; v = heights(y * asc, g, hm, m) if g is not None else None
        for k in up:
            up[k][on] = v[k][on] if v else np.nan
        told.append(dict(a, walk=q, hm=hm, rise=np.nan if g is None else float(np.median((y * asc - g)[m]))))
    ok = np.isfinite(up["level"]) & mine; k = np.unique(last[mine]); k = k[k > 0]; sides = [i for i in k if min(told[i - 1]["sides"]) >= LEAST]; u = lambda v, p="{:.1f}": "/".join(p.format(x) for x in np.percentile(v, (20, 50, 80))) if len(v) else "-"  # noqa: E731
    new = up.get(arm, up["level"]); dead = int((ok & (new <= FLOOR + 1e-6)).sum())
    say(f"{head}: {f(int((S['sk_'] == 5).sum()))} sq ft of open deck, {f(int(mine.sum()))} by {len(k)} ARCore floor planes. The ground seen on all four sides, {LEAST} squares each: {len(sides)} planes, {f(int(ok.sum()))} sq ft {'counted only' if arm == 'why' else 'written anew'}; the rest keep today's one height a plane. "
        f"Height there at 20/50/80%, ft: today {u(plane[ok] / FT)}, now {u(new[ok] / FT)}; at the least that is written, 4 in, {f(dead)} sq ft. The ground's lean under those planes {u([told[i - 1]['lean'] for i in sides], '{:.0f}')}%, how far off its sheet the seen ground lies at 80, {u([told[i - 1]['off'] for i in sides])} in. {time.time() - t0:.1f} s.")
    big = sorted(k, key=lambda i: -int((mine & (last == i)).sum()))[:8]
    if big:
        say("     THE PLANES, the biggest first (deck-level; built things for the fused model): number, walk, sq ft in the map; today's height -> its middle over the sheet, ft; lean; off its sheet; squares of seen ground on the side that has the fewest. " + "; ".join(f"{i} w{(p := told[i - 1])['walk'] + 1} {f(int((mine & (last == i)).sum()))} {p['hm'] / FT:.1f} -> " + (f"{p['rise'] / FT:.1f} {p['lean']:.0f}% {p['off']:.1f} in" if np.isfinite(p["rise"]) else "kept") + f" {min(p['sides'])}" for i in big) + ".")
    # A WALK LEFT OUT (a print): another walk's floor cells on a square, over ITS ground, against what is written there
    other = np.full(H * W, np.nan, np.float32)
    if ok.any():
        own = np.array([-1] + [p["walk"] for p in told]); key, BH, BK, BW = (np.asarray(S[x]) for x in ("bkey", "BH", "BK", "BW")); c = np.flatnonzero(S["bok"] & S["bin_"] & (BK == 9) & (BH > .05) & ok.ravel()[key]); c = c[BW[c] != own[last.ravel()[key[c]]]]
        if len(c):
            from deck_own import by_middle
            v = by_middle(key[c], BH[c], H * W); v[np.bincount(key[c], minlength=H * W) < CELLS] = np.nan; other = v.astype(np.float32); z = np.isfinite(other.reshape(H, W)) & ok; o = other.reshape(H, W)[z]
            say(f"     ANOTHER WALK'S OWN FLOOR CELLS THERE (deck-level; built things for the fused model; a print), {f(int(z.sum()))} sq ft: how far off them, at 50/80, today {'/'.join(f'{x:.1f}' for x in np.percentile(np.abs(plane[z] - o) / FT * 12, (50, 80)))} in, now {'/'.join(f'{x:.1f}' for x in np.percentile(np.abs(new[z] - o) / FT * 12, (50, 80)))} in." if z.any() else "     ANOTHER WALK'S OWN FLOOR CELLS THERE (deck-level; built things for the fused model): none.")
    wrote = ok & (arm != "why"); return dict(arm=arm, up=up, wrote=wrote, ok=ok, last=np.where(mine, last, 0), today=np.where(mine, plane, 0), other=other.reshape(H, W), planes=told, new=np.where(wrote, new, np.nan))


def written(J, a):
    """A layer of deck heights with this one's in it (J: lay's, or None)"""
    return a if J is None else np.where(J["wrote"], J["new"], a)


def dump(J):
    """The keys lvl_* of square-tops.npz"""
    return dict(lvl_arm=J["arm"], lvl_wrote=J["wrote"], lvl_ok=J["ok"], lvl_plane=J["last"], lvl_today=J["today"].astype(np.float32), lvl_other=J["other"], **{f"lvl_up_{k}": v for k, v in J["up"].items()}, lvl_t=np.array([[p["walk"], p["hm"], p["rise"], p["lean"], p["off"], *p["sides"]] for p in J["planes"]], np.float32).reshape(-1, 9))


# ---------------------------------------------------------------- self-test

def selftest(say=print):
    H, W = 40, 50; y, x = np.indices((H, W)); r = np.random.default_rng(1); m = np.zeros((H, W), bool); m[16:24, 18:32] = True; land = lambda a: a * .25 * FT * y - .05 * FT * x  # noqa: E731
    # A LEVEL FLOOR OVER SLOPING GROUND: the height is right at both ends; with nothing seen under the boards too; with a stray square 3 ft off it as well
    g = land(1) + r.normal(0, .02, (H, W)); lev = float(land(1)[16:24, 18:32].max()) + 1.3 * FT; true = lev - land(1)
    for hid in (False, True):
        z = np.where(m & hid, np.nan, g); z[14, 20] += .9; s, a = sheet(z, m); up = heights(lev, s, float(np.median(true[m])), m); e = {k: np.percentile(np.abs(v - true)[m] / FT * 12, 80) for k, v in up.items()}; today = np.percentile(np.abs(np.median(true[m]) - true)[m] / FT * 12, 80); assert e["level"] < 1 and e["one"] > 6 and abs(e["one"] - today) < 1.5 and e["against"] > 1.6 * today and 20 < a["lean"] < 30 and a["off"] < 2, (hid, e, today, a)
    # ON THREE SIDES ALONE, or with one square too few on the fourth: today's height
    mid = np.array(np.nonzero(m)).mean(1)
    for few, word in ((LEAST, True), (LEAST - 1, False)):
        z = np.where(y > mid[0], np.nan, g); q = np.flatnonzero((y == 27) & (x > 18) & (x < 32))[:few]; z.ravel()[q] = g.ravel()[q]; assert (sheet(z, m)[0] is not None) == word, few
    assert sheet(np.full((H, W), np.nan), m)[0] is None
    # NOTHING IS WRITTEN UNDER 1 DM, and a floor sunk to it is not level (10 of the design's list)
    v = heights(lev - 3 * FT, land(1), .3, m)["level"][m]; assert v.min() == np.float64(FLOOR) and np.ptp((v + land(1)[m])) > .2
    assert arm_of({"tops"}) is None and [arm_of({w, "tops"}) for w in ARMS] == ["level", "one", "against", "why"]
    for w in ({"deck-level=sheet"}, {"deck-level", "deck-level=why"}):
        try:
            arm_of(w); raise AssertionError(f"taken: {w}")
        except SystemExit:
            pass
    # lay(), whole: two planes, the second painted over the first and with no ground beside it; one more under the lidar's deck
    walks = [dict(e=(x.ravel() + .5).repeat(3) * FT, n=(y.ravel() + .5).repeat(3) * FT, h=np.zeros(3 * H * W), gy=g.ravel().repeat(3), kind=np.ones(3 * H * W, int), q=np.full(3 * H * W, 2), used=np.ones(3 * H * W, int), asc=1.)]; off = np.isin(np.arange(3 * H * W) // 3, np.flatnonzero(y < 12)); walks.append({k: v[off] if isinstance(v, np.ndarray) else v for k, v in walks[0].items()})
    m2 = np.zeros((H, W), bool); m2[20:26, 26:36] = True; hm = float(np.median(true[m])); ld = np.zeros((H, W), bool); ld[16, 18:32] = True; plane = np.zeros((H, W)); plane[m] = hm; plane[m2] = .5; sk = np.where(plane > 0, 5, 0); sk[23, 18:26] = 0; key = np.flatnonzero(m & ~m2).repeat(3); n = len(key)
    S = dict(CLOUD_MAP=walks, Ps=[0, 0], bstat={"_floors": [(0, 0, m), (1, 0, m2)]}, own_floor=plane, H=H, W=W, i0=0, j0=0, CELL=FT, l_deck=ld, lidar_b=1, sk_=sk, PM=[([], [(m, hm)], []), ([], [(m2, .5)], [])], FLOOR_OF=[[(lev, 0)], [(lev, 0)]], bkey=key, BH=true.ravel()[key], BK=np.full(n, 9), BW=np.ones(n, int), bok=np.ones(n, bool), bin_=np.ones(n, bool)); said = []
    J = lay(S, "level", said.append); w = J["wrote"]; assert np.array_equal(w, m & ~m2 & ~ld & (sk == 5)) and np.percentile(np.abs(written(J, plane) - true)[w], 80) < .03 and np.array_equal(written(J, plane)[~w], plane[~w]) and len(said) == 3 and all(len(s) < 890 and "built things for the fused model" in s for s in said) and "today" in said[2], said
    K = lay(S, "why", said.append); assert not K["wrote"].any() and np.array_equal(written(K, plane), plane) and np.array_equal(K["ok"], J["ok"]) and written(None, plane) is plane; D = dump(K); assert D["lvl_arm"] == "why" and D["lvl_t"].shape == (2, 9) and set(np.unique(D["lvl_plane"])) == {0, 1, 2} and np.isnan(D["lvl_up_level"][m2]).all()
    assert lay(dict(S, CLOUD_MAP=[]), "level", said.append) is None and "NOT DONE" in said[-1]; S.pop("l_deck"); assert lay(dict(S, lidar_b=None), "one", said.append)["wrote"][16, 20]
    say(f"  {said[0].strip()}\n  {said[1].strip()}\n  deck_level selftest OK")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        raise SystemExit(__doc__)
