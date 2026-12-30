"""One scenario: python run.py <wood> <rec> <lam> <kind> <sig> <judge 0/1> [told pd]  -> one json line"""
import sys, json, pickle, time
from finder import *


def scen(a):
    wood, rec, lam, kind, sig, jd = a[:6]; seed = int(a[6]) if len(a) > 6 else 1; pd = a[7] if len(a) > 7 else .5; told_sig = a[8] if len(a) > 8 else max(sig, 2); DR = 2
    t0 = time.time(); w = pickle.load(open(wood + ".pkl", "rb")); T = truth(w); P, st = draw(w, rec, lam, kind, sig, seed, a[9] if len(a) > 9 else 0.); Cw = [np.array([p["c"][:2] for p in L]) for L in P]; C = np.concatenate(Cw); b = B(spells(P), told_sig, pd); wh = np.array([s.walk for s in b.S])
    N = {h: [B(spells([TV.null(p, h, np.random.default_rng((7, k, i, d))) for i, p in enumerate(P)]), told_sig, pd) for d in range(DR)] for k, h in enumerate(NULLS)}
    def all_of(only, C):
        F = told(b.seek(only), C); return F, {h: [told(n.seek(None if only is None else np.array([s.walk for s in n.S]) != leave), C) for n in L] for h, L in N.items()}
    leave = -1; F, M = all_of(None, C); t = bar_of(F, M); up = [f for f in F if t is not None and f["score"] >= t]; r = dict(a=a, st={k: round(float(v), 2) for k, v in st.items()}, bar=t, **mark(up, T), coarse6=mark(up, T, "at")["six"], score={x: list(mark([f for f in F if f["score"] >= x], T).values()) for x in (10, 15, 20, 25, 30, 40)}, null={x: [round(float(np.mean([sum(f["score"] >= x for f in d) for d in M[h]])), 1) for h in NULLS] for x in (10, 15, 20, 25, 30, 40)})
    X, O = T["X"], T["O"]; r["finds"] = [(round(f["score"], 1), f["photos"], f["held"], round(f["r"] * 24, 1), round(float(np.hypot(*(X[:, :2] - f["fine"]).T).min()) if len(X) else 99., 2), round(float(np.hypot(*(O - f["fine"]).T).min()), 2)) for f in F]
    if jd:
        bars, FF = [], []
        for leave in range(len(P)):
            CC = np.concatenate([c for i, c in enumerate(Cw) if i != leave]); f, m = all_of(wh != leave, CC); bars.append(bar_of(f, m)); FF.append(f)
        V = judge(b, C, bars, FF); s = TS.shares(V); r.update(bars=bars, places=len(V), shown=round(s[0], 2), moved=round(s[2], 2), passed=round(s[1], 2), mpassed=round(s[3], 2), word=TS.rule(len(up), V)[0])
    r["s"] = round(time.time() - t0); return r


if __name__ == "__main__":
    a = sys.argv[1:]; print(json.dumps(scen([a[0], float(a[1]), float(a[2]), a[3], float(a[4]), int(a[5])] + [float(x) for x in a[6:]]), default=str))
