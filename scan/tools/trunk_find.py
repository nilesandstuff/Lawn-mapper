"""
UPRIGHTS BY A TAUGHT OUTLINE (core session, 2026-12-30; docs/TWIN-TUNING.md 6.98, whose rule is frozen: no number of it is a word here). BENCH ONLY: the net grew from NVIDIA's weights, whose terms are research only, and no live step reads anything of this.

6.86 let every upright stripe of a photo vote (some 54 false ones a row). Here only what a taught net paints as a stem votes: the paint of one photo is held over the band about the horizon, and gives a few outlines, each a bearing and an angle of width.
Bearings of one thing from many places meet at one spot, and its thickness comes out the same at every distance.

    python -I scan/tools/trunk_find.py run <out.json> --graph <run> --walk <raw> <photos> <anything>.. [--twin <clean.npz> <twin-map.json>] [--tapped <raw> <photos>] [--weights <seg.safetensors>] [--paint <folder>] [--gate <the other lot's out.json>] [--upto gate] [--draw <folder> <run>] [--jobs <n>]
    python -I scan/tools/trunk_find.py both <out.json> <one lot's out.json> <the other's>
    python -I scan/tools/trunk_find.py --selftest [--jobs <n>]                 (trunk_find_test.py: made-up woods alone, no net wanted)

ONE RUN READS ONE LOT, in this order:
  1. its laid photos, as trunk_stripes.py has them (photos_of: spells of 12, inside one the phone's own path; trunk_vote.read_one: the band, 6.86's stripes, the yard labeller's names); from there on only those that hold the band
  2. each painted once (trunk_paint.py) and outlined (trunk_outline.py; both frozen). Kept in <paint>/paint-<walk>.npz, PRIVATE: the chance small, the winning names, the outlines; a photo is painted again only if its bytes, the net or trunk_paint.py changed
  3. GATE TWO (4): are the KNOWN uprights shown? The owner's taps in their own walk, and the twin's. A STOP ends the run there. Both sets go into ONE run, for only both together can fail. The lot that has neither is told by --gate what the other lot's run said; without that it is painted, and no finder runs
  4. the finder (trunk_cross.py), its two bars, the names; then each walk left out in turn: THE JUDGE'S PLACES of this lot, kept
THE WORD IS TOLD BY `both` ALONE: (5) puts both lots together. It asks gate two once more, of what either file holds of it. It is VOID if the two runs are of different code.

NOTHING HERE SAYS WHAT A FIND IS. Posts outlined from every side pass all of it; the eye of (5) and the proof of (7) 6 are not built, and walk 1798409126535 and the graph ln1 are refused.
No lidar is read. The twin and the owner's taps only ask the net its question; they find, drop, move and name nothing. What is named part of a building, a fence or a deck is told apart, never dropped. What is not found is NOT KNOWN.
Inside, all is in feet on the map. The log: counts, shares and inches. The out file, the paint and the drawings are private.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
import zipfile

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import photo_ties as PT  # noqa: E402
import trunk_cross as X  # noqa: E402
import trunk_outline as TO  # noqa: E402
import trunk_paint as TP  # noqa: E402
import trunk_probe as T  # noqa: E402
import trunk_stripes as TS  # noqa: E402
import trunk_vote as TV  # noqa: E402

cv2.setNumThreads(1)
FT, say, pc, cut = T.FT, T.say, TS.pc, TS.cut
PROOF, PROOF_GRAPH = T.PROOF, "ln1"                       # (7) 6: kept for the one proof, which is not built
NULLS, DRAWS, AGAIN = ("turned", "dealt", "spell"), 5, 3  # (2) 5: how often each null is drawn; for the second bar in the turns
LEEWAY, WIDER = 1.75, 2.                                  # ft: gate two's 21 in; the laying's test, 24 in ((2) 4's own 9 in is trunk_cross.B's)
THINGS, KNOWN, TIMES = 6, .25, 1.3                        # (4): a set fails
UNPAINTED = 20                                            # (5): VOID over 1 photo in so many
CALLS = dict(tree_trunk="trunk", pole="pole", building="building", fence="fence")      # (2) 6: of the net's 64 names, those told, and the word for each
CODE = ("trunk_paint.py", "trunk_outline.py", "trunk_vote.py", "trunk_cross.py", "trunk_find.py", "trunk_stripes.py", "trunk_probe.py", "edges.py", "eaves.py", "photo_ties.py", "sky_open.py", "tune_clean.py")
_X = {}                                                   # what the processes share: the photos, the finder, what is over the first bar


# ---------------------------------------------------------------- what is refused, and which code this is

def refuse(names, graph=""):
    """The proof walk or its graph among what is asked: a plain sentence, and nothing is read"""
    if any(PROOF in str(x) for x in names):
        raise SystemExit(f"walk {PROOF} is kept for the one proof (6.98 (7) 6), which is not built: refused, nothing read")
    if str(graph).lower() == PROOF_GRAPH:
        raise SystemExit(f"the graph {PROOF_GRAPH} holds the walk kept for the one proof (6.98 (7) 6), which is not built: refused, nothing read")


def code_of():
    """-> one print of all the code a run stands on, and of the net it wants"""
    here = os.path.dirname(os.path.abspath(__file__)); h = hashlib.sha256(TP.NUM["sha256"].encode())
    for f in CODE:
        h.update(f.encode()); h.update(open(os.path.join(here, f), "rb").read())
    return h.hexdigest()


# ---------------------------------------------------------------- step 2: the paint, kept

def _sha(f):
    try:
        return hashlib.sha256(open(f, "rb").read()).hexdigest()
    except OSError:
        return ""


def paint_key():
    """The net and the painter's code: with a photo's own bytes, all that its paint hangs on"""
    return TP.NUM["sha256"][:16] + ":" + _sha(TP.__file__)[:16]


def _some(files):
    """A few photos painted, by one thread of one core: so the paint is the same however many work at it"""
    if "net" not in _X:
        _X["net"] = TP.Net(_X["weights"], 1)
    return [(f, r) for f, r in TP.photos(files, _X["net"])]


def paint_of(walk, files, folder, weights=None, n=1):
    """A walk's photos -> {file: dict(grid, win)} of those that have paint, and how many were painted now. What is kept is taken where the photo, the net and the code are the same"""
    path = os.path.join(folder, f"paint-{walk}.npz"); shas = dict(zip(files, TV.many(_sha, files, n))); have = {}
    if os.path.exists(path):
        try:
            z = np.load(path); have = {nm: (s, g, w) for nm, s, g, w in zip(z["names"].tolist(), z["shas"].tolist(), z["grid"], z["win"])} if str(z["key"]) == paint_key() else {}
        except (OSError, ValueError, KeyError, zipfile.BadZipFile):
            have = {}
    todo = [f for f in files if shas[f] and have.get(os.path.basename(f), ("",))[0] != shas[f]]; new = 0
    if todo and weights:
        TP.weights(weights)                              # (the very file 6.98 names, or an error before anything is painted)
        _X["weights"] = weights
        for f, r in (q for L in TV.many(_some, [todo[i:i + 8] for i in range(0, len(todo), 8)], n) for q in L):
            if r is not None:
                have[os.path.basename(f)] = (shas[f], r["grid"].astype(np.float32), r["win"]); new += 1
        _X.pop("net", None)
    got = {f: dict(grid=h[1], win=h[2]) for f in files for h in [have.get(os.path.basename(f))] if h and h[0] == shas[f]}; _X["have"] = have; return got, new


def keep_paint(walk, folder, P):
    """All the paint there is of a walk, with today's outlines (they hang on how the photo is laid, and are made anew each run) -> <folder>/paint-<walk>.npz"""
    have = _X.pop("have", {}); names = sorted(have)
    if not names:
        return
    out = {os.path.basename(p["file"]): p["s"] for p in P}; L = [out.get(k, np.zeros((0, 4))) for k in names]; os.makedirs(folder, exist_ok=True); tmp = os.path.join(folder, f"tmp-{walk}.npz")
    np.savez_compressed(tmp, key=paint_key(), names=np.array(names), shas=np.array([have[k][0] for k in names]), grid=np.stack([have[k][1] for k in names]), win=np.stack([have[k][2] for k in names]), asked=np.array([k in out for k in names]), outlines=np.concatenate(L), first=np.r_[0, np.cumsum([len(q) for q in L])]); os.replace(tmp, os.path.join(folder, f"paint-{walk}.npz"))


def outlined(j):
    """THE JOIN: a photo as trunk_vote.read_one has it, and its paint -> it, its stripes given up for its outlines (bearing from the middle, width, lean, worth). The chance picture is brought to the size the photo was read at, so one lens, one band and one `ok` serve both"""
    p, g = j; w, h = p["size"]; c = TP.chance(g["grid"]); c = c if c.shape == (h, w) else cv2.resize(c, (w, h), interpolation=cv2.INTER_LINEAR); q, ok = TV.band(c, p, p["k"]); L = TO.outline(TV.AZ, q, ok, p["s"])
    return dict(p, s=np.array([((a + b) / 2, b - a, t, v) for a, b, v, t in L], float).reshape(-1, 4), win=g["win"], stripes=len(p["s"]))


def named_in(raw):
    """How many photos a walk's own keys name (those that are not beside them were never kept, or did not come: 6.86 leaves them out before any count, and so does this; it is only told)"""
    return len({k["name"] for k in PT.keys_of(raw)[0]})


def photos_in(walk, P, folder, weights, n):
    """A walk's laid photos (photos_of) -> those that hold the band and are painted, each with its outlines; and the counts: laid, not read, without the band, not painted, painted now, a clock"""
    t0 = time.time(); R = TV.many(TV.read_one, P, n); held = [p for p in R if p and p["span"] is not None]; G, new = paint_of(walk, [p["file"] for p in held], folder, weights, n)
    Q = TV.many(outlined, [(p, G[p["file"]]) for p in held if p["file"] in G], n); seen = set()
    for p in Q:                                          # (trunk_cross.without knows a photo by its moment: no two may share one)
        while p["t"] in seen:
            p["t"] += 1e-5
        seen.add(p["t"])
    keep_paint(walk, folder, Q); lost = sum(p is None for p in R)
    return Q, dict(laid=len(P), unread=lost, no_band=len(P) - lost - len(held), unpainted=len(held) - len(Q), new=new, bare=sum(p["bare"] for p in held), s=round(time.time() - t0))


def too_few(c):
    """(5) VOID: over 1 photo in 20 unpainted. Of those that hold the band, and those nobody could read (who may have held it)"""
    a = c["laid"] - c["no_band"]; return (c["unread"] + c["unpainted"]) * UNPAINTED > a


# ---------------------------------------------------------------- (4): gate two

def spells(P):
    return [s for w, p in enumerate(P) for s in TV.grouped(p, w)]


def known_asked(K, b, others=None):
    """6.86 (5)'s question at known uprights K (n, 2) ft: each walk of the finder b that 8 photos of which hold the place, crossing; any thickness; b's own leeway; and 5 ft beside, eight ways, of the same walk. One vote a thing -> dict(things, asked, known, beside, askings)"""
    wh = np.array([s.walk for s in b.S]); W_ = [np.flatnonzero(wh == o) for o in sorted(set(wh.tolist()))]; A, M, n = [], [], 0; may = lambda q: q[1] >= TS.ASKED and q[2] <= TV.AXIS  # noqa: E731
    ask = lambda u, i: max((b.ask(u, r, i) for r in X.RB), key=lambda q: q[0])  # noqa: E731
    for i, u in enumerate(K):
        a, m = [], []
        for w in W_:
            q = ask(u, w)
            if may(q):
                a.append(q[0] >= TS.SHOWN); m += [z[0] >= TS.SHOWN for z in (ask(v, w) for v in TS.moved(u, np.delete(K, i, 0))) if may(z)]
        n += len(a); A += [np.mean(a)] if a else []; M += [np.mean(m)] if m else []
    return dict(things=len(K), asked=len(A), known=float(np.mean(A)) if A else math.nan, beside=float(np.mean(M)) if M else math.nan, askings=n)


def fails(q):
    """(4): 6 things or more were asked, and the known are shown under 25%, or under 1.3 times what is beside them"""
    e = 1e-9; return bool(q) and q["asked"] >= THINGS and (q["known"] < KNOWN - e or q["known"] < TIMES * q["beside"] - e)


def gate_two(taps, twin):
    """-> the word, and why. STOP: both fail. The twin's (trunks or posts, and a good net is silent at posts) may save the net and never stop it alone"""
    if fails(taps) and fails(twin):
        return "STOP", "the owner's taps are not shown, nor the twin's uprights: closed, this net; no finder is run"
    if not taps or taps["asked"] < THINGS:
        return "GO ON", f"under {THINGS} of the owner's taps could be asked ({taps['asked'] if taps else 0}): it goes on, and the net was hardly asked"
    if not fails(taps):
        return "GO ON", "the owner's taps are shown"
    return "GO ON", "the owner's taps are NOT shown, but the twin's uprights do not fail: they save the net" if twin and twin["asked"] >= THINGS else f"the owner's taps are NOT shown; of the twin's uprights only {twin['asked'] if twin else 0} could be asked, and under {THINGS} asked cannot fail: a STOP wants both to fail, so it goes on, and nothing here bears the net out"


def gate_again(L):
    """Gate two asked once more, of what lots' files hold of it, together: a set each lot's run asked by itself would else never meet the other, and their STOP be lost -> the word, or None: no file has asked it"""
    G = [d["gate"] for d in L if d.get("gate")]; one = lambda k: next(({a: math.nan if b is None else b for a, b in g[k].items()} for g in G if g.get(k)), None)  # noqa: E731
    return None if not G else "STOP" if any(g["word"] == "STOP" for g in G) else gate_two(one("taps"), one("twin"))[0]


def tell_gate(what, q, say):
    if q:
        say(f"  {what}: {q['things']}, {q['asked']} of them held by 8 photos of a walk whose bearings cross ({q['askings']} askings); known shown {pc(q['known'])}, 5 ft beside {pc(q['beside'])}: " + (f"under {THINGS} asked, so it can neither fail nor bear out" if q["asked"] < THINGS else "FAILS" if fails(q) else "does not fail") + ".")


def tapped(raw, photos, folder, weights, n):
    """The owner's tapped trunks, in their own walk and its own frame, as trunk_stripes.tapped has them -> what gate two asks, the counts of its photos"""
    import tune_lag as TL
    r = TS.photos_of(raw, photos, True); there = f"{r['of']} there, of {named_in(raw)} that its keys name"; a = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 24 * 6].reshape(-1, 6) for p in TL._parts(raw, "cloud", "bin")]; a = np.concatenate(a).astype(float) if a else np.zeros((0, 6)); a = a[np.isfinite(a).all(1)]; a = a[np.abs(a[:, 3] - a[:, 5]) < .12]; was = {k: TV._G.get(k) for k in ("ground", "kinds")}
    TV._G.update(ground=TV.ground_cells([np.c_[a[:, 2], -a[:, 4], a[:, 3]] / FT]), kinds=None); P, c = photos_in(r["id"], r["P"], folder, weights, n); TV._G.update(was); S = spells([P])
    Q = np.array([p for p in json.load(open(os.path.join(raw, "owner-trunks.json")))["trunks"] if len(p) == 3], float).reshape(-1, 3); K = np.c_[Q[:, 0], -Q[:, 2]] / FT
    return known_asked(K, X.B(S, slide=LEEWAY)) if S else dict(things=len(K), asked=0, known=math.nan, beside=math.nan, askings=0), dict(c, there=there)


# ---------------------------------------------------------------- (2) 4 and 5: the finder and its two bars

def _where(o):
    """The photos of the walks that take part (o: the one left out; -1 none is)"""
    return np.concatenate([c for i, c in enumerate(_X["C"]) if i != o])


def _made(Q, k, h, d):
    """A null's finder over (walk, photos), as d698/settle/run2.py seeds it: by the null, the walk and the draw"""
    S = [s for i, L in Q for s in TV.grouped(TV.null(L, h, np.random.default_rng((7, k, i, d))), i)]; return X.B(S) if S else None


def _found(b, o):
    return X.told(b.seek(None if o < 0 else np.array([s.walk for s in b.S]) != o), _where(o)) if b else []


def _first(j):
    """The truth (None) or one null, with every walk and with each left out, one after another (so what one asking keeps for the next is the same however many processes there are) -> finds; of a null their scores"""
    if j is None:
        return [_found(_X["b"], o) for o in _X["sets"]]
    b = _made(list(enumerate(_X["P"])), *j); return [[dict(score=f["score"]) for f in _found(b, o)] for o in _X["sets"]]


def _again(j):
    """One null drawn anew on what the finds over the first bar leave"""
    o, k, h, d = j; b = _made(X.without(_X["P"], _X["b"], _X["up"][o], [i for i in range(len(_X["P"])) if i != o]), k, h, 5 + d); return [dict(score=f["score"]) for f in _found(b, o)]


over = lambda L, t: sum(f["score"] >= t for f in L)  # noqa: E731


def search(P, n=1, turns=True):
    """Walks of photos with their outlines -> the finder over them, and for no walk left out (-1) and each left out: dict(F: all told, first, bar, up: the finds, N, N2: the nulls' finds at the first and the second drawing). turns: no, all walks together alone"""
    b = X.B(spells(P)); sets = [-1, *(range(len(P)) if turns else ())]; _X.update(P=P, b=b, C=[np.array([p["c"][:2] for p in L]).reshape(-1, 2) for L in P], sets=sets, up={}); X.warm(); hows = [(k, h, d) for k, h in enumerate(NULLS) for d in range(DRAWS)]
    got = TV.many(_first, [None, *hows], n); R = {}
    for i, o in enumerate(sets):
        F = got[0][i]; N = {h: [got[1 + j][i] for j, q in enumerate(hows) if q[1] == h] for h in NULLS}; t = X.bar_of(F, N); R[o] = dict(F=F, N=N, first=t, bar=t, N2=None, up=[]); _X["up"][o] = [f for f in F if t is not None and f["score"] >= t]
    jobs = [(o, k, h, d) for o in sets if R[o]["first"] is not None for k, h in enumerate(NULLS) for d in range(DRAWS if o < 0 else AGAIN)]
    for j, L in zip(jobs, TV.many(_again, jobs, n)):
        R[j[0]]["N2"] = R[j[0]]["N2"] or {h: [] for h in NULLS}; R[j[0]]["N2"][j[2]].append(L)
    for r in R.values():
        if r["first"] is not None:
            r["bar"] = next((x for x in X.BARS if x <= r["first"] and max(np.mean([over(d, x) for d in L]) for L in r["N2"].values()) <= .1 * over(r["F"], x)), r["first"]); r["up"] = [f for f in r["F"] if f["score"] >= r["bar"]]
    return b, R


# ---------------------------------------------------------------- (2) 6: names

def calls(f, b):
    """What the net's winning name is where a find stands, a photo at a time, of all that hold the place: at its own outline's bearing if it has one there, on the band's middle line -> [trunk, pole, building, fence, how many photos]"""
    own = {(i, p): z for i, p, z in f["use"]}; n = np.zeros(5, int); at = {k: j for j, k in enumerate(CALLS)}
    for i, s in enumerate(b.S):
        v = f["at"] - s.C; d = np.hypot(*v.T); az = np.arctan2(v[:, 0], v[:, 1]); a = TV.wrap(az - s.arg[2])
        for p in np.flatnonzero((d < TV.FAR) & (d > TV.NEAR) & (a > s.arg[3] + .02) & (a < s.arg[4] - .02)):
            ph = s.P[p]
            if ph.get("win") is None:
                continue
            m = ph["m"] + s.SS[own[i, p], 0] if (i, p) in own else az[p]; q = TV.onto(ph, ph["c"] + np.array([math.sin(m), math.cos(m), ph["k"]])) / ph["size"]
            if np.isfinite(q).all() and (q >= 0).all() and (q < 1).all():
                h, w = ph["win"].shape; n[4] += 1; k = at.get(TP.NAMES[ph["win"][int(q[1] * h), int(q[0] * w)]], -1)
                if k >= 0:
                    n[k] += 1
    return n.tolist()


def dress(F, b, G):
    """Finds with what trunk_stripes.dress tells of them: is it named part of a building, a fence, a deck (`apart`: that word, else nothing is said of what it is); lean, foot, doubt, for the drawing; and what the net calls it (calls)"""
    out = []
    for f in F:
        h = {i: (i, x, y, 1.) for i, _, _, x, y in f["use"]}; g = dict(f, use=[(int(i), int(p), int(z)) for i, p, z, *_ in f["use"]], hits=list(h.values())); TS.dress([g], b.S, G); w = g.pop("name"); g.pop("named"); g["apart"] = w if g["apart"] else None; g["calls"] = calls(g, b); out.append(g)
    return out


# ---------------------------------------------------------------- (5): each walk left out, and the rule

def left_out(b, wide, R, G, n_walks):
    """6.86 (3): the finds of each turn asked of the walk that had no part in them -> askings [dict(at, r, score, held, moved [(place, score)], wide, moved_wide, near, walk, find)], those told apart by name with them"""
    wh = np.array([s.walk for s in b.S]); out = []; may = lambda q: q[1] >= TS.ASKED and q[2] <= TV.AXIS  # noqa: E731
    for o in range(n_walks):
        L = dress(R[o]["up"], b, G); at = np.array([f["at"] for f in L]).reshape(-1, 2); mine = np.flatnonzero(wh == o); R[o]["finds"] = L; R[o]["asked"] = 0
        for f in L:
            q = b.ask(f["at"], f["r"], mine)
            if may(q):
                m = [(v, z[0]) for v, z in ((v, b.ask(v, f["r"], mine)) for v in TS.moved(f["at"], at)) if may(z)]; R[o]["asked"] += 1
                out.append(dict(at=f["at"], score=q[0], held=q[1], moved=m, wide=wide.ask(f["at"], f["r"], mine)[0], moved_wide=[wide.ask(v, f["r"], mine)[0] for v, _ in m], near=float(np.hypot(*(_X["C"][o] - f["at"]).T).min()), walk=o, find=f))
    return out


def rule(V, V24=None):
    """(5), of the places of both lots together -> the word, what it rests on. The arithmetic is trunk_stripes.rule's; it has no line for few finds here, and a GO is of uprights and no more"""
    w, why = TS.rule(TV.LEAST, V, V24); return ("GO", "uprights, outlined as trunks: what they are is NOT told, that waits for the eye of (5), and the owner is asked first") if w[:2] == "GO" else (w, why)


def judge(P, G, n=1):
    """A lot whose photos have their outlines: found, named, each walk left out. No word: that is told of both lots together"""
    b, R = search(P, n); F = dress(R[-1]["up"], b, G); A = left_out(b, X.B(b.S, slide=WIDER), R, G, len(P)); C = [q for q in A if not q["find"]["apart"]]; V = TS.votes(C); V24 = TS.votes([dict(q, score=q["wide"], moved=[(None, x) for x in q["moved_wide"]]) for q in C])
    for f in F:                                          # (for the drawing: does a walk that had no part in it show it, or look past it?)
        q = [a["score"] for a in C if np.hypot(*(a["at"] - f["at"])) < TS.CLEAR]; f["again"] = [sum(s >= TS.SHOWN for s in q), sum(s <= TS.PASSED for s in q), len(q)]
    return dict(b=b, R=R, F=F, free=[f for f in F if not f["apart"]], A=A, C=C, V=V, V24=V24)


def told_of(V):
    s = TS.shares(V); return f"{len(V)} places; SHOWN {pc(s[0])}, moved places {pc(s[2])}; PASSED OVER {pc(s[1])}, moved places {pc(s[3])}"


def lines(ids, J, say):
    """What was found, told. Counts, shares, inches; nothing here says what a find is"""
    R, F, free = J["R"], J["F"], J["free"]; r = R[-1]; N = lambda M, t: "/".join(f"{np.mean([over(d, t) for d in L]):g}" for L in M.values())  # noqa: E731
    P = [p for s in _X["P"] for p in s]; say(f"THE OUTLINES: {len(P)} photos, {cut([len(p['s']) for p in P])} a photo (20/50/80%), {sum(len(p['s']) for p in P)} in all; {100 * np.mean([len(p['s']) > 0 for p in P]) if P else 0:.0f}% of the photos have one. Of 6.86's stripes they had {cut([p.get('stripes', 0) for p in P])}.")
    say(f"WITH ALL WALKS TOGETHER: the first bar {r['first'] if r['first'] is not None else 'none: at no score up to 100 are there 4 finds with a tenth of them at most by chance'}, the second {r['bar'] if r['bar'] is not None else 'none'}; {len(F)} finds, {len(free)} of them counted" + (", told apart by name: " + ", ".join(f"{k} {sum(f['apart'] == k for f in F)}" for k in sorted({f["apart"] for f in F if f["apart"]})) if len(F) > len(free) else "") + ".")
    say(f"  By the bars, finds / turned / dealt / spells turned whole (the mean of {DRAWS}): " + "; ".join(f"{t}: {over(r['F'], t)}/{N(r['N'], t)}" for t in X.BARS) + ".")
    if r["N2"]:
        say("  The nulls drawn anew on what the first bar's finds leave: " + "; ".join(f"{t}: {N(r['N2'], t)}" for t in X.BARS if t <= r["first"]) + ".")
    if F:
        say(f"  THE FINDS: thick {cut([24 * f['r'] for f in F])} in; {cut([f['photos'] for f in F])} photos outline each, {cut([100 * f['photos'] / max(1, f['held']) for f in F])}% of those that hold the place; {cut([f['spells'] for f in F])} spells of {cut([f['walks'] for f in F])} walks; doubt {cut([f['doubt'] for f in F])} in; score {cut([f['score'] for f in F])} (20/50/80%).")
        L = ["/".join(str(v) for v in f["calls"][:4]) + f" of {f['calls'][4]}" for f in F]; say("  THE NET'S OWN NAMES WHERE EACH STANDS, photos that say trunk / pole / building / fence of those that hold it: " + "; ".join(L[:30]) + ".")
        for i in range(30, len(L), 40):
            say("    " + "; ".join(L[i:i + 40]) + ".")
    say("EACH WALK LEFT OUT IN TURN, the bars / finds / asked of it: " + "; ".join(f"{w}: {R[o]['first'] or 'none'}, {R[o]['bar'] or 'none'} / {len(R[o]['up'])} / {R[o]['asked']}" for o, w in enumerate(ids)) + ".")
    part = lambda A: (lambda V, s: f"shown {pc(s[0])}, moved {pc(s[2])} ({len(V)})" if V else "none asked")(*(lambda V: (V, TS.shares(V)))(TS.votes(A)))  # noqa: E731
    say("  By the walk left out: " + "; ".join(f"{w} {part([a for a in J['C'] if a['walk'] == o])}" for o, w in enumerate(ids)) + ". By how near it came: " + "; ".join(f"{a:g} to {b_:g} ft {part([q for q in J['C'] if a <= q['near'] < b_])}" for a, b_ in ((0, 6.5), (6.5, 13), (13, 20), (20, 45))) + ". Those told apart by name: " + part([q for q in J["A"] if q["find"]["apart"]]) + ".")
    s = TS.shares(J["V24"]); say(f"THIS LOT'S PLACES: {told_of(J['V'])}. With 24 in of leeway shown {pc(s[0])}, moved {pc(s[2])}.")


# ---------------------------------------------------------------- on the walks' own photos

def draw(R, J, G, folder, run_, say):
    """Every find on each walk's own photos, the way of trunk_stripes.draw (each from its best look, then the photos that show most, and one in four with none), its words this tool's -> <folder>/<walk>/edgelook-trunks.json, private"""
    import edges as ED
    import edges_look as EL
    S = J["b"].S; own = {(id(S[q].P[p]), j) for j, f in enumerate(J["F"]) for q, p, _ in f["use"]}; spot = {(q, j): np.array(h) for j, f in enumerate(J["F"]) for q, *h, _ in f["hits"]}; of = {id(p): q for q, s in enumerate(S) for p in s.P}
    for r in R:
        P, shape = r["P"], []
        for p in P:
            L = []
            for j, f in enumerate(J["F"]):
                u = spot.get((of.get(id(p)), j), f["at"]) if (id(p), j) in own else f["at"]; d = float(np.hypot(*(u - p["c"][:2])))
                if 2 < d < TV.FAR:
                    L += [(j, d, (id(p), j) in own, q) for q in TS.boxes(p, u, f, G)]
            shape.append(L)
        worth = np.array([sum((1. if o else .1) / max(6., d) for _, d, o, _ in L) for L in shape]); t = np.array([p["t"] for p in P]); got = []
        for j in range(len(J["F"])):
            k = max((i for i, L in enumerate(shape) if any(a == j and o for a, _, o, _ in L)), key=lambda i: worth[i], default=None)
            if k is not None and not any(any(a == j and o for a, _, o, _ in shape[g]) for g in got) and len(got) < 30:
                got.append(k)
        for w, cap in ((worth, 30), (np.array([(1 + len(p["s"])) * (not L) for p, L in zip(P, shape)], float), EL.MOST)):
            for k in np.argsort(-w, kind="stable"):
                if len(got) < cap and w[k] > 0 and k not in got and all(abs(t[k] - t[g]) > 3 for g in got):
                    got.append(int(k))
        photos = []
        for k in sorted(got, key=lambda k: t[k]):
            Q = []
            for j, d, o, q in shape[k]:
                f = J["F"][j]; a, b, m = f["again"]; Q.append(dict(kind=TS.kind_of(f), pts=q, ft=round(d, 1), photos=f["photos"], say=f"something upright, about {24 * f['r']:.0f} in thick; {f['photos']} photos outline it, of the {f['held']} that look its way; " + (f"found again without this one's help by {a} of the {m} walks asked, and {b} look past it" if m else "no walk that had no part in finding it could be asked") + (f"; the photos' own labels call it {f['apart']}, so it is not counted" if f["apart"] else "; what it is, is not told") + ("" if o else "; this photo has no piece of it, it is drawn where it should be")))
            c = len({j for j, _, o, _ in shape[k] if o}); e = len({j for j, *_ in shape[k]}); photos.append(dict(key=os.path.basename(P[k]["file"]), t=P[k]["t"], why=f"{c} upright thing{'s' if c != 1 else ''} outlined here, and {e - c} that other photos put here" if e else "nothing upright was told in this photo", shapes=Q))
        EL.write(ED, folder, "trunks", r["id"], run_, "Upright things that a taught net outlined in many photos, met from many places. Each box goes from the ground to 7 ft up, and stands where the photos taken with this one put it. What each one is, is not told: a post outlined from every side comes out as well. Many upright things are NOT found this way, and no box means not known.", photos)
        say(f"   walk {r['id']}: {len(photos)} photos drawn, {sum(bool(p['shapes']) for p in photos)} with a find on them.")


# ---------------------------------------------------------------- one lot's run

def _plain(x):
    return x.tolist() if isinstance(x, np.ndarray) else x.item()


def _clean(x):
    """nan and infinity put as null, for the file"""
    return {str(k): _clean(v) for k, v in x.items()} if isinstance(x, dict) else [_clean(v) for v in x] if isinstance(x, (list, tuple)) else _clean(_plain(x)) if isinstance(x, (np.ndarray, np.generic)) else None if isinstance(x, float) and not math.isfinite(x) else x


def run(out, walks, graph, twin=None, taps=None, paint="paint", weights=None, gate=None, upto="", folder=None, run_="", n=1, say=say):
    refuse([x for w in (*walks, taps or ()) for x in w], graph)
    if bool(taps) != bool(twin):
        raise SystemExit("gate two is one question of two sets, the owner's taps and the twin's uprights, and only both together can fail it: --tapped and --twin in one run, or neither. Nothing read")
    TO.held(); t0 = time.time(); D = dict(v=1, tool="trunk_find", whole=False, word="VOID", graph=graph, code=code_of(), net=TP.NUM["sha256"], walks=len(walks)); R, E = [], []
    keep = lambda: json.dump(_clean(D), open(out, "w"))  # noqa: E731
    say(f"UPRIGHTS BY A TAUGHT OUTLINE (docs/TWIN-TUNING.md 6.98), one lot, the code {D['code'][:12]}. No lidar and no twin finds, drops, moves or names anything, and nothing below says what a find IS."); TV._G["kinds"] = None

    def void(why):
        D["why"] = why; say(f"THIS RUN: VOID. {why}. Nothing is told, and it is no STOP."); keep(); return D
    for d in (d for w in walks for d in (w[1], w[0])):
        if TV._G["kinds"] is None and os.path.exists(os.path.join(d, "yard-kinds.json")):
            k = json.load(open(os.path.join(d, "yard-kinds.json"))); TV._G["kinds"] = k.get("kinds") if isinstance(k, dict) else k
    for w in walks:
        try:
            r = TS.photos_of(*w[:2])
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            say(f"  walk {os.path.basename(os.path.normpath(w[0])).replace('raw-', '')}: VOID, could not be read ({type(e).__name__})."); continue
        refuse([r["id"]])
        if not r["P"]:
            say(f"  walk {r['id']}: VOID, none of its {r['of']} photos is laid."); continue
        import sky_open
        e = sky_open.own_ground(w[0]); E.append(None if e is None else np.stack(e, 1) / FT); R.append(dict(r, named=named_in(w[0])))
    D["void"] = len(walks) - len(R)
    if len(R) < 2:
        return void(f"{len(R)} laid walks, and each find is to be asked of a walk that had no part in it")
    G = TV._G["ground"] = TV.ground_cells(E); all_ = dict(laid=0, unread=0, no_band=0, unpainted=0)
    for r in R:
        laid = r["P"]; r["P"], c = photos_in(r["id"], laid, paint, weights, n); all_ = {k: all_[k] + c[k] for k in all_}
        say(f"  walk {r['id']}: {c['laid']} photos laid, of {r['of']} there ({r['named']} that its keys name); {c['unread']} could not be read, {c['no_band']} do not hold the band, {c['bare']} of the rest had too little ground of the walks' own ahead; {len(r['P'])} painted and outlined ({c['new']} of them now, the others kept from before), {c['unpainted']} NOT painted; {sum(p.get('lab') is not None for p in r['P'])} with the yard labeller's names. {c['s']} s.")
    D["photos"] = all_
    if too_few(all_):
        return void(f"{all_['unread'] + all_['unpainted']} of {all_['laid'] - all_['no_band']} photos have no paint, over 1 in {UNPAINTED}")
    R = [r for r in R if r["P"]]; D["void"] = len(walks) - len(R)
    if len(R) < 2:
        return void(f"{len(R)} walks have photos that hold the band")
    P = [r["P"] for r in R]; D["ids"] = [r["id"] for r in R]; S = spells(P)
    if not S:
        return void("no two photos of one spell hold the band")

    # (4), before any finder
    tw = tp = None; say("GATE TWO: are the KNOWN uprights shown, by outlines? 8 photos of a walk that cross, any thickness, 21 in of leeway, against 5 ft beside; one vote a thing. (Made-up, known / beside: 62 / 28% with 4 in 10 outlined, 47 / 22 with 2 in 10, 8 / 11 with next to none.)")
    if taps:
        tp, c = tapped(*taps[:2], paint, weights, n); D["photos_tapped"] = c; say(f"  the tapped walk: {c['laid']} photos ({c['there']}), {c['unread']} could not be read, {c['no_band']} do not hold the band, {c['unpainted']} NOT painted ({c['new']} painted now).")
        if too_few(c):
            return void(f"{c['unread'] + c['unpainted']} of the tapped walk's {c['laid'] - c['no_band']} photos have no paint, over 1 in {UNPAINTED}")
    if twin:
        Q, two, *_ = T.uprights(*twin); tw = known_asked(Q[two] / FT, X.B(S, slide=LEEWAY))
    if tp or tw:
        tell_gate("the owner's taps, in their own walk", tp, say); tell_gate("the twin's, by two passes (trunks or posts: they may save the net, never stop it alone)", tw, say); w, why = gate_two(tp, tw); D["gate"] = dict(word=w, why=why, taps=tp, twin=tw)
    elif gate:
        g = json.load(open(gate))
        if g.get("code") != D["code"]:
            return void("gate two was read by a run of different code")
        if not g.get("gate"):
            return void("the run named for gate two never asked it")
        w, why = g["gate"]["word"], g["gate"]["why"]; D["gate_of"] = dict(word=w, ids=g.get("ids")); say("  this lot has no known uprights: the word is the other lot's.")
    else:
        w, why, upto = "NOT ASKED", "this lot has no known uprights and no --gate was named. (4) comes before any finder: the photos are painted, and it ends here", "gate"
    say(f"GATE TWO: {w}: {why}."); keep()
    if w == "STOP":
        D.update(word="STOP AT GATE TWO", why=why, whole=True); keep(); say("WHAT IT MEANS: closed: this net on these photos. Not closed: SAM 3 (Meta's terms are the owner's to accept), a net taught on our photos too."); return D
    if upto == "gate":
        D.update(word="GATE ONLY", whole=True); keep(); say("Asked up to gate two alone: no finder was run."); return D

    J = judge(P, G, n); lines(D["ids"], J, say); own, _ = rule(J["V"], J["V24"]); r = J["R"][-1]
    D.update(word="JUDGED", bars=[r["first"], r["bar"]], turns=[dict(bars=[J["R"][o]["first"], J["R"][o]["bar"]], finds=len(J["R"][o]["up"]), asked=J["R"][o]["asked"]) for o in range(len(P))], nulls={h: [[over(d, t) for t in X.BARS] for d in L] for h, L in r["N"].items()}, counted=len(J["free"]), votes=[v[:4] for v in J["V"]], votes24=[v[:4] for v in J["V24"]], places=[dict(at=np.mean([a["at"] for a in v[4]], 0) * FT, vote=v[:4], asked=[dict(at=a["at"] * FT, walk=D["ids"][a["walk"]], score=a["score"], held=a["held"], moved=[(m * FT, z) for m, z in a["moved"]], wide=a["wide"], moved_wide=a["moved_wide"], near=a["near"]) for a in v[4]]) for v in J["V"]],
             finds=[dict(at=f["at"] * FT, fine=f["fine"] * FT, half_ft=f["r"], score=f["score"], photos=f["photos"], held=f["held"], spells=f["spells"], walks=f["walks"], sure_in=f["axis"], doubt_in=f["doubt"], foot=f["foot"], lean=f["lean"], apart=f["apart"], net_says=dict(zip((*CALLS.values(), "photos"), f["calls"])), again=f["again"], shows=[[D["ids"][S[q].walk], os.path.basename(S[q].P[p]["file"]), *S[q].SS[i]] for q, p, i in f["use"]]) for f in J["F"]]); keep()
    if folder:
        try:
            draw(R, J, G, folder, run_, say)
        except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError) as e:
            say(f"THE DRAWINGS COULD NOT BE MADE ({type(e).__name__}): the rest stands."); D["undrawn"] = True
    D["whole"] = not D.pop("undrawn", False); keep(); say("--------------------------------------------------------------")
    say(f"THIS LOT IS JUDGED, AND HAS NO WORD OF ITS OWN: {told_of(J['V'])}. The word is told of both lots together (trunk_find.py both). By itself it would read {own}, which decides nothing. {len(R)} walks, {D['void']} VOID; {len(J['F'])} finds, {len(J['free'])} counted. {time.time() - t0:.0f} s."); return D


# ---------------------------------------------------------------- (5): both lots together

MEANS = {"GO": "UPRIGHTS, OUTLINED AS TRUNKS, and no more: what they are waits for the eye of (5), for which the owner is asked first. No layer.", "STOP": "closed: crossing taught outlines in photos one a second.", "STOP, THE LAYING'S": "nothing is closed: the walks lie too far apart for these outlines to meet.", "BETWEEN": "no layer; one cure may be written, with a rule of its own, for a walk not used here.",
         "NOT TOLD": "it waits, frozen, for more walks.", "STOP AT GATE TWO": "closed: this net on these photos. Not closed: SAM 3 (Meta's terms are the owner's to accept), a net taught on our photos too.", "VOID": "nothing is told, and it is no STOP."}


def both(out, a, b, say=say):
    """Two lots' runs -> the word of (5)"""
    L = [json.load(open(f)) for f in (a, b)]; refuse([i for d in L for i in d.get("ids") or []]); [refuse([], d.get("graph") or "") for d in L]; num = lambda V: [[math.nan if x is None else float(x) for x in v] + [[]] for v in V]  # noqa: E731
    say("BOTH LOTS TOGETHER (docs/TWIN-TUNING.md 6.98 (5))."); D = dict(v=1, tool="trunk_find both", graphs=[d.get("graph") for d in L], ids=[d.get("ids") for d in L], code=L[0].get("code")); word = why = None
    if any(d.get("tool") != "trunk_find" for d in L):
        raise SystemExit("both wants two files that `run` wrote")
    if set(L[0].get("ids") or ["-"]) & set(L[1].get("ids") or ["+"]):
        raise SystemExit("the two files hold the same walk: one lot twice is not both lots")
    g = gate_again(L)
    if L[0].get("code") != L[1].get("code") or L[0].get("net") != L[1].get("net"):
        word, why = "VOID", "the two runs are of different code"
    elif g == "STOP":
        word, why = "STOP AT GATE TWO", "no finder's word is read"
    elif any(d["word"] == "VOID" for d in L):
        word, why = "VOID", "; ".join(f"the {n} run is VOID: {d.get('why', '')}" for n, d in zip(("first", "second"), L) if d["word"] == "VOID")
    elif g is None:
        raise SystemExit("gate two was asked in neither run: (7) wants it read before any finder. Nothing is told")
    elif any(d["word"] != "JUDGED" for d in L):
        raise SystemExit("a run stopped before the finder (--upto gate, or it broke off): nothing is told")
    else:
        V = [num(d["votes"]) for d in L]; W = [num(d["votes24"]) for d in L]
        for n, d, v, w in zip(("first", "second"), L, V, W):
            s = TS.shares(w); say(f"  the {n} file, {len(d['ids'])} walks, {len(d['finds'])} finds, {d['counted']} counted: {told_of(v)}. With 24 in of leeway shown {pc(s[0])}, moved {pc(s[2])}.")
        V, W = V[0] + V[1], W[0] + W[1]; word, why = rule(V, W); s = TS.shares(V); D.update(places=len(V), shown=s[0], passed=s[1], moved=s[2], moved_passed=s[3], wide=TS.shares(W)); say(f"  TOGETHER: {told_of(V)}. (GO: 10 places, shown 45% and 3 times the moved, passed over no more than the moved. STOP: 8 places, shown under twice the moved.)")
    D.update(word=word, why=why); json.dump(_clean(D), open(out, "w")); say(f"THE RULE: {word}: {why}."); say(f"WHAT IT MEANS: {MEANS[word]} What is not found is NOT KNOWN."); return D


def main(a):
    if a[:1] == ["--selftest"]:
        import trunk_find_test
        return trunk_find_test.selftest(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 1)
    p = argparse.ArgumentParser(prog="trunk_find.py", description="see the head of this file"); s = p.add_subparsers(dest="do", required=True); r = s.add_parser("run"); r.add_argument("out"); r.add_argument("--graph", required=True); r.add_argument("--walk", nargs=3, action="append", required=True)
    for k in ("twin", "tapped", "draw"):
        r.add_argument("--" + k, nargs=2)
    r.add_argument("--weights"); r.add_argument("--paint", default="paint"); r.add_argument("--gate"); r.add_argument("--upto", choices=("gate",), default=""); r.add_argument("--jobs", type=int, default=os.cpu_count() or 1); t = s.add_parser("both"); t.add_argument("out"); t.add_argument("one"); t.add_argument("other"); o = p.parse_args(a)
    if o.do == "both":
        return both(o.out, o.one, o.other)
    run(o.out, o.walk, o.graph, o.twin, o.tapped, o.paint, o.weights, o.gate, o.upto, *(o.draw or (None, "")), n=o.jobs)


if __name__ == "__main__":
    main(sys.argv[1:])
