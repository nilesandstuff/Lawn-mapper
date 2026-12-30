import pickle, sys, collections
from finder import *
for wood, rec, t in (("brushy101", .5, 40), ("brushy101", .8, 40), ("busy102", .5, 35)):
    w = pickle.load(open(wood+".pkl","rb")); T = truth(w); P, _ = draw(w, rec, .2, "stick", 3, 1); C = np.array([p["c"][:2] for L in P for p in L]); b = B(spells(P), 3); al = b.seek(); F = told(al, C); X = T["X"]; can = np.flatnonzero(T["can"]); near = np.array([np.hypot(*(C - x[:2]).T).min() for x in X])
    up = np.array([f["fine"] for f in F if f["score"] >= t]); lo = [f for f in al]
    S = w["D"]["S"]; st = np.flatnonzero((S[:, 10] == 0) & (S[:, 9] == 0) & (S[:, 6] > 4) & (np.hypot(S[:, 2], S[:, 3]) < .45)); hits = collections.Counter(int(u) for L in P for p in L for u in p["who"])
    tab = collections.defaultdict(lambda: [0, 0]); why = collections.Counter()
    for i in can:
        th = 24 * X[i, 2]; k = "3-5 in" if th < 5 else "5-8" if th < 8 else "8-12" if th < 12 else "12+"; ok = np.hypot(*(up - X[i, :2]).T).min() < 1; tab[k][0] += ok; tab[k][1] += 1
        if not ok:
            q = [f for f in al if np.hypot(*(f["fine"] - X[i, :2])) < 1]; oth = np.sort(np.hypot(*(X[:, :2] - X[i, :2]).T))[1]
            why["fewer than 8 detections" if hits[st[i]] < 8 else "another stem within 1 ft (fork)" if oth < 1 else "under the bar" if q and max(f["score"] for f in q) < t else "bearings do not cross/not 2 spells" if q else "stands 1 to 2.5 ft off" if np.hypot(*(up - X[i, :2]).T).min() < 2.5 else "no candidate"] += 1
    e = [np.hypot(*(X[:, :2] - u).T).min() * 12 for u in up]; e = [x for x in e if x < 12]; rr = [abs(f["r"] / X[np.hypot(*(X[:, :2] - f["fine"]).T).argmin(), 2] - 1) for f in F if f["score"] >= t and np.hypot(*(X[:, :2] - f["fine"]).T).min() < 1]
    print(wood, rec, dict(tab), dict(why), "off in, 50/80%", np.percentile(e, [50, 80]).round(1), "thickness off", np.percentile(rr, [50, 80]).round(2), flush=True)
