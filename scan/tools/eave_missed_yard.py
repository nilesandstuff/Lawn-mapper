#!/usr/bin/env python3
"""The made-up yards of eave_missed.py (docs/TWIN-TUNING.md 6.88) and its self-test: yards with the faults real walks have, one walk speaking for itself on them; a deck; 40 photos from one place; carried lines at corners; the whole run on files.
    python -I scan/tools/eave_missed.py --selftest [loud]
Its long parts run beside each other as programs of their own (--selftest part <name>), as many as half the cores."""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_carry_yard as CY  # noqa: E402
import eave_edges as EE  # noqa: E402
import eave_missed as MS  # noqa: E402
import eave_why_yard as WYY  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN = EC.FT, EC.IN
SEEN, OFF = [(.33, .67), (0, .3), (.5, .85), (.33, .67)], [0, 4, 8, 12]      # where along each side a walk's depth speaks; in the walk is laid off
FRESH = ("mid:64", "two:65")                  # (seeds nobody had looked at when 6.88's rule was fixed; the first two of six, asked in order from 61 on, that meet its clause: 6.88 AS BUILT has all six)


# ---------------------------------------------------------------- yards with the faults of real walks

def yard(kind, seed):
    """eave_carry_yard.py's, with crowns behind most of the house and boughs before some of it"""
    Y = EE.yard(seed, 2) if kind == "two" else CY.yard_of(kind, seed); g = np.random.default_rng(seed + 77); q = EE.quad; D = []
    for k in range(26):
        if g.uniform() < .3:
            continue
        a = (k + g.uniform(0, 1)) / 26 * 2 * math.pi; d = g.uniform(25, 42); x, y = math.cos(a), math.sin(a); s = max(abs(x) / (20 + d), abs(y) / (14 + d)); c = np.array([x / s, 14 + y / s]); t = np.array([-math.sin(a), math.cos(a)]) * g.uniform(5, 12); z0, z1 = g.uniform(3, 9), g.uniform(20, 45); a_, b_ = c - t, c + t; D.append((q((*a_, z0), (*b_, z0), (*b_, z1), (*a_, z1 * g.uniform(.7, 1))), 2, 5))
    for k in range(5):
        s = g.integers(4); w = g.uniform(1.5, 3); z0 = g.uniform(6, 11); z1 = z0 + g.uniform(2, 6); o = g.uniform(3.5, 7); u = g.uniform(-17, 17) if s < 2 else g.uniform(3, 25); a_, b_ = [((u - w, -o), (u + w, -o)), ((u - w, 28 + o), (u + w, 28 + o)), ((-20 - o, u - w), (-20 - o, u + w)), ((20 + o, u - w), (20 + o, u + w))][s]; D.append((q((*a_, z0), (*b_, z0), (*b_, z1), (*a_, z1)), 2, 5))
    return dict(Y, Q=Y["Q"] + D)


def walked(Y, seed, k0=0, seen=None, off=0., n=210, tour=1.15, up=.28, still=False):
    """A walk with names that round corners and wander (the wander lasting from photo to photo), most photos cut off at the top, its place and turn wrong by some, the depth told on a part of each side only. still: from one place, a foot and a half about"""
    import edges as ED
    from scipy.ndimage import gaussian_filter as gf, minimum_filter
    S = CY.Scene(Y); g = np.random.default_rng(seed); G = []; dr, da = np.zeros(3), np.zeros(3); s = g.uniform(0, 1); blob = lambda k: gf(g.standard_normal((128, 72)), k); o = g.normal(0, 1, 2); O = np.r_[o / np.linalg.norm(o), g.normal(0, .3)] * off * IN; ta = math.radians(g.normal(0, .35)) if off else 0.; Z = np.array([[math.cos(ta), -math.sin(ta), 0], [math.sin(ta), math.cos(ta), 0], [0, 0, 1.]])  # noqa: E731
    unit = lambda b: b / b.std(); a, b, c = unit(blob(4.)), unit(blob(4.)), unit(blob(4.)); mean = g.uniform(11, 18); jj, ii = np.meshgrid(np.arange(128), np.arange(72), indexing="ij")  # noqa: E731
    for i in range(n):
        ang = 2 * math.pi * (s + i / n * tour); d = mean + (.5 * math.sin(i / 7.) if still else 6.5 * math.sin(i / 23. + s * 9)); x, y = math.cos(ang), math.sin(ang); k = max(abs(x) / (20 + d), abs(y) / (14 + d)); C = np.array([x / k, 14 + y / k, 4.8 + .5 * math.sin(i / 17)]) * FT; v = np.array([np.clip(C[0] / FT, -20, 20), np.clip(C[1] / FT, 0, 28)]) * FT - C[:2]
        yaw = math.atan2(*v) + math.radians(45 * math.sin(i / 11.) + g.normal(0, 8)); p = math.radians(g.uniform(10, 34) if (i // 9) % 10 < up * 10 else g.uniform(-28, 4)); f = np.array([math.sin(yaw) * math.cos(p), math.cos(yaw) * math.cos(p), math.sin(p)]); r = np.array([math.cos(yaw), -math.sin(yaw), 0]); R = np.stack([r, np.cross(f, r), f], 1); D, (z, q, _, _) = S.cast(C, R, 72, 128)
        l = np.full(q.shape, 4, np.uint8); l[q == -2] = 5; l[q <= -10] = 2; m = q >= 0; l[m] = S.lab[q[m]]; X = (C + z[..., None] * D) / FT; z = np.minimum(z, 60.); z = gf(minimum_filter(z, 3), .56); bb = blob(2.); m = blob(1.8); z = z * (1 + .012 * bb / bb.std()); F = np.where((z < 20) & (m > np.quantile(m, .5)), z, 0)  # noqa: E741
        if seen is not None:
            u = np.where(np.minimum(np.abs(X[..., 1]), np.abs(X[..., 1] - 28)) < np.minimum(np.abs(X[..., 0] + 20), np.abs(X[..., 0] - 20)), (X[..., 0] + 20) / 40, X[..., 1] / 28); F = np.where((l == 1) & ~((u > seen[0]) & (u < seen[1])), 0, F)
        a, b, c = .8 * a + .6 * unit(blob(4.)), .8 * b + .6 * unit(blob(4.)), .8 * c + .6 * unit(blob(4.)); ks = np.unique(l); soft = [gf((l == q_).astype(float), 2.) for q_ in ks]; P = np.stack([v_ + (.175 * c * (1 if q_ == 1 else -1 if q_ == 2 else 0)) * (v_ > .02) for q_, v_ in zip(ks, soft)]); l2 = ks[P.argmax(0)]; L = l2[np.clip(np.round(jj + a * 2), 0, 127).astype(int), np.clip(np.round(ii + b * 2), 0, 71).astype(int)].astype(np.uint8).copy(); m = blob(6.); L[m > np.quantile(m, .88)] = g.choice([0, 1, 2, 4])
        dr = .97 * dr + g.normal(0, .75 * IN, 3); da = .9 * da + g.normal(0, math.radians(.3) * .436, 3); im = S.grey(C, R, g); u, _, v = np.linalg.svd(Z @ (np.eye(3) + np.array([[0, -da[2], da[1]], [da[2], 0, -da[0]], [-da[1], da[0], 0]])) @ R); G.append(EE.photo(Z @ (C + dr) + O, u @ v, EE.LENS, EE.PW, EE.PH, F.astype(np.float32), L, float(i + k0), f"k{k0 + i}")); G[-1].update(L=L, F=F, S=ED.segs(im)[0])
    return G


def held(kind, seed):
    """Held walls as the run has them, a sample a foot: the house's sides in pieces of 6 to 18 ft with gaps, 4 in and 1.5 degrees out (sd), the ground under them 3 in; and a false one 5 ft before a side"""
    g = np.random.default_rng(seed + 5); W = []; jog = kind == "jog"; tops = 16. if kind in ("two", "deck") else 8.; sides = [((-20, 0), (1, 0), (0, -1), 22 if jog else 40), ((-20, 28), (1, 0), (0, 1), 22 if jog else 40), ((-20, 0), (0, 1), (-1, 0), 28), ((20, 2.5 if jog else 0), (0, 1), (1, 0), 23 if jog else 28)] + ([((2, 2.5), (1, 0), (0, -1), 18), ((2, 25.5), (1, 0), (0, 1), 18)] if jog else [])
    for (x, y), T, N, m in sides:
        u = g.uniform(0, 3); T, N = np.array(T, float), np.array(N, float)
        while u < m - 5:
            w = min(g.uniform(6, 18), m - u); a = math.radians(g.normal(0, 1.5)); c, s = math.cos(a), math.sin(a); t, n = np.array([c * T[0] - s * T[1], s * T[0] + c * T[1]]), np.array([c * N[0] - s * N[1], s * N[0] + c * N[1]]); W.append(WYY.wall_at(t, n, np.array([x, y]) + T * (u + w / 2) + N * g.normal(0, 4) / 12, np.arange(int(w)) + .5 - int(w) / 2, tops, g.normal(0, 3) / 12)); u += w + g.uniform(0, 4)
    y = -5. if g.uniform() < .5 else 33.; W.append(WYY.wall_at((1, 0), (0, -1. if y < 0 else 1.), (g.uniform(-10, 10), y), np.arange(11) - 5., tops)); return WYY.both(*W)


def lines_of(G, w):
    """6.84's own search on one walk's photos -> its laid roof-edge lines, its edge points and whose photo each is of"""
    E, X, _, at = EE.searched(G, WYY.FLAT, EE.Asker(G)); return [(w, x) for x in X if x["name"] == 1 and x["hang"] >= EE.HANG and not x["on"].all()], E


def state(Gs, K, Es, W, must=None):
    """What eave_carry.py's run holds when it hands itself over, made by its own steps (B left out: it takes no part here)"""
    mine = [(w, x) for w, x in K if must in (None, w)]; S = WYY.state(Gs, mine, W, K, must=must); hit = [(w, x, y) for (w, x), y in zip(S["K"], S["R"]) if y["f"]]; n = np.cumsum([0, *map(len, Gs)]); F, _ = EE.footing([(w, True, [x]) for w, x in K]); C = S["C"]; roof = F["roof"]; new = ~EC.same_edge(C, C["roof"], F, roof) if len(C["Q"]) else np.zeros(0, bool); k = np.flatnonzero(S["asked"]); one = EE.once(F, roof) if len(F["Q"]) else np.zeros(0, bool); at = lambda G, m: MS.over(W, k, np.c_[G["Q"], G["z"]][m]) if len(G["Q"]) else np.zeros(len(k), bool)  # noqa: E731
    return dict(S, F=F, one=one, new=new, c1=EE.once(C, new) if len(new) else new, hit=hit, tag=[(m, f) for m, (_, _, y) in enumerate(hit) for f in y["f"]], Es={(w, True): (E, np.arange(n[w], n[w + 1])) for w, E in enumerate(Es) if E is not None}, o0=at(F, one), oA=at(C, EE.once(C, new)) if len(new) else at(C, new), oB=np.zeros(len(k), bool), void=[], twin=None)


NONE = np.zeros((0, EE.K_))
quiet = lambda s: None  # noqa: E731


def by_truth(Y, D):
    """Of what the walks put down -> ft right (1.5 ft off a true edge, inside its ends), wrong"""
    P = MS.places([v for q in D.values() for v in q]); return CY.right(Y, P)[:2] if len(P) else (0, 0)


def clean(log):
    s = "\n".join(log); assert all(len(v) < 890 for v in log) and not any(v.endswith(" ...") for v in log) and "nan" not in s and not re.search(r"key-|\d\.\d{4}|raw-", s), "a line of the log too long, cut short, or with what it may not hold: " + max(log, key=len)[:200]; return s


def test_yard(name, say, loud):
    """Four walks of one yard of a seed nobody had looked at: what one walk's names put down, right and wrong; and the other parts on the same"""
    kind, seed = name.split(":"); seed = int(seed); t0 = time.time(); Y = yard(kind, seed); Gs = [walked(Y, seed + 1000 + 37 * w, 1000 * w, SEEN[w], OFF[w]) for w in range(4)]; K, Es = [], []
    for w, G in enumerate(Gs):
        k, e = lines_of(G, w); K += k; Es.append(e)
    S = state(Gs, K, Es, held(kind, seed)); log = []; N, D, past, L, words = MS.judged(S, None, log.append); clean(log); [loud("    " + v) for v in log]; ok, no = by_truth(Y, D); r, c = N["one"], N["corner"]; bare = np.flatnonzero(S["asked"])[~(S["o0"] | S["oA"])]; P = MS.places([v for q in D.values() for v in q]); alone = P[[bool(MS.over(S["W"], bare, p[None]).any()) for p in P]]; fresh = CY.right(Y, alone)[:2] if len(alone) else (0, 0)
    say(f"  {kind}, seed {seed}, four walks, {sum(len(x['feet']) for _, x in K)} ft known: one walk by its names {ok / 4:.0f} ft right a walk and {no / 4:.0f} wrong, walls moved {r['moved'] / 4:.1f} (out {r['out']}, in {r['inn']}); its own points 3 ft up and down {r['lifted'] / 4:.1f}; {r['new']} ft of {r['held']} have an edge by this alone ({r['new_stake']} of {r['stake']} at stake; of the feet put down over them {fresh[0]} right, {fresh[1]} wrong); off other walks' lines {MS.show(r['vs'])} on {r['vs_ft']} ft, {r['vs_walls']} walls. The corner took {c['taken']} ft, of hidden thirds {c['hid_taken']} of {c['hid']} ({time.time() - t0:.0f} s)")
    assert r["put"] == ok + no and ok >= 15 * 4 and no <= (ok + no) / 5 and r["moved"] <= r["put"] / 4 and r["lifted"] <= r["put"] / 4 and c["hid_taken"] <= c["hid"] / 20, (ok, no, r, c)
    assert all(not set(L[m]["f"][q].tolist()) & set(S["K"][m][1]["feet"]) for m, (q, _) in past.items()), "a foot the depth holds is called past a corner"
    with tempfile.TemporaryDirectory(prefix="missed-") as d:
        as_kept(S, D, past, L, N, d)
    # the lidar changed, and the twin: the same lines to the last figure (neither is so much as handed to what puts a line down)
    if kind == "mid":
        MS.beside_lidar(S, WYY.roof_grid(lambda x: 0 * x, 9.), D, past, L, log.append); T = dict(S, others=S["others"], lidar="not looked at", first=True); V = S["Vs"][0]; E0 = Es[0][Es[0][:, EE.UND] <= 1]; mine = [x for w, x in K if w == 0]; again = MS.put_down(MS.asked(V, E0, mine, T["walls"])); assert len(again) == len(D[0]) and all(np.array_equal(a[0]["P"], b[0]["P"]) and np.array_equal(a[1], b[1]) for a, b in zip(again, D[0])), "the same photos gave other lines"
        # with no depth at all: names alone put nothing down
        assert MS.put_down(MS.asked(V, NONE, [], T["walls"])) == [], "names alone put a line down"
        # and depth alone puts nothing down: the same points and measured edges, the names given to other photos of the walk
        G = Gs[0]; W_ = EC.Eyes([dict(p, L=G[(i + len(G) // 2) % len(G)]["L"]) for i, p in enumerate(G)], np.zeros(len(G))); assert MS.feet_of(MS.put_down(MS.asked(W_, E0, mine, T["walls"]))) <= .1 * MS.feet_of(D[0]), "it finds as much whatever the photos name"
        # B's numbers give B's lines, foot for foot
        n = 0
        for V in S["Vs"][:2]:
            for W0, T_, N_, xs in S["walls"]:
                a, b = EC.wall_lines(V, W0, T_, N_, xs), MS.wall_lines(V, W0, T_, N_, xs, EC.WALL, EC.WALL, EC.STEEP); assert len(a) == len(b) and all(p[0] == q[0] and np.array_equal(p[1], q[1]) for p, q in zip(a, b)), "the copy of B's search is not B's"; n += len(a)
        say(f"  with B's own numbers its {n} lines, foot for foot; with no depth nothing put down; the lidar and the twin have no part ({time.time() - t0:.0f} s)"); assert n >= 8


def as_kept(S, D, past, L, N, d):
    """What the owner would be shown: the file kept, every foot of one walk's lines in it, at its place, with the photos that bear it; drawn in the stroke of its own"""
    import eave_look as EL
    o = f"{d}/eave-missed-y1.json"; MS.keep(o, dict(v=1, tool="missed", of="y1", word="1 BETWEEN, 2 NOT TOLD", walks=S["ids"], void=[]), S, D, past, L); J = json.load(open(o)); one = [(i, e) for i, e in enumerate(J["edges"]) if e["kind"] == "one"]; q = [np.array(e["ends"]).mean(0) for _, e in one]; P = MS.places([v for w in D.values() for v in w]); ft = sum(np.linalg.norm(np.subtract(*np.array(e["ends"])[:, :2])) for _, e in one) / FT; on = {k for p in J["photos"] for k in p["on"]}
    assert abs(ft - N["one"]["put"]) < .1 and all(np.linalg.norm(P - v, axis=1).min() < .6 * FT for v in q) and all(e["points"] >= MS.ENOUGH and e["why"] and e["photos"] >= 1 for _, e in one) and sum(i in on for i, _ in one) >= .9 * len(one), (ft, N["one"]["put"], len(one), sum(i in on for i, _ in one)); log = []; EL.main(["draw", o, f"{d}/look"], log.append); K = [x for w in os.listdir(f"{d}/look") for p in json.load(open(f"{d}/look/{w}/edgelook-missed.json"))["photos"] for x in p["shapes"]]; assert sum(x["kind"] == "cable" and "no piece" not in x["say"] for x in K) >= len(one) and "placed" in {x["kind"] for x in K} and not any("key-" in v for v in log), log


def test_place(say, loud):
    """40 photos of each walk from one place, turning"""
    t0 = time.time(); n = 0; feet = []
    for seed in (63,):
        Y = yard("mid", seed)
        for w in range(4):
            G = walked(Y, seed + 1000 + 37 * w, 1000 * w, SEEN[w], OFF[w], n=40, tour=.012, up=.6, still=True); K, E = lines_of(G, 0); V = EC.Eyes(G, np.zeros(len(G))); D = MS.put_down(MS.asked(V, E[E[:, EE.UND] <= 1], [x for _, x in K], EC.walls_asked(held("mid", seed))[0])); feet.append(MS.feet_of(D)); n += 1
    say(f"  40 photos from one place, {n} walks: {feet} ft put down ({time.time() - t0:.0f} s)"); assert sum(feet) < 5 * n, feet


def test_deck(say, loud):
    """A deck 9 ft up along two walls, and depth points planted along every line one walk's names show there: a deck's foot is told apart, though it has all the points it wants"""
    t0 = time.time(); Y, Gs, _, _ = CY.made_up("deck", 5, pics=False); W = CY.walls_given(5); foot = lambda P, n: (np.abs(n[1]) > .5) & (P[:, 2] < 9.6 * FT) & (np.abs(P[:, 0] + 2 * FT) < 14.5 * FT); told = counted = 0  # noqa: E731
    for G in Gs[:2]:
        V = EC.Eyes(G, np.zeros(len(G))); R = MS.asked(V, NONE, [], W); E = [NONE]
        for i, r in enumerate(R):
            for p in range(4):
                e = np.zeros((len(r["P"]), EE.K_)); e[:, EE.P_] = p; e[:, EE.X_] = r["P"]; E.append(e)
        for r in R:
            r.update(MS.leaned_on(r["P"], r["d"], np.concatenate(E), []))
        assert all(r["dp"] >= 4 for r in R); D = MS.put_down(R); told += sum(int(foot(r["P"], r["N"]).sum()) for r in R if r["past"] == 6 and r["ft"] >= MS.FEW); counted += sum(int(foot(r["P"][m], r["N"]).sum()) for r, m in D)
    say(f"  a deck: {told} ft of its foot told apart, {counted} counted ({time.time() - t0:.0f} s)"); assert told >= 15 and counted == 0, "a deck's foot is counted as a roof's edge, or the test shows none"


# ---------------------------------------------------------------- corners

def laid(a, b, n, known, feet=None, w=0, borne=True, m=0):
    """A laid line as part 2 has it"""
    x = WYY.line_of(a, b, n, known); f = np.array(sorted({*known, *(feet or known)})); return dict(w=w, x=x, f=f, kn=np.isin(f, x["feet"]), borne=borne, m=m)


def test_corner(say, loud):
    """An eave 40 ft long, 9 ft up, that faces south; at its east end the gable's two rakes, which rise north to a peak and fall again"""
    p = .5; E, N, P = (20.8, -1.5, 9.), (20.8, 29.5, 9.), (20.8, 14., 9. + 15.5 * p); eave = laid((-20.8, -1.5, 9.), E, (0, -1), range(20, 28), range(20, 56)); up = laid(E, P, (1, 0), range(1, 8), range(-6, 30)); down = laid(P, N, (1, 0), range(9, 16), range(3, 17), w=1); took = lambda A, S: set(A["f"][MS.cut_at(A, S)[0]].tolist())  # noqa: E731
    long = np.linalg.norm(np.subtract(P, E)); S = [eave, up, down]; a, b = took(eave, S), took(up, S); assert a == set(range(43, 56)), a      # (the eave ends 41.6 ft along; a foot more stands)
    assert {f for f in b if f > 9} == {f for f in range(30) if f + .5 > long + 1} and {f for f in b if f < 1} == {f for f in range(-6, 0) if f + .5 < -1}, b      # (its peak above, the eave below)
    assert took(eave, [eave, dict(up, borne=False), down]) == set() == took(eave, [eave]), "a line that is not borne, or none, stops one"
    assert took(eave, [eave, laid(E, P, (1, 0), range(14, 17))]) == set(), "a rake with no foot within 12 ft of the place stops the eave"
    assert took(laid((-20.8, -1.5, 9.), E, (0, -1), range(20, 45), range(20, 56)), S) == set(), "a corner under the known part takes what lies past it"      # (the depth itself holds the edge there: the place is not past its known part)
    for off in range(0, 30, 3):              # known feet are never touched, wherever the corner falls
        A = laid((-20.8, -1.5, 9.), E, (0, -1), range(off + 10, off + 20), range(0, 60)); assert not took(A, [A, up, down]) & set(A["x"]["feet"])
    # the eave runs on over a porch's roof: its side rakes lie well under the eave, or its roof is nearly flat, or they lean the other way about in a plane beside
    porch = lambda z, s: laid((0, 0, z), (0, -8, z - 8 * s), (-1, 0), range(1, 8)); A = laid((-20.8, -1.5, 9.), E, (0, -1), range(2, 10), range(2, 41))  # noqa: E731
    assert took(A, [A, porch(7.2, .4)]) == set() == took(A, [A, porch(8.6, .1)]), "an eave that runs on over a porch's roof is stopped"
    close = took(A, [A, porch(8.7, .3)]); assert close, "6.88 (3) has changed: a steep porch roof a foot and less under the eave did stop it"      # (what the rule cannot tell from a gable; said in 6.88 AS BUILT)
    assert took(laid(E, P, (1, 0), range(1, 8), range(1, 30)), [laid((20.8, 14, 9.), (20.8, 30, 20.), (1, 0), range(2, 9))]) == set(), "two rakes that do not meet, or lean the same way, are a peak"
    # through the part itself: the state of a run whose eave was carried on past its gable, another walk's gable there
    Y = dict(zip("QE", EE.house(-20, 0, 40, 28, 8.4, 1.5, 1., .45)), T=np.zeros((0, 5))); (a, b, _, n), g = Y["E"][0], [e for e in Y["E"] if e[2] == "rake" and e[3][0] > 0]; Gs = [WYY.row(Y, 40, -11, 14, n=16, x=(-24, 24)), WYY.row(Y, 41, -14, 12, n=16, x=(-24, 24))]; K = [(0, WYY.line_of(a / FT, b / FT, n, range(24, 32)))] + [(1, WYY.line_of(*(np.array(v) / FT for v in e[:2]), e[3], range(1, 9))) for e in g[:2]]; S = state(Gs, K, [NONE, NONE], WYY.wall_at((1, 0), (0, -1), (-20, 0), np.arange(40) + .5, 8.)); y = S["R"][0]; end = int(round(np.linalg.norm(b - a) / FT)); more = [f for f in range(end, end + 12)]; S["R"][0] = dict(y, f=sorted({*y["f"], *more}), borne=True); [r.update(borne=True) for r in S["R"][1:]]
    C, _ = EE.footing([(w, True, [dict(x, feet=y["f"], P=EC.points(x, y["f"]), on=np.zeros(len(y["f"]), bool))]) for (w, x), y in zip(S["K"], S["R"]) if y["f"]]); new = np.ones(len(C["Q"]), bool); hit = [(w, x, y) for (w, x), y in zip(S["K"], S["R"]) if y["f"]]; S.update(C=C, new=new, c1=EE.once(C, new), hit=hit, tag=[(m, f) for m, (_, _, y) in enumerate(hit) for f in y["f"]]); log = []; r, past, L = MS.part_2(S, log.append); s = clean(log); [loud("    " + v) for v in log]; assert 0 in past and r["taken"] >= 10 and set(L[0]["f"][past[0][0]].tolist()) == {f for f in more if f >= end + 1} and "an eave and a gable that meet" in s, (r, past, log)
    # A FALSE CORNER: a steep porch roof stops an eave whose farther part another walk measured. That line has to speak against the stop, though its feet are not in A's count; and a foot that a line which goes on carries too is not taken
    def told(*X):
        was = MS.lines_laid; K = [(v["w"], v["x"]) for v in X]; R = [dict(f=v["f"][~v["kn"]].tolist(), borne=True) for v in X]; F, _ = EE.footing([(w, True, [x]) for w, x in K]); hit = [(w, x, y) for (w, x), y in zip(K, R) if y["f"]]; C, _ = EE.footing([(w, True, [dict(x, feet=y["f"], P=EC.points(x, y["f"]), on=np.zeros(len(y["f"]), bool))]) for w, x, y in hit]); new = ~EC.same_edge(C, C["roof"], F, F["roof"]); MS.lines_laid = lambda _: list(X)
        try:
            return MS.part_2(dict(K=K, R=R, others=K, C=C, new=new, c1=EE.once(C, new), hit=hit, tag=[(m, f) for m, (_, _, y) in enumerate(hit) for f in y["f"]]), quiet)[0]
        finally:
            MS.lines_laid = was
    near, side = laid((-20.8, -1.5, 9.), E, (0, -1), range(2, 10), range(2, 41)), dict(porch(8.7, .3), w=1, m=2); r = told(near, laid((-20.8, -1.5, 9.), E, (0, -1), range(28, 40), w=1, m=1), side); assert r["put"] == 19 and r["taken"] <= 8 and r["by"] >= 12 and MS.rule_corner(dict(r, taken=8, hid=40, hid_taken=0))[0] == "STOP", r
    more = laid((-20.8, -1.5, 11.2), (20.8, -1.5, 11.2), (0, -1), range(2, 10), range(2, 41), w=1, m=1); r = told(near, more, side); assert r["put"] == 19 and r["taken"] == 0, r      # (2.2 ft over it: one edge by eaves.py's count of feet, and out of the porch's reach)
    MS.part_3(S, L, log.append); clean(log); say(f"  an eave stopped at its gable and a rake at its peak and at its eave, a foot past; over a porch's roof not stopped, but where that roof is steep and comes up within 18 in of the eave it is ({len(close)} ft, 6.88 AS BUILT); known feet never touched")


def test_doubt():
    q = MS.doubt([15.5], range(6)); assert abs(MS.doubt([15.5], range(6))[0] - math.sqrt(4 + (3.4641 / 6 * 13) ** 2)) < .01 and 7.5 < q[0] < 8 and 12 < MS.doubt([12.5], range(3))[0] < 14.5, q
    a, b = (0, 0, 20.), (40, 0, 20.); low = laid(np.array(a) - [0, 0, 3], np.array(b) - [0, 0, 3], (0, -1), range(10, 18), range(10, 30)); top = laid(a, b, (0, -1), range(5, 30), m=-1); near = laid((0, 5, 4.), (40, 5, 4.), (0, -1), range(5, 15), range(5, 20), m=1); S = dict(K=[(0, low["x"]), (0, near["x"])], R=[dict(f=list(range(18, 30))), dict(f=list(range(15, 20)))], others=[(1, top["x"])], every=WYY.FLAT); S["tag"] = [(m, f) for m, y in enumerate(S["R"]) for f in y["f"]]; S["c1"] = np.ones(len(S["tag"]), bool); log = []; r, words = MS.part_3(S, [low, near, top], log.append); clean(log); assert words[0][1].sum() >= 8 and not words[1][1].any() and words[1][2].sum() == 5 and not words[0][2].any() and r["under"] == words[0][1].sum() and r["ground"] == 5 and r["feet"] == 17, (r, words)
    runs = [laid(a, b, (0, -1), range(2, 6)), laid(a, b, (0, -1), range(20, 26), m=1)]; assert MS.fitted(runs)[0] == [*range(2, 6), *range(20, 26)] and MS.fitted([runs[0], top | dict(w=1)])[0] == [*range(2, 6)], "the runs of one fitted line are not one known part"


def test_rules():
    A = dict(can=15, put=20, moved=5, new=5, vs_ft=15, vs_walls=3, vs=[8, 14, 6, 12]); B = dict(taken=8, put=8, by=2, hid=40, hid_taken=2); C = MS.rule_one
    for ch, w in (({}, "CANDIDATE"), (dict(can=14, put=20, moved=20), "NOT TOLD"), (dict(new=4), "BETWEEN"), (dict(moved=5.1), "BETWEEN"), (dict(moved=10), "STOP"), (dict(put=9, moved=9), "BETWEEN"), (dict(vs_ft=14, vs=None), "BETWEEN"), (dict(vs_walls=2), "BETWEEN"), (dict(vs=[8.1, 1, 1, 1]), "BETWEEN"), (dict(put=0, new=0, moved=0), "BETWEEN")):
        assert C(A | ch)[0] == w, (ch, C(A | ch))
    assert C(A | dict(vs=[12, 20, 10, 15]), True)[0] == "CANDIDATE" and "its place not proved" in C(A | dict(vs_ft=3))[1][0]
    for ch, w in (({}, "CANDIDATE"), (dict(taken=2), "NOT TOLD"), (dict(hid=14, hid_taken=0), "NOT TOLD"), (dict(by=3), "BETWEEN"), (dict(by=4), "STOP"), (dict(taken=7, put=7, by=7), "BETWEEN"), (dict(put=16, by=7), "BETWEEN"), (dict(put=16, by=8), "STOP"), (dict(hid_taken=3), "BETWEEN"), (dict(hid_taken=4), "STOP")):
        assert MS.rule_corner(B | ch)[0] == w, (ch, MS.rule_corner(B | ch))
    T = lambda ch, cb, *o: tuple(v[0] for v in MS.rule_three([(A | c, B | b, f) for c, b, f in zip(ch, cb, (0, 0, 1))]))  # noqa: E731
    n = [{}] * 3; none = dict(can=0, put=0, new=0, moved=0, vs_ft=0, vs_walls=0, vs=None); b3 = [dict(taken=3, put=3, by=0)] * 3
    for ch, w in ((n, "CANDIDATE"), ([none] * 3, "NOT TOLD"), ([dict(new=1)] * 3, "STOP"), ([dict(new=4)] * 3, "BETWEEN"), ([dict(new=20), dict(new=0), dict(new=0)], "BETWEEN"), ([dict(new=8), dict(new=8), none], "CANDIDATE"), ([dict(moved=10)] * 3, "STOP"), ([dict(moved=6)] * 3, "BETWEEN"), ([dict(vs_ft=3)] * 3, "BETWEEN"), ([{}, dict(vs_ft=3), dict(vs_ft=3)], "CANDIDATE"), ([{}, dict(vs=[9, 9, 1, 1]), {}], "BETWEEN"), ([{}, {}, dict(vs=[9, 9, 1, 1])], "CANDIDATE")):
        assert T(ch, b3)[0] == w, (ch, w, T(ch, b3))
    for cb, w in ((b3, "CANDIDATE"), ([dict(taken=2, put=2, by=0)] * 3, "NOT TOLD"), ([dict(taken=3, put=3, by=1)] * 3, "BETWEEN"), ([dict(taken=4, put=4, by=2)] * 3, "STOP"), ([dict(taken=3, put=3, by=0, hid_taken=4)] * 3, "STOP"), ([dict(taken=3, put=3, by=0, hid=4, hid_taken=0)] * 3, "NOT TOLD"), ([dict(taken=3, put=19, by=14)] * 3, "STOP")):
        assert T(n, cb)[1] == w, (cb, w, T(n, cb))


def test_nothing(say):
    """A run with nothing to ask is NOT TOLD and no STOP: walls and no photo near them; photos and no wall; a walk that shows no line"""
    Y = dict(zip("QE", EE.house(-20, 0, 40, 28, 8.4, 1.5, 1., .45)), T=np.zeros((0, 5))); far = [WYY.row(Y, 1, 45, -30, 180, n=8), WYY.row(Y, 2, 48, -30, 180, n=8)]
    for Gs, W, must in ((far, WYY.wall_at((1, 0), (0, -1), (-10, 0), np.arange(20) + .5, 7.), None), (far, WYY.wall_at((1, 0), (0, -1), (-10, 0), np.arange(20) + .5, 3.), None), (far, WYY.wall_at((1, 0), (0, -1), (-10, 0), np.arange(20) + .5, 7.), 1)):
        S = state(Gs, [], [NONE, NONE], W, must); log = []; r, *_ = MS.judged(S, WYY.roof_grid(lambda x: 0 * x, 9.), log.append); clean(log); a, b = MS.rule_one(r["one"]), MS.rule_corner(r["corner"]); assert a[0] == b[0] == "NOT TOLD", (a, b, r)
    say("  a run with nothing to ask: NOT TOLD, and no STOP")


# ---------------------------------------------------------------- the whole run

def on_files(d, say):
    """The folder eave_edges.py's own test makes: eave_carry.py run on it and kept; then this, with the same words; then with the lidar and the twin left out; drawn; and a kept file that is not this run's"""
    kept, was = [], EE.main

    def catch(a, _):
        kept.append(a); raise WYY._Found
    EE.main = catch
    try:
        EE.on_files(d, quiet)
    except WYY._Found:
        pass
    finally:
        EE.main = was
    a = kept[0]; EV.STANDS.clear(); k = f"{d}/eave-carry-k1.json"; EC.main([a[0], k, *a[2:]], quiet); o = f"{d}/eave-missed-k1.json"

    def go(o, a, k):
        EV.STANDS.clear(); log = []; MS.main([a[0], o, *a[2:], *(["--kept", k] if k else [])], lambda s: (log.append(s), say("    " + s))); EV.STANDS.clear(); assert not os.path.exists(o + ".carry") and not os.path.exists(o + ".part"); return json.load(open(o)), clean(log)
    J, s = go(o, a, k); C = json.load(open(k)); n = J["numbers"]; assert "THE SAME SEARCH" in s and re.fullmatch(r"1 [A-Z ]+, 2 [A-Z ]+", J["word"]) and J["of"] == "k1" and all(v in s for v in ("IS THERE ANYTHING TO ASK", "AT STAKE", "THE NULLS", "A WALK HELD OUT", "each taken away whole", "TWIN'S GUTTERS", "LOOKS TOO LOW", "THE HIDDEN THIRDS", "THE DOUBT", "THE LIDAR'S ROOF EDGE", "THE RULE, this walk: 1", "THE RULE, this walk: 2")), s
    long = lambda j, *k: sum(np.linalg.norm(np.subtract(*e["ends"])) for e in j["edges"] if e["kind"] in k) / FT; assert abs(long(J, "depth") - long(C, "depth")) < .01 and abs(long(J, "carried", "between", "past") - long(C, "carried", "between")) < .01 and abs(long(J, "names") - long(C, "names")) < .01, "what 6.85 has is not all there"  # noqa: E731
    assert set(e["kind"] for e in J["edges"]) <= {"depth", "carried", "between", "names", "past", "one"} and all(max(p["on"]) < len(J["edges"]) and p["on"] for p in J["photos"]); say(f"    numbers {n['one']}")
    # the lidar and the twin left out: the same lines; the kept run is not asked to have had them
    b = list(a)
    for w in ("--roofs", "--twin"):
        i = b.index(w); del b[i:i + 3]
    J2, s = go(f"{d}/bare.json", b, k); assert J2["edges"] == J["edges"] and J2["word"] == J["word"], "without the lidar and the twin other lines were found"
    q = dict(C, edges=C["edges"][1:]); json.dump(q, open(f"{d}/eave-carry-other.json", "w")); J3, s = go(f"{d}/other.json", b, f"{d}/eave-carry-other.json"); assert J3["word"] == "NO WORD" and "DID NOT COME OUT AGAIN" in s and "THE RULE, " not in s, s
    # drawn
    import eave_look as EL
    q = []; EL.main(["draw", o, f"{d}/look"], q.append); D = [json.load(open(f"{d}/look/{w}/edgelook-missed.json")) for w in os.listdir(f"{d}/look")]; assert D and all(v["tool"] == "missed" and v["photos"] for v in D) and not any("key-" in v for v in q), q
    # the three together: read from kept files, and no word when one of them has none
    for i in (2, 3):
        json.dump(dict(J, of=f"k{i}"), open(f"{d}/eave-missed-k{i}.json", "w"))
    q = []; w = MS.three([o, f"{d}/eave-missed-k2.json", f"{d}/eave-missed-k3.json"], q.append); assert w and "THE THREE TOGETHER" in q[-1] and MS.three([o, f"{d}/eave-missed-k2.json", f"{d}/other.json"], q.append) is None and "NO WORD" in q[-1], q
    # no names and no depth: that search is VOID, and so is this
    i = [j for j, v in enumerate(b) if v == "--walk"]; e = list(b)
    for w in i:
        e[w + 3] = "-"; [os.remove(f) for f in __import__("glob").glob(f"{b[w + 1]}/*.yk")]
    EV.STANDS.clear(); log = []; MS.main([e[0], f"{d}/void.json", *e[2:], "--kept", k], log.append); EV.STANDS.clear(); assert json.load(open(f"{d}/void.json"))["word"] == "VOID" and "VOID" in "".join(log) and "STOP" not in "".join(log).replace("no STOP", "") and not os.path.exists(f"{d}/void.json.carry"), log


def part(name, say, loud):
    t0 = time.time()
    if ":" in name:
        test_yard(name, say, loud)
    elif name == "small":
        test_rules(); test_doubt(); test_corner(say, loud); test_nothing(say); test_deck(say, loud); test_place(say, loud)
    elif name == "files":
        with tempfile.TemporaryDirectory(prefix="missed-") as d:
            on_files(d, loud)
        say(f"  the whole run on files: every edge of 6.85's again; the lidar and the twin left out, the same lines; another run's file, no word; drawn; the three together ({time.time() - t0:.0f} s)")
    else:
        raise SystemExit(f"no part {name}")


def selftest(which="", *some, say=EE.say):
    loud = say if "loud" in (which, *some) else quiet
    if which == "part":
        return part(some[0], say, loud)
    t0 = time.time(); cores = os.cpu_count() or 2; n = min(int(os.environ.get("MISSED_BESIDE", max(1, cores // 2))), 4); todo = [*FRESH, "files", "small"]; now, bad, env = [], [], dict(os.environ, NUMBA_NUM_THREADS=str(max(1, cores // n)), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"); here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eave_missed.py")
    try:
        while todo or now:
            while todo and len(now) < n:
                a = todo.pop(0); now.append((a, subprocess.Popen([sys.executable, "-I", here, "--selftest", "part", a, *(["loud"] if loud is say else [])], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)))
            a, p = now.pop(0); out = p.communicate()[0]; [say(v) for v in out.splitlines()]; bad += [a] if p.returncode else []
    finally:
        [p.kill() for _, p in now]
    assert not bad, f"these parts failed: {bad}"; say(f"eave_missed: ok ({time.time() - t0:.0f} s)")
