"""
TREE TRUNKS BY THE PHOTOS' OWN UPRIGHT STRIPES (core session, 2026-12-28; docs/TWIN-TUNING.md 6.86, whose rule is frozen: no number of it is a word here.)

trunk_probe.py, trunk_blind.py and trunk_why.py asked the phone's raw depth, which on the wooded lot has nothing on most trunks. Here no depth is asked: a trunk is an upright stripe in a photo, the phone's turn is
known, so a stripe is a bearing and an angle of width. Bearings of one trunk from many places meet at one spot, and its thickness comes out the same at every distance.

    python -I scan/tools/trunk_stripes.py run <out.json> --walk <raw> <photos> <mended grids | ->.. [--twin <clean.npz> <twin-map.json>] [--tapped <raw> <photos>] [--draw <folder> <run>] [--jobs <n>]
    python -I scan/tools/trunk_stripes.py --selftest [--jobs <n>]      (on trunk_woods.py's made-up woods: some 30 minutes on one core)

The finder itself (photos' edges and stripes, the vote, the nulls, the walk asked) is trunk_vote.py. Here: photos_of, a walk's laid photos in SPELLS of 12, inside one the phone's own path, the spell set on the map by its middle photo; judge and rule, (3) and (4),
and nothing else decides; then what is told beside, the drawings and the self-test.
The grids are asked beside, in no rule. No lidar is read; the twin and the owner's taps only judge, and nothing is dropped: what stands along the walk's own line, or is named part of a building, a fence or a deck, is told apart.
THE BOX DRAWN (edges.html, tool=trunks) stands where the photos taken with that one put it, up to 9 in from where all of them together do.
Inside, all is in feet on the map; r rows are the camera's right, down and forward there. The log: counts, shares and inches. The out file holds places: private.
"""
import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import eaves as EV  # noqa: E402
import edges as ED  # noqa: E402
import photo_ties as PT  # noqa: E402
import trunk_probe as T  # noqa: E402
import trunk_vote as TV  # noqa: E402
from trunk_vote import (_G, AXIS, BARS, CAP, FAR, GAP, LEAST, NULLS, RB, SPELL, TB, TI, Asker, bar_of, by_chance, chance, foot_of, ground_cells, grouped, look, many, onto, over, read_one, spells_in, told)  # noqa: E402

FT, wrap, say = T.FT, T.wrap, T.say
SHOWN, PASSED, ASKED, AWAY, CLEAR = 6., -4., 8, 5., 2.   # (3)
APART = ("building", "wall", "window", "fence", "deck", "stairs", "pergola"); SAME = {"house": "building", "shed": "building", "evergreen": "tree", "tree or evergreen": "tree"}      # step 6; evergreen is a tree to the rule
pc = lambda x: "none asked" if x is None or not np.isfinite(x) else f"{100 * x:.0f}%"  # noqa: E731
cut = lambda v, d=0, q=(20, 50, 80): " / ".join(f"{x:.{d}f}" for x in np.percentile(np.asarray(v, float), q)) if len(v) else "-"  # noqa: E731


# ---------------------------------------------------------------- step 1: photos and spells

def spells_of(t, part):
    """Photos in order of time -> their numbers in runs of 12, none over a loss of tracking or a gap of 5 s"""
    out = []
    for i in np.argsort(t, kind="stable"):
        if out and len(out[-1]) < SPELL and part[out[-1][-1]] == part[i] and t[i] - t[out[-1][-1]] <= GAP:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def photos_of(raw, photos, own=False):
    """A walk's photos as they are laid (own: in the walk's own frame, no laying asked) -> dict(id, P: [dict(c ft, r, t, lens, wh, file, spell)], of: photos there)"""
    W = PT.read_walk(raw, photos, "-", dict(PT.KNOBS, step=0., longer=ED.LENS["bend"][0])); n = len(W["t"]); P = []
    if not n:
        return dict(id=W["id"], P=[], of=0)
    if own:
        W |= dict(place=W["C"], turn=np.zeros(n), size=np.ones(n))
    ok = np.flatnonzero(np.isfinite(W["place"]).all(1) & np.isfinite(W["turn"]) & (own or EV.laid_at(raw, W["t"]))); part = np.searchsorted(np.sort(W["bounds"]), W["t"])
    for k, g in enumerate(spells_of(W["t"][ok], part[ok])):
        g = ok[g]; m = g[len(g) // 2]; a, s = W["turn"][m], W["size"][m]; Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
        P += [dict(c=(W["place"][m] + s * Z @ (W["C"][i] - W["C"][m])) / FT, r=(Z @ W["R"][i]).T, t=float(W["t"][i]), lens=W["lens"][i], wh=W["wh"][i], file=W["jobs"][i][0], spell=k) for i in g]
    return dict(id=W["id"], P=P, of=n)


# ---------------------------------------------------------------- (3): a walk that had no part in it

def moved(u, others):
    """The eight places 5 ft off, but those within 2 ft of something found or known"""
    return [v for v in T.ring(np.asarray(u, float), AWAY, np.zeros((0, 2))) if not len(others) or np.hypot(*(others - v).T).min() >= CLEAR]


def left_out(A, F, others):
    """Finds asked of a walk that had no part in them, and their moved places by the same two conditions -> [dict(at, score, moved: [(at, score)], near ft)]"""
    out = []; C = np.concatenate([s.C for s in A.S]) if A.S else np.zeros((0, 2)); may = lambda q: q[1] >= ASKED and q[2] <= AXIS  # noqa: E731
    for f in F:
        q = A.ask(f["at"], f["r"])
        if may(q):
            m = [(v, A.ask(v, f["r"])) for v in moved(f["at"], others)]; out.append(dict(at=f["at"], score=q[0], held=q[1], moved=[(v, z[0]) for v, z in m if may(z)], near=float(np.hypot(*(C - f["at"]).T).min()), find=f))
    return out


def votes(R):
    """One vote a place: finds within 2 ft of one another over the turns are one -> [(shown, passed over, moved shown, moved passed over, its askings)], each the share"""
    out, free = [], np.ones(len(R), bool); P = np.array([o["at"] for o in R]).reshape(-1, 2)
    for i in range(len(R)):
        if free[i]:
            k = np.flatnonzero(free & (np.hypot(*(P - P[i]).T) < CLEAR)); free[k] = False; q = np.array([R[j]["score"] for j in k]); m = np.array([z for j in k for _, z in R[j]["moved"]]); f = lambda v: ((v >= SHOWN).mean(), (v <= PASSED).mean()) if len(v) else (np.nan, np.nan); out.append((*f(q), *f(m), [R[j] for j in k]))  # noqa: E731
    return out


def shares(V):
    a = np.array([v[:4] for v in V], float).reshape(-1, 4); return [float(np.nanmean(a[:, j])) if np.isfinite(a[:, j]).any() else math.nan for j in range(4)]


def rule(finds, V, V24=None, known=0, trees=(0, 0)):
    """(4), and nothing else decides. finds: with all walks together; V: votes, V24: with 24 in of leeway; known: uprights that 8 photos hold; trees: of the places shown, named a tree, all -> the word, what it rests on"""
    e = 1e-9; S, X, M, Y = shares(V); n = len(V)
    if finds < LEAST:
        return ("STOP", f"{finds} finds counted with all walks together, and {known} known uprights that 8 photos hold") if known >= 6 else ("NOT TOLD", f"{finds} finds counted with all walks together, and only {known} known uprights that 8 photos hold (6 wanted): the lot had nothing to find, or nobody looked")
    if n < 8:
        return "NOT TOLD", f"{n} places could be asked of a walk left out, 8 wanted"
    if n >= 10 and S >= .45 - e and S >= 3 * M - e and X <= Y + e:
        t, a = trees; return ("GO, TRUNKS", "the places shown are named trees") if t >= 6 and 2 * t >= a else ("GO, UPRIGHTS", f"of {a} places shown {t} are named a tree (6, and half of them, wanted): shrubs and posts pass every line above")
    if S < 2 * M - e:
        if V24:
            s, _, m, _ = shares(V24)
            if s >= .45 - e and s >= 3 * m - e:
                return "STOP, THE LAYING'S", f"it closes nothing: with 24 in of leeway shown {pc(s)}, moved places {pc(m)}"
        return "STOP", "shown under twice as often as the moved places"
    return "BETWEEN", "; ".join(t for t, k in ((f"{n} places, 10 wanted", n < 10), ("shown under 45%", S < .45 - e), ("shown under 3 times the moved places", not S >= 3 * M - e), ("passed over more than the moved places", not X <= Y + e)) if k)


# ---------------------------------------------------------------- step 6: names; step 7: for the pictures

def name_at(p, u):
    """The labeller's word at a place's bearing on the band's middle line; None: no labels, or outside the picture"""
    if p.get("lab") is None:
        return None
    b = math.atan2(*(u - p["c"][:2])); q = onto(p, p["c"] + np.array([math.sin(b), math.cos(b), p["k"]])) / p["size"]; h, w = p["lab"].shape
    if not (np.isfinite(q).all() and (q >= 0).all() and (q < 1).all()):
        return None
    c = int(p["lab"][int(q[1] * h), int(q[0] * w)]); return SAME.get(_G["kinds"][c - 1], _G["kinds"][c - 1]) if c else None


def most(L):
    L = [x for x in L if x]; return max(sorted(set(L)), key=L.count) if L else None


def dress(F, S, G):
    """Each find's name, lean, foot, doubt: of its own stripes"""
    for f in F:
        A, b, N, z = [], [], [], []
        for q, p, i in f["use"]:
            ph, s = S[q].P[p], S[q].SS[i]; az = ph["m"] + s[0]; d = float(np.hypot(*(f["at"] - ph["c"][:2]))); N.append(name_at(ph, ph["c"][:2] + d * np.array([math.sin(az), math.cos(az)]))); A.append((math.cos(az), -math.sin(az))); b.append(s[2]); z.append(ph["c"][2] + d * ph["k"])
        A, b = np.array(A), np.array(b); lean = np.linalg.solve(A.T @ A + np.eye(2), A.T @ b); foot = foot_of(f["at"], G); mid = float(np.median(z)); H = np.array([h[1:] for h in f["hits"]]); off = np.hypot(*(H[:, :2] - f["at"]).T)
        f.update(name=most(N), named=sum(x is not None for x in N), lean=lean, foot=foot, mid=mid, doubt=max(4., 12 * math.sqrt(np.average(off ** 2, weights=H[:, 2] + .1)))); f["apart"] = f["name"] in APART
    return F


# ---------------------------------------------------------------- one lot

def judge(R, G, n=1, known=None, say=say):
    """A lot asked: found, each walk left out, the rule. known: how many known uprights 8 photos hold, asked once the spells are there -> all of it"""
    every = tuple(range(len(R))); got = look(R, G, n); at_ = lambda walks: np.concatenate([p["c"][None, :2] for w in walks for p in R[w]["P"]])  # noqa: E731

    def finds(walks):                                    # (near enough to be told: to a photo of these walks, never of the one left out)
        C = at_(walks); F, along = told(got["true", walks][0], C); N = [[told(got[(h, d), walks][0], C)[0] for d in range(TV.DRAWS)] for h in NULLS]; t = bar_of(F, N); up = lambda L: dress([f for f in L if t is not None and f["score"] >= t], spells_in("true", walks)[0], G); return up(F), dress([f for f in along if f["score"] >= (t or BARS[0])], spells_in("true", walks)[0], G), t, F, N  # noqa: E731
    F, along, bar, low, N = finds(every); free = [f for f in F if not f["apart"]]; O = []; S, E = spells_in("true", every); E24 = chance(S, n, 2.); wh = np.array([s.walk for s in S])
    for o in every:
        rest = tuple(w for w in every if w != o); L, al, t, _, N0 = finds(rest); k = np.flatnonzero(wh == o); mine = [S[i] for i in k]; at = np.array([f["at"] for f in L]).reshape(-1, 2); A, A24 = Asker(mine, [E[i] for i in k]), Asker(mine, [E24[i] for i in k], 2.); a = left_out(A, L, at)
        for q in a:
            q["walk"] = o; q["wide"] = A24.ask(q["at"], q["find"]["r"])[0]; q["moved_wide"] = [A24.ask(v, q["find"]["r"])[0] for v, _ in q["moved"]]; q["moved_names"] = [most([name_at(spells_in("true", rest)[0][i].P[p], v) for i, p, _ in q["find"]["use"]]) for v, _ in q["moved"]]
        O.append(dict(bar=t, finds=len(L), along=len(al), apart=sum(f["apart"] for f in L), nulls=by_chance(N0, t) if t else None, asked=a))
    A = [q for o in O for q in o["asked"] if not q["find"]["apart"]]; V = votes(A); wide = votes([q | dict(score=q["wide"], moved=[(None, x) for x in q["moved_wide"]]) for q in A]); up = [v for v in V if v[0] >= .5]; tree = sum(most([q["find"]["name"] for q in v[4]]) == "tree" for v in up)
    k = known() if known else 0; word, why = rule(len(free), V, wide, k, (tree, len(up)))
    J = dict(word=word, why=why, bar=bar, F=F, free=free, along=along, low=low, left=O, V=V, A=A, wide=wide, tree=tree, up=len(up), known=k, claim=got["true", every][1], all=got["true", every][0], nulls={t: [over(low, t), *by_chance(N, t), over(told(got["spell", every][0], at_(every))[0], t)] for t in BARS}, cap=[len(g[0]) for g in got.values()].count(CAP))
    for f in F:                                          # (for the drawing: does a walk that had no part in it show it, or look past it?)
        q = [a["score"] for a in A if np.hypot(*(a["at"] - f["at"])) < CLEAR]; f["again"] = [sum(s >= SHOWN for s in q), sum(s <= PASSED for s in q), len(q)]
    return J


def lines(R, J, say):
    """What was found, told. Counts, shares, inches"""
    P = [p for r in R for p in r["P"]]; s = shares(J["V"]); w = shares(J["wide"]); F, free = J["F"], J["free"]
    say(f"THE STRIPES: {len(P)} photos asked, {sum(p['span'] is None for p in P)} of them do not hold the band and are left out; {100 * np.mean([p['bare'] for p in P]):.0f}% had too little ground of the walks' own ahead (the level stands in); the band's middle line {cut([100 * p['k'] for p in P])} in 100 (20/50/80%). Edges a photo {cut([p['edges'] for p in P if p['span']])}, stripes {cut([len(p['s']) for p in P if p['span']])}." + " What a spell gives by chance, by how many of its 12 photos hold a place: " + ", ".join(f"{h}: {np.mean([e[h] for e in spells_in('true', range(len(R)))[1]]):+.1f}" for h in (2, 4, 8, 12)) + ".")
    say(f"WITH ALL WALKS TOGETHER: the bar {J['bar'] if J['bar'] is not None else 'none: at no score up to 100 are there 4 finds with a tenth of them at most by chance'}; {len(F)} finds, {len(free)} of them counted" + (f", told apart by name: {', '.join(f'{k} {[f['name'] for f in F].count(k)}' for k in sorted({f['name'] for f in F if f['apart']}))}" if len(F) > len(free) else "") + f"; put aside as along the walk {len(J['along'])}. By the bars, finds / turned / dealt / spells turned as one (a third null, in no rule): " + "; ".join(f"{t}: {'/'.join(f'{x:g}' for x in v)}" for t, v in J["nulls"].items()) + (f" (turned and dealt: the mean of {TV.DRAWS} draws)" if TV.DRAWS > 1 else "") + "." + (f" THE COUNT OF 400 PLACES WAS REACHED {J['cap']} times: there may be more." if J["cap"] else ""))
    if F:
        say(f"  THE FINDS: thick {cut([24 * f['r'] for f in F])} in; {cut([f['photos'] for f in F])} photos have its stripe, {cut([100 * f['photos'] / f['held'] for f in F])}% of those that hold the place; {cut([f['spells'] for f in F])} spells of {cut([f['walks'] for f in F])} walks; doubt {cut([f['doubt'] for f in F])} in; score {cut([f['score'] for f in F])} (20/50/80%). Named: " + ", ".join(f"{k or 'no name'} {[f['name'] for f in F].count(k)}" for k in sorted({f["name"] for f in F}, key=str)) + f"; no ground of the walks' own at {sum(f['foot'] is None for f in F)}.")
    say("EACH WALK LEFT OUT IN TURN, the bar / finds / nulls there / asked of it: " + "; ".join(f"{r['id']}: {o['bar'] or 'none'} / {o['finds']} / {'+'.join(f'{x:g}' for x in o['nulls']) if o['nulls'] else '-'} / {len(o['asked'])}" for r, o in zip(R, J["left"])) + f". {len(J['V'])} places. SHOWN {pc(s[0])}, moved places {pc(s[2])}; PASSED OVER {pc(s[1])}, moved places {pc(s[3])}. With 24 in of leeway shown {pc(w[0])}, moved {pc(w[2])}.")
    part = lambda A: (lambda v, n: f"shown {pc(v[0])}, moved {pc(v[2])}, passed over {pc(v[1])}, moved {pc(v[3])} ({n})" if n else "none asked")(shares(votes(A)), len(votes(A)))  # noqa: E731
    say("  BY THE WALK LEFT OUT: " + "; ".join(f"{r['id']} {part([a for a in J['A'] if a['walk'] == i])}" for i, r in enumerate(R)) + "."); say("  BY HOW NEAR IT CAME: " + "; ".join(f"{a:g} to {b:g} ft {part([q for q in J['A'] if a <= q['near'] < b])}" for a, b in ((0, 6.5), (6.5, 13), (13, 20), (20, 45))) + ". THOSE TOLD APART BY NAME: " + part([q for o in J["left"] for q in o["asked"] if q["find"]["apart"]]) + ".")
    m = [x for a in J["A"] for x in a["moved_names"] if x]; n = [a["find"]["name"] for a in J["A"] if a["find"]["name"]]; say(f"  NAMES: of {J['up']} places shown {J['tree']} are named tree or evergreen by most photos. Of the askings with a name {pc(np.mean([x == 'tree' for x in n]) if n else None)}, and of their MOVED places {pc(np.mean([x == 'tree' for x in m]) if m else None)}: in a wood the name may say no more than what stands behind.")


# ---------------------------------------------------------------- (5): beside, in no rule

def cheap(what, K, askers, say):
    """Are the KNOWN uprights shown at all? Each walk asked of each, any thickness, 21 in of leeway, against 5 ft beside. K (n, 2) ft -> how many 8 photos hold"""
    A, M, held = [], [], np.zeros(len(K), int)
    for i, u in enumerate(K):
        for a in askers:
            q = a.ask(u); held[i] += q[1]
            if q[1] >= LEAST and q[2] <= AXIS:
                A.append(q[:2]); M += [z[:2] for z in (a.ask(v) for v in moved(u, np.delete(K, i, 0))) if z[1] >= LEAST and z[2] <= AXIS]
    f = lambda L, a, b: (lambda v: f"{pc(np.mean(v) if v else None)}")([s >= SHOWN for s, h in L if a <= h < b])  # noqa: E731
    say(f"ARE THE KNOWN UPRIGHTS SHOWN? {what}: {len(K)}, {(held >= ASKED).sum()} of them held by 8 photos or more; {len(A)} askings. By how many photos of a walk hold it, shown / 5 ft beside: " + "; ".join(f"{t} {f(A, a, b)} / {f(M, a, b)} ({sum(a <= h < b for _, h in A)})" for t, a, b in (("8 or more", 8, 1e9), ("4 to 8", 4, 8), ("8 to 16", 8, 16), ("16 or more", 16, 1e9))) + ". (Made-up woods 65 / 22; 22 / 7; 59 / 18; 81 / 32.) SHOWN NO MORE THAN BESIDE, real edges are at fault and no other number here is worth reading.")
    return int((held >= ASKED).sum())


def lost(K, J, S, E, say):
    """Where the twin's uprights are lost, step by step"""
    A = Asker(S, E); P = np.array([f["at"] for f in J["F"]]).reshape(-1, 2); near = np.array([np.hypot(*(P - u).T).min() if len(P) else 99. for u in K]); why = []; used = [c >= 0 for c in J["claim"]]
    for u in K[near > 1]:
        s, held, ax, ph, r = A.ask(u)
        if held < LEAST or ph < LEAST or J["bar"] is None or s < J["bar"] or ax > AXIS:
            why.append("too few photos hold it" if held < LEAST else "no stripe there" if ph < LEAST else "under the bar" if J["bar"] is None or s < J["bar"] else "the bearings do not cross"); continue
        c = [J["claim"][q][z] for q, sp in enumerate(S) for z in range(len(sp.SS)) if used[q][z] and sp.near(u) for p in [np.searchsorted(sp.SP, z, "right") - 1] for v in [u - sp.C[p]] if abs(wrap(math.atan2(*v) - sp.P[p]["m"] - sp.SS[z, 0])) < TB + TI / max(1., np.hypot(*v))]
        why.append(f"claimed by another place, {np.hypot(*(J['all'][max(set(c), key=c.count)]['at'] - u)):.0f} ft off" if c and A.ask(u, None, used)[0] < J["bar"] else "it would be told, at another square")
    say(f"THE TWIN'S UPRIGHTS (what the twin lacks is not known, never false): of {len(K)} counted, found within 12 in {(near <= 1).sum()}, within 3 ft {(near <= 3).sum()}. The others: " + (", ".join(f"{w} {why.count(w)}" for w in sorted(set(why))) or "none") + ".")


def depth_there(R, J, say):
    """Raw depth as a witness: does something stand at that distance, at the finds and 5 ft beside, by trunk_probe.py's own question"""
    A, M, some = [], [], 0; at = np.array([f["at"] for f in J["F"]]).reshape(-1, 2)
    for r in R:
        d = T.read(*r["dirs"], False); some += not isinstance(d, str)
        for u in at if not isinstance(d, str) else []:
            for L, places in ((A, [u]), (M, moved(u, at))):
                for v in places:
                    a = T.put(d["G"], v * FT, d["ground"])[0]
                    if isinstance(a, dict):
                        L.append((a["shown"] or a["why"] in (2, 3), a["why"] == 0))
    f = lambda L: f"{pc(np.mean([a for a, _ in L]) if L else None)} of {len(L)} askings ({pc(np.mean([b for _, b in L]) if L else None)} with no cells on it)"  # noqa: E731
    say(f"RAW DEPTH AT THE FINDS, of the {some} walks that have it: something stands at that distance {f(A)}; 5 ft beside {f(M)}. (6.83: 100 against 4% where there was depth, 14 against 1% on the wooded lot.)")


def old_finds(R, J, S, E, say):
    """trunks.py's own finds, each asked of every other walk as in (3)"""
    import trunk_blind as B
    L = [B.old_way(r["dirs"][0], None)[0] for r in R]; at = np.array([f["at"] / FT for F in L for f in F]).reshape(-1, 2); wh = np.array([s.walk for s in S]); A = []
    for o in range(len(R)):
        k = np.flatnonzero(wh == o); A += left_out(Asker([S[i] for i in k], [E[i] for i in k]), [dict(at=f["at"] / FT, r=float(np.clip(f["thick"] / FT / 2, RB[0], RB[-1]))) for w, F in enumerate(L) if w != o for f in F], at)
    v = shares(votes(A)); say(f"TRUNKS.PY'S OWN FINDS, asked the same way: {' / '.join(str(len(F)) for F in L)} a walk, {len(votes(A))} places asked; shown {pc(v[0])}, moved {pc(v[2])}; passed over {pc(v[1])}, moved {pc(v[3])}.")


def tapped(raw, photos, n, say):
    """The trunks the owner tapped, asked of their own walk in its own frame -> how many 8 photos hold"""
    import tune_lag as TL
    r = photos_of(raw, photos, True); a = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 24 * 6].reshape(-1, 6) for p in TL._parts(raw, "cloud", "bin")]; a = np.concatenate(a).astype(float) if a else np.zeros((0, 6)); a = a[np.isfinite(a).all(1)]; a = a[np.abs(a[:, 3] - a[:, 5]) < .12]; was = {k: _G.get(k) for k in ("ground", "kinds")}
    _G.update(ground=ground_cells([np.c_[a[:, 2], -a[:, 4], a[:, 3]] / FT]), kinds=None); P = [p for p in many(read_one, r["P"], n) if p]; _G.update(was); S = grouped(P, 0); Q = np.array([p for p in json.load(open(os.path.join(raw, "owner-trunks.json")))["trunks"] if len(p) == 3], float).reshape(-1, 3)
    return cheap("the owner's tapped ones, in their own walk", np.c_[Q[:, 0], -Q[:, 2]] / FT, [Asker(S, chance(S, n, 1.75), 1.75)], say) if S else 0


# ---------------------------------------------------------------- on the walks' own photos

def boxes(p, u, f, G):
    """A find standing at u, as photo p sees it: from the ground (else 3 ft under the band's middle line) to 7 ft over it -> the pieces of its outline inside the picture, 0 to 1"""
    z0 = f["foot"] if f["foot"] is not None else f["mid"] - 3; h = np.linspace(0, 7, 25) + z0; v = u - p["c"][:2]; s = np.array([v[1], -v[0]]) / np.hypot(*v) * f["r"]; m = u + f["lean"] * (h - f["mid"])[:, None]; q = onto(p, np.concatenate([np.c_[m - s, h], np.c_[m + s, h][::-1], np.c_[m - s, h][:1]])) / p["size"]; ok = np.isfinite(q).all(1) & (q >= 0).all(1) & (q <= 1).all(1)
    if ok.all():
        return [q[[0, 24, 25, 49, 0]].tolist()]
    c = np.flatnonzero(~ok); return [q[[m_[0], *(k for k in m_[1:-1] if k in (24, 25, 49)), m_[-1]]].tolist() for m_ in np.split(np.arange(len(q)), np.unique(np.r_[c, c + 1])) if len(m_) > 1 and ok[m_[0]]]


def draw(R, J, G, folder, run_, say):
    """Every find on each walk's own photos (edges_look.py's shape): each from its best look, then the photos that show most, and one in four with none"""
    import edges_look as EL
    S, _ = spells_in("true", range(len(R))); own = {(id(S[q].P[p]), j) for j, f in enumerate(J["F"]) for q, p, _ in f["use"]}; spot = {(q, j): np.array(h) for j, f in enumerate(J["F"]) for q, *h, _ in f["hits"]}; of = {id(p): q for q, s in enumerate(S) for p in s.P}
    for r in R:
        P, shape = r["P"], []
        for p in P:
            L = []
            for j, f in enumerate(J["F"]):
                u = spot.get((of.get(id(p)), j), f["at"]) if (id(p), j) in own else f["at"]; d = float(np.hypot(*(u - p["c"][:2])))
                if 2 < d < FAR:
                    L += [(j, d, (id(p), j) in own, q) for q in boxes(p, u, f, G)]
            shape.append(L)
        worth = np.array([sum((1. if o else .1) / max(6., d) for _, d, o, _ in L) for L in shape]); t = np.array([p["t"] for p in P]); got = []
        for j in range(len(J["F"])):
            k = max((i for i, L in enumerate(shape) if any(a == j and o for a, _, o, _ in L)), key=lambda i: worth[i], default=None)
            if k is not None and not any(any(a == j and o for a, _, o, _ in shape[g]) for g in got) and len(got) < 30:
                got.append(k)
        for w, cap in ((worth, 30), (np.array([p["edges"] * (not L) for p, L in zip(P, shape)], float), EL.MOST)):
            for k in np.argsort(-w, kind="stable"):
                if len(got) < cap and w[k] > 0 and k not in got and all(abs(t[k] - t[g]) > 3 for g in got):
                    got.append(int(k))
        photos = []
        for k in sorted(got, key=lambda k: t[k]):
            Q = []
            for j, d, o, q in shape[k]:
                f = J["F"][j]; a, b, m = f["again"]; Q.append(dict(kind=kind_of(f), pts=q, ft=round(d, 1), photos=f["photos"], say=f"something upright, about {24 * f['r']:.0f} in thick; {f['photos']} photos show it, of the {f['held']} that look its way; " + (f"found again without this one's help by {a} of the {m} walks asked, and {b} look past it" if m else "no walk that had no part in finding it could be asked") + "; " + (f"the photos' own labels call it {'a tree' if f['name'] == 'tree' else f['name']}" if f["name"] else "the photos' labels have no name for it") + ("" if o else "; this photo has no piece of it, it is drawn where it should be")))
            c = len({j for j, _, o, _ in shape[k] if o}); e = len({j for j, *_ in shape[k]}); photos.append(dict(key=os.path.basename(P[k]["file"]), t=P[k]["t"], why=f"{c} upright thing{'s' if c != 1 else ''} seen here, and {e - c} that other photos put here" if e else "nothing upright was told in this photo", shapes=Q))
        EL.write(ED, folder, "trunks", r["id"], run_, "Upright things found by the photos alone: a stripe with two upright sides, met from many places. Each box goes from the ground to 7 ft up, and stands where the photos taken with this one put it. Most trunks are NOT found this way: no box means not known, never no tree. It cannot tell a trunk from a post or a shrub's stems.", photos)
        say(f"   walk {r['id']}: {len(photos)} photos drawn, {sum(bool(p['shapes']) for p in photos)} with a find on them.")


def kind_of(f):
    a, b, m = f["again"]; return "other" if f["apart"] or b > a else "placed" if m and 2 * a >= m else "alone"


# ---------------------------------------------------------------- the run

def run(out, walks, twin=None, taps=None, folder=None, run_="", n=1, say=say):
    t0 = time.time(); R, E, D = [], [], dict(v=1, whole=False, word="VOID", walks=len(walks)); keep = lambda: json.dump(D, open(out, "w"), default=lambda x: x.tolist() if isinstance(x, np.ndarray) else x.item())  # noqa: E731
    if any(T.PROOF in str(x) for w in (*walks, taps or ()) for x in w):
        raise SystemExit(f"walk {T.PROOF} is kept for the one proof: refused")
    say("TREE TRUNKS BY THE PHOTOS' OWN UPRIGHT STRIPES (docs/TWIN-TUNING.md 6.86). No depth, no lidar and no twin finds, drops, moves or names anything."); _G["kinds"] = None
    for d in (d for w in walks for d in (w[1], w[0])):
        if _G["kinds"] is None and os.path.exists(os.path.join(d, "yard-kinds.json")):
            k = json.load(open(os.path.join(d, "yard-kinds.json"))); _G["kinds"] = k.get("kinds") if isinstance(k, dict) else k
    for w in walks:
        try:
            r = photos_of(*w[:2])
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            say(f"  walk {os.path.basename(os.path.normpath(w[0]))}: VOID, could not be read ({type(e).__name__})."); continue
        if not r["P"]:
            say(f"  walk {r['id']}: VOID, none of its {r['of']} photos is laid."); continue
        import sky_open
        e = sky_open.own_ground(w[0]); E.append(None if e is None else np.stack(e, 1) / FT); R.append(r | dict(dirs=w))
    D["void"] = len(walks) - len(R)

    def void():
        say(f"THE RULE: VOID. {len(R)} laid walks, and each find is to be asked of a walk that had no part in it: nothing is told, and it is no STOP."); keep(); return D
    if len(R) < 2:
        return void()
    G = _G["ground"] = ground_cells(E)
    for r in R:
        m = len(r["P"]); r["P"] = [p for p in many(read_one, r["P"], n) if p]; say(f"  walk {r['id']}: {len(r['P'])} photos laid and read, of {r['of']} ({m - len(r['P'])} could not be read); {sum(p.get('lab') is not None for p in r['P'])} with the yard labeller's names.")
    R = [r for r in R if r["P"]]; D["void"] = len(walks) - len(R); K = []
    if len(R) < 2:
        return void()

    def beside(what, f, *a):
        try:
            return f(*a)
        except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError, ImportError, SystemExit) as e:
            say(f"{what} COULD NOT BE TOLD ({e if isinstance(e, SystemExit) else type(e).__name__}): the rest stands."); D["partly"] = True; return 0

    def known():                                         # (first of all that is told: if these are not shown nothing else is worth reading)
        k = 0
        if twin:
            P, two, *_ = T.uprights(*twin); K.append(P[two] / FT); S, _ = spells_in("true", range(len(R))); e = chance(S, n, 1.75); w = np.array([s.walk for s in S]); k += cheap("the twin's, by two passes", K[0], [Asker([S[i] for i in np.flatnonzero(w == o)], [e[i] for i in np.flatnonzero(w == o)], 1.75) for o in range(len(R))], say)
        return k + (beside("THE TAPPED TRUNKS", tapped, *taps[:2], n, say) if taps else 0)
    J = judge(R, G, n, lambda: beside("THE KNOWN UPRIGHTS", known), say); s = shares(J["V"]); lines(R, J, say); S, C = spells_in("true", range(len(R))); D.update(word=J["word"], why=J["why"], bar=J["bar"], places=len(J["V"]), shown=s[0], passed=s[1], moved=s[2], moved_passed=s[3], known=J["known"], ids=[r["id"] for r in R], nulls=J["nulls"], finds=[{k: v for k, v in f.items() if k != "use"} | dict(at=f["at"] * FT, shows=[[int(q), os.path.basename(S[q].P[p]["file"]), *S[q].SS[i]] for q, p, i in f["use"]]) for f in J["F"]], left=[{k: v for k, v in o.items() if k != "asked"} | dict(asked=[dict(at=a["at"] * FT, score=a["score"], moved=[(v * FT, z) for v, z in a["moved"]], near=a["near"]) for a in o["asked"]]) for o in J["left"]]); keep()
    if K:
        beside("WHERE THE TWIN'S ARE LOST", lost, K[0], J, S, C, say)
    beside("THE RAW DEPTH", depth_there, R, J, say); beside("TRUNKS.PY'S FINDS", old_finds, R, J, S, C, say)
    if folder:
        beside("THE DRAWINGS", draw, R, J, G, folder, run_, say)
    D["whole"] = not D.pop("partly", False); keep(); say("--------------------------------------------------------------"); say(f"THE RULE: {J['word']}: {J['why']}. {len(J['V'])} places asked (GO 10, STOP 8). Shown {pc(s[0])}, moved {pc(s[2])} (GO 45% and 3 times the moved; STOP under twice). Passed over {pc(s[1])}, moved {pc(s[3])} (GO no more than the moved). {len(R)} walks, {D['void']} VOID. {time.time() - t0:.0f} s.")
    say("WHAT IT MEANS: " + ("the finds are drawn on the photos and the owner looks first; only then may a layer be designed, off by a switch." if J["word"][:2] == "GO" else "stripes by these edges in photos kept one a second are closed; the video's frames, a taught outline of stems and more walks are not." if J["word"] == "STOP" else "no layer." + (" The owner sees the drawings; one cure may be written, for the cause told above." if J["word"] == "BETWEEN" else "")) + " What is not found is NOT KNOWN, never no tree."); return D


# ---------------------------------------------------------------- the self-test

def _ready(q, n):
    """A made-up wood's walks as `run` has them: its photos read, the slope from the walks' own ground"""
    import trunk_woods as W
    G = _G["ground"] = ground_cells(q[2]); _G["kinds"] = W.KINDS; R = []
    for w, L in enumerate(q[1]):
        P = [dict(L[i], spell=k, L=np.array([W.F, W.F, W.CX, W.CY]), lab=L[i]["lab"] + 1, file=f"key-{i:04d}.jpg") for k, g in enumerate(spells_of(np.array([p["t"] for p in L]), np.zeros(len(L)))) for i in g]; R.append(dict(id=str(w + 1), of=len(L), P=many(read_one, P, n)))
    return R, G


def _against(q, J):
    """What is found, set against the wood -> finds, how many on a stem, trunks found of those that 4 photos show"""
    import trunk_woods as W
    D, t = q[0], q[0]["true"]; K = W.known(D, q[1]); d = [np.hypot(*(t[:, :2] - f["at"]).T) for f in J["F"]] if len(t) else []; hit = {int(x.argmin()) for x in d if x.min() < 1.25}; k = W.kinds(D, [f["at"] for f in J["F"]]); return len(J["F"]), int((k == 0).sum()), sum(bool(K[i]) for i in hit), int(K.sum())


def _filed(n):
    """Walks as the store has them, read by `run`: each turned, moved, up to 4% smaller and raised in a frame of its own, and laid on the map; the same walks in other frames; then with nothing beside them"""
    import tempfile
    import trunk_woods as W
    rng = np.random.default_rng(4); q = W.grow(12, 26, 3, laps=1, depth=True, each=lambda f, j: many(f, j, n)); quiet = lambda *a: None; k = np.flatnonzero(W.known(q[0], q[1]))[:14]; U = q[0]["true"][k]; U = np.c_[U[:, :2], U[:, 2]] * FT; assert len(U) >= 13, len(U)  # noqa: E731
    with tempfile.TemporaryDirectory() as D:
        def lot(name, turn, shift, size, rise):          # (how each walk lies in its own frame; where it stands on the map is the same)
            on = lambda x: FT * np.asarray(x); os.makedirs(f"{D}/{name}"); out = []  # noqa: E731
            for w, L in enumerate(q[1]):
                a, at = T._files(f"{D}/{name}/{w + 11}", [(on(p["c"]), p["r"].T, p["g"] * FT) for p in L], turn + w, (shift[0] - w, shift[1] + 2 * w), size + .01 * w, rise + w, 0.); E = np.array([at(x) for x in on(q[2][w])]); t = rng.uniform(10, 150, len(E)); np.c_[t, .25 * (t - 10), E, E[:, 1]].astype("<f4").tofile(f"{a[0]}/cloud-0000.bin"); out.append(a)
                for i, p in enumerate(L):
                    open(f"{a[0]}/key-{i:04d}.jpg", "wb").write(p["jpg"].tobytes()); np.r_[[72, 0, 128, 0], p["lab"].ravel()].astype(np.uint8).tofile(f"{a[0]}/key-{i:04d}.yk")
                json.dump(dict(kinds=W.KINDS), open(f"{a[0]}/yard-kinds.json", "w")); json.dump(dict(v=1, trunks=[np.asarray(at(on(np.r_[u[:2] / FT, 5.]))).tolist() for u in U]), open(f"{a[0]}/owner-trunks.json", "w"))
            return out
        for d in ("a", "b"):
            os.makedirs(f"{D}/twin-{d}")
        A = lot("a", 0., (0., 0.), 1., 100.); T._twin(f"{D}/twin-a", U, np.random.default_rng(1), 1.5); loud = []; J = run(f"{D}/a.json", A, (f"{D}/twin-a/clean.npz", f"{D}/twin-a/twin-map.json"), A[0][:2], f"{D}/look", "t", n, lambda *a: loud.append(str(a[0]))); text = "\n".join(loud)
        assert J["whole"] and J["void"] == 0 and len(J["finds"]) >= 4 and J["known"] >= 12, (J["word"], len(J["finds"]), J["known"], [x for x in loud if "COULD NOT" in x]); assert not any(x in text for x in ("COULD NOT", "key-", "nan", "raw-")) and "RAW DEPTH AT THE FINDS, of the 3 walks" in text
        at = lambda J: np.array([f["at"] for f in J["finds"]])[:, :2] / FT; F = at(J); k = W.kinds(q[0], F); assert (k == 0).mean() >= .4, k      # (three walks of one lap are few photos: the bar sits low, and half of what is told stands on nothing; here only whether files give what the wood does)
        got, wide = [], []                                # (the boxes: on the photo's own stem, by the photo's TRUE place and turn and no code of the drawing's; its stem's tone is not asked)
        for w, L in enumerate(q[1]):
            E = json.load(open(f"{D}/look/{os.path.basename(A[w][0]).replace('raw-', '')}/edgelook-trunks.json")); assert E["tool"] == "trunks" and E["photos"]
            for p in E["photos"]:
                o = L[int(p["key"][4:8])]; X = W.truth(q[0]); d = np.hypot(*(X[:, :2] - o["C"][:2]).T)
                for x in p["shapes"]:
                    P = np.array(x["pts"]) * [W.W, W.H]
                    if "it is drawn where it should be" in x["say"] or len(P) != 5 or x["ft"] > 30:
                        continue
                    v = np.c_[X[:, :2], np.full(len(X), o["C"][2])] - o["C"]; z = v @ o["R"].T; z = z[(z[:, 2] > 1) & (np.abs(d - x["ft"]) < 4)]; z = z[:, :2] / z[:, 2:]; u = z[:, 0] * (1 + W.BEND * (z ** 2).sum(1)) * W.F + W.CX
                    if len(u):
                        got.append(np.abs(u - P[:, 0].mean()).min()); wide.append(np.ptp(P[:, 0]))
        assert len(got) > 20 and np.median(got) < 12 and np.mean(np.array(got) < np.array(wide) / 2 + 12) > .7, (len(got), np.percentile(got, (50, 80)))
        B = lot("b", 2.2, (-31., 12.), .96, 57.); K = run(f"{D}/b.json", B, None, None, None, "", n, quiet); G = at(K); off = np.array([np.hypot(*(G - u).T).min() for u in F]); assert len(G) == len(F) and off.max() < 1 / 12, (len(F), len(G), np.round(off * 12, 1))
        for w in B:                                      # nothing beside: no names, no grids, no ground of its own; and one walk's laying gone
            for f in os.listdir(w[0]):
                if f.endswith(".yk") or f in ("yard-kinds.json", "cloud-0000.bin"):
                    os.remove(f"{w[0]}/{f}")
        loud = []; K = run(f"{D}/c.json", [(*w[:2], "-") for w in B], n=n, say=lambda *a: loud.append(str(a[0]))); text = "\n".join(loud); assert K["word"] in ("NOT TOLD", "BETWEEN", "STOP", "STOP, THE LAYING'S", "GO, UPRIGHTS") and "100% had too little ground" in text and "of the 0 walks that have it" in text and "nan" not in text, text[-900:]
        for w in B[1:]:
            os.remove(f"{w[0]}/onref.json")
        assert run(f"{D}/d.json", B, n=n, say=quiet)["word"] == "VOID"
        try:
            run(f"{D}/e.json", [(f"{D}/raw-{T.PROOF}", D, "-")] * 2, say=quiet); raise AssertionError("the proof walk was read")
        except SystemExit:
            pass
    return f"{len(F)} finds from files, {(k == 0).sum()} on a stem; {len(got)} boxes drawn, their middle {cut(got)} px beside a true stem's (20/50/80%)"


def selftest(n=1, which="ADSLBFw"):
    import trunk_woods as W
    t0 = time.time(); p = dict(c=np.array([0., 0, 5]), r=np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]), L=np.array([W.F, W.F, W.CX, W.CY]), size=(W.W, W.H)); f = dict(r=.5, foot=0., mid=5., lean=np.zeros(2)); one = boxes(p, np.array([0., 12]), f, None); assert len(one) == 1 and len(one[0]) == 5
    for u in ([4., 12], [3.4, 11], [0., 5], [2., 7]):    # a box that leaves the picture keeps its sides upright: no line of it goes aslant
        assert all(min(abs(np.subtract(a, b)) * [W.W, W.H]) < 6 for q in boxes(p, np.array(u), f, None) for a, b in zip(q, q[1:])), u
    part = np.zeros(30); part[17:] = 1; t = np.arange(30.); t[25:] += 5.5; assert [len(g) for g in spells_of(t, part)] == [12, 5, 8, 5] and [len(g) for g in spells_of(t[::-1], np.zeros(30))] == [12, 12, 1, 5]      # a loss of tracking splits a spell, and so does a gap; not told in order of time: sorted
    v = lambda s, m, n, p=0., q=.1: [(s, p, m, q, [])] * n  # noqa: E731
    for want, a in (("GO, UPRIGHTS", (9, v(.5, .1, 10))), ("GO, TRUNKS", (9, v(.5, .1, 12), None, 0, (6, 12))), ("GO, UPRIGHTS", (9, v(.5, .1, 12), None, 0, (6, 13))), ("NOT TOLD", (9, v(.9, .1, 7))), ("BETWEEN", (9, v(.9, .1, 9))), ("BETWEEN", (9, v(.4, .1, 20))), ("BETWEEN", (9, v(.9, .1, 20, .2))), ("STOP", (9, v(.18, .1, 8))), ("STOP, THE LAYING'S", (9, v(.18, .1, 8), v(.6, .2, 8))), ("STOP", (3, [], None, 6)), ("NOT TOLD", (3, v(.9, .1, 20), None, 5))):
        assert rule(*a)[0] == want, (want, rule(*a))
    P = dict(A=(12, 21, 4, dict(slope=.2)), D=(8, 24, 4, {}), S=(12, 1, 3, dict(slope=.3)), L=(12, 1, 3, dict(line=14, look="ahead")), B=(12, 23, 4, dict(trunks=False)), F=(12, 6, 3, dict(trunks=False, house=False, furn=False, fence=True))); bad = []
    for c in which:
        if c == "w":
            say(f"  {_filed(n)}; {time.time() - t0:.0f} s"); continue
        a, b, w, o = P[c]; q = W.grow(a, b, w, each=lambda f, j: many(f, j, n), **o); R, G = _ready(q, n); J = judge(R, G, n); f, s, k, all_ = _against(q, J); x = shares(J["V"]); say(f"  {c}: {J['word']}, the bar {J['bar']}, {f} finds, {s} on a stem, {k} of {all_} trunks; {len(J['V'])} places, shown {pc(x[0])}, moved {pc(x[2])}, passed {pc(x[1])}, moved {pc(x[3])}; along the walk {len(J['along'])}; {time.time() - t0:.0f} s"); go = J["word"][:2] == "GO"
        assert J["bar"] is None or max(J["nulls"][J["bar"]][1:3]) <= .1 * J["nulls"][J["bar"]][0]
        if not {"A": go and k >= 12 and s >= .8 * f, "D": go and k >= 15 and s >= .8 * f, "S": _against(q, dict(F=[f for f in J["low"] if f["score"] >= 20]))[2] >= 10, "L": not go and f - s <= 3, "B": J["word"] != "GO, TRUNKS", "F": not go}[c]:
            bad.append(c)                                # (all are told before it fails: each is a condition of 6.86 (6), and one that does not hold is the frozen text's to settle, not this file's)
    if bad:
        raise SystemExit(f"trunk_stripes: DOES NOT HOLD what 6.86 (6) asks before a real photo is read, on {', '.join(bad)}")
    say(f"trunk_stripes: ok ({time.time() - t0:.0f} s)")


def main(a):
    import argparse
    if a[:1] == ["--selftest"]:
        return selftest(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 1)
    p = argparse.ArgumentParser(prog="trunk_stripes.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--twin", nargs=2); p.add_argument("--tapped", nargs=2); p.add_argument("--draw", nargs=2); p.add_argument("--jobs", type=int, default=os.cpu_count() or 1); o = p.parse_args(a)
    run(o.out, o.walk, o.twin, o.tapped, *(o.draw or (None, "")), n=o.jobs)


if __name__ == "__main__":
    main(sys.argv[1:])
