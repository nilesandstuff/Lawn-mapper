#!/usr/bin/env python3
"""TWO WAYS OF PLACING THE SAME WALKS, JUDGED BY THEIR OWN PHOTOS (core session, 2026-12-23; docs/TWIN-TUNING.md 6.23).

  python -I scan/tools/tie_plans.py <ties.npz> <folder> <name,name> <walk> ...

<folder>/plan-<name>/<walk>/onref.json is where each way puts the walk, <folder>/raw-<walk> the walk as the phone sent it (its track says how far it had
walked at each second). A photo tie (photo_ties.py) is one spot of the lot seen from two walks: how far apart the two stand on the map is how far the
placing is wrong about them, together. Neither way ever saw a tie, so both may be judged by all of them. Only ties BOTH ways place are counted, so that a way does
not win by leaving out what it does badly; how many each places is said beside. On the plan, in inches; nothing of where.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_lag as TL  # noqa: E402
import walk_graph as WG  # noqa: E402

IN = 39.3701


def odo_at(raw, t):
    a = np.concatenate([np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]).astype(float)
    a = a[np.isfinite(a[:, :2]).all(1)]; a = a[np.argsort(a[:, 0], kind="stable")]
    return np.interp(t, a[:, 0], a[:, 1])


def put(plan, odo, P):
    """the ties' own [x, -z, y] (photo_ties.py) at these metres walked -> the map's e, n (nan where the way places nothing)"""
    if not os.path.isfile(os.path.join(plan, "onref.json")):
        return np.full((len(P), 2), np.nan)
    M = WG.today(dict(raw=plan), odo); c, s = np.cos(M[:, 0]) * M[:, 3], np.sin(M[:, 0]) * M[:, 3]; x, y = P[:, 0], P[:, 1]
    return np.stack([c * x - s * y + M[:, 1], s * x + c * y + M[:, 2]], 1)


def along(top, names, x):
    """how far the second way lays the walk's own path from where the first does, every 25 ft walked: distances alone, nothing of where or which way -> a line"""
    raw = os.path.join(top, f"raw-{x}"); a = np.concatenate([np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]).astype(float)
    a = a[np.isfinite(a[:, :5]).all(1)]; a = a[np.argsort(a[:, 1], kind="stable")]; o = np.arange(a[0, 1] + 3.81, a[-1, 1], 7.62)
    if not len(o):
        return "too short"
    q = a[np.clip(np.searchsorted(a[:, 1], o), 0, len(a) - 1)]; P = np.stack([q[:, 2], -q[:, 4]], 1); A, B = (put(os.path.join(top, f"plan-{n}", x), q[:, 1], P) for n in names[:2]); d = np.hypot(*(A - B).T) * IN / 12
    return " ".join("-" if not np.isfinite(v) else f"{v:.0f}" for v in d)


def said_at(top, n, x, odo):
    """how well the stretch a moment stands in was spoken for (onref.json `said`, twin-onref.mjs eachSaid) -> share, nan where nothing was asked or too little to go by"""
    f = os.path.join(top, f"plan-{n}", x, "onref.json"); s = (json.load(open(f)).get("said") or []) if os.path.isfile(f) else []
    if not s:
        return np.full(len(odo), np.nan)
    c = np.array([q["c"] for q in s]); i = np.abs(np.asarray(odo, float)[:, None] - c).argmin(1); v = np.array([q["share"] if q["n"] >= 150 else np.nan for q in s], float)[i]
    return np.where(np.abs(c[i] - odo) <= 30, v, np.nan)


def left_at(plan, odo):
    """whether the walks' own laying (walk_graph.py) LEFT a walk where it was at these metres walked: the whole walk out, or a part of it, whose windows carry no sureness (as_today) -> bools, or None: not its file"""
    f = os.path.join(plan, "onref.json"); o = json.load(open(f)) if os.path.isfile(f) else {}
    if o.get("by") != "the walks together" or o.get("out") or o.get("refused"):
        return np.ones(len(odo), bool)
    c = np.array([w["c"] for w in o["windows"]], float); sd = np.array([w.get("sd") is None for w in o["windows"]])
    return sd[np.abs(np.asarray(odo, float)[:, None] - c).argmin(1)]


def main(ties, top, names, ids):
    Z = np.load(ties); all_ = [str(x) for x in Z["walks"]]; D = {}; two = Z["wa"] != Z["wb"]
    for n in names:
        e = {}
        for side in "ab":
            w, t, P, out = Z[f"w{side}"], Z[f"t{side}"], Z[f"P{side}"], np.full((len(Z["wa"]), 2), np.nan)
            for i, x in enumerate(all_):
                m = w == i
                if x in ids and m.any():
                    out[m] = put(os.path.join(top, f"plan-{n}", x), odo_at(os.path.join(top, f"raw-{x}"), t[m]), P[m])
            e[side] = out
        D[n] = np.hypot(*(e["a"] - e["b"]).T) * IN
    both = two & np.all([np.isfinite(D[n]) for n in names], 0)
    q = lambda v: "/".join(f"{x:.1f}" for x in np.percentile(v, [50, 80, 95])) + f" in, over 2 ft {100 * np.mean(v > 24):.0f}%" if len(v) else "none"  # noqa: E731
    print(f"SPOTS SEEN ON TWO WALKS, HOW FAR APART EACH WAY PUTS THEM: {both.sum():,} placed both ways of {two.sum():,}")
    for n in names:
        print(f"  {n}: places {np.isfinite(D[n][two]).sum():,}; apart {q(D[n][both])} (50 / 80 / 95%)")
    for i, x in enumerate(all_):
        m = both & ((Z["wa"] == i) | (Z["wb"] == i))
        if x in ids:
            print(f"  walk {x}: {m.sum()} ties; " + "; ".join(f"{n} {q(D[n][m])}" for n in names))
    for x in ids if len(names) > 1 else ():
        print(f"  walk {x}, how far {names[1]} lies from {names[0]}, ft, every 25 ft walked: {along(top, names, x)}")
    L, laid = np.ones((2, len(Z["wa"])), bool), False
    for i, x in enumerate(all_):
        f = os.path.join(top, f"plan-{names[-1]}", x, "onref.json")
        if x not in ids or not os.path.isfile(f) or json.load(open(f)).get("by") != "the walks together":
            continue
        laid = True
        for k, side in enumerate("ab"):
            m = Z[f"w{side}"] == i
            if m.any():
                L[k][m] = left_at(os.path.join(top, f"plan-{names[-1]}", x), odo_at(os.path.join(top, f"raw-{x}"), Z[f"t{side}"][m]))
    if laid:
        for nm, m in (("both moved (the laying saw these: no proof)", ~L[0] & ~L[1]), ("one moved and one left (it used none of these at the end)", L[0] ^ L[1]), ("neither moved", L[0] & L[1])):
            m = m & both; print(f"  ties with {nm}: {m.sum()}; " + "; ".join(f"{n} {q(D[n][m])}" for n in names))
    sh = np.full((2, len(Z["wa"])), np.nan)
    for k, side in enumerate("ab"):
        for i, x in enumerate(all_):
            m = Z[f"w{side}"] == i
            if x in ids and m.any():
                sh[k][m] = said_at(top, names[-1], x, odo_at(os.path.join(top, f"raw-{x}"), Z[f"t{side}"][m]))
    if np.isfinite(sh).any():
        low = np.where(np.isfinite(sh).any(0), np.nanmin(np.where(np.isfinite(sh), sh, 9.), 0), np.nan)
        for lo, hi in ((0, .2), (.2, .3), (.3, .4), (.4, .5), (.5, 1.01)):
            m = two & (low >= lo) & (low < hi); print(f"  ties whose worse stretch is spoken for by {100 * lo:.0f} to {100 * min(hi, 1):.0f}% of its squares: {m.sum()}; " + "; ".join(f"{n} {q(D[n][m & np.isfinite(D[n])])}" for n in names))
    d = D[names[1]][both] - D[names[0]][both] if len(names) > 1 else np.zeros(0)
    if len(d):
        k = np.stack([Z["wa"][both], Z["wb"][both], np.floor(Z["ta"][both] / 10)], 1); _, g = np.unique(k, axis=0, return_inverse=True); g = g.ravel(); mid = np.array([np.median(d[g == j]) for j in range(g.max() + 1)])
        print(f"  {names[1]} against {names[0]}, by spells of 10 s with one other walk ({len(mid)}): nearer by an inch or more in {100 * np.mean(mid < -1):.0f}%, farther in {100 * np.mean(mid > 1):.0f}%, the middle {np.median(mid):+.1f} in")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4:])
