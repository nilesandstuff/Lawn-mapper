"""
THE ONE CURE AFTER BETWEEN (core session, 2026-12-31; docs/TWIN-TUNING.md 6.98 (14)), built before a picture or a depth of the walk it is for was read. BENCH ONLY, as trunk_find.py is: the net's terms are research only. No number of (14) is a word here.

  python -I scan/tools/trunk_cure.py finds <finds.json> --graph <name> --graphdir <its files> --walk <raw> <photos> (each of the five) --new <raw> <photos' names> [--first <each walk's placing before the graph>] --paint <dir> --weights <file>
      1. was the laying good enough (VOID)      2. the five alone find, afresh. The file is KEPT by whoever calls, before the next
  python -I scan/tools/trunk_cure.py count <count.json> --finds <finds.json> (the same words, no paint, no weights)
      3. the count alone: how many of the finds 16 of the new walk's photos hold, crossing. By where its photos were taken: no picture of it is there to be read, and names without their pictures serve
  python -I scan/tools/trunk_cure.py ask <word.json> --finds <finds.json> --count <count.json> (the words of finds)
      4. the new walk painted, and the word on it alone. Refused unless the count kept says 8 or more, of these very finds, this graph and this code
  python -I scan/tools/trunk_cure.py --selftest [--jobs n]

The finder, the names, the ask, the votes and the bars are the frozen files' own (trunk_find.py and what it stands on), none of them touched. Here are only the order, what is refused, and (14)'s own table.
WHERE (14) LEAVES ROOM the stricter way is taken, and all of it is in this file: `laying` (1), `held_by` and `count` (3), `word_of` (4). Nothing here says what a find is, and a GO is of uprights.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import trunk_find as TF  # noqa: E402  (the frozen finder: what it imports it stands on)
import tie_plans  # noqa: E402
import trunk_cross as X  # noqa: E402
import trunk_outline as TO  # noqa: E402
import trunk_probe as T  # noqa: E402
import trunk_stripes as TS  # noqa: E402
import trunk_vote as TV  # noqa: E402

FT, pc, cut = T.FT, TS.pc, TS.cut
HOLD, SOME = 16, 8                                        # (14): photos of the new walk that hold a place; those of 8 to 16 are told beside
PLACES, FOUND = 8, 10                                     # (14) 3 and 4: places; (14) 2: finds counted
LAID, OFF_IN = .5, 8.                                     # (14) 1: of its photos; in
TIES = 8                                                  # (not (14)'s: under so many kept-back ties of the new walk its laying cannot be judged, and that is VOID too)
SHOWN, TIMES, UNDER = .45, 3., 2.                         # (14) 4
BESIDE = (1.25, 2.)                                       # ft: 15 and 24 in
WORD = {"GO": "uprights found again by a walk that had no part in finding them: not what they are, and not a walk as people make them; the eye of (5) comes next, the owner asked first", "STOP": "this net's way is closed, and the proof walk stays free for another", "BETWEEN": "and that is the end for this net: no second cure",
        "NOT TOLD": "it waits to be put together with the next new walk, one vote a place", "VOID": "nothing is told, and it is no STOP"}


def own_code():
    return hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()


def sha_of(f):
    return hashlib.sha256(open(f, "rb").read()).hexdigest()


def id_of(raw):
    return os.path.basename(os.path.normpath(raw)).split("-")[-1]


def keep(out, D):
    json.dump(TF._clean(D), open(out, "w"))


def ground_of(raws):
    """Each walk's own ground, from its points, as trunk_find.run has it"""
    import sky_open
    E = [sky_open.own_ground(w) for w in raws]; return TV.ground_cells([None if e is None else np.stack(e, 1) / FT for e in E])


# ---------------------------------------------------------------- 1: the laying

def print_of(folder, ids):
    """The graph as it placed these walks -> one print; and what is wrong with it for this, or None"""
    have = sorted(m.group(1) for f in os.listdir(folder) for m in [re.fullmatch(r"graph-(\d+)\.json", f)] if m); h = hashlib.sha256()
    if TF.PROOF in have or os.path.exists(os.path.join(folder, f"start-{TF.PROOF}.json")):
        raise SystemExit(f"this graph holds walk {TF.PROOF}, kept for the one proof: refused, nothing read")
    if any(f.startswith("start-") for f in os.listdir(folder)):
        raise SystemExit("this graph was begun from the live maps (start=live), which another walk took part in, and what it left there stands by that one: refused. The laying for this has no start=")
    if have != sorted(ids):
        raise SystemExit(f"this graph places {len(have)} walks, and it is to be the five and the new one and no other: refused")
    for i in sorted(ids):
        h.update(i.encode()); h.update(open(os.path.join(folder, f"graph-{i}.json"), "rb").read())
    try:
        g = json.load(open(os.path.join(folder, "graph.json")))
    except (OSError, ValueError):
        g = {}
    return h.hexdigest(), None if g.get("believe") is True and not g.get("stood_down") else "the laying does not believe itself"


def left_alone(raw, first):
    """What a laying LEFT of a walk keeps the placing it began with; and where that was itself a laying's (of a night another walk took part in) it keeps that one's sureness too, and would pass for laid by this. Such windows lose it, on this machine alone -> how many"""
    f = os.path.join(raw, "onref.json"); g = os.path.join(first or "", f"{id_of(raw)}.json")
    if not first or not os.path.exists(g):
        return 0
    row = lambda w: [float(w["M"].get(k) if w["M"].get(k) is not None else (k == "s")) for k in ("theta", "tx", "ty", "s")]; o, s = json.load(open(f)), json.load(open(g)); n = 0  # noqa: E731
    if s.get("by") != "the walks together" or not s.get("windows"):
        return 0
    W = np.array([row(w) for w in s["windows"]])
    for w in o.get("windows") or []:
        if w.get("sd") is not None and np.abs(W - row(w)).max(1).min() < 3e-5:
            w["sd"] = None; n += 1
    if n:
        json.dump(o, open(f, "w"))
    return n


def ties_off(back, new, raws):
    """The photo ties kept back from the laying that the new walk has with the others -> how far apart (in) the two walks stand there, and at which of them both ends were laid"""
    if not os.path.exists(back):
        return np.zeros(0), np.zeros(0, bool)
    Z = np.load(back); names = [str(x).split("-")[-1] for x in Z["walks"]]; by = {id_of(r): r for r in raws}; m = (Z["wa"] != Z["wb"]) & (np.array([names[i] == new for i in Z["wa"]], bool) | np.array([names[i] == new for i in Z["wb"]], bool)); at, left = {}, {}
    for e in "ab":
        at[e], left[e] = np.full((len(m), 2), np.nan), np.ones(len(m), bool)
        for i, w in enumerate(names):
            k = m & (Z["w" + e] == i)
            if k.any() and w in by:
                o = tie_plans.odo_at(by[w], Z["t" + e][k]); at[e][k] = tie_plans.put(by[w], o, Z["P" + e][k]); left[e][k] = tie_plans.left_at(by[w], o)
    d = np.hypot(*(at["a"] - at["b"]).T) / T.IN; ok = m & np.isfinite(d); return d[ok], ~(left["a"] | left["b"])[ok]


def laying(share, d, both):
    """(14) 1 -> why it is VOID, or None. The middle of all the new walk's kept-back ties, and of those with both ends laid: neither may be over 8 in"""
    if not share >= LAID:
        return f"{100 * share:.0f}% of the new walk's photos are laid, half wanted"
    if both.sum() < TIES:
        return f"{both.sum()} of the photo ties kept back are the new walk's with both ends laid, {TIES} wanted: how well it is laid cannot be said"
    a, b = float(np.median(d)), float(np.median(d[both])); return None if max(a, b) <= OFF_IN else f"the new walk's kept-back photo ties stand {a:.1f} in off in the middle, {b:.1f} where both ends were laid: {OFF_IN:g} at most"


def laid_in(o, say, D):
    """Step 1, for each of the three words: the graph's print and what is wrong with the laying -> its print, the new walk's laid photos, why VOID"""
    raws = [w[0] for w in o.walk] + [o.new[0]]; ids = [id_of(r) for r in raws]; TF.refuse([*raws, *ids], o.graph)
    if len(set(ids)) != len(ids):
        raise SystemExit("the new walk is one of the five, or a walk is named twice: refused")
    h, why = print_of(o.graphdir, ids); D.update(graph=o.graph, graph_print=h, code=TF.code_of(), own=own_code(), walks=len(ids)); n = [left_alone(r, o.first) for r in raws]
    if sum(n):
        say(f"  (of the windows of the placing {sum(n)} are as they were before this laying, of a night another walk took part in: not counted as laid.)")
    r = TS.photos_of(*o.new[:2]); of = max(r["of"], TF.named_in(o.new[0])); share = len(r["P"]) / of if of else 0.; d, both = ties_off(os.path.join(o.graphdir, "back.npz"), ids[-1], raws); why = why or laying(share, d, both)
    D.update(new=ids[-1], ids=ids[:-1], laid=len(r["P"]), of=of, ties=len(d), ties_laid=int(both.sum()), off=cut(d), off_laid=cut(d[both]))
    say(f"1. THE LAYING {o.graph}: of the new walk {len(r['P'])} photos are laid, of {of} that it has; its photo ties kept back, {len(d)} with the others stand {cut(d)} in off (20/50/80%), the {int(both.sum())} with both ends laid {cut(d[both])}." + (f" VOID: {why}." if why else " It serves.")); return h, r["P"], why


# ---------------------------------------------------------------- 2: the five alone find

def five(o, say, D):
    """The five walks' photos, painted and outlined, over THEIR ground -> their photos a walk, or why VOID"""
    TV._G["kinds"] = None; R = []
    for d in (d for w in o.walk for d in (w[1], w[0])):
        if TV._G["kinds"] is None and os.path.exists(os.path.join(d, "yard-kinds.json")):
            k = json.load(open(os.path.join(d, "yard-kinds.json"))); TV._G["kinds"] = k.get("kinds") if isinstance(k, dict) else k
    P, all_ = [], dict(laid=0, unread=0, no_band=0, unpainted=0)
    for i, w in enumerate(o.walk):
        r = TS.photos_of(*w[:2])
        if not r["P"]:
            return None, f"none of the photos of walk {i + 1} of the five is laid"
        R.append(r)
    for i, r in enumerate(R):
        Q, c = TF.photos_in(r["id"], r["P"], o.paint, o.weights, o.jobs); all_ = {k: all_[k] + c[k] for k in all_}; P.append(Q); say(f"  walk {i + 1} of the five: {c['laid']} photos laid, of {r['of']} there; {c['no_band']} do not hold the band; {len(Q)} painted and outlined ({c['new']} of them now), {c['unpainted']} NOT painted, {c['unread']} not read. {c['s']} s.")
    D["photos"] = all_
    if TF.too_few(all_):
        return None, f"{all_['unread'] + all_['unpainted']} of {all_['laid'] - all_['no_band']} photos of the five have no paint, over 1 in {TF.UNPAINTED}"
    return (P, None) if all(P) and TF.spells(P) else (None, "one of the five has no photo that holds the band")


def finds(o, say=TF.say):
    TO.held(); t0 = time.time(); D = dict(v=1, tool="trunk_cure", step="finds", word="VOID", finds=[])
    say(f"THE CURE AFTER BETWEEN (docs/TWIN-TUNING.md 6.98 (14)), steps 1 and 2: the code {TF.code_of()[:12]}, and this step's own {own_code()[:12]}. No lidar and no twin; nothing below says what a find IS."); _, _, why = laid_in(o, say, D)
    if not why:
        TV._G["ground"] = ground_of([w[0] for w in o.walk]); P, why = five(o, say, D)
    if why:
        D["why"] = why; say(f"THIS RUN: VOID. {why}. {WORD['VOID'][0].upper()}{WORD['VOID'][1:]}."); keep(o.out, D); return D
    b, R = TF.search(P, o.jobs, turns=False); r = R[-1]; F = TF.dress(r["up"], b, TV._G["ground"]); D["finds"] = [{k: v for k, v in f.items() if k not in ("use", "hits")} for f in F]; D["bars"] = [r["first"], r["bar"]]; n = sum(not f["apart"] for f in F); D["counted"] = n; D["word"] = "KEPT" if n >= FOUND else "NOT TOLD"
    say(f"2. THE FIVE ALONE FIND, afresh in this graph: bars {r['first'] or 'none'}, {r['bar'] or 'none'}; {len(F)} finds, {n} of them counted" + (", the rest told apart by name: " + ", ".join(f"{k} {sum(f['apart'] == k for f in F)}" for k in sorted({f["apart"] for f in F if f["apart"]})) if len(F) > n else "") + (f"; thick {cut([24 * f['r'] for f in F])} in, {cut([f['photos'] for f in F])} photos outline each (20/50/80%)" if F else "") + f". {time.time() - t0:.0f} s.")
    if n < FOUND:
        D["why"] = f"{n} finds counted, {FOUND} wanted"; say(f"NOT TOLD: {D['why']}. No photo of the new walk is asked or painted.")
    keep(o.out, D); return D


# ---------------------------------------------------------------- 3: the count alone

def blank(p):
    """A photo of the new walk as the finder has one read, but with NO picture: a flat one of the size it would be read at. Its bearing, its band's middle line and the bearings it holds hang on its place, its turn, its lens and the ground alone -> it, with no outline"""
    import edges as ED
    w, h = p["wh"]; im = np.zeros((ED.TALL, int(round(w * ED.TALL / h))), np.uint8); return dict(TV.read_one(dict(p, im=im, L=np.asarray(p["lens"]) * np.tile([im.shape[1] / w, im.shape[0] / h], 2))), s=np.zeros((0, 4)))


def held_by(S, u):
    """A place, by the plain look: how many photos of these spells have it 2 to 45 ft off and within their bearings, and how sure those bearings make it (in)"""
    n, I = 0, np.zeros((2, 2))
    for s in S:
        v = u - s.C; d = np.hypot(*v.T); az = np.arctan2(v[:, 0], v[:, 1]); a = TV.wrap(az - s.arg[2]); g = (d < TV.FAR) & (d > TV.NEAR) & (a > s.arg[3] + .02) & (a < s.arg[4] - .02); n += int(g.sum()); y = np.stack([np.cos(az[g]), -np.sin(az[g])], 1) / (TV.TB * d[g] + TV.TI)[:, None]; I += y.T @ y
    return n, TV.sure(I)


def held(b, mine, f):
    """How many photos hold a find, and how sure: the least of the plain look at its own place and of the finder's own ask, which may slide 9 in"""
    n, a = held_by([b.S[i] for i in mine], np.asarray(f["at"], float)); q = b.ask(np.asarray(f["at"], float), f["r"], mine); return min(n, q[1]), max(a, q[2])


def as_votes(F, k):
    return len(TS.votes([dict(at=np.asarray(F[i]["at"], float), score=0., moved=[]) for i in k]))


def count(F, P):
    """The finds F asked where the new walk's photos P (blank) stand -> the numbers in F of those counted that 16 hold, crossing; of those that 8 to 15 do; all of it by place alone"""
    S = TF.spells([P])
    if not S:
        return [], []
    b = X.B(S); mine = np.arange(len(S)); H = {i: held(b, mine, f) for i, f in enumerate(F) if not f["apart"]}; ok = [i for i, (_, a) in H.items() if a <= TV.AXIS]; return [i for i in ok if H[i][0] >= HOLD], [i for i in ok if SOME <= H[i][0] < HOLD]


def kept_finds(o, D, say):
    """The kept finds, if they are this graph's and this code's -> their file's content, and why VOID"""
    K = json.load(open(o.finds)); _, P, why = laid_in(o, say, D); D["finds_sha"] = sha_of(o.finds)
    if K.get("tool") != "trunk_cure" or K.get("step") != "finds" or K.get("word") not in ("KEPT", "NOT TOLD", "VOID"):
        raise SystemExit("this is no file of kept finds: refused")
    if K["word"] != "KEPT":
        raise SystemExit(f"the kept finds say {K['word']}: refused, nothing is asked of the new walk")
    if (K["new"], K["ids"]) != (D["new"], D["ids"]):
        raise SystemExit("the kept finds are of other walks: refused")
    return K, P, why or (None if K["graph_print"] == D["graph_print"] else "the finds were made in another graph than this") or (None if K["code"] == D["code"] else "the finder's code is not what it was when the finds were made")


def counted(o, say=TF.say):
    D = dict(v=1, tool="trunk_cure", step="count", word="VOID"); say(f"THE CURE AFTER BETWEEN (6.98 (14)), step 3, the count alone: the code {TF.code_of()[:12]}. No paint, no picture and no net of the new walk is read."); K, L, why = kept_finds(o, D, say)
    if why:
        D["why"] = why; say(f"THIS RUN: VOID. {why}. {WORD['VOID'][0].upper()}{WORD['VOID'][1:]}."); keep(o.out, D); return D
    TV._G.update(kinds=None, ground=ground_of([w[0] for w in o.walk] + [o.new[0]])); P = [p for p in TV.many(blank, L, o.jobs) if p["span"] is not None]; F = K["finds"]; ask, some = count(F, P); n, m = as_votes(F, ask), as_votes(F, some); D.update(ask=ask, some=some, places=n, places_some=m, band=len(P), word="COUNTED" if n >= PLACES else "NOT TOLD")
    say(f"3. THE COUNT ALONE: {len(P)} of the new walk's {len(L)} laid photos hold the band. Of {K['counted']} finds counted, {HOLD} or more of them hold {len(ask)}, crossing: {n} places. ({SOME} to {HOLD - 1} hold {len(some)} more: {m} places, told beside and in no word.)")
    if n < PLACES:
        D["why"] = f"{n} places, {PLACES} wanted"; say(f"NOT TOLD: {D['why']}. No share is told; {WORD['NOT TOLD']}. No photo of the new walk is to be painted.")
    else:
        say(f"{n} places, {PLACES} wanted: the new walk may be painted and asked (step 4).")
    keep(o.out, D); return D


# ---------------------------------------------------------------- 4: the word

def word_of(V):
    """(14)'s table, on the votes of the new walk alone -> the word, what it rests on"""
    e = 1e-9; S, P_, M, Y = TS.shares(V); n = len(V)
    if n < PLACES:
        return "NOT TOLD", f"{n} places could be asked, {PLACES} wanted"
    if not all(map(math.isfinite, (S, P_, M, Y))):
        return "NOT TOLD", "no moved place could be asked, so there is nothing to set the places against"
    if S >= SHOWN - e and S >= TIMES * M - e and P_ <= Y + e:
        return "GO", f"shown {pc(S)}, 45% wanted, and {TIMES:g} times the moved; passed over no more than the moved"
    if S < UNDER * M - e:
        return "STOP", f"shown under {UNDER:g} times as often as the moved places"
    miss = [t for t, bad in ((f"shown {pc(S)}, 45% wanted", S < SHOWN - e), (f"shown under {TIMES:g} times the moved", S < TIMES * M - e), ("passed over more often than the moved", P_ > Y + e)) if bad]; return "BETWEEN", "no STOP, and for a GO: " + ", ".join(miss)


def askings(b, mine, F, k, least):
    """Finds k asked of the new walk's spells, and their eight moved places by the same two conditions, those within 2 ft of any find left out -> askings as trunk_find.left_out has them"""
    at = np.array([f["at"] for f in F], float).reshape(-1, 2); out = []; may = lambda q: q[1] >= least and q[2] <= TV.AXIS  # noqa: E731
    for i in k:
        q = b.ask(at[i], F[i]["r"], mine)
        if may(q):
            out.append(dict(at=at[i], score=q[0], held=q[1], find=i, moved=[(v, z[0]) for v, z in ((v, b.ask(v, F[i]["r"], mine)) for v in TS.moved(at[i], at)) if may(z)]))
    return out


def told(V):
    s = TS.shares(V); return f"{len(V)} places; SHOWN {pc(s[0])}, moved places {pc(s[2])}; PASSED OVER {pc(s[1])}, moved places {pc(s[3])}"


def judge(P, F, ask, some, D, say):
    """The word, from six walks of outlined photos (the new one the last; the tables of what comes by chance are of all six, as the frozen judge has them), the finds and which of them the count let be asked"""
    S = TF.spells(P); b = X.B(S); mine = np.array([i for i, s in enumerate(S) if s.walk == len(P) - 1], int); A = askings(b, mine, F, ask, HOLD); V = TS.votes(A); w, why = word_of(V); D.update(word=w, why=why, votes=[v[:4] for v in V], askings=[dict(a, moved=[z for _, z in a["moved"]]) for a in A])
    if w == "NOT TOLD":                                   # (no share is told of so few)
        D.update(votes=[], askings=[]); say(f"4. NOT TOLD: {why}. No share is told; {WORD[w]}."); return D
    say(f"4. THE NEW WALK ASKED, on it alone, {HOLD} of its photos and more, crossing, 9 in of leeway: {told(V)}."); beat = [a["score"] > max(z for _, z in a["moved"]) for a in A if a["moved"]]; out = []
    for ft in BESIDE:
        Q = TS.votes(askings(X.B(S, slide=ft), mine, F, ask, HOLD)); D[f"beside_{12 * ft:.0f}in"] = [v[:4] for v in Q]; out.append(f"with {12 * ft:.0f} in of leeway {told(Q)}")
    Q = TS.votes(askings(b, mine, F, some, SOME)); D["beside_some"] = [v[:4] for v in Q]; D["beat"] = [sum(beat), len(beat)]; out.append(f"held by {SOME} to {HOLD - 1}: " + (told(Q) if Q else "none")); say("  BESIDE, in no word: " + "; ".join(out) + f"; {sum(beat)} of {len(beat)} finds asked beat all their own moved places. ((13)'s teller is not run again: (15).)"); say(f"THE WORD OF (14): {w}: {why}. {WORD[w][0].upper()}{WORD[w][1:]}."); return D


def asked(o, say=TF.say):
    C = json.load(open(o.count)); D = dict(v=1, tool="trunk_cure", step="word", word="VOID")
    if C.get("tool") != "trunk_cure" or C.get("step") != "count" or C.get("word") != "COUNTED" or not C.get("places", 0) >= PLACES:
        raise SystemExit(f"the count kept does not say {PLACES} or more ({C.get('word')}, {C.get('places', 0)} places): refused, and no photo of the new walk is painted")
    if C.get("finds_sha") != sha_of(o.finds):
        raise SystemExit("the finds are not the ones the count was made of: refused, and no photo of the new walk is painted")
    TO.held(); say(f"THE CURE AFTER BETWEEN (6.98 (14)), step 4, the word: the code {TF.code_of()[:12]}, and this step's own {own_code()[:12]}"); K, L, why = kept_finds(o, D, say); F = K["finds"]; P = None

    def void(why):
        D.update(word="VOID", why=why); say(f"THIS RUN: VOID. {why}. {WORD['VOID'][0].upper()}{WORD['VOID'][1:]}."); keep(o.out, D); return D
    if why:
        return void(why)
    TV._G.update(kinds=None, ground=ground_of([w[0] for w in o.walk] + [o.new[0]])); again = count(F, [p for p in TV.many(blank, L, o.jobs) if p["span"] is not None])
    if [list(a) for a in again] != [C["ask"], C["some"]]:
        return void("the count does not come out again as it is kept")
    P, why = five(o, say, D)
    if why:
        return void(why)
    TV._G["kinds"] = None; Q, c = TF.photos_in(D["new"], L, o.paint, o.weights, o.jobs); D["photos_new"] = c; say(f"  the new walk: {c['laid']} photos laid; {c['no_band']} do not hold the band; {len(Q)} painted and outlined ({c['new']} of them now), {c['unpainted']} NOT painted, {c['unread']} not read. {c['s']} s.")
    if TF.too_few(c):
        return void(f"{c['unread'] + c['unpainted']} of the new walk's {c['laid'] - c['no_band']} photos have no paint, over 1 in {TF.UNPAINTED}")
    judge([*P, Q], F, C["ask"], C["some"], D, say); keep(o.out, D); return D


# ---------------------------------------------------------------- what must hold before a real photo is read

BAD = []


def hold(what, ok, say_=""):
    TF.say(f"  {'ok  ' if ok else 'BAD '} {what}{': ' + str(say_) if say_ != '' else ''}"); BAD.extend([] if ok else [what])


def _yard(D, seed, n, walks, new, off=0., names=("11", "12", "13", "14", "15", "16"), g=None):
    """A made-up lot in files, as the store has it: flat ground, n posts, five walks through it and a new one, each in a frame of its own; the photos all one flat grey (they show nothing), and their paint made of where the posts stand. new: (photos, how far aside of the posts ft); off: in, how far the new walk's ties stand off -> the walks' folders, the posts, each photo's paint"""
    import cv2
    import trunk_paint as TPA
    g = np.random.default_rng(seed); U = []
    while len(U) < n:
        u = g.uniform([-26, -16], [26, 16])
        if all(np.hypot(*(u - v[:2])) > 5.5 for v in U):
            U.append(np.r_[u, g.uniform(.3, .55)])
    U = np.array(U); os.makedirs(f"{D}/g"); os.makedirs(f"{D}/paint"); out, A = [], {}; blank_ = np.zeros((T.NY, T.NX)); ok, jpg = cv2.imencode(".jpg", np.random.default_rng(1).integers(118, 122, (640, 290)).astype(np.uint8)); jpg = jpg.tobytes(); s = hashlib.sha256(jpg).hexdigest(); ga, gw = (np.arange(72) + .5) / 72 * 290, (np.arange(160) + .5) / 160 * 640; V = np.stack(np.meshgrid((ga - 145) / 447, (gw - 320) / 447), -1); paints = {}
    for w, name in enumerate(names):
        m, far = (walks, 0.) if w < 5 else new; t = np.arange(m) / m * 2 * math.pi * (1 if w % 2 else -1) + w; C = np.c_[(29 + w % 5) * np.cos(t), (19 + w % 5) * np.sin(t) + far, np.full(m, 5.)]; a = np.arctan2(*(-(C[:, :2] - [0, far])).T) + (.5 * np.sin(np.arange(m) / 3. + w) if far < 60 else math.pi); shots, G = [], []
        for c, b in zip(C, a):
            d, r = np.array([math.sin(b), math.cos(b), 0]), np.array([math.cos(b), -math.sin(b), 0]); shots.append((c * FT, np.stack([r, [0, 0, -1.], d], 1), blank_)); v = V[..., :1] * r + d - V[..., 1:] * [0, 0, 1.]; p = np.zeros((160, 72), np.float32); h = np.hypot(v[..., 0], v[..., 1]); az = np.arctan2(v[..., 0], v[..., 1])
            for u in U:
                e = np.hypot(*(u[:2] - c[:2])); z = 5 + v[..., 2] / h * e; p[(np.abs(T.wrap(az - math.atan2(*(u[:2] - c[:2])))) < u[2] / e) & (z > 0) & (z < 9)] = .95
            G.append(p)
        (raw, _, _), at = T._files(f"{D}/{name}", shots, .7 * w, (3. * w - 5, 4. - w), 1. - .01 * w, 90. + w, 0.); A[name] = at
        for f in range(m):
            open(f"{raw}/key-{f:04d}.jpg", "wb").write(jpg)
        o = json.load(open(f"{raw}/onref.json")); o["windows"] = [dict(x, sd=.03, M=dict(x["M"], tx=3. * w - 5)) for x in o["windows"]]; json.dump(o, open(f"{D}/g/graph-{name}.json", "w")); json.dump(o, open(f"{raw}/onref.json", "w")); json.dump(dict(kinds=["lawn"]), open(f"{raw}/yard-kinds.json", "w")); out.append((raw, raw))
        paints[name] = (s, G); TF._X["have"] = {f"key-{i:04d}.jpg": (s, q, np.where(q > .5, TPA.TRUNK, TPA.NAMES.index("bush")).astype(np.uint8)) for i, q in enumerate(G)}; TF.keep_paint(name, f"{D}/paint" if w < 5 else f"{D}/later", [])
    k = 40; pt = g.uniform(-6, 6, (k, 2)); at = lambda n_, e, n__: A[n_](np.array([e, n__, 1.])); wa, wb = np.full(k, 5), np.arange(k) % 5; P = [[(lambda v: [v[0], -v[2], v[1]])(np.asarray(at(names[w], *(q + dv)))) for q, w in zip(pt, W)] for W, dv in ((wa, np.array([off * T.IN, 0])), (wb, np.zeros(2)))]; tt = 10. + g.integers(5, min(new[0], walks) - 5, (2, k)); np.savez(f"{D}/g/back.npz", walks=np.array(names), wa=wa, wb=wb, ta=tt[0], tb=tt[1], Pa=np.array(P[0]), Pb=np.array(P[1])); json.dump(dict(believe=True), open(f"{D}/g/graph.json", "w")); return out, U


def _words(D, R, out, **k):
    return argparse.Namespace(**dict(dict(out=f"{D}/{out}", walk=R[:5], new=R[5], graph="made", graphdir=f"{D}/g", first=None, paint=f"{D}/paint", weights=None, jobs=1, finds=f"{D}/finds.json", count=f"{D}/count.json"), **k))


def refused(f, *a, **k):
    try:
        f(*a, **k); return ""
    except SystemExit as e:
        return str(e)


def selftest(n=1):
    t0 = time.time(); BAD.clear(); TF.say(f"trunk_cure, its self-test: the finder's code {TF.code_of()[:12]}, {n} at a time"); v = lambda s, m, k, p=0., z=.1: [(s, p, m, z, [])] * k  # noqa: E731
    for want, a in (("GO", v(.45, .15, 8)), ("NOT TOLD", v(.9, .1, 7)), ("BETWEEN", v(.44, .1, 8)), ("BETWEEN", v(.45, .16, 8)), ("BETWEEN", v(.9, .1, 20, .2)), ("STOP", v(.19, .1, 8)), ("BETWEEN", v(.2, .1, 8)), ("NOT TOLD", v(.9, math.nan, 8)), ("NOT TOLD", []), ("STOP", v(.1, .3, 9, .5))):
        w = word_of(a); hold(f"the word {want}", w[0] == want, "" if w[0] == want else w)
    y = lambda k, m, x: (np.full(k + m, float(x)), np.arange(k + m) < k)  # noqa: E731
    L = [(.5, *y(8, 0, 8)), (.499, *y(20, 0, 1)), (.9, *y(20, 0, 8.1)), (.9, *y(7, 40, 1)), (.9, np.r_[np.full(20, 1.), np.full(30, 20.)], np.arange(50) < 20), (.9, np.zeros(0), np.zeros(0, bool)), (0., *y(9, 0, 1))]; hold("the laying: half laid and 8 in serve; under half, over 8 in by all ties or by those laid, under 8 ties to say so: VOID", [laying(*a) is None for a in L] == [True] + [False] * 6)
    TV._G.update(kinds=None, ground=np.zeros((0, 4))); f = [dict(at=[0., 0.], r=.4, apart=None)]; got = []
    for k, arc in ((16, 1.5), (15, 1.5), (8, 1.5), (7, 1.5), (30, .004)):      # (so many photos about a place, 14 ft off, over an arc; and thirty from one side of it, whose bearings do not cross)
        a = np.linspace(0, arc, k); got.append(tuple(map(len, count(f, [dict(c=np.array([-14 * math.sin(x), -14 * math.cos(x), 5.]), m=x, span=(-.3, .3), k=0., s=np.zeros((0, 4)), t=float(i), spell=i // 12 if i < 24 else 2) for i, x in enumerate(a)]))))
    hold("16 photos hold a place, 15 and 8 are told beside, 7 are not; nor 30 that do not cross", got == [(1, 0), (0, 1), (0, 1), (0, 0), (0, 0)], got)
    with tempfile.TemporaryDirectory() as top:
        # a lot whose new walk goes round it: enough held, all three steps
        D = f"{top}/a"; os.makedirs(D); R, U = _yard(D, 5, 16, 72, (150, 0.)); loud = []; say = lambda *a: loud.append(str(a[0])); f = finds(_words(D, R, "finds.json", jobs=n), say); at = np.array([x["at"] for x in f["finds"]]).reshape(-1, 2); near = sum(np.hypot(*(U[:, :2] - u).T).min() < 1 for u in at)  # noqa: E731
        hold("the five alone find, and what they find stands there", f["word"] == "KEPT" and near >= .9 * len(at), f"{len(at)} finds of {len(U)} posts, {near} within 12 in ({time.time() - t0:.0f} s)"); sha = sha_of(f"{D}/finds.json"); hold("with no paint of the new walk there", not os.path.exists(f"{D}/paint/paint-16.npz"))
        # (the pictures of the new walk taken away: names of some bytes in their place)
        os.makedirs(f"{D}/names")
        for x in os.listdir(R[5][0]):
            if x.endswith(".jpg"):
                os.replace(f"{R[5][0]}/{x}", f"{D}/names/{x}")
        os.makedirs(f"{D}/bare")
        for x in os.listdir(f"{D}/names"):
            open(f"{D}/bare/{x}", "wb").write(b"\0" * 1200)
        c = counted(_words(D, [*R[:5], (R[5][0], f"{D}/bare")], "count.json", jobs=n), say); hold("enough held: the count says so, from names alone", c["word"] == "COUNTED" and c["places"] >= 8, f"{c.get('places')} places ({time.time() - t0:.0f} s)"); hold("the count leaves the finds as they were kept, and paints nothing", sha_of(f"{D}/finds.json") == sha == c["finds_sha"] and not os.path.exists(f"{D}/paint/paint-16.npz"))
        a, b = (sorted((round(p["t"], 3), *np.round(p["span"], 9), round(p["m"], 9), round(p["k"], 9)) for p in TV.many(h, TS.photos_of(R[5][0], d)["P"], n) if p["span"] is not None) for h, d in ((blank, f"{D}/bare"), (TV.read_one, f"{D}/names"))); hold("a photo without its picture holds what it holds with it", a == b and len(a) > 100, len(a))
        R = [*R[:5], (R[5][0], f"{D}/names")]; w = asked(_words(D, R, "word.json", jobs=n), say); hold("step 4 with no paint of the new walk and no net: VOID", w["word"] == "VOID" and "no paint" in w["why"], w.get("why")); os.replace(f"{D}/later/paint-16.npz", f"{D}/paint/paint-16.npz"); w = asked(_words(D, R, "word.json", jobs=n), say); hold("painted by what stands there: GO", w["word"] == "GO" and len(w["votes"]) >= 8, (w["word"], w.get("why"), f"{time.time() - t0:.0f} s"))
        z = dict(np.load(f"{D}/paint/paint-16.npz")); np.savez(f"{D}/paint/paint-16.npz", **dict(z, grid=0 * z["grid"])); w0 = asked(_words(D, R, "none.json", jobs=n), say); hold("a new walk whose net outlines nothing: never a GO", w0["word"] in ("STOP", "BETWEEN"), w0["word"]); np.savez(f"{D}/paint/paint-16.npz", **dict(z, grid=np.roll(z["grid"], 7, 0))); w1 = asked(_words(D, R, "other.json", jobs=n), say); hold("each photo given another's paint: never a GO", w1["word"] in ("STOP", "BETWEEN"), w1["word"])
        # what step 4 refuses
        def twist(name, src, **k):
            json.dump(dict(json.load(open(f"{D}/{src}")), **k), open(f"{D}/{name}", "w")); return f"{D}/{name}"
        q = [refused(asked, _words(D, R, "x.json", count=twist("c1.json", "count.json", word="NOT TOLD", places=7)), say), refused(asked, _words(D, R, "x.json", count=twist("c2.json", "count.json", places=7)), say), refused(asked, _words(D, R, "x.json", count=twist("c3.json", "count.json", word="VOID")), say), refused(asked, _words(D, R, "x.json", finds=twist("f1.json", "finds.json", counted=99)), say), refused(asked, _words(D, R, "x.json", count=f"{D}/finds.json"), say)]; hold("step 4 is refused where the count kept is under 8, VOID or none, and where the finds are not the ones counted; nothing is written", all("refused" in x for x in q) and not os.path.exists(f"{D}/x.json"), [x[:30] for x in q] if not all(q) else "")
        q = [refused(counted, _words(D, R, "x.json", finds=twist("f2.json", "finds.json", word=x)), say) for x in ("NOT TOLD", "VOID")]; hold("step 3 is refused where the finds kept are too few or VOID", all("refused" in x for x in q)); u = counted(_words(D, R, "x.json", finds=twist("f3.json", "finds.json", code="other")), say)["word"], counted(_words(D, R, "x.json", finds=twist("f4.json", "finds.json", graph_print="other")), say)["word"]; hold("finds of another code or another graph: VOID", u == ("VOID", "VOID"), u)
        os.replace(f"{D}/g/graph-15.json", f"{D}/five"); q = [refused(finds, _words(D, R, "x2.json"), say)]; json.dump({}, open(f"{D}/g/graph-15.json", "w")); json.dump({}, open(f"{D}/g/graph-{TF.PROOF}.json", "w")); q.append(refused(finds, _words(D, R, "x2.json"), say)); os.remove(f"{D}/g/graph-{TF.PROOF}.json"); json.dump({}, open(f"{D}/g/start-15.json", "w")); q.append(refused(finds, _words(D, R, "x2.json"), say)); os.remove(f"{D}/g/start-15.json"); os.replace(f"{D}/five", f"{D}/g/graph-15.json")
        q += [refused(finds, _words(D, R, "x2.json", graph=x), say) for x in ("ln1", "LN1")] + [refused(finds, _words(D, [*R[:5], (f"{D}/raw-{TF.PROOF}", D)], "x2.json"), say), refused(finds, _words(D, [*R[:5], R[2]], "x2.json"), say)]; hold(f"refused: a graph of other walks, one with walk {TF.PROOF}, one begun from the live maps, ln1, that walk itself, a new walk that is one of the five", all("refused" in x for x in q) and not os.path.exists(f"{D}/x2.json"), [x[:40] for x in q] if not all(q) else "")
        # a laying that is no good, three ways; and one left where another night had laid it
        def lay_void(what, undo):
            r = finds(_words(D, R, "v.json"), say); hold(f"{what}: VOID, and no find", r["word"] == "VOID" and r["finds"] == [], r.get("why")); undo()
        g = f"{D}/g/graph.json"; json.dump(dict(believe=False), open(g, "w")); lay_void("a laying that stood down", lambda: json.dump(dict(believe=True), open(g, "w"))); f6 = f"{R[5][0]}/onref.json"; was = open(f6).read(); o_ = json.loads(was); m = len(o_["windows"]); json.dump(dict(o_, windows=[dict(x, sd=x["sd"] if i < .45 * m else None) for i, x in enumerate(o_["windows"])]), open(f6, "w")); lay_void("under half laid", lambda: open(f6, "w").write(was))
        os.makedirs(f"{D}/first"); json.dump(dict(o_, windows=o_["windows"][int(.4 * m):]), open(f"{D}/first/16.json", "w")); r = finds(_words(D, R, "v.json", first=f"{D}/first"), say); hold("over half of it left where another night's laying had it: VOID", r["word"] == "VOID" and "photos are laid" in r["why"], r.get("why")); open(f6, "w").write(was)
        B = dict(np.load(f"{D}/g/back.npz")); np.savez(f"{D}/g/back.npz", **dict(B, Pa=B["Pa"] + [9.5 * T.IN, 0, 0])); lay_void("the new walk's kept-back ties 9.5 in off", lambda: None); os.remove(f"{D}/g/back.npz"); lay_void("no tie kept back", lambda: np.savez(f"{D}/g/back.npz", **B))
        r = finds(_words(D, R, "v.json", paint=f"{D}/nothing"), say); hold("the five with no paint: VOID", r["word"] == "VOID" and r["finds"] == [], r.get("why")); D0 = D
        # the same new walk 75 ft off: hardly any held
        a = json.loads(was); c_, s_, z = math.cos(3.5), math.sin(3.5), a["windows"][0]["M"]["s"]
        for x in a["windows"]:
            x["M"]["ty"] += 75 * FT
        for x in (f6, f"{D}/g/graph-16.json"):
            json.dump(a, open(x, "w"))
        np.savez(f"{D}/g/back.npz", **dict(B, Pa=B["Pa"] - np.r_[np.linalg.solve(z * np.array([[c_, -s_], [s_, c_]]), [0, 75 * FT]), 0])); mark = len(loud); h = print_of(f"{D}/g", ["11", "12", "13", "14", "15", "16"])[0]; c = counted(_words(D, [*R[:5], (R[5][0], f"{D}/bare")], "few.json", finds=twist("f5.json", "finds.json", graph_print=h), jobs=n), say); text = "\n".join(loud[mark:]); hold("not enough held: NOT TOLD, and no share is told", c["word"] == "NOT TOLD" and c["places"] < 8 and "SHOWN" not in text and "%" not in text.split("3. THE COUNT")[1], f"{c.get('places')} places ({time.time() - t0:.0f} s)"); hold("and step 4 is refused there", "refused" in refused(asked, _words(D, R, "x3.json", finds=f"{D}/f5.json", count=f"{D}/few.json"), say) and not os.path.exists(f"{D}/x3.json"))
        # a lot with next to nothing in it
        D = f"{top}/c"; os.makedirs(D); q, _ = _yard(D, 7, 5, 40, (40, 0.)); f = finds(_words(D, q, "finds.json", jobs=n), say); hold("under 10 finds: NOT TOLD, and the count is refused", f["word"] == "NOT TOLD" and "refused" in refused(counted, _words(D, q, "count.json"), say), f.get("why")); D = D0
        import trunk_find_test as TT
        text = "\n".join(loud); hold("the log holds no photo's name, no place, no nan, no line too long, and calls no find a tree or a trunk", not re.search(r"key-|\bnan\b|raw-|/tmp|\b1[67]\d{11}\b", text) and max(map(len, loud)) <= 890 and not TT.calls_it(text), (max(map(len, loud)), re.findall(r"key-|\bnan\b|raw-|/tmp", text)[:3], TT.calls_it(text)[:2]))
    if BAD:
        raise SystemExit(f"trunk_cure: DOES NOT HOLD: {'; '.join(BAD)}")
    TF.say(f"trunk_cure: ok ({time.time() - t0:.0f} s)")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 1)
    p = argparse.ArgumentParser(prog="trunk_cure.py", description="see the head of this file"); s = p.add_subparsers(dest="do", required=True)
    for k in ("finds", "count", "ask"):
        r = s.add_parser(k); r.add_argument("out"); r.add_argument("--graph", required=True); r.add_argument("--graphdir", required=True); r.add_argument("--first"); r.add_argument("--walk", nargs=2, action="append", required=True); r.add_argument("--new", nargs=2, required=True); r.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
        if k != "finds":
            r.add_argument("--finds", required=True)
        if k == "ask":
            r.add_argument("--count", required=True)
        if k != "count":
            r.add_argument("--paint", default="paint"); r.add_argument("--weights")
    o = p.parse_args(a)
    if len(o.walk) != 5:
        raise SystemExit("the five, each as --walk <raw> <photos>, and the new one as --new")
    return dict(finds=finds, count=counted, ask=asked)[o.do](o)


if __name__ == "__main__":
    main(sys.argv[1:])
