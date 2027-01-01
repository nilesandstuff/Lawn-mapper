"""
WHY DID THE WALK'S TWO LOOKS AT ONE PIECE OF WALL STAND SO FAR APART BY THE TAUGHT NET TOO: FOR WHERE THE PHOTOS STAND, OR FOR THE NET'S DEPTH? A PRINT (core session, 2027-01-01; docs/TWIN-TUNING.md 6.119 (2), (4); bench task `edges`, the words marks=yes why=lt1). No map reads it.

    python -I scan/tools/wall_why.py run <out.json> <made map's folder> --walk <raw walk dir> <photos dir> <grids dir> --learnt <folder of learnt_depth.py> [--second] [--jobs n]
    python -I scan/tools/wall_why.py --selftest      the sums by hand, every line of the table, then the 120 planted yards of (4): it must do them or nothing is read

WHAT IT DOES. The pairs of looks are K2's own (wall_marks.middles, paired). Of each pair it takes the SIGNED gap, by the net, by the phone's filled depth on the same cells and by its sure depth in the same looks. What leans with
distance is taken out of each; then: of every inch the net puts between two looks, how much does the other depth put there too? The place out of true is in both, the net's own error is not. It opens no twin, runs no net, judges no K again.
The walk is the newest alone. The lidar drops and moves nothing. No number of ASK moves after the run. The log holds counts, shares and inches alone.
"""
import json
import math
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_marks as WM  # noqa: E402  (it says one thread a process before numpy is read)

import numpy as np  # noqa: E402

ASK = dict(                                         # docs/TWIN-TUNING.md 6.119 (2); none of it moves after the run
    told=(30, 6), rest=20,                          # F1, F2: pairs, on so many walls; THE REST: pairs
    gate=(.85, 1.1, .45),                           # THE GATE: near-borne K2 at most this much of K2; and R over, or FR under
    net=(.45, .40), shared=(.60, .40, .75, 1.1, .45),      # THE NET: F1 and F2 under. MOSTLY SHARED: F1, F2 at least; the net's lean, in a foot; R at most, FR at least
    like=3., draws=100, deal=(100, .15),            # ft: looks from like distances (told only); draws of the walls; VOID: deals, and F2 over this in the middle of them
    again=dict(was="14.2", now="12.6", pairs=177, sure="11.7", sure_pairs=194, sure_walls=16, near="7.8", near_pairs=141))      # what lt1 printed; VOID if it does not come out again
GATE, NET, SHARED, NONE = "THE GATE", "THE NET", "MOSTLY SHARED", WM.NONE
MEANS = {GATE: "rule 3 let bad depth in: where no near photo bears a cell out the net stands farther apart than the phone's, or alone. K2 was right, and the fault is the net's side", NET: "its depth is at fault all over (or the scale its marks take from the path)",
         SHARED: "most of what stands between the looks is in the phone's depth too. K2 failed all the same by what the net adds", NONE: "the cause is not told"}
say, r1, cuts = WM.say, WM.r1, WM.cuts


# ---------------------------------------------------------------- the pairs, signed

def gaps(T, O, m, near):
    """m: the net's ft on each filled cell (0: not trusted); near: the same where photos within 20 s bear it out by themselves -> K2's pairs: dict(f, n: the filled depth's and the net's gap, in; d: how much farther off the one look was, ft, by the net; s, sd: the sure cells' own (nan: no 30 of them in
    both looks); g: the told marks'; w: the wall; both: 30 near-borne cells in both looks; a, b: which looks), and the sure looks (key, in, ft)"""
    K = dict(WM.KNOBS, apart=WM.LEARNT["apart"]); Q, C, W = O["cells"], O["raw"], O["own"]; k = m > 0; c0 = np.ones(len(C["photo"]), bool)
    look = lambda q, k, off: WM.middles(T, q["wall"][k], q["x"][k], q["side"][k], T["t"][q["photo"][k]], [v[k] for v in off], K)  # noqa: E731      (12: middles gives inches)
    u, c, tm, M = look(Q, k, [Q["a"] - Q["b"] * Q["z"], Q["a"] - Q["b"] * m, m / 12]); a, b = WM.paired(u, c, tm, K["cells"], K); v, e, _, S = look(C, c0, [C["a"] - C["b"] * C["z"], C["z"] / 12])

    def at(keys, n, least, *M):      # the same looks in another heap of cells, nan where it has not enough
        i = np.minimum(np.searchsorted(keys, u), max(len(keys) - 1, 0)); ok = (keys[i] == u) & (n[i] >= least) if len(keys) else np.zeros(len(u), bool); return ok, *(np.where(ok, x[i], np.nan) if len(keys) else np.full(len(u), np.nan) for x in M)
    own = dict(wall=W[:, 1].astype(int), x=W[:, 2], side=W[:, 3], photo=W[:, 0].astype(int)); h, n, _, N = look(own, np.ones(len(W), bool), [W[:, 4] - W[:, 5] * W[:, 7]]); _, s, sd = at(v, e, K["cells"], *S); _, g = at(h, n, K["own"], *N); o = look(Q, near > 0, []); z, = at(o[0], o[1], K["cells"]); d = lambda x: (x[a] - x[b]).astype(float)  # noqa: E731
    i = e >= K["cells"]; return dict(f=d(M[0]), n=d(M[1]), d=d(M[2]), s=d(s), sd=d(sd), g=d(g), w=u[a] // 128000000, both=z[a] & z[b], a=a, b=b, u=u, sure=(v[i], S[0][i], S[1][i]))


def follow(x, y):
    """Of every inch x puts there, how much y puts there too, the same way"""
    t = np.abs(x).sum(); return float((np.sign(x) * y).sum() / t) if t > 0 else math.nan


def level(g, d, by=None):
    """Gaps with their own lean on distance taken out, each walk's by itself -> those, and the lean of all of them (in a foot)"""
    by = np.zeros(len(g), int) if by is None else by; out = np.array(g, float)
    for i in np.unique(by):
        k = by == i; q = follow(d[k], g[k]); out[k] -= (q if np.isfinite(q) else 0.) * d[k]
    return out, follow(d, g)


far_ = lambda v: float(np.abs(v).mean()) if len(v) else math.nan  # noqa: E731


def shares(G, by=None):
    """What the three depths share between the looks -> F1, F2, the leans, and the gaps levelled"""
    k = np.isfinite(G["s"]); nw = lambda q: len(np.unique(G["w"][q])); n1, lean = level(G["n"], G["d"], by); f1, lf = level(G["f"], G["d"], by); s1 = np.full(len(k), np.nan); s1[k], ls = level(G["s"][k], G["sd"][k], None if by is None else by[k]); enough = lambda q: q.sum() >= ASK["told"][0] and nw(q) >= ASK["told"][1]; al = np.ones(len(k), bool)  # noqa: E731
    return dict(F1=follow(n1, f1) if enough(al) else math.nan, F2=follow(n1[k], s1[k]) if enough(k) else math.nan, pairs=len(k), walls=nw(al), sure_pairs=int(k.sum()), sure_walls=nw(k), lean=lean, leans=[lf, ls]), (n1, f1, s1)


def asked(T, O, m, near, seed=1):
    """6.119 (2) of one walk -> every figure of it, those of the table and those told beside"""
    Q = O["cells"]; G = gaps(T, O, m, near); A, (n1, f1, s1) = shares(G); D, g = WM.pairs40(T, Q, m > 0, m); E, _ = WM.pairs40(T, Q, near > 0, near); C = O["raw"]; R, h = WM.pairs40(T, C, np.isin(C["wall"], np.unique(g))); mean = lambda D: [float(v) for v in D.mean(1)] if D.shape[1] else [math.nan] * len(D)  # noqa: E731
    A["was"], A["now"] = mean(D); a, b = mean(E); A["near"] = [a, b, E.shape[1]]; A["sure"] = [mean(R)[0], R.shape[1], len(np.unique(h))]; A["K2"], A["K2_near"] = WM.ratio(A["now"], A["was"]), WM.ratio(b, a)
    assert D.shape[1] == len(G["n"]) and (not len(g) or (np.abs(D[0] - np.abs(G["f"])).max() < 1e-3 and np.abs(D[1] - np.abs(G["n"])).max() < 1e-3 and (g == G["w"]).all())), "the pairs are not K2's own"
    k = np.isfinite(G["s"]); part = lambda q: dict(pairs=int(q.sum()), R=WM.ratio(far_(G["n"][q]), far_(G["f"][q])), F1=follow(n1[q], f1[q]), F2=follow(n1[q & k], s1[q & k]), sure_pairs=int((q & k).sum()), inches=[far_(G["f"][q]), far_(G["n"][q])], of=WM.ratio(np.abs(G["n"][q]).sum(), np.abs(G["n"]).sum())); A["rest"], A["by_near"] = part(~G["both"]), part(G["both"])  # noqa: E731
    # the sure looks dealt by lot among the looks of the same piece of wall: what F2 says of nothing
    v, x, z = G["sure"]; r = np.random.default_rng(seed); p = v // 1000000; u = G["u"]; i = np.searchsorted(v, u); i[i >= len(v)] = 0; F = []
    for _ in range(ASK["deal"][0] if k.any() else 0):
        o = np.lexsort((r.random(len(v)), p)); s, e = ((q[o][i])[G["a"]] - (q[o][i])[G["b"]] for q in (x, z)); F.append(follow(n1[k], level(s[k], e[k])[0]))
    A["deal"] = WM.pct(F, 50); A["reach"] = int(np.sum(np.array(F) >= A["F2"])) if np.isfinite(A["F2"]) else None      # (the middle of the deals is nought whatever the looks hold, 6.119 (12): told. How many of them reach what was found says more)
    # told, in no rule
    w, j = np.unique(G["w"], return_inverse=True); c = np.random.default_rng(seed).multinomial(len(w), np.full(len(w), 1 / len(w)), ASK["draws"]) if len(w) else np.zeros((0, 0)); add = lambda v, q: np.bincount(j[q], v[q], minlength=len(w)); al = np.ones(len(k), bool)  # noqa: E731
    with np.errstate(all="ignore"):
        A["F1_draws"], A["F2_draws"] = ([WM.pct(t[np.isfinite(t)], q) for q in (5, 95)] if np.isfinite(t).any() else [] for t in (c @ add(np.sign(n1) * y, q) / (c @ add(np.abs(n1), q)) for y, q in ((f1, al), (np.nan_to_num(s1), k))))
    q = np.isfinite(G["g"]); A["marks"] = [int(q.sum()), *(far_(G[v][q]) for v in ("g", "n", "f"))]; q = np.abs(G["d"]) <= ASK["like"]; A["like"] = [[int(t.sum()), WM.ratio(far_(G["n"][t]), far_(G["f"][t]))] for t in (q, ~q)]; A["bare"] = math.sqrt(max(A["F1"], 0)) * WM.ratio(far_(n1), A["was"]) if np.isfinite(A["F1"]) else math.nan; return A


def word(A):
    """6.119 (2)'s table, read in its order"""
    B = ASK; F1, F2, R = A["F1"], A["F2"], A["rest"]; rest = R["pairs"] >= B["rest"]; a, r, f = B["gate"]
    if rest and A["K2_near"] <= a * A["K2"] and (R["R"] > r or R["F1"] < f):
        return GATE
    if F1 < B["net"][0] and F2 < B["net"][1]:      # (not told is not a number, and is under nothing)
        return NET
    a, b, l, r, f = B["shared"]; return SHARED if rest and F1 >= a and F2 >= b and abs(A["lean"]) <= l and R["R"] <= r and R["F1"] >= f else NONE


def void(A):
    """What did not come out again, or says something of nothing"""
    B = ASK["again"]; got = dict(was=r1(A["was"]), now=r1(A["now"]), pairs=A["pairs"], sure=r1(A["sure"][0]), sure_pairs=A["sure"][1], sure_walls=A["sure"][2], near=r1(A["near"][1]), near_pairs=A["near"][2]); bad = [f"{k.replace('_', ' ')} {got[k]} where lt1 had {v}" for k, v in B.items() if got[k] != v]
    return bad + ([f"the sure looks dealt by lot still follow the net, {r1(A['deal'], 2)}"] if not A["deal"] <= ASK["deal"][1] and A["sure_pairs"] else [])


def told(A, say=say):
    """What is printed of it"""
    f, R, N, M = (lambda x: r1(x, 2)), A["rest"], A["by_near"], A["marks"]
    say(f"THE PAIRS: {A['pairs']} of K2's own on {A['walls']} walls; {A['sure_pairs']} of them have both depths, the net's and the phone's sure one, on {A['sure_walls']} walls (F2 wants 30 on 6). In apart: as they are {r1(A['was'])}, by the net {r1(A['now'])}, K2 {f(A['K2'])}; sure depth on those walls {r1(A['sure'][0])} ({A['sure'][1]} pairs, {A['sure'][2]} walls); near-borne cells {r1(A['near'][0])} -> {r1(A['near'][1])}, {f(A['K2_near'])} ({A['near'][2]} pairs).")
    say(f"THE LEAN ON DISTANCE, in a foot, taken out of each: the net {r1(A['lean'], 2)} (MOSTLY SHARED wants 0.75 or less either way), the filled depth {f(A['leans'][0])}, the sure {f(A['leans'][1])}.")
    say(f"OF EVERY INCH THE NET PUTS BETWEEN TWO LOOKS (1: all of it is there too, as for a place out of true; 0: none, as for its own error): F1, the filled depth puts there too {f(A['F1'])} ({cuts(A['F1_draws'], (0, 100), 2)} over 100 draws of the walls); F2, the sure depth {f(A['F2'])} ({cuts(A['F2_draws'], (0, 100), 2)}). Told, no proof of anything: the sure looks dealt by lot among those of the same piece of wall give {f(A['deal'])} in the middle of {ASK['deal'][0]} deals, which is near 0 whatever they hold (over 0.15 would be VOID)" + (f"; {A['reach']} of the deals reach the F2 found" if A["reach"] is not None else "") + ".")
    say(f"THE REST, pairs without 30 near-borne cells in both looks: {R['pairs']} (must: 20), {r1(R['inches'][0])} -> {r1(R['inches'][1])} in apart, R {f(R['R'])}, FR {f(R['F1'])}, {r1(100 * R['of'], 0)}% of all the net's inches; F2 there, in no rule, {f(R['F2'])} of {R['sure_pairs']} pairs. THE OTHERS, in no rule: {N['pairs']}, {r1(N['inches'][0])} -> {r1(N['inches'][1])} in, R {f(N['R'])}, F1 {f(N['F1'])}, F2 {f(N['F2'])} of {N['sure_pairs']}.")
    a, b = A["like"]; say(f"TOLD, IN NO RULE. The marks at their own spots on the same pairs, the most the place could be out: {r1(M[1])} in apart, the net there {r1(M[2])}, the filled depth {r1(M[3])} ({M[0]} pairs). K2 on looks from like distances (3 ft) {f(a[1])} of {a[0]} pairs, on the others {f(b[1])} of {b[0]}. K2 if the net had no error of its own, by F1: {f(A['bare'])} (the bar is 0.85).")


def run(out, made, walk, learnt, second=False, jobs=0, say=say):
    import eaves as EV
    import edges as ED
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; jobs = jobs or os.cpu_count() or 1; raw, photos, grids = walk; walk_ = os.path.basename(os.path.normpath(raw)).replace("raw-", ""); EV.STANDS.add(walk_)  # noqa: E731
    if walk_ != WM.COULD["newest"]:
        say("why= is asked of the newest walk alone, whose kept depth it reads (docs/TWIN-TUNING.md 6.119 (2)): REFUSED"); raise SystemExit(1)
    say("WHY DO TWO LOOKS STAND SO FAR APART BY THE NET TOO: THE PHOTOS' PLACE, OR ITS DEPTH? (docs/TWIN-TUNING.md 6.119 (2).) The kept depth of the one trial; no net is run, no twin is opened, no K is judged again; the lidar drops and moves nothing.")
    got = ED.held(made, [(raw, photos)], dict(EV.KNOBS, jobs=jobs), lambda s: say("   " + s), t0)
    if got is None:
        raise SystemExit("no wall is held: nothing to ask")
    _, up, F, _ = got; walls = WM.built(F); S, P, s = WM.load(raw, photos, grids, up.get(raw) or 0.); say(f"{clock()} {len(walls)} walls named a building. {s}."); W = S.pop("W"); WM._G["S"] = S; by, _ = WM.crossed(S, jobs, clock, say); X = WM.with_learnt(learnt, W, S, P, by); WM.marked(P, by); S["what"] = None
    for i, p in enumerate(P):
        p["i"] = i
    T, O, _ = WM.answers(P, walls, jobs); Q = O["cells"]; x, y = Q["at"].T.astype(int); m, near = (X["M"][v][Q["photo"], y, x] if X["M"][v] is not None and len(x) else np.zeros(len(x), np.float32) for v in ("learnt", "near"))
    A = asked(T, O, m, near); told(A, say); A["void"] = X["void"] + void(A); w = word(A); A["word"] = "VOID" if A["void"] and not second else NONE if A["void"] else w
    if A["void"]:
        say(f"VOID: {'; '.join(A['void'])}. " + ("The second time: by the rule that is NOT TOLD." if second else "To be mended, and run once more."))
    say(f"THE WORD (docs/TWIN-TUNING.md 6.119 (2)): {A['word']}" + ("." if A["word"] == "VOID" else f": {MEANS[A['word']]}. " + ("CLOSED for good on these walks: the five are not asked (5)." if A["word"] == NET else "The five are asked once, by (6), the same bars whichever word it was (5).") + (" (That near-borne K2 is 0.85 of K2 or less was known before.)" if A["word"] == GATE else "")))
    json.dump(WM.plain(dict(v=1, walk=walk_, second=bool(second), ask=ASK, **A)), open(out, "w"), sort_keys=True); say(f"{clock()} done."); return A


# ---------------------------------------------------------------- the yards of 6.119 (4)

# seeds fixed before the tool first ran, and not those the yards were tried by hand with (0 to 19): a word asked for, at least; a word, at most; of 20
SEEDS = range(61900, 61920)
YARDS = (("Y1 the place 10 in out, the net 2%", dict(place=10, net=.02), (SHARED, 12), {NET: 0, GATE: 1}),
         ("Y2 the place 2 in, the net 6%", dict(place=2, net=.06), (NET, 12), {SHARED: 1}),
         ("Y3 as Y2, the filled depth with the same error", dict(place=2, net=.06, alike=True), None, {SHARED: 1}),
         ("Y4 as Y1, the net leaning 15% at twice 13 ft", dict(place=10, net=.02, lean=.15), None, {SHARED: 1}),
         ("Y5 the place 5 in, the net 2%, one look in six borne out by no near photo and 20% off", dict(place=5, net=.02, lone=1 / 6, bad=.2), (GATE, 12), {SHARED: 1}),
         ("Y6 as Y5, those looks placed 24 in out and not misread", dict(place=5, net=.02, lone=1 / 6, out=24.), (SHARED, 12), {GATE: 3}))


def yard(seed, place, net, lean=0., lone=.1, bad=0., out=0., alike=False, sure=.025, spells=4, photos=3):
    """19 walls, four looks each of three photos at 8 to 22 ft, through the judge's own cells. place: in (sd) a look is set down out of true; net: its error a look; lean: at 13 ft more; lone: the share of looks no near photo bears out, bad: their depth's error, out: in they are set down beside; alike: the filled depth has the net's error too
    -> the walk as the judge has it, the net's ft and the near-borne ones'"""
    import tempfile

    import wall_marks_yard as WY
    with tempfile.TemporaryDirectory() as d:
        P, W, _ = WY.numbers(d, seed, walls=19, spells=spells, photos=photos, marks=60, far=(8, 22), photo=.08, field=.05)
    r = np.random.default_rng(seed + 99); G, N = [], []
    for g in range(0, len(P), photos):
        s, e, q, o = r.normal(0, place / 12, 2), r.normal(0, net), r.normal(0, sure), r.random() < lone; e += r.normal(0, bad) if o and bad else 0; s = s + (r.choice([-1, 1], 2) * r.uniform(.7, 1.3) * out / 12 if o and out else 0)
        for p in P[g:g + photos]:
            z = WY.true_of(p); t = np.nan_to_num(z); k = (r.random((WM.NY, WM.NX)) < .3) & np.isfinite(z) & (z < 20); p["raw"], p["hole"] = np.where(k, t * np.exp(q), 0).astype(np.float32), ~k
            if alike:
                p["sm"] = (np.minimum(np.where(np.isfinite(z), z, 40.), 40.) * np.exp(1.15 * e + .01 * r.normal())).astype(p["sm"].dtype)
            p["Cm"] = p["C"] + np.array([s[0], s[1], 0]); G.append(t * np.exp(e) * (1 + lean * (t - 13) / 13)); N.append(not o)
    T, O, _ = WM.answers(P, W, 1); Q = O["cells"]; x, y = Q["at"].T.astype(int); m = np.stack(G)[Q["photo"], y, x]; return T, O, m, np.where(np.array(N)[Q["photo"]], m, 0)


def one_yard(a):
    i, seed = a; A = asked(*yard(seed, **YARDS[i][1])); return i, word(A), A


def by_hand():
    """The sums on pairs that can be counted on one's fingers, and every line of the table"""
    n, f, d = np.array([4., -2, 6, -8]), np.array([4., 1, 3, -8]), np.array([1., -1, 2, -2]); assert abs(follow(n, f) - (4 - 1 + 3 + 8) / 20) < 1e-12 and follow(n, n) == 1 and follow(n, -n) == -1 and math.isnan(follow(n * 0, f)); g, q = level(3 * d + [0, 0, 1, 1], d); assert abs(q - 3) < 1e-12 and np.allclose(g, [0, 0, 1, 1]); g, q = level(np.r_[2 * d, -2 * d], np.r_[d, d], np.repeat([0, 1], 4)); assert np.allclose(g, 0) and q == 0
    ok = dict(F1=.7, F2=.5, K2=.89, K2_near=.66, lean=.5, rest=dict(pairs=36, R=.9, F1=.6)); w = lambda **k: word({**ok, **{a: b for a, b in k.items() if a not in ("R", "FR", "n")}, "rest": dict(pairs=k.get("n", 36), R=k.get("R", .9), F1=k.get("FR", .6))}); nan = math.nan  # noqa: E731
    assert [w(), w(R=1.3), w(FR=.4), w(R=1.3, K2_near=.8), w(R=1.3, n=19), w(FR=.4, F1=.3, F2=.2), w(R=1.0, FR=.5, F1=.3, F2=.2), w(F1=.3, F2=.45), w(F1=.3, F2=nan), w(F1=nan, F2=.2), w(F1=.55), w(F2=.39), w(F2=nan), w(lean=-.8), w(lean=-.75), w(n=19), w(F1=.3, F2=.2, n=5), w(K2_near=.85 * .89, R=1.11), w(R=1.1, FR=.45)] == [SHARED, GATE, GATE, NONE, NONE, GATE, NET, NONE, NONE, NONE, NONE, NONE, NONE, NONE, SHARED, NONE, NET, GATE, SHARED]
    B = ASK["again"]; A = dict(was=14.16, now=12.64, pairs=177, sure=[11.66, 194, 16], near=[11.9, 7.84, 141], deal=.15, sure_pairs=99); assert void(A) == [] and len(void(dict(A, deal=.151))) == 1 and len(void(dict(A, deal=math.nan))) == 1 and len(void(dict(A, was=14.26, pairs=178))) == 2 and set(B) == {"was", "now", "pairs", "sure", "sure_pairs", "sure_walls", "near", "near_pairs"}


def slowly(T, O, m, near):
    """The same pairs, a look and a pair at a time, from the cells themselves"""
    Q, C, W = O["cells"], O["raw"], O["own"]

    def heap(wall, x, side, ph, V):
        h = {}
        for a, x_, s, p, z in zip(wall.astype(int).tolist(), x.tolist(), side.tolist(), ph.astype(int).tolist(), V.tolist()):
            n = max(1, round(T["L"][a] / 12)); h.setdefault((a, int(s > 0), min(n - 1, int(x_ / T["L"][a] * n)), int(T["t"][p] // 10)), []).append((float(T["t"][p]), *z))
        return {k: (len(v), *np.median(np.array(v)[:, 1:], 0), np.mean([q[0] for q in v])) for k, v in h.items()}
    k = m > 0; c = lambda q, k, *z: heap(q["wall"][k], q["x"][k], q["side"][k], q["photo"][k], np.stack([v[k] for v in z], 1).astype(float)); a = c(Q, k, Q["a"] - Q["b"] * Q["z"], Q["a"] - Q["b"] * m, m); s = c(C, np.ones(len(C["z"]), bool), C["a"] - C["b"] * C["z"], C["z"]); z = c(Q, near > 0, m); g = heap(W[:, 1], W[:, 2], W[:, 3], W[:, 0], (W[:, 4] - W[:, 5] * W[:, 7])[:, None]); out = []  # noqa: E731
    K = sorted(q for q, v in a.items() if v[0] >= 30); has = lambda h, n, p, q: p in h and q in h and h[p][0] >= n and h[q][0] >= n  # noqa: E731
    for i, p in enumerate(K):
        for q in K[i + 1:]:
            if p[:3] == q[:3] and abs(a[p][-1] - a[q][-1]) >= 40:
                out.append([12 * (a[p][1] - a[q][1]), 12 * (a[p][2] - a[q][2]), a[p][3] - a[q][3], *((12 * (s[p][1] - s[q][1]), s[p][2] - s[q][2]) if has(s, 30, p, q) else (math.nan,) * 2), 12 * (g[p][1] - g[q][1]) if has(g, 5, p, q) else math.nan, has(z, 30, p, q), p[0]])
    return np.array(out, float)


def selftest(say=print, jobs=None):
    t0 = time.time(); jobs = jobs or min(4, os.cpu_count() or 1); by_hand(); WM.kernels(); a = yard(7, place=5, net=.04, lone=.2); G = gaps(*a); H = slowly(*a); assert len(H) == len(G["n"]) > 100 and all(np.allclose(H[:, i], G[k], atol=2e-3, equal_nan=True) for i, k in enumerate(("f", "n", "d", "s", "sd", "g", "both", "w"))) and np.isfinite(G["g"]).any() and np.isfinite(G["s"]).sum() > 30 and 0 < G["both"].sum() < len(G["n"]), (H.shape, len(G["n"])); L = []; told(asked(*a), L.append); [say("    " + v) for v in L]; assert all(len(v) < 890 for v in L)
    with mp.get_context("fork").Pool(jobs) as X:
        R = X.map(one_yard, [(i, s) for i in range(len(YARDS)) for s in SEEDS], chunksize=1)
    bad = []; say(f"[{time.time() - t0:3.0f} s] THE YARDS OF 6.119 (4), {len(SEEDS)} of each:")
    for i, (nm, _, must, most) in enumerate(YARDS):
        g = [r for r in R if r[0] == i]; n = {w: sum(r[1] == w for r in g) for w in MEANS}; md = lambda f: r1(float(np.nanmedian([f(r[2]) for r in g])), 2); ok = (must is None or n[must[0]] >= must[1]) and all(n[w] <= v for w, v in most.items()); bad += [] if ok else [nm]  # noqa: E731
        say(f"  {nm}: " + ", ".join(f"{w} {c}" for w, c in n.items()) + f" (must: {f'{must[0]} {must[1]} or more, ' if must else ''}" + ", ".join(f"{w} {v} at most" for w, v in most.items()) + f"){'' if ok else ' MISSED'}. In the middle: K2 {md(lambda a: a['K2'])}, near-borne {md(lambda a: a['K2_near'])}, F1 {md(lambda a: a['F1'])}, F2 {md(lambda a: a['F2'])}, lean {md(lambda a: abs(a['lean']))}, R {md(lambda a: a['rest']['R'])}, FR {md(lambda a: a['rest']['F1'])}, the rest {md(lambda a: a['rest']['pairs'])} pairs; dealt by lot {md(lambda a: a['deal'])}.")
    worst = max(r[2]["deal"] for r in R); assert worst <= ASK["deal"][1], worst; assert not bad, "the yards are missed: " + "; ".join(bad); say(f"wall_why selftest OK ({time.time() - t0:.0f} s)")


def main(a):
    import argparse

    import eave_show
    if a[:1] == ["--selftest"]:
        return selftest()
    p = argparse.ArgumentParser(prog="wall_why.py", description="see the head of this file"); r = p.add_subparsers(dest="do", required=True).add_parser("run"); r.add_argument("out"); r.add_argument("made"); r.add_argument("--walk", nargs=3, required=True); r.add_argument("--learnt", required=True); r.add_argument("--second", action="store_true"); r.add_argument("--jobs", type=int, default=0); o = p.parse_args(a)
    return eave_show.quietly(lambda: run(o.out, o.made, o.walk, o.learnt, o.second, o.jobs, say), say)      # (a failure says its class and its lines)


if __name__ == "__main__":
    main(sys.argv[1:])
