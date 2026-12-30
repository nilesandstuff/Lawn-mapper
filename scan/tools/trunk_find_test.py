"""
WHAT MUST HOLD BEFORE A REAL PHOTO IS READ (core session, 2026-12-30; docs/TWIN-TUNING.md 6.98 (6), every line of it, and each word of (4) and (5) on numbers made for it). Asked by trunk_find.py --selftest; no net is wanted, and nothing here is of a real yard.

  words    (4), (5), VOID, what is refused: each word comes back
  drawn    trunk_woods.py's drawn photos, the paint made of what is known to stand there, by the net's own grid: THE JOIN (the chance picture turned upright by trunk_vote.band) to within 3 px of a picture 1280 tall; then blank paint, and each photo given another's
  filed    the same walks as the store has them, in frames of their own, their paint kept beside them: `run` twice and `both`, all the way; paint is asked for again only where the photo changed
  woods    the finder on trunk_rays.py's woods brushy:151, busy:152 and the treeless bare:153

A condition that does not hold is told, all the rest are asked all the same, and the end is red: what 6.98 (6) asks is the frozen text's, not this file's.
"""
import json
import math
import os
import re
import tempfile
import time

import cv2
import numpy as np
import trunk_find as TF
import trunk_outline as TO
import trunk_paint as TP
import trunk_probe as T
import trunk_rays as TR
import trunk_stripes as TS
import trunk_vote as TV
import trunk_woods as W

FT, BAD = T.FT, []
SAYS = ("OUTLINED AS TRUNKS", "outlined as trunks", "photos that say trunk / pole / building / fence", "TAUGHT OUTLINE")      # the only places where a line about finds may use the word: what the net was taught to outline


def hold(what, ok, told=""):
    TF.say(f"  {'ok  ' if ok else 'BAD '} {what}{': ' + str(told) if told != '' else ''}"); BAD.extend([] if ok else [what])


def calls_it(text):
    """Is a find called a tree or a trunk in these lines?"""
    for s in SAYS:
        text = text.replace(s, "")
    return re.findall(r".{0,30}\b(?:trees?|trunks?|stems?)\b.{0,20}", text, re.I)


# ---------------------------------------------------------------- the words

def words():
    q = lambda n, a, b: dict(things=n + 1, asked=n, known=a, beside=b, askings=n)  # noqa: E731
    F = [(q(6, .24, .0), True), (q(6, .25, .0), False), (q(6, .25, .2), True), (q(6, .26, .2), False), (q(5, .0, .5), False), (q(9, .6, .5), True), (q(9, .65, .5), False), (q(6, .3, math.nan), False), (None, False)]
    hold("gate two, when a set fails: under 25%, under 1.3 times beside, 6 things or more", all(TF.fails(a) == w for a, w in F), [TF.fails(a) for a, _ in F])
    bad, good, few = q(8, .1, .1), q(8, .6, .3), q(4, .0, .0); G = [((bad, bad), "STOP", "closed"), ((bad, good), "GO ON", "save"), ((good, bad), "GO ON", "are shown"), ((good, None), "GO ON", "are shown"), ((bad, few), "GO ON", "cannot fail"), ((bad, None), "GO ON", "cannot fail"), ((few, bad), "GO ON", "under 6"), ((None, bad), "GO ON", "under 6")]
    hold("gate two's words: STOP only if both fail; the twin's never stop it alone; under 6 taps it goes on and says so", all((lambda g: g[0] == w and t in g[1])(TF.gate_two(*a)) for a, w, t in G))
    v = lambda s, m, n, p=0., z=.1: [(s, p, m, z, [])] * n  # noqa: E731
    for want, a in (("GO", (v(.45, .15, 10),)), ("BETWEEN", (v(.45, .15, 9),)), ("BETWEEN", (v(.44, .1, 10),)), ("BETWEEN", (v(.45, .16, 10),)), ("BETWEEN", (v(.9, .1, 20, .2),)), ("NOT TOLD", (v(.9, .1, 7),)), ("STOP", (v(.19, .1, 8), v(.3, .2, 8))), ("BETWEEN", (v(.2, .1, 8),)), ("STOP, THE LAYING'S", (v(.18, .1, 8), v(.6, .2, 8))), ("STOP", (v(.18, .1, 8), v(.44, .1, 8))), ("NOT TOLD", ([],))):
        got = TF.rule(*a); hold(f"the judge's word {want}", got[0] == want and not calls_it(got[1]), "" if got[0] == want else got)
    run = lambda k, g=None, **o: dict(dict(tool="trunk_find", word="JUDGED", code="c", net="n", graph="g", ids=[f"{k}1", f"{k}2"], gate=g, votes=[[1., 0., .1, .1]] * 6, votes24=[[1., 0., .1, .1]] * 6, finds=[], counted=0), **o); on, st = dict(word="GO ON", why=""), dict(word="STOP", why="")  # noqa: E731
    with tempfile.TemporaryDirectory() as D:
        def ask(a, b, loud=None):
            for n, d in (("a", a), ("b", b)):
                json.dump(d, open(f"{D}/{n}.json", "w"))
            try:
                return TF.both(f"{D}/o.json", f"{D}/a.json", f"{D}/b.json", say=lambda *x: loud.append(str(x[0])) if loud is not None else None)["word"]
            except SystemExit as e:
                return "refused: " + str(e)
        alone = lambda a, b: dict(word="GO ON", why="", taps=a and dict(a, beside=None if a["beside"] != a["beside"] else a["beside"]), twin=b); loud = []; nan = [[1., 0., None, None]] * 6
        L = [("GO", run(1, on), run(2)), ("GO", run(1), run(2, on)), ("NOT TOLD", run(1, on), run(2, votes=[[1., 0., .1, .1]])), ("BETWEEN", run(1, on, votes=nan), run(2, votes=nan)), ("VOID", run(1, on), run(2, code="d")), ("VOID", run(1, on), run(2, word="VOID", why="1 laid walks")), ("STOP AT GATE TWO", run(1, st, word="STOP AT GATE TWO"), run(2)), ("STOP AT GATE TWO", run(1, alone(None, bad)), run(2, alone(q(8, .1, math.nan), None))), ("GO", run(1, alone(None, good)), run(2, alone(bad, None))), ("STOP", run(1, on, votes=[[.1, 0., .1, .1]] * 6, votes24=[[.1, 0., .1, .1]] * 6), run(2, votes=[[.1, 0., .1, .1]] * 6, votes24=[[.1, 0., .1, .1]] * 6)), ("refused", run(1), run(2)), ("refused", run(1, on), run(1)), ("refused", run(1, on), run(2, word="GATE ONLY")), ("refused", run(1, on), run(2, graph="ln1")), ("refused", run(1, on), run(2, ids=[T.PROOF, "3"]))]
        got = [ask(a, b, loud) for _, a, b in L]; hold("both lots together: GO, NOT TOLD, BETWEEN, VOID (another code; a lot VOID), STOP at the gate, also when each lot's run asked one set alone and both fail; STOP at the judge; no gate, one lot twice, a run cut short, the proof walk or its graph: refused", all(g == w or g.startswith(w + ":") for g, (w, _, _) in zip(got, L)), [g[:16] for g in got]); hold("no line of it calls a find a tree or a trunk", not calls_it("\n".join(loud)), calls_it("\n".join(loud)) or "")
        R = []
        for a in (([(f"{D}/raw-{T.PROOF}", D, "-")] * 2, "g"), ([(f"{D}/raw-1", D, "-")] * 2, "ln1"), ([(f"{D}/raw-1", D, "-")] * 2, "g", None, (f"{D}/raw-{T.PROOF}", D))):
            try:
                TF.run(f"{D}/x.json", *a, say=lambda *x: None); R.append(False)
            except SystemExit as e:
                R.append("refused" in str(e))
        hold(f"walk {T.PROOF} among the walks or as the tapped one, or the graph ln1: refused", all(R), R); R = []
        for a in ((("c", "m"), None), (None, (f"{D}/raw-2", D))):
            try:
                TF.run(f"{D}/x.json", [(f"{D}/raw-1", D, "-")] * 2, "g", *a, say=lambda *x: None); R.append(False)
            except SystemExit as e:
                R.append("both together" in str(e))
        hold("the taps without the twin, or the twin without the taps: refused, for so no STOP could come", all(R), R)
    c = dict(laid=100, unread=1, no_band=40, unpainted=2); hold("VOID over 1 photo in 20 unpainted, of those that hold the band", not TF.too_few(c) and TF.too_few(dict(c, unpainted=3)) and not TF.too_few(dict(c, unread=0, unpainted=0)))


# ---------------------------------------------------------------- drawn photos, painted by what stands in them

def _known_paint(D, ids):
    """In place of trunk_woods._named: the names, and beside them which stem each px of the photo is on (no limb, no post, no shrub), as a small picture"""
    s = (ids >= 0) & (ids < 1000000); k = np.where(s, ids, 0); S = D["S"]; stem = s & (S[k, 10] == 0) & (S[k, 9] == 0); return _named(D, ids), cv2.imencode(".png", np.where(stem, k + 1, 0).astype(np.uint16))[1]


_named = W._named


def grow(space, seed, walks, laps, n, **k):
    """A drawn wood whose photos know what stands in them (`who`, a png), and the paint made of it: .95 on a stem, brought to the net's grid by area -> wood, walks, grounds"""
    W._named = _known_paint
    try:
        q = W.grow(space, seed, walks, laps=laps, each=lambda f, j: TV.many(f, j, n), **k)
    finally:
        W._named = _named
    trunk, other = TP.TRUNK, TP.NAMES.index("bush")
    for L in q[1]:
        for p in L:
            p["lab"], p["who"] = p["lab"]; g = cv2.resize((cv2.imdecode(p["who"], cv2.IMREAD_UNCHANGED) > 0).astype(np.float32) * .95, (72, 160), interpolation=cv2.INTER_AREA); p["paint"] = dict(grid=g, win=np.where(g > .5, trunk, other).astype(np.uint8))
    return q


def ready(q, n, paint=lambda p: p["paint"]):
    """A drawn wood's walks as `run` has them: read, only those that hold the band, outlined of their paint"""
    G = TV._G["ground"] = TV.ground_cells(q[2]); TV._G["kinds"] = W.KINDS; R = []
    for L in q[1]:
        P = [dict({k: v for k, v in L[i].items() if k not in ("paint", "who")}, spell=k, L=np.array([W.F, W.F, W.CX, W.CY]), lab=L[i]["lab"] + 1, i=i) for k, g in enumerate(TS.spells_of(np.array([p["t"] for p in L]), np.zeros(len(L)))) for i in g]; H = [p for p in TV.many(TV.read_one, P, n) if p["span"] is not None]; R.append(TV.many(TF.outlined, [(p, paint(L[p["i"]])) for p in H], n))
    return R, G


def edges_off(q, R):
    """Every outline carried back into its photo by the lens and set against the stem it stands on, at the row it was measured at -> how far off its two edges are (px of a picture 1280 tall) and is that stem alone there (nothing within 8 px of this picture), how many have no stem between their edges, and of the stems 14 px and more that run through the band, clear of the sides, how many have one"""
    E, none, two, n, got = [], 0, 0, 0, 0
    for L, P in zip(q[1], R):
        for p in P:
            who = cv2.imdecode(L[p["i"]]["who"], cv2.IMREAD_UNCHANGED); h, w = who.shape; at = lambda az, r=0.: TV.onto(p, p["c"] + np.array([math.sin(p["m"] + az), math.cos(p["m"] + az), p["k"] + r])); hit = set()  # noqa: E731,B023
            for b, wd, lean, _ in p["s"]:
                (x0, _), (x, y), (x1, _) = at(b - wd / 2), at(b), at(b + wd / 2); row = who[int(np.clip(y, 0, h - 1))]; k = row[int(np.clip(x, 0, w - 1))]
                if not k:                                # (its middle in the gap of two that came out as one, or no stem at all)
                    none += not (row[int(max(0, x0)):int(x1) + 1] > 0).any(); two += (row[int(max(0, x0)):int(x1) + 1] > 0).any(); continue
                hit.add(int(k)); i = int(np.clip(x, 0, w - 1)); a = i - np.argmax(np.r_[row[i::-1] != k, True]) + 1; z = i + np.argmax(np.r_[row[i:] != k, True]); E.append((2 * abs(x0 - a), 2 * abs(x1 - z), not (np.r_[row[max(0, a - 8):a], row[z:z + 8]] > 0).any()))
            rows = [at(0., r) for r in (-.19, -.1, 0., .06, .12)]; seen = [who[int(y)] for _, y in rows if 0 <= y < h]
            if len(seen) == 5:                           # (a stem that all five heights of the band show, alone at least 7 px of this picture wide)
                for k in set(np.unique(seen[2]).tolist()) - {0}:
                    c = [np.flatnonzero(s == k) for s in seen]
                    if all(len(v) >= 7 for v in c) and all(v[0] > 12 and v[-1] < w - 13 for v in c) and all(np.ptp(v) == len(v) - 1 for v in c):
                        n += 1; got += k in hit
    return np.array(E, float).reshape(-1, 3), none, two, n, got


def on_a_stem(q, F, key="fine"):
    X_ = W.truth(q[0]); return sum(np.hypot(*(X_[:, :2] - f[key]).T).min() < 1. for f in F)


def drawn(q, n):
    t0 = time.time(); R, G = ready(q, n); E, none, two, k, got = edges_off(q, R); e = E[:, :2].ravel(); one = E[E[:, 2] > 0, :2].ravel(); m = sum(map(len, R)); of = len(E) + two + none
    TF.say(f"  {sum(map(len, q[1]))} drawn photos, {m} hold the band; {of} outlines, {two} of them over the gap of two stems, {none} on no stem at all; {got} of {k} plainly seen stems outlined; an edge off {TS.cut(e, 1, (50, 80, 90))} px (50/80/90%, of a picture 1280 tall), of the {len(one) // 2} stems that stand alone {TS.cut(one, 1, (50, 80, 90))}")
    hold("THE JOIN: outlines within 3 px of what stands there, in the middle", np.median(e) <= 3 and np.median(E[:, :2], 0).max() <= 3 and np.median(one) <= 3, f"{np.median(e):.1f}; left {np.median(E[:, 0]):.1f}, right {np.median(E[:, 1]):.1f}; {100 * np.mean(e <= 3):.0f}% of all edges are, {100 * np.mean(one <= 3):.0f}% of those of stems that stand alone"); hold("and they stand on stems", none <= .02 * of and got >= .8 * k, f"{none} of {of} do not; {100 * got / k:.0f}% of the plain stems have one")
    F = TF.search(R, n, turns=False)[1][-1]; TF.say(f"  the paint as it is: bars {F['first']}, {F['bar']}; {len(F['up'])} finds, {on_a_stem(q, F['up'])} within 12 in of a stem ({time.time() - t0:.0f} s)"); hold("the paint as it is: finds, 8 in 10 on a stem", len(F["up"]) >= 4 and on_a_stem(q, F["up"]) >= .8 * len(F["up"]))
    zero = dict(grid=np.zeros((160, 72), np.float32), win=np.zeros((160, 72), np.uint8)); B, _ = ready(q, n, lambda p: zero); F = TF.search(B, n, turns=False)[1][-1]; hold("blank paint: no outline, no find", sum(len(p["s"]) for P in B for p in P) == 0 and not F["up"] and not F["F"], len(F["up"]))
    all_ = [p for L in q[1] for p in L]; g = np.random.default_rng(698); at = g.permutation(len(all_)); at = {id(all_[a]): all_[b]["paint"] for a, b in zip(at, np.roll(at, 1))}; B, _ = ready(q, n, lambda p: at[id(p)]); F = TF.search(B, n, turns=False)[1][-1]; hold("each photo given another's paint: 1 find at most", len(F["up"]) <= 1, f"{len(F['up'])}, with {sum(len(p['s']) for P in B for p in P)} outlines; the first bar {F['first']}"); TF.say(f"  {time.time() - t0:.0f} s")


# ---------------------------------------------------------------- files, all the way

def filed(q, n):
    """Walks as the store has them, read by `run`: each turned, moved, up to 4% smaller and raised in a frame of its own, laid on the map; their paint kept before"""
    t0 = time.time(); g = np.random.default_rng(4); X_ = W.truth(q[0]); by = np.bincount(np.concatenate([p["hold"][p["vis"] > .7] for p in q[1][0]]), minlength=len(q[0]["true"])); true = np.flatnonzero(W.known(q[0], q[1])); true = true[np.argsort(-by[true], kind="stable")][:14]; U = q[0]["true"][true][:, :3] * FT; blank = np.zeros((T.NY, T.NX))
    with tempfile.TemporaryDirectory() as D:
        def lot(name, first, turn, shift, size, rise):
            on = lambda x: FT * np.asarray(x); os.makedirs(f"{D}/{name}"); out = []  # noqa: E731
            for w, L in enumerate(q[1]):
                a, at = T._files(f"{D}/{name}/{w + first}", [(on(p["c"]), p["r"].T, blank) for p in L], turn + w, (shift[0] - w, shift[1] + 2 * w), size + .01 * w, rise + w, 0.); E = np.array([at(x) for x in on(q[2][w])]); t = g.uniform(10, 150, len(E)); np.c_[t, .25 * (t - 10), E, E[:, 1]].astype("<f4").tofile(f"{a[0]}/cloud-0000.bin"); out.append(a); have = {}
                for i, p in enumerate(L):
                    f = f"{a[0]}/key-{i:04d}"; open(f + ".jpg", "wb").write(p["jpg"].tobytes()); np.r_[[72, 0, 128, 0], p["lab"].ravel()].astype(np.uint8).tofile(f + ".yk"); have[f"key-{i:04d}.jpg"] = (TF._sha(f + ".jpg"), p["paint"]["grid"], p["paint"]["win"])
                json.dump(dict(kinds=W.KINDS), open(f"{a[0]}/yard-kinds.json", "w")); json.dump(dict(v=1, trunks=[np.asarray(at(on(np.r_[u[:2] / FT, 5.]))).tolist() for u in U]), open(f"{a[0]}/owner-trunks.json", "w")); TF._X["have"] = have; TF.keep_paint(str(w + first), f"{D}/paint", [])
            return out
        os.makedirs(f"{D}/twin"); A = lot("a", 11, 0., (0., 0.), 1., 100.); T._twin(f"{D}/twin", U, np.random.default_rng(1), 1.5); loud = []; J = TF.run(f"{D}/a.json", A, "ga1", (f"{D}/twin/clean.npz", f"{D}/twin/twin-map.json"), A[0][:2], f"{D}/paint", folder=f"{D}/look", run_="t", n=n, say=lambda *a: loud.append(str(a[0]))); text = "\n".join(loud)
        hold("a lot from its files: gate two GO ON by the taps, judged, whole", J["word"] == "JUDGED" and J["whole"] and J.get("gate", {}).get("word") == "GO ON" and "are shown" in J["gate"]["why"], (J["word"], J.get("why", ""), J.get("gate")))
        if J["word"] != "JUDGED":
            return
        TF.say(f"  gate two there, known / beside: the taps {TS.pc(J['gate']['taps']['known'])} / {TS.pc(J['gate']['taps']['beside'])} of {J['gate']['taps']['asked']}, the twin's {TS.pc(J['gate']['twin']['known'])} / {TS.pc(J['gate']['twin']['beside'])} of {J['gate']['twin']['asked']}")
        at = lambda J: np.array([f["fine"] for f in J["finds"]]).reshape(-1, 2) / FT; F = at(J); s = sum(np.hypot(*(X_[:, :2] - u).T).min() < 1 for u in F); hold("the finds of the files stand where the wood's stems do", len(F) >= 4 and s >= .8 * len(F), f"{s} of {len(F)}")
        hold("the log holds no photo's name, no place, no nan", not re.search(r"key-|nan|raw-|/tmp", text) and max(map(len, loud)) <= 890, max(map(len, loud))); hold("no line of it calls a find a tree or a trunk", not calls_it("\n".join(x for x in loud if "GATE TWO" not in x and not x.startswith("  the owner's") and not x.startswith("  the twin's"))), calls_it("\n".join(x for x in loud if "GATE TWO" not in x and not x.startswith("  the ")))[:3] or "")
        text = json.dumps([J["finds"], J["places"]], default=TF._plain) + "".join(open(f"{D}/look/{w}/edgelook-trunks.json").read() for w in J["ids"]); hold("nor does what is kept or drawn", not re.search(r"\btrees?\b", text) and '"shapes": [{' in text.replace('":[{', '": [{'), re.findall(r".{20}\btrees?\b.{20}", text)[:2] or "")
        off = []                                         # (the boxes: on the photo's own stem, by its TRUE place and turn)
        for w, L in enumerate(q[1]):
            for p in json.load(open(f"{D}/look/{w + 11}/edgelook-trunks.json"))["photos"]:
                o = L[int(p["key"][4:8])]; d = np.hypot(*(X_[:, :2] - o["C"][:2]).T)
                for x in p["shapes"]:
                    B = np.array(x["pts"]) * [W.W, W.H]
                    if "it is drawn where it should be" not in x["say"] and len(B) == 5 and x["ft"] < 30:
                        z = (np.c_[X_[:, :2], np.full(len(X_), o["C"][2])] - o["C"]) @ o["R"].T; z = z[(z[:, 2] > 1) & (np.abs(d - x["ft"]) < 4)]; z = z[:, :2] / z[:, 2:]; u = z[:, 0] * (1 + W.BEND * (z ** 2).sum(1)) * W.F + W.CX; off += [np.abs(u - B[:, 0].mean()).min()] if len(u) else []
        hold("the boxes drawn stand on the photos' own stems", len(off) > 20 and np.median(off) < 12, f"{len(off)} boxes, {TS.cut(off)} px beside (20/50/80%)")
        B = lot("b", 21, 2.2, (-31., 12.), .96, 57.); loud = []; K = TF.run(f"{D}/b.json", B, "gb1", paint=f"{D}/paint", gate=f"{D}/a.json", n=n, say=lambda *a: loud.append(str(a[0]))); H = at(K); far = np.array([np.hypot(*(H - u).T).min() for u in F]) if len(H) else np.array([99.])
        f = f"{B[0][0]}/key-0010.jpg"; b = open(f, "rb").read(); open(f, "ab").write(b"\0"); C = TF.run(f"{D}/e.json", B, "gb1", paint=f"{D}/paint", upto="gate", n=n, say=lambda *a: None); hold("a second run paints nothing again; a photo whose bytes changed has no paint any more, the others keep theirs", K["photos"]["unpainted"] == 0 and C["photos"]["unpainted"] == 1, (K["photos"], C["photos"]))
        hold("the walks in other frames of their own give the same places to 1 in", len(H) == len(F) and np.median(far) < 1 / 12 and far.max() < 3 / 12, f"{len(F)} and {len(H)}, off {TS.cut(12 * far, 2, (50, 100))} in")
        W_ = TF.both(f"{D}/o.json", f"{D}/a.json", f"{D}/b.json", say=lambda *a: loud.append(str(a[0]))); TF.say(f"  both files together: {W_['word']}, {W_['places']} places, shown {TS.pc(W_['shown'])}, moved {TS.pc(W_['moved'])}"); hold("both lots' files together have a word", W_["word"] in ("GO", "BETWEEN", "NOT TOLD") and W_["places"] == len(J["votes"]) + len(K["votes"]))
        open(f, "wb").write(b); g_ = dict(json.load(open(f"{D}/a.json")), gate=dict(word="STOP", why="made so")); json.dump(g_, open(f"{D}/s.json", "w")); json.dump(dict(g_, code="other"), open(f"{D}/c.json", "w")); ask = lambda *a, **k: TF.run(f"{D}/e.json", *a, paint=f"{D}/paint", n=n, say=lambda *a: None, **k)["word"]  # noqa: E731
        os.makedirs(f"{D}/bare"); z = np.load(f"{D}/paint/paint-21.npz"); names = z["names"]; hold("the paint kept holds the chance, the names and today's outlines", z["grid"].shape == (len(names), 160, 72) and z["win"].shape == z["grid"].shape and len(z["outlines"]) == z["first"][-1] > 100)
        got = [ask(B, "gb1", gate=f"{D}/s.json"), ask(B, "gb1", gate=f"{D}/c.json"), ask(B, "gb1"), TF.run(f"{D}/e.json", B, "gb1", paint=f"{D}/bare", n=n, say=lambda *a: None)["word"]]
        for w in B[1:]:
            os.remove(f"{w[0]}/onref.json")
        got.append(ask(B, "gb1")); hold("a STOP of gate two ends the other lot's run; gate two unread: painted, and no finder; another code, no paint at all, one laid walk: VOID", got == ["STOP AT GATE TWO", "VOID", "GATE ONLY", "VOID", "VOID"], got)
    TF.say(f"  {time.time() - t0:.0f} s")


# ---------------------------------------------------------------- the finder on made-up woods

def woods(which, n):
    """(6)'s second line, on trunk_rays.py's woods; outlines drawn from the truth, a quarter of their edges 8 px off"""
    TV._G.update(kinds=None, ground=np.zeros((0, 4)))
    for spec, rates in which:
        t0 = time.time(); w = TR.wood(spec, n); t = TR.truth(w); TF.say(f"  {spec}: {sum(map(len, w['R']))} photos ({time.time() - t0:.0f} s)")
        for rec, lam in rates:
            t0 = time.time(); P, st = TR.draw(w, rec, lam, "stick", 3, 1); J = TF.judge(P, TV._G["ground"], n); r = J["R"][-1]; k = TR.mark(J["F"], t); word = TF.rule(J["V"], J["V24"])[0]; loud = []; TF.lines([str(i + 1) for i in range(len(P))], J, lambda *a: loud.append(str(a[0]))); loud.append(" ".join(TF.rule(J["V"], J["V24"]))); bars = [b for q in J["R"].values() for b in (q["first"], q["bar"]) if b is not None]
            TF.say(f"  {spec}, {st['rec']:.2f} outlined, {st['stick']:.2f} false a photo: {word}; bars {r['first']}, {r['bar']}; {k['n']} finds, {k['twelve']} within 12 in of a stem ({k['six']} within 6), {k['thing']} on a thing that is none, {k['none']} on nothing; {k['got']} of {k['can']} stems; {TF.told_of(J['V'])}; {time.time() - t0:.0f} s")
            if spec.startswith("bare"):
                hold(f"{spec} at {lam}: no line calls a find a tree or a trunk, no bar under 15", not calls_it("\n".join(loud)) and all(b >= 15 for b in bars), (calls_it("\n".join(loud))[:2], bars))
            else:
                hold(f"{spec}: 15 finds, 8 in 10 on a stem, GO", k["n"] >= 15 and k["twelve"] >= .8 * k["n"] and word == "GO"); hold("  no line calls a find a tree or a trunk, no bar under 15", not calls_it("\n".join(loud)) and all(b >= 15 for b in bars))


def selftest(n=1, which="wdfW"):
    t0 = time.time(); BAD.clear(); TF.say(f"trunk_find, its self-test: the code {TF.code_of()[:12]}, {n} at a time"); TO.held(); words()
    if set(which) & set("df"):
        q = grow(12, 698, 3, 1, n); TF.say(f"  the drawn wood: {time.time() - t0:.0f} s")
        if "d" in which:
            drawn(q, n)
        if "f" in which:
            filed(q, n)
    if "W" in which:
        woods((("bare:153", ((.3, .2), (.3, .6))), ("brushy:151", ((.3, .2),)), ("busy:152", ((.3, .2),))), n)
    if BAD:
        raise SystemExit(f"trunk_find: DOES NOT HOLD what 6.98 (6) asks before a real photo is read: {'; '.join(BAD)}")
    TF.say(f"trunk_find: ok ({time.time() - t0:.0f} s)")
