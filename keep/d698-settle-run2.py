"""As run.py, with the SECOND BAR: the finds over the first bar keep their detections, and the nulls are drawn again on what is left. [wood, rec, lam, kind, sig, judge, seed, pd, told sig, worse laying, share test]"""
import sys, json, pickle, time
from finder import *


def without(P, b, up, walks):
    """Photos of these walks less the detections the finds stand on, and what overlaps them"""
    gone = {}
    for f in up:
        for i, p, z, *_ in f["use"]: gone.setdefault((i, p), []).append(z - b.S[i].SP[p])
    at = {(b.S[i].walk, b.S[i].P[p]["t"]): v for (i, p), v in gone.items()}; out = []
    for w in walks:
        L = []
        for p in P[w]:
            v = at.get((w, p["t"])); s = p["s"]
            if v:
                k = np.ones(len(s), bool)
                for z in v: k &= np.minimum(s[:, 0] + s[:, 1] / 2, s[z, 0] + s[z, 1] / 2) - np.maximum(s[:, 0] - s[:, 1] / 2, s[z, 0] - s[z, 1] / 2) < .15 * np.minimum(s[:, 1], s[z, 1]); k[z] = False
                p = dict(p, s=s[k])
            L.append(p)
        out.append((w, L))
    return out


def scen(a):
    d = [None, None, None, None, None, 0, 1, .5, None, 0.]; d[:len(a)] = a; wood, rec, lam, kind, sig, jd, seed, pd, ts, worse = d; seed = int(seed); ts = ts or max(sig, 2)
    t0 = time.time(); w = pickle.load(open(wood + ".pkl", "rb")); T = truth(w); P, st = draw(w, rec, lam, kind, sig, seed, worse); Cw = [np.array([p["c"][:2] for p in L]) for L in P]; b = B(spells(P), ts, pd); wh = np.array([s.walk for s in b.S]); C = np.concatenate(Cw)
    mk = lambda Q, k, h, d: B([s for i, L in Q for s in TV.grouped(TV.null(L, h, np.random.default_rng((7, k, i, d))), i)], ts, pd)  # noqa: E731
    N = {h: [mk(list(enumerate(P)), k, h, d) for d in range(5)] for k, h in enumerate(NULLS)}
    def bars(leave):
        C_ = np.concatenate([c for i, c in enumerate(Cw) if i != leave]); F = told(b.seek(None if leave < 0 else wh != leave), C_); M = {h: [told(n.seek(None if leave < 0 else np.array([s.walk for s in n.S]) != leave), C_) for n in L] for h, L in N.items()}; t = bar_of(F, M)
        if t is None: return F, M, None, None, None
        up = [f for f in F if f["score"] >= t]; Q = without(P, b, up, [i for i in range(len(P)) if i != leave]); M2 = {h: [told(mk(Q, k, h, 5 + d).seek(), C_) for d in range(5 if leave < 0 else 3)] for k, h in enumerate(NULLS)}; t2 = next((x for x in BARS if 15 <= x <= t and max(np.mean([sum(f["score"] >= x for f in d) for d in L]) for L in M2.values()) <= .1 * sum(f["score"] >= x for f in F)), t); return F, M, t, M2, t2
    F, M, t, M2, t2 = bars(-1); up = [f for f in F if t2 is not None and f["score"] >= t2]; r = dict(a=a, st={k: round(float(v), 2) for k, v in st.items()}, bar=t2, bar1=t, first=list(mark([f for f in F if t and f["score"] >= t], T).values()), **mark(up, T), score={x: list(mark([f for f in F if f["score"] >= x], T).values()) for x in (10, 15, 20, 25, 30, 40)})
    X, O = T["X"], T["O"]; r["finds"] = [(round(f["score"], 1), f["photos"], f["held"], round(f["r"] * 24, 1), round(float(np.hypot(*(X[:, :2] - f["fine"]).T).min()) if len(X) else 99., 2), round(float(np.hypot(*(O - f["fine"]).T).min()), 2)) for f in F]
    if jd:
        G = [bars(o) for o in range(len(P))]; r["bars"] = [g[4] for g in G]
        V = judge(b, C, r["bars"], [g[0] for g in G]); s = TS.shares(V); r.update(places=len(V), shown=round(s[0], 2), moved=round(s[2], 2), passed=round(s[1], 2), mpassed=round(s[3], 2), word=TS.rule(len(up), V)[0])
        good = [bool(len(X)) and np.hypot(*(X[:, :2] - v[4][0]["find"]["fine"]).T).min() < 1 for v in V]; r["shown_good"] = [sum(v[0] >= .5 for v, g in zip(V, good) if g), sum(good), sum(v[0] >= .5 for v, g in zip(V, good) if not g), len(good) - sum(good)]
    r["s"] = round(time.time() - t0); return r
