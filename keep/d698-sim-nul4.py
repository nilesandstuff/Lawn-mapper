import pickle, sys
import finder, finder4
w = pickle.load(open("brushy101.pkl","rb"))
for m in (finder, finder4):
    T = m.truth(w); P, _ = m.draw(w, .5, .2, "stick", 3, 1); C = m.np.array([p["c"][:2] for L in P for p in L]); F = m.told(m.B(m.spells(P), 3).seek(), C); n = {h: m.told(m.B(m.spells([m.TV.null(p, h, m.np.random.default_rng((7, k, i))) for i, p in enumerate(P)]), 3).seek(), C) for k, h in enumerate(m.NULLS)}
    for t in (25, 30, 40, 50): print(m.__name__, t, list(m.mark([f for f in F if f["score"] >= t], T).values()), [sum(f["score"] >= t for f in n[h]) for h in n], flush=True)
