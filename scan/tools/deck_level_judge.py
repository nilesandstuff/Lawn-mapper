#!/usr/bin/env python3
"""
IS A DECK'S FLOOR LEVEL NOW, AND AT ITS HEIGHT (core session, 2026-12-31; docs/TWIN-TUNING.md 6.111). For the bench alone, called by walls_split.py for a map made with a word of deck-level and `tops`. The twin judges here and is no input of a map.

  judge(a, b, tw, box, made, say)     a: the map beside it (walls_split.py Made, or None), b: the map asked, tw: the twin without its lock box, box: (a call that makes it) or None, made: the folders of a and b -> {row: word}
  python scan/tools/deck_level_judge.py --selftest

D1: a level floor's height over the ground plus the ground is one number. So each plane's written heights plus THE TWIN'S OWN ground there, less their middle: how far off. The four grids and the fused model are read together by small_judge.py table. The numbers of the rules are 6.111 (6)'s, written before any run.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT, DRAWS, SIDE = .3048, 400, 95
ARMS = ("today", "level", "one", "against")
PLANE_LEAST = 5                                     # squares of a plane with a height and the twin's ground, or its own middle says nothing
D1_SHARE, D1_SQ, D1_PLANES, D2_MORE, D2_TOLD, D2_WITHIN, D6_SQ = .75, 60, 4, 1.2, 10, 2., 30
word = lambda x: "HOLDS" if x else "FAILS"  # noqa: E731
part = lambda x, y: min(x / max(y, 1e-9), 99.)  # noqa: E731
three = lambda v, p="{:.1f}", at=(50, 80, 95): "/".join(p.format(x) for x in np.percentile(v, at)) if len(v) else "-"  # noqa: E731


def layers(b, d):
    """The dump's lvl_* on the frame of the maps, or {}"""
    f = os.path.join(d, "square-tops.npz"); D = np.load(f) if b.dump and os.path.exists(f) else {}
    return {**{k[4:]: b.put(D[k]) if D[k].ndim == 2 and D[k].shape == b.shape else D[k] for k in D.files if k.startswith("lvl_")}, "grid": str(D["gund_arm"]) if "gund_arm" in D else "at00"} if "lvl_arm" in D else {}


def as_written(h):
    """m, as structures.json has it: whole tenths, 25.4 at the most"""
    return np.clip(np.round(h * 10), 0, 254) / 10


def level(L, tw, m):
    """-> by square that the rule has a height for and the twin a ground: which plane, how far each arm's height plus the twin's ground lies off that plane's own middle, in, signed; and the squares"""
    import own_ground_judge as OJ
    y = OJ.twin_ground(tw, *m.frame[:2], m.W, m.H, FT)[0]; on = L["ok"].astype(bool) & np.isfinite(y); pl = L["plane"] * on; u, c = np.unique(pl, return_counts=True); on &= np.isin(pl, u[(u > 0) & (c >= PLANE_LEAST)]); at = np.flatnonzero(on); of = pl.ravel()[at]; d = {}
    for k in ARMS:
        z = as_written(L["today"] if k == "today" else L[f"up_{k}"]).ravel()[at] + y.ravel()[at]; d[k] = np.zeros(len(at))
        for p in np.unique(of):
            q = of == p; d[k][q] = (z[q] - np.median(z[q])) / FT * 12
    return of, d, at


def drawn(of, d, r):
    """The 80th of each arm in DRAWS drawings of whole planes, the same planes for all"""
    P = np.unique(of); rows = [np.flatnonzero(of == p) for p in P]; out = {k: [] for k in d}
    for _ in range(DRAWS):
        i = np.concatenate([rows[j] for j in r.integers(0, len(P), len(P))])
        for k in d:
            out[k].append(np.percentile(np.abs(d[k][i]), 80))
    return {k: np.array(v) for k, v in out.items()}


def judge(a, b, tw, box, made, say):
    import deck_level as DL
    import deck_own_judge as DJ
    import small_seen as SS
    import walls_split as WS
    L = layers(b, made[1])
    if not L:
        return None
    arm, W = str(L["arm"]), {}; f = lambda x: f"{int(np.sum(x)):,}"; ok = L["ok"].astype(bool); mine = L["plane"] > 0; t = L["t"]  # noqa: E731
    say(f"6.111, A DECK'S FLOOR AT ITS OWN LEVEL ({b.name}, made with deck-level{'' if arm == 'level' else '=' + arm}, grid {L['grid']}). Open deck by an ARCore floor plane {f(mine)} sq ft on {len(np.unique(L['plane'][mine]))} planes; the ground seen on four sides under {f(ok)} on {len(np.unique(L['plane'][ok]))}: only those are asked. All the heights as the file has them, in whole 4 in.")
    if a is not None:
        x = SS.against(made[0], made[1]); W["D0"] = x[0] if x else "NOT TOLD"; say("   " + (x[1] if x else "D0: NOT TOLD here, the map beside it stands on another grid: it is read under the first map of its own run."))
    of, d, at = level(L, tw, b); n, np_ = len(at), len(np.unique(of))
    if not n:
        W["D1 here"] = W["D5"] = W["D2"] = W["D4"] = "NOT TOLD"; say(f"   D1: NOT TOLD, the twin has a ground of its own under no plane of {PLANE_LEAST} squares. THE WORDS OF 6.111 HERE: {W}."); return W
    q = {k: float(np.percentile(np.abs(v), 80)) for k, v in d.items()}; G = drawn(of, d, np.random.default_rng(6111)); better = lambda x, y: 100 * float((G[x] < G[y]).mean())  # noqa: E731
    enough = n >= D1_SQ and np_ >= D1_PLANES; W["D1 here"] = "NOT TOLD" if not enough else word(q["level"] <= D1_SHARE * q["today"] and better("level", "today") >= SIDE); W["D5"] = "NOT TOLD" if not enough else "HOLDS" if better("today", "against") >= SIDE else "VOID"
    say(f"   D1, LEVEL AGAINST THE TWIN'S OWN GROUND, in, 50/80/95, {n} squares of {np_} planes ({D1_SQ} and {D1_PLANES} asked): " + "; ".join(f"{k} {three(np.abs(d[k]))}" for k in ARMS) + f". At 80 {part(q['level'], q['today']):.2f} of today's ({D1_SHARE} at most), nearer in {better('level', 'today'):.0f} of 100 drawings of planes ({SIDE}): {W['D1 here']}, and the pairs are the table's.")
    least = {k: np.abs(d[k])[as_written(L["up_level"]).ravel()[at] > DL.FLOOR + .01] for k in ("today", "level")}
    say(f"   D5, THE NULL: =against farther than today in {better('today', 'against'):.0f} of 100 ({SIDE}): {W['D5']}{'. THE JUDGE CAN NOT SEE THIS CHANGE: D1 IS VOID' if W['D5'] == 'VOID' else ''}. A print: {n - len(least['level'])} of those {n} squares are written the least there is, 4 in, for their plane lies that near its walk's ground or under it, and there no floor can be level; on the other {len(least['level'])}, in, 50/80/95: today {three(least['today'])}, level {three(least['level'])}.")
    say(f"   LEVEL-PAIR grid {L['grid']} map {b.name}: at 80, in: today {q['today']:.2f} level {q['level']:.2f} one {q['one']:.2f} against {q['against']:.2f}; squares {n} planes {np_}.")
    x, y = np.abs(d["today"]), np.abs(d["level"]); P = np.unique(of); say(f"   BOTH WAYS, a print: of those squares {f(y < x - .5)} brought nearer by half an inch or more, {f(y > x + .5)} farther; of the planes {sum(np.percentile(y[of == p], 80) < np.percentile(x[of == p], 80) for p in P)} nearer at 80, {sum(np.percentile(y[of == p], 80) > np.percentile(x[of == p], 80) for p in P)} farther. The planes' own lean of the ground, 20/50/80: {three(t[P - 1, 3], '{:.0f}', (20, 50, 80))}%.")
    # D2, THE HEIGHT ITSELF, by the twin's levels of a deck or a raised thing
    at = np.flatnonzero(ok); was, now, one = (as_written(L[k]).ravel()[at] for k in ("today", "up_level", "up_one")); e0, e1, e2 = (DJ.near(tw, b, at, h, (1, 2)) for h in (was, now, one)); k = np.isfinite(e0) & (np.minimum(np.abs(e0), np.abs(e1)) <= D2_WITHIN); inside = DJ.places(tw, b, at)[1]; k &= ~inside
    if k.sum() < D2_TOLD:
        W["D2"] = W["D4"] = "NOT TOLD"; say(f"   D2, THE HEIGHT: NOT TOLD, the twin has a deck or a raised level within {D2_WITHIN:.0f} ft of {f(k)} squares ({D2_TOLD} asked). D4: NOT TOLD for the same.")
    else:
        A, B, C = (np.percentile(np.abs(v[k]) * 12, (50, 80)) for v in (e0, e1, e2)); W["D2"], W["D4"] = word((B <= A + D2_MORE + 1e-9).all()), word((B <= C + D2_MORE + 1e-9).all()); say(f"   D2, THE HEIGHT, against the twin's nearest level of a deck or a raised thing within {D2_WITHIN:.0f} ft, {f(k)} squares: off by, in at 50/80, today {A[0]:.1f}/{A[1]:.1f}, now {B[0]:.1f}/{B[1]:.1f} ({D2_MORE} more at most); the twin's less the map's in the middle {np.median(e0[k]) * 12:+.1f} -> {np.median(e1[k]) * 12:+.1f}: {W['D2']}. D4, THE RIVAL, by the same boards, for D1 reads =one as today (one number a plane, whatever number): off by {C[0]:.1f}/{C[1]:.1f} (level's no more than that and {D2_MORE}): {W['D4']}.")
    o = WS.on_level(tw, b, at, was) if len(at) else np.zeros(0); g = (o == 0) & ~inside; say(f"   WHERE THE TWIN HAS ONLY GROUND, {f(g)} of those squares, the height today {three(was[g] / FT, at=(20, 50, 80))} ft, now {three(now[g] / FT, at=(20, 50, 80))}: CREDITED TO NOTHING, a false deck written lower is a false deck.")
    if box is not None:
        if arm not in ("level", "one") or W.get("D0") != "HOLDS" or W["D1 here"] != "HOLDS" or W["D5"] != "HOLDS" or W["D2"] == "FAILS":
            W["D6"] = "NOT OPENED"; say("   D6, the lock box: NOT OPENED: the map must be made with the word, D0, D1 at this grid and D5 hold, and D2 not fail.")
        else:
            _, d, at = level(L, box(), b); n = len(at); x, y = (np.percentile(np.abs(d[k]), 80) if n else np.nan for k in ("today", arm)); W["D6"] = "NOT TOLD" if n < D6_SQ else word(y < x); say(f"   D6, THE LOCK BOX, opened, FRESH: {n} squares ({D6_SQ} asked), at 80 today {x:.1f} in, now {y:.1f}: {W['D6']}.")
    say(f"   THE WORDS OF 6.111 HERE: {W}. D1's pairs and D3 are the table's (small_judge.py table)."); return W


# ---------------------------------------------------------------- self-test

def selftest(say=print):
    import tempfile

    import deck_level as DL
    import deck_own_judge as DJ
    import own_ground_judge as OJ
    import small_judge as SJ
    import small_seen as SS
    import walls_split as WS
    H, W = 60, 80; y, x = np.indices((H, W)); land = .22 * FT * y + .04 * FT * x; r = np.random.default_rng(3); up = {k: np.full((H, W), np.nan) for k in ARMS}; plane = np.zeros((H, W), int); T = []
    for i in range(6):                                 # six level floors on that land, the last in the lock box
        m = np.zeros((H, W), bool); c = 2 + 13 * i; m[20:28, c:c + (6 if i < 5 else 9)] = True; lev = land[m].max() + 1.2 * FT; hm = float(np.median(lev - land[m])); h = DL.heights(lev, land + r.normal(0, .01, (H, W)), hm, m); plane[m] = i + 1; up["today"][m] = hm; [up[k].__setitem__(m, h[k][m]) for k in ARMS[1:]]; T.append([0, hm, hm, 22, 1, 30, 30, 30, 30])
    ok = plane > 0; saved = OJ.twin_ground, DJ.near, WS.on_level, DJ.places, SS.against; truth = np.where(ok, land * 0, 0.)
    try:
        inn = x > 66; OJ.twin_ground = lambda tw, *a: (np.where(inn == bool(tw), land + tilt * y, np.nan), None, None, None); tilt = 0.
        lift = 0.; DJ.near = lambda tw, m, at, u, kinds=(1,): (np.where(plane.ravel()[at] < 3, up["level"].ravel()[at] + lift - u, np.nan)) / FT; WS.on_level = lambda tw, m, at, u: np.where(plane.ravel()[at] < 3, 1, 0); DJ.places = lambda tw, m, at: (0 * at, inn.ravel()[at]); SS.against = lambda a, b: ("HOLDS", "D0: HOLDS")
        with tempfile.TemporaryDirectory() as t:
            def put(nm, arm, **more):
                d = f"{t}/{nm}"; os.makedirs(d, exist_ok=True); np.savez(f"{d}/square-tops.npz", **{**dict(lvl_arm=arm, lvl_ok=ok, lvl_wrote=ok, lvl_plane=plane, lvl_today=np.where(ok, up["today"], 0), lvl_t=np.array(T, float), **{f"lvl_up_{k}": up[k] for k in ARMS[1:]}), **more}); return SJ.Map(nm, ok * False, truth), d
            a, b, w = put("aa", "why"), put("bb", "level"), put("ww", "why", gund_arm="at26"); out = []; v = judge(a[0], b[0], 0, lambda: 1, (a[1], b[1]), out.append); assert v == {"D0": "HOLDS", "D1 here": "HOLDS", "D4": "HOLDS", "D5": "HOLDS", "D2": "HOLDS", "D6": "HOLDS"} and all(len(s) < 890 for s in out), (v, out)
            m = SJ.LEVEL.search("\n".join(out)); assert m and m[1] == "at00" and float(m[4]) < 2.5 < float(m[3]) and (int(m[7]), int(m[8])) == (240, 5), out
            [say("    |" + s[:260]) for s in out[2:5]]; v = judge(None, w[0], 0, lambda: 1, (None, w[1]), out.append); assert v["D6"] == "NOT OPENED" and "grid at26" in out[-6], (v, out[-7:])
            lift = .05; assert judge(a[0], b[0], 0, None, (a[1], b[1]), lambda *_: None)["D2"] == "HOLDS"
            # a floor sunk to the least that is written follows the ground: it is not level, and D1 says so (10 of the design's list)
            keep = up["level"].copy(); up["level"] = np.where(ok, DL.FLOOR, np.nan); c = put("cc", "level"); assert judge(a[0], c[0], 0, None, (a[1], c[1]), out.append)["D1 here"] == "FAILS"
            # sunk to 4 in while the twin's boards stand a foot over that: D2 fails
            DJ.near = lambda tw, m, at, u, kinds=(1,): np.where(plane.ravel()[at] < 3, up["today"].ravel()[at] - u, np.nan) / FT; assert judge(a[0], c[0], 0, None, (a[1], c[1]), out.append)["D2"] == "FAILS"
            # the null no farther than today: VOID; three planes: NOT TOLD
            up["level"] = keep; was = up["against"]; up["against"] = up["today"]; c = put("dd", "level"); assert judge(a[0], c[0], 0, None, (a[1], c[1]), out.append)["D5"] == "VOID"; up["against"] = was; c = put("ee", "level", lvl_ok=ok & (plane < 4)); assert judge(a[0], c[0], 0, None, (a[1], c[1]), out.append)["D1 here"] == "NOT TOLD"; c = put("ff", "level", lvl_ok=ok & False); assert judge(a[0], c[0], 0, None, (a[1], c[1]), out.append)["D1 here"] == "NOT TOLD" and max(map(len, out)) < 890
    finally:
        OJ.twin_ground, DJ.near, WS.on_level, DJ.places, SS.against = saved
    say("deck_level_judge selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        raise SystemExit(__doc__)
