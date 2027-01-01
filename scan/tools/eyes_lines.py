#!/usr/bin/env python3
"""THE ROOF EDGE LINES THE LIVE MAP SHOWS, ASKED OF THE OWNER ON THE WALKS' OWN PHOTOS (core session, 2027-01-01; docs/TWIN-TUNING.md 6.121, written before one was shown): the bench's part of the page /ask.html?ask=lines.

    python -I scan/tools/eyes_lines.py ask <lines.json> --lot <first|second> --run <run> --live <roof-edges.json of the map today> --made <a made map's folder> --walk <raw, with its onref.json as the map has it today> <photos> <grids> [--walk ..] [--there <lines.json of this lot>] [--answers <lines-said.json>] [--elsewhere <the other lot's lines-said.json>]
    python -I scan/tools/eyes_lines.py left <a lot's folder: questions.json, answers.json, eaves.json, eaves-said.json>..      ends red while a question asked earlier has no answer
    python -I scan/tools/eyes_lines.py --selftest

WHICH PLACES is drawn by lot, a foot as likely as any other of its kind: 1 stretch the phone measured, 2 it carried on, a lot; 3 to 5 ft each. Not by how well they look. What no photo shows well enough is passed over and its feet are counted.
ONE A LOT IS PUT WRONG ON PURPOSE: 3 ft down the wall under a measured line, where the photos' own distances go to the wall over and under it. `cls` in the file says which; the page says that there are some, and never which.
THE DASHES are the line's own inches: of a carried stretch by eave_missed.py's sum (6.88 (4)) at each of its ends, over all the measured feet of the one line that was fitted, which the file may hold as two or three; of a measured one what the map's file has beside it.
How a photo is chosen, and what it must show: eyes_eaves.py, whose code this is. The photos of the line's own walk first, so that two walks' places on one another are not taken for the line's.
LEFT OUT, counted: lines of the walk kept unread; grey lines (nobody can say where their walk stands); lines of an earlier update; bridged and short stretches. They stay on the map, and nothing is learnt of them.
NO PICTURE IS OPENED. The lidar's ground sets the heights on one zero, as in the step that made the lines, and nothing else of it is read. The log: counts, feet, inches, and never which place was put on purpose.
"""
import json
import math
import os
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eyes_eaves as RE  # noqa: E402

FT, IN = RE.FT, RE.IN
SEED = 6121
EACH = dict(depth=1, carried=2, planted=1)   # places a lot: four, eight on both
PIECE = 3, 5                                 # ft of a place
DROP, LOW = 3., 4.5                          # ft under a measured line that one is put on purpose; ft it must lie over the ground
BARE = dict(rows=(-1.5, 0., 1.5), told=.5, on=.8, house=.7, sky=.05)      # the wall goes on there, by the photo itself: ft over and under; share of it told; of that, on the wall; of the names, a building; sky at most
STANDS = 3.                                  # in the lines' heights over the ground may have moved in the middle since the file was made
NAMES = dict(depth="measured", carried="carried on", between="bridged")
say = RE.say


# ---------------------------------------------------------------- the lines, and the lot drawn

def grey(x):
    """A line whose walk nobody can place for certain (as both pages colour it: scan/public/roof-edges.js grey)"""
    return x.get("laid") is False and x.get("stands") != "ties"


def stretches(x):
    """A line's runs with those that touch and are of one kind as one (roof-edges.js strokes) -> [(kind, from, to, its runs)]"""
    out = []
    for r in x["runs"]:
        if out and out[-1][0] == r["cls"] and out[-1][2] == r["from"]:
            out[-1] = (*out[-1][:2], r["to"], [*out[-1][3], r])
        elif r["to"] > r["from"]:
            out.append((r["cls"], r["from"], r["to"], [r]))
    return out


def sorted_out(D):
    """The map's file -> its lines that may be asked about, and the ft of each kind in those, and in those left out, by why"""
    L, n = [], {}
    for x in sorted(D["lines"], key=lambda x: x["id"]):
        why = "of the walk kept unread" if str(x["walk"]) == RE.KEPT else "grey, their walk's place not sure" if grey(x) else "of an earlier update" if x.get("earlier") else ""
        for cls, a, b, _ in stretches(x):
            k = why or ("bridged" if cls == "between" else f"in stretches under {PIECE[0]} ft" if b - a < PIECE[0] else ""); q = n.setdefault(k, {}); q[cls] = q.get(cls, 0) + b - a
        if not why:
            L.append(x)
    return L, n


def measured(L):
    """{line: all the measured feet of the one line that was fitted, in that line's own feet}. eave_edges.py cuts a fitted line where over 2 ft of it are not told, and the file then has it as two: they lie on one straight line, a whole number of feet along (the file's ends are to the mm)"""
    E = {x["id"]: (np.array(x["a"], float), np.array(x["b"], float)) for x in L}; out = {}
    for x in L:
        a, b = E[x["id"]]; d = (b - a) / np.linalg.norm(b - a); out[x["id"]] = K = set()
        for y in L:
            c, e = E[y["id"]]; P = np.array([a, b, c, e]); i, j = max(((i, j) for i in range(4) for j in range(i)), key=lambda q: np.linalg.norm(P[q[0]] - P[q[1]])); t = (P[i] - P[j]) / np.linalg.norm(P[i] - P[j]); k = float((c - a) @ d) / FT
            if y is x or y["walk"] == x["walk"] and (e - c) @ d > 0 and np.linalg.norm(np.cross(P - P[j], t), axis=1).max() < .003 and abs(k - round(k)) < .02:
                K |= {q + round(k) for c_, i_, j_, _ in stretches(y) if c_ == "depth" for q in range(i_, j_)}
    return out


def piece(x, cls, at, to, u, known):
    """The place round foot u of a stretch -> as eyes_eaves.py has one, and how far off it may be, [(high, out)] in at its two ends. known: measured()'s feet of its line"""
    import eave_missed as MS
    a, b = np.array(x["a"], float), np.array(x["b"], float); d = (b - a) / np.linalg.norm(b - a) * FT; w = min(PIECE[1], to - at); f = int(np.clip(u - w // 2, at, to - w))
    both = [(v, v) for v in map(float, MS.doubt([f, f + w - 1], known))] if cls == "carried" else [tuple(map(float, x["doubt_in"][::-1]))] * 2
    return dict(a=(a + d * f).tolist(), b=(a + d * (f + w)).tolist(), n=list(map(float, x["out"])), ft=w, cls=cls, of=x["id"], foot=(x["id"], f, f + w), **far_off(both))


def far_off(both):
    return dict(both=[list(v) for v in both], high=max(h for h, _ in both), apart=max(o for _, o in both))


def drawn(L, cls, G, g, want, have, ready=lambda s, r: s, fit=lambda p, s: True):
    """Feet of one kind by lot until so many places are had -> the places, and {(line, foot) passed over: why}. G: the photos; have: places that are had already. ready: a place as it is to be asked, or None; fit: whether a photo may be used for it"""
    F = [(x, a, b, r, u) for x in L for c, a, b, r in stretches(x) if c == cls and b - a >= PIECE[0] for u in range(a, b)]; out, no, done, K = [], {}, set(), measured(L)
    for i in g.permutation(len(F)):
        x, a, b, r, u = F[i]
        if len(out) == want:
            break
        if (x["id"], u) in done:                  # (a foot of a place that was drawn already)
            continue
        if cls == "carried" and not K[x["id"]]:      # (nothing to reckon its inches from)
            no[x["id"], u] = "on a line with no measured foot"; continue
        s = piece(x, cls, a, b, u, K[x["id"]]); feet = {(x["id"], q) for q in range(*s["foot"][1:])}; done |= feet; s = ready(s, r)
        if s is None:
            continue
        if any(RE.one_place(s, q) for q in have + out):
            no = {**dict.fromkeys(feet, "by a place drawn already"), **no}; continue
        H = [p for p in G if fit(p, s)]; own = [p for p in H if p["walk"] == str(x["walk"])]; s["shown"], why = RE.photos_of(own, s) if own else ([], ""); s["own"] = bool(s["shown"])
        if not s["own"]:
            s["shown"], why = RE.photos_of(H, s)
        if s["shown"]:
            out.append(s)
        else:
            no = {**dict.fromkeys(feet, why), **no}
    return out, no


def counted(no, got=()):
    """Ft passed over, by why, each foot once, and none of a place that is asked about"""
    asked = {(s["of"], q) for s in got if s["cls"] != "planted" for q in range(*s["foot"][1:])}; n = {}
    for f, why in no.items():
        if f not in asked:
            n[why] = n.get(why, 0) + 1
    return n


# ---------------------------------------------------------------- the one put wrong on purpose

def bare(p, s):
    """Whether this photo itself says that the wall goes on past the line, over it and under it: no edge of a roof there"""
    a, b = np.array(s["a"]), np.array(s["b"]); d = p["C"] - (a + b) / 2
    if np.linalg.norm(d) > RE.BACK["ft"][1] * FT or d[:2] @ np.array(s["n"]) < 2 * FT:
        return False
    X = a + np.linspace(0, 1, 2 * s["ft"] + 1)[:, None] * (b - a)
    for h in BARE["rows"]:
        Y = X + [0, 0, h * FT]; f, r = RE.cells(p, Y, "f"); l = RE.cells(p, Y, "l")[0]; t = f > 0; l = l[(l > 0) & (l < 8)]      # noqa: E741
        if t.mean() < BARE["told"] or (np.abs(f - r)[t] < np.maximum(1 * FT, .08 * r[t])).mean() < BARE["on"] or not len(l) or (l == 1).mean() < BARE["house"] or (l == 4).mean() > BARE["sky"]:
            return False
    return True


def under(lines, by, both, have=()):
    """-> what drawn() asks of a place on a measured line: the same place 3 ft down and in on the wall the walks hold, or None. lines: ALL the map's, of whatever walk or colour; by: {id: line}; have: places asked about, whose own line is not to be seen over it"""
    E = RE.live_lines(dict(lines=lines))

    def put(s, runs):
        x = by[s["of"]]; w = [r.get("wall_in") for r in runs if r["from"] < s["foot"][2] and r["to"] > s["foot"][1]]
        if not x["borne"] or any(r.get("wallOver") for r in runs) or None in w or None in x["over"] or any(RE.one_place(s, q) for q in have) or min(x["over"]) < (DROP + LOW) * FT:
            return None
        n = np.array(s["n"]); q = np.r_[-n * float(np.median(w)), -DROP * FT]; a, b = np.array(s["a"]) + q, np.array(s["b"]) + q; P = a + np.linspace(0, 1, s["ft"] + 1)[:, None] * (b - a); N = np.tile(n, (len(P), 1)); T = np.c_[N[:, 1], -N[:, 0]]
        return None if any(RE.near_line(P + [0, 0, h * FT], T, N, E).any() for h in (-1, 0, 1)) else dict(s, a=a.tolist(), b=b.tolist(), cls="planted", eave={k: s[k] for k in "abn"}, **far_off(both))
    return put


# ---------------------------------------------------------------- are the photos where the lines are

def moved(L, at):
    """How far the lines' own heights over their walks' ground have moved since the file was made -> [(the middle, in; how many ends)], a walk each, the worst first; a walk with nothing to tell by is not among them"""
    import eaves as EV
    import sky_open as SO
    out = []
    for w, (raw, up) in at.items():
        X = [x for x in L if str(x["walk"]) == w and x["laid"] and not x.get("earlier")]; g = SO.own_ground(raw) if X else None
        if g is not None:
            P = np.array([x[k] for x in X for k in "ab"], float); o = np.array([v if v is not None else np.nan for x in X for v in x["over"]], float); d = np.abs(P[:, 2] - o - EV.grounds(g[0], g[1], g[2] + up)(P[:, :2])) / IN; d = d[np.isfinite(d)]; out += [(float(np.median(d)), len(d))] if len(d) else []
    return sorted(out, reverse=True)


# ---------------------------------------------------------------- the questions

def choose(D, G, lot, say=say):
    """-> the places to ask of this lot, mixed"""
    g = np.random.default_rng([SEED, ("second", "first").index(lot)]); L, n = sorted_out(D); by = {x["id"]: x for x in L}; total = lambda q: ", ".join(f"{NAMES[k]} {q[k]}" for k in NAMES if k in q) or "none"      # noqa: E731
    say(f"  The map's {len(D['lines'])} roof edge lines of today; ft to draw from: {total(n.pop('', {}))}. Left out: " + ("; ".join(f"{k}: {total(v)}" for k, v in sorted(n.items())) or "none") + ".")
    got, no = [], {}
    for cls, want in (("depth", EACH["depth"]), ("carried", EACH["carried"])):
        s, no[cls] = drawn(L, cls, G, g, want, got); got += s
    both = [[min(v, 15.) for v in e] for e in got[g.integers(len(got))]["both"]] if got else None      # (the dashes of a real one, or they would tell; 15 in at most, to stay off the edge over it)
    wrong, _ = drawn(L, "depth", G, g, EACH["planted"], [], under(D["lines"], by, both, got), bare) if got else ([], 0); got += wrong
    for cls in ("carried", "depth"):              # (a tap nothing filled; never on the line over the one put wrong: one wall, seen with both, would tell which)
        if len(got) < sum(EACH.values()) and got:
            s, q = drawn(L, cls, G, g, sum(EACH.values()) - len(got), got + [w["eave"] for w in wrong]); got += s; no[cls] = {**q, **no[cls]}
    for cls, q in no.items():
        say(f"  {NAMES[cls].capitalize()}: {sum(s['cls'] == cls for s in got)} places; drawn and passed over, ft: " + (", ".join(f"{v} {k}" for k, v in counted(q, got).items()) or "none") + ".")
    return [got[i] for i in g.permutation(len(got))], len(wrong)


def ask(out, lot, run, live, made, walks, there=None, answers=None, elsewhere=None, say=say):
    RE.one_batch(answers, elsewhere, there, "6.121 (4)"); D = json.load(open(live))
    if not isinstance(D.get("lines"), list):
        raise SystemExit("the map's roof edges of today could not be read: nothing asked")
    G, at = RE.laid_photos(walks, RE.lidar_ground(made)); M = moved(D["lines"], at); off = M[0][0] if M else math.nan
    say(f"  {len(G):,} photos laid where the map has them today, of {len({p['walk'] for p in G})} walks of {len(walks)}. The lines' heights over their walks' ground, worked out again at {sum(n for _, n in M)} ends of {len(M)} walks: in the middle {off:.1f} in from the file's on the walk that is farthest off.")
    if not off <= STANDS:
        raise SystemExit("the walks, or one of them, do not stand where the file's lines were drawn, or nothing tells that they do: nothing asked")
    S, wrong = choose(D, G, lot, say); A = [{"id": f"{run}-{i + 1}-{zlib.crc32(json.dumps([s['a'], s['b']]).encode()):08x}", "kind": "line", "cls": s["cls"], "line": {k: [round(v, 3) for v in s[k]] for k in "abn"}, "ft": s["ft"], "doubt": int(round(s["doubt"])), "doubts": [int(round(v)) for v in s["doubts"]],
                                                "of": s["of"], "graph": "live", "own": s["own"], "after": "", "photos": s["shown"]} for i, s in enumerate(S)]
    say(f"ROOF EDGES THE MAP SHOWS, TO ASK THE OWNER ABOUT, lot {lot}: {len(A)} places" + (f", {wrong} of them put wrong on purpose. All together, ft and how far off (in, at their two ends): " + ", ".join(f"{s['ft']} ft {s['doubts'][0]}-{s['doubts'][1]}" for s in sorted(A, key=lambda s: (s["doubts"], s["ft"]))) + f". The best photo of each from {', '.join(str(v) for v in sorted(round(a['photos'][0]['ft']) for a in A))} ft; {sum(len(a['photos']) > 1 for a in A)} have more than one; {sum(not a['own'] for a in A)} on another walk's photos alone." if A else ". Nothing to ask: its file says so, and the judge then waits for the other lot's alone."))
    json.dump({"v": 1, "lot": lot, "run": run, "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "lines": D.get("at"), "walks": sorted({str(x["walk"]) for x in D["lines"]}), "open": sorted({str(x["walk"]) for x in sorted_out(D)[0]}), "asks": A}, open(out, "w")); return A       # (walks: by which the answers find their map again, and open: those whose lines could be asked about; roof-no.mjs)


def left(folders, say=say):
    """How many questions asked earlier, on the floor and on possible new roof edges, have no answer yet"""
    n = {}
    J = lambda d, f: json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else None  # noqa: E731
    for d in folders:
        for what, q, a, of in (("floor", "questions.json", "answers.json", "sq"), ("new roof edges", "eaves.json", "eaves-said.json", "line")):
            done = {x["ask"] for x in RE.standing(J(d, a), of)}; n[what] = n.get(what, 0) + sum(bool(x.get("photos")) and x["id"] not in done for x in (J(d, q) or {}).get("asks", []))
    say("Questions put before the owner earlier and not answered yet: " + ", ".join(f"{k} {v}" for k, v in n.items()) + "."); return sum(n.values())


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eyes_lines_yard as Y
        return Y.selftest(say)
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="do", required=True); q, f = s.add_parser("ask"), s.add_parser("left"); f.add_argument("folders", nargs="+"); q.add_argument("out"); q.add_argument("--lot", choices=("first", "second"), required=True); q.add_argument("--walk", nargs=3, action="append", required=True)
    for k in ("run", "live", "made"):
        q.add_argument(f"--{k}", required=True)
    for k in ("there", "answers", "elsewhere"):
        q.add_argument(f"--{k}")
    v = p.parse_args(a)
    if v.do == "left":
        if left(v.folders, say):
            raise SystemExit("These come after those (docs/TWIN-TUNING.md 6.121 (7)): nothing asked. now=yes asks all the same.")
        return None
    J = lambda x: json.load(open(x)) if x and os.path.exists(x) else None; return ask(v.out, v.lot, v.run, v.live, v.made, v.walk, J(v.there), J(v.answers), J(v.elsewhere), say)  # noqa: E731


if __name__ == "__main__":
    main(sys.argv[1:])
