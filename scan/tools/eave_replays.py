#!/usr/bin/env python3
"""
WHAT TWO MORE WALKS ADD TO THE ROOF EDGES (core session, 2026-12-29; docs/TWIN-TUNING.md 6.92 (5), whose text and table are frozen: no number of it is a word here). A bench reading: no live step reads it, and no edge finder, reach, bar, height or word of 6.84 or 6.85 is moved.
  1. The six walks alone, with a kept run's own words: its edges must come out again, place for place, or nothing more is read.
  2. The same with the replays in the pool. The held walls are the same, made of the six: a replay makes no wall and lends no ground (eave_carry.py, eave_edges.py: lend).
  3. Each replay's own word, by 6.84's and 6.85's tables, the twin's gutters left out of it (SAME FOOTAGE). One that says STOP gives no foot, and the table is read of the other alone.
  4. What they add at the feet that have no edge today, the table and its word. 5. Any walk more: each walk left out and put back. 6. The new feet by what the photos showed. 7. Snow's sign.

    python -I scan/tools/eave_replays.py run <out.json> <made map's folder> <eave_carry.py's own words, the six walks> --kept <eave-carry-<run>.json> --replay <raw> <photos> <grids> <capture | -> [--replay ..] --name <run> [--wrong none | 11+14] [--no-eye]
    python -I scan/tools/eave_replays.py --selftest [loud | whole]
A replay stands on the map by its onref.json: by the walks' photos, or by the video's cameras (`video-placed`). The two are never in one run, and a run of the second kind has a name that begins with vp.
Neither the lidar nor the twin makes, moves or drops an edge. The log: counts, feet, inches, walks by id. The out file: the same, and what each foot of wall was, by number, no place; private all the same.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_edges as EE  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN = EC.FT, EC.IN
# the table of 6.92 (5) 4, written before any run
NEW, ASKED, MOVED, LEAST = (15, 6), 40, (1 / 3, 2 / 3), 15      # new ft: GO, STOP under; ft that the replays must have asked; the windows moved: a share of the new ft; ft beside the six's own lines
OUT, HIGH, FAR, LOST = (8, 14), (6, 12), 18, (.1, .25)          # in, 50 / 80%; the middle over it: STOP; ft the six had and lost
STEP = 6 * FT
RESERVED = "video-placed"
APART = "WRONG WALL"; UNNAMED = {11: 3, 12: 3, 14: 3, 15: 3}    # the new walk's stretches that eave_count.py's TABLE has no word for (6.88 (19): WRONG WALL, PEAK OR STEP, OUT OF PICTURE or PORCH, which is which is in no tool), ft of each
say, pc = EE.say, EE.pc
show = lambda v: f"{v[0]:.1f} / {v[1]:.1f} in out, {v[2]:.1f} / {v[3]:.1f} high (50 / 80%)" if v else "none"  # noqa: E731
worst = lambda w: next((q for q in ("STOP", "NOT TOLD", "BETWEEN") if q in w), "GO")  # noqa: E731


# ---------------------------------------------------------------- who is a second walk ((1) of the text)

def capture_of(raw, said):
    """The capture a replay was played from: as the words say, as tune_common.py has it, and as its own record does; all that say must agree -> its id, or why not"""
    import tune_common as TC
    i = name(raw); f = os.path.join(raw, "meta.json"); own = str((json.load(open(f)) if os.path.exists(f) else {}).get("replayOf") or "") or None; has = {v for v in (None if said in (None, "-", "") else said, TC.REPLAY_OF.get(i), own) if v}
    if len(has) > 1:
        raise SystemExit(f"{i}: it is said to be a replay of more than one capture ({', '.join(sorted(has))})")
    if not has:
        raise SystemExit(f"{i}: whose replay it is nobody says (the words, tune_common.py REPLAY_OF, its own meta.json): it may be one of these walks over again, so nothing is read")
    return has.pop()


def second_walks(six, reps):
    """six: ids; reps: [(id, its capture)] -> which of reps count as another walk, [(id, why not)]"""
    import tune_common as TC
    base = {TC.REPLAY_OF.get(i, i) for i in six} | set(six); ok, no = [], []
    for i, c in reps:
        c = TC.REPLAY_OF.get(c, c)
        if i in base or c in base:
            no.append((i, f"a replay of {c}, which is one of the walks here already: ONE WALK, not a second"))
        elif c in {b for _, b in ok}:
            no.append((i, f"a second replay of {c}: ONE WALK, and the first is the one read"))
        else:
            ok.append((i, c))
    return [i for i, _ in ok], no


def name(raw):
    return os.path.basename(os.path.normpath(raw)).replace("raw-", "")


def placed_by(raw):
    """How a replay was put on the map -> 'vp' (the video's cameras) or 'photos'; what eaves.laid_at would not take is refused here, by name"""
    f = os.path.join(raw, "onref.json"); o = json.load(open(f)) if os.path.exists(f) else {}
    if o.get("by") != "the walks together" or not o.get("windows"):
        raise SystemExit(f"{name(raw)}: it has no place on the map that this can read (an onref.json by the walks together, with windows)")
    return "vp" if RESERVED in [v for v in o.values() if isinstance(v, str)] else "photos"


# ---------------------------------------------------------------- the edges over the held walls, whole and in parts

class Pool:
    """Some walks' lines and photos over one set of held walls, asked again and again with walks left out or moved. By 6.84's and 6.85's own functions, none of their nulls (eave_carry.py run is asked for those)"""

    def __init__(s, W, ids, parts, all_):
        s.W, s.ids, s.parts, s.named = W, ids, list(parts), dict(all_); s.walls, on = EC.walls_asked(W); s.on = on; s.k = np.flatnonzero(on); s.eyes = {}; s.had = {}

    def moved(s, new, photos):
        """The same with these walks' lines and photos in the place of their own"""
        q = Pool.__new__(Pool); q.__dict__ = dict(s.__dict__, parts=[(w, laid, new[w]) if laid and w in new else (w, laid, X) for w, laid, X in s.parts], named={**s.named, **photos}, eyes={w: e for w, e in s.eyes.items() if w not in photos}); return q

    def eye(s, w):
        if w not in s.eyes:
            s.eyes[w] = EC.Eyes(s.named[w], np.zeros(len(s.named[w])))
        return s.eyes[w]

    def lines(s, V, W0, T, N, xs):
        """eave_carry.py wall_lines, each walk before each wall once"""
        k = (id(V), *np.round(np.r_[W0, T, N, xs[[0, -1]], len(xs)], 6))
        if k not in s.had:
            s.had[k] = V, s.real(V, W0, T, N, xs)      # (V is held on to, so that its number stays its own)
        return s.had[k][1]

    def over(s, G, k):
        """Which feet k of G stand over which asked feet of wall: eave_carry.py's own count of `a wall with an edge` -> (feet asked, len(k))"""
        W = s.W; q = G["Q"][k][None] - W["Q"][s.k][:, None]; return (np.abs((q * W["T"][s.k][:, None]).sum(-1)) < .75 * FT) & (np.abs((q * W["N"][s.k][:, None]).sum(-1) - 1.55 * FT) < 2.05 * FT) if len(k) else np.zeros((len(s.k), 0), bool)

    def edges(s, ws, must=None):
        """-> dict: o0, oA, oB by foot of wall asked (6.84's own, the carried, by names alone); ways: by that foot [(which, the walks it stands by, whether their agreeing is all it stands by)]; and the feet of edge themselves, told and carried"""
        ws = [w for w in s.named if w in set(ws)]; parts = [p for p in s.parts if p[0] in ws or p[0] not in s.named]      # (a walk with lines and no photo that has names stays, as the run itself has it)
        V = EC.Eyes([p for w in ws for p in s.named[w]], np.concatenate([np.full(len(s.named[w]), w) for w in ws])); F, L, my, roof, one, K, others = EC.known(parts, must); ways = [[] for _ in s.k]; X = []; at = lambda O, f: [ways[i].append(f(j)) for i, j in zip(*np.nonzero(O))]  # noqa: E731
        for w, x in K:
            z = EC.Known(V, x["a"], x["d"], x["n"], x["feet"]); X.append((w, x, z, z.carry(w)))
        q = [(w, x, z, y) for w, x, z, y in X if y["f"]]; C, _ = EE.footing([(w, True, [dict(x, feet=list(y["f"]), P=EC.points(x, y["f"]), on=np.zeros(len(y["f"]), bool))]) for w, x, z, y in q]); c1 = EE.once(C, ~EC.same_edge(C, C["roof"], F, roof & my)) if q else np.zeros(0, bool); tag = [(m, f) for m, (*_, y) in enumerate(q) for f in y["f"]]
        j0, jA = np.flatnonzero(one), np.flatnonzero(c1); O0, OA = s.over(F, j0), s.over(C, jA); at(O0, lambda j: ("depth", {int(F["walk"][j0[j]])}, False)); told = {}

        def voices(j):                            # whose names carry this foot: each walk with a word of its own for it, and of the undecided, when they speak together, all that speak
            if j not in told:
                m, f = tag[jA[j]]; w, x, z, y = q[m]; i = f - z.fs[0]; sup, ag, _ = z.heard(); mine = {}
                for v in np.unique(V.walk):
                    k = V.walk == v; mine[int(v)] = int(EC._voices(sup[k][:, [i]], ag[k][:, [i]], np.zeros(k.sum(), np.int64), V.C[k], 0)[4][0])
                for_ = {v for v, b in mine.items() if b == 1}; heap = {v for v, b in mine.items() if b == 0 and sup[V.walk == v, i].any()} if y["F"][i] > len(for_) else set(); told[j] = "carried", {w} | for_ | heap, bool(for_ | heap) and w not in for_
            return told[j]
        at(OA, voices); order = list(ws); walls = s.walls if must is None or must in order else []
        s.real, EC.wall_lines = EC.wall_lines, s.lines
        try:
            B, _ = EC.by_names([s.eye(w) for w in order], walls, False, None if must is None else order.index(must) if must in order else None)
        finally:
            EC.wall_lines = s.real
        jB = np.flatnonzero(B["once"]); OB = s.over(B, jB); at(OB, lambda j: ("names", {order[v] for v in B["who"][jB[j]]}, True)); return dict(o0=O0.any(1), oA=OA.any(1), oB=OB.any(1), ways=ways, F=F, one=one, C=C, c1=c1, others=others)


def any_edge(e):
    return e["o0"] | e["oA"] | e["oB"]


def by_replays(ways, reps):
    """What an edge over a foot of wall owes the replays, from all its ways -> 'new' (a replay has a share), 'two replays' (it stands only because these two agree), 'none' (an edge, no replay in it), '' (no edge)"""
    share = [w for w in ways if w[1] & reps]; return ("two replays" if all(sole(w, reps) for w in share) else "new") if share else "none" if ways else ""


def sole(way, reps):
    """This edge stands because walks agree, and these walks are the replays and no other"""
    _, who, agree = way; return agree and len(who) > 1 and who <= reps


def aslant(W, k):
    """Four ways, square to one another, each as far as can be from the way every asked wall runs -> unit steps (4, 2), the smallest angle between a step and a wall, degrees"""
    a = np.degrees(np.arctan2(W["T"][k][:, 1], W["T"][k][:, 0])) % 90; g = np.arange(0, 90, 1.); d = np.abs((g[:, None] - a[None] + 45) % 90 - 45); i = int(np.lexsort((d.mean(1), d.min(1)))[-1]); b = np.radians(g[i] + np.arange(4) * 90); return np.c_[np.cos(b), np.sin(b)], float(d[i].min())


# ---------------------------------------------------------------- the table

def nulls(r84, rA, rB):
    """6.84's and 6.85's own nulls, as their tables have them, and no other row of these -> word, what"""
    O = []
    for what, n, at, of in (("6.84, photos moved", r84 and r84["moved"], 15, r84 and r84["own"]), ("6.84, low down", r84 and r84["low"], 1e9, r84 and r84["own"]), ("kinked", rA and rA["kinked"], 10, rA and rA["put"]), ("lines moved", rA and rA["moved"], 10, rA and rA["put"]), ("photos moved", rA and rA["photos"], 10, rA and rA["put"]), ("walls moved", rB and rB["moved"], 10, rB and rB["agreed"])):
        if of:
            O.append(("STOP" if (r84["roof"] if at == 15 else of) >= at and n >= of * 2 / 3 else "BETWEEN" if n > of / 3 else "GO", f"{what} {pc(n, of)}"))
    return worst([w for w, _ in O]) if O else "NOT TOLD", "; ".join(q for _, q in O) or "nothing to ask them of"


def table(q):
    """(5) 4 -> [(row, word, what it read)], THE WORD. q: replays (how many give feet), asked, new, moved (the mean of the four ways), vs_ft, vs, had, lost, nulls (word, what)"""
    n, m, v = q["new"], q["moved"], q["vs"]; R = [("new ft", "GO" if n >= NEW[0] else "STOP" if n < NEW[1] and q["asked"] >= ASKED else "BETWEEN", f"{n}")]
    R.append(("the replays' windows moved 6 ft", "NOT TOLD", "no new ft to hold it to") if not n else ("the replays' windows moved 6 ft", "GO" if m <= n * MOVED[0] else "STOP" if m >= n * MOVED[1] else "BETWEEN", f"{m:.1f} ft new, the mean of four ways: {pc(m, n)}"))
    R.append(("replay lines against the six walks' own", "NOT TOLD", f"{q['vs_ft']} ft, under {LEAST}") if q["vs_ft"] < LEAST or not v else ("replay lines against the six walks' own", "STOP" if max(v[0], v[2]) > FAR else "GO" if v[0] <= OUT[0] and v[1] <= OUT[1] and v[2] <= HIGH[0] and v[3] <= HIGH[1] else "BETWEEN", f"{q['vs_ft']} ft: {show(v)}"))
    R.append(("ft the six had, lost with the replays in", "GO" if q["lost"] <= LOST[0] * q["had"] else "STOP" if q["lost"] >= LOST[1] * q["had"] else "BETWEEN", f"{q['lost']} of {q['had']}")); R.append(("6.84's and 6.85's own nulls", *q["nulls"])); w = [a for _, a, _ in R]
    if not q["replays"] or q["asked"] < ASKED:
        return R, "NOT TOLD"
    return R, "STOP" if "STOP" in w else "GO" if set(w) == {"GO"} else "BETWEEN"


# ---------------------------------------------------------------- the feet, by what the photos showed

def kinds_of(S, table_, wrong, cut):
    """Of the feet the six have no edge over: what the eye called them (6.88 (19)), else what lost them (6.85 (14)) -> by foot asked a word, and how many stand apart for the eye's sake; None: the stretches are not those the eye saw"""
    import eave_missed as MS
    import eave_show as SH
    import eave_why as WY
    W, k = S["W"], np.flatnonzero(S["asked"]); hush = lambda s: None; r, _, seen = MS.part_1(S, hush); word = np.full(len(k), "", object); why = np.array(WY.question_2(S, None, hush)["by_foot"]["why"])  # noqa: E731
    for c, v in ((range(4), "HOW THEY WERE LOOKED AT"), (range(4, 7), "WHAT THE NAMES SAY THERE"), ((7,), "LOW LOOKS"), (range(8, 16), "OTHERS, FOUR GOOD LOOKS AND NO EYE'S WORD")):
        word[np.isin(why, list(c))] = v
    if table_ is not None:
        miss = np.flatnonzero(seen["stake"] & ~seen["hits"]) if seen else []; M = SH.stretches(W["Q"][k[miss]], W["T"][k[miss]], W["N"][k[miss]]) if len(miss) else []; T = {**{n: (w, f) for n, (w, f) in table_.items()}, **({n: ((APART if n in wrong else "PEAK, PORCH OR OUT OF PICTURE") if wrong is not None else "NOT NAMED IN ANY TOOL", f) for n, f in UNNAMED.items()} if table_ else {})}; off = [n for n, (_, f) in T.items() if n > len(M) or len(M[n - 1]) != f]
        if off:
            cut(f"THE STRETCHES ARE NOT THOSE THE EYE SAW (6.88 (19)): number {', '.join(map(str, sorted(off)))} has another length, or is not there."); return None, r
        for n, (w, _) in T.items():
            word[miss[M[n - 1]]] = w
    return word, r


AWAY = ("LINE THERE ALREADY", APART, "NOT NAMED IN ANY TOOL")      # (feet that are never new)


# ---------------------------------------------------------------- a run

def beside(P_, reps, six, runs):
    """Each replay's own feet of roof edge, 6.84's and those carried, against the six walks' own depth lines within 3 ft of them, as 6.85 holds a carried foot to another walk's line -> by replay ([ft with one, ft it has], [(replay less the six, out and high, m)])"""
    O = {}
    for r in reps:
        e = runs[r]; L = [x for w, x in e["others"] if w in six]; P, D, ft = [], [], 0
        for G, on in ((e["F"], e["one"]), (e["C"], e["c1"])):
            for i in np.flatnonzero(on):
                q = EC.off_lines(np.r_[G["Q"][i], G["z"][i]][None], np.r_[G["N"][i], 0.], L); P += [(-a, -b) for _, a, b in q]; D.append(bool(q)); ft += 1
        O[r] = ([sum(D), ft], P)
    return O


def nowhere(W, e):
    """A replay's own ft of roof edge that stand over no held wall of any kind"""
    n = 0
    for G, on in ((e["F"], e["one"]), (e["C"], e["c1"])):
        for i in np.flatnonzero(on):
            q = G["Q"][i] - W["Q"]; n += not ((np.abs((q * W["T"]).sum(1)) < .75 * FT) & (np.abs((q * W["N"]).sum(1) - 1.55 * FT) < 2.05 * FT)).any()
    return n


def own_words(S, J84):
    """(5) 3: 6.84's word, A's and B's of one replay, letter for letter, the twin's gutters out of them -> three words with why, the numbers"""
    n = J84.get("numbers"); a = EE.rule(dict(n, twin=None), False, True) if n else ("NOT TOLD", ["VOID: none of its photos could be asked"])
    if a[0] == "GO" and a[1]:
        a = "GO", []                              # (its one remark there is of the twin)
    return [a, EC.rule_a(dict(S["r"], twin=None)), EC.rule_b(S["b"])], n


def run(out, made, walks, reps, kept, name_, roofs=None, twin=None, stands=None, jobs=4, wrong=None, eye=True, say=say, table_=None, probe=None):
    import eave_count as CT
    import eave_why as WY
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); six = [name(w[0]) for w in walks]; ids = [name(r[0]) for r in reps]; tmp = out + ".part"; quiet = lambda s: None; keep = dict(v=1, tool="replays", name=name_, six=six)  # noqa: E731

    def leave(word, **more):
        json.dump(dict(keep, word=word, **more), open(tmp, "w"), default=lambda v: v.item() if hasattr(v, "item") else sorted(v)); os.replace(tmp, out); return word
    cut("WHAT THE REPLAYS ADD TO THE ROOF EDGES (docs/TWIN-TUNING.md 6.92 (5)): the six walks' run against the run with the replays in the pool. The feet first, the word last; no finder, reach, bar or height is changed.")
    assert stands in six, "the walk asked by name is not among the walks"; assert len(set(six + ids)) == len(six + ids), "one walk is named twice"
    how = {i: placed_by(r[0]) for i, r in zip(ids, reps)}
    if len(set(how.values())) > 1:
        raise SystemExit("one replay is placed by its photos and another by the video: never in one count ((4) 6). Three runs: the first, the second, and both as vp")
    vp = "vp" in how.values()
    if vp != name_.startswith("vp"):
        raise SystemExit("replays placed by the video want a run whose name begins with vp" if vp else "a run named vp.. is of replays placed by the video, and these are not")
    keep.update(placed="BY THE VIDEO: a bench print. It goes to no map, no home, no record and no reference, and bears out no line that does" if vp else "BY PHOTOS"); cut("THE REPLAYS ARE PLACED " + ("BY THE VIDEO'S CAMERAS (vp): A BENCH PRINT. It shows what a well placed walk could give, not what the app gives; it goes to no map and bears out no line that does." if vp else "BY THEIR PHOTOS: the lines are the app's own."))
    caps = {i: capture_of(r[0], r[3]) for i, r in zip(ids, reps)}; good, no = second_walks(six, [(i, caps[i]) for i in ids])
    for i, s in no:
        cut(f"  {i}: {s}. It is not put in the pool.")
    reps = [r for i, r in zip(ids, reps) if i in good]; keep.update(replays={i: caps[i] for i in good}, not_second=dict(no))

    # 1. the six alone
    EV.STANDS.clear(); held = []; log = []; w = EC.run(out + ".six", made, walks, roofs, twin, stands, False, jobs, log.append, tell=held.append)
    try:
        same = WY.same_as(kept, out + ".six", cut)
    finally:
        os.path.exists(out + ".six") and os.remove(out + ".six")
    cut(f"{clock()} 1. THE SIX WALKS ALONE, by that run's own words: A {w[0]}, B {w[1]}.")
    if not same or not held:
        cut("STOP AND MEND: the six walks alone do not give that run's edges again. Nothing is read of the replays."); leave("STOP AND MEND"); return None
    S0 = held[0]; k = np.flatnonzero(S0["asked"]); had = np.asarray(S0["o0"] | S0["oA"] | S0["oB"], bool); miss = ~had; kind, r88 = kinds_of(S0, (CT.TABLE["a"] if table_ is None else table_) if eye else None, wrong, cut)
    if kind is None:
        cut("STOP AND MEND: what the eye called the missed feet cannot be laid on these. Nothing is read of the replays."); leave("STOP AND MEND"); return None
    cut(f"{clock()} THE FEET ASKED: of {len(k)} ft of held wall {int(had.sum())} have an edge today by 6.84, A or B in this walk's run, {int(miss.sum())} HAVE NONE; {r88['good']} of these with four good looks of its own. By what the photos showed, else by what lost them: " + ", ".join(f"{v} {int((miss & (kind == v)).sum())}" for v in dict.fromkeys(kind[miss])) + ".")
    if not reps:
        cut("NO REPLAY COUNTS AS ANOTHER WALK: the six alone, as before."); leave("NOT TOLD", why="no replay counts as another walk"); return "NOT TOLD"

    # 2, 3. the replays in the pool; each one's own word
    read, real = {}, EE.read; found = {}; real_found = EC.found

    def hear(raw, *a):
        read[raw] = real(raw, *a); return read[raw]

    def once(ids_, made_, walks_, jobs_, cut_, clock_, t_, lend_=()):      # (the same search, three times over: done once)
        q = tuple(w[0] for w in walks_), tuple(lend_)
        if q not in found:
            found[q] = real_found(ids_, made_, walks_, jobs_, cut_, clock_, t_, lend_)
        return found[q]

    def pool(rs):
        """The six and these replays -> the runs (by whom they stand for) and the Pool"""
        W8 = [*walks, *[tuple(r[:3]) for r in rs]]; lend = tuple(r[0] for r in rs); R = {}; EC.found, EE.read = once, hear
        try:
            for who in (stands, *[name(r[0]) for r in rs]):
                ear = []; cut(f"{clock()} WITH THE REPLAYS IN THE POOL, the words of {who}" + (" (the twin's gutter line in it is of the SAME FOOTAGE" + (", and of the same cameras" if vp else "") + ": printed, and in no word below)" if who != stands else "") + ":"); EV.STANDS.clear(); EV.STANDS.add(stands); EC.run(out + ".pool", made, W8, roofs, twin, who, False, jobs, lambda s: cut("   " + s), tell=ear.append, lend=lend); R[who] = ear[0] if ear else None
        finally:
            EC.found, EE.read = real_found, real; os.path.exists(out + ".pool") and os.remove(out + ".pool")
        got = found[tuple(w[0] for w in W8), lend]; assert all(np.array_equal(got[2][q], S0["W"][q], equal_nan=got[2][q].dtype.kind == "f") for q in S0["W"]), "the held walls are not the six walks' own"
        P = Pool(got[2], [name(w[0]) for w in W8], got[6], got[8]); P.own, P.every, P.up = got[4], got[5], got[1]; return R, P

    def words_of(rs, R):
        O = {}
        for r in rs:
            i = name(r[0]); cut(f"{clock()} 6.84 OF {i} ALONE (stands=), the others only bearing it out:"); EV.STANDS.clear(); EV.STANDS.add(stands); f = out + ".one"
            try:
                EE.run(f, made, [*walks, *[tuple(q[:3]) for q in rs]], roofs, twin, i, False, jobs, lambda s: cut("   " + s), lend=tuple(q[0] for q in rs)); J = json.load(open(f))
            finally:
                os.path.exists(f) and os.remove(f)
            w, n = own_words(R[i], J) if R[i] else ([("NOT TOLD", ["VOID"])] * 3, None); O[i] = dict(words=[a for a, _ in w], word=worst([a for a, _ in w]), n84=n, why=[b for _, b in w]); cut(f"3. THE OWN WORD OF {i}, a replay of {caps[i]}, the twin left out of it: 6.84 {w[0][0]}, A {w[1][0]}, B {w[2][0]}" + "".join(f"; {a}: {', '.join(b)}" for a, (_, b) in zip(("6.84", "A", "B"), w) if b) + ("." if O[i]["word"] != "STOP" else ". ONE OF THEM IS STOP: IT GIVES NO FOOT BELOW."))
        return O

    def count(P, R, rs):
        """What the edges of this pool are to the feet with none: all of (5) 4 but the nulls"""
        at = {i: P.ids.index(i) for i in [stands, *[name(r[0]) for r in rs]]}; mine = [at[name(r[0])] for r in rs if at[name(r[0])] in P.named]; ws = list(P.named); six_ = [w for w in ws if w not in mine]; E = {i: P.edges(ws, w) for i, w in at.items()}
        for i in at:                              # (the short way and the whole run must say the same of every foot)
            if R is not None and R[i] is not None:
                assert all(np.array_equal(E[i][q], R[i][q]) for q in ("o0", "oA", "oB")), "the pool's own count is not the run's"
        ways = [sum((E[i]["ways"][f] for i in at), []) for f in range(len(P.k))]; what = np.array([by_replays(v, set(mine)) for v in ways], object); return E, ways, what, at, mine, six_

    def tally(what):
        new = miss & (what == "new"); away = np.isin(kind, AWAY); return new & ~away, new & away, miss & (what == "two replays"), miss & (what == "none")

    R, P = pool(reps); own = words_of(reps, R); out_ = [i for i in own if own[i]["word"] == "STOP"]; use = [r for r in reps if name(r[0]) not in out_]; keep["own"] = {i: dict(words=own[i]["words"], why=own[i]["why"]) for i in own}; whole = count(P, R, reps); full = tally(whole[2])
    if out_ and use:
        cut(f"{clock()} {', '.join(out_)} SAID STOP: the pool is made again without it, and all below is of {name(use[0][0])} alone. Any GO is ONE WALK'S, with one thrown out before it. (With it left in, in no word: {int(full[0].sum())} ft new.)"); R, P = pool(use); E, ways, what, at, mine, six_ = count(P, R, use)
    else:
        E, ways, what, at, mine, six_ = whole
    if not use:
        cut(f"{clock()} EVERY REPLAY SAID STOP: none gives a foot. (With them left in, in no word: {int(full[0].sum())} ft new.)")
    fresh, away, two, none = tally(what) if use else [miss & False] * 4; rid = {w: i for i, w in at.items() if i != stands}

    # 4. what it adds
    Vr = EC.Eyes([p for w in mine for p in P.named[w]], np.zeros(sum(len(P.named[w]) for w in mine))) if mine else None; can = EC.could_ask([Vr, Vr], P.W, P.on)[P.k] if mine and len(Vr.C) else miss & False; asked = int((can & miss).sum()); lost = had & ~any_edge(E[stands]) if use else had & False
    first = lambda f: next(q for q in ("depth", "carried", "names") for w in ways[f] if w[0] == q and w[1] & set(mine) and not sole(w, set(mine)))  # noqa: E731
    by = [first(f) for f in np.flatnonzero(fresh)]; whose = [frozenset(set().union(*[who for _, who, _ in ways[f]]) & set(mine)) for f in np.flatnonzero(fresh)]; cut("==============================================================")
    cut(f"{clock()} 4. WHAT IT ADDS. Of the {int(miss.sum())} ft with no edge today {asked} were asked by the replays (four looks that climb 1 in 2 at the wall's held top, not all from within 3 ft; the replays' photos together). NEW: {int(fresh.sum())} FT, each once, by the first that holds: 6.84's depth {by.count('depth')}, carried {by.count('carried')}, by two walks' names {by.count('names')}." + "".join(f" With {i} in it {sum(w in q for q in whose)} ft, it alone {sum(q == {w} for q in whose)}." for w, i in rid.items()))
    cut(f"   COUNTED APART, never as new: {int(two.sum())} ft that stand only because two walks agree and the two are the two replays (one frame's error: that the edge is there, not where); " + ", ".join(f"{int((away & (kind == v)).sum())} at {v}" for v in AWAY) + f". And {int(none.sum())} ft have an edge with the replays in the pool in which none of them speaks: not new, told." + ("" if wrong is not None or not eye else f" (The {sum(UNNAMED.values())} ft of {len(UNNAMED)} stretches the eye named are held in no tool: all of them stand apart until wrong= says which are {APART}.)"))
    if use:
        print_off = {i: nowhere(P.W, E[i]) for i in rid.values()}; cut("   BESIDE, in no word: a replay's own ft of roof edge that stand over no held wall of the six: " + ", ".join(f"{i} {n}" for i, n in print_off.items()) + ". (The replays make no wall here, so how much wall only they saw cannot be told; what can is this.)"); keep["no_wall"] = print_off

    # the replays' windows moved
    steps, least = aslant(P.W, P.k); went = []
    if use:
        for s in steps:
            Q = shifted(P, mine, {w: next(r for r in use if name(r[0]) == rid[w]) for w in mine}, np.r_[s * STEP, 0.], read, stands); e = {i: Q.edges(list(Q.named), w) for i, w in at.items()}; q = np.array([by_replays(sum((e[i]["ways"][f] for i in at), []), set(mine)) for f in range(len(P.k))], object); went.append([int(v.sum()) for v in tally(q)]); probe and probe(("moved", s, e))
        cut(f"{clock()} THE REPLAYS' WINDOWS MOVED 6 FT AS ONE, four ways, none within {least:.0f} degrees of the way an asked wall runs: new ft " + " / ".join(str(v[0]) for v in went) + f", the mean {np.mean([v[0] for v in went]):.1f}; standing by the two replays alone " + " / ".join(str(v[2]) for v in went) + ".")
    off = beside(P, [rid[w] for w in mine], six_, E) if use else {}; pairs = [p for _, q in off.values() for p in q]; ft = sum(v[0][0] for v in off.values()); v = EC.four(pairs); mid = lambda q, j: float(np.median(np.array(q)[:, j])) / IN  # noqa: E731
    r = dict(replays=len(use), asked=asked, new=int(fresh.sum()), moved=float(np.mean([v_[0] for v_ in went])) if went else 0., ways=went, slant=least, vs_ft=ft, vs=v, had=int(had.sum()), lost=int(lost.sum()), two=int(two.sum()), apart=int(away.sum()), none=int(none.sum()), feet=len(k), missed=int(miss.sum()), nulls=nulls_all(R, own, stands, rid) if use else ("NOT TOLD", "no replay gives a foot"), left_in=int(full[0].sum()))
    if use:
        cut("   A REPLAY'S OWN LINES, measured and carried, against the six walks' own measured lines within 3 ft: " + "; ".join(f"{i} {a[0]} of its {a[1]} ft: {show(EC.four(q))}" for i, (a, q) in off.items()) + "."); again = int((lost & np.any([any_edge(E[i]) for i in rid.values()], 0)).sum()); cut(f"   LOST with the replays in, in the same walk's run: {r['lost']} of its {r['had']} ft ({again} of them have an edge in a replay's own run).")

    # 5. any walk more
    base = P.edges(six_); eb = any_edge(base); more = {}
    for w in six_:
        e = any_edge(P.edges([v_ for v_ in six_ if v_ != w])); more[P.ids[w]] = [int((eb & ~e).sum()), int((~eb & e).sum())]
    if use:
        for q in ([[w] for w in mine] + ([mine] if len(mine) > 1 else [])):
            e = any_edge(P.edges(six_ + q)); more["+".join(P.ids[w] for w in q)] = [int((e & ~eb).sum()), int((eb & ~e).sum())]
    keep["any_walk"] = more; cut(f"{clock()} 5. IS IT THESE WALKS, OR ANY WALK MORE? In no word. With no one walk standing for the lot, of the {len(k)} ft the six have an edge over {int(eb.sum())}" + (f" ({int((eb & fresh).sum())} of the {r['new']} new ft among them: one of the five had it)" if use else "") + ". Each walk left out and put back, ft with no edge before it came that it brings (and ft that go): " + "; ".join(f"{i} {a} ({b})" for i, (a, b) in more.items()) + ". The held walls are the six walks' whole time.")

    # 6. by what the photos showed; 7. snow
    if use:
        A = {q: int((fresh & (kind == q)).sum()) for q in dict.fromkeys(kind[miss]) if q not in AWAY}; M = {q: int((miss & (kind == q)).sum()) for q in A}; cut("6. THE NEW FEET BY WHAT THE PHOTOS SHOWED: " + (", ".join(f"{q} {a} of {M[q]}" for q, a in A.items()) or "none") + "." + (f" {A['RUNS ON OVER IT']} FT RUNS ON OVER IT: LOOK TWICE, for more looks should not mend them (6.88 (19)); is it the gutter, or the roof behind?" if A.get("RUNS ON OVER IT") else "")); keep["kinds"] = {q: [a, M[q]] for q, a in A.items()}
        cut("7. SNOW, and whatever else moves a whole walk: the middle of (replay less the six), + is higher and farther out: " + "; ".join([f"{i} {mid(q, 1):+.1f} in high, {mid(q, 0):+.1f} out" for i, (_, q) in off.items() if q] + ([f"together {mid(pairs, 1):+.1f} high, {mid(pairs, 0):+.1f} out"] if len(off) > 1 and pairs else []) or ["no line beside"]) + ". A cap of snow or a full gutter would raise it or push it out, snow underfoot lower it, the placing either; which, this cannot tell. Taken out of nothing."); keep["snow"] = {i: [mid(q, 1), mid(q, 0)] for i, (_, q) in off.items() if q}
    T, word = table(r); cut("--------------------------------------------------------------")
    for a, b, c in T:
        cut(f"   {a}: {b} ({c})")
    alone = [i for w, i in rid.items() if r["new"] and all(q == {w} for q in whose)]; head = f"{r['new']} ft new of {r['missed']}, {asked} of them asked by the replays"
    cut(f"THE WORD (docs/TWIN-TUNING.md 6.92 (5) 4){', A BENCH PRINT BY THE VIDEO' if vp else ''}: {word}. {head}." + (" NOT TOLD: " + ("no replay gives a foot." if not use else f"under {ASKED} ft asked by them.") if word == "NOT TOLD" else "") + (f" ALL OF IT IS OF ONE REPLAY, {alone[0]}." if alone and len(rid) > 1 else "") + (f" ONE WALK'S, with {', '.join(out_)} thrown out before it." if out_ and use else "") + (" New ft without the moved windows' word are none." if T[0][1] == "GO" and T[1][1] != "GO" else ""))
    leave(word, numbers=r, table=T, thrown_out=out_, feet=[dict(kind=str(a), had=bool(b), is_=str(c), can=bool(d)) for a, b, c, d in zip(kind, had, what if use else np.full(len(k), ""), can)]); cut(f"{clock()} done.")
    if probe:
        probe(locals())
    return word


def nulls_all(R, own, stands, rid):
    """The nulls of every run whose feet may count: the walk's own with the replays in, and each replay's"""
    O = []
    for i in (stands, *rid.values()):
        if R.get(i) is not None:
            w, s = nulls(own[i]["n84"] if i in own else None, R[i]["r"], R[i]["b"]); O.append((w, f"{i}: {s}"))
    told = [w for w, _ in O if w != "NOT TOLD"]; return (worst(told) if told else "NOT TOLD"), ". ".join(s for _, s in O)


def shifted(P, mine, folder, by, read, stands):
    """The pool with these walks' windows moved as one: their photos, their own ground and so their lines, searched again as eave_carry.py found has it; the six stand where they did"""
    new, photos = {}, {}
    for w in mine:
        raw = folder[w][0]; own = P.own.get(raw); a = EV.grounds(*own) if own is not None else None; b = P.every if P.up.get(raw) is not None else None

        def ground(q, a=a, b=b):
            v = a(q - by[:2]) if a else np.full(len(q), np.nan); return np.where(np.isfinite(v), v, b(q)) if b and not np.isfinite(v).all() else v
        G = [p for p in read[raw][0] if (p["named"] or p["deep"]) and p["laid"] and P.up.get(raw) is not None]; go = lambda p: dict(p, C=p["C"] + by); D = [go(p) for p in G if p["deep"] and not p["smooth"]]; photos[w] = [go(p) for p in G if p["named"]]; new[w] = EE.searched(D, ground, EE.Asker(D))[1] if len(D) >= EE.LEAST else []  # noqa: E731
    return P.moved(new, photos)


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eave_replays_yard
        return eave_replays_yard.selftest(*a[1:], say=say)
    p = argparse.ArgumentParser(prog="eave_replays.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--replay", nargs=4, action="append", required=True); p.add_argument("--kept", required=True); p.add_argument("--name", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands", required=True); p.add_argument("--wrong"); p.add_argument("--no-eye", action="store_true"); p.add_argument("--jobs", type=int, default=4); o = p.parse_args(a)
    wrong = None if not o.wrong else [] if o.wrong == "none" else [int(v) for v in o.wrong.split("+")]
    if wrong and not set(wrong) <= set(UNNAMED):
        raise SystemExit(f"--wrong: some of {', '.join(map(str, UNNAMED))}, or none")
    import eave_show
    w = eave_show.quietly(lambda: run(o.out, o.made, [tuple(q) for q in o.walk], [tuple(q) for q in o.replay], o.kept, o.name, o.roofs, o.twin, o.stands, o.jobs, wrong, not o.no_eye, say), say)
    if w is None:
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
