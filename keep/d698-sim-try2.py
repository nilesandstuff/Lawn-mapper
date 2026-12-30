import sys, pickle, time, numpy as np
from finder import *
w = pickle.load(open("brushy101.pkl", "rb")); T = truth(w); P, st = draw(w, .5, 1, "half", 3, 1); C = np.array([p["c"][:2] for L in P for p in L]); who = {}
b = B(spells(P), 3); F = [f for f in told(b.seek(), C)]; X = T["X"]

import time
for h in ("true",)+NULLS:
    t0=time.time(); f0 = told(b.seek(), C) if h=="true" else told(B(spells([TV.null(p, h, np.random.default_rng((7, i))) for i, p in enumerate(P)]), 3).seek(), C)
    print(h, f"{time.time()-t0:.0f} s", [(t_, sum(f["score"]>=t_ for f in f0)) for t_ in BARS], [mark([f for f in f0 if f["score"]>=t_], T) for t_ in (10,20)] if h=="true" else "", flush=True)
S = spells(P); W_ = [np.concatenate([p["who"] for p in s.P]).astype(int) for s in S]
import collections
for f in F[:70]:
    d = np.hypot(*(X[:, :2] - f["at"]).T); i = d.argmin(); c = collections.Counter(int(W_[i][z]) for i, _, z, *_ in f["use"]); dd = [np.hypot(*(S[i].C[p] - f["at"])) for i, p, *_ in f["use"]]
    print(f"{f['score']:.0f} r {24*f['r']:.0f} in, stem {d[i]:.1f} ft off thick {24*X[i,2]:.0f}; photos {f['photos']}/{f['held']} spells {f['two']}/{f['spells']} dist {np.percentile(dd,[20,50,80]).round()} whose {c.most_common(3)}")
