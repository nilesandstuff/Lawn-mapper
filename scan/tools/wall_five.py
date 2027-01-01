"""
THE FIVE OLDER WALKS THE TAUGHT NET HAS NEVER SEEN, JUDGED TOGETHER, ONCE. A PRINT (core session, 2027-01-01; docs/TWIN-TUNING.md 6.119 (6); bench task `edges`, the words marks=yes five=net, then five=judge). No map reads it.

    python -I scan/tools/wall_five.py order <out.json> <made map's folder> --walk <raw walk dir> <photos dir> <grids dir> --learnt <folder of learnt_depth.py run --five> [--jobs n]
        after each walk's net: V1 to V3, the windows written, the halves alike, and that only photos within 20 s bear its cells out. No K is read and no twin is opened
    python -I scan/tools/wall_five.py judge <out.json> <made map's folder> (--walk <raw> <photos> <grids> --learnt <its folder, or - for a walk twice VOID>) x5 --twin <clean.npz> <twin-map.json> [--read fixed] [--jobs n]
        the six bars on the five together, K1 to K3 first, the twin last; and the line of (6)'s table it comes to
    python -I scan/tools/wall_five.py plan <folder of five-ran-<walk>.json> <the words it was asked with> <yes: VOID walks may run once more>      a line a walk: what five=net has to do with it
    python -I scan/tools/wall_five.py --selftest

WHAT "TOGETHER" IS. One list of walls is made once for the five, so a real wall is one wall in every count and draw; a pair of looks is of one walk; dots are thinned and each wall's middle taken out walk by walk, then summed; the lean is one a walk.
A walk twice VOID counts in K1 and K6 (so K5) as today's depth and is in none of the rest. No walk is judged by itself: its own figures are told, and say only whether the MAP would take its new depth. The counting is wall_marks.py's own; only the sums are made here.
The lidar drops and moves nothing. No number of FIVE moves after the first of these nets has run. The log holds walk ids, counts, shares and inches alone.
"""
import json
import math
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_marks as WM  # noqa: E402  (it says one thread a process before numpy is read)
import wall_why as WY  # noqa: E402

import numpy as np  # noqa: E402

FIVE = dict(                                        # docs/TWIN-TUNING.md 6.119 (6); K1 to K5 are wall_marks.LEARNT's
    K6=(.87, 1.05, 95), was=.80,                    # the haze; 36 to 60 in; draws under 1. Told: 6.118's bar, which stays the map's
    view=(1.00, .60, .40, .75), row=.95,            # K2 alone fails: at most, F1, F2, the net's lean in a foot (and, (12), K2 over its own bar still with each walk's lean taken out). K6 alone fails: at most
    own=(.80, 200, 1.25, 30, 6))                    # the map leaves a walk's new depth out: its own K3 over, of marks; its own K2 over, of pairs, walls
KS = ("K1", "K2", "K3", "K4", "K6", "K5")
MAPS, VIEW, CLOSED, UNNEEDED, ROW, END = "THE MAPS", "A TRIAL VIEW, NOT PASSED", "CLOSED", "THE NET IS NOT NEEDED", "A ROW", "THE END"
HOLDS, FAILS, NONE, BARS6 = WM.HOLDS, WM.FAILS, WM.NONE, WM.LEARNT
say, r1, cuts, pct, ratio, of, to = WM.say, WM.r1, WM.cuts, WM.pct, WM.ratio, WM.of, WM.to


# ---------------------------------------------------------------- one walk

def near_alone(X):
    """Is every trusted cell of the net's one that photos within 20 s bear out by themselves? -> what is wrong, or none"""
    a, b = X["M"]["learnt"], X["M"]["near"]; J = X["J"]; J = J.get("knobs") or {}
    return [] if J.get("close") is True and a is not None and b is not None and np.array_equal(a, b) else ["its depth is not of cells that photos within 20 s bear out by themselves"]


def silent(P, S):
    """A walk twice VOID: today's depth, and no mark of any use"""
    z = np.zeros((len(P), WM.NY, WM.NX), np.float32); return dict(J={}, W=WM.windows4(S), M={v: z for v in (*WM.WAYS, "near")}, left=None, void=[], dead=True)


def ready(P, by, S, walls, count, X, walk, jobs=1, say=say):
    """A walk ready to be counted -> dict(walk, P, X, T, O, void)"""
    if X.get("dead"):
        for i, p in enumerate(P):
            p["i"] = i
        T, O, _ = WM.answers(P, walls, jobs); Q = O["cells"]; Q.update({v: np.zeros(len(Q["photo"]), np.float32) for v in (*WM.WAYS, "near")}); A = dict(void=[], stopped=None)
    else:
        X["void"] += near_alone(X); T, O, A = WM.in_order(P, by, S, walls, count, X, walk, jobs, say)
    return dict(walk=walk, P=P, X=X, T=T, O=O, void=A["void"] + ([A["stopped"]] if A["stopped"] else []), said=A, dead=bool(X.get("dead")))


# ---------------------------------------------------------------- the bars

k2 = lambda D, g: (lambda e: dict(ratio=ratio(e[1], e[0]), was=float(e[0]), now=float(e[1]), pairs=D.shape[1], walls=len(np.unique(g))))(D.mean(1) if D.shape[1] else (math.nan,) * 2)  # noqa: E731
off = lambda R, i: 12 * np.abs(R[:, i] - R[:, 1])  # noqa: E731


def k3(R):
    k = R[np.isfinite(R[:, 2])]; return dict(ratio=ratio(pct(off(k, 2), 80), pct(off(k, 0), 80)), was=[pct(off(k, 0), q) for q in (50, 80)], now=[pct(off(k, 2), q) for q in (50, 80)], marks=len(np.unique(k[:, 6])), spots=len(k))


def by_the_walks(W, say=say):
    """K1, K2 and K3 on the walks together, and what is told beside them"""
    B, K = BARS6, WM.KNOBS; A = dict(each={}); nw = len(W[0]["T"]["L"]); n = np.zeros(nw, int); cells = trusted = seen = 0; D, g, at, G, R = [], [], [], [], []
    for i, w in enumerate(W):
        Q, m = w["O"]["cells"], w["O"]["cells"]["learnt"]; t = m > 0; n += np.bincount(Q["wall"][t], minlength=nw); cells += len(t); trusted += int(t.sum()); seen = seen + (np.bincount(Q["wall"], minlength=nw) > 0); e = A["each"][w["walk"]] = dict(cells=len(t), trusted=int(t.sum()), dead=w["dead"])
        if w["dead"]:
            continue
        d, h = WM.pairs40(w["T"], Q, t, m); D.append(d); g.append(h); at.append(np.full(len(h), i)); v = WY.gaps(w["T"], w["O"], m, m); assert d.shape[1] == len(v["n"]) and (h == v["w"]).all(), "the pairs are not K2's own"; G.append(v); r = WM.not_given(w["P"], w["X"]); e["K2"], e["K3"] = k2(d, h), k3(r); r = r.copy(); r[:, 6] += i * 1e9; R.append(r); q, _ = WY.shares(v); e["shared"] = {k: q[k] for k in ("F1", "F2", "lean")}
    D, g, at, R = np.concatenate(D or [np.zeros((2, 0))], 1), np.concatenate(g or [np.zeros(0, int)]), np.concatenate(at or [np.zeros(0, int)]), np.concatenate(R or [np.zeros((0, 9))]); many = int((n >= K["wall_cells"]).sum()); x = ratio(trusted, cells); A["K1"] = dict(share=x, cells=cells, trusted=trusted, walls=many, word=NONE if not cells else HOLDS if x >= B["K1"][0] and many >= B["K1"][1] else FAILS)
    say(f"K1, REACH: {trusted:,} of {cells:,} filled wall cells trusted, {to(100 * x, 100 * B['K1'][0], 1, '%')}, on {many} walls with {K['wall_cells']} or more (of {int(np.sum(seen > 0))} looked at). Must be 35% or more, on 8 walls. {A['K1']['word']}.")
    y = A["K2"] = k2(D, g); y["word"] = of(y["ratio"], B["K2"][0], y["pairs"] >= B["K2"][1] and y["walls"] >= B["K2"][2]); per = [(D[0][g == i], D[1][g == i]) for i in np.unique(g)]; z = [ratio(np.concatenate([per[i][1] for i in q]).mean(), np.concatenate([per[i][0] for i in q]).mean()) for q in np.random.default_rng(1).integers(0, len(per), (100, len(per)))] if per else []
    say(f"K2, THE WALKS ALONE: {y['pairs']} pairs of looks {B['apart']:.0f} s apart or more at one 12 ft of wall, each pair of one walk, on {y['walls']} walls: {r1(y['was'])} in apart as it is, {r1(y['now'])} by the net: {to(y['ratio'], B['K2'][0])} of it ({cuts(z, (5, 95), 2)} over 100 draws of the walls). Must be 0.85 or less, of 30 pairs on 6 walls. {y['word']}.")
    y = A["K3"] = k3(R); y["word"] = of(y["ratio"], B["K3"][0], y["marks"] >= B["K3"][1]); say(f"K3, THE MARKS A WINDOW WAS NOT GIVEN: {y['marks']:,} real marks at {y['spots']:,} spots, off at 50 / 80%: {r1(y['was'][0])} / {r1(y['was'][1])} in as it is, {r1(y['now'][0])} / {r1(y['now'][1])} by the net: {to(y['ratio'], B['K3'][0])} at 80. Must be 0.60 or less, of 1,000 marks. {y['word']}. (Both halves hang on the same cameras: this flatters.)")
    J = {k: np.concatenate([v[k] for v in G]) if G else np.zeros(0) for k in ("f", "n", "d", "s", "sd", "w")}; q, (n1, f1, _) = WY.shares(J, at); A["shared"] = q; q["flat"] = ratio(WY.far_(n1), WY.far_(f1)); q["own"] = [e["shared"]["lean"] for e in A["each"].values() if not e["dead"]]; f = lambda v: r1(v, 2)  # noqa: E731
    say(f"HOW MUCH OF K2 IS SHARED, by 6.119 (2)'s sums on the same pairs; asked only if K2 alone fails. F1, the filled depth's, {f(q['F1'])} ({q['pairs']} pairs, {q['walls']} walls); F2, the sure depth's, {f(q['F2'])} ({q['sure_pairs']} pairs, {q['sure_walls']} walls); the net's lean {f(q['lean'])} in a foot, the five in one sum, in which one walk's plus takes away another's minus; the walks' own {' / '.join(f(v) for v in q['own'])}. K2 with each walk's own lean taken out of both depths: {f(q['flat'])} (a trial view wants this too over 0.85: else it is their lean that fails K2).")
    for i, (k, e) in enumerate(A["each"].items()):
        o = [f"its own {nm} {f(v)}" for nm, v, bad in (("K3", e["K3"]["ratio"], e["K3"]["ratio"] > FIVE["own"][0] and e["K3"]["marks"] >= FIVE["own"][1]), ("K2", e["K2"]["ratio"], e["K2"]["ratio"] > FIVE["own"][2] and e["K2"]["pairs"] >= FIVE["own"][3] and e["K2"]["walls"] >= FIVE["own"][4])) if bad] if not e["dead"] else []; e["out"] = o
        say(f"  walk {k}: " + (f"twice VOID: its {e['cells']:,} cells count as today's depth" if e["dead"] else f"{r1(100 * ratio(e['trusted'], e['cells']))}% of {e['cells']:,} cells trusted; K2 {r1(e['K2']['was'])} -> {r1(e['K2']['now'])} in, {f(e['K2']['ratio'])} ({e['K2']['pairs']} pairs, {e['K2']['walls']} walls); K3 {f(e['K3']['ratio'])} ({e['K3']['marks']:,} marks); lean {f(e['shared']['lean'])}") + (f". NO NEW DEPTH OF IT IN A MAP: {', '.join(o)}" if o else "") + ".")
    return A


def by_the_twin(W, walls, twin, A, read="likely", jobs=1, say=say):
    """K4, K6 and K5, the twin opened only here"""
    B = BARS6; U = []; e0, e1, face, V, H, n0 = [], [], [], {}, {}, 0; ways = [v for v in WM.WAYS if all(w["X"]["M"][v] is not None for w in W)]; end = "_fixed" if read == "fixed" else ""; G_ = None
    for w in W:
        G, ok, C, n, mine, line, was = WM.on_the_twin(w["P"], w["O"], w["X"], walls, twin); Q = w["O"]["cells"]
        if not len(ok):
            continue
        h = WM.of_that_wall(Q["learnt"], n, len(C[0]), ok, was, line(G["learnt"])); a, b, c = np.abs(was[h]), np.abs(line(G["learnt"])[h]), G["face"][h]; e0.append(a); e1.append(b); face.append(c); n0 += G["base"]; G_ = G["walls"]; U.append(np.unique(G["face"][:G["base"]])); D = WM.drawings6(G, jobs); v = {k: np.array([d[0][k] for d in D], float) for k in D[0][0]}; x = {k: np.mean([d[1][k] for d in D], 0) for k in D[0][1]}
        for k in v:
            V[k], H[k] = V.get(k, 0) + v[k], H.get(k, 0) + x[k]
        A["each"][w["walk"]]["twin"] = dict(K4=ratio(pct(b, 80), pct(a, 80)), cells=len(a), haze=float(np.median([WM.part_(p, q) for p, q in zip(v["learnt" + end][:, 1], v["today"][:, 1])])), today=float(np.median(v["today"][:, 1])))
    if G_ is None:
        say("K4, K6, K5: no wall cell looks at a clean wall. NOT TOLD."); A.update({k: dict(word=NONE) for k in ("K4", "K6", "K5")}); return A
    e0, e1, face = np.concatenate(e0), np.concatenate(e1), np.concatenate(face); per = [(e0[face == i], e1[face == i]) for i in np.unique(face)]; x = ratio(pct(e1, 80), pct(e0, 80)); y = A["K4"] = dict(ratio=x, cells=len(e0), walls=len(per), was=[pct(e0, q) for q in (50, 80)], now=[pct(e1, q) for q in (50, 80)]); y["word"] = NONE if not (len(e0) >= B["K4"][1] and len(per) >= B["K4"][2]) else HOLDS if x <= B["K4"][0] and y["now"][0] <= y["was"][0] else FAILS
    say(f"K4, THE TWIN, the same trusted cells: {len(e0):,} on {len(per)} clean walls, off it at 50 / 80%: {cuts(e0, (50, 80))} in as they are, {cuts(e1, (50, 80))} by the net: {to(x, B['K4'][0])} at 80 ({cuts(WM.drawn(per), (5, 95), 2)} over 100 draws of the walls){', FARTHER AT 50' if y['now'][0] > y['was'][0] else ''}. Must be 0.90 or less, no farther at 50, of 2,000 cells on 8 walls. {y['word']}.")
    from tune_dots import haze_ratio
    share = lambda k, c=1: float(np.median([WM.part_(a, b) for a, b in zip(V[k][:, c], V["today"][:, c])])); a = dict(walls=np.arange(G_), haze=H["today"]); q = haze_ratio(a, dict(a, haze=H["learnt" + end]), times=100, seed=0); t = np.median(V["today"], 0); y = A["K6"] = dict(haze=share("learnt" + end), farther=share("learnt" + end, 2), dots=share("learnt" + end, 0), cover=share("learnt" + end, 3), low=q["low"], high=q["high"], under=int(round(100 * q["under"])) if np.isfinite(q["under"]) else 0, today=float(t[1]), read=read); k, far, sure = FIVE["K6"]; y["word"] = NONE if not t[1] else HOLDS if y["haze"] <= k and y["farther"] <= far and y["under"] >= sure else FAILS; y["was_met"] = bool(y["haze"] <= FIVE["was"])      # noqa: E731
    say(f"K6, THE HAZE COUNT, all {n0:,} wall cells that look at {len(np.unique(np.concatenate(U)))} clean walls, one a 3 in cube, walk by walk, {WM.COULD['draws']} drawings, {WM.OWN if not end else WM.HELD + ', as step 0 settled'}: {t[1]:,.0f} dots 6 to 36 in off today, {to(y['haze'], k)} of it by the net ({r1(y['low'], 2)} to {r1(y['high'], 2)}, under 1 in {y['under']} of 100 draws of the walls); 36 to 60 in off {to(y['farther'], far)} of {t[2]:,.0f}. Must be 0.87 or less, 1.05 or less, 95. {y['word']}. (6.118's 0.80, which stays the map's own bar, is {'' if y['was_met'] else 'NOT '}met.) All dots {r1(y['dots'], 2)}, feet of wall with a dot within 6 in {r1(y['cover'], 2)}.")
    f = {v: 1 - share(v + end) for v in ways}; r_ = {v: x for v, x in f.items() if v != "learnt"}; short = [WM.RIVALS[v] for v in WM.RIVALS if v not in ways]; best = max(r_, key=r_.get) if r_ else None; x = math.nan if best is None else math.inf if r_[best] <= 0 < f["learnt"] else f["learnt"] / r_[best] if r_[best] > 0 else 0.; A["K5"] = dict(times=min(x, 99.) if not math.isnan(x) else x, best=best, falls=f, word=NONE if short or not t[1] else HOLDS if f["learnt"] > 0 and x >= B["K5"] else FAILS)
    say(f"K5, THE RIVALS, each by its own reach under the same rule of trust: the haze falls by {r1(100 * f['learnt'])}% with the net; " + "; ".join(f"{WM.RIVALS[v]} {r1(100 * f[v])}%" for v in r_) + (f"; no file of: {', '.join(short)}" if short else "") + (f". The net's fall is {'over 99' if x > 99 else to(x, B['K5'], 1)} times that of the rival that does best on the five together" if best else "") + f". Must be 1.2 times. {A['K5']['word']}.")
    e = [f"e{100 * v:.0f}" for v in WM.COULD["errors"]]; A["planted"] = {k: share(k + end) for k in e if k in V}; say("TOLD, IN NO RULE. The net's own cells set on the clean wall with an error of 0 / 2 / 4 / 6 / 8% of their distance would leave " + " / ".join(r1(v, 2) for v in A["planted"].values()) + f" of today's haze; with {WM.HELD if not end else WM.OWN} the net leaves {r1(share('learnt' + ('' if end else '_fixed')), 2)}. WALK BY WALK, K4 and the haze left: " + "; ".join(f"{k} {r1(v['twin']['K4'], 2)}, {r1(v['twin']['haze'], 2)} of {v['twin']['today']:,.0f}" for k, v in A["each"].items() if "twin" in v) + "."); return A


def word(A):
    """6.119 (6)'s table -> the word, and what follows"""
    w = {k: A.get(k, {}).get("word", NONE) for k in KS}; bad = [k for k in KS if w[k] != HOLDS]; most, f1, f2, lean = FIVE["view"]; s = A.get("shared") or {}
    if not bad:
        return MAPS, "all six hold: (7)"
    if bad == ["K2"] and w["K2"] == FAILS and A["K2"]["ratio"] <= most and s["F1"] >= f1 and s["F2"] >= f2 and abs(s["lean"]) <= lean and s["flat"] > BARS6["K2"][0]:
        return VIEW, f"K2 alone fails, and not by the walks' own leans on distance ({' / '.join(r1(v, 2) for v in s['own'])} in a foot; without them K2 is {r1(s['flat'], 2)}); of what is left between the looks most is in the phone's depth too. The maps are made for the owner's eyes only, marked as having failed this check twice; nothing of it goes live by this section, and K2 is not read again on these six walks"
    if bad == ["K5"] and w["K5"] == FAILS:
        return UNNEEDED, f"K5 alone fails. Its row in docs/SMALL-GAINS.md; {WM.RIVALS[A['K5']['best']]} may get a section of its own"
    if bad == ["K6"] and w["K6"] == FAILS and A["K6"]["haze"] <= FIVE["row"]:
        return ROW, "K6 alone fails, at 0.95 or less: a row in docs/SMALL-GAINS.md for the next joint map"
    return CLOSED, ", ".join(f"{k} {'is not told' if w[k] == NONE else 'fails'}" for k in bad) + ": for good on these six walks, with its row in docs/SMALL-GAINS.md"


def judge(W, walls, twin, read="likely", jobs=1, clock=lambda: "", say=say):
    """The five, ready -> every answer, and the word. Nothing is read of them if a walk that was in order is not so here, or if two are twice VOID"""
    dead = [w["walk"] for w in W if w["dead"]]; bad = [w for w in W if w["void"]]
    if len(dead) > 1:
        say(f"THE WORD (docs/TWIN-TUNING.md 6.119 (6)): {END}: {len(dead)} of the five are twice VOID. Nothing is judged or made."); return dict(word=END, dead=dead)
    if bad:
        raise SystemExit("NOTHING IS JUDGED, no bar was read: in order after its net and not so here, " + "; ".join(f"walk {w['walk']} ({'; '.join(w['void'])})" for w in bad))
    say(f"{clock()} THE SIX BARS ON THE FIVE TOGETHER, K1, K2 and K3 before the twin is opened. No walk is judged by itself."); A = by_the_walks(W, say); say(f"{clock()} ALL OF THIS WAS SAID BEFORE THE TWIN WAS OPENED. It is a cousin of this net: K4 and K6 are no proof without K2 and K3."); by_the_twin(W, walls, twin, A, read, jobs, say); A["dead"] = dead; A["word"], why = word(A); out = [k for k, e in A["each"].items() if e["dead"] or e.get("out")]; A["out"] = out
    say("THE WORD (docs/TWIN-TUNING.md 6.119 (6)): " + ", ".join(f"{k} {A[k]['word']}" for k in KS) + f" -> {A['word']}: {why}." + (f" No new depth in a map of: {', '.join(out) or 'none of them, all may have it'}." if A["word"] in (MAPS, VIEW) else "")); return A


# ---------------------------------------------------------------- real walks

def id_of(raw):
    w = os.path.basename(os.path.normpath(raw)).replace("raw-", "")
    if w not in WM.OLDER:
        say("a walk that is none of the five of docs/TWIN-TUNING.md 6.119 (6): REFUSED"); raise SystemExit(1)
    return w


def read(made, walks, learnt, jobs, t0, clock):
    """The walls of all the walks named, one list; then each walk, one at a time -> (the walls, the walks ready)"""
    import eaves as EV
    import edges as ED
    ids = [id_of(w[0]) for w in walks]; assert len(set(ids)) == len(ids), "a walk named twice"; EV.STANDS.update(ids); got = ED.held(made, [w[:2] for w in walks], dict(EV.KNOBS, jobs=jobs), lambda s: say("   " + s), t0)
    if got is None:
        raise SystemExit("no wall is held: nothing to ask")
    _, up, F, _ = got; walls = WM.built(F); say(f"{clock()} {len(walls)} walls named a building, {sum(len(w['x']) for w in walls)} ft of them, one list for {len(ids)} walk{'s' * (len(ids) > 1)}."); out = []
    for w, (raw, photos, grids), f in zip(ids, walks, learnt):
        L = []; S, P, s = WM.load(raw, photos, grids, up.get(raw) or 0.); W = S.pop("W"); WM._G["S"] = S; by, count = WM.crossed(S, jobs, clock, L.append); X = silent(P, S) if f == "-" else WM.with_learnt(f, W, S, P, by); WM.marked(P, by); S["what"] = None; r = ready(P, by, S, walls, count, X, w, jobs, L.append); say(f"{clock()} walk {w}: {s}."); [say("  " + v) for v in L] if len(ids) == 1 else say("  twice VOID: as today's depth." if r["dead"] else f"  {'IN ORDER' if not r['void'] else 'NOT IN ORDER'}, {r['said']['laid']} photos laid, {X['files']['learnt']} with the net's depth, windows not written {X['gone']} of {len(X['W'])}."); out.append(r)
    return walls, out


def order(out, made, walk, learnt, jobs=0):
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; jobs = jobs or os.cpu_count() or 1; say("IS IT IN ORDER: one of the five walks after its net (docs/TWIN-TUNING.md 6.119 (6)). No bar is read, no twin is opened, and how good the depth is is not said.")  # noqa: E731
    _, (w,) = read(made, [walk], [learnt], jobs, t0, clock); A = dict(w["said"], void=w["void"], word="VOID" if w["void"] else "IN ORDER"); json.dump(WM.plain(A), open(out, "w"), sort_keys=True)
    say(f"THE WALK {w['walk']} IS {A['word']}" + (f": {'; '.join(w['void'])}" if w["void"] else "") + "."); return A


def whole(out, made, walks, learnt, twin, jobs=0, read_="likely"):
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; jobs = jobs or os.cpu_count() or 1; say("THE FIVE OLDER WALKS, TOGETHER AND ONCE (docs/TWIN-TUNING.md 6.119 (6)). The net ran before this; the lidar drops and moves nothing; no map reads it.")  # noqa: E731
    if sorted(id_of(w[0]) for w in walks) != sorted(WM.OLDER) or len(learnt) != 5:
        say("the five are judged together or not at all: REFUSED"); raise SystemExit(1)
    walls, W = read(made, walks, learnt, jobs, t0, clock); A = judge(W, walls, twin, read_, jobs, clock, say); json.dump(WM.plain(dict(v=1, five=FIVE, bars={k: BARS6[k] for k in ("K1", "K2", "K3", "K4", "K5")}, **A)), open(out, "w"), sort_keys=True); say(f"{clock()} done."); return A


def plan(folder, words, again):
    """What the kept five-ran-<walk>.json files say is left to do -> (walk, net: to be run, order: its net ran and was not looked at, pass: in order, void: once, again=yes runs it once more, dead: twice; the run its depth is kept under; second)"""
    out = []
    for w in WM.OLDER:
        f = os.path.join(folder, f"five-ran-{w}.json"); J = json.load(open(f)) if os.path.exists(f) else None
        if J and J["asked"] != words:
            say(f"walk {w} was asked with other words (made=, graph=, clean=, tie=, step0=, or another pack): REFUSED"); raise SystemExit(1)
        o = J and J.get("word"); do = "net" if not J else "order" if not o else "pass" if o == "IN ORDER" else "dead" if J["second"] else "net" if again else "void"; out.append((w, do, J["run"] if J else "-", "yes" if J and (J["second"] or do == "net") else "-"))
    return out


# ---------------------------------------------------------------- made-up walks

def five_yards(d):
    """Five made-up walks past the same nine walls, as the judge has them before any net: by walk P, S, by and, for the place out of true, how far each look is set down off"""
    import wall_marks_yard as YD
    out = []
    for i in range(5):
        P, W, tw = YD.numbers(d, seed=300 + i, walls=9, spells=2, photos=4, marks=110, far=(8, 16), photo=.05, field=.12); r = np.random.default_rng(900 + i)
        for p in P:
            z = np.nan_to_num(YD.true_of(p)); k = (r.random((WM.NY, WM.NX)) < .3) & (z > 0); p["raw"], p["hole"] = np.where(k, z * np.exp(r.normal(0, .005)), 0).astype(np.float32), ~k
        S, by = YD.walk_of(P); out.append((P, S, by))
    return out, W, tw


def lot(p, sd, seed=0):
    """One number a look (4 photos)"""
    return np.random.default_rng([seed, int(p["t"] * 10) // 50, p["row"] // 4]).normal(0, sd)


def cases():
    import wall_marks_yard as YD
    by = YD.off_by; slant = lambda s: lambda p, r: by(.02)(p, r) * (1 + s * .15 * (np.nan_to_num(YD.true_of(p), nan=12.) - 12) / 12); look = lambda e, s=.02: lambda p, r: by(s)(p, r) * math.exp(lot(p, e, 7)); good = dict(net=by(.02)); H, F, N = HOLDS, FAILS, NONE  # noqa: E731
    return (  # what is planted in the five; in a walk alone; the words; the line of the table
        ("the net 2% off", good, {}, dict(zip(KS, [H] * 6)), MAPS),
        ("the same, each look set down 12 in out of true, which the filled depth has too", dict(good, place=12.), {}, dict(K1=H, K2=F, K3=H, K4=H, K6=H, K5=H), VIEW),
        ("each look 6 in out, and the net leaning 15% at twice 12 ft, one way in one walk and the other in the next", dict(net=slant(1), place=6.), {j: dict(net=slant(-1), place=6.) for j in (1, 3)}, dict(K1=H, K2=F), CLOSED),
        ("each look's scale 9% out by the net alone", dict(net=look(.09)), {}, dict(K1=H, K2=F), CLOSED),
        ("a sheet as good as the net", dict(good, rivals=dict(YD.poor, sheet=by(.02))), {}, dict(K1=H, K2=H, K3=H, K4=H, K6=H, K5=F), UNNEEDED),
        ("the net 5.2% off, cell by cell", dict(net=by(.052)), {}, dict(K1=H, K2=H, K3=H, K4=H, K6=F, K5=H), ROW),
        ("the net 8% off", dict(net=by(.08)), {}, dict(K6=F), CLOSED),
        ("nothing trusted", dict(good, trust=0), {}, dict(K1=F, K2=N, K3=N, K4=N, K6=F), CLOSED),
        ("a rival not written", dict(good, rivals={k: v for k, v in YD.poor.items() if k != "one"}), {}, dict(K6=H, K5=N), CLOSED),
        ("one walk twice VOID", good, {1: "dead"}, dict(zip(KS, [H] * 6)), MAPS),
        ("one walk's net poor", good, {2: dict(net=look(.1))}, dict(zip(KS, [H] * 6)), MAPS),
        ("one walk not in order here", good, {3: dict(good, swap=True)}, {}, "nothing"),
        ("two walks twice VOID", good, {0: "dead", 4: "dead"}, {}, END))


def one_case(i):
    import shutil
    import tempfile

    import wall_marks_yard as YD
    nm, all_, own, want, end = cases()[i]; yards, walls, tw = _Y["yards"]; W = []; L = []; was = dict(WM.BARS), dict(WM.COULD); WM.BARS.update(photos=50, raw=(3., 5)); WM.COULD.update(draws=2, errors=(0., .02)); d = tempfile.mkdtemp(prefix="five-")
    try:
        for j, (P, S, by) in enumerate(yards):
            k = own.get(j, all_); P = [dict(p) for p in P]; by = {r: dict(m) for r, m in by.items()}
            if k != "dead":
                k = dict(k); place, swap = k.pop("place", 0), k.pop("swap", False); rivals = k.pop("rivals", YD.poor); f = YD.write_learnt(os.path.join(d, f"net{j}"), P, by, S, rivals=rivals, seed=5 + j, knobs=dict(close=True), **k); [shutil.copy(os.path.join(f, n), os.path.join(f, n.replace("mdepth", "mnear"))) for n in os.listdir(f) if n.endswith(".mdepth")]; swap and [m.update(half=~m["half"]) for m in by.values()]
                for p in P:
                    p["Cm"] = p["C"] + np.array([0, lot(p, place / 12, 40 + j), 0])
            X = silent(P, S) if k == "dead" else WM.read_learnt(f, [f"key-{r:04d}" for r in range(len(P))], S, P); n = sum(len(m["far"]) for m in by.values()); W.append(ready(P, by, S, walls, dict(three=n, told=n, null=9, null_astray=9, untouched=n, two_on=4.), X, WM.OLDER[j], 1, lambda *_: None)); shutil.rmtree(os.path.join(d, f"net{j}"), ignore_errors=True)
        try:
            A = judge(W, walls, tw, jobs=1, say=L.append)
        except SystemExit as e:
            A = dict(word="nothing", why=str(e))
        if i == 0 and "each" in A:      # one walk alone through this judge and through 6.118's own: the same figures; and the five are the sum of their walks
            B = by_the_walks(W[:1], lambda *_: None); by_the_twin(W[:1], walls, tw, B, say=lambda *_: None); Z = WM.by_twin6(W[0]["P"], W[0]["O"], W[0]["X"], walls, tw, {}, say=lambda *_: None); D, g = WM.pairs40(W[0]["T"], W[0]["O"]["cells"], W[0]["O"]["cells"]["learnt"] > 0, W[0]["O"]["cells"]["learnt"]); e = A["each"]
            assert all(abs(B["K4"][k] - Z["K4"][k]) < 1e-9 for k in ("ratio", "cells", "walls")) and all(abs(B["K6"][k] - Z["K6"][k]) < 1e-9 for k in ("haze", "farther", "low", "high", "under")) and abs(B["K5"]["times"] - Z["K5"]["times"]) < 1e-9 and B["K6"]["today"] == Z["today"]["haze"] and B["planted"]["e2"] == Z["planted"]["e2"] and abs(B["K2"]["ratio"] - D[1].mean() / D[0].mean()) < 1e-9, (B["K4"], Z["K4"], B["K6"], Z["K6"])
            assert sum(v["trusted"] for v in e.values()) == A["K1"]["trusted"] and sum(v["K2"]["pairs"] for v in e.values()) == A["K2"]["pairs"] and sum(v["K3"]["marks"] for v in e.values()) == A["K3"]["marks"] and A["K2"]["walls"] == A["K1"]["walls"] == 9 and abs(sum(v["K2"]["pairs"] * v["K2"]["now"] for v in e.values()) / A["K2"]["pairs"] - A["K2"]["now"]) < 1e-6 and abs(sum(v["twin"]["today"] for v in e.values()) / A["K6"]["today"] - 1) < .03, e; near = dict(W[0]["X"], M=dict(W[0]["X"]["M"], near=W[0]["X"]["M"]["near"] * (np.arange(WM.NX) % 2))); assert near_alone(near) and not near_alone(W[0]["X"]) and near_alone(dict(near, M=W[0]["X"]["M"], J={})), "depth borne out by far photos is not seen"
    finally:
        [(b.clear(), b.update(w)) for b, w in zip((WM.BARS, WM.COULD), was)]; shutil.rmtree(d, ignore_errors=True)
    return nm, [(q, w, A.get(q, {}).get("word")) for q, w in want.items() if A.get(q, {}).get("word") != w] + ([(end, A["word"])] if end and A["word"] != end else []), L, A


_Y = {}


def table():
    """Every line of (6)'s table, and what five=net has left to do"""
    import tempfile
    H, F, N = HOLDS, FAILS, NONE; K = lambda *w, r=.9, h=.9, F1=.7, F2=.5, lean=.5, flat=.86: {k: dict(word=v, best="sheet", ratio=r, haze=h) for k, v in zip(KS, w)} | dict(shared=dict(F1=F1, F2=F2, lean=lean, flat=flat, own=[lean])); k2_ = (H, F, H, H, H, H); k6 = (H, H, H, H, F, H)  # noqa: E731
    assert [word(a)[0] for a in (K(*[H] * 6), K(*k2_), K(*k2_, r=1.0), K(*k2_, r=1.01), K(*k2_, F1=.59), K(*k2_, F2=.39), K(*k2_, F2=math.nan), K(*k2_, F1=math.nan), K(*k2_, lean=-.76), K(*k2_, flat=.85), K(*k2_, flat=math.nan), K(H, N, H, H, H, H), K(H, F, H, H, H, F), K(H, F, H, H, F, H), K(H, H, H, H, H, F), K(H, H, H, H, H, N), K(*k6), K(*k6, h=.95), K(*k6, h=.951), K(H, H, H, H, F, F), K(F, H, H, H, H, H), K(H, H, F, H, H, H), K(H, H, H, F, H, H), K(H, H, H, H, N, N))] == [MAPS, VIEW, VIEW, *[CLOSED] * 11, UNNEEDED, CLOSED, ROW, ROW, *[CLOSED] * 6]
    with tempfile.TemporaryDirectory() as d:
        put = lambda i, **k: json.dump(dict(dict(run="a", second="", asked="x y", judge="0", word=None), **k), open(os.path.join(d, f"five-ran-{WM.OLDER[i]}.json"), "w")); put(0, word="IN ORDER"); put(1); put(2, word="VOID"); put(3, word="VOID", second="yes", run="b"); got = plan(d, "x y", False); assert [g[1:] for g in got] == [("pass", "a", "-"), ("order", "a", "-"), ("void", "a", "-"), ("dead", "b", "yes"), ("net", "-", "-")]; assert plan(d, "x y", True)[2][1:] == ("net", "a", "yes") and plan(d, "x y", True)[3][1] == "dead"; put(4, asked="x z")      # noqa: E731
        try:
            plan(d, "x y", False); raise RuntimeError("a walk asked with other words is gone on with")
        except SystemExit:
            pass


def on_files(say, jobs):
    """One made-up walk on disk under the five names: learnt_depth.py run --five, then `order` and `judge` as the bench calls them"""
    import re
    import shutil
    import subprocess
    import tempfile

    import wall_marks_yard as YD
    d = tempfile.mkdtemp(prefix="five-"); me = os.path.abspath(__file__); here = os.path.dirname(me); FT = WM.FT
    try:
        with mp.get_context("fork").Pool(jobs) as X:
            G = X.map(YD.taken, [("windows", Z, yaw, 1, 1., 2.2, t, 24) for Z, yaw, t in ((14, 0, 0.), (8.5, 0, 70.))], chunksize=1)
        laid = (0.7, 12., -7., .96, 1.5 / FT); raw, made, tw = YD.on_files(d, [g[0] for g in G], laid); ph = [p for g in G for p in g[0]]; true = os.path.join(d, "true"); os.makedirs(true); r = np.random.default_rng(3); [np.r_[np.array([WM.NX, WM.NY], "<u2"), np.clip(p["true"] / FT / laid[3] * 1000 * (1 + .02 * r.normal(0, 1, (WM.NY, WM.NX))), 0, 65000).astype("<u2").ravel()].astype("<u2").tofile(os.path.join(true, f"key-{i:04d}.mtrue")) for i, p in enumerate(ph)]
        R = [os.path.join(d, f"raw-{w}") for w in WM.OLDER]; [os.symlink(raw, q) for q in R]; f, out = os.path.join(d, "net"), os.path.join(d, "out.json"); py = lambda *a: subprocess.run([sys.executable, "-I", *a], capture_output=True, text=True); q = py(os.path.join(here, "learnt_depth.py"), "run", f, "--walk", R[0], raw, raw, "--dry", true, "--jobs", str(jobs), "--five"); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:])  # noqa: E731
        J = json.load(open(os.path.join(f, "learnt.json"))); json.dump(dict(J, dry=None, sum=WM.LEARNT["sum"], commit=WM.LEARNT["code"]), open(os.path.join(f, "learnt.json"), "w")); q = py(me, "order", out, made, "--walk", R[0], raw, raw, "--learnt", f, "--jobs", str(jobs)); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:]); A = json.load(open(out)); L = q.stdout.splitlines(); [say("    " + v) for v in L]; clean = lambda L: all(len(v) < 890 for v in L) and not re.search(r"raw-|key-|/tmp|\d\.\d{4}", "\n".join(L)); assert A["word"] == "VOID" and A["void"] == ["too few photos with sound grids"] and clean(L) and not re.search(r"\bK[1-6]\b|trusted|THE TWIN", q.stdout), (A["word"], A["void"], L)  # noqa: E731
        was = dict(WM.BARS), dict(WM.COULD); WM.BARS.update(photos=10); WM.COULD.update(draws=2); L = []; keep = globals()["say"]; globals()["say"] = L.append
        try:
            assert order(out, made, (R[0], raw, raw), f, jobs)["word"] == "IN ORDER"; L.clear(); A = whole(out, made, [(q, raw, raw) for q in R], [f, f, "-", f, f], tw, jobs)
        finally:
            globals()["say"] = keep; [(b.clear(), b.update(w)) for b, w in zip((WM.BARS, WM.COULD), was)]
        [say("    " + v) for v in L]; at = [next(i for i, v in enumerate(L) if w in v) for w in ("K1, ", "K2, ", "K3, ", "BEFORE THE TWIN WAS OPENED", "K4, ", "K6, ", "K5, ", "THE WORD")]; assert at == sorted(at) and clean(L) and A["word"] == CLOSED and A["K4"]["ratio"] < .5 and A["K1"]["cells"] == 5 * A["each"][WM.OLDER[2]]["cells"] and abs(A["K1"]["share"] - .8 * ratio(A["each"][WM.OLDER[0]]["trusted"], A["each"][WM.OLDER[0]]["cells"])) < 1e-9 and A["K1"]["walls"] == 1 and A["K2"]["pairs"] == 4 * A["each"][WM.OLDER[0]]["K2"]["pairs"], (at, A["word"], A["K1"], A["each"])
        os.symlink(raw, os.path.join(d, f"raw-{WM.COULD['kept']}")); os.remove(out); q = py(me, "order", out, made, "--walk", os.path.join(d, f"raw-{WM.COULD['kept']}"), raw, raw, "--learnt", f); assert q.returncode and "REFUSED" in q.stdout and not os.path.exists(out), "the walk kept unread is read"; q = py(me, "judge", out, made, "--walk", R[0], raw, raw, "--learnt", f, "--twin", *tw); assert q.returncode and "REFUSED" in q.stdout and not os.path.exists(out), "one of the five is judged by itself"
    finally:
        shutil.rmtree(d, ignore_errors=True)


def selftest(say=print, jobs=None):
    import re
    import tempfile
    t0 = time.time(); jobs = jobs or min(4, os.cpu_count() or 1); table(); WM.kernels()
    with tempfile.TemporaryDirectory() as d:
        _Y["yards"] = five_yards(d)
        with mp.get_context("fork").Pool(jobs) as X:
            for nm, wrong, L, A in X.imap(one_case, range(len(cases()))):
                v = lambda q, e: r1(A.get(q, {}).get(e, math.nan), 2); s = A.get("shared") or {}; say(f"  {nm}: K1 {v('K1', 'share')}, K2 {v('K2', 'ratio')} (F1 {r1(s.get('F1', math.nan), 2)}, F2 {r1(s.get('F2', math.nan), 2)}, lean {r1(s.get('lean', math.nan), 2)}, without the walks' own {r1(s.get('flat', math.nan), 2)}), K3 {v('K3', 'ratio')}, K4 {v('K4', 'ratio')}, K6 {v('K6', 'haze')}, K5 {v('K5', 'times')} -> {A['word']}" + (f"; out of a map: {', '.join(A['out'])}" if A.get("out") else ""))  # noqa: E731
                assert not wrong, (nm, wrong, L); assert all(len(q) < 890 for q in L) and not re.search(r"\d\.\d{4}|nan|inf\b", " ".join(L)), [q for q in L if len(q) >= 890 or re.search(r"\d\.\d{4}|nan|inf\b", q)]
                if nm == "the net 2% off":
                    [say("    " + q) for q in L]; assert A["out"] == [], A["out"]
                if nm == "one walk twice VOID":
                    assert A["out"] == A["dead"] == [WM.OLDER[1]] and A["each"][WM.OLDER[1]]["trusted"] == 0 and "K2" not in A["each"][WM.OLDER[1]] and A["each"][WM.OLDER[1]]["twin"]["haze"] == 1, A["each"]
                if nm == "one walk's net poor":
                    assert A["out"] == [WM.OLDER[2]], A["each"]
                if nm in ("one walk not in order here", "two walks twice VOID"):
                    assert not any(q.startswith("K") for q in L), L
    say(f"[{time.time() - t0:3.0f} s] One walk on files, under the five names:"); on_files(say, jobs); say(f"wall_five selftest OK ({time.time() - t0:.0f} s)")


def main(a):
    import argparse

    import eave_show
    if a[:1] == ["--selftest"]:
        return selftest()
    if a[:1] == ["plan"]:
        return print("\n".join(" ".join(v) for v in plan(a[1], a[2], a[3] == "yes")))
    p = argparse.ArgumentParser(prog="wall_five.py", description="see the head of this file"); b = p.add_subparsers(dest="do", required=True)
    for k in ("order", "judge"):
        r = b.add_parser(k); r.add_argument("out"); r.add_argument("made"); r.add_argument("--walk", nargs=3, action="append", required=True); r.add_argument("--learnt", action="append", required=True); r.add_argument("--jobs", type=int, default=0)
        if k == "judge":
            r.add_argument("--twin", nargs=2, required=True); r.add_argument("--read", default="likely", choices=("likely", "fixed"))
    o = p.parse_args(a); return eave_show.quietly(lambda: order(o.out, o.made, o.walk[0], o.learnt[0], o.jobs) if o.do == "order" else whole(o.out, o.made, o.walk, o.learnt, o.twin, o.jobs, o.read), say)      # (a failure says its class and its lines)


if __name__ == "__main__":
    main(sys.argv[1:])
