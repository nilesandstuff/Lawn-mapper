import sys, pickle, time, numpy as np
from finder import *
w = pickle.load(open("brushy101.pkl", "rb")); T = truth(w); print("stems that can be found", T["can"].sum())
for rec, lam, kind, sig in ((.5, 1, "half", 3), (.35, 1, "half", 3), (.8, .2, "half", 1)):
    P, st = draw(w, rec, lam, kind, sig, 1); C = np.array([p["c"][:2] for L in P for p in L]); print(rec, lam, kind, sig, {k: round(v, 2) for k, v in st.items()}, len(C))
    t0 = time.time(); b = B(spells(P), sig); t1 = time.time(); F = b.seek(); t2 = time.time(); print(f"  tracks {len(b.T)} {t1-t0:.0f} s, seek {t2-t1:.0f} s, {len(F)}")
    N = {}
    for a, h in enumerate(NULLS):
        n = B(spells([TV.null(p, h, np.random.default_rng((7, a, i))) for i, p in enumerate(P)]), sig); N[h] = [n.seek()]
    for two in (0, 1, 2):
        G = told(F, C, two); M = {h: [told(x, C, two) for x in L] for h, L in N.items()}
        for t in (6, 10, 15, 20, 30, 40):
            print("  two", two, "bar", t, mark([f for f in G if f["score"] >= t], T), {h: sum(f["score"] >= t for f in L[0]) for h, L in M.items()})
    print("  bar", bar_of(told(F, C), {h: [told(x, C) for x in L] for h, L in N.items()}), f"{time.time()-t0:.0f} s", flush=True)
