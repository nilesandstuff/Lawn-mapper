#!/usr/bin/env python3
"""The made-up yards of eave_replays.py (docs/TWIN-TUNING.md 6.92 (5) and (9)) and its self-test: the table; who is a second walk; two replays that alone agree; a replay moved; the whole run on files.
    python -I scan/tools/eave_replays.py --selftest [loud]
"""
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_carry_yard as CY  # noqa: E402
import eave_edges as EE  # noqa: E402
import eave_replays as RP  # noqa: E402
import eave_why_yard as WYY  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN = EC.FT, EC.IN
quiet = lambda s: None  # noqa: E731
RP.KINDS = getattr(RP, "kinds_of", None)      # (itself, whatever Once puts in its place)
A, B, R1, R2 = "1000000000001", "1000000000002", "1000000000008", "1000000000009"


def refused(what, *words):
    try:
        what()
    except SystemExit as x:
        assert all(w in str(x) for w in words), str(x); return
    raise AssertionError(f"not refused: {words}")


def tables():
    good = dict(replays=2, asked=99, new=15, moved=5., vs_ft=15, vs=[8, 14, 6, 12], had=82, lost=8, nulls=("GO", ""))
    for ch, w in (({}, "GO"), (dict(new=14, moved=4.), "BETWEEN"), (dict(new=5, moved=1.), "STOP"), (dict(new=5, moved=1., asked=39), "NOT TOLD"), (dict(new=6, moved=1.), "BETWEEN"), (dict(moved=5.1), "BETWEEN"), (dict(moved=9.9), "BETWEEN"), (dict(moved=10.), "STOP"), (dict(new=0, moved=0.), "STOP"), (dict(vs=[8.1, 14, 6, 12]), "BETWEEN"), (dict(vs=[1, 1, 1, 12.1]), "BETWEEN"), (dict(vs=[18, 30, 18, 30]), "BETWEEN"), (dict(vs=[1, 1, 18.1, 19]), "STOP"), (dict(vs=[18.1, 19, 1, 1]), "STOP"), (dict(vs_ft=14), "BETWEEN"), (dict(vs_ft=14, vs=[30, 30, 30, 30]), "BETWEEN"),
                  (dict(lost=9), "BETWEEN"), (dict(lost=20), "BETWEEN"), (dict(lost=21), "STOP"), (dict(nulls=("STOP", "")), "STOP"), (dict(nulls=("BETWEEN", "")), "BETWEEN"), (dict(asked=39), "NOT TOLD"), (dict(asked=40), "GO"), (dict(replays=0), "NOT TOLD"), (dict(replays=0, nulls=("STOP", "")), "NOT TOLD")):
        assert RP.table(good | ch)[1] == w, (ch, RP.table(good | ch))
    n = dict(own=30, moved=10, low=10, roof=30); a = dict(put=30, kinked=10, moved=10, photos=10); b = dict(agreed=30, moved=10); f = lambda x, y, z: RP.nulls(n | x, a | y, b | z)[0]  # noqa: E731
    assert (f({}, {}, {}), f(dict(moved=20), {}, {}), f(dict(moved=20, roof=14), {}, {}), f(dict(low=30), {}, {}), f({}, dict(kinked=20), {}), f({}, dict(photos=11), {}), f({}, {}, dict(moved=20)), f({}, {}, dict(moved=6, agreed=9)), f({}, dict(put=9, kinked=9), {})) == ("GO", "STOP", "BETWEEN", "BETWEEN", "STOP", "BETWEEN", "STOP", "BETWEEN", "BETWEEN")
    assert RP.nulls(None, dict(put=0, kinked=0, moved=0, photos=0), dict(agreed=0, moved=0))[0] == "NOT TOLD"


def second():
    """(1): what is one walk, and what is two"""
    assert RP.second_walks([A, B], [(R1, "1000000000003"), (R2, "1000000000004")]) == ([R1, R2], []); g, n = RP.second_walks([A, B], [(R1, A), (R2, "1000000000004")]); assert g == [R2] and n[0][0] == R1 and "ONE WALK" in n[0][1]      # (a replay that is a copy of one of the six)
    g, n = RP.second_walks([A, B], [(R1, "1000000000003"), (R2, "1000000000003")]); assert g == [R1] and "first" in n[0][1]; assert RP.second_walks([A, B], [(R1, R1), (A, "1000000000004")])[0] == [R1]
    assert RP.second_walks(["1797457489763"], [(R1, "1796674435810")])[0] == [], "a walk that is itself a replay stands for its capture"
    N, T = frozenset({0}), {6, 7}; w = lambda *v: RP.by_replays(list(v), T)  # noqa: E731
    assert [w(), w(("depth", {0}, False)), w(("depth", {6}, False)), w(("names", {6, 7}, True)), w(("names", {6, 1}, True)), w(("names", {6, 7}, True), ("names", {1, 7}, True)), w(("names", {6, 7}, True), ("depth", set(N), False)), w(("carried", {6, 7}, True)), w(("carried", {6}, False)), w(("carried", {6, 7}, False)), w(("carried", {0, 6, 7}, True)), w(("names", {0, 1}, True))] == ["", "none", "new", "two replays", "new", "new", "two replays", "two replays", "new", "new", "new", "none"]
    assert RP.by_replays([("names", {6, 1}, True)], {6}) == "new"


def files(d, name, raw=None, **meta):
    raw = raw or f"{d}/raw-{name}"; os.makedirs(raw, exist_ok=True); json.dump(meta, open(f"{raw}/meta.json", "w")); return raw


def placed(d):
    """How it stands on the map, and whose it is"""
    r = files(d, R1); o = dict(v=1, by="the walks together", windows=[dict(c=0, t=0, sd=.1)]); put = lambda **k: json.dump(dict(o, **k), open(f"{r}/onref.json", "w"))  # noqa: E731
    refused(lambda: RP.placed_by(r), "no place"); put(); assert RP.placed_by(r) == "photos"; put(name="video-placed"); assert RP.placed_by(r) == "vp"; put(by="the reference"); refused(lambda: RP.placed_by(r), R1); put(windows=[]); refused(lambda: RP.placed_by(r), "windows")
    refused(lambda: RP.capture_of(r, "-"), "nobody says"); assert RP.capture_of(r, A) == A; files(d, R1, replayOf=B); assert RP.capture_of(r, "-") == B; refused(lambda: RP.capture_of(r, A), "more than one")


def names_alone(say):
    """Four walks by names alone (no depth line in any): the first two saw half the house, the other two all of it. A foot by the last two alone is apart; one that a first walk bears out too is new"""
    Y = CY.yard_of("mid", 5); W = []
    for (c, T, N, xs) in CY.walls_given(5):
        W.append(WYY.wall_at(T, N, c[:2] / FT, xs[1:-1] / FT, 8.))
    W = WYY.both(*W); G = [CY.walked(Y, 1005 + 37 * w, 1000 * w, off=[0, 4, 8, 6][w], **CY.MID) for w in range(4)]; half = [[p for p in g if p["C"][0] < 0] for g in G[:2]]

    def asked(first):
        P = RP.Pool(W, [A, B, R1, R2], [(w, True, []) for w in range(4)], list(enumerate(first + G[2:]))); E = [P.edges(range(4), w) for w in (0, 2, 3)]; return P, E, RP.any_edge(P.edges([0, 1], 0)), np.array([RP.by_replays(sum((e["ways"][f] for e in E), []), {2, 3}) for f in range(len(P.k))], object)
    P, E, had, what = asked(half); east = P.W["Q"][P.k][:, 0] > 4 * FT; two = what == "two replays"; _, E2, had2, what2 = asked(G[:2]); new = (what2 == "new") & ~had2; say(f"  by names alone, {len(P.k)} ft of wall. The first two walks saw half of it: {two.sum()} ft by the two replays alone, {(two & east).sum()} of them on the half only these saw, {((what == 'new') & east).sum()} new there. They saw all of it: {had2.sum()} ft their own, {new.sum()} new with a replay, {(what2 == 'two replays').sum()} by the two alone")
    assert (two & east).sum() >= 8 and not ((what == "new") & east).any() and new.sum() >= 5 and all(any(w[1] & {2, 3} and w[1] - {2, 3} for e in E2 for w in e["ways"][f]) for f in np.flatnonzero(new)); one = P.edges([0, 1, 2], 2); assert not any(w[1] == {2, 3} for v in one["ways"] for w in v)
    near = lambda g, w: [q for q in g if q["C"][0] * w > 0]; V = lambda g: EC.Eyes(g, np.zeros(len(g))); two_ = lambda g: EC.could_ask([V(g), V(g)], P.W, P.on)[P.k]  # noqa: E731
    a, b, c = two_(G[2] + G[3]), two_(near(G[2] + G[3], 1)), two_(G[2]); say(f"  asked by two replays together {a.sum()} ft of it, by one {c.sum()}, by their looks from the east half {b.sum()}"); assert a.sum() >= c.sum() and not (c & ~a).any() and not (b & ~a).any() and a.any() and (b & east).sum() > (b & ~east).sum() and a.sum() > b.sum()
    # the same asked again gives the same; and no walk's lines are asked twice of one wall
    n = len(P.had); again = P.edges(range(4), 2); assert np.array_equal(again["oB"], E[1]["oB"]) and len(P.had) == n and EC.wall_lines.__name__ == "wall_lines"
    s, a = RP.aslant(P.W, P.k); assert a == 45 and np.allclose(s.sum(0), 0) and np.allclose(np.abs(s), math.sqrt(.5)); t = math.radians(20); W2 = dict(P.W, T=P.W["T"] @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])); s2, a2 = RP.aslant(W2, P.k); assert a2 >= 44 and abs(np.degrees(np.arctan2(*s2[0][::-1])) - 65) <= 1


# ---------------------------------------------------------------- the whole run, on files

def on_disk(d, who, copies=False):
    """The yard of eave_edges.py's own whole run, its walks here all laid by the walks together. who: (id, seed, laid at, which photos are kept, ground raised m, more of its onref.json, its record)"""
    import edges_yard as EY
    Y = EE.yard(5); up = 200.; made = EY.made_map(os.path.join(d, "map"), ground=up); W = {}
    for name, seed, at, keep, snow, ref, meta in who:
        G = [p for p in EE.walked(Y, seed, n=150, tour=.95) if keep(p["C"] / FT)]; g = np.random.default_rng(3); im = [np.clip(np.select([p["L"] == 4, p["L"] == 1], [225, 150], 70).repeat(5, 0).repeat(4, 1) + g.normal(0, 6, (640, 288)), 0, 255).astype(np.uint8) for p in G]
        raw = EY.on_disk(d, name, [dict(im=i, lab=p["L"], C=(p["C"] + [0, 0, up]) / FT, R=p["R"].T, t=p["t"]) for i, p in zip(im, G)], (0., 0., 7.6 + up / FT, -20., 20.), at, 0., False, up + snow); mend = os.path.join(d, f"mend-{name}"); os.makedirs(mend); ks = json.load(open(f"{raw}/keys-0000.json"))
        for k, p in zip(ks, G):
            s = k["name"][:-4]; mm = np.where(p["F"] > 0, p["F"] / at[3], 1.); np.r_[EE.NX, EE.NY, np.round(1000 * mm).ravel(), np.where(p["F"] > 0, 200, 60).ravel()].astype("<u2").tofile(f"{mend}/{s}.rdepth"); shutil.copy(f"{raw}/{s}.sem", mend); np.r_[np.array([72, 0, 128, 0], np.uint8), np.array([0, 3, 1, 0, 2, 4], np.uint8)[p["L"]].ravel()].tofile(f"{raw}/{s}.yk")
        json.dump(ks, open(f"{mend}/keys-0000.json", "w")); [k.pop("re", None) for k in ks]; json.dump(ks, open(f"{raw}/keys-0000.json", "w")); json.dump(dict(kinds=["other", "tree", "sky", "building", "grass", "deck"]), open(f"{raw}/yard-kinds.json", "w")); o = json.load(open(f"{raw}/onref.json")); json.dump(dict(o, **ref), open(f"{raw}/onref.json", "w")); json.dump(meta, open(f"{raw}/meta.json", "w")); W[name] = (raw, raw, mend)
    return Y, made, W


class Once:
    """The searches of the whole run done once and handed out again (the first time each is real), for the runs that differ in who counts and not in what is read"""

    def __enter__(s):
        s.real = EC.found, EE.read, EE.run, RP.kinds_of; F, O, K, serve = {}, {}, [], {}; found, read, run, kinds = s.real; key = lambda W, lend: (tuple(w[0] for w in W), tuple(lend))  # noqa: E731

        def read_(raw, *a):
            return serve[raw] if raw in serve else read(raw, *a)

        def found_(ids, made, W, jobs, cut, clock, t0, lend=()):
            k = key(W, lend)
            if k not in F:
                heard = {}; was = EE.read; EE.read = lambda raw, *a: heard.setdefault(raw, was(raw, *a)); v = found(ids, made, W, jobs, cut, clock, t0, lend); EE.read = was; F[k] = v, heard
            else:
                serve.update(F[k][1]); [EE.read(raw) for raw in F[k][1]]; serve.clear()
            return F[k][0]

        def run_(out, made, W, roofs, twin, stands, *a, lend=()):
            k = (*key(W, lend), stands)
            if k not in O:
                run(out, made, W, roofs, twin, stands, *a, lend=lend); O[k] = open(out, "rb").read()
            open(out, "wb").write(O[k])

        def kinds_(*a):
            K or K.append(kinds(*a)); return K[0]
        EC.found, EE.read, EE.run, RP.kinds_of = found_, read_, run_, kinds_

    def __exit__(s, *a):
        EC.found, EE.read, EE.run, RP.kinds_of = s.real


def whole(d, say):
    west = lambda c: c[1] > 0 or c[0] < -9  # noqa: E731
    all_ = lambda c: True  # noqa: E731
    vp = dict(name="video-placed"); Y, made, W = on_disk(d, ((A, 105, (.8, 4., -9., 1.03, 1.7), west, 0., {}, {}), (B, 505, (-2.1, -6., 3., .97, 2.1), west, 0., {}, {}), (R1, 905, (.3, 2., 2., 1., .4), all_, .03, vp, dict(replayOf="1000000000003")), (R2, 1305, (1.4, -3., 5., 1.01, -.6), all_, .03, vp, dict(replayOf="1000000000004"))))
    six = [W[A], W[B]]; log = []; tell = lambda s: (log.append(s), say("    " + s)); EV.STANDS.clear(); kept = f"{d}/eave-carry-k.json"; EC.run(kept, made, six, stands=A, jobs=2, say=quiet); was = open(kept, "rb").read(); held = []  # noqa: E731

    def go(reps, name_="vpt", more=(), **k):
        log.clear(); held.clear(); w = RP.run(f"{d}/o.json", made, six, [(*W[i], c) for i, c in reps], kept, name_, stands=A, jobs=2, say=tell, table_={}, probe=held.append, **k); s = "\n".join(log); assert all(len(v) < 890 for v in log) and not re.search(r"key-|raw-|\d\.\d{4}", s), "a line of the log too long, or with what it may not hold"; assert not [f for f in os.listdir(d) if f.startswith("o.json.")]; return w, json.load(open(f"{d}/o.json")), s
    w, J, s = go([(R1, "1000000000003"), (R2, "-")]); n = J["numbers"]; L = held[-1]; say(f"  the whole run on files: {n['missed']} ft with none, {n['new']} new, {n['two']} by the two alone, moved {n['ways']}, lost {n['lost']} of {n['had']}, beside {n['vs']} at {n['vs_ft']} ft: {w}")
    assert "THE SAME SEARCH" in s and J["placed"].startswith("BY THE VIDEO") and "A BENCH PRINT BY THE VIDEO" in s and J["replays"] == {R1: "1000000000003", R2: "1000000000004"}; assert n["missed"] >= 12 and n["had"] >= 5 and n["new"] >= 10 and n["moved"] <= n["new"] / 3 and n["lost"] == 0 and n["vs_ft"] >= 15 and max(n["vs"][0], n["vs"][2]) < 6, n; assert w == ("GO" if n["asked"] >= 40 and n["new"] >= 15 and J["table"][4][1] == "GO" else w) and open(kept, "rb").read() == was
    assert set(J["any_walk"]) == {A, B, R1, R2, f"{R1}+{R2}"} and J["any_walk"][R1][0] >= 5 and all(k in s for k in ("THE OWN WORD OF " + R1, "THE OWN WORD OF " + R2, "7. SNOW", "SAME FOOTAGE", "(replay less the six)")); assert sum(f["is_"] == "new" and not f["had"] for f in J["feet"]) == n["new"] + n["apart"]
    # what the eye called a stretch is laid on it by its number, in N's own order; another length, and nothing is read
    S0, un = L["S0"], RP.UNNAMED
    try:
        _, r8 = RP.KINDS(S0, {}, None, quiet); n1 = r8["good"]; assert n1 >= 1; k = np.flatnonzero(S0["asked"]); import eave_missed as MS; import eave_show as SH; q = MS.part_1(S0, quiet)[2]; m = np.flatnonzero(q["stake"] & ~q["hits"]); M = SH.stretches(S0["W"]["Q"][k[m]], S0["W"]["T"][k[m]], S0["W"]["N"][k[m]]); f = len(M[0])
        for u, t, wrong, w in (({}, {1: ("PLAIN EAVE", f)}, None, "PLAIN EAVE"), ({1: f}, {1: ("x", f)}, None, "NOT NAMED IN ANY TOOL"), ({1: f}, {1: ("x", f)}, [1], "WRONG WALL"), ({1: f}, {1: ("x", f)}, [], "PEAK, PORCH OR OUT OF PICTURE")):
            RP.UNNAMED = u; g = RP.KINDS(S0, t, wrong, quiet)[0]; assert (g == w).sum() == f and set(m[M[0]]) == set(np.flatnonzero(g == w)), (g, w)
        RP.UNNAMED = {}; assert RP.KINDS(S0, {1: ("PLAIN EAVE", f + 1)}, None, quiet)[0] is None and RP.KINDS(S0, {len(M) + 1: ("PLAIN EAVE", 1)}, None, quiet)[0] is None
    finally:
        RP.UNNAMED = un
    # the way the replays are moved is the finder's own: moved by nothing, the same edges
    P, at = L["P"], L["at"]; Q = RP.shifted(P, L["mine"], {q: next(r for r in L["use"] if RP.name(r[0]) == L["rid"][q]) for q in L["mine"]}, np.zeros(3), L["read"], A)
    for i, q in at.items():
        a, b = L["E"][i], Q.edges(list(Q.named), q); assert all(np.array_equal(a[v], b[v]) for v in ("o0", "oA", "oB")), "moved by nothing, another answer"
    # a replay that says STOP gives no foot, and the other alone is read; both, and none is
    real = RP.own_words

    def stop(ids):
        return lambda S, J_: (lambda w_, n_: ([("STOP", ["made up"]), *w_[1:]], n_) if S["ids"][S["must"]] in ids else (w_, n_))(*real(S, J_))
    try:
        RP.own_words = stop([R1]); w1, J1, s1 = go([(R1, "-"), (R2, "-")]); assert J1["thrown_out"] == [R1] and J1["numbers"]["replays"] == 1 and J1["numbers"]["two"] == 0 and R1 not in J1["any_walk"] and "ONE WALK'S, with" in s1; RP.own_words = stop([R1, R2]); w2, J2, s2 = go([(R1, "-"), (R2, "-")]); assert w2 == "NOT TOLD" and J2["numbers"]["new"] == 0 and "no replay gives a foot" in s2
    finally:
        RP.own_words = real
    # a replay that is a copy of one of the six is no second walk, by whoever says so: the six as they were, and no word
    w3, J3, s3 = go([(R1, "1000000000003")]); assert J3["numbers"]["replays"] == 1
    json.dump(dict(replayOf=A), open(f"{W[R2][0]}/meta.json", "w")); w4, J4, s4 = go([(R2, "-")]); assert w4 == "NOT TOLD" and "ONE WALK, not a second" in s4 and "numbers" not in J4 and "NEW" not in s4; w5, J5, s5 = go([(R1, "-"), (R2, "-")]); assert J5["numbers"] == J3["numbers"] and J5["not_second"].keys() == {R2}, "a copy in the pool changed what the other gave"; json.dump(dict(replayOf="1000000000004"), open(f"{W[R2][0]}/meta.json", "w"))
    # a Street View trail in its record is not heard here
    json.dump(dict(geoTrail=[[1, 2, 3]] * 50), open(f"{W[R1][0]}/live.json", "w")); assert go([(R1, "-")])[1]["numbers"] == J3["numbers"]
    # the name of the run, and the two ways of placing
    refused(lambda: go([(R1, "-")], "t1"), "begins with vp"); o = json.load(open(f"{W[R2][0]}/onref.json")); o.pop("name"); json.dump(o, open(f"{W[R2][0]}/onref.json", "w")); refused(lambda: go([(R1, "-"), (R2, "-")]), "never in one count"); refused(lambda: go([(R2, "-")]), "these are not"); J6 = go([(R2, "-")], "t1")[1]; assert J6["placed"] == "BY PHOTOS"
    # the six do not come out again: nothing is read of the replays
    K = json.loads(was); K["edges"] = K["edges"][1:]; json.dump(K, open(kept, "w")); w7, J7, s7 = go([(R1, "-")]); assert w7 is None and J7["word"] == "STOP AND MEND" and "NEW" not in s7 and "THE OWN WORD" not in s7


def selftest(which="", say=EE.say):
    t0 = time.time(); loud = say if which == "loud" else quiet; tables(); second()
    with tempfile.TemporaryDirectory(prefix="rep-") as d:
        placed(d)
    say(f"  the table, who is a second walk, how it is placed: ok ({time.time() - t0:.0f} s)"); names_alone(say); say(f"  ({time.time() - t0:.0f} s)")
    with tempfile.TemporaryDirectory(prefix="rep-") as d:
        with Once():
            whole(d, say if which == "loud" else lambda s: say(s) if s.startswith("  the whole") else loud(s))
    say(f"eave_replays: ok ({time.time() - t0:.0f} s)")
