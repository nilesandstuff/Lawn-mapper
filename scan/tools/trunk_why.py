"""
WHERE THE BLIND LOOK LOSES THE UPRIGHTS THAT ARE KNOWN TO STAND (core session, 2026-12-28; docs/TWIN-TUNING.md 6.83, asked after step 2's result). A count, in no rule: nothing is found, judged or changed by it.

trunk_probe.py, told where to look, says the raw depth shows 5 of 7 known things; trunk_blind.py, told nothing, finds none of the twin's. Here every step of the blind look is counted, one after the other: for the
known uprights (the clean twin's counted ones in each laid walk, the owner's tapped ones in the walk they were tapped on) and for all the squares searched.

    python -I scan/tools/trunk_blind.py run <out.json> --walk .. --twin .. --why <counts.json> [--tapped <raw> <photos> <mended grids | ->]        (told after the frozen word, which it does not touch)
    python -I scan/tools/trunk_why.py --selftest

THE STEPS ARE THE LOOK'S OWN: trunk_blind.py's gather, together, hits, pick and walls make every number; nothing of the rule is written here a second time. What a photo shows at one place (looked) is the one
thing counted here by itself, and the self-test holds it against the look's own counts, cell for cell.
HOW IT IS COUNTED:
  - The finder wants 4 photos that pass everything. So a step ENDS a thing when it leaves fewer than 4 of its photos, and "4 photos agree" is asked of every step and once more at one thickness.
  - A known upright may be off by 12 in, as the probe's slide and the blind look's own telling of the twin have it: the best 3 in square within 12 in of it speaks for it. That flatters every step alike.
  - BUT A TRUNK WHOSE BARK GIVES NO DEPTH is then lost one step late: a square beside it does have depth, that of what stands behind, and "something stands at that distance" ends it. So what the photos have at the
    place itself is told beside that step, and the things that have no depth there are counted; the steps are told once more with no leeway; and of the cells the photos NAME a tree or a plant within 12 in of it, how
    many have no depth at all, whatever the place is off by.
  - AND A WALK LAID 18 in OR MORE BESIDE THE PLACE is lost at that same step, "seen through", with nothing wrong in the depth. So the steps are told with 24 in of leeway too, and for the place moved 5 ft, eight ways,
    with both: made up, 24 in off, 67% then have something at its distance and 3% of the moved places, where 12 in had 8%.
  - THE PROBE is asked at the same places, and each thing it could ask is told by itself: what it shows and this look loses is the question.
  - GROUND comes first, not last: the finder asks how high the ground is before it can ask anything, for it looks 1.5 to 6 ft over it.
  - TOO WIDE is the step "both sides farther" (a side as near as the thing itself); one thickness for all 4 photos is a step of its own.
  - NEAR AND FAR: the look wants its 4 photos on one side of 13 ft. That is a step of its own here ("4 of them on one side of 13 ft"), or the picture would be blamed for it.
  - FROM PLACES ENOUGH is no step of the blind look (it is the probe's: 8 photos, not all from within 3 ft). It is told beside.
  - STANDING FREE is two steps: no better find within 2 ft, and no wall, fence or deck within 2 ft.
ONE STEP LEFT OUT at a time, a loose count: how many known ones would then be found, beside how many places in all, and beside the same known places moved 5 ft. A step whose leaving out finds the moved places
as often finds everything, and is no cure. Nothing is chosen by this.
Reads no lidar. Counts, shares, inches and feet; no places. The names in the photos are the yard labeller's own words where it was asked, else the phone's own in capitals.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import trunk_blind as B  # noqa: E402
import trunk_probe as T  # noqa: E402
import photo_ties as PT  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN, HALF, STEP = T.FT, T.IN, T.HALF, B.STEP
STEPS = dict(near="4 photos or more passed it", ground="the walk has ground there", frame="it is in their pictures", band="4 of them on one side of 13 ft", clear="nothing nearer in the way (they COULD see it)", depth="they have raw depth on it", stem="something stands at that distance",
             told="their 3 s agree on that, and have depth past both edges", sides="both sides lie farther", width="4 of them at one thickness", each="each side told by 4", third="a third of those that could", apart="a find itself within 12 in of it (one 2 ft from a better one is not told)", wall="no wall, fence or deck within 2 ft")
KEYS = list(STEPS); PH, SQS = KEYS.index("each"), KEYS.index("apart")      # (the steps that photos pass, then those that squares do; the last two are the finds')
UNIT = dict(ground="ft from the nearest square with ground", frame="photos, 4 wanted", band="photos on the fuller side of 13 ft, 4 wanted", clear="photos, 4 wanted", depth="photos, 4 wanted", stem="photos, 4 wanted", told="photos, 4 wanted", sides="photos, 4 wanted", width="photos at one thickness, 4 wanted", each="photos on the poorer side, 4 wanted",
            third="% of those that could, 33 wanted", apart="in to the nearest find, 12 wanted", wall="in from a wall, a fence or a deck, 24 wanted")
LEFT = dict(ground="ground taken from the nearest square that has it", hidden="something nearer in the way does not matter", depth="one cell of depth is enough", stem="nothing need stand at that distance", untold="a side with no depth is let pass", sides="the sides are not asked", width="each photo may have its own thickness",
            four="one photo is enough", third="the share of those that could is not asked", band="near and far photos counted together", apart="a better find within 2 ft does not hide it", wall="a wall, fence or deck beside it does not matter")
VERDICT = ("no depth on it", "the depth goes through to what is behind", "something nearer than it", "it is there, both sides farther", "it is there, and a side is as near", "it is there, a side has no depth")
say = T.say
cuts = lambda v, d=0, q=(20, 50, 80): PT.cuts(v, q, d=d) if len(v) else "-"  # noqa: E731


# ---------------------------------------------------------------- the look's own counts

def words(r, raw, photos):
    """Each photo's names at its depth's cells in the labeller's own words -> q["said"], codes into the list given back; the phone's own, where the labeller was not asked, in capitals"""
    kinds, L = None, ["no name"]
    for d in (photos, raw):
        f = os.path.join(d, "yard-kinds.json")
        if kinds is None and os.path.exists(f):
            kinds = json.load(open(f)); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds
    code = lambda w: L.index(w) if w in L else (L.append(w), len(L) - 1)[1]  # noqa: E731
    for q in r["G"]:
        own = r["W"]["jobs"][q["i"]][0].rsplit(".", 1)[0]; g = EV.names_in(own, kinds, {k: code(k) for k in kinds}, None) if kinds and os.path.exists(own + ".yk") else None
        if g is not None and g.any():
            q["said"] = g[(T.CELLS[..., 1] * g.shape[0]).astype(int), (T.CELLS[..., 0] * g.shape[1]).astype(int)]
        else:
            q["said"] = None if q.get("lab") is None else np.array([code(B.SAID[k].upper()) if k else 0 for k in range(7)])[q["lab"]]
    return L


def steps_of(A, Z):
    """The look's counts -> which squares are still in after each step up to the find itself, and how many photos each has left there"""
    X = A[""]; g = np.isfinite(Z).ravel(); v = dict(near=X["passed"], ground=X["passed"], frame=X["frame"].sum(1), band=X["frame"].max(1), clear=X["could"].max(1), **{k: X["steps"][:, j].max(1) for j, k in enumerate(("depth", "stem", "told", "sides"))}, width=X["show"].max((1, 2)), each=np.minimum(np.minimum(X["left"], X["right"]), X["show"]).max((1, 2)))
    m, on = {}, np.ones(len(g), bool)
    for k in KEYS[:PH]:
        on = on & (v[k] >= T.LEAST) & (g if k == "ground" else True); m[k] = on
    m["each"], m["third"] = B.hits(X, "third").any((1, 2)), B.hits(X).any((1, 2)); s = np.where(B.hits(X, "third"), X["show"] / np.maximum(X["could"][:, None], 1), 0).max((1, 2)); v["third"] = 100 * s
    for a, b in zip(KEYS[PH - 1:], KEYS[PH:SQS]):
        assert not (m[b] & ~m[a]).any(), "a step counted here is not the look's own"
    return m, v


def finds_of(A, G, lo, n, W, skip):
    """The look once more with one step left out -> its finds, those by a wall left out unless that is the step"""
    X = G if skip == "ground" else A.get(skip, A[""]); h = B.hits(X, skip)
    if skip == "apart":
        i = np.flatnonzero(h.any((1, 2))); L = [dict(at=p) for p in lo + STEP * (np.stack([i // n[1], i % n[1]], 1) + .5)]
    else:
        L = B.pick(h, X["show"], X["could"], lo, n)
    return L if skip == "wall" else [f for f in L if not B.by_wall(f["at"], W)]


def filled(Z):
    """Ground for every square, from the nearest that has it -> that, and how far off that one is (m)"""
    from scipy.ndimage import distance_transform_edt
    if not np.isfinite(Z).any():
        return Z, np.full(Z.shape, np.inf)
    d, i = distance_transform_edt(~np.isfinite(Z), return_indices=True); return Z[tuple(i)], d * STEP


# ---------------------------------------------------------------- what each photo has at one place

def about(u, reach, lo, n):
    """The squares within reach of a place -> which (k, 2), their numbers, how far each is"""
    at = np.floor((u - lo) / STEP).astype(int); k = math.ceil(reach / STEP) + 1; g = np.stack(np.meshgrid(*(np.arange(a - k, a + k + 1) for a in at), indexing="ij"), -1).reshape(-1, 2); g = g[((g >= 0) & (g < n)).all(1)]; d = np.hypot(*(lo + STEP * (g + .5) - u).T); i = d <= reach; return g[i], g[i][:, 0] * n[1] + g[i][:, 1], d[i]


def last_step(m, s, u, reach, every, free):
    """How far the best of the squares s brings the place u -> the number in KEYS of the last step it passes; none: too few photos passed it"""
    if not len(s) or not m["near"][s].any():
        return None
    to = lambda L: min((float(np.hypot(*(f["at"] - u))) for f in L), default=99.)  # noqa: E731
    j = max(j for j, k in enumerate(KEYS[:SQS]) if m[k][s].any()); return j if j < SQS - 1 else SQS + 1 if to(free) <= reach else SQS if to(every) <= reach else j


def looked(R3, u, z, half=None, thick=None):
    """The photos that could see a place u on ground z (R3: the walk's runs), each with the look's own counts there and, for a thing of one half thickness (none given: the one that most photos show; where none shows any, the one next to the thickness known, in, or the thinnest: a wider line would take in what lies beside it), what its
    depth and its names say -> [dict(S, d, wide cell m, on: how many cells it has on the line, told; e: their distance less the thing's front, m; side: the same of both sides' cells, less its distance; verdict, name)], that half thickness"""
    got = []
    for L in R3:
        for q in L:
            if np.hypot(*(u - q["c"][:2])) < T.FAR:
                S, d, *_ = B.at_places(q, u[None], np.array([z])); q["k"] = None
                if S[0, 0] == 1:
                    got.append((q, S[0], float(d[0])))
    if not got:
        return [], half
    if half is None:
        S = np.array([s for _, s, _ in got])[:, 1:].reshape(-1, len(HALF), 6); own = (S[..., 0] >= 3) & (2 * S[..., 1] >= S[..., 0]); both = own & (S[..., 2] >= 3) & (2 * S[..., 3] >= S[..., 2]) & (S[..., 4] >= 3) & (2 * S[..., 5] >= S[..., 4]); half = HALF[max(range(len(HALF)), key=lambda k: (both[:, k].sum(), own[:, k].sum(), -abs(k - 1))) if own.any() else 0 if thick is None else int(np.abs(HALF - thick * IN / 2).argmin())]
    out = []
    for q, S, d in got:
        x = T.wrap(q["az"] - math.atan2(*(u - q["c"][:2]))) * d; y = q["c"][2] - z + d * q["up"]; up = (y > T.LOW) & (y < T.HIGH); on = up & (np.abs(x) < max(.7 * half, .5 * d * q["cell"] + .005)); F = q["F"]; side = [up & a & b for a, b in ((x > -half - T.OUT, x < -half - T.PAST), (x < half + T.OUT, x > half + T.PAST))]
        e = F[on & (F > 0)] - d + half; s = [F[m & (F > 0)] - d for m in side]; n = np.array([(np.abs(e) < T.STEM).sum(), (e >= T.STEM).sum(), (e <= -T.STEM).sum()])
        if len(e) < 3:
            v = 0
        elif 2 * n[0] < len(e):
            v = 1 if n[1] >= n[2] else 2
        else:
            t, f = [len(k) >= 3 for k in s], [len(k) >= 3 and np.mean(k > T.BEYOND) >= .5 for k in s]; v = 3 if all(f) else 4 if any(a and not b for a, b in zip(t, f)) else 5
        w = np.bincount(q["said"][on]) if q.get("said") is not None and on.any() else np.zeros(1, int); out.append(dict(S=S, d=d, cell=d * q["cell"], on=int(on.sum()), told=len(e), e=e, tree=[int((up & (np.abs(x) < 12 * IN) & t & f).sum()) for t in (np.isin(q["lab"], (2,)), ~np.isin(q["lab"], (0, 2))) for f in (F <= 0, (F > 0) & (F - d < -FT), (F > 0) & (np.abs(F - d) <= FT), F - d > FT)] if q.get("lab") is not None else [0] * 8, side=np.concatenate(s), sided=[int(m.sum()) for m in side], sides=[len(k) for k in s], far=[int((k > T.BEYOND).sum()) for k in s], verdict=v, half=float(half), name=int(w[1:].argmax() + 1) if w[1:].any() else 0 if q.get("said") is not None else -1))
    return out, float(half)


# ---------------------------------------------------------------- one lot

def lot(what, walks, K, thick, names, say=say):
    """walks: as trunk_blind.py has them; K (n, 2): the uprights known to stand; thick in, or none; names: the words of each walk's codes -> the counts, told as well"""
    lo, n = B.yard(walks); O, C, W_, ALL = [], [], [], []; SQ = (STEP / FT) ** 2; loose = {k: [0, 0, 0, 0, 0] for k in ("", *LEFT)}; far = {k: [] for k in ((12, "known"), (12, "moved"), (24, "known"), (24, "moved"))}
    for r in walks:
        Z = B.ground_of(r, lo, n); r["Z"], r["lo"] = Z, lo; ALL.append((Z, filled(Z)))
    W = B.walls(walks, lo, n)
    for w, (r, (Z, (Zf, off)), say_) in enumerate(zip(walks, ALL, names)):
        A, _ = B.gather(r, lo, n, Z, B.SKIPS, True); G = B.gather(r, lo, n, Zf)[0][""]; m, v = steps_of(A, Z); every = B.pick(B.hits(A[""]), A[""]["show"], A[""]["could"], lo, n); free = [f for f in every if not B.by_wall(f["at"], W)]
        box = A[""]["box"]; wide = m["clear"] & (A[""]["could"].sum(1) >= T.PHOTOS) & (np.hypot(box[:, 2] - box[:, 0], box[:, 3] - box[:, 1]) > T.APART); C.append([int(m[k].sum()) for k in KEYS[:SQS]] + [len(every), len(free), int(wide.sum())]); W_.append(len(r["G"])); R3 = [L for L, _ in B.runs(r)]; near = {}
        for i, u in enumerate(K):
            g, s, d = about(u, 12 * IN, lo, n); last = last_step(m, s, u, 12 * IN, every, free)
            if last is None:
                continue
            to = lambda L: min((float(np.hypot(*(f["at"] - u))) for f in L), default=99.)  # noqa: E731
            end = KEYS[last + 1] if last <= SQS else None; near[i] = 1
            for k in (12, 24):
                for what_, v_ in [("known", u)] + [("moved", x) for x in T.ring(u, T.AWAY, np.delete(K, i, 0)) if x is not None]:
                    e = last_step(m, about(v_, k * IN, lo, n)[1], v_, k * IN, every, free); far[k, what_] += [] if e is None else [e]
            still = np.flatnonzero(m[KEYS[min(last, SQS - 1)]][s]); by = v[end][s[still]] if end in v and end != "ground" else np.zeros(len(still)); b = still[np.lexsort((d[still], -by))[0]]; q = tuple(g[b]); o = dict(walk=w, thing=i, end=end, photos=[int(v[k][s].max()) for k in KEYS[:PH]], ground=bool(m["ground"][s].any()), bare=next((k for k in KEYS[:SQS] if not m[k][s[d.argmin()]]), None), wide=bool(wide[s].any())); O.append(o); a = T.put(r["G"], u, r["ground"])[0]; o["probe"] = a if isinstance(a, str) else bool(a["shown"]); had = KEYS[max(0, last)]; o["had"] = float(v[had][s[b]]) if had in v else None; o["left"] = [int(v[k][s[b]]) for k in KEYS[:PH]]
            o["miss"] = None if end is None else float(off[tuple(g[d.argmin()])]) / FT if end == "ground" else to(every) / IN if end == "apart" else float(np.hypot(*(W - u).T).min()) / IN if end == "wall" else float(by.max())
            if o["ground"]:
                o["look"], h = looked(R3, lo + STEP * (g[b] + .5), Z[q], None, None if thick is None else thick[i]); c = tuple(g[d.argmin()]); o["given"] = looked(R3, u, Z[c], h)[0] if np.isfinite(Z[c]) else []; o["half"] = h; o["bark"] = end == "stem" and bool(o["given"]) and np.mean([p["verdict"] == 0 for p in o["given"]]) > .5; o["true"] = None if thick is None else float(thick[i])
        for k in loose:
            F = finds_of(A, G, lo, n, W, k); P = np.array([f["at"] for f in F]).reshape(-1, 2); hit = lambda u: bool(len(P) and np.hypot(*(P - u).T).min() <= FT); a = loose[k]; a[0] += sum(hit(K[i]) for i in near); a[1] += len(near); a[2] += len(F)  # noqa: E731
            for i in near:
                for x in T.ring(K[i], T.AWAY, np.delete(K, i, 0)):
                    if x is not None:
                        q = np.floor((x - lo) / STEP).astype(int)
                        if ((q >= 0) & (q < n)).all() and m["near"][q[0] * n[1] + q[1]]:
                            a[3] += hit(x); a[4] += 1
        r["again"] = every
    return tell(what, O, np.array(C), W_, loose, K, names, SQ, say, far)


def tell(what, O, C, photos, loose, K, names, SQ, say, far):
    say(f"{what}: {len(K)} known, {C.shape[0]} walk{'s' if len(C) > 1 else ''}, {len(K) * len(C)} askings; in {len(O)} of them 4 photos or more with depth passed the place within 20 ft (of {len({o['thing'] for o in O})} things). The rest were never near enough and are left out.")
    J = dict(known=len(K), askings=len(O), squares={k: C[:, j].tolist() for j, k in enumerate(KEYS)}, wide=C[:, SQS + 2].tolist(), left_out={k: v for k, v in loose.items()}); f = lambda x: f"{x:,.0f}"  # noqa: E731
    if O:
        ends = [o["end"] for o in O]; J["ended"] = {k: ends.count(k) for k in KEYS}; still, txt = len(O), []
        for j, k in enumerate(KEYS[1:], 1):
            still -= ends.count(k); txt.append(f"{STEPS[k]} {still}" + (f" (photos {cuts([o['photos'][j] for o in O], q=(50,))})" if j < PH else ""))
        say(f"  THE KNOWN ONES, what is left after each step (and the photos the middle one of them all has left there): passed {len(O)} (photos {cuts([o['photos'][0] for o in O], q=(50,))}) | " + " | ".join(txt) + ". So found: " + str(still) + ".")
        for k in KEYS[1:]:
            a = [o for o in O if o["end"] == k]
            if a:
                x = [o["miss"] for o in a if o["miss"] < 1000]; say(f"    ENDED BY: {STEPS[k]}: {len(a)} askings, {len({o['thing'] for o in a})} things. They had {cuts(x, 1 if k == 'ground' else 0)} {UNIT[k]} (20/50/80%)" + (f", of {cuts([o['had'] for o in a])} at the step before" if KEYS.index(k) in range(2, SQS) else "") + "." + cells(k, a))
        e = [o for o in O if o["ground"]]; J["ended_as_given"] = {k: sum(o["bare"] == k for o in O) for k in KEYS[:SQS]}; say("    WITH NO LEEWAY, at the square of the place itself, ended by: " + "; ".join(f"{STEPS[k]} {v}" for k, v in J["ended_as_given"].items() if v) + f"; {sum(o['bare'] is None for o in O)} are not.")
        say(f"    From places enough (8 photos, not all from within 3 ft: the probe's, and no step of this look): {sum(o['wide'] for o in O)} of the {len(O)}.")
        g = {i: max((KEYS.index(o["end"]) if o["end"] else 99) for o in O if o["thing"] == i) for i in {o["thing"] for o in O}}; bare = sum(v == KEYS.index("stem") and any(o.get("bark") for o in O if o["thing"] == i) for i, v in g.items()); J["bark"] = bare; say("    EACH THING BY THE WALK THAT BROUGHT IT FARTHEST: " + "; ".join([f"{STEPS[k]} {sum(v == j for v in g.values())}" + (f" (in {bare} of them most photos have no depth at all at the place itself: not measured, rather than seen through)" if k == "stem" else "") for j, k in enumerate(KEYS) if j in g.values()] + [f"found {sum(v == 99 for v in g.values())}"]) + "."); against_probe(O, J, say); leeways(far, J, say); photo_says([o for o in e if o.get("look")], names, J, say)
    t = C.sum(0); say("  ALL SQUARES, 3 in each, in sq ft over all the walks, after each step: " + " | ".join(f"{STEPS[k]} {f(t[j] * SQ)}" for j, k in enumerate(KEYS[:SQS])) + f" | THINGS: finds 2 ft apart {t[SQS]} | not by a wall {t[SQS + 1]}. From places enough, of those that could: {f(t[SQS + 2] * SQ)}.")
    say("  By walk, sq ft: " + " ; ".join(f"{a} photos: " + " > ".join(f(x * SQ) for x in c[:SQS]) + f" > {c[SQS]} > {c[SQS + 1]}" for a, c in zip(photos, C)) + ".")
    a = loose[""]; say(f"  ONE STEP LEFT OUT, a loose count in no rule: KNOWN ones then found of {a[1]} askings | the same places MOVED 5 ft, eight ways, found as well | places found IN ALL. As it is: {a[0]} | {a[3]} of {a[4]} | {a[2]}. A step that finds the moved places as often finds everything and cures nothing.")
    say("    " + "; ".join(f"{LEFT[k]}: {v[0]} | {v[3]} of {v[4]} | " + (f"the same places, {v[2]} squares" if k == "apart" else str(v[2])) for k, v in loose.items() if k) + "."); return J


def against_probe(O, J, say):
    """The probe asked at the same places, and where this look loses those it shows: the question itself"""
    A = [o for o in O if not isinstance(o["probe"], str)]; no = [o["probe"] for o in O if isinstance(o["probe"], str)]; J["probe"] = dict(shown={k: sum(o["end"] == k for o in A if o["probe"]) for k in KEYS}, found=sum(o["end"] is None for o in A if o["probe"]), asked=len(A))
    say(f"  THE PROBE AT THE SAME PLACES: it could ask {len(A)} of the {len(O)} ({no.count('too few photos')} too few photos, {no.count('hidden')} hidden, {no.count('no ground')} no ground at the place itself) and shows {sum(o['probe'] for o in A)}." + (" Those it could ask, one by one, and the photos this look has left at their best square after: passed > ground > picture > one side of 13 ft > nothing in the way > depth > at its distance > 3 s agree, both edges told > sides farther > one thickness:" if A else ""))
    for j, o in enumerate(sorted(A, key=lambda o: (not o["probe"], o["walk"], o["thing"]))[:20], 1):
        say(f"    {j}. {'SHOWN' if o['probe'] else 'not shown'} by the probe; here {' > '.join(map(str, o['left']))}: " + ("found." if o["end"] is None else f"ended by: {STEPS[o['end']]}."))


def leeways(far, J, say):
    """Is it the laying, and what does a place with nothing known in it do? The share still in after each step, by how far off the place may be"""
    row = lambda e: "none" if not e else " > ".join(f"{100 * np.mean(np.array(e) >= j):.0f}" for j in range(1, len(KEYS))) + f" ({len(e)})"  # noqa: E731
    J["leeway"] = {f"{k} {w}": [int((np.array(v) >= j).sum()) for j in range(len(KEYS))] for (k, w), v in far.items()}
    say("  IS IT THE LAYING, AND WHAT DOES A PLACE WITH NOTHING KNOWN IN IT DO? In % still in after: ground > picture > one side of 13 ft > nothing in the way > depth > at its distance > 3 s agree, both edges told > sides farther > one thickness > each side > a third > a find > no wall. Where 24 in of leeway brings the known ones much farther than 12 in, and the moved ones not, the walk lies beside the place, and the depth is not to blame.")
    for k in (12, 24):
        say(f"    Within {k} in. Known: {row(far[k, 'known'])}. Moved 5 ft: {row(far[k, 'moved'])}.")


def cells(k, a):
    """The cells behind a step that ended things: in the photos the thing still had at the step before"""
    L = [p for o in a for p in o.get("look", [])]; x = [p for p in L if p["told"] >= 3]
    if k == "depth" and L:
        return f" Cells of the {cuts([p['on'] for p in L], q=(50,))} on its line that have depth, a photo: {cuts([p['told'] for p in L])}, 3 wanted; photos with none at all {100 * np.mean([p['told'] == 0 for p in L]):.0f}%."
    if k == "stem" and x:
        return f" Of the told cells on its line, at its distance: {cuts([100 * np.mean(np.abs(p['e']) < T.STEM) for p in x])}%, 50 wanted; the line's middle lies {cuts([np.median(p['e']) / IN for p in x])} in farther than it, within 8 wanted." + bark(a)
    if k == "stem":
        return bark(a)
    if k == "told" and x:
        return f" The poorer side's cells with depth: {cuts([min(p['sides']) for p in x])}, 3 wanted; photos with depth past neither edge {100 * np.mean([max(p['sides']) < 3 for p in x]):.0f}%, past one {100 * np.mean([min(p['sides']) < 3 <= max(p['sides']) for p in x]):.0f}%."
    if k == "sides":
        y = [100 * min(f / max(1, s) for f, s in zip(p["far"], p["sides"])) for p in x if min(p["sides"]) >= 3]; return f" Of the poorer side's cells 1 ft or more farther: {cuts(y)}%, 50 wanted." if y else ""
    return ""


def bark(a):
    """Ended for nothing stands at its distance: is it seen through, or has it no depth at all and the square beside it has? The place itself says, if the walk lies well"""
    G = [np.bincount([p["verdict"] for p in o["given"]], minlength=6) / len(o["given"]) for o in a if o.get("given")]
    return "" if not G else " OR HAS IT NO DEPTH AT ALL, and only what is beside it has? At the place itself {:.0f}% of their photos have no depth, {:.0f}% go through, {:.0f}% have something nearer, {:.0f}% have it; in {} of {} askings most have no depth: count those with the step before.".format(*(100 * np.mean(G, 0)[:3]), 100 * np.mean(G, 0)[3:].sum(), sum(v[0] > .5 for v in G), len(G))


def photo_says(O, names, J, say):
    """What the photos that could see the known ones hold there: their depth, and their names. One vote an asking"""
    if not O:
        return
    vote = lambda of, key: np.mean([np.bincount([p["verdict"] for p in o[key]], minlength=6) / len(o[key]) for o in of if o[key]], 0)  # noqa: E731
    L = [p for o in O for p in o["look"]]; a = vote(O, "look"); g = vote(O, "given") if any(o["given"] for o in O) else None; J["verdict"], J["photos"] = a.tolist(), len(L); show = lambda a: "; ".join(f"{t} {100 * x:.0f}%" for t, x in zip(VERDICT, a))  # noqa: E731
    say(f"  WHAT THE PHOTOS THAT COULD SEE THEM HOLD THERE ({len(L)} photos in {len(O)} askings, one vote an asking), at the best square: {show(a)}." + (f" At the place as given: {show(g)}." if g is not None else ""))
    e = np.concatenate([p["e"] for p in L]); s = np.concatenate([p["side"] for p in L]); on, sd = sum(p["on"] for p in L), sum(sum(p["sided"]) for p in L); t = lambda a, b, c: f"no depth {100 * (1 - a / max(1, b)):.0f}%, nearer {100 * c[0] / max(1, b):.0f}%, at its distance {100 * c[1] / max(1, b):.0f}%, farther {100 * c[2] / max(1, b):.0f}%"  # noqa: E731
    x = [p for p in L if p["verdict"] == 1 and len(p["side"]) >= 3]; q = [(np.median(p["e"]) - p["half"] - np.median(p["side"])) / FT for p in x]; past = sum(abs(v) < 1 for v in q); c = [o["true"] * IN / p["cell"] for o in O if o["true"] for p in o["look"]]
    say(f"    Cells ON ITS LINE: {t(len(e), on, ((e <= -T.STEM).sum(), (np.abs(e) < T.STEM).sum(), (e >= T.STEM).sum()))}. Cells 4 to 14 in PAST ITS EDGES: {t(len(s), sd, ((s < -FT).sum(), (np.abs(s) <= FT).sum(), (s > FT).sum()))}. Where there is none on its line, depth past an edge in {100 * np.mean([max(p['sides']) >= 3 for p in L if p['verdict'] == 0] or [0]):.0f}% of the photos."
        + (f" SMEARED INTO WHAT IS BEHIND? Of {len(q)} photos whose depth goes through it with depth beside it, {past} have its line as far as what is beside it (within 1 ft), {sum(v <= -1 for v in q)} nearer than that, {sum(v >= 1 for v in q)} farther." if q else ""))
    say(f"    HOW FINE: a cell there is {cuts([p['cell'] / IN for p in L], 1)} in wide" + (f", and the twin's own thickness is {cuts(c, 1)} cells across (20/50/80%); thinner than one cell in {100 * np.mean(np.array(c) < 1):.0f}% of the photos" if c else "") + f". The thickness most photos would have it: " + ", ".join(f"{2 * h / IN:.0f} in {sum(abs(o['half'] - h) < 1e-6 for o in O)}" for h in HALF) + ".")
    c = np.sum([p["tree"] for p in L], 0); u = [f"{100 * x / max(1, c[4 * i:4 * i + 4].sum()):.0f}%" for i in (0, 1) for x in c[4 * i:4 * i + 4]]; J["tree_cells"] = c.tolist()
    say(f"    IS IT MEASURED AT ALL? Of the cells within 12 in to either side: {c[:4].sum() / len(L):.0f} a photo are NAMED a tree or a plant: no depth {u[0]}, nearer {u[1]}, at its distance (1 ft) {u[2]}, farther {u[3]}; {c[4:].sum() / len(L):.0f} are named something else: {u[4]}, {u[5]}, {u[6]}, {u[7]}. (A tree farther back is named a tree as well.)")
    N = {}
    for o in O:
        for p in o["look"]:
            k = "none (no labels)" if p["name"] < 0 else names[o["walk"]][p["name"]]; N.setdefault(k, np.zeros(7))[:6] += np.eye(6)[p["verdict"]] / len(o["look"]); N[k][6] += 1
    top = sorted(N.items(), key=lambda k: -k[1][:6].sum()); J["names"] = {k: v.tolist() for k, v in top}
    say("    WHAT THEY ARE NAMED THERE (most of the cells on its line; one vote an asking): " + "; ".join(f"{k} {100 * v[:6].sum() / len(O):.0f}%" for k, v in top[:10]) + (f"; {len(top) - 10} more" if len(top) > 10 else "") + ".")
    say("    THE DEPTH BY THAT NAME (none / goes through / nearer / both sides farther / a side as near / a side untold, in %): " + "; ".join(f"{k} ({v[6]:.0f} photos) " + "/".join(f"{100 * x / v[:6].sum():.0f}" for x in v[:6]) for k, v in top[:6]) + ".")


# ---------------------------------------------------------------- the run

def run(out, R, raws, twin, tapped=None, say=say, found=None):
    """R: the lot's walks as trunk_blind.py read and named them; raws: their folders (raw, photos); found: what its look found, to be found once more"""
    J = dict(v=1, whole=True); say("=============================================================="); say("WHERE IS EACH KNOWN UPRIGHT LOST? Told besides, after the word, and in no rule: the same look, counted step by step (docs/TWIN-TUNING.md 6.83). A step ends a thing when it leaves fewer than 4 of its photos: 4 are what a find wants. The best 3 in square within 12 in of a known place speaks for it. The look counts the photos within 13 ft and those beyond apart, so from there on the fuller side speaks.")

    def part(key, f):
        try:
            J[key] = f()
        except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError, SystemExit) as e:
            J["whole"] = False; say(f"{key}: COULD NOT BE TOLD ({type(e).__name__}{f': {e}' if isinstance(e, (AssertionError, SystemExit)) else ''}): the rest stands.")

    def one():
        P, two, _, _, _, thick, _ = T.uprights(*twin); names = [words(r, *d) for r, d in zip(R, raws)]; j = lot("THE TWIN'S COUNTED UPRIGHTS (trunks or posts)", R, P[two], thick[two], names, say)
        if found is not None:
            same = [len(a) == len(r["again"]) and all(np.allclose(x["at"], y["at"]) for x, y in zip(a, r["again"])) for a, r in zip(found, R)]; j["same"] = all(same); say(f"  THE SAME LOOK? Its finds are found once more, place for place, in {sum(same)} of {len(same)} walks."); assert all(same), "the look counted here is not the one that was judged"
        return j

    def two():
        r = T.read(*tapped, True)
        if isinstance(r, str):
            say(f"  THE TAPPED WALK: VOID, not asked: {r}."); J["whole"] = False; return dict(void=True)
        W = r["W"]; m = len(W["t"]); r["W"] = W | dict(place=W["C"], turn=np.zeros(m), size=np.ones(m)); n, some = B.name(r, *tapped); say(f"  the walk whose trunks the owner tapped: {r['said']}. Names: the yard labeller's on {n[0]}, the phone's own on {n[1]}, none on {len(r['G']) - sum(n)}; {100 * some:.0f}% of all their cells have one.")      # (it is on no map: its own frame, as the probe asks it)
        Q = np.array([p for p in json.load(open(os.path.join(tapped[0], "owner-trunks.json")))["trunks"] if len(p) == 3], float).reshape(-1, 3); return lot("THE OWNER'S TAPPED TRUNKS (a tap is a point of the phone's own depth: some depth on it is no wonder)", [r], np.stack([Q[:, 0], -Q[:, 2]], 1), None, [words(r, *tapped[:2])], say)
    if twin and R:
        part("twin", one)
    if tapped:
        part("tapped", two)
    json.dump(J, open(out, "w"), default=lambda x: x.item()); return J


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        import trunk_why_test
        trunk_why_test.selftest()
    else:
        print(__doc__)
