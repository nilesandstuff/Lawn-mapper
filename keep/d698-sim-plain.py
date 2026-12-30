"""A: trunk_vote.py's own vote map, its stripes replaced by detections, nothing else changed; one draw of each null"""
import sys, json, pickle, time
from finder import *
G = TV._G


def go(a):
    wood, rec, lam, kind, sig = a; t0 = time.time(); w = pickle.load(open(wood + ".pkl", "rb")); T = truth(w); P, st = draw(w, rec, lam, kind, sig, 1); C = np.array([p["c"][:2] for L in P for p in L]); every = range(len(P)); TV.warm(); lo, hi = C.min(0) - TV.FAR, C.max(0) + TV.FAR; G.update(S={}, M={}, lat=(lo, np.ceil((hi - lo) / TV.STEP).astype(int) + 1)); F = {}
    for k, h in enumerate(("true", "turned", "dealt", "spell")):
        S = [TV.grouped(p if h == "true" else TV.null(p, h, np.random.default_rng((7, k, i))), i) for i, p in enumerate(P)]; E = TV.chance([s for L in S for s in L], 1); n = np.cumsum([0] + [len(L) for L in S]); G["S"] = {(h, i): (S[i], E[n[i]:n[i + 1]]) for i in every}; G["M"] = {(h, i): TV.laid_map((h, i)) for i in every}; F[h] = TV.told(TV.seek((h, tuple(every)))[0], C)[0]
    L = F.pop("true"); t = bar_of(L, {h: [f] for h, f in F.items()}); t6 = bar_of(L, {h: [F[h]] for h in ("turned", "dealt")})
    return dict(a=a, bar=t, bar686=t6, at686=list(mark([f for f in L if t6 and f["score"] >= t6], T, "at").values()), at={x: list(mark([f for f in L if f["score"] >= x], T, "at").values()) for x in (10, 20, 30, 40, 50, 60, 80, 100)}, null={x: [sum(f["score"] >= x for f in F[h]) for h in F] for x in (10, 20, 30, 40, 50, 60, 80, 100)}, s=round(time.time() - t0))


if __name__ == "__main__":
    import multiprocessing as mp, os
    os.nice(10); J = [("brushy101", .5, .2, "stick", 3), ("brushy101", .35, 1, "random", 3), ("brushy101", .8, .2, "stick", 3), ("busy102", .5, .2, "stick", 3)]
    with mp.get_context("fork").Pool(2) as p:
        for r in p.imap(go, J): print(json.dumps(r, default=lambda x: x.item()), flush=True)
