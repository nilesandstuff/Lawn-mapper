#!/usr/bin/env python3
"""ROOF EDGES THE OWNER IS ASKED ABOUT, DRAWN ON THE WALKS' OWN PHOTOS (core session, 2027-01-01; docs/TWIN-TUNING.md 6.120, written before any was shown): the bench's part of the page /ask.html?ask=eaves.

    python -I scan/tools/eyes_eaves.py find <out.json> --kept <eave-pooled-<run>.json> --lines <eave-carry-<of>.json> [--also <another run's lines>..] --live <roof-edges.json of the map today> --made <made map's folder> --graph <the laying that run read> --walk <raw> <photos> <grids> [--walk ..]
    python -I scan/tools/eyes_eaves.py ask <eaves.json> --lot <first|second> --run <run> [--most 8] [--there <eaves.json of this lot>] [--answers <eaves-said.json>] [--other <eaves.json of the other>] [--elsewhere <its eaves-said.json>] <found.json>..
    python -I scan/tools/eyes_eaves.py --selftest

`find`: the feet of roof edge that eave_pooled.py told where nothing else has an edge (docs/TWIN-TUNING.md 6.89), from its kept file, joined into stretches, and for each the walks' photos that show it best. `ask`: the longest of several runs' first, no place twice, eight at most on both lots together.
  A STRETCH BY A LINE THE MAP SHOWS TODAY, or by one that another of the runs asked of has (18 in out, 12 high), is no question, and is counted: a yes to it would count for an edge that is not new.
  THE DASHES beside the line say what counts as on it: 8 in (OWN, what this kind of edge was found off other edges), with eave_missed.py's sum for a fitted line (6.88 (4); a quarter of an inch here at most, so the answers do not try that sum) and how far its feet lie off their own line, up and down, and in and out as that shows from the photos used.
  NEAR THE LINE SOMETHING HAS TO BE SEEN: a photo whose distances or names say that a plant, a fence or a thing stands there, or that tell nothing, is not used. One that has sky there is: that is how a false edge looks.
  EACH RUN HAS A LAYING OF ITS OWN, and its feet are drawn on photos placed by that one; so `find` is asked run by run.
  THE WALK KEPT UNREAD is refused here by its number: what an older run told from it may be asked about, on the other walks' photos alone. ONE BATCH FOR BOTH LOTS: with an answer on either, no lot that has been asked is asked anew; a lot with nothing to ask says so in its file, for the judge waits for both.
NO PICTURE IS OPENED HERE. Nothing of the lidar makes, moves or drops a place: its ground sets the heights on one zero, as in the run itself. The log: counts, feet, inches. The files are private: they say where on which photo.
"""
import json
import math
import os
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eyes_ask as EA  # noqa: E402

FT, IN = .3048, .0254
KEPT = "1798409126535"                       # the one walk kept unread (docs/TWIN-TUNING.md 6.118 (8))
MOST, LEAST = 8, 3                           # questions on both lots together; ft of a stretch worth one
ALONG, OUT, HIGH = 2.5, 2., .75              # ft two feet of one stretch may lie apart
SAME = 3., 3., 3.                            # ft, along, out and high: two runs' stretches this near are one place
LIVE = 1.5, 1.                               # ft, out and high: a line that is known already runs here (6.89 row 2's own)
SEEN = .5                                    # share of what lies on and just under the line that a photo must show
OWN = 8.                                     # in: this kind of edge off others, 5 and 11 in at 50 and 80 in 100 (6.89 (12) row 6), which is a scatter of 8
NEAR = dict(ft=(5, 30), flat=.34, inside=.7, wide=.07)      # a photo: ft off; how square on (0 along the wall, 1 straight at it); share of the stretch in the picture; how much of its width it takes
BACK = dict(ft=(18, 48), flat=.25, inside=.9, wide=.04)
NOT = ("nobody stood before it, near enough", "too flat a look, or too small in it", "partly out of every picture", "something stands before it", "the phone was turning too fast", "its distances and names say a plant or a thing is there, or nothing")
say = EA.say


# ---------------------------------------------------------------- the stretches

def near_line(P, T, N, E):
    """Which of these places have a line by them that is known already. E: its pieces (ends, out)"""
    hit = np.zeros(len(P), bool)
    for a, b, n in E:
        L = np.linalg.norm(b - a); d = (b - a) / max(L, 1e-9); q = P - a; u = np.clip(q @ d, -.5 * FT, L + .5 * FT); v = a + u[:, None] * d - P
        hit |= (np.abs((v[:, :2] * T).sum(1)) < .75 * FT) & (np.abs((v[:, :2] * N).sum(1)) < LIVE[0] * FT) & (np.abs(v[:, 2]) < LIVE[1] * FT) & (N @ n > .5)
    return hit


def bench_lines(C):
    """A kept run's lines that the photos bear out, as pieces (ends, out)"""
    return [(np.array(e["ends"][0], float), np.array(e["ends"][1], float), np.array(e["n"], float)) for e in C["edges"] if e["borne"] and e["kind"] in ("depth", "carried", "between")]


def live_lines(D):
    """All the map's lines of today (eave_carry.py map_file), the faint ones too: what is drawn there is not new"""
    return [(np.array(x["a"], float), np.array(x["b"], float), np.array(x["out"], float)) for x in D["lines"]]


def stretches(J, E, now=()):
    """A kept run and the lines known: E the bench's, now the map's of today -> its new stretches, the longest first, each with its line and how far off it may be; ft by a line of the map's; ft by one of the bench's alone; ft in pieces too short to ask"""
    import eave_missed as MS
    F = [f for f in J["feet"] if f["told"] and not f["edge"] and f.get("place")]
    if not F:
        return [], 0, 0, 0
    P, N = np.array([f["place"] for f in F], float), np.array([f["n"] for f in F], float); T = np.c_[N[:, 1], -N[:, 0]]; on, by = near_line(P, T, N, now), near_line(P, T, N, E); left, out, live, bench, short = set(range(len(P))), [], 0, 0, 0
    while left:
        todo = [min(left)]; left.discard(todo[0]); k = []
        while todo:
            i = todo.pop(); k.append(i); d = (P - P[i]) / FT; j = set(np.flatnonzero((np.abs(d[:, :2] @ T[i]) <= ALONG) & (np.abs(d[:, :2] @ N[i]) <= OUT) & (np.abs(d[:, 2]) <= HIGH) & (N @ N[i] > .94)).tolist()) & left; left -= j; todo += sorted(j)
        k = np.array(k); n = N[k].mean(0); n /= np.linalg.norm(n); t = np.array([n[1], -n[0]]); m = P[k].mean(0); u = (P[k, :2] - m[:2]) @ t / FT; o = np.argsort(u); k, u = k[o], u[o]; ft = len(set(np.round(u - u[0]).astype(int).tolist()))      # (two held walls before one another are told one edge twice)
        if ft < LEAST:
            short += ft; continue
        if (on | by)[k].mean() >= .5:
            live += ft * (on[k].mean() >= .5); bench += ft * (on[k].mean() < .5); continue
        # its line: along the wall, at the middle of how far out its feet lie, and rising as they rise; then how far off it may be in height, and how far its feet lie in and out of it (which shows as more or less by where one stands: dashes)
        g, z0 = np.polyfit(u, P[k, 2] - m[2], 1) if np.ptp(u) >= 2 else (0., 0.); off = float(np.median((P[k, :2] - m[:2]) @ n)); ends = np.array([u[0] - .5, u[-1] + .5]); L = [np.r_[m[:2] + t * v * FT + n * off, m[2] + z0 + g * v] for v in ends]; rough = float(np.sqrt(np.mean((P[k, 2] - m[2] - z0 - g * u) ** 2))) / IN; f = np.round(u - u[0]); d = float(max(np.sqrt(MS.doubt(f, f.tolist()) ** 2 - MS.FLOOR ** 2 + OWN ** 2 + rough ** 2)))
        out.append(dict(a=L[0].tolist(), b=L[1].tolist(), n=n.tolist(), ft=ft, high=d, apart=float(np.sqrt(np.mean(((P[k, :2] - m[:2]) @ n - off) ** 2))) / IN, doubt=d))
    return sorted(out, key=lambda s: -s["ft"]), live, bench, short


# ---------------------------------------------------------------- which photos

def cells(p, Y, f):
    """What one photo's own depth (f) or names (l) has at these places -> its value (0: none, or outside it), and how far off each place is"""
    d = Y - p["C"]; rr = np.linalg.norm(d, axis=1); i = np.round(((np.arctan2(d[:, 0], d[:, 1]) - p["az"][0] + math.pi) % (2 * math.pi) - math.pi) / (p["az"][1] - p["az"][0])).astype(int); j = np.round((np.arcsin(d[:, 2] / rr) - p["els"][0]) / (p["els"][1] - p["els"][0])).astype(int); ok = (i >= 0) & (j >= 0) & (i < len(p["az"])) & (j < len(p["els"])); return np.where(ok, p[f][np.clip(i, 0, len(p["az"]) - 1), np.clip(j, 0, len(p["els"]) - 1)], 0), rr


def look(p, s, back=False):
    """One photo's look at a stretch -> (how good, ft off), or the place in NOT of why it is no good"""
    B = BACK if back else NEAR; a, b, n = np.array(s["a"]), np.array(s["b"]), np.array(s["n"]); m = (a + b) / 2; d = p["C"] - m; r = np.linalg.norm(d) / FT; q = d[:2] @ n
    if not B["ft"][0] <= r <= B["ft"][1] or q < 2 * FT:
        return 0
    flat = q / max(1e-6, np.hypot(*d[:2])); X = a + np.linspace(0, 1, 2 * s["ft"] + 1)[:, None] * (b - a); u, z = EA.on_photo(p, X)
    if z.min() < .3:
        return 2
    inn = ((u > .02) & (u < .98)).all(1); w = np.clip(u[:, 0], 0, 1)
    if inn.mean() < B["inside"]:
        return 2
    if flat < B["flat"] or np.ptp(w) < B["wide"]:
        return 1
    if p["turn"] > EA.TURN or p["thin"] < EA.THIN:
        return 4
    # what this photo's own depth and names have there: on the line, and on the wall just under it
    Y = np.concatenate([X - [0, 0, h * FT] for h in (.3, 1., 1.8)]); f, rr = cells(p, Y, "f"); told = f > 0; before = (told & (f < rr - np.maximum(1.5 * FT, .12 * rr))).sum()
    if before > .35 * max(3, told.sum()):
        return 3
    l = cells(p, Y, "l")[0]
    if (np.where(told, f >= rr - np.maximum(1.5 * FT, .12 * rr), np.isin(l, (1, 4, 5, 6)))).mean() < SEEN:      # (its distance goes by the line to what is behind it, or its name is a building, sky, ground or a deck. Sky stays in: to leave such photos out would leave out the places where the tool is wrong)
        return 5
    l = l[(l > 0) & (l < 8)]; house = (l == 1).mean() if len(l) else .5      # noqa: E741
    return float(inn.mean() * (1 if back else min(1, np.ptp(w) / .3) * min(1, flat / .7) * min(1, 16 / r)) * (1 - p["turn"] / 60) * min(1, p["thin"]) * (.4 + .6 * house)), r


def drawn(p, s, r, far=False):
    """What the page is told of one photo: the line and, round it, how far off it may be (doubts: at its two ends, 6.121), 0-1 of the photo"""
    a, b = np.array(s["a"]), np.array(s["b"]); e, o = ([0, 0, v * IN] for v in s.get("doubts") or (s["doubt"],) * 2); f = lambda *q: EA.on_photo(p, np.array(q))[0].round(4).tolist()  # noqa: E731
    return {"walk": p["walk"], "key": p["name"], "cam": [round(float(v), 6) for v in (*p["C"], *p["R"].ravel(), *p["lens"], p["w"], p["h"])], "line": f(a, b), "band": f(a + e, b + o, b - o, a - e), "ft": round(float(r), 1), "far": bool(far)}


def dashes(s, G):
    """How far off the line the dashes lie on these photos, in: its height's doubt, and how far its feet lie in and out as that shows from the steepest of them"""
    m, n = (np.array(s["a"]) + s["b"]) / 2, np.array(s["n"]); return float(math.hypot(s["high"], s["apart"] * max(abs(p["C"][2] - m[2]) / max(2 * FT, (p["C"] - m)[:2] @ n) for p in G)))


def photos_of(G, s):
    """The three photos to show a stretch on: the best; the best from another side or of another walk; one from farther back -> [what the page is told], or why there is none. How far off its dashes lie is set by them"""
    L = [(p, look(p, s)) for p in G]; good = [(p, *v) for p, v in L if isinstance(v, tuple)]
    if not good:
        c = {v for _, v in L}; return [], NOT[next((v for v in (3, 5, 4, 1, 2) if v in c), 0)]      # (what the photos that came nearest to showing it want)
    m = (np.array(s["a"]) + s["b"]) / 2; way = lambda p: math.atan2(*(p["C"] - m)[:2]); one = max(good, key=lambda q: q[1]); aside = [q for q in good if q[0] is not one[0] and q[1] > .25 * one[1] and (abs((way(q[0]) - way(one[0]) + math.pi) % (2 * math.pi) - math.pi) > math.radians(25) or np.linalg.norm(q[0]["C"] - one[0]["C"]) > 6 * FT)]; out = [(one[0], s, one[2])]  # noqa: E731
    if aside:
        q = max(aside, key=lambda q: q[1] * (1.2 if q[0]["walk"] != one[0]["walk"] else 1)); out.append((q[0], s, q[2]))
    far = [(p, *v) for p in G if not any(p is o[0] for o in out) and isinstance(v := look(p, s, True), tuple) and v[1] > 1.4 * one[2]]
    if far:
        q = max(far, key=lambda q: q[1]); out.append((q[0], s, q[2], True))
    s["doubt"] = dashes(s, [o[0] for o in out])
    if s.get("both"):                             # (6.121: how far off it may be in height, and in and out, at each of its ends)
        s["doubts"] = [dashes(dict(s, high=h, apart=q), [o[0] for o in out]) for h, q in s["both"]]
    return [drawn(*o) for o in out], ""


def lidar_ground(made):
    """The ground that run set the walks' heights by (edges.py held): a zero and nothing else"""
    import base64
    J = json.load(open(os.path.join(made, "lidar-built.json"))); w, h, cm = J["w"], J["h"], J["cellM"]; g = np.frombuffer(zlib.decompress(base64.b64decode(J["ground"])), "<i2").reshape(h, w).astype(float); g[g == -32768] = np.nan; g = g / 100 + J["groundBaseM"]

    def at(e, n):
        c, r = np.floor(e / cm).astype(int) - J["i0"], np.floor(n / cm).astype(int) - J["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    return at


def laid_photos(walks, up):
    """The laid photos of these walks [(raw, photos, grids)], each walk at the height the lidar's ground gives it -> them, and {walk: (its folder, how much it was raised)}. The walk kept unread is refused"""
    import eave_edges as EE
    import sky_open as SO
    G, at = [], {}
    for raw, photos, grids in walks:
        w = os.path.basename(os.path.normpath(raw)).replace("raw-", "")
        if w == KEPT:
            raise SystemExit("that walk is kept unread: REFUSED")
        o = SO.ground_offset(raw, up)
        if o is not None:
            g = [p for p in EE.read(raw, photos, grids, o[0], True)[0] if p["laid"]]; at[w] = raw, o[0]; G += EA.ready(g, w, [os.path.getsize(p["path"]) for p in g])
    return G, at


def find(out, kept, lines, made, graph, walks, live, also=(), say=say):
    J, C, D, A = json.load(open(kept)), json.load(open(lines)), json.load(open(live)), [json.load(open(x)) for x in also]; name = os.path.basename(kept).replace("eave-pooled-", "").replace(".json", "")
    if J.get("tool") != "pooled" or "feet" not in J or C.get("edges") is None or os.path.basename(lines) != f"eave-carry-{J['of']}.json":
        raise SystemExit(f"{name}: not a kept run of pooled=yes with its feet, or not the lines it stands on")
    if not isinstance(D.get("lines"), list) or any(x.get("edges") is None for x in A):
        raise SystemExit("the map's roof edges of today, or another run's lines, could not be read: a place may be asked that is no news")
    S, live, bench, short = stretches(J, [e for x in (C, *A) for e in bench_lines(x)], live_lines(D)); G, _ = laid_photos(walks, lidar_ground(made)); used = len({p["walk"] for p in G})
    why = {}
    for s in S:
        s["run"], s["graph"], s["lot"] = name, graph, J["lot"]; s["shown"], no = photos_of(G, s)
        if not s["shown"]:
            why[no] = why.get(no, 0) + 1
    say(f"  {name}, on the laying {graph}: {sum(f['new'] for f in J['feet'])} ft of new roof edge in its kept file; {len(S)} stretches of {LEAST} ft and more ({', '.join(str(s['ft']) for s in S) or 'none'} ft), {live} ft by a line the map shows today (it has {len(D['lines'])}), {bench} ft by one that another run has, {short} ft in shorter pieces. {len(G):,} photos laid, of {used} walks; not seen well enough: " + (", ".join(f"{n} {k}" for k, n in why.items()) or "none") + ".")
    json.dump(dict(v=1, run=name, stretches=S), open(out, "w")); return S


# ---------------------------------------------------------------- the questions

def one_place(s, q):
    """Whether two lines facing alike are one place: they overlap, or nearly, and lie within SAME of one another. s, q: a, b, n"""
    A, B, n = (np.array(s[k], float) for k in "abn"); C, D, o = (np.array(q[k], float) for k in "abn"); t = np.array([n[1], -n[0]]); m = (A + B) / 2; u = sorted(float((v - m)[:2] @ t) / FT for v in (C, D)); half = np.linalg.norm((B - A)[:2]) / FT / 2; d = (C + D) / 2 - m
    return bool(u[0] < half + SAME[0] and u[1] > -half - SAME[0] and abs(d[:2] @ n) < SAME[1] * FT and abs(d[2]) < SAME[2] * FT and n @ o > .5)


def standing(J, of="line"):
    """The answers that stand: none taken back, and only the last word on each place asked. of: what such an answer has (a floor's: sq)"""
    A = (J or {}).get("answers", []); gone = {x["undo"] for x in A if x.get("undo")}; last = {}
    for x in A:
        if not x.get("undo") and x["id"] not in gone and x.get(of):
            last.pop(x["ask"], None); last[x["ask"]] = x
    return list(last.values())


def one_batch(answers, elsewhere, there, rule):
    """ONE BATCH FOR BOTH LOTS: with an answer on either, no lot that has been asked is asked anew"""
    if standing(answers):
        raise SystemExit(f"the owner has answered some of the batch that is there: it is judged as it is (docs/TWIN-TUNING.md {rule}), and no other is made in its place")
    if standing(elsewhere) and there is not None:
        raise SystemExit("the owner has answered some of the other lot's: the batch is one for both lots, this lot has its part of it already, and that is not made again")


def ask(found, lot, run, most=MOST, answers=None, other=None, elsewhere=None, there=None, say=say):
    """found: what `find` left, by run; answers, there: what the owner said on this lot, and the questions it has; elsewhere, other: the same of the other lot -> the questions, the longest first"""
    S = [s for f in found for s in f["stretches"]]; L = {s["lot"] for s in S}; asks, same, hid, over = [], 0, 0, 0
    one_batch(answers, elsewhere, there, "6.120 (3)")
    other = len((other or {}).get("asks", []))
    if any((v == "first") != (lot == "first") for v in L):
        raise SystemExit("a run of the other lot is among them: nothing asked, or the owner would be shown one lot under the other's name")
    top = max(0, min(most, MOST - other)); S.sort(key=lambda s: (-s["ft"], s["doubt"]))
    for s in S:
        if not s["shown"]:
            hid += 1
        elif any(one_place(s, a["line"]) for a in asks):
            same += 1
        elif len(asks) >= top:
            over += 1
        else:
            asks.append({"id": f"{run}-{len(asks) + 1}-{zlib.crc32(json.dumps([s['a'], s['b']]).encode()):08x}", "kind": "eave",      # (its place is in the id: a batch made twice under one name must not take an older line's answer for a new one's)
                         # (nothing is told after an answer: that the tool was sure of this one would lean on the next)
                         "line": {k: [round(v, 3) for v in s[k]] for k in "abn"}, "ft": s["ft"], "doubt": int(round(s["doubt"])), "of": s["run"], "graph": s["graph"], "after": "", "photos": s["shown"]})
    say(f"ROOF EDGES TO ASK THE OWNER ABOUT, lot {lot}: {len(asks)} places" + (f", {sum(a['ft'] for a in asks)} ft ({', '.join(str(a['ft']) + ' by ' + a['of'] for a in asks)}); how far off they may be {', '.join(str(a['doubt']) for a in asks)} in; the best photo of each from {', '.join(format(a['photos'][0]['ft'], '.0f') for a in asks)} ft; {sum(len(a['photos']) > 1 for a in asks)} have more than one" if asks else "") + f". Not asked: {hid} that no photo shows well enough, {same} that another run told too, {over} over the number ({MOST} on both lots together, {other} asked on the other)."); return asks


# ---------------------------------------------------------------- the self-test: a made-up house, its edges told as a kept run has them

def made_up(E, g, high=0., every=1., top=200.):
    """A kept file's feet along true edges [(a, b, out)], some inches off, as eave_pooled.py keeps them"""
    F = []
    for a, b, n in E:
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a) / FT; d = (b - a) / L
        for u in np.arange(.5, L, every):
            p = a + d * u; F.append(dict(told=True, edge=False, new=True, n=list(map(float, n)), place=[*(p[:2] + np.array(n) * g.normal(0, 1.5 * IN)).tolist(), float(p[2] + top + (high + g.normal(0, 1.)) * IN)], h=float(p[2] / FT), out=1.2, photos=8))
    return F


def selftest(say=say):
    import tempfile

    import eave_edges as EE
    t0 = time.time(); g = np.random.default_rng(4); quiet = lambda s: None; Y = EE.yard(5); G = EE.walked(Y, 105); EA.ready(G, "1000000000001", np.full(len(G), 1e5)); H = EE.walked(Y, 205, n=120, tour=1.); EA.ready(H, "1000000000002", np.full(len(H), 1e5)); [p.update(turn=10.) for p in G + H]; eave = [e for e in Y["E"] if e[2] == "eave"]  # noqa: E731
    part = lambda e, u, v: (e[0] + (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]) * u * FT, e[0] + (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]) * v * FT, e[3])  # noqa: E731
    J = dict(tool="pooled", of="e1", lot="lot", feet=made_up([part(eave[0], 4, 9), part(eave[1], 20, 24), part(eave[0], 20, 22), part(eave[0], 28, 32)], g, top=0.)); q = part(eave[0], 27, 33); C = dict(edges=[dict(kind="depth", borne=True, ends=[q[0].tolist(), q[1].tolist()], n=q[2].tolist())]); D = live_lines(dict(lines=[dict(a=q[1].tolist(), b=q[0].tolist(), out=q[2].tolist(), laid=False, borne=False)]))
    S, *n = stretches(J, bench_lines(C)); assert [s["ft"] for s in S] == [5, 4] and n == [0, 4, 2], ([s["ft"] for s in S], n); assert all(OWN <= s["doubt"] < OWN + 3 for s in S), [s["doubt"] for s in S]; assert stretches(J, bench_lines(C), D)[1:] == (4, 0, 2) and stretches(J, [], D)[1:] == (4, 0, 2), "a line the map shows, grey ones too, told apart from the bench's"; assert len(stretches(J, bench_lines(dict(edges=[dict(C["edges"][0], borne=False)])))[0]) == 3, "a line nobody bears is no line"
    far = []
    for s in S:                                 # the line on the photo against the true edge there, in inches at its distance; every photo from before its wall
        s["shown"], no = photos_of(G + H, s); assert len(s["shown"]) >= 2 and s["shown"][-1]["far"] and not no, (len(s["shown"]), no); true = min(eave, key=lambda e: np.linalg.norm(np.cross(e[1] - e[0], np.array(s["a"]) - e[0])) / np.linalg.norm(e[1] - e[0]))
        for v in s["shown"]:
            p = next(p for p in G + H if p["walk"] == v["walk"] and p["name"] == v["key"]); u = np.array(v["line"]); d = (true[1] - true[0]) / np.linalg.norm(true[1] - true[0]); w = EA.on_photo(p, np.array([true[0] + d * ((np.array(s[k]) - true[0]) @ d) for k in "ab"]))[0]; far += (np.abs(u - w)[:, 1] * p["h"] / p["lens"][1] * v["ft"] * 12).tolist(); b = np.array(v["band"]); assert (p["C"][:2] - s["a"][:2]) @ np.array(s["n"]) > 0 and b[0, 1] < u[0, 1] < b[3, 1], "the dashes lie on both sides of the line"
    assert np.median(far) < 4 and max(far) < 9, np.round(far, 1)
    # feet in two rows, 1.8 ft apart out: one line between them, and dashes that take both in as the photos show them
    two = [dict(f, place=[v + (i % 2) * 1.8 * FT * w for v, w in zip(f["place"], [*f["n"], 0])]) for i, f in enumerate(made_up([part(eave[0], 4, 12)], np.random.default_rng(1), top=0.))]; w = stretches(dict(J, feet=two), [])[0][0]; was = w["doubt"]; assert photos_of(G + H, w)[0] and 10 < w["apart"] < 12 and w["doubt"] > was + .5, (w["apart"], was, w["doubt"])
    # no depth there, and every name a plant, a fence or nothing: not seen. All sky: shown, for so looks an edge that is not there; all building: shown
    for v, no in ((2, NOT[5]), (3, NOT[5]), (0, NOT[5]), (4, ""), (1, "")):
        r, why = photos_of([dict(p, f=np.zeros_like(p["f"]), l=np.full_like(p["l"], v)) for p in G], dict(S[0])); assert why == no and bool(r) == (not no), (v, why)
    # a hedge as high as the house before it: nothing to show it on, and it says why; the phone turning: none of those
    wall = [dict(p, f=np.where(p["f"] > 0, np.minimum(p["f"], 3 * FT), p["f"])) for p in G]; r, no = photos_of(wall, S[0]); assert not r and no == NOT[3], no; r, no = photos_of([dict(p, turn=80.) for p in G], S[0]); assert not r and no == NOT[4], no; assert photos_of([p for p in G if (p["C"][:2] - S[0]["a"][:2]) @ np.array(S[0]["n"]) < 0], S[0])[1] == NOT[0]
    # two runs that found one place ask it once; eight on both lots together; no second batch over one that has answers, unless all were taken back; one lot under the other's name is refused
    [s.update(run="r1", graph="g1", lot="lot") for s in S]; two = [dict(s, run="r2", graph="g2", ft=s["ft"] - 1, a=(np.array(s["a"]) + .3).tolist(), b=(np.array(s["b"]) + .3).tolist()) for s in S]; f = [dict(stretches=S), dict(stretches=two)]; A = ask(f, "second", "q1", say=quiet); assert [a["ft"] for a in A] == [5, 4] and {a["of"] for a in A} == {"r1"} and all(a["kind"] == "eave" for a in A)
    many = [dict(stretches=[dict(S[0], a=[v[0], v[1] + 40 * i, v[2]], b=[w[0], w[1] + 40 * i, w[2]]) for i in range(12) for v, w in [(S[0]["a"], S[0]["b"])]])]; assert len(ask(many, "second", "q1", 99, say=quiet)) == 8 and len(ask(many, "second", "q1", 99, other=dict(asks=[0] * 5), say=quiet)) == 3 and len(ask(many, "second", "q1", 2, say=quiet)) == 2
    w = lambda *m: {"answers": [{"id": "x", "ask": A[0]["id"], "say": "none", "line": A[0]["line"]}, *m]}; assert len(ask(f, "second", "q2", answers=w({"id": "y", "undo": "x"}), say=quiet)) == 2; assert len({a["id"] for a in A}) == 2 and not any(a["after"] for a in A); assert len(ask(f, "second", "q2", elsewhere=w(), say=quiet)) == 2, "a lot not asked yet is asked, whatever was said on the other"  # noqa: E731
    for bad, why in (((f, "first"), "other lot"), (([dict(stretches=[dict(S[0], lot="first")])], "second"), "other lot"), ((f, "second", "q2", MOST, w()), "has answered"), ((f, "second", "q2", MOST, None, None, w(), dict(asks=[])), "one for both lots")):
        try:
            ask(*(*bad, "q1")[:max(3, len(bad))], say=quiet); raise AssertionError(f"not refused: {why}")
        except SystemExit as e:
            assert why in str(e)
    with tempfile.TemporaryDirectory(prefix="eaves-") as d:
        on_files(d, say)
    say(f"eyes_eaves: ok ({time.time() - t0:.0f} s); the line off the true edge as each photo has it, in: {np.median(far):.1f} / {max(far):.1f} (the middle / the most of {len(far)})")


def stored(d):
    """Two made-up walks round a house in files as the store leaves them (eave_edges.py's own folder: each with a turn, a shift, a size and a height of its own) -> the made map's folder, [[raw, photos, grids]]"""
    import eave_edges as EE
    kept, was = [], EE.main

    class Found(Exception):
        pass

    def catch(a, _):
        kept.append(a); raise Found
    EE.main = catch
    try:
        EE.on_files(d, lambda s: None)
    except Found:
        pass
    finally:
        EE.main = was
    a = kept[0]; return a[2], [a[i + 1:i + 4] for i, v in enumerate(a) if v == "--walk"]


def on_files(d, say=say):
    """`find` and `ask` on files as the store leaves them -> the questions and the walk's photos. The walk kept unread and a run with other lines are refused"""
    import re

    import eave_edges as EE
    quiet = lambda s: None; made, W = stored(d); Y = EE.yard(5)  # noqa: E731
    e = [e for e in Y["E"] if e[2] == "eave"][0]; u = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]); J = dict(tool="pooled", of="e1", lot="lot", feet=made_up([(e[0] + u * 6 * FT, e[0] + u * 11 * FT, e[3])], np.random.default_rng(3)))
    json.dump(J, open(f"{d}/eave-pooled-p1.json", "w")); json.dump(dict(edges=[]), open(f"{d}/eave-carry-e1.json", "w")); json.dump(dict(edges=[]), open(f"{d}/eave-carry-e2.json", "w")); json.dump(dict(lines=[]), open(f"{d}/roof-edges.json", "w")); L = [e[0] + u * 5 * FT, e[0] + u * 12 * FT]; L = [v.tolist() for v in (L[0] + [0, 0, 200], L[1] + [0, 0, 200])]; json.dump(dict(edges=[dict(kind="depth", borne=True, ends=L, n=e[3].tolist())]), open(f"{d}/eave-carry-e3.json", "w")); json.dump(dict(lines=[dict(a=L[0], b=L[1], out=e[3].tolist())]), open(f"{d}/today.json", "w")); log = []
    main(["find", f"{d}/f.json", "--kept", f"{d}/eave-pooled-p1.json", "--lines", f"{d}/eave-carry-e1.json", "--live", f"{d}/roof-edges.json", "--made", made, "--graph", "g1", *[x for w in W for x in ("--walk", *w)]], log.append); main(["ask", f"{d}/eaves.json", "--lot", "second", "--run", "q1", f"{d}/f.json"], log.append); Q = json.load(open(f"{d}/eaves.json")); assert len(Q["asks"]) == 1 and Q["asks"][0]["photos"] and all(os.path.exists(f"{d}/raw-{p['walk']}/{p['key']}") for p in Q["asks"][0]["photos"]), log
    # the line lies on the eave where the photo truly was
    off = []
    for p in Q["asks"][0]["photos"]:
        c = np.array(p["cam"]); q = (np.array([e[0] + u * v * FT + [0, 0, 200] for v in (6, 11)]) - c[:3]) @ c[3:12].reshape(3, 3); w = (q[:, :2] / q[:, 2:] * c[12:14] + c[14:16]) / c[16:18]; l = np.array(p["line"]); off.append(float(min(np.abs(w - l).max(), np.abs(w[::-1] - l).max())) * p["cam"][17] / c[13] * p["ft"] * 12)
    assert max(off) < 12, np.round(off, 1); assert not re.search(r"key-|raw-|\d\.\d{4}|/tmp", "\n".join(log)) and all(len(v) < 890 for v in log), log; [say("    " + v) for v in log]
    # an edge the map shows today, or that another run has: nothing to ask, and the file says so for the judge
    for more, say_ in ((["--live", f"{d}/today.json"], "5 ft by a line the map shows today (it has 1), 0 ft"), (["--live", f"{d}/roof-edges.json", "--also", f"{d}/eave-carry-e3.json"], "5 ft by one that another run has")):
        got = []; main(["find", f"{d}/f2.json", "--kept", f"{d}/eave-pooled-p1.json", "--lines", f"{d}/eave-carry-e1.json", "--made", made, "--graph", "g1", "--walk", *W[0], *more], got.append); assert say_ in got[0], got; main(["ask", f"{d}/none.json", "--lot", "second", "--run", "q1", f"{d}/f2.json"], got.append); assert json.load(open(f"{d}/none.json"))["asks"] == [] and "Nothing to ask" in got[-1]
    for bad in (["--lines", f"{d}/eave-carry-e2.json", "--walk", *W[0]], ["--lines", f"{d}/eave-carry-e1.json", "--walk", f"{d}/raw-{KEPT}", *W[0][1:]]):
        try:
            main(["find", f"{d}/no.json", "--kept", f"{d}/eave-pooled-p1.json", "--live", f"{d}/roof-edges.json", "--made", made, "--graph", "g1", *bad], quiet); raise AssertionError("not refused")
        except SystemExit:
            assert not os.path.exists(f"{d}/no.json")
    return Q


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        return selftest(say)
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="do", required=True); f, q = s.add_parser("find"), s.add_parser("ask"); f.add_argument("out"); q.add_argument("out"); f.add_argument("--walk", nargs=3, action="append", required=True); q.add_argument("found", nargs="+"); q.add_argument("--lot", choices=("first", "second"), required=True); q.add_argument("--run", required=True); q.add_argument("--most", type=int, default=MOST); f.add_argument("--also", action="append", default=[]); [q.add_argument(f"--{k}") for k in ("there", "answers", "other", "elsewhere")]
    for k in ("kept", "lines", "live", "made", "graph"):
        f.add_argument(f"--{k}", required=True)
    v = p.parse_args(a)
    if v.do == "find":
        return find(v.out, v.kept, v.lines, v.made, v.graph, v.walk, v.live, v.also, say)
    J = lambda x: json.load(open(x)) if x and os.path.exists(x) else None; A = ask([json.load(open(x)) for x in v.found], v.lot, v.run, v.most, J(v.answers), J(v.other), J(v.elsewhere), J(v.there), say)  # noqa: E731
    if not A:
        say("Nothing to ask on this lot: its file says so, and the judge then waits for the other lot's alone.")
    json.dump({"v": 1, "lot": v.lot, "run": v.run, "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "asks": A}, open(v.out, "w")); return A


if __name__ == "__main__":
    main(sys.argv[1:])
