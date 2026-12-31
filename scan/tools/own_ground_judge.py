#!/usr/bin/env python3
"""
WHAT A WALK'S GROUND IS JUDGED BY (core session, 2026-12-31; docs/TWIN-TUNING.md 6.108). Bench only: the walks and the twin judge here and nothing here is an input of a map.

  asked(...)     own_ground.py end calls it in the map's own making (ground-why): W2, W3 and W7, by the walks alone, on any lot; and the grids the twin is asked with after
  judge(...)     walls_split.py calls it for a map with gwhy_* or gund_arm in its square-tops.npz: W1, W4, W5, W6 and which arm goes on; or M0
  against(a, b)  solids_beside.py: W1 (ground-why) or M0 (ground-under) of two maps' folders, in one line
  python -I scan/tools/own_ground_judge.py against <folder> <folder> | --selftest
The numbers of the rows are 6.108 (6)'s, written before any run; what that text left open was settled before any run too, in 6.108 (11). Inches, shares and counts are printed; no place.
"""
import gzip
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import own_ground as OG  # noqa: E402

IN, FT = 39.37, .3048
ARMS, TAG = OG.ARMS, f"6.108; {OG.TAG}"
W2_SHARE, W2_WORSE, W2_LEAST = .75, 1, (1000, 5)                    # off at 80, of today's; walks that may be farther; squares and walks
F_LEAST, F_MORE = ((300, 2), (300, 3)), .3                          # the first lot, whose walks have no near looks (6.108 (11)): squares and walks for W2 and for W3; in, how much farther than today's at 50 and at 80
W3_SHARE, W3_LEAST, W3_PAST, W3_REACH, PAIR = .85, (300, 3), 100, 10., 30     # past W3_REACH ft of what it saw: not farther than today's, asked of W3_PAST squares; squares two walks must share
W4_STEP, W4_LEAST, W4_REACH = 6 / IN, (100, 3), 2                   # m of step, beyond the slope, within so many ft; squares and places
W5_SHARE, W5_LEAST = .80, 1000
W6_HIGH, W6_MORE, W6_LEAST, W6_OVER = 4 / IN, .02, 100, FT
W7_NEAR, W7_MORE = 1., .5                                           # in
GAIN = .9                                                           # `own` goes on in the sheet's place with this share of its gain on W2, W3 and W5
EACH = 30                                                           # squares a walk must have to be counted as a walk
pct = lambda v: np.percentile(np.abs(v), (50, 80, 95)) * IN if len(v) else np.full(3, np.nan)  # noqa: E731
three = lambda p: "/".join(f"{x:.1f}" for x in p)  # noqa: E731
num = lambda n: f"{int(n):,}"  # noqa: E731


def by_square(k, *v):
    """The middle of each column of v on each square k -> the squares, [middles]"""
    out = []
    for x in v:
        o = np.lexsort((x, k)); q = k[o]; u, s, n = np.unique(q, return_index=True, return_counts=True); out.append((x[o][s + (n - 1) // 2] + x[o][s + n // 2]) / 2)
    return (u if v else np.unique(k)), out


# ---------------------------------------------------------------- the rows

def w2(E, least):
    """E: {arm: [each walk's errors, m, its own middle taken off]} -> ({arm: word}, {arm: 80 of 100 over today's}, the numbers)"""
    k = [q for q, v in enumerate(E["today"]) if len(v) >= EACH]; P = {a: pct(np.concatenate([E[a][q] for q in k]) if k else np.zeros(0)) for a in E}; n = sum(len(E["today"][q]) for q in k); W, S = {}, {}; each = {a: [pct(E[a][q])[1] for q in k] for a in E}
    for a in E:
        if a != "today":
            S[a] = float(P[a][1] / max(P["today"][1], 1e-9)) if k else np.nan; worse = sum(x > y for x, y in zip(each[a], each["today"])); W[a] = "NOT TOLD" if n < least[0] or len(k) < least[1] else "HOLDS" if S[a] <= W2_SHARE and P[a][2] <= P["today"][2] and worse <= W2_WORSE else "FAILS"
    return W, S, dict(P=P, n=n, walks=len(k), each=each)


def w3(E, past, least=W3_LEAST):
    """As w2, of squares the walk did not see from near; past: [each walk's: which lie past W3_REACH ft of what it saw]"""
    k = [q for q, v in enumerate(E["today"]) if len(v) >= EACH]; cat = lambda a, m=None: np.concatenate([E[a][q][... if m is None else past[q] == m] for q in k]) if k else np.zeros(0); P = {a: pct(cat(a)) for a in E}; A, B = ({a: pct(cat(a, m)) for a in E} for m in (False, True)); n, far = len(cat("today")), len(cat("today", True)); W, S = {}, {}  # noqa: E731
    for a in E:
        if a != "today":
            S[a] = float(P[a][1] / max(P["today"][1], 1e-9)) if k else np.nan; W[a] = "NOT TOLD" if n < least[0] or len(k) < least[1] else "HOLDS" if S[a] <= W3_SHARE and (far < W3_PAST or B[a][1] <= B["today"][1]) else "FAILS"
    return W, S, dict(P=P, n=n, walks=len(k), near=A, past=B, far=far)


def w7(M):
    """M: {arm: the middle height of the cells called ground, in} -> {arm: word}"""
    return {a: "NOT TOLD" if not np.isfinite(m) else "HOLDS" if abs(m) <= W7_NEAR and abs(m) <= abs(M["today"]) + W7_MORE else "FAILS" for a, m in M.items() if a != "today"}


def w4(e, step, sq, zone, arms):
    """e {arm: errors, m}, step: how high the step there is, m; sq, zone: which square and which place 8 m wide each is of"""
    n, z = len(np.unique(sq)), len(np.unique(zone)); share = {a: float((np.abs(e[a]) > step / 2).mean()) if len(sq) else np.nan for a in arms}; P = {a: pct(e[a]) for a in arms}; return {a: "NOT TOLD" if n < W4_LEAST[0] or z < W4_LEAST[1] else "HOLDS" if share[a] <= share["today"] and P[a][1] <= P["today"][1] else "FAILS" for a in arms if a != "today"}, dict(n=n, places=z, share=share, P=P)


def w5(e, sq, arms):
    n = len(np.unique(sq)); P = {a: pct(e[a]) for a in arms}; S = {a: float(P[a][1] / max(P["today"][1], 1e-9)) for a in arms if a != "today"}; return {a: "NOT TOLD" if n < W5_LEAST else "HOLDS" if S[a] <= W5_SHARE and P[a][2] <= P["today"][2] else "FAILS" for a in S}, S, dict(n=n, P=P)


def w6(e, sq, arms):
    n = len(np.unique(sq)); share = {a: float((e[a] > W6_HIGH).mean()) if len(sq) else np.nan for a in arms}; return {a: "NOT TOLD" if n < W6_LEAST else "HOLDS" if share[a] <= share["today"] + W6_MORE else "FAILS" for a in arms if a != "today"}, dict(n=n, share=share)


def goes_on(W, S):
    """W {row: {arm: word}}, S {row: {arm: off at 80, of today's}} -> (which arm goes on, or None, and why)"""
    if W["W1"] != "YES":
        return None, "W1: ground-why must move nothing, or nothing here is read" if W["W1"] == "NO" else "W1 is not told: no map without the word beside it"
    sound = [r for r in ("W2", "W5") if W[r]["half"] == "HOLDS"]
    if sound:
        return None, f"the null passes {' and '.join(sound)}: that judge says nothing, and no map is made"
    good = lambda a: all(W[r][a] == "HOLDS" for r in ("W2", "W3", "W5", "W7")) and all(W[r][a] != "FAILS" for r in ("W4", "W6"))  # noqa: E731
    untold = [r for r in ("W2", "W3", "W5", "W7") if W[r]["sheet"] == "NOT TOLD"]; sheet, own = good("sheet"), good("own"); mind = [r for r in ("W4", "W6") if W[r]["sheet" if sheet else "own"] == "NOT TOLD"]; tail = f" ({' and '.join(mind)} not told: said so)" if mind else ""
    if sheet and own and all(1 - S[r]["own"] >= GAIN * (1 - S[r]["sheet"]) for r in ("W2", "W3", "W5")):
        return "own", f"it holds and has {100 * GAIN:.0f}% or more of the sheet's gain on W2, W3 and W5: the simpler one" + tail
    if sheet:
        return "sheet", "it holds, and the simpler one does not or gains less" + tail
    if own and any(W[r]["sheet"] == "FAILS" for r in ("W4", "W6")) and not any(W[r]["sheet"] == "FAILS" for r in ("W2", "W3", "W5")):
        return "own", "the sheet fails on the steps or under things alone; own floors only hold every row" + tail
    return None, ("not told: " + ", ".join(untold)) if untold and not any(W[r]["sheet"] == "FAILS" for r in ("W2", "W3", "W4", "W5", "W6", "W7")) else "the sheet fails " + ", ".join(r for r in ("W2", "W3", "W4", "W5", "W6", "W7") if W[r]["sheet"] == "FAILS")


# ---------------------------------------------------------------- by the walks alone, in the map's making

def harm(D, least):
    """The first lot's W2 and W3: D as w2 and w3 count it -> {arm: word}: off at 50 and at 80 no more than F_MORE in over today's"""
    return {a: "NOT TOLD" if D["n"] < least[0] or D["walks"] < least[1] else "HOLDS" if (p[:2] <= D["P"]["today"][:2] + F_MORE).all() else "FAILS" for a, p in D["P"].items() if a != "today"}


def _by_looks(K, looks, G, on, key, near, size, W, H, cell):
    """W2 and W3 by each walk's near ground (looks: x, z, y, stretch in its own frame; None: it has none) -> the words, the shares and the numbers of each, and how many pairs of walks W3 had"""
    # W2: its own near looks. Each look's cell where it lies; a square's error the middle over the ten-second stretches that saw it
    L = []; E2 = {a: [] for a in ARMS}
    for q, (w, l) in enumerate(zip(K, looks)):
        if l is None or not len(l["x"]):
            L.append(None); [E2[a].append(np.zeros(0)) for a in ARMS]; continue
        x, z, y, st = (np.asarray(l[k], float) for k in ("x", "z", "y", "stretch")); e, n = OG.on_map(w["T"], x, z); k = key(e, n); L.append((k, e, n, y * size[q])); m = (k >= 0) & on(q, x, z); S = int(st.max()) + 1; k2 = k[m] * S + st[m].astype(np.int64); u, inv, c = np.unique(k2, return_inverse=True, return_counts=True)
        for a in ARMS:
            d = (G[q][a].at(x[m], z[m]) - y[m]) * size[q]; _, (v,) = by_square(u // S, np.bincount(inv.ravel(), d, len(u)) / c); E2[a].append(v - np.median(v) if len(v) else v)
    # W3: where this walk has no near point in the square or beside it, against the others' near looks. One number a pair of walks is taken off, the middle over all they share
    E3, past, pairs = {a: [] for a in ARMS}, [], 0
    for q, w in enumerate(K):
        far = ~ndimage.binary_dilation(near[q], np.ones((3, 3), bool)); away = ndimage.distance_transform_edt(~near[q]) * cell / FT if near[q].any() else np.full((H, W), 1e9); ks, ds = [], {a: [] for a in ARMS}
        for p, l in enumerate(L):
            if p == q or l is None:
                continue
            k, e, n, y = l; x, z = OG.off_map(w["T"], e, n); m = (k >= 0) & on(q, x, z)
            if len(np.unique(k[m])) < PAIR:
                continue
            u, v = by_square(k[m], *[G[q][a].at(x[m], z[m]) * size[q] - y[m] for a in ARMS]); f_ = far.ravel()[u]; pairs += 1; ks.append(u[f_])
            for a, d in zip(ARMS, v):
                ds[a].append((d - np.median(d))[f_])
        k = np.concatenate(ks) if ks else np.zeros(0, np.int64)
        if len(k):
            u, v = by_square(k, *[np.concatenate(ds[a]) for a in ARMS])
        else:
            u, v = k, [np.zeros(0)] * len(ARMS)
        past.append(away.ravel()[u] > W3_REACH); [E3[a].append(d) for a, d in zip(ARMS, v)]
    return (*w2(E2, W2_LEAST), *w3(E3, past), pairs)


def asked(K, bad, i0, j0, W, H, cell, say=print):
    """K: own_ground.KEPT with each walk's place -> what square-tops.npz is given (without its gwhy_)"""
    for q in bad:
        say(f"     GROUND-WHY ({TAG}): a walk is not asked ({q.get('bad') or 'it is not on the map or has no pictures'}).")
    if not K:
        say(f"     GROUND-WHY ({TAG}): NOT TOLD, no walk could be asked."); return {}
    size = [float(np.hypot(*w["T"][:2])) for w in K]; key = lambda e, n: (lambda c, r: np.where((c >= 0) & (r >= 0) & (c < W) & (r < H), r * W + c, -1))(np.floor(e / cell).astype(np.int64) - i0, np.floor(n / cell).astype(np.int64) - j0); E, N = np.meshgrid((np.arange(W) + i0 + .5) * cell, (np.arange(H) + j0 + .5) * cell); g = np.full((len(K), len(ARMS), H, W), np.nan, np.float32); near = np.zeros((len(K), H, W), bool); FEWER = [0, 0]  # noqa: E731
    pack = lambda x, z: np.floor(x).astype(np.int64) * 1000003 + np.floor(z).astype(np.int64); G = [{a: w["G"].get(a, w["G"]["today"]) for a in ARMS} for w in K]; cov = [np.sort(w["q"][:, 0] * 1000003 + w["q"][:, 1]) for w in K]; on = lambda q, x, z: np.isin(pack(x, z), cov[q])      # (a square metre with a kept point in it: what today's ground knows of)  # noqa: E731
    for q, w in enumerate(K):
        x, z = OG.off_map(w["T"], E, N); m = on(q, x, z); k = key(*OG.on_map(w["T"], *w["near"].T)); near[q].ravel()[k[k >= 0]] = True; FEWER[0] += "sheet" not in w["G"]; FEWER[1] += "own" not in w["G"]
        for a, arm in enumerate(ARMS):
            g[q, a][m] = G[q][arm].at(x[m], z[m]) * size[q]
    f = lambda v: ", ".join("-" if not np.isfinite(x) else f"{100 * x:.0f}" for x in v); own, low = ([w[k] / max(1, w["fin"]) for w in K] for k in ("own", "n_near"))  # noqa: E731
    say(f"     GROUND-WHY ({TAG}): the four grounds of {len(K)} walks. Points with a floor of their own, {f(own)}%; seen from under {OG.NEAR_M * 3.281:.0f} ft and low enough to tell the ground, {f(low)}%; {OG.CARRY * 3.281:.0f} ft or more from any ground the walk saw from near (the sheet is carried flat there), {f([w['far'] for w in K])}%. {FEWER[0]} walks had too little for a sheet, {FEWER[1]} no floor of their own: those are read as today. {sum(w['s'] for w in K):.1f} s in all.")
    W2, S2, D2, W3, S3, D3, pairs = _by_looks(K, [w["looks"] for w in K], G, on, key, near, size, W, H, cell)
    say(f"     GROUND-WHY W2, NEAR ({TAG}): each walk's ground against its own near looks, off at 50/80/95, in: " + "; ".join(f"{a} {three(D2['P'][a])}" for a in ARMS) + f"; {num(D2['n'])} squares of {D2['walks']} walks ({W2_LEAST[0]:,} of {W2_LEAST[1]} asked). At 80 of today's: " + ", ".join(f"{a} {S2[a]:.2f} {W2[a]}" for a in ARMS[1:]) + f" ({W2_SHARE} asked of the sheet; the null must not). By walk at 80, today and sheet: " + ", ".join(f"{x:.1f} {y:.1f}" for x, y in zip(D2["each"]["today"], D2["each"]["sheet"])) + ".")
    say(f"     GROUND-WHY W3, AFAR ({TAG}): where a walk has no near point, against the OTHER walks' near looks ({pairs} pairs of walks), off at 50/80/95, in: " + "; ".join(f"{a} {three(D3['P'][a])}" for a in ARMS) + f"; {num(D3['n'])} squares of {D3['walks']} walks. Within {W3_REACH:.0f} ft of what it saw, at 80: " + ", ".join(f"{a} {D3['near'][a][1]:.1f}" for a in ARMS) + f"; past it ({num(D3['far'])} squares): " + ", ".join(f"{a} {D3['past'][a][1]:.1f}" for a in ARMS) + ". At 80 of today's: " + ", ".join(f"{a} {S3[a]:.2f} {W3[a]}" for a in ARMS[1:]) + f" ({W3_SHARE} asked).")
    # THE LOT WHOSE WALKS ARE FROM BEFORE THE NEAR LOOKS (6.108 (11)): W2 and W3 there are asked for harm alone, of the ground the walks' own home is given in their place
    few = [w["looks"] is None or len(w["looks"]["x"]) < EACH for w in K]; WF = {}
    if any(few):
        *_, F2, _, _, F3, pairs = _by_looks(K, [w["fit"] if f_ else w["looks"] for w, f_ in zip(K, few)], G, on, key, near, size, W, H, cell); WF = dict(W2=harm(F2, F_LEAST[0]), W3=harm(F3, F_LEAST[1]))
        say(f"     GROUND-WHY, W2 AND W3 WITHOUT NEAR LOOKS ({TAG}): {sum(few)} of {len(K)} walks have none, or next to none; their pictures' own fitted ground takes the place. Off at 50/80/95, in, near ({num(F2['n'])} squares of {F2['walks']} walks): " + "; ".join(f"{a} {three(F2['P'][a])}" for a in ARMS) + f"; afar ({num(F3['n'])} of {F3['walks']}, {pairs} pairs): " + "; ".join(f"{a} {three(F3['P'][a])}" for a in ARMS) + f". Asked of THE FIRST LOT alone, in no rule on another: not farther by over {F_MORE} in at 50 or 80: " + "; ".join(f"{r} " + ", ".join(f"{a} {WF[r][a]}" for a in ARMS[1:]) for r in ("W2", "W3")) + ".")
    B = {a: sum(w["over"].get(a, w["over"]["today"]) for w in K) for a in ARMS}; mid = lambda h: float((np.searchsorted(np.cumsum(h), h.sum() / 2) + .5) * .002 - .2) * IN if h.sum() else np.nan; M = {a: mid(B[a]) for a in ARMS}; W7 = w7(M); n = {a: int(B[a].sum()) for a in ARMS}  # noqa: E731
    say(f"     GROUND-WHY W7, NO LEAN ONE WAY ({TAG}): the middle height over it of the cells called ground (within 8 in), in: " + "; ".join(f"{a} {M[a]:+.1f} of {num(n[a])}" + ("" if a == "today" else f" {W7[a]}") for a in ARMS) + f" ({W7_NEAR:.0f} at most, and {W7_MORE} more than today's). By walk, the sheet: " + ", ".join(f"{mid(w['over'].get('sheet', w['over']['today'])):+.1f}" for w in K) + ".")
    return dict(g=g, near=near, arms=np.array(ARMS), names=np.array([w["name"][-13:] for w in K]), told=np.array(json.dumps(dict(W2=W2, W3=W3, W7=W7, S2=S2, S3=S3, first=WF))))


# ---------------------------------------------------------------- two maps of one lot

def _json(d, f):
    p = os.path.join(d, f); return json.load(open(p)) if os.path.exists(p) else None


def same(a, b):
    """W1: what differs between two maps' folders but for the keys ground-why adds and the time of day -> a list, empty where nothing does"""
    import walls_split as WS
    bad = []
    for f, nm in (("structures.json", "structures "), ("surfaces-map.json", "surfaces-map "), ("ground-passes.json", "ground-passes ")):
        x, y = _json(a, f), _json(b, f)
        if (x is None) != (y is None):
            bad.append(f"{f} in one alone")
        elif x is not None:
            bad += [q for k in sorted((set(x) | set(y)) - {"at", "made", "ms"}) for q in (WS.differ(x, y, k, nm) if k != "walks" else [] if x[k] == y[k] else [nm + k])]
    raw = lambda d: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(os.path.join(d, "mapcloud.bin")).read(), count=1) if os.path.exists(os.path.join(d, "mapcloud.bin")) else None; x, y = raw(a), raw(b); bad += [] if x == y else ["mapcloud.bin"]  # noqa: E731
    f = [os.path.join(d, "square-tops.npz") for d in (a, b)]
    if all(map(os.path.exists, f)):
        A, B = map(np.load, f); ks = lambda D: {k for k in D.files if not k.startswith("gwhy_")}; bad += [f"square-tops {k} in one alone" for k in sorted(ks(A) ^ ks(B))] + [f"square-tops {k}" for k in sorted(ks(A) & ks(B)) if A[k].dtype != B[k].dtype or A[k].shape != B[k].shape or A[k].tobytes() != B[k].tobytes()]  # noqa: E731
    return bad


def held_files(a, b):
    """Which of the five same() could hold: a file neither folder has says nothing"""
    n = [f for f in ("structures.json", "surfaces-map.json", "ground-passes.json", "mapcloud.bin", "square-tops.npz") if all(os.path.exists(os.path.join(d, f)) for d in (a, b))]; return f"{len(n)} of 5 there to hold: {', '.join(n)}"


def believed(a, b):
    """M0: is the walks' believed ground (public/lib/walk-ground.js) the same in both? The passes it is made from, and what it made of them; the maps' box may differ by the squares other cells fall on, so a layer is held square by square where both have them -> a list, empty where nothing differs"""
    import base64
    import zlib
    un = lambda s, t: np.frombuffer(zlib.decompress(base64.b64decode(s)), t); bad = []; x, y = (_json(d, "surfaces-map.json") for d in (a, b)); p, q = (_json(d, "ground-passes.json") for d in (a, b)); box = lambda j: [int(j[k]) for k in ("i0", "j0", "w", "h")]  # noqa: E731
    if x is None or y is None or p is None or q is None:
        return [f"{NONE_YET} that can be read, a file is wanting"]
    (i, j, w, h), (k, l, m, n) = box(x), box(y); lo, hi = (max(i, k), max(j, l)), (min(i + w, k + m), min(j + h, l + n)); cut = lambda v, J, t: un(v, t).reshape(J["h"], J["w"])[lo[1] - J["j0"]:hi[1] - J["j0"], lo[0] - J["i0"]:hi[0] - J["i0"]]  # noqa: E731
    if "groundTrust" not in x or "groundTrust" not in y:
        bad.append(f"{NONE_YET} in either" if "groundTrust" not in x and "groundTrust" not in y else "a ground is believed a square at a time in one alone")
    elif box(x) == box(y):
        bad += [k_ for k_ in ("ground", "groundTrust", "groundFix") if (un(x[k_], "u1").tobytes() != un(y[k_], "u1").tobytes() if k_ != "groundFix" else x[k_] != y[k_])] + ([] if p == q else ["the passes"])
    else:
        T, U = cut(x["groundTrust"], x, "u1"), cut(y["groundTrust"], y, "u1"); A, B = (cut(v["ground"], v, "<u2").astype(float) + round(100 * v["groundFix"]["zeroM"]) for v in (x, y)); k_ = (T > 0) & (U > 0); bad += ([f"which squares are believed, {int(((T > 0) != (U > 0)).sum())}"] if ((T > 0) != (U > 0)).any() else []) + ([f"their heights, {int((np.abs(A - B)[k_] > 1.01).sum())}"] if (np.abs(A - B)[k_] > 1.01).any() else [])
    return bad


NONE_YET = "no ground is believed a square at a time"


def box_of(a, b):
    x, y = (_json(d, "surfaces-map.json") for d in (a, b)); return x and y and [x[k] for k in ("i0", "j0", "w", "h")] == [y[k] for k in ("i0", "j0", "w", "h")]


def decks_of(a, b):
    """The squares of open deck in map a, those of them that map b has no deck on, those b alone has; and how much each has solid, sq ft"""
    import solids_beside as SB
    x, y = (_json(d, "structures.json") for d in (a, b)); i, j = min(x["i0"], y["i0"]), min(x["j0"], y["j0"]); box = (i, j, max(v["i0"] + v["w"] for v in (x, y)) - i, max(v["j0"] + v["h"] for v in (x, y)) - j); p, q = (SB.laid(v, "kinds", box) for v in (x, y)); u, v = p == SB.DECK, q == SB.DECK; return int(u.sum()), int((u & ~v).sum()), int((v & ~u).sum()), (int((p == SB.SOLID).sum()), int((q == SB.SOLID).sum()))


def against(a, b):
    """The line of the bench under a run's second map -> (row, word, the line), or None where b was made with neither word"""
    f = os.path.join(b, "square-tops.npz"); D = np.load(f) if os.path.exists(f) else None; D = {} if D is None else D
    if "gund_arm" in D:
        was, lost, new, solid = decks_of(a, b); d = believed(a, b); n = D["gund_done"]; w = "HOLDS" if not d else "NOT TOLD" if d[0].startswith(NONE_YET) else "FAILS"; return "M0", w, f"M0 ({TAG}), ground-under={D['gund_arm']}, told {int(n.sum())} of {len(n)} walks: the walks' believed ground beside the first map's " + ("is the same" + (" to the byte" if box_of(a, b) else " square by square (the two maps' boxes differ)") if not d else ("cannot be held, " if w == "NOT TOLD" else "DIFFERS: ") + ", ".join(d)[:300]) + f": {w}" + ("" if n.all() else ". NOT ALL WALKS WERE TOLD: the map is not to be judged") + f". Open decks: {num(was)} sq ft in the first map, {num(lost)} of them lost, {num(new)} new; solid {solid[0]:,} -> {solid[1]:,}" + (f" (M8, the first lot alone, {M8_LOST} lost at most: {'HOLDS' if lost <= M8_LOST else 'FAILS'})" if was else "") + "."
    if "gwhy_g" in D:
        d = same(a, b); return "W1", "YES" if not d else "NO", f"W1 ({TAG}), ground-why moves nothing, beside the first map: " + (f"every file is the same to the byte ({held_files(a, b)})" if not d else "NOT THE SAME: " + ", ".join(d)[:400] + ". Make both at one commit and ask again before the code is called wrong") + "."
    return None


# ---------------------------------------------------------------- by the twin

def twin_ground(tw, i0, j0, W, H, cell):
    """The twin's own ground under the middle of each square of a map, where it may judge one (6.106's way: the lock box out, or the lock box alone) -> its height, m on the map (nan: none); the lowest and the highest of a square foot that is a step; which place 8 m wide"""
    import tune_shapes as TS
    E, N = np.meshgrid((np.arange(W) + i0 + .5) * cell, (np.arange(H) + j0 + .5) * cell); P = np.c_[E.ravel(), N.ravel()]; g = tw.g[np.maximum(tw.square(*P.T), 0)]; Q = tw.to_twin(np.c_[P, np.where(np.isfinite(g), g, np.nanmedian(tw.g))]); a = tw.C.ground_at(Q); i = np.maximum(a["id"], 0); T = tw.C.T["g"]; ok = a["ok"] & ((T["fold"][i] == TS.TU.LOCK_BOX) == bool(tw.box))
    f = Q[:, [0, 2]] - (np.floor(Q[:, [0, 2]] / TS.TC.SQ) + .5) * TS.TC.SQ; up = np.nan_to_num(T["gx"][i]) * f[:, 0] + np.nan_to_num(T["gz"][i]) * f[:, 1]; put = lambda y: np.where(ok, tw.to_map(np.c_[Q[:, 0], y + up, Q[:, 2]])[:, 2], np.nan).reshape(H, W); y = put(T["y"][i]); step = T["step"][i].reshape(H, W).astype(bool)  # noqa: E731
    return y, np.where(step, put(T["lo"][i]) - 1 / IN, y), np.where(step, put(T["hi"][i]) + 1 / IN, y), places(T["zone"])[i].reshape(H, W)


def places(z):
    """The clean twin's place 8 m wide of each square, two numbers (tune_clean.py fold_of), told as one"""
    z = np.asarray(z).astype(np.int64); return z if z.ndim == 1 else z[:, 0] * 100000 + z[:, 1]


def steps(Y):
    """Real steps in the twin's ground, a square foot each: how much higher or lower the ground within W4_REACH ft lies than its own slope there would have it (own_ground.py's plane, 7 ft across, that lets go of what does not fit), m; 0 where under 6 in or not known"""
    T = OG.planes(Y); h, w = Y.shape; best = np.zeros((h, w)); r = W4_REACH; Z = np.pad(Y, r, constant_values=np.nan)
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            if 0 < a * a + b * b <= r * r:
                d = np.abs(Z[r + a:r + a + h, r + b:r + b + w] - Y - T[..., 1] * a - T[..., 2] * b); best = np.fmax(best, d)
    return np.where(np.isfinite(T[..., 1]) & np.isfinite(Y) & (best >= W4_STEP), best, 0)


def things(tw, i0, j0, W, H, cell, to=1e9):
    """Squares over which the twin has a plant or a built thing, from 1 ft up (to `to` m)"""
    import tune_shapes as TS
    E, N = np.meshgrid((np.arange(W) + i0 + .5) * cell, (np.arange(H) + j0 + .5) * cell); s = tw.square(E.ravel(), N.ravel()); k = np.flatnonzero((s >= 0) & np.isfinite(tw.g[np.maximum(s, 0)])); nz = tw.G["nz"]; low = tw.G["z0"] + np.arange(nz) * tw.G["dz"]; v = tw.v.reshape(-1, nz)[s[k]]; up = low[None] - tw.g[s[k]][:, None]; out = np.zeros(W * H, bool); out[k] = (np.isin(v, (TS.PLANT, TS.BUILT)) & (up >= W6_OVER - 1e-6) & (up < to)).any(1); return out.reshape(H, W)


def by_twin(D, tw):
    """The four grounds of ground-why against the twin's -> what w4, w5 and w6 ask"""
    i0, j0, W, H = (int(v) for v in D["grid"]); cell = float(D["cell"]); Y, lo, hi, zone = twin_ground(tw, i0, j0, W, H, cell); S = steps(Y); T, T6 = things(tw, i0, j0, W, H, cell), things(tw, i0, j0, W, H, cell, 6 * FT); g = D["gwhy_g"].astype(float); e = {a: [] for a in ARMS}; sq = []
    for q in range(len(g)):
        k = np.flatnonzero((np.isfinite(Y) & np.isfinite(g[q]).all(0)).ravel())
        if len(k) < EACH:
            continue
        sq.append(k)
        for a, arm in enumerate(ARMS):
            v = g[q, a].ravel()[k]; v = v - np.median(v - Y.ravel()[k]); e[arm].append(v - np.clip(v, lo.ravel()[k], hi.ravel()[k]))
    k = np.concatenate(sq) if sq else np.zeros(0, np.int64); e = {a: np.concatenate(v) if v else np.zeros(0) for a, v in e.items()}; r = lambda m: m.ravel()[k]; return e, k, r(zone), r(S), r(T), r(T6), len(sq)  # noqa: E731


def judge(a, b, L, box, made, say, pair=None):
    """a: the map beside it (walls_split.py Made, or None), b: the map asked, L: the twin's lines (6.100), box: (a call that makes the twin's lock box) or None, made: the folders of a and b, pair: what 6.100 said of the two maps' false solid -> {row: word}"""
    D = np.load(os.path.join(made[1], "square-tops.npz")); W = {}
    if "gund_arm" in D:
        return on_map(a, b, L, made, say, pair, D)
    told = json.loads(str(D["gwhy_told"])) if "gwhy_told" in D else None; say(f"6.108, THE GROUND UNDER A WALK'S OWN POINTS ({b.name}, made with ground-why). A print of what the twin says of four grounds; the map is as it was. The walks and the twin are the ones 6.105 was read on: 6.108 (5) says what is fresh.")
    if told is None:
        say("   NOT TOLD: no walk's grounds are kept with this map."); return {}
    for r in ("W2", "W3", "W7"):
        W[r] = told[r]
    d = same(*made) if made[0] else None; W["W1"] = "NOT TOLD" if d is None else "NO" if d else "YES"; say("   W1, OFF IS OFF: " + ("NOT TOLD, no map made without ground-why stands beside it." if d is None else f"against {a.name}, " + (f"every file is the same to the byte but for the keys ground-why adds ({held_files(*made)})." if not d else "NOT THE SAME: " + ", ".join(d)[:500] + ". Make the map without the word at this commit and ask again before the code is called wrong.")))
    e, sq, zone, step, under, low, n = by_twin(D, L.tw); W["W5"], S5, c = w5(e, sq, ARMS); f = lambda v, how="{}": "; ".join(f"{x} " + how.format(v[x]) for x in ARMS); word = lambda R: ", ".join(f"{x} {R[x]}" for x in ARMS[1:])  # noqa: E731
    say(f"   W5, THE TWIN'S GROUND, every square a walk's ground covers ({num(c['n'])} square feet, {num(len(sq))} times by {n} walks; {W5_LEAST:,} asked), off at 50/80/95, in: " + "; ".join(f"{x} {three(c['P'][x])}" for x in ARMS) + ". At 80 of today's: " + ", ".join(f"{x} {S5[x]:.2f} {W['W5'][x]}" for x in ARMS[1:]) + f" ({W5_SHARE:.2f} asked, no farther at 95).")
    k = step > 0; W["W4"], c = w4({x: e[x][k] for x in ARMS}, step[k], sq[k], zone[k], ARMS); say(f"   W4, REAL STEPS of 6 in or more, within {W4_REACH} ft ({num(c['n'])} square feet in {c['places']} places 8 m wide, {W4_LEAST[0]} and {W4_LEAST[1]} asked; the usual one {np.median(step[k]) * IN if k.any() else 0:.0f} in): off by over half the step on " + f({x: 100 * v for x, v in c["share"].items()}, "{:.0f}%") + "; off at 80, in: " + f({x: v[1] for x, v in c["P"].items()}, "{:.1f}") + f" (neither up): {word(W['W4'])}.")
    W["W6"], c = w6({x: e[x][under] for x in ARMS}, sq[under], ARMS); _, c2 = w6({x: e[x][low] for x in ARMS}, sq[low], ARMS); say(f"   W6, UNDER THINGS 1 ft up or more ({num(c['n'])} square feet, {W6_LEAST} asked): the walk's ground over {W6_HIGH * IN:.0f} in too HIGH on " + f({x: 100 * v for x, v in c["share"].items()}, "{:.1f}%") + f" (2 points more at the most): {word(W['W6'])}. In no rule, under things that begin from 1 to 6 ft up ({num(c2['n'])}): " + f({x: 100 * v for x, v in c2["share"].items()}, "{:.1f}%") + ".")
    say("   From the map's own making: W2, near, " + word(W["W2"]) + "; W3, afar, " + word(W["W3"]) + "; W7, no lean one way, " + word(W["W7"]) + "."); arm, why = goes_on(W, dict(W2=told["S2"], W3=told["S3"], W5=S5)); W["GOES ON"] = arm or "NONE"; say(f"   WHICH ARM GOES ON (6.108 (6)): {'ground-under=' + arm if arm else 'NONE'}, {why}. The first lot is asked W1, W2, W3 and W7 by its own making.")
    if box is None:
        say("   THE LOCK BOX: shut (lockbox=yes opens it, once, when all of step B has held).")
    elif not arm:
        W["LOCK"] = "NOT OPENED"; say("   THE LOCK BOX: NOT OPENED, no arm goes on.")
    else:
        e, sq, *_, n = by_twin(D, box()); P = {x: pct(e[x]) for x in ARMS}; m = len(np.unique(sq)); W["LOCK"] = "NOT TOLD" if m < W5_LEAST else "HOLDS" if P[arm][1] <= P["today"][1] else "FAILS"; say(f"   THE LOCK BOX, opened, FRESH: W5 there, {num(m)} square feet ({W5_LEAST:,} asked), off at 50/80/95, in: " + "; ".join(f"{x} {three(P[x])}" for x in ARMS) + f" (not farther at 80): {W['LOCK']}.")
    return W


M4_MORE, M4_LOST, M5_LOST, M8_LOST = 5, .02, 2, 20                             # sq ft of false solid more at the walls; the share of right wall lost; yes squares of the open decks lost; sq ft of the first lot's open decks lost


def on_map(a, b, L, made, say, pair, D):
    """A map made with ground-under, beside today's: M0, and M4 and M5, which this print's own lines hold"""
    import walls_split as WS
    W = {}; say(f"6.108, THE MAP MADE ON ANOTHER GROUND ({b.name}, ground-under={D['gund_arm']}, {int(D['gund_done'].sum())} of {len(D['gund_done'])} walks told by it)." + ("" if D["gund_done"].all() else " NOT ALL OF THEM: the map is not to be judged."))
    if a is None:
        say("   M0, M4, M5: NOT TOLD, no map made without the word stands beside it."); return dict.fromkeys(("M0", "M4", "M5"), "NOT TOLD")
    W["M0"], s = against(*made)[1:]; say("   " + s)
    r = np.any(WS.true_squares(b, L)[0], 0); x, y = (int((m.solid.ravel() & r).sum()) for m in (a, b)); o, n = pair["old"], pair["new_"]; W["M4"] = "NOT TOLD" if not x else "HOLDS" if n - o <= M4_MORE and x - y <= M4_LOST * x else "FAILS"; say(f"   M4, THE WALLS: false solid past them {o:.0f} -> {n:.0f} sq ft ({M4_MORE} more at the most); of the squares the twin's walls stand on, solid {x} -> {y} ({100 * M4_LOST:.0f}% lost at the most): {W['M4']}.")
    at = np.flatnonzero(a.today > 0); u = WS.on_level(L.tw, a, at, a.today.ravel()[at]); now = np.flatnonzero(b.today > 0); v = WS.on_level(L.tw, b, now, b.today.ravel()[now]); yes, no = np.isin(u, (1, 3)), np.isin(u, (0, 2)); lost, false = int((yes & ~(b.today.ravel()[at] > 0)).sum()), int(np.isin(v, (0, 2)).sum()); W["M5"] = "NOT TOLD" if not (yes | no).any() else "HOLDS" if lost <= M5_LOST and false <= no.sum() else "FAILS"
    say(f"   M5, THE OPEN DECKS: yes by the twin {int(yes.sum())}, of them lost {lost} ({M5_LOST} at the most); false {int(no.sum())} -> {false} (not up); yes there now {int(np.isin(v, (1, 3)).sum())}: {W['M5']}."); say(f"   THE WORDS OF 6.108 HERE: {W}. M1 and M2 are task dots', M3 and M6 task score's, M7 the makings' own lines (THE WALKS' GROUNDS ON ONE ANOTHER), M8 the first lot's."); return W


# ---------------------------------------------------------------- self-test

def selftest(say=print):
    """Each word on both sides of its number, and the grounds of a made-up twin"""
    r = np.random.default_rng(3); n = 6; base = [r.normal(0, 1, 400) for _ in range(n)]; E = lambda x, one=None: dict(today=base, sheet=[v * (x if one is None or q >= one else 1.1) for q, v in enumerate(base)])  # noqa: E731
    w = lambda *a, least=W2_LEAST: w2(E(*a), least)[0]["sheet"]; assert (w(.749), w(.76), w(.6, 1), w(.6, 2)) == ("HOLDS", "FAILS", "HOLDS", "FAILS"), (w(.75), w(.76), w(.6, 1), w(.6, 2)); assert w2({a: v[:4] for a, v in E(.5).items()}, W2_LEAST)[0]["sheet"] == "NOT TOLD"; t = E(.7); t["sheet"] = [np.where(np.abs(v) > 1.2, v * 1.6, v) for v in t["sheet"]]; assert w2(t, W2_LEAST)[0]["sheet"] == "FAILS", "farther at 95"
    p = [np.arange(400) < 100] * n; w = lambda x, y=None, past=p: w3(dict(today=base, sheet=[v * np.where(q, x if y is None else y, x) for v, q in zip(base, past)]), past)[0]["sheet"]; assert (w(.849), w(.86), w(.5, 1.05), w(.5, 1.)) == ("HOLDS", "FAILS", "FAILS", "HOLDS") and w(.5, 1.05, [np.arange(400) < 16] * n) == "HOLDS" and w3(dict(today=base[:2], sheet=base[:2]), p[:2])[0]["sheet"] == "NOT TOLD"  # noqa: E731
    P = lambda a50, a80, n=300, k=2: harm(dict(n=n, walks=k, P=dict(today=np.array([1., 3., 9.]), sheet=np.array([a50, a80, 99.]))), F_LEAST[0])["sheet"]; assert (P(1.29, 3.29), P(1.31, 3), P(1, 3.31), P(1, 3, 299), P(1, 3, 300, 1)) == ("HOLDS", "FAILS", "FAILS", "NOT TOLD", "NOT TOLD")  # noqa: E731
    m = lambda a, b: w7(dict(today=a, sheet=b))["sheet"]; assert (m(1., -.4), m(0, .5), m(0, .6), m(2., 1.1), m(.5, 1.)) == ("HOLDS", "HOLDS", "FAILS", "FAILS", "HOLDS") and m(0, np.nan) == "NOT TOLD"  # noqa: E731
    s = np.arange(120); z = s // 30; t = np.r_[np.full(24, .2), np.zeros(96)]; f = lambda x, k=120, zz=z: w4(dict(today=t[:k], sheet=x[:k]), np.full(k, .3), s[:k], zz[:k], ("today", "sheet"))[0]["sheet"]; assert f(t) == "HOLDS" and f(np.r_[np.full(25, .2), np.zeros(95)]) == "FAILS" and f(np.r_[np.full(24, .2), np.full(96, .01)]) == "FAILS" and f(t, 99) == "NOT TOLD" and f(t, zz=z * 0) == "NOT TOLD" and f(np.full(120, .1)) == "FAILS"  # noqa: E731
    v = r.normal(0, 1, 1200); q = np.arange(1200); A = ("today", "sheet"); assert w5(dict(today=v, sheet=.799 * v), q, A)[0]["sheet"] == "HOLDS" and w5(dict(today=v, sheet=.81 * v), q, A)[0]["sheet"] == "FAILS" and w5(dict(today=v, sheet=v), q[:1200] % 999, A)[0]["sheet"] == "NOT TOLD"; h = lambda k: np.where(np.arange(1000) < k, .2, 0); assert [w6(dict(today=h(100), sheet=h(k)), np.arange(1000), A)[0]["sheet"] for k in (0, 120, 121)] == ["HOLDS", "HOLDS", "FAILS"] and w6(dict(today=h(9)[:90], sheet=h(9)[:90]), np.arange(90), A)[0]["sheet"] == "NOT TOLD"  # noqa: E731
    H = lambda **k: {r_: {**dict(half="FAILS", own="FAILS", sheet="HOLDS"), **k.get(r_, {})} for r_ in ("W2", "W3", "W4", "W5", "W6", "W7")}; S = lambda own: {r_: dict(half=1., own=own, sheet=.5) for r_ in ("W2", "W3", "W5")}; go = lambda k, own=.9, w1="YES": goes_on(dict(H(**k), W1=w1), S(own))[0]; every = {r_: dict(own="HOLDS") for r_ in ("W2", "W3", "W4", "W5", "W6", "W7")}  # noqa: E731
    assert go({}) == "sheet" and go(every, .6) == "sheet" and go(every, .54) == "own" and go({**every, "W6": dict(own="FAILS")}, .54) == "sheet" and go({}, w1="NO") is None and go({}, w1="NOT TOLD") is None and go(dict(W2=dict(half="HOLDS"))) is None and go(dict(W3=dict(sheet="FAILS"))) is None and go(dict(W4=dict(sheet="NOT TOLD"))) == "sheet" and go(dict(W5=dict(sheet="NOT TOLD"))) is None and go({**every, "W4": dict(own="HOLDS", sheet="FAILS")}, .7) == "own" and go({**every, "W3": dict(own="HOLDS", sheet="FAILS")}, .7) is None
    y, x = np.indices((40, 40)).astype(float); f = lambda Y: steps(Y * FT) > 0; assert not f(.3 * x).any() and not f(.3 * x + .1 * y).any(); q = f(.2 * y + np.where(x >= 20, 1., 0)); assert q[5:35, 18:22].all() and not q[:, :18].any() and not q[:, 22:].any(); assert not f(np.where(x >= 20, .45, 0)).any()  # noqa: E731
    say("  own_ground_judge: each word on both sides of its number, which arm goes on, and which squares are a real step: ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif sys.argv[1:2] == ["against"] and len(sys.argv) == 4:
        print((against(*sys.argv[2:]) or ("", "", "the second map was made with neither word of 6.108"))[2])
    else:
        raise SystemExit(__doc__)
