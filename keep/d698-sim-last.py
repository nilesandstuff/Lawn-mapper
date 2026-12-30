import pickle, sys, collections
from finder import *
print("stems 5 in and thicker found, of those that can be; bar")
for wood, rec, lam, t in (("brushy101", .2, .2, 35), ("brushy101", .35, .2, 40), ("brushy101", .5, .2, 40), ("brushy101", .8, .2, 40), ("busy102", .2, .2, 30), ("busy102", .35, .2, 30), ("busy102", .5, .2, 35), ("busy102", .8, .2, 40), ("brushy111", .5, .2, 35), ("busy112", .5, .2, 35), ("dense103", .5, .2, 35), ("dense103", .8, .2, 35), ("brushy101", .5, 1, 35), ("bare104", .5, 1, 30), ("busy102", .5, 1, 35)):
    w = pickle.load(open(wood+".pkl","rb")); T = truth(w); P, _ = draw(w, rec, lam, "stick", 3, 1); C = np.array([p["c"][:2] for L in P for p in L]); b = B(spells(P), 3); F = [f for f in told(b.seek(), C) if f["score"] >= t]; X = T["X"]; can = np.flatnonzero(T["can"]) if len(X) else []; up = np.array([f["fine"] for f in F])
    a = [(24*X[i, 2] >= 5, np.hypot(*(up - X[i, :2]).T).min() < 1) for i in can]; e = np.array([np.hypot(*(X[:, :2]-u).T).min()*12 for u in up]) if len(X) else np.zeros(0); e = e[e < 12]; out = f"{wood} {rec} {lam} bar {t}: thick {sum(k and o for k, o in a)}/{sum(k for k, _ in a)} thin {sum(o and not k for k, o in a)}/{sum(not k for k, _ in a)}" + (f" off {np.percentile(e,[50,80]).round(1)} in" if len(e) else "")
    if lam == 1:                                    # how often is one thing taken for a trunk before it stands on the map as one?
        S = w["D"]["S"]; nS = len(S); see = collections.Counter(); hit = collections.Counter(); pos = {}
        for R in w["R"]:
            for p in R:
                for x in p["it"]:
                    u = int(x[0])
                    if x[7] > 4 and abs(x[3]) < .4 and x[5] < 25 and (u < 0 or S[u, 9] == 1 or S[u, 10] != 0): see[u] += 1; pos[u] = w["ST"][-1-u, :2] if u < 0 else S[u, :2] + S[u, 2:4]*5
        tot = collections.Counter()
        for L in P:
            for p in L:
                for u in p["who"]:
                    if u > -9999: hit[int(u)] += 1
        allsee = collections.Counter(int(x[0]) for R in w["R"] for p in R for x in p["it"] if x[7] > 4)
        rows = [(hit[u]/max(allsee[u],1), np.hypot(*(up-pos[u]).T).min() < 1.25) for u in see if see[u] >= 20 and allsee[u] >= 30]; r = np.array(rows, float); out += " | things seen in 20 photos within 25 ft: " + "; ".join(f"called a trunk in {int(100*a_)}-{int(100*b_)}% of photos: {int(r[(r[:,0]>=a_)&(r[:,0]<b_),1].sum())} of {int(((r[:,0]>=a_)&(r[:,0]<b_)).sum())} told" for a_, b_ in ((0,.1),(.1,.2),(.2,.35),(.35,.5),(.5,1.01)))
    print(out, flush=True)
