"""WHERE THE ROOF'S EDGES ARE LOST, AND WHAT THE FINDER SAW, DRAWN ON THE WALK'S OWN PHOTOS (core session, 2026-12-28; docs/TWIN-TUNING.md 6.82, at the end of STEP B RESULT). Read by edges.py run --look alone; without that word nothing of this is loaded.

The owner, 2026-12-28: "I think this hasn't been explored fully/correctly. There were plenty of good looks at roof edges. Why can't the AR just find roof edges?" edges.py placed one foot in six; its log did not say where the rest went, and nobody had seen a line of it on a photo.
NOTHING HERE FEEDS BACK: edges.py hands over what it made and then judges as it did; every number here is told and none is used.

  run_told   in the process that asks: what the photos had for one run of wall, step by step
  before     why held wall is not asked, or not told
  losses     printed: for the feet that could be told, at which step each ends
  test, test_drawn   the quick self-test of edges.py asks them
  draw       <folder>/<walk>/edgelook-lines.json, PRIVATE (it is of the yard's own photos): kept as twins/<walk>/edgelook-lines.json beside the photos it speaks of

THE FILE, frozen with the page and with the finder of undersides (6.84), which writes edgelook-undersides.json of the same shape (`write` is for both):
  {v: 1, tool, walk, run, made, say, photos: [{key, t, why, shapes: [{kind, pts: [[u, v], ..], ft, photos, say}]}]}; u right and v down, 0 to 1 of the kept photo as shown; at most 40 photos a walk.
`G` below is edges.py itself, handed over: it is run as a script, and importing it here would make a second one.
"""
import datetime
import json
import math
import os

import numpy as np

import eaves as EV

KINDS = ("placed", "alone", "height", "cable", "other", "faint", "wall", "lidar")
MOST, FAINT = 40, 60                            # photos a walk; loose pieces a photo, the longest
LOOSE = (12., 18.)                              # in, high and in plan: how near a lidar roof edge counts as there (a loose check, in no rule)
STEPS = {1: "no piece of line in any photo", 2: "pieces, but no line that enough photos agree on", 3: "a line agreed on, farther behind or out than can be told", 4: "a line there, but the wall goes on past it", 5: "a line there, what is past it not told", 6: "how far out not sure", 7: "a possible cable, how far out sure or not", 8: "sure, not borne out", 9: "PLACED"}
PXS = ((0, 10, "under 10"), (10, 15, "10 to 15"), (15, 1e9, "over 15"))
TRUE = ((0, .001, "none"), (.001, .5, "under half"), (.5, 2, "half or more"))


# ---------------------------------------------------------------- in the process that asks

def run_told(G, P, wall, r, up, tell):
    """What one run of wall had, from what one_run made on its way (tell: its photos, their pieces, every line voted) -> plain numbers, in the wall's own frame"""
    x0, x1, feet = wall.runs[r["run"]]; xc = (x0 + x1) / 2; top = float(np.median(wall.top[feet])); idx = tell["idx"]; X = np.array([xc, 0., top + 1]); d = np.linalg.norm(P.C[idx] - X, axis=1) if len(idx) else np.zeros(0); O = dict(run=r["run"], xc=xc, x0=x0, x1=x1, top=top, idx=idx.tolist(), px=(P.L[idx, 0] / d * np.abs(P.C[idx, 1]) / d).tolist() if len(idx) else [], trued=P.ok[idx].tolist(), pieces=0, photos=[], near=[], lines=[], most=None, used=[], cand=[])
    if "E" not in tell:
        return O
    who, D, _ = tell["E"]; O["pieces"], O["photos"] = len(who), sorted({int(i) for i in who}); at = []
    if len(who):                                # (each piece's own number among its photo's: the rows were taken from there, copied)
        C = P.C[who]; t = (.8 - C[:, 1])[:, None] / D[:, :, 1]; x, z = C[:, 0][:, None] + t * D[:, :, 0], C[:, 2][:, None] + t * D[:, :, 2]; dx = x[:, 1] - x[:, 0]; zc = z[:, 0] + (z[:, 1] - z[:, 0]) / np.where(np.abs(dx) < 1e-6, 1e-6, dx) * (xc - x[:, 0]); O["near"] = sorted({int(i) for i in who[zc < top + G.OVER]}); at = [int(np.flatnonzero((P.D[i] == q).all((1, 2)))[0]) for i, q in zip(who, D)]
    pick = r.get("line"); used = set()
    for L in tell["got"]:
        O["most"] = O["most"] or [L["n"], L["of"]]
        if L["n"] < max(4, .3 * L["of"]):
            continue
        used |= {(int(who[j]), at[j]) for j in L["at"]}; t = np.sort(P.t[L["ph"]]); sp = np.split(t, np.flatnonzero(np.diff(t) > G.APART) + 1)
        O["lines"].append(dict(o=L["o"], h=L["h"], m=L["m"], n=L["n"], of=L["of"], ph=[int(v) for v in L["ph"]], do=2 * L["sdo"], dh=2 * L["sdh"], score=L["score"], spells=sum(len(v) >= 3 for v in sp), reach="up" in L, up=L.get("up"), w=L.get("w"), wire=L.get("cable", 0.) >= .5 and L["w"] > .12, end=not -16.5 < L["o"] < 10.75, pick=bool(pick and pick["o"] == L["o"] and pick["h"] == L["h"] and pick["score"] == L["score"])))
    O["used"], O["cand"] = sorted(used), sorted(set(zip((int(i) for i in who), at))); return O


def cameras(G, P, wall, up):
    """The very cameras an asking looked with (after truing), and in each photo the pieces of line that lie over this wall from 1 ft under its known top to 13 ft over it, short ones too"""
    a, b = min(r[0] for r in wall.runs) - .5, max(r[1] for r in wall.runs) + .5; S = []
    for i in range(P.n):
        d = P.D[i]
        if not len(d):
            S.append([]); continue
        with np.errstate(all="ignore"):
            t = (.8 - P.C[i, 1]) / d[..., 1]; x, z = P.C[i, 0] + t * d[..., 0], P.C[i, 2] + t * d[..., 2]; xm, zm, top = x.mean(1), z.mean(1), wall.topat(x.mean(1)); ok = (d[..., 1] < -.05).all(1) & (t > 0).all(1) & (xm > a) & (xm < b) & (np.abs(z[:, 1] - z[:, 0]) < 1.3 * np.abs(x[:, 1] - x[:, 0])) & (zm > top - 1) & (zm < top + up + G.HIGH)
        S.append(np.flatnonzero(ok).tolist())
    return dict(C=P.C, R=P.R, L=P.L, ok=P.ok, who=P.who, up=up, over=S)


# ---------------------------------------------------------------- where they are lost

def step_of(r, k, how):
    """At which step a run of wall, asked, ends (STEPS). r: its answer, k: run_told's of it, how: whether it was borne out"""
    if r["state"] == "told":
        return 9 if how else 8
    if r["state"] in ("cable", "height"):
        return dict(cable=7, height=6)[r["state"]]
    near = [L for L in k["lines"] if L["reach"]]
    if any(L["wire"] for L in near):            # (one like a cable whose distance is not sure either: edges.py names it neither)
        return 7
    if near:
        return 4 if max(near, key=lambda L: L["score"])["up"] == "wall" else 5
    return 3 if k["lines"] else 2 if k["pieces"] else 1


def roof_edges(roof):
    """The lidar's roof squares with no roof on one of their four sides, or one 2.5 ft lower or more -> (n, 3) m on the map"""
    T, x0, n1, de, dn = roof; Z = np.pad(np.where(np.isfinite(T), T, -1e9), 1, constant_values=-1e9); c = Z[1:-1, 1:-1]; low = np.minimum.reduce([Z[:-2, 1:-1], Z[2:, 1:-1], Z[1:-1, :-2], Z[1:-1, 2:]]); r, q = np.nonzero((c > -1e8) & (low < c - .75)); return np.stack([x0 + q * de, n1 - r * dn, T[r, q]], 1)


def along(lot, w, L, dz=0., dy=0.):
    """A line over a run of wall w: its places a foot apart, m on the map. dz, dy: ft it is moved up and out"""
    _, _, B = lot.fr[w]; x = np.arange(L["x0"] + .5, L["x1"], 1.); return np.c_[B["q0"] + (x[:, None] * B["a"] + (L["o"] + dy) * B["n"]) / EV.FT, B["base"] + (L["h"] + dz + L["m"] * (x - L["xc"])) / EV.FT]


def lies(p, Q):
    """Whether half of these places or more have one of Q within 12 in in height and 18 in in plan"""
    return bool(len(Q)) and sum(bool(((np.abs(Q[:, 2] - v[2]) <= LOOSE[0] / EV.IN) & (np.hypot(*(Q[:, :2] - v[:2]).T) <= LOOSE[1] / EV.IN)).any()) for v in p) * 2 >= len(p)


def once_each(F, on, rank, K):
    """The feet `on`, each foot of real wall once (eaves.once), and by how far its best asking came: a wall held as two lines is one, and the better of the two speaks -> which feet, their best row of rank"""
    keep = EV.once(F, on, K=K); best = np.full(len(on), -1); r = np.flatnonzero([v is not None for v in rank])
    for i in np.flatnonzero(keep):
        e = F["Q"][r] - F["Q"][i]; q = r[(np.abs(e @ F["T"][i]) <= K["step"]) & (np.abs(e @ F["N"][i]) <= K["alike"]) & (F["N"][r] @ F["N"][i] > .5)]; best[i] = max(q, key=lambda j: (rank[j][0], rank[j][1], -j)) if len(q) else -1
    return keep, best


def same_wall(F, on, K, at=None):
    """Which feet (at: of these alone) have one of the feet `on` by them, of the same wall (it may be held as two lines) -> (n) bool"""
    r = np.flatnonzero(on); at = range(len(on)) if at is None else at; v = np.zeros(len(at), bool)
    for j, i in enumerate(at if len(r) else ()):
        e = F["Q"][r] - F["Q"][i]; v[j] = ((np.abs(e @ F["T"][i]) <= K["step"]) & (np.abs(e @ F["N"][i]) <= K["alike"]) & (F["N"][r] @ F["N"][i] > .5)).any()
    return v


BEFORE = ("a piece of wall under 3 ft, or the odd feet at the end of a longer one", "no photo of a laid stretch within 60 ft on its outer side", "photos there, but none holds it from 1 ft under its known top to 3.5 ft over it", "held so by 1 to 3 photos of one stretch, 4 are wanted", "held by 4 as the walk lies on the map, but not as this wall places them", "asked, but the photos stand too much alike to say how far out", "could be told")


def before(G, A, lot, which, walks, lens):
    """What becomes of the held walls before any line is looked for: the photos as the walk lies on the map, by the same tests as steps 1, 2 and 9 -> for each foot its state (BEFORE), how many photos of one stretch hold it, and whether photos stand on its inner side alone"""
    F = lot.F; n = len(F["Q"]); st, held, inner = np.zeros(n, int), np.zeros(n, int), np.zeros(n, bool)
    for w, (wall, feet, B) in lot.fr.items():
        ax = np.array([[*B["a"], 0], [*B["n"], 0], [0, 0, 1.]])
        for i, W in enumerate(walks):
            k = np.flatnonzero(W["laid"]) if which is None or i in which else []
            if not len(k) or not wall.runs:
                continue
            c, s = np.cos(W["turn"][k]), np.sin(W["turn"][k]); Z = np.zeros((len(k), 3, 3)); Z[:, 0, 0], Z[:, 0, 1], Z[:, 1, 0], Z[:, 1, 1], Z[:, 2, 2] = c, -s, s, c, 1; P = G.Seen((W["place"][k] - [*B["q0"], B["base"]]) @ ax.T * EV.FT, np.einsum("ij,njk,nkl->nil", ax, Z, W["R"][k]).transpose(0, 2, 1), G.lenses(W, lens)[k], W["t"][k], W["im"][k]); of = W["stretch"][k]
            for x0, x1, q in wall.runs:
                xc, top, f = (x0 + x1) / 2, float(np.median(wall.top[q])), feet[q]; X = np.array([[a, 0., b] for a in (xc - 1, xc + 1) for b in (top - G.UNDER, top + G.OVER)]); by = np.hypot(P.C[:, 0] - xc, P.C[:, 1]) <= G.FAR; out = by & (P.C[:, 1] > 1); on = [of[j] for j in np.flatnonzero(out) if P.holds(j, X)]; m = max((on.count(v) for v in set(on)), default=0); st[f] = np.maximum(st[f], 4 if m >= 4 else 3 if m else 2 if out.any() else 1); held[f] = np.maximum(held[f], m); inner[f] |= bool(by.any() and not out.any())
    for a in A:
        for r in a["runs"]:
            if not r["moved"] and not r["marks"] and r["n"] >= 4:
                f = lot.feet(a["wall"], r["run"]); st[f] = np.maximum(st[f], 6 if r["can"] < G.SURE and r["held"] >= 4 else 5)
    return st, held, inner & (st == 1)


def losses(G, A, lot, which, title, roof=None, say=print, walks=None, lens="bend"):
    """For one part of the walks, as step B tells it: what becomes of the held wall before a line is looked for (walks: edges.py's, for that alone); at which step each foot that could be told ends, by its best asking and by askings; and what the lines put aside as another thing's edge are -> dict, for the private file"""
    F = lot.F; A = [a for a in A if which is None or a["walk"] in which]; T = G.borne(A); n = len(F["Q"]); b = F["word"] == 1; R = []; q3 = lambda v, d=1: EV.cuts(v, (20, 50, 80), d); how = {(a_["walk"], a_["stretch"], w, k): bool(a_["how"]) for (w, k, dy, m), v in T.items() if not dy and not m for a_ in v}  # noqa: E731
    for a in A:
        S = {r["run"]: r for r in a["runs"] if not r["moved"] and not r["marks"]}
        for k in a["look"]["runs"]:
            r = S[k["run"]]; f = lot.feet(a["wall"], k["run"]); R.append(dict(a=a, r=r, k=k, f=f, w=a["wall"], step=step_of(r, k, how.get((a["walk"], a["stretch"], a["wall"], k["run"]), False)) if r["n"] >= 4 else 0, could=r["can"] < G.SURE and r["held"] >= 4, ft=int(b[f].sum())))
    can = np.zeros(n, bool); rank = [None] * n
    for j, q in enumerate(R):
        if q["could"]:
            can[q["f"]] = True
        for i in q["f"]:
            if q["step"] and (q["could"] or q["step"] == 9) and (rank[i] is None or (q["step"], q["r"]["n"]) > rank[i][:2]):
                rank[i] = (q["step"], q["r"]["n"], j)
    keep, best = once_each(F, can, rank, lot.K); feet = np.flatnonzero(keep & b & (best >= 0)); row = [R[rank[best[i]][2]] for i in feet]; st = np.array([q["step"] for q in row], int); C = [q for q in R if q["could"] and q["ft"]]; aft = lambda s: sum(q["ft"] for q in C if q["step"] == s); all_ = sum(q["ft"] for q in C); O = dict(name=title, could=len(feet), best={STEPS[s]: int((st == s).sum()) for s in STEPS}, askings={STEPS[s]: aft(s) for s in STEPS})  # noqa: E731
    if walks is not None:
        s_, m_, in_ = before(G, A, lot, which, walks, lens); kept, top_ = once_each(F, np.ones(n, bool), [(int(v), int(m), i) for i, (v, m) in enumerate(zip(s_, m_))], lot.K); top_ = top_[kept & b]; c = np.bincount(s_[top_], minlength=7); O["before"] = {v: int(q) for v, q in zip(BEFORE, c)}
        say(f"BEFORE ANY LINE IS LOOKED FOR, {title}. Of {len(top_)} ft of building wall held, each foot once and by the best any walk had of it: " + "; ".join(f"{v} {q}" for v, q in zip(BEFORE, c)) + f". Of those with no photo on the outer side {int(in_[top_].sum())} have some within 60 ft on the inner side alone. A roof's edge over a wall the walks do not hold 6.5 ft tall is in no count here, and on no drawn photo by itself.")
    if not len(feet):
        say(f"WHERE THE EDGES ARE LOST, {title}: no foot of building wall could be told, so none is lost on the way."); return O
    say(f"WHERE THE EDGES ARE LOST, {title}. Ft of building wall that could be told, each foot once and by the BEST of its askings that could tell (PLACED: of any), {len(feet)}: " + "; ".join(f"{v} {int((st == s).sum())}" for s, v in STEPS.items()) + ".")
    say(f"   By askings (each walk's own at each run it could itself tell; the fairer one for WHERE, the best of several leaning to the later steps), {all_} ft in {len(C)}: " + "; ".join(f"{v} {aft(s)}" for s, v in STEPS.items()) + ".")
    # each step's own word, on the best askings that end there (each asking once)
    end = lambda s: list({id(q): q for q in row if q["step"] == s}.values()); E2 = end(2); M = [q["k"]["most"] for q in E2]  # noqa: E731
    if E2:
        say(f"   TOO FEW PHOTOS AGREE, {len(E2)} runs: held by {q3([len(q['k']['idx']) for q in E2], 0)} photos (20 / 50 / 80%), of which {q3([len(q['k']['photos']) for q in E2], 0)} have a piece anywhere from 1 ft under the known top to 13 ft over it and {q3([len(q['k']['near']) for q in E2], 0)} one within 3.5 ft over it. The best line had {q3([v[0] for v in M if v], 0)} photos, {q3([100 * v[0] / max(v) for v in M if v], 0)}% of those that hold it; in {sum(not v for v in M)} runs no line came to the weight of 2 sharp pieces. (Wanted: 4, and 30%.)")
    for t, X in (("THE STRONGEST LINE OF EACH RUN THAT ENDS THERE", [(q, max(q["k"]["lines"], key=lambda L: L["score"])) for q in end(3)]), ("EVERY SUCH LINE, on all walls asked", [(q, L) for q in R for L in q["k"]["lines"] if not L["reach"]])):
        if X:
            back, out = [L["o"] for _, L in X if L["o"] < 0], [L["o"] for _, L in X if L["o"] > 0]; say(f"   A LINE AGREED ON BUT NOT WITHIN 3 IN BEHIND TO 3.6 FT OUT. {t}, {len(X)}: {len(back)} behind the wall, by {q3([-v for v in back])} ft, {sum(v > -1.5 for v in back)} of them by under 1.5 (a mark on its own face, or its own eave put too far in); {len(out)} out of it, by {q3(out)} ft; {q3([L['h'] - q['k']['top'] for q, L in X])} ft over the known top; by {q3([L['n'] for _, L in X], 0)} photos (20 / 50 / 80%). {sum(L['end'] for _, L in X)} of them at the very end of what is searched.")
    # are they roof edges all the same? told beside the lidar and by the walks themselves; no bar, and nothing is taken from it
    far = [(q, dict(L, x0=q["k"]["x0"], x1=q["k"]["x1"], xc=q["k"]["xc"])) for q in R for L in q["k"]["lines"] if not L["reach"] and not L["end"]]
    if far:
        walk = [any(p is not q and p["w"] == q["w"] and p["k"]["run"] == q["k"]["run"] and p["a"]["walk"] != q["a"]["walk"] and G.near(L, M_) for p, M_ in far) for q, L in far]; next_ = [any(p["a"] is q["a"] and p is not q and abs(M_["xc"] - L["xc"]) <= 2 * G.RUN + .1 and G.near(L, M_, M_["xc"] - L["xc"]) for p, M_ in far) for q, L in far]; two = [L["spells"] >= 2 for _, L in far]; any_ = [a or c or d for a, c, d in zip(walk, next_, two)]; at = [along(lot, q["w"], L) for q, L in far]
        has = same_wall(F, lot.mark({(q["w"], q["k"]["run"]) for q in R if q["step"] == 9}), lot.K); ft = lambda on: (lambda m: [int(m.sum()), int((m & ~has).sum())])(EV.once(F, lot.mark({(q["w"], q["k"]["run"]) for (q, _), v in zip(far, on) if v}), K=lot.K) & b); z = lambda v: f"{v[0]} ft of building wall ({v[1]} of them with no edge PLACED)"; own = [(q["w"], along(lot, q["w"], dict(q["r"]["line"], x0=q["k"]["x0"], x1=q["k"]["x1"], xc=q["k"]["xc"]))) for q in R if q["step"] >= 8]; told = lambda same: [lies(p, np.concatenate([v for w, v in own if (w == q["w"]) == same] or [np.zeros((0, 3))])) for (q, _), p in zip(far, at)]; here, other = told(True), told(False); new = [not (x or y) for x, y in zip(here, other)]; both = lambda *v: [all(x) for x in zip(*v)]  # noqa: E731
        O["aside"] = dict(lines=len(far), walks=sum(walk), next=sum(next_), spells=sum(two), any=sum(any_), here=sum(here), other=sum(x and not y for x, y in zip(other, here)), new=sum(new), new_any=sum(both(new, any_)), new_any_ft=ft(both(new, any_)), new_walks=sum(both(new, walk)), new_walks_ft=ft(both(new, walk)))
        say(f"   PUT ASIDE AS ANOTHER THING'S EDGE, {len(far)} lines ({sum(bool(q['ft']) for q, _ in far)} over a building's wall). By step 8's own test {sum(walk)} are borne out by another walk's such line at the same run, {sum(next_)} by the next run or the one after, {sum(two)} by two spells, {sum(any_)} by any of these. {sum(here)} lie within 12 in in height and 18 in in plan of an edge TOLD FOR THE SAME WALL (its gutter's other rim, or the same edge at a wrong distance: not lost), {O['aside']['other']} of one told for another wall. THE OTHER {sum(new)}: {O['aside']['new_any']} borne out, over {z(O['aside']['new_any_ft'])}, {O['aside']['new_walks']} of them by another walk, over {z(O['aside']['new_walks_ft'])}.")
        if roof is not None:
            Q = roof_edges(roof); on = [lies(p, Q) for p in at]; mv = [sum(lies(along(lot, q["w"], L, dz, dy), Q) for q, L in far) for dz, dy in ((0., 4.), (0., -4.), (3., 0.), (-3., 0.))]; O["aside"].update(lidar=sum(on), lidar_moved=mv, lidar_new=sum(both(on, new)), lidar_new_ft=ft(both(on, new)), lidar_new_any=sum(both(on, new, any_)), lidar_new_any_ft=ft(both(on, new, any_)))
            say(f"   Beside the lidar, a loose check with no bar and in no rule: {sum(on)} of the {len(far)} lie as near a roof edge of its own (the same lines moved 4 ft out or back, or 3 ft up or down: {np.mean(mv):.1f}). OF THE OTHER {sum(new)}: {O['aside']['lidar_new']}, over {z(O['aside']['lidar_new_ft'])}; borne out too {O['aside']['lidar_new_any']}, over {z(O['aside']['lidar_new_any_ft'])}. Only the feet with no edge PLACED could be gained.")
    # by how large the wall stands in the photos, and by whether they were trued
    mean = lambda q, k: float(np.median(q["k"][k])) if k == "px" else float(np.mean(q["k"][k]))  # noqa: E731
    for t, k, B in (("BY PX A FOOT of wall (the middle photo of the best asking)", "px", PXS), ("BY HOW MANY OF ITS PHOTOS WERE TRUED", "trued", TRUE)):
        v = np.array([mean(q, k) for q in row]); say(f"   {t}, ft that end at " + " / ".join(["no piece", "too few photos", "not within reach", "wall past it", "not told past it", "how far out", "cable", "not borne out", "PLACED"]) + ": " + "; ".join(f"{name}: " + " / ".join(str(int(((v >= lo) & (v < hi) & (st == s)).sum())) for s in STEPS) for lo, hi, name in B if ((v >= lo) & (v < hi)).any()) + ".")
    Z = np.array([(px, tr, i in q["k"]["photos"], i in q["k"]["near"], any(i in L["ph"] for L in q["k"]["lines"]), any(i in L["ph"] for L in q["k"]["lines"] if L["reach"])) for q in C for i, px, tr in zip(q["k"]["idx"], q["k"]["px"], q["k"]["trued"])], float).reshape(-1, 6)
    if len(Z):
        t = lambda m: f"{int(m.sum()):,} looks, {EV.pc(Z[m, 2].sum(), m.sum())} with a piece, {EV.pc(Z[m, 3].sum(), m.sum())} with one within 3.5 ft of the known top, {EV.pc(Z[m, 4].sum(), m.sum())} on a line agreed on, {EV.pc(Z[m, 5].sum(), m.sum())} on one within reach"; say(f"   BY LOOK (one photo at one run of 4 ft, of the askings that could tell). Trued: {t(Z[:, 1] > 0)}. Not trued: {t(Z[:, 1] == 0)}."); say("   The same by px a foot. " + ". ".join(f"{name}: {t((Z[:, 0] >= lo) & (Z[:, 0] < hi))}" for lo, hi, name in PXS if ((Z[:, 0] >= lo) & (Z[:, 0] < hi)).any()) + ".")  # noqa: E731
    return O


# ---------------------------------------------------------------- drawn on the photos

def thin(p, tol=.2):
    """A line of places with those left out that lie within tol px of the chord"""
    if len(p) < 3:
        return p
    a, d = p[0], p[-1] - p[0]; m = math.hypot(*d); e = np.abs((p[:, 0] - a[0]) * d[1] - (p[:, 1] - a[1]) * d[0]) / m if m > 1e-9 else np.hypot(*(p - a).T); k = int(e.argmax()); return np.concatenate([thin(p[:k + 1], tol)[:-1], thin(p[k:], tol)]) if e[k] > tol else p[[0, -1]]


def seen(P, i, X):
    """Places in the wall's frame, one after another (close: a lens bends the line between them) -> the pieces of it inside photo i, as u, v of the kept photo. The same camera, bend and truing the asking looked with; what the photo was shrunk by falls out, u and v being shares of it"""
    H, W = P.im.shape[1:]; p, d = P.proj(i, X); out, run = [], []; ok = lambda q: 0 <= q[0] <= W and 0 <= q[1] <= H; wh = np.array([W, H], float)  # noqa: E731

    def cut(a, c):                              # (from a inside to c outside: where the line leaves the picture)
        s = min((((W if c[j] > wh[j] else 0) if j == 0 else (H if c[j] > wh[j] else 0)) - a[j]) / (c[j] - a[j]) for j in (0, 1) if not 0 <= c[j] <= wh[j]); return a + s * (c - a)
    for j in range(len(X)):
        if d[j] <= 1 or (run and d[j - 1] <= 1):
            out.append(run); run = []
        if d[j] > 1:
            here = ok(p[j])
            if here:
                if not run and j and d[j - 1] > 1 and not ok(p[j - 1]):
                    run.append(cut(p[j], p[j - 1]))
                run.append(p[j])
            elif run:
                run.append(cut(run[-1], p[j])); out.append(run); run = []
    out.append(run); return [(thin(np.array(r)) / wh).clip(0, 1).tolist() for r in out if len(r) > 1]


def camera_of(G, a, W):
    c = a["look"]; H, w = W["im"].shape[1:]; return G.Seen(c["C"], c["R"], c["L"], np.zeros(len(c["C"])), np.broadcast_to(np.uint8(0), (len(c["C"]), H, w)))


def outline(wall):
    """Round a wall as the walk holds it: its foot, its ends, its known top"""
    x = np.arange(0, wall.L + .01, .5); up = lambda q: np.linspace(wall.lowat(q), wall.topat(q), 12); X = [np.c_[x, 0 * x, wall.lowat(x)], np.c_[np.full(12, wall.L), np.zeros(12), up(wall.L)], np.c_[x[::-1], 0 * x, wall.topat(x[::-1])], np.c_[np.zeros(12), np.zeros(12), up(0.)[::-1]]]; return np.concatenate(X)  # noqa: E731


def lidar_line(G, wall, feet, B, F, roof):
    """The lidar's roof edge over each foot of a wall, as edges.py sets a line beside it (the outermost roof square within 5 ft in or out), in the wall's frame; where its roof goes on past those 5 ft there is no edge to draw -> pieces of one line"""
    T, x0, n1, de, dn = roof; s = np.arange(-1.5, 1.51, .1); P = []
    for x, i in zip(wall.x, feet):
        p = F["Q"][i] + s[:, None] * F["N"][i]; c, q = np.round((p[:, 0] - x0) / de).astype(int), np.round((n1 - p[:, 1]) / dn).astype(int); ok = (c >= 0) & (q >= 0) & (c < T.shape[1]) & (q < T.shape[0]); v = np.where(ok, T[np.clip(q, 0, T.shape[0] - 1), np.clip(c, 0, T.shape[1] - 1)], np.nan); k = np.flatnonzero(np.isfinite(v)); P.append((x, s[k[-1]] * EV.FT, (v[k[-1]] - B["base"]) * EV.FT) if len(k) and k[-1] < len(s) - 1 else None)
    out, run = [], []
    for p in P + [None]:
        if p is None or (run and (p[0] - run[-1][0] > 1.5 or abs(p[2] - run[-1][2]) > 2)):
            out.append(run); run = []
        if p is not None:
            run.append(p)
    return [np.concatenate([np.linspace(a, c, 4)[:-1] for a, c in zip(r[:-1], r[1:])] + [np.array(r[-1:])]) for r in out if len(r) > 1]


def picks(S, blur, wide):
    """Which photos of a walk to draw on. S: [dict(wall, building, ft, runs, own: photos with a line found, look: {photo: {run: px a foot}})], one an asking; blur, wide: each photo's -> their rows, best looks first come first: each wall searched from its best look, then the runs of it that did not show, then photos with a line and photos with none by turns"""
    sharp = lambda p: 1 / max(1., blur[p]); score = lambda s, p, runs=None: sharp(p) * sum(min(v, 20.) for k, v in s["look"].get(p, {}).items() if runs is None or k in runs); S = sorted(S, key=lambda s: (not s["building"], -s["ft"], s["wall"])); got = []; best = lambda s, runs=None: max(s["look"], key=lambda p: (score(s, p, runs), -p), default=None)  # noqa: E731
    walls = {}
    for s in S:
        walls.setdefault(s["wall"], []).append(s)
    for V in walls.values():
        s = max(V, key=lambda s: score(s, best(s)) if s["look"] else -1); p = best(s)
        if p is not None and p not in got and not any(score(q, g) >= .7 * score(s, p) for q in V for g in got) and len(got) < MOST:
            got.append(p)
    for V in walls.values():
        for s in V:
            left = {k for v in s["look"].values() for k in v} - {k for q in V for g in got for k in q["look"].get(g, {})}
            while left and len(got) < MOST:
                p = best(s, left); got.append(p); left -= set(s["look"][p])
    own = {p for s in S for p in s["own"]}; tot = {}
    for s in S:
        for p in s["look"]:
            tot[p] = tot.get(p, 0) + score(s, p) * (1 if s["building"] else .3)
    order = sorted(tot, key=lambda p: (-tot[p], p)); pools = [[p for p in order if (p in own) == y and p not in got] for y in (True, False)]
    if len(got) >= MOST and len({p in own for p in got}) == 1 and pools[got[0] in own]:          # (both kinds are shown, whatever the walls ask)
        got[-1] = pools[got[0] in own][0]
    turn = 0
    while len(got) < MOST and any(pools):
        q = pools[turn % 2]; turn += 1; near = [p for p in q if all(abs(wide[p] - wide[g]) > 3 for g in got)]; q[:] = near
        if q:
            got.append(q.pop(0))
    return got


def draw(G, A, lot, walks, folder, run, roof=None, say=print):
    """The file of each walk that was asked, from the askings as they are -> how many files"""
    T = G.borne(A); how = {(x["walk"], x["stretch"], w, k): bool(x["how"]) for (w, k, dy, m), v in T.items() if not dy and not m for x in v}; F = lot.F; files = 0; name = lambda w: EV.WORDS.get(int(np.bincount(F["word"][lot.fr[w][1]], minlength=5).argmax()), "no name")  # noqa: E731
    lidar = {w: lidar_line(G, wall, f, B, F, roof) for w, (wall, f, B) in lot.fr.items() if any(a["wall"] == w for a in A)} if roof is not None else {}
    for i, W in enumerate(walks):
        mine = [a for a in A if a["walk"] == i]; S = []
        if not mine:
            say(f"   walk {W['id']}: nothing of it was asked, nothing drawn."); continue
        for a in mine:
            c = a["look"]; look, own = {}, set()
            for k, r in zip(c["runs"], [r for r in a["runs"] if not r["moved"] and not r["marks"]]):
                for p, px in zip(k["idx"], k["px"]):
                    look.setdefault(int(c["who"][p]), {})[k["run"]] = px
                own |= {int(c["who"][p]) for p in (r["line"]["ph"] if "line" in r else ())}
            S.append(dict(wall=a["wall"], building=bool((F["word"][lot.fr[a["wall"]][1]] == 1).mean() > .5), ft=len(lot.fr[a["wall"]][1]), own=own, look=look))
        got = picks(S, W["blur"], W["t"]); used, photos, walls = {}, [], set(); own = {p for s in S for p in s["own"]}
        for a in mine:
            for k in a["look"]["runs"]:
                for p, s in k["used"]:
                    used.setdefault(int(a["look"]["who"][p]), set()).add(s)
        for p in sorted(got):
            shapes = {k: [] for k in KINDS}; add = lambda kind, pts, ft, n, t: shapes[kind].append(dict(kind=kind, pts=pts, ft=ft, photos=n, say=t)); loose = {}; words = []  # noqa: E731
            for a, s in zip(mine, S):
                c = a["look"]; at = np.flatnonzero(c["who"] == p)
                if not len(at):
                    continue
                j = int(at[0]); P = camera_of(G, a, W); wall, f, B = lot.fr[a["wall"]]; walls.add(a["wall"]); off = lambda x, o, z: round(float(np.linalg.norm(P.C[j] - [x, o, z])), 1); high = float(np.median(wall.top - wall.low)); mid = off(wall.L / 2, 0, float(np.median(wall.top))); word = name(a["wall"])  # noqa: E731
                t = f"wall {a['wall'] + 1}, {word}, {len(f)} ft long, known up to {high:.0f} ft high" + (f" and {c['up']:.0f} ft more by the photos" if c["up"] else "") + ("; this photo could be lined up on it" if c["ok"][j] else "; this photo could not be lined up on it")
                for q in seen(P, j, outline(wall)):
                    add("wall", q if q[0] == q[-1] else q + q[-2::-1], mid, a["n"], t)      # (the page closes a wall's outline; where the picture cuts it off the way back is the way there, so that no line is drawn across the picture)
                for X in lidar.get(a["wall"], ()):
                    for q in seen(P, j, X):
                        add("lidar", q, off(*X[len(X) // 2]), None, "")
                n = dict.fromkeys(("placed", "alone", "height", "cable"), 0); here = 0
                for k, r in zip(c["runs"], [r for r in a["runs"] if not r["moved"] and not r["marks"]]):
                    for L in k["lines"]:
                        x = np.linspace(k["x0"], k["x1"], 9); X = np.c_[x, np.full(9, L["o"]), L["h"] + L["m"] * (x - k["xc"])]; has = "" if j in L["ph"] else "; this photo has no piece of it, it is drawn where it should be"; by = f"{L['n']} of {max(L['n'], L['of'])} photos agree{has}"; out = f"{abs(L['o']):.1f} ft {'out from' if L['o'] >= 0 else 'behind'} the wall" + ("" if s["building"] else f", which is not named a building but {word}")
                        if L["pick"]:
                            kind = dict(told="placed" if how.get((i, a["stretch"], a["wall"], k["run"])) else "alone", height="height", cable="cable")[r["state"]]; said = f"{out}; {by}"; n[kind] += 1; here += j in L["ph"]
                        else:
                            kind = "cable" if L["reach"] and L["wire"] else "other"; said = (f"{out}, farther than it allows for this wall's roof" if not L["reach"] else f"{out}, not used" if L["wire"] else "a line here, but the wall seems to go on past it" if L["up"] == "wall" and L["w"] <= .12 else "a line here, but it could not tell what is past it" if L["w"] <= .12 else "a weaker line than the one taken here") + f"; {by}"
                        for q in seen(P, j, X):
                            add(kind, q, off(k["xc"], L["o"], L["h"]), L["n"], said)
                cand = {s_ for k in c["runs"] for p_, s_ in k["cand"] if p_ == j}
                for s_ in c["over"][j]:
                    loose[s_] = loose.get(s_, False) or s_ in cand
                for s_ in cand:
                    loose[s_] = True
                words.append([s["building"], [f], len(c["runs"]), n, here, f"{'building' if s['building'] else word} wall, {len(f)} ft long, {mid:.0f} ft away"])
            wh = np.array([W["im"].shape[2], W["im"].shape[1]], float); G4 = W["S"][p]
            for s_ in sorted((v for v in loose if v not in used.get(p, ())), key=lambda v: -math.hypot(*(G4[v][2:] - G4[v][:2])))[:FAINT]:
                add("faint", (G4[s_].reshape(2, 2) / wh).clip(0, 1).tolist(), None, None, "" if loose[s_] else "too short over the wall to count")
            words.sort(key=lambda v: (not v[0], -len(v[1][0]))); V, words = words, []
            for v in V:                         # (a wall held as two lines is one: said once, with the pieces of both)
                on = np.zeros(len(F["Q"]), bool); on[v[1][0]] = True; same = next((q for q in words if q[0] == v[0] and same_wall(F, on, lot.K, q[1][0]).mean() * len(q[1][0]) >= .5 * len(v[1][0])), None)
                if same:
                    same[1] += v[1]; same[2] += v[2]; same[4] += v[4]; same[3] = {k: same[3][k] + v[3][k] for k in v[3]}
                else:
                    words.append(v)
            words = [v[5] + (", held as two lines" if len(v[1]) > 1 else "") + ": " + (f"of its {v[2]} pieces " + ", ".join(f"{v[3][k]} {t_}" for k, t_ in (("placed", "sure"), ("alone", "not proved"), ("height", "known in height only"), ("cable", "maybe a cable")) if v[3][k]) + (f", {v[4]} of those seen in this photo" if v[4] else ", all by other photos: nothing found in this one") if any(v[3].values()) else "no edge found over it") for v in words]
            why = "; ".join(words[:3]) + (f"; and {len(words) - 3} walls more" if len(words) > 3 else ""); photos.append(dict(key=os.path.basename(W["files"][p]), t=float(W["t"][p]), why=why, shapes=[v for k in ("lidar", "wall", "faint", "other", "cable", "height", "alone", "placed") for v in shapes[k]]))
        write(G, folder, "lines", W["id"], run, "Over each wall the walk holds, a straight line that many photos agree on, with something else than that wall past it: a roof's edge. It looks only over walls the walks hold 6.5 ft tall or more, and the photos here are of those alone: a good look at a roof over any other wall is not among them.", photos); files += 1; none = sum(p not in own for p in got)
        say(f"   walk {W['id']}: {len(got)} photos of the {len({p for s in S for p in s['look']})} that were asked, showing {len(walls)} of its {len({s['wall'] for s in S})} searched walls; {len(got) - none} that gave a piece to an edge that was told, {none} that gave none (an edge found by other photos is drawn on these too, and said so). Shapes: " + ", ".join(f"{k} {sum(q['kind'] == k for v in photos for q in v['shapes']):,}" for k in KINDS) + ".")
    return files


def write(G, folder, tool, walk, run, what, photos):
    """One walk's drawing -> its file. G: only its `rounded` (figures to four places: a sixteenth of a pixel)"""
    assert len(photos) <= MOST and all(q["kind"] in KINDS for p in photos for q in p["shapes"]); d = os.path.join(folder, str(walk)); os.makedirs(d, exist_ok=True); f = os.path.join(d, f"edgelook-{tool}.json")
    with open(f, "w") as o:
        json.dump(G.rounded(dict(v=1, tool=tool, walk=str(walk), run=run, made=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), say=what, photos=photos)), o, separators=(",", ":"))
    return f


# ---------------------------------------------------------------- proved

def test(G):
    """What can be known to the last figure: the drawing against a camera written another way, where a line leaves the picture; the steps; which photos are taken"""
    r = np.random.default_rng(3); R = G.turned(np.array([[-1., 0, 0], [0, 0, -1], [0, -1, 0]]), [.05, .3, -.04]); C = np.array([2., 18, 5]); L = [450., 440., 146., 317., .05]; P = camera_of(G, dict(look=dict(C=np.array([C]), R=np.array([R]), L=np.array([L]))), dict(im=np.zeros((1, 640, 288), np.uint8))); x = np.linspace(-20, 25, 181); X = np.c_[x, .8 + 0 * x, 11 + .3 * x]
    q = (X - C) @ R.T; u = q[:, :2] / q[:, 2:]; p = u * (1 + .05 * np.minimum((u * u).sum(1), 4))[:, None] * [450, 440] + [146, 317]; ok = (q[:, 2] > 1) & (p >= 0).all(1) & (p <= [288, 640]).all(1); got = [np.array(v) * [288, 640] for v in seen(P, 0, X)]; assert len(got) == 1 and 10 < ok.sum() < 170, "one line, seen in part"
    a, b = got[0][:-1], got[0][1:]; e = b - a; t = np.clip(((p[ok][:, None] - a) * e).sum(-1) / (e * e).sum(-1), 0, 1); assert np.hypot(*np.moveaxis(p[ok][:, None] - a - t[..., None] * e, -1, 0)).min(1).max() < .25 and len(got[0]) < ok.sum() / 3, "a drawn line leaves its camera's own"
    assert all(min(abs(v[0]), abs(v[0] - 288), abs(v[1]), abs(v[1] - 640)) < .01 for v in (got[0][0], got[0][-1])) and not seen(P, 0, X + [0, 40, 0]), "a line that leaves the picture does not end at its edge, or one behind the camera is drawn"
    z = lambda **k: dict(dict(reach=False, up=None, score=1., wire=False), **k); w = lambda state="none", how=False, pieces=9, lines=(): step_of(dict(state=state), dict(pieces=pieces, lines=list(lines)), how)  # noqa: E731
    assert [w(pieces=0), w(), w(lines=[z()]), w(lines=[z(), z(reach=True, up="wall", score=2.), z(reach=True, up="not told")]), w(lines=[z(reach=True, up="not told")]), w("height"), w("cable"), w("told"), w("told", True)] == list(range(1, 10)) == list(STEPS) and w(lines=[z(reach=True, up="wall", score=9.), z(reach=True, up="else", wire=True)]) == 7, "a step is told as another"
    n = 200; S = [dict(wall=k, building=k < 6, ft=10 + k, own=set(range(0, 30)) if not k else set(), look={int(p): {0: 5. + p % 7, 1 + p % 2: 9.} for p in r.choice(n, 40, replace=False)} if k else {p: {0: 9., 1: 9.} for p in range(30)}) for k in range(9)]; got = picks(S, np.ones(n), np.arange(n) * 2.); assert len(got) == len(set(got)) == MOST and all(any(p in s["look"] for p in got) for s in S) and 5 <= sum(p in S[0]["own"] for p in got) < 35 and all({k for v in s["look"].values() for k in v} == {k for p in got for k in s["look"].get(p, {})} for s in S), "a searched wall, or a run of it, is on no photo"
    many = [dict(wall=k, building=True, ft=9, own={k}, look={k: {0: 9.}}) for k in range(60)] + [dict(wall=60, building=False, ft=3, own=set(), look={60: {0: 9.}})]; got = picks(many, np.ones(61), np.arange(61) * 9.); assert len(got) == MOST and 60 in got, "photos with a line alone, though one without is there"

    # what becomes of a wall before a line is looked for: 14 ft of wall, 10 ft tall, its last 2 ft an end left over; photos square on 26 ft out, 80 ft out, behind it, and too few of them
    m = np.arange(14) + .5; F = dict(Q=np.c_[m / EV.FT, 0 * m], N=np.tile([0., 1.], (14, 1)), T=np.tile([1., 0.], (14, 1)), wall=np.zeros(14, int), low=0 * m, top=0 * m + 10 / EV.FT, word=np.ones(14, int)); lot = G.Lot(F, {0: G.frame_of(F, 0)}, dict(EV.KNOBS)); face = np.array([[-1., 0, 0], [0, 0, -1], [0, -1, 0]]).T

    def of(n, y, z=8., turn=face, stretch=0):
        return dict(laid=np.ones(n, bool), turn=np.zeros(n), place=np.tile([7 / EV.FT, y / EV.FT, z / EV.FT], (n, 1)), R=np.tile(turn, (n, 1, 1)), lens=np.tile([450., 450., 144., 320.], (n, 1)), wh=np.tile([288., 640.], (n, 1)), im=np.zeros((n, 640, 288), np.uint8), t=np.arange(n) * 1., stretch=np.arange(n) // 3 if stretch else np.zeros(n, int))
    got = [before(G, [], lot, None, [w_], "bend") for w_ in (of(9, 40.), of(3, 40.), of(9, 40., stretch=1), of(9, 40., turn=face * [1, 1, -1]), of(9, 80.), of(9, -30.))]; assert [int(v[0][1]) for v in got] == [4, 3, 3, 2, 1, 1] and [bool(v[2][1]) for v in got] == [False] * 5 + [True] and all((v[0][12:] == 0).all() and v[1][1] == q for v, q in zip(got, (9, 3, 3, 0, 0, 0))), "what becomes of a held wall before a line is looked for is told wrong"
    assert same_wall(F, m < 4, lot.K)[:4].all() and not same_wall(F, m < 4, lot.K)[8:].any(), "feet of the same wall"


def test_drawn(folder, walk, raw, photos, T, log, was, now):
    """The quick self-test's walk on files, drawn: the found lines on the picture's own eave (by the cameras the pictures were made with, written out here), the file as the page wants it, and nothing else of the log or the file touched"""
    import edges_yard as Y
    J = json.load(open(os.path.join(folder, walk, "edgelook-lines.json"))); assert (J["v"], J["tool"], J["walk"], J["run"]) == (1, "lines", walk, "r1") and 5 <= len(J["photos"]) <= MOST and all(set(p) == {"key", "t", "why", "shapes"} and os.path.exists(os.path.join(raw, p["key"])) and p["why"] for p in J["photos"]); S = [(p, s) for p in J["photos"] for s in p["shapes"]]; assert all(set(s) == {"kind", "pts", "ft", "photos", "say"} and s["kind"] in KINDS and len(s["pts"]) >= 2 and all(0 <= v <= 1 for q in s["pts"] for v in q) for _, s in S) and all(s["pts"][0] == s["pts"][-1] for _, s in S if s["kind"] == "wall") and {"placed", "wall", "faint", "other"} <= {s["kind"] for _, s in S} and all(sum(q in p["why"] for q in ("seen in this photo", "nothing found in this one", "no edge found")) for p in J["photos"]), "the file is not of the shape the page reads"
    off = []
    for p, s in S:
        if s["kind"] == "placed" and "no piece" not in s["say"]:
            f = photos[int(p["key"][4:8])]; q, x = np.array(s["pts"]) * [Y.W, Y.H], np.linspace(-.8, T["L"] + .8, 100); D = []
            for o, h, _ in T["edges"]:
                c = (np.c_[x, 0 * x + o, 0 * x + h] - f["C0"]) @ f["R0"].T; c = c[c[:, 2] > 1]; u = c[:, :2] / c[:, 2:]; e = u * (1 + Y.BEND * (u * u).sum(1))[:, None] * Y.F + [Y.W / 2, Y.H / 2]; a, d = e[:-1], np.diff(e, axis=0); t = np.clip(((q[:, None] - a) * d).sum(-1) / (d * d).sum(-1), 0, 1); D.append(np.hypot(*np.moveaxis(q[:, None] - a - t[..., None] * d, -1, 0)).min(1).max())
            off.append(min(D))
    assert len(off) >= 8 and np.percentile(off, 50) < 1.2 and np.percentile(off, 80) < 2, f"a found eave is drawn {np.round(np.percentile(off, (50, 80, 100)), 1)} px off the picture's"
    Z = now.pop("losses"); assert now == was and all(sum(z["best"].values()) == z["could"] for z in Z) and Z[0]["could"] == now["parts"][0]["can"] > 0 and Z[0]["best"]["PLACED"] >= .8 * now["parts"][0]["placed"], "the losses do not add up, or something else of the file is changed by looking"
    B = Z[0]["before"]; assert sum(B.values()) == now["parts"][0]["wall"] and B[BEFORE[6]] == Z[0]["could"], "the held feet do not add up"
    t = lambda s: [v for v in s.splitlines() if not v.startswith("[")]; a, b = t(log[0]), t(log[1]); assert b[:len(a)] == a and any(v.startswith("WHERE THE EDGES ARE LOST") for v in b[len(a):]), "something else of the log is changed by looking"  # noqa: E731
    return f"{len(off)} drawings of a found eave, the worst point of each {np.percentile(off, 50):.1f} / {np.percentile(off, 80):.1f} / {max(off):.1f} px (50 / 80 / 100%) off the picture's own eave, of a picture 288 x 640"
