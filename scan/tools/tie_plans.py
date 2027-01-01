#!/usr/bin/env python3
"""TWO WAYS OF PLACING THE SAME WALKS, JUDGED BY THEIR OWN PHOTOS (core session, 2026-12-23; docs/TWIN-TUNING.md 6.23).

  python -I scan/tools/tie_plans.py <ties.npz> <folder> <name,name> <walk> ...

<folder>/plan-<name>/<walk>/onref.json is where each way puts the walk, <folder>/raw-<walk> the walk as the phone sent it (its track says how far it had
walked at each second). A photo tie (photo_ties.py) is one spot of the lot seen from two walks: how far apart the two stand on the map is how far the
placing is wrong about them, together. Neither way ever saw a tie, so both may be judged by all of them. Only ties BOTH ways place are counted, so that a way does
not win by leaving out what it does badly; how many each places is said beside. On the plan, in inches; nothing of where.
Where the FIRST way is the walks' own laying (the live map), its ties are told apart by whether it had both their ends laid (it saw those: a test that leans to it), one, or none (it used none of these at the end: the fair ones).
OF THE FAIR ONES ONLY THOSE WITH EVERY END LAID BY ONE WAY OR THE OTHER SAY HOW GOOD THE SECOND WAY'S LAYING IS (2026-12-25): a walk put right stands FARTHER from a neighbour that neither way laid, for on the bent map both were out the same way.
On a made-up lot two walks came from 14 in to 2.4 and the fair ties' worst twentieth went from 27.5 to 29.8 in by two to four such ties. Those are said apart.

  ... --keep <far.npz>          how far apart each tie stands, by each way, and which of these it is: kept to be put together with another share's
  ... --had <ties.npz>          the ties the second way WAS given: of the kept-back ones, those of a spell of 10 s it had other ties of are told from the rest (the tiles are 18 ft, and a spell may see over the edge of one)
  python -I scan/tools/tie_plans.py pool <far.npz> ...      the shares put together, tie by tie
  python -I scan/tools/tie_plans.py became <graph folder> <walk> ...      what a laying from the live map made of it: which walks it left as they were, which it laid; and a mark of what it began from and was judged by
"""
import hashlib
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


def ends_left(Z, all_, top, n, ids):
    """for each tie's two ends, whether way n LEFT that end where it was (left_at) -> (2, ties) bools, and whether any walk of it is laid at all"""
    L, laid = np.ones((2, len(Z["wa"])), bool), False
    for i, x in enumerate(all_):
        f = os.path.join(top, f"plan-{n}", x, "onref.json")
        if x not in ids or not os.path.isfile(f) or json.load(open(f)).get("by") != "the walks together":
            continue
        laid = True
        for k, side in enumerate("ab"):
            m = Z[f"w{side}"] == i
            if m.any():
                L[k][m] = left_at(os.path.join(top, f"plan-{n}", x), odo_at(os.path.join(top, f"raw-{x}"), Z[f"t{side}"][m]))
    return L, laid


def kinds(Z, F, L, had=None):
    """What each tie is -> dict of (ties,): kind (0 both ends laid by the first way, 1 one, 2 none), out (an end laid by NEITHER way), spell (a number for the two walks and the 10 s of the first), had (the second way was
    given another tie of the same two walks within 10 s on both; -1 not asked)"""
    _, spell = np.unique(np.stack([Z["wa"], Z["wb"], np.floor(Z["ta"] / 10)], 1), axis=0, return_inverse=True); q = dict(kind=F.sum(0), out=(F & L).any(0), spell=spell.ravel(), had=np.full(len(Z["wa"]), -1))
    if had is not None:
        T = np.load(had); name = [str(x) for x in Z["walks"]]; to = np.array([name.index(str(x)) if str(x) in name else -1 for x in T["walks"]]); a, b = to[T["wa"]], to[T["wb"]]; near = lambda x, y: np.abs(x - y) < 10  # noqa: E731
        q["had"] = np.array([((a == i) & (b == j) & near(T["ta"], u) & near(T["tb"], v) | (a == j) & (b == i) & near(T["ta"], v) & near(T["tb"], u)).any() for i, j, u, v in zip(Z["wa"], Z["wb"], Z["ta"], Z["tb"])], int)
    return q


def by_ends(names, D, q):
    """The ties by how many of their ends the first way had laid; and of the fair ones those the second way's laying is to be judged by"""
    a, b = names[:2]; tell = lambda nm, m, pre="  ties with ": print(f"{pre}{nm}: {m.sum()}; " + "; ".join(f"{n} {spread(D[n][m])}" for n in names)); kind, fair = q["kind"], q["kind"] > 0; ask = fair & ~q["out"]  # noqa: E731
    tell(f"BOTH ends laid by {a} (it saw these: no fair test)", kind == 0); tell(f"ONE end laid by {a}", kind == 1); tell(f"NO end laid by {a}", kind == 2); tell(f"an end {a} NEVER LAID, the two before together: THE FAIR ONES", fair)
    tell("an end NEITHER laid (it says nothing of the laying: what is put right stands off a neighbour that is not)", fair & q["out"], "    of those, "); tell(f"every end laid by {a} or by {b}: THE ONES THE RULE ASKS", ask, "    of those, ")
    if ask.any():
        d = np.array([np.median((D[b] - D[a])[ask & (q["spell"] == k)]) for k in np.unique(q["spell"][ask])]); print(f"      by spells of 10 s with one other walk ({len(d)}): {b} nearer by an inch or more in {100 * np.mean(d < -1):.0f}%, farther in {100 * np.mean(d > 1):.0f}%")
    if (q["had"][ask] >= 0).any():
        tell("of a spell the laying had other ties of", ask & (q["had"] == 1), "      "); tell("of no spell the laying had a tie of", ask & (q["had"] == 0), "      ")
        m = ask & (q["had"] == 0); d = np.array([np.median((D[b] - D[a])[m & (q["spell"] == k)]) for k in np.unique(q["spell"][m])])
        if len(d):
            print(f"        by spells of 10 s ({len(d)}): {b} nearer by an inch or more in {100 * np.mean(d < -1):.0f}%, farther in {100 * np.mean(d > 1):.0f}%")


def spread(v):
    return "/".join(f"{x:.1f}" for x in np.percentile(v, [50, 80, 95])) + f" in, over 2 ft {100 * np.mean(v > 24):.0f}%" if len(v) else "none"


def pool(files):
    Q = [np.load(f) for f in files]; names = [str(x) for x in Q[0]["names"]]; D = {n: np.concatenate([q[n] for q in Q]) for n in names}; print(f"THE {len(files)} SHARES PUT TOGETHER, tie by tie: {len(D[names[0]]):,} ties; " + "; ".join(f"{n} {spread(D[n])}" for n in names))
    q = {k: np.concatenate([x[k] for x in Q]) for k in ("kind", "out", "had")} | dict(spell=np.concatenate([x["spell"] + 1000000 * i for i, x in enumerate(Q)])); by_ends(names, D, q); return names, D, q


def became(graph, ids):
    """One laying kept by the bench (tune-measure.sh lay start=live): graph-<walk>.json what it made, start-<walk>.json what it began from"""
    r = lambda n: json.load(open(os.path.join(graph, n))) if os.path.isfile(os.path.join(graph, n)) else None; G = r("graph.json") or {}; by = "the walks together"; same = lambda x: {k: v for k, v in x.items() if k not in ("out", "refused")}  # noqa: E731
    W = {i: (r(f"start-{i}.json"), r(f"graph-{i}.json")) for i in ids}; W = {i: x for i, x in W.items() if x[0] and x[1]}
    if not W:
        return
    stood = {i for i, (a, b) in W.items() if same(a) == same(b)}; laid = {i for i in W if W[i][0].get("by") == by}
    if G.get("believe") is not True or len(stood) == len(W):
        print(f"  STOOD DOWN: laid is live, all {len(W)} walks. Why: {'; '.join(f'{k}: ' + (', '.join(v) if isinstance(v, list) else str(v)) for k, v in (G.get('stood_down') or dict(why=G.get('why'))).items())[:300]}")
    else:
        print(f"  BELIEVED: {len(stood & laid)} walks stand as an earlier night laid them, {len(laid - stood)} of those are laid again, {len(set(W) - laid - stood)} never laid are laid now, {len(stood - laid)} stay where the map had them.")
    # (a run and its control are set beside one another only where these are the same: the ties by which walks and when, for the tying itself is not the same to the last figure from run to run)
    m = hashlib.sha1(json.dumps([[i, W[i][0]["windows"]] for i in sorted(W)]).encode()).hexdigest()[:8]; f = os.path.join(graph, "back.npz"); t = "none"
    if os.path.isfile(f):
        Z = np.load(f); w = [str(x) for x in Z["walks"]]; t = f"{len(Z['wa'])} ties, " + hashlib.sha1(json.dumps(sorted([w[a], w[b], round(float(u)), round(float(v))] for a, b, u, v in zip(Z["wa"], Z["wb"], Z["ta"], Z["tb"]))).encode()).hexdigest()[:8]
    print(f"  Began from {len(W)} walks, mark {m}; judged by {t}. (A control is this one's only where both marks are the same.)")


def main(ties, top, names, ids, keep=None, had=None):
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
    q = spread
    print(f"SPOTS SEEN ON TWO WALKS, HOW FAR APART EACH WAY PUTS THEM: {both.sum():,} placed both ways of {two.sum():,}")
    for n in names:
        print(f"  {n}: places {np.isfinite(D[n][two]).sum():,}; apart {q(D[n][both])} (50 / 80 / 95%)")
    for i, x in enumerate(all_):
        m = both & ((Z["wa"] == i) | (Z["wb"] == i))
        if x in ids:
            print(f"  walk {x}: {m.sum()} ties; " + "; ".join(f"{n} {q(D[n][m])}" for n in names))
    for x in ids if len(names) > 1 else ():
        print(f"  walk {x}, how far {names[1]} lies from {names[0]}, ft, every 25 ft walked: {along(top, names, x)}")
    L, laid = ends_left(Z, all_, top, names[-1], ids)
    if laid:
        for nm, m in (("both moved (the laying saw these: no proof)", ~L[0] & ~L[1]), ("one moved and one left (it used none of these at the end)", L[0] ^ L[1]), ("neither moved", L[0] & L[1])):
            m = m & both; print(f"  ties with {nm}: {m.sum()}; " + "; ".join(f"{n} {q(D[n][m])}" for n in names))
    F, first = ends_left(Z, all_, top, names[0], ids) if len(names) > 1 else (L, False); k = {a: v[both] for a, v in kinds(Z, F, L, had).items()}
    if first:
        by_ends(names, {n: D[n][both] for n in names}, k)
    if keep:
        np.savez_compressed(keep, names=np.array(names), **k, **{n: D[n][both] for n in names})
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
    a, more = sys.argv[1:], {}
    while a[-2:-1] and a[-2] in ("--keep", "--had"):
        more[a[-2][2:]] = a[-1]; a = a[:-2]
    pool(a[1:]) if a[0] == "pool" else became(a[1], a[2:]) if a[0] == "became" else main(a[0], a[1], a[2].split(","), a[3:], **more)
