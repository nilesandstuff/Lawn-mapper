#!/usr/bin/env python3
"""ARE THE LINES FOR THE MAP THE BENCH'S OWN? (docs/TWIN-TUNING.md 6.87 (8), its second row: `live` gives the lines `run carry=yes` kept, foot for foot, 95 in 100 within 1 in; under 80 STOP.)

  python -I eave_same.py <eave-carry-<run>.json as the bench kept it> <roof-edges.json of `live`, from the same files>      | --selftest

Each foot of the bench's A lines (measured, carried, bridged; B's, by names alone, are not in the map's file) is asked of the lines the map would have of the SAME walk: how
far off the nearest foot is, and whether it is called the same. And the other way round: what `live` has and the bench had not. Lengths and counts alone are printed, never
a place. A walk the bench let in by name (stands=) has its lines set apart: they must be there and say laid false."""
import json
import sys

import numpy as np

FT, IN = .3048, .0254
CLS = ("depth", "carried", "between")


def points(a, b, n):
    """The middles of n feet from a to b"""
    a, b = np.array(a, float), np.array(b, float); return a + (np.arange(n)[:, None] + .5) / n * (b - a)


def bench(d):
    """-> by walk [(places, class)] of the kept file's A feet"""
    out = {}
    for e in d["edges"]:
        if e["kind"] in CLS:
            n = max(1, round(float(np.linalg.norm(np.subtract(*e["ends"]))) / FT)); out.setdefault(str(d["walks"][e["walk"]]), []).append((points(*e["ends"], n), [CLS.index(e["kind"])] * n, [True] * n))
    return {w: tuple(np.concatenate(q) for q in zip(*v)) for w, v in out.items()}


def ours(d):
    """-> the same of the map's file: its runs count feet from a, and the feet are even between a and b"""
    out = {}
    for x in d["lines"]:
        a, b = np.array(x["a"], float), np.array(x["b"], float); u = (b - a) / np.linalg.norm(b - a) * FT
        for r in x["runs"]:
            q = np.arange(r["from"], r["to"]); out.setdefault(str(x["walk"]), []).append((a + (q[:, None] + .5) * u, [CLS.index(r["cls"])] * len(q), [bool(x["laid"])] * len(q)))
    return {w: tuple(np.concatenate(q) for q in zip(*v)) for w, v in out.items()}


def near(A, B):
    """Each foot of A: how far off B's nearest is (in), and whether it is called the same"""
    if B is None:
        return np.full(len(A[0]), np.inf), np.zeros(len(A[0]), bool)
    D = np.linalg.norm(A[0][:, None] - B[0][None], axis=2); i = D.argmin(1); return D[np.arange(len(D)), i] / IN, A[1] == B[1][i]


def judge(kept, live, say=print):
    """-> the word, and the share of the laid walks' feet within an inch"""
    K, L = bench(kept), ours(live); d_all, same_all, more = [], [], []
    for w in sorted({*K, *L}):
        k, l = K.get(w), L.get(w); d, s = near(k, l) if k else (np.zeros(0), np.zeros(0, bool)); m = near(l, k)[0] if l else np.zeros(0); laid = bool(l[2].any()) if l else None
        say(f"  walk {w}: the bench {len(d)} ft, within 1 in of the map's {int((d <= 1).sum())}, called the same {int((s & (d <= 1)).sum())}; the map's {len(m)} ft, of them {int((m > 1).sum())} the bench had not" + ("; NOT LAID: its lines are set apart from the word (grey on the map, unless they stand by its ties)" if laid is False else ""))
        if laid is not False:
            d_all.append(d); same_all.append(s & (d <= 1)); more.append(m)
    d, s, m = (np.concatenate(q) if q else np.zeros(0) for q in (d_all, same_all, more))
    if not len(d):
        say("THE SAME LINES (6.87 (8)): VOID, the bench kept no foot of a laid walk."); return "VOID", None
    p = 100 * float((d <= 1).mean()); word = "GO" if p >= 95 else "STOP" if p < 80 else "BETWEEN"
    say(f"THE SAME LINES (6.87 (8)): {word}. {p:.1f} in 100 of the bench's {len(d)} ft within 1 in, {100 * float(s.mean()):.1f} called the same as well; {int((m > 1).sum())} ft of the map's {len(m)} the bench had not."); return word, p


def selftest():
    kept = dict(walks=["1", "2"], edges=[dict(kind=c, walk=0, ends=[[0, i * FT, 3], [0, (i + n) * FT, 3]]) for c, i, n in (("depth", 0, 4), ("carried", 4, 4), ("between", 8, 2), ("carried", 10, 30))] + [dict(kind="names", walk=-1, ends=[[9, 0, 3], [9, 1, 3]])])
    line = lambda off, laid=True, walk="1", n=40: dict(walk=walk, laid=laid, a=[off, 0, 3], b=[off, n * FT, 3], runs=[dict(cls=c, **{"from": f, "to": t}) for c, f, t in (("depth", 0, 4), ("carried", 4, 8), ("between", 8, 10), ("carried", 10, n))])  # noqa: E731
    q = lambda s: None  # noqa: E731
    assert judge(kept, dict(lines=[line(0)]), q) == ("GO", 100.) and judge(kept, dict(lines=[line(.02), line(0, False, "2")]), q)[0] == "GO"
    assert judge(kept, dict(lines=[line(.05)]), q)[0] == "STOP" and judge(kept, dict(lines=[line(0, n=35)]), q)[0] == "BETWEEN" and judge(kept, dict(lines=[]), q)[0] == "STOP" and judge(kept, dict(lines=[line(0, walk="2")]), q)[0] == "STOP"
    told = []; judge(kept, dict(lines=[line(0), line(1)]), told.append); assert "40 ft of the map's 80 the bench had not" in told[-1] and "100.0 called the same" in told[-1]
    assert judge(dict(walks=["1"], edges=[]), dict(lines=[]), q)[0] == "VOID"
    print("eave_same.py self-test: ok")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]:
        selftest()
    else:
        sys.exit(0 if judge(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))[0] != "VOID" else 1)
