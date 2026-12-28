#!/usr/bin/env python3
"""WHAT eave_edges.py SAW, DRAWN ON THE WALK'S OWN PHOTOS (core session, 2026-12-28; docs/TWIN-TUNING.md 6.84): its private file undersides-<run>.json made into edgelook-undersides.json, one a walk, for the page /edges.html?tool=undersides (the frozen shape: edges_look.py's head; written by its `write`).

    python -I scan/tools/eave_look.py draw <undersides-<run>.json> <folder>      -> <folder>/<walk>/edgelook-undersides.json
    python -I scan/tools/eave_look.py draw <eave-carry-<run>.json> <folder>       -> <folder>/<walk>/edgelook-carry.json (docs/TWIN-TUNING.md 6.85, eave_carry.py's file; the page's ?tool=carry)
    python -I scan/tools/eave_look.py draw <eave-missed-<run>.json> <folder>      -> <folder>/<walk>/edgelook-missed.json (docs/TWIN-TUNING.md 6.88, eave_missed.py's file; the page's ?tool=missed)
    python -I scan/tools/eave_look.py --selftest [folder]                        (about a minute; the made-up files are left in that folder for scan/test/edges-page.test.js)

NOTHING HERE FEEDS BACK, and nothing is searched or judged: every kind and every reason is the kept file's own.
IN THAT FILE a photo's `walk` is its place in the list `walks` (those not asked, VOID, are in the list too), its `photo` the kept picture's own name; the numbers in its `lines` and the third of an `edge` cell are places in the list `lines`, -1 for a cell in no line; the third of a `bare` top is a place in `reasons`.
THE KINDS here: placed, a roof edge that is counted (a second look at one that is counted elsewhere too: each foot is counted once); alone, building that hangs and is not counted; height, building with nothing seen hanging (flush); other, an edge of another name, or building with more of it standing on over it; faint, edge cells in no line, and where the building ends in the picture and no edge was told.
A file kept before the photos' cameras were in it (`cam`, `t`, `at`; 2026-12-28) is drawn too: then no distance is said, a line is one kind, its greater part's, and lines this photo holds nothing of are not on it.
The log: counts only. What is written is PRIVATE like the photos.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, FAR = .3048, 26 * .3048
CELL = np.array([72., 128.])                    # a photo's cells: places on it are held together and cut in these
LINES, BARE = 30, 37                            # of the 40 photos a walk: so many for lines while others wait, so many with the bare tops
SAID = {0: "something with no name", 1: "the building", 2: "a plant or tree", 3: "a fence", 4: "the sky", 5: "the ground", 6: "a deck or pergola", 7: "another thing"}
ENDS = "the building ends here in the picture, but "
BUT = {5: "that is low down, under 6.5 ft", 6: "the phone had no distance there", 7: "a plant stands before it there", 8: "the distances run on past that place with no step", 9: "the phone had no distance for a stretch just there", 10: "the phone had too little distance on the building right under it", 11: "something nearer to the phone shows just over it", 12: "what is right under it stands nearer to the phone than the end itself", 13: "neither the distance nor the name turns clearly there", 14: "the walk saw no ground under it, so how high it is is not known"}


def say(s):
    print(s, flush=True)


# ---------------------------------------------------------------- the file's lines, foot by foot

def feet_of(J):
    """Each line -> L ft long, its feet along it, their places on the map, and each foot's (kind, why)"""
    out = []
    for l in J["lines"]:  # noqa: E741
        a, b = np.array(l["ends"], float); n = len(l["feet"]); at = np.array(l["at"], float) if "at" in l else np.linspace(0, max(1e-9, np.linalg.norm(b - a) / FT), n); out.append(dict(l, exact="at" in l, at=at, a=a, d=(b - a) / max(1e-9, np.linalg.norm(b - a)), L=at[-1] + 1))
    import eaves as EV
    K = EV.KNOBS; P = [x["a"] + x["at"][:, None] * FT * x["d"] for x in out]; C = [(p, x["n"]) for x, q in zip(out, P) for p, f in zip(q, x["feet"]) if f["counted"]]; Q, N = (np.array([c[k] for c in C]) for k in (0, 1))
    for x, q in zip(out, P):
        x["kind"] = []; n = np.array(x["n"]); along = K["step"] + .01 if x["exact"] else 2 * FT      # (kept without `at`: a foot's place along its line is known to a foot or two)
        for p, f in zip(q, x["feet"]):
            if x["name"] != 1:
                k = ("other", "name")
            elif f["wall_on"]:
                k = ("other", "wall")
            elif not x["hangs"]:
                k = ("height", "")
            elif f["counted"]:
                k = ("placed", "")
            elif x["laid"] and len(C) and ((np.abs((Q - p)[:, :2] @ [-n[1], n[0]]) <= along) & (np.abs((Q - p)[:, :2] @ n) <= K["alike"] + .01) & (np.abs((Q - p)[:, 2]) <= K["alike"] + .01) & (N @ n > .5)).any():      # (the very test of eaves.once, by which this foot was left out of the count)
                k = ("placed", "again")
            else:
                k = ("alone", "aside" if x["laid"] else "unlaid")
            x["kind"].append(k)
    return out


def words(x, k):
    """One line in words; what its kind means is the page's to say"""
    kind, why = k; past = SAID.get(x["past"], "not known") if x["past"] != 1 else "its own roof, or a building behind it"; s = [f"part of a line {x['L']:.0f} ft long"]
    if x["name"] != 1:
        s.append(f"it is the edge of {SAID.get(x['name'], SAID[7])}, not of a building")
    elif why == "wall":
        s.append("the building goes on above it: window glass, or a roof before a higher wall")
    elif kind != "height":
        s.append(f"what is under it lies {x['hang_in']:.0f} in farther back")
    s += [f"past it in the picture: {past}"] * (why != "wall")
    return "; ".join(s + dict(again=["the same edge is counted from another look at it"], unlaid=["not counted: this part of the walk could not be laid on the other walks"], aside=["not counted: this walk only bears out the one that was asked"]).get(why, []))


# ---------------------------------------------------------------- on one photo

def clip(a, b):
    """The piece of a-b (0-1 of the photo) inside it, or None"""
    d = b - a; lo, hi = 0., 1.
    for i in (0, 1):
        if abs(d[i]) < 1e-12:
            if not 0 <= a[i] <= 1:
                return None
        else:
            s, e = sorted((-a[i] / d[i], (1 - a[i]) / d[i])); lo, hi = max(lo, s), min(hi, e)
    return np.array([a + lo * d, a + hi * d]) if hi > lo else None


def stroke(cam, a, b):
    """A straight piece on the map -> where it is on the photo (cam: its place, its turn by rows, its lens, how wide and high), and how far off its middle is, ft; None where it is not in it"""
    c = np.array(cam, float); q = (np.array([a, b]) - c[:3]) @ c[3:12].reshape(3, 3); z = q[:, 2]
    if z.max() <= .3:
        return None
    if z.min() < .3:
        i = int(z.argmin()); q[i] += (q[1 - i] - q[i]) * (.3 - z[i]) / (z[1 - i] - z[i])
    p = (q[:, :2] / q[:, 2:] * c[12:14] + c[14:16]) / c[16:18]; s = clip(*p)
    return None if s is None else (s, float(np.linalg.norm((np.array(a) + b) / 2 - c[:3])) / FT)


def cut(s, own, gap=8., pad=1.):
    """A stroke and this photo's own cells on it -> [(piece, whether this photo shows it)]: its cells a gap or less apart are one look (they are that line's already, within 6 in of it: up to 9 cells off where it is 6 ft away)"""
    A, B = s * CELL; L = np.linalg.norm(B - A)
    if L < 1e-6:
        return []
    d = (B - A) / L; q = own * CELL - A if len(own) else np.zeros((0, 2)); t = q @ d; t = np.sort(t[(np.abs(q @ [-d[1], d[0]]) < 10) & (t > -2) & (t < L + 2)]); on = []
    for v in t:
        if on and v - on[-1][1] <= gap:
            on[-1][1] = v
        else:
            on.append([v, v])
    on = [[max(0., a - pad), min(L, b + pad)] for a, b in on]
    if on:                                       # (what is left over at an end by less than 3 cells is the same look)
        on[0][0] *= on[0][0] > 3; on[-1][1] = L if L - on[-1][1] < 3 else on[-1][1]
    out, e = [], 0.
    for a, b in on + [[L, L]]:
        out += [(e, a, False)] * int(a - e > 1) + [(a, b, True)] * int(b > a); e = b
    return [(((A + np.outer((a, b), d)) / CELL).clip(0, 1).tolist(), y) for a, b, y in out]


def strung(P, tags):
    """Cells of one tag that lie side by side -> [(tag, how many, line of places)]; one by itself is a short dash"""
    out = []; P = np.asarray(P, float).reshape(-1, 2)
    for g in dict.fromkeys(tags):
        k = np.array([i for i, q in enumerate(tags) if q == g]); q = P[k] * CELL; q = q[np.lexsort((q[:, 1], q[:, 0]))]; left = np.ones(len(q), bool)
        while left.any():
            i = int(np.flatnonzero(left)[0]); left[i] = False; run = [q[i]]
            while left.any():
                j = np.flatnonzero(left); e = np.linalg.norm(q[j] - run[-1], axis=1); m = int(e.argmin())
                if e[m] > 4.5:
                    break
                run.append(q[j[m]]); left[j[m]] = False
            r = np.array(run); r = np.array([r[0] - [.8, 0], r[0] + [.8, 0]]) if np.ptp(r, axis=0).max() < 1 else r; out.append((g, len(run), (r / CELL).clip(0, 1).tolist()))
    return out


def one_photo(p, X, reasons, faint):
    """-> the shapes of one photo, and what is said of it"""
    ok = [e for e in p["edge"] if e[0] is not None and e[1] is not None and 0 <= e[0] <= 1 and 0 <= e[1] <= 1]; S = {k: [] for k in ("faint", "other", "height", "alone", "placed")}; own = {}; told = {q[0]: q for q in p["lines"]}
    for e in ok:
        own.setdefault(e[2], []).append(e[:2])

    def add(n, k, s, ft, more=""):
        for pts, here in cut(s, np.array(own.get(n, []), float).reshape(-1, 2)):
            S[k[0]].append(dict(kind=k[0], pts=pts, ft=ft, photos=X[n]["photos"], say=words(X[n], k) + more + ("" if here else "; this photo has no piece of it, it is drawn where it should be")))
    if p.get("cam"):                             # every foot where it is; the lines of other photos too, where this one stands before them and near enough
        C = np.array(p["cam"][:3])
        for n, x in enumerate(X):
            m = x["a"] + x["d"] * (np.clip((C - x["a"]) @ x["d"], 0, (x["L"] - 1) * FT))
            if n not in told and not (x["name"] == 1 and x["walk"] == p["walk"] and x["laid"] == p["laid"] and np.linalg.norm(C - m) < FAR and (C - m)[:2] @ np.array(x["n"]) > 0):
                continue
            i = 0
            while i < len(x["at"]):
                j = i
                while j + 1 < len(x["at"]) and x["kind"][j + 1] == x["kind"][i]:
                    j += 1
                e = (x["at"][i] - .5, x["at"][j + 1] - .5 if j + 1 < len(x["at"]) else x["at"][j] + .5); s = stroke(p["cam"], *(x["a"] + v * FT * x["d"] for v in e))
                if s:
                    add(n, x["kind"][i], s[0], round(s[1], 1))
                i = j + 1
    else:                                        # the two ends alone are known, not how the feet between them lie on the picture
        for n, u0, v0, u1, v1, *_ in p["lines"]:
            x = X[n]; k = max(dict.fromkeys(x["kind"]), key=x["kind"].count); rest = len(x["kind"]) - x["kind"].count(k); q = np.array(own.get(n, []), float).reshape(-1, 2)
            if None in (u0, v0, u1, v1):         # (an end behind the phone: as far as this photo's own cells go)
                if len(q) < 2:
                    continue
                c = q * CELL; d = np.linalg.svd(c - c.mean(0), full_matrices=False)[2][0]; t = (c - c.mean(0)) @ d; s = clip(*((c.mean(0) + np.outer((t.min(), t.max()), d)) / CELL)) if np.ptp(t) > .5 else None
            else:
                s = clip(np.array([u0, v0]), np.array([u1, v1]))
            if s is not None:
                add(n, k, s, None, f"; {rest} of its {len(x['kind'])} ft are of another kind" if rest else "")
    bits = [(g == 1, c, dict(kind="faint", pts=q, ft=None, photos=None, say=f"an edge of {SAID.get(g, SAID[7])} by this photo; no line of many photos was made of it")) for g, c, q in strung(own.get(-1, []), [e[3] for e in ok if e[2] == -1])]
    top = [b for b in p["bare"] if b[0] is not None and b[1] is not None and 0 <= b[0] <= 1 and 0 <= b[1] <= 1]; tops = strung([b[:2] for b in top], [b[2] for b in top]); but = lambda c: BUT.get(c) or (reasons[c] if c < len(reasons) else "no edge was told")  # noqa: E731
    bits += [(True, c, dict(kind="faint", pts=q, ft=None, photos=None, say=ENDS + but(g))) for g, c, q in tops]; S["faint"] = [v[2] for v in sorted(bits, key=lambda v: (not v[0], -v[1]))[:faint]]
    name = dict(placed="roof edge, counted", alone="roof edge, not counted", height="the building's end with nothing seen hanging out over it", other="an edge with the building going on above it"); W = []
    for n in sorted((n for n in told if X[n]["name"] == 1), key=lambda n: -len(own.get(n, []))):
        k = max(dict.fromkeys(X[n]["kind"]), key=X[n]["kind"].count); W.append(f"{name[k[0]]}, {X[n]['L']:.0f} ft long, by {X[n]['photos']} photos")
    if len(W) > 3:
        W[3:] = [f"{len(W) - 3} edges more of the building"]
    if tops:
        c = {}
        for g, _, _ in tops:
            c[g] = c.get(g, 0) + 1
        W.append(f"no edge told in {len(tops)} place{'s' * (len(tops) > 1)} where the building ends in the picture: " + ", ".join(f"{but(g)} ({m})" for g, m in sorted(c.items(), key=lambda v: -v[1])))
    o = sum(X[n]["name"] != 1 for n in told); W += [f"{o} edge{'s' * (o > 1)} of plants or other things"] * bool(o)
    return [v for k in S for v in S[k]], "; ".join(W or ["no edge, and no place where a building ends in the picture"])


def picks(P, X, most):
    """Which photos: the best look at every line (the building's first, by the feet that are counted), and more of its long ones, then those with a bare top and no line, then those with nothing. P: one walk's photos in their order -> their places in it"""
    held = {}; got = []
    for i, p in enumerate(P):
        for q in p["lines"]:
            held.setdefault(q[0], {})[i] = sum(e[2] == q[0] for e in p["edge"])
    best = [max(held[n], key=lambda i: (held[n][i], -i)) for n in held]; rank = sorted(zip(held, best), key=lambda v: (X[v[0]]["name"] != 1, -sum(f["counted"] for f in X[v[0]]["feet"]), -X[v[0]]["L"], v[0])); L = []
    for n, b in rank:                            # (a photo taken already may show this line nearly as well)
        if not any(held[n].get(g, 0) >= .7 * held[n][b] for g in L):
            L.append(b)
    for k in (2, 3, 4):                          # (one photo holds some 10 ft of a long edge: another look at the building's lines for each, from elsewhere on the walk)
        for n, _ in rank:
            q = [i for i in held[n] if held[n][i] >= 3 and all(abs(i - g) > 5 for g in L if g in held[n])]
            if X[n]["name"] == 1 and X[n]["L"] > 10 * (k - 1) and q and sum(g in held[n] for g in L) < k:
                L.append(max(q, key=lambda i: (held[n][i], -i)))
    more = sorted((i for i, p in enumerate(P) if p["lines"] and i not in L), key=lambda i: (-sum(e[2] >= 0 and X[e[2]]["name"] == 1 for e in P[i]["edge"]), i)); B = sorted((i for i, p in enumerate(P) if not p["lines"] and p["bare"]), key=lambda i: (-len(P[i]["bare"]), i)); N = [i for i, p in enumerate(P) if not p["lines"] and not p["bare"]]; apart = []; late = []
    for i in B:                                  # (one after another they show the same)
        (apart if all(abs(i - j) > 3 for j in apart) else late).append(i)
    N = [N[i] for i in dict.fromkeys(np.linspace(0, len(N) - 1, min(len(N), most)).round().astype(int).tolist())] if N else []; N = N[::max(1, len(N) // 5)] + [i for j, i in enumerate(N) if j % max(1, len(N) // 5)]
    for Q, upto in ((L, LINES), (apart, BARE), (N, most), (L, most), (apart, most), (more, most), (late, most)):
        for i in Q:
            if len(got) < upto and i not in got:
                got.append(i)
    return sorted(got), len(set(L) & set(got)), len(set(L))


WHAT = "Going up a picture past an eave, the distances the phone measured come toward you (the wall, the underside, the gutter) and then jump away, or the picture turns to sky or tree. That place is taken as the roof's edge where four photos or more, not all from one spot, put it on one straight line. The phone's distances reach some 26 ft, so a roof farther off than that is not asked about. The numbers and words here are the run's own; nothing is changed by drawing them."


# ---------------------------------------------------------------- the edges carried on (eave_carry.py)

AWAY_ = "; this photo has no piece of it, it is drawn where it should be"
OF = dict(depth="placed", carried="alone", between="cable", names="height", deck="faint")
STOP = dict(end="here the photos say that the edge ends", aside="past here the photos fit another edge better, 1.5 to 4 ft farther in or out", dark="past here no photo can tell", reach="it was asked no farther than this")
WHAT_C = "First come the pieces of roof edge that the phone's own distances measured. Each is then carried on along the same straight line, foot by foot, by the photos in which the building ends just there, with no distance needed, until the photos speak against it or cannot tell. An edge seen only by where the building ends, no distance asked, counts only where two walks each found it by themselves. Nothing is changed by drawing these."


def carry_words(e):
    s = {"depth": f"the phone measured {e['known_ft']} ft of this edge" + (f", and it was carried on to {e['line_ft']} ft" if e["line_ft"] > e["known_ft"] else "") + ("" if e["borne"] else "; where the building ends in the photos does not bear this line out, so it was not carried on"),
         "carried": f"carried on from {e['known_ft']} ft that were measured, to {e['line_ft']} ft in all", "between": "no photo could tell here; the edge goes on past it", "names": f"part of an edge {e['line_ft']} ft long; {e['walks']} walks found it, each by itself; no distance was asked for it", "deck": "a deck or a pergola stands just past it, so it is not taken for a roof's edge"}
    return s[e["kind"]]


CARRY = dict(name="carry", of=OF, words=carry_words, what=WHAT_C, told=(("depth", "of measured edge"), ("carried", "carried on"), ("names", "by where the building ends alone"), ("deck", "at a deck's foot")), count=(("measured", "placed"), ("carried on", "alone"), ("between", "cable"), ("by names alone", "height"), ("at a deck's foot", "faint")))
# the same edges with what 6.88 adds to them (eave_missed.py): one walk's, by names and its own depth; what was carried on past a corner. Of the stops only the corners: the rest, and a deck's foot, are on 6.85's own drawing
STOP_M = dict(corner="another edge meets this one here, so what was carried on past it is not counted")
BORE = dict(dep4="the phone's own distances have an edge there in 4 photos or more", dep2="the phone's own distances have an edge there in 2 or 3 photos", known="an edge this walk measured lies in line with it, at a corner with it or at its height", climb="it was looked at from low down and from close under", stands="it was seen from 6 places or more", spells="it was looked at twice, some time apart", piece="the picture has a line there", against="many of the looks do not bear it out", low="only looks from low down found it", rim="it lies at the rim of where was searched")
WHAT_M = "The edges that were measured, carried on and found by two walks are drawn again, as on the page's other drawing of them, and three things are added. An edge that ONE walk saw by itself, by where the building ends in its photos, and that its own distances or an edge it measured bear out: on trial, and in no map. Where a carried edge meets another at a corner. And, paler, what had been carried on past such a corner: kept, and not counted. Nothing is changed by drawing these."


def missed_words(e):
    if e["kind"] == "one":
        up, down = ([BORE[w] for w in e["why"] if (w in ("against", "low", "rim")) == d] for d in (False, True)); return f"part of an edge {e['line_ft']} ft long that one walk alone saw; for it: {', and '.join(up)}" + (f"; against it: {', and '.join(down)}" if down else "")
    return "it was carried on past a corner with another edge, so it is not counted" if e["kind"] == "past" else carry_words(e)


MISSED = dict(name="missed", of=dict(depth="placed", carried="alone", between="alone", names="height", one="cable", past="faint"), words=missed_words, what=WHAT_M, told=(("one", "by one walk alone"), ("depth", "of measured edge"), ("carried", "carried on"), ("names", "by two walks, by where the building ends"), ("past", "past a corner")), count=(("one walk's", "cable"), ("measured", "placed"), ("carried on", "alone"), ("by two walks' names", "height"), ("past a corner", "faint")))


def carry_photo(p, J, O=CARRY):
    """One photo -> its shapes, what is said of it, and the pieces it bears itself"""
    on = set(p["on"]); C = np.array(p["cam"][:3]); S = []; ft = dict.fromkeys(O["of"], 0)
    for k, e in enumerate(J["edges"]):
        a, b = np.array(e["ends"], float); d = np.linalg.norm((a + b) / 2 - C)
        if k in on or d < FAR and (C - (a + b) / 2)[:2] @ np.array(e["n"]) > 0:
            s = stroke(p["cam"], a, b)
            if s:
                S.append(dict(kind=O["of"][e["kind"]], pts=s[0].clip(0, 1).tolist(), ft=round(s[1], 1), photos=e["photos"], say=O["words"](e) + ("" if k in on else AWAY_))); ft[e["kind"]] += (k in on) * round(float(np.linalg.norm(b - a)) / FT)
    for e in J["stops"]:
        a = np.array(e["at"], float); s = stroke(p["cam"], a - [0, 0, .7 * FT], a + [0, 0, .7 * FT]) if e["piece"] in on or np.linalg.norm(a - C) < FAR and (C - a)[:2] @ np.array(e["n"]) > 0 else None
        if s:
            S.append(dict(kind="other", pts=s[0].clip(0, 1).tolist(), ft=round(s[1], 1), photos=None, say=(STOP | STOP_M)[e["how"]]))
    W = [f"{n} ft {w}" for k, w in O["told"] if (n := ft[k])]; return sorted(S, key=lambda q: ("faint", "other", "cable", "height", "alone", "placed").index(q["kind"])), "this photo bears out " + ", ".join(W) if W else "this photo bears out only a foot or two between", on


def carry_picks(P, J, most):
    """Those that bear out what the others taken do not yet, by feet, what was carried and what is by names before what was measured; then the fullest"""
    w = np.array([{"depth": 1, "deck": 1, "between": .5}.get(e["kind"], 3) * np.linalg.norm(np.subtract(*e["ends"])) for e in J["edges"]]); left = np.full(len(w), 3.); got = []      # (three looks at each piece)
    while len(got) < min(most, len(P)):
        v = [(sum(w[k] * left[k] for k in p["on"]) + 1e-6 * len(p["on"]) if i not in got else -1.) for i, p in enumerate(P)]; i = int(np.argmax(v)); got.append(i); left[P[i]["on"]] = np.maximum(0, left[P[i]["on"]] - 1)
    return sorted(got)


def draw_carry(J, run, folder, say=say, O=CARRY):
    import edges as ED
    import edges_look as LK
    done = 0
    for w, walk in enumerate(J["walks"]):
        P = sorted((p for p in J.get("photos", []) if p["walk"] == w), key=lambda p: (p.get("t") or 0, p["photo"]))
        if not P:
            say(f"  walk {walk}: {'VOID, ' if walk in J.get('void', []) else ''}none of its photos bears out an edge, so nothing is drawn (an older drawing of it stays as it was)."); continue
        got = carry_picks(P, J, LK.MOST); out = []
        for i in got:
            S, why, _ = carry_photo(P[i], J, O); out.append(dict(key=P[i]["photo"], t=P[i].get("t"), why=why, shapes=S))
        LK.write(ED, folder, O["name"], walk, run, O["what"] + ("" if not str(J["word"]).startswith("NOT JUDGED") else " This run ended before its own checks were done."), out); done += 1; n = lambda k: sum(s["kind"] == k for p in out for s in p["shapes"])  # noqa: E731
        say(f"  walk {walk}: {len(out)} photos drawn of the {len(P)} that bear out an edge. Pieces: {', '.join(f'{w} {n(k)}' for w, k in O['count'])}; stops {n('other')}; {sum(s['say'].endswith(AWAY_) for p in out for s in p['shapes'])} of them drawn where other photos put them.")
    return done


def draw(kept, folder, say=say):
    """The kept file -> one drawing a walk -> how many"""
    if m := re.fullmatch(r"eave-carry-([a-z0-9]{1,20})\.json", os.path.basename(kept)):
        J = json.load(open(kept)); assert J.get("v") == 1 and J.get("tool") == "carry", "a kept file of another shape than this reads"; return draw_carry(J, m[1], folder, say)
    if m := re.fullmatch(r"eave-missed-([a-z0-9]{1,20})\.json", os.path.basename(kept)):
        J = json.load(open(kept)); assert J.get("v") == 1 and J.get("tool") == "missed", "a kept file of another shape than this reads"
        if J["word"] == "NO WORD":
            say("  The run it was asked of did not come out again, so it is not drawn: what is beside the photos stays."); return 0
        return draw_carry(dict(J, stops=[e for e in J.get("stops", []) if e["how"] == "corner"]), m[1], folder, say, MISSED)
    import edges as ED
    import edges_look as LK
    J = json.load(open(kept)); assert J.get("v") == 1, "a kept file of another shape than this reads"; run = re.fullmatch(r"undersides-([a-z0-9]{1,20})\.json", os.path.basename(kept)); run = run[1] if run else ""; done = 0; X = feet_of(J) if J.get("lines") else []; by = {}
    for p in J.get("photos", []):
        by.setdefault(p["walk"], []).append(p)
    for w, walk in enumerate(J["walks"]):
        P = by.get(w)
        if not P:
            say(f"  walk {walk}: {'VOID, ' if walk in J.get('void', []) else ''}none of its photos was asked, so nothing is drawn (an older drawing of it stays as it was)."); continue
        P.sort(key=lambda p: (p.get("t") or 0, p["photo"])); got, had, all_ = picks(P, X, LK.MOST); out = []
        for i in got:
            S, why = one_photo(P[i], X, J["reasons"], LK.FAINT); out.append(dict(key=P[i]["photo"], t=P[i].get("t"), why=why, shapes=S))
        LK.write(ED, folder, "undersides", walk, run, WHAT + ("" if not str(J["word"]).startswith("NOT JUDGED") else " This run ended before its own checks were done."), out); done += 1; n = lambda k: sum(s["kind"] == k for p in out for s in p["shapes"])  # noqa: E731
        say(f"  walk {walk}: {len(out)} photos drawn of {len(P)} asked: {sum(bool(P[i]['lines']) for i in got)} that hold a line ({had} of the {all_} looks chosen for the lines), {sum(bool(P[i]['bare']) and not P[i]['lines'] for i in got)} with the building's end and no edge there, {sum(not P[i]['bare'] and not P[i]['lines'] for i in got)} with neither. Pieces: counted {n('placed')}, not counted {n('alone')}, nothing hanging {n('height')}, other {n('other')}, in no line {n('faint')}; {sum('no piece of it' in s['say'] for p in out for s in p['shapes'])} of them drawn where other photos put them.")
    return done


# ---------------------------------------------------------------- the self-test

def test_file():
    """A kept file by hand: one photo 14 ft before an eave that runs left to right, 5 ft over the phone; ft on the map"""
    f = lambda r, c, w: dict(roof=r, counted=c, wall_on=w); l = lambda y, z, feet, **k: dict(dict(walk=0, laid=True, name=1, hangs=True, hang_in=11., past=4, photos=9, spells=2, doubt_in=[3, 3], slope=0, ends=[[-4 * FT, y * FT, z * FT], [(len(feet) - 5) * FT, y * FT, z * FT]], n=[0., -1.], at=list(range(len(feet))), feet=feet), **k)  # noqa: E731, E741
    R = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); cam = [0, -14 * FT, 5 * FT, *R.ravel().tolist(), 443, 443, 144, 320, 288, 640]; u = lambda x, y, z: [(443 * x / (y + 14) + 144) / 288, (320 - 443 * (z - 5) / (y + 14)) / 640]  # noqa: E731
    lines = [l(0, 10, [f(1, 1, 0)] * 6 + [f(0, 0, 1)] * 3), l(.5, 10.4, [f(1, 0, 0)] * 6), l(0, 8, [f(0, 0, 0)] * 9, hangs=False), l(0, 12, [f(0, 0, 0)] * 9, name=2), l(0, 6, [f(1, 0, 0)] * 9, laid=False), l(30, 9, [f(1, 0, 0)] * 9), l(0, 9, [f(1, 0, 0)] * 9, walk=1)]
    cells = [[*u(x, 0, 10), 0, 1, 11, 3] for x in np.arange(-4, 0, .2)] + [[*u(x, 0, 12), 3, 2, 0, 1] for x in np.arange(-3, 3, .2)] + [[.3 + .014 * i, .9, -1, 1, 5, 1] for i in range(6)] + [[None, .5, -1, 1, 5, 1], [1.3, .5, -1, 1, 5, 1]]
    ends = lambda n: [n, *u(-4, 0, lines[n]["ends"][0][2] / FT), *u(4, 0, lines[n]["ends"][0][2] / FT)]  # noqa: E731
    P = [dict(walk=0, photo="key-0003.jpg", laid=True, t=31., cam=cam, edge=cells, lines=[ends(0), ends(3)], bare=[[.5 + .014 * i, .2, 6] for i in range(5)] + [[.9, .3, 7]])]
    return dict(v=1, word="GO", walks=["1000000000001", "1000000000002", "1000000000003"], void=["1000000000003"], reasons=[""] * 15, lines=lines, photos=P), u


def off_by(pts, segs):
    """The worst of a drawn piece's ends and middle, in cells off the nearest of these strokes"""
    q = np.array([pts[0], np.mean(pts, 0), pts[-1]]) * CELL; D = []
    for s in segs:
        a, b = np.asarray(s) * CELL; d = b - a; t = np.clip((q - a) @ d / max(1e-9, d @ d), 0, 1); D.append(np.linalg.norm(q - a - t[:, None] * d, axis=1).max())
    return min(D, default=99.)


def selftest(folder=None, say=say):
    import copy
    import tempfile
    import time
    t0 = time.time(); d = folder or tempfile.mkdtemp(prefix="eave-look-"); os.makedirs(d, exist_ok=True); log = []; J, u = test_file()

    def go(J, name="undersides-t1.json"):
        json.dump(J, open(f"{d}/{name}", "w")); log.clear(); n = draw(f"{d}/{name}", d, log.append); f = f"{d}/1000000000001/edgelook-undersides.json"; return n, json.load(open(f)) if n else None
    n, D = go(J); assert n == 1 and len(log) == 3 and "VOID" in log[2] and "key-" not in "".join(log) and (D["tool"], D["run"], D["walk"]) == ("undersides", "t1", "1000000000001"), log; p, = D["photos"]; S = p["shapes"]; of = lambda k, *w: [s for s in S if s["kind"] == k and all(v in s["say"] for v in w)]; away = "no piece of it"; near = lambda s, a, b: np.abs((np.array(s["pts"]) - [a, b]) * CELL).max()  # noqa: E731
    a = [s for s in of("placed") if away not in s["say"]]; b = of("placed", away, "9 ft long"); assert len(a) == 1 and near(a[0], u(-4.5, 0, 10), u(0, 0, 10)) < 1.5 and len(b) == 1 and near(b[0], u(0, 0, 10), u(1.5, 0, 10)) < 1.5 and "11 in farther" in a[0]["say"] and 14 < a[0]["ft"] < 16, "the counted feet are not drawn where they are, or not as this photo has them"
    assert near(of("other", "goes on above", away)[0], u(1.5, 0, 10), u(4.5, 0, 10)) < .1 and len(of("placed", "another look", away)) == 1 and len(of("height", away)) == 1 and not of("alone") and of("other", "plant") and {s["photos"] for s in S if s["kind"] != "faint"} == {9}, "a foot told as another kind, or a line far off, behind, of another walk or not laid with this photo drawn on it"
    assert [len(of("faint", v)) for v in ("no distance there", "a plant stands before", "an edge of the building")] == [1, 1, 1] and "no edge told in 2 places" in p["why"] and p["t"] == 31, p["why"]
    # a photo kept lying on its side: the same line, turned as the picture is. A foot not counted is `the same edge again` by the count's own test and no other: 2 ft out it is, 3 ft out it is another
    A, B, c = np.array([-4., 0, 10]) * FT, np.array([3., 0, 9]) * FT, np.array(J["photos"][0]["cam"]); R = c[3:12].reshape(3, 3); s, t = (stroke(v, A, B)[0] for v in (c, [*c[:3], *np.c_[R[:, 1], -R[:, 0], R[:, 2]].ravel(), 443, 443, 320, 144, 640, 288])); assert np.abs(np.c_[s[:, 1], 1 - s[:, 0]] - t).max() < 1e-9, "a photo on its side has its lines the upright way"
    l_ = lambda y: dict(J["lines"][1], ends=[[-4 * FT, y * FT, 10 * FT], [FT, y * FT, 10 * FT]]); assert [set(feet_of(dict(J, lines=[J["lines"][0], l_(y)]))[1]["kind"]) for y in (2, 3)] == [{("placed", "again")}, {("alone", "aside")}], "which feet are the same edge again"  # noqa: E731
    # as kept before the cameras were in it: the line as this photo has its ends; an end behind the phone: as far as its own cells go; a photo not laid
    O = copy.deepcopy(J); [q.pop(k) for q in O["photos"] for k in ("cam", "t")]; [q.pop("at") for q in O["lines"]]; O["photos"].append(dict(O["photos"][0], photo="key-0004.jpg", lines=[[0, None, None, *u(4, 0, 10)]])); O["photos"].append(dict(O["photos"][0], photo="key-0009.jpg", laid=False, edge=[], bare=[], lines=[[4, *u(-4, 0, 6), *u(4, 0, 6)]])); _, D = go(O); S = {q["key"][4:8]: q["shapes"] for q in D["photos"]}; a, b = [s for s in S["0003"] if s["kind"] == "placed"]
    assert near(a, u(-4, 0, 10), u(0, 0, 10)) < 1.5 and near(b, u(0, 0, 10), u(4, 0, 10)) < 1.5 and away in b["say"] and "3 of its 9 ft" in a["say"] and a["ft"] is None and D["photos"][0]["t"] is None, "an older file"
    a, = [s for s in S["0004"] if s["kind"] == "placed"]; b, = S["0009"]; assert near(a, u(-4, 0, 10), u(-.2, 0, 10)) < 1.5 or near(dict(pts=a["pts"][::-1]), u(-4, 0, 10), u(-.2, 0, 10)) < 1.5; assert b["kind"] == "alone" and "could not be laid" in b["say"] and away in b["say"]
    # many photos: 40, every line's best look among them, and those with a bare top and with nothing too
    M = copy.deepcopy(J); one = M["photos"][0]; M["lines"] = [M["lines"][0]] * 50; M["photos"] = [dict(one, photo=f"key-{i:04d}.jpg", t=i, bare=[[.5, .2, 6]] if i < 90 else [], edge=[[.5, .5, i // 2, 1, 11, 3]] * (1 + i % 2) if i < 60 else [], lines=[[i // 2, .1, .5, .9, .5]] if i < 60 else []) for i in range(120)]; _, D = go(M); k = [int(q["key"][4:8]) for q in D["photos"]]; assert len(k) == 40 and all(i in k for i in range(1, 60, 2)) and any(60 <= i < 90 for i in k) and any(i >= 90 for i in k) and k == sorted(k), k
    assert go(dict(v=1, word="VOID", void=J["walks"], walks=J["walks"]))[0] == 0 and len(log) == 3
    # the edges carried on: one photo 14 ft before a line of 4 measured ft, 4 carried, 1 bridged, an edge by names and a deck's foot; a piece of another photo, one behind and one far off
    e = lambda k, x0, x1, z, y=0, **q: dict(dict(kind=k, walk=0, ends=[[x0 * FT, y * FT, z * FT], [x1 * FT, y * FT, z * FT]], n=[0., -1.], line_ft=9, known_ft=4, photos=7, walks=2, borne=True), **q); K = dict(v=1, tool="carry", word="A GO, B GO", walks=J["walks"], void=J["void"], edges=[e("depth", -4, 0, 10), e("carried", 0, 3, 10), e("between", 3, 4, 10), e("names", -4, 0, 12), e("deck", -4, 0, 7), e("carried", 0, 3, 12), e("carried", 0, 3, 12, y=40), e("carried", 0, 3, 12, n=[0., 1.])], stops=[dict(at=[4 * FT, 0, 10 * FT], n=[0., -1.], how="dark", piece=2)], corners=[], photos=[dict(walk=0, photo="key-0003.jpg", t=31., cam=J["photos"][0]["cam"], on=[0, 1, 3, 4])])  # noqa: E731
    json.dump(K, open(f"{d}/eave-carry-t1.json", "w")); log.clear(); assert draw(f"{d}/eave-carry-t1.json", d, log.append) == 1 and "VOID" in log[2] and "key-" not in "".join(log); D = json.load(open(f"{d}/1000000000001/edgelook-carry.json")); p, = D["photos"]; q = [(s["kind"], away in s["say"]) for s in p["shapes"]]; assert (D["tool"], D["run"]) == ("carry", "t1") and sorted(q) == sorted([("placed", False), ("alone", False), ("cable", True), ("height", False), ("faint", False), ("alone", True), ("other", False)]), q
    s, = [s for s in p["shapes"] if s["kind"] == "placed"]; t, = [s for s in p["shapes"] if s["kind"] == "other"]; assert near(s, u(-4, 0, 10), u(0, 0, 10)) < .1 and abs(t["pts"][0][0] - u(4, 0, 10)[0]) < .01 and "no photo can tell" in t["say"] and "4 ft of measured edge" in p["why"], p
    # and what 6.88 adds: one walk's edge in a stroke of its own with what bears it out, feet past a corner paler, the corner, no other stop; and a file that has no word is not drawn
    K = dict(K, tool="missed", word="1 CANDIDATE, 2 BETWEEN", edges=[e("depth", -4, 0, 10), e("carried", 0, 2, 10), e("between", 2, 3, 10), e("past", 3, 5, 10), e("one", -4, 0, 12, why=["dep4", "climb", "rim"], known_ft=0, walks=1), e("names", 1, 5, 13)], stops=[dict(at=[3 * FT, 0, 10 * FT], n=[0., -1.], how="corner", piece=2), dict(at=[-4 * FT, 0, 10 * FT], n=[0., -1.], how="dark", piece=0)], photos=[dict(K["photos"][0], on=[0, 1, 3, 4])]); json.dump(K, open(f"{d}/eave-missed-t1.json", "w")); log.clear(); assert draw(f"{d}/eave-missed-t1.json", d, log.append) == 1 and "one walk's 1" in log[0] and "past a corner 1" in log[0]; D = json.load(open(f"{d}/1000000000001/edgelook-missed.json")); p, = D["photos"]; q = {(s["kind"], away in s["say"]): s["say"] for s in p["shapes"]}
    assert (D["tool"], D["run"]) == ("missed", "t1") and set(q) == {("placed", False), ("alone", False), ("alone", True), ("faint", False), ("cable", False), ("height", True), ("other", False)} and "in 4 photos" in q["cable", False] and "against it: it lies at the rim" in q["cable", False] and "another edge meets" in q["other", False] and "4 ft by one walk alone" in p["why"], (q, p["why"]); json.dump(dict(K, word="NO WORD"), open(f"{d}/eave-missed-t9.json", "w")); assert draw(f"{d}/eave-missed-t9.json", f"{d}/none", log.append) == 0 and not os.path.exists(f"{d}/none")
    # a made-up walk through the finder's own steps and its own keeping: the edges drawn lie on the picture's
    import eave_edges as EE
    Y = EE.yard(5); G = EE.walked(Y, 105, n=60, tour=.4, pose=0.); flat = lambda q: np.zeros(len(q)); ask = EE.Asker(G); E, X, _, _ = EE.searched(G, flat, ask); F, L = EE.footing([(0, True, X)]); f = f"{d}/undersides-t2.json"; EE.keep(f, dict(v=1, word="GO", void=[], walks=["1000000000001"]), F, L, EE.once(F, F["roof"]), [(0, G, E, X, EE.why(G, E, flat)[1])]); J = json.load(open(f)); res = []  # noqa: E731
    for old in (False, True):
        if old:
            [q.pop(k) for q in J["photos"] for k in ("cam", "t")]; [q.pop("at") for q in J["lines"]]
        _, D = go(J, "undersides-t2.json"); off = []
        for q in D["photos"]:
            g = G[int(q["key"][4:8])]; C, R, l = g["C"], g["R"], EE.LENS; T = []  # noqa: E741
            for a, b, *_ in Y["E"]:              # (the picture's own edges, by the camera it was made with)
                x = (a + np.linspace(0, 1, 200)[:, None] * (b - a) - C) @ R; x = x[x[:, 2] > .1]; T += [np.c_[(l[0] * x[[0, -1], 0] / x[[0, -1], 2] + l[2]) / EE.PW, (l[1] * x[[0, -1], 1] / x[[0, -1], 2] + l[3]) / EE.PH]] if len(x) > 1 else []
            off += [off_by(s["pts"], T) for s in q["shapes"] if s["kind"] == "placed" and away not in s["say"]]
        assert len(off) >= 15 and np.percentile(off, 80) < 1 and all(len(q["shapes"]) for q in D["photos"] if "roof edge" in q["why"]), ("a true edge is not drawn on the picture's own", len(off), np.percentile(off, (50, 80, 100)).round(2)); res.append(f"{len(off)} pieces, {' / '.join(f'{v:.2f}' for v in np.percentile(off, (50, 80, 100)))}")
    say(f"eave_look: ok ({time.time() - t0:.0f} s); a made-up walk's roof edges drawn, cells off the picture's own (50 / 80 / 100%): {res[0]}; from a file kept without cameras {res[1]}")


def main(a, say=say):
    if a[:1] == ["--selftest"]:
        return selftest(*a[1:2], say=say)
    if len(a) != 3 or a[0] != "draw":
        raise SystemExit("eave_look.py draw <undersides-<run>.json | eave-carry-<run>.json | eave-missed-<run>.json> <folder>")
    n = draw(a[1], a[2], say); say(f"  Drawn: {n} walk{'s' * (n != 1)}.")


if __name__ == "__main__":
    main(sys.argv[1:])
