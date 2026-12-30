"""
TREE TRUNKS OUTLINED IN PAINT, AND THE EXAM OF IT ON PUBLIC PHOTOS (core session, 2026-12-30; docs/TWIN-TUNING.md 6.98 (2) step 3 and (3)). The paint is trunk_paint.py's. No walk of ours is read here, and no lidar and no twin.

  runs, painted, merged, outline   the outline: pure, of paint already turned upright
  count, word                      the exam's four measures, by the way of counting the trial's numbers were made with
  examine                          pictures, rows and marks -> finds still and shaken

  python trunk_outline.py selftest
  python trunk_outline.py exam --cuts cuts.json --marks marks.json --weights seg.safetensors [--dir cuts] [--frozen frozen.json] [--out exam.json] [--threads 3]

UPRIGHT PAINT is what trunk_vote.band gives of a photo's chance: a row a slope about the middle line (trunk_vote.SL), a column a bearing (az, a tenth of a degree apart), and ok, which of it is in the picture. Only a photo's in-picture rows speak.

HOW THE EXAM COUNTS (the trial's way, d698/design/ps2.py and ev_np.py; px are of a picture 1280 tall):
  FOUND   a marked trunk (T) of 14 px or more with an outline whose middle is within 3 px or a quarter of the trunk's width and whose width is half to double. No outline can be so near to two trunks that do not overlap; how often one was is printed
  FALSE   an outline of 6 px or more that a trunk (4 px of leeway a side) covers to under 0.3, unless marks of "not sure" (U) cover half of it: then it is not counted at all. Limbs, walls, shrubs, posts, others and what has no mark all count as false
  POSTS   a marked post (P) 6 to 150 px wide is called a trunk where an outline covers over half of it and is under 2.5 times as wide
  EDGES   both edges of every found trunk of 8 px or more
A trunk that the picture's side cuts is a trunk like any other if it is marked T, though the outline may not touch a side: how many there were is printed.

THE NUMBERS IN NUM ARE FROZEN: no exam photo was seen before them, and none moves after.

THE SAME AS WAS SETTLED? On the trial's 58 rows, with the width (0.35 to 16 degrees) and the picture's sides left out as they were there, every outline comes back to the px: 57 of 115 trunks, 0.05 false a row, 0 of 88 posts; shaken 44, 0.09, 0. With the two rules (2) step 3 names, as here: 54 (47%), 0.05, 0; shaken 44 (38%), 0.10, 0. The three lost are trunks a side of the picture cuts; the one more false was hidden by a sliver narrower than 0.35 degrees.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import zlib

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trunk_paint as TP
import trunk_vote as TV

NUM = dict(
    band=dict(rows=96, low=-.21, row=.0035, column_deg=.1, leans=17, lean=.24),     # trunk_vote's own, held to here
    on=.5, share=.5, wide_deg=(.35, 16.), side=3, side_least=2, lean_cost=.2, overlap=.15,          # a run: painted over; in more of the rows than; its sides a third as wide, 2 columns at least
    stripe=.8, in_run=.004, times=1.5,                                              # a stripe beside a run: painted to; radians it may stand out; the run so many times as wide
    lens=447., edges=24, edges_per=.65,                                             # the exam's pictures: the phone's lens at 640 tall; 6.86's 24 edges for so many radians
    count=dict(least=14, near=3, near_share=.25, wide=(.5, 2.), find=6, leeway=4, on_trunk=.3, unsure=.5, kind=.3, post=(6, 150), on_post=.5, post_wide=2.5, edge_least=8),
    must=dict(still=dict(found=.35, false=.15, posts=.1, edge=4.), shaken=dict(found=.25, false=.2, posts=.1)), set=dict(rows=40, trunks=80, posts=40, snow=10),
    paint=TP.NUM)
KIND = dict(P="post", W="wall", L="limb", S="shrub", O="other")


def held():
    """trunk_vote's band as it was when the numbers were frozen; an error if somebody moved it"""
    b = NUM["band"]; D = math.pi / 180
    if not (len(TV.SL) == b["rows"] and np.allclose(TV.SL, b["low"] + (np.arange(b["rows"]) + .5) * b["row"]) and np.isclose(TV.DA, b["column_deg"] * D) and len(TV.TILT) == b["leans"] and np.allclose(TV.TILT, np.linspace(-b["lean"], b["lean"], b["leans"])) and np.allclose(TV.WIDE, np.array(NUM["wide_deg"]) * D)):
        raise ValueError("trunk_vote's band is not the one 6.98 was frozen with")


# ---------------------------------------------------------------- the outline (6.98 (2) step 3)

def leant(q, ok):
    """Upright paint over the bar or not (0, 1) -> a row a lean: each column's share painted, of its rows in the picture"""
    r, n = q.shape; x = np.arange(n, dtype=np.float32); my = np.repeat(np.arange(r, dtype=np.float32)[:, None], n, 1); o_ = ok.astype(np.float32); out = []
    for t in TV.TILT:
        mx = (x[None] + t * TV.SL[:, None] / TV.DA).astype(np.float32); a, b = cv2.remap(q * o_, mx, my, cv2.INTER_LINEAR), cv2.remap(o_, mx, my, cv2.INTER_LINEAR); out.append(a.sum(0) / np.maximum(b.sum(0), 1))
    return np.stack(out)


def best(L):
    """[(from, to, worth, ..)] -> the best stay; one that overlaps a better by over 15% of the narrower goes"""
    K = []
    for r in sorted(L, key=lambda r: -r[2]):
        if all(min(r[1], k[1]) - max(r[0], k[0]) <= NUM["overlap"] * min(r[1] - r[0], k[1] - k[0]) for k in K):
            K.append(r)
    return K


def runs(az, C, ok, sides=True):
    """leant's shares -> [(from, to, worth, lean)] in bearings: columns painted in more than half of the rows, at the lean that parts them best from their two sides. sides: it must end inside the picture (a column at least, where the band's middle rows are in it)"""
    out = []; lo, hi = (v * math.pi / 180 for v in NUM["wide_deg"]); f = np.flatnonzero(ok[TV.MID].mean(0) > .9)
    if not len(f):
        return out
    for t, c in zip(TV.TILT, C):
        for i, j in np.flatnonzero(np.diff(np.r_[0, (c > NUM["share"]).astype(int), 0])).reshape(-1, 2):
            if not lo - 1e-9 <= (j - i) * TV.DA <= hi + 1e-9 or sides and (i <= f[0] or j - 1 >= f[-1]):
                continue
            m = max(NUM["side_least"], (j - i) // NUM["side"]); s = np.r_[c[max(0, i - m):i], c[j:j + m]]; out.append((float(az[i] - TV.DA / 2), float(az[j - 1] + TV.DA / 2), float(c[i:j].mean() - (s.mean() if len(s) else 0) - NUM["lean_cost"] * abs(t)), float(t)))
    return best(out)


def painted(az, C, stripes):
    """6.86's stripes [(bearing, width, lean, strength)] that are painted to 80% at their own lean -> [(from, to, worth, lean)]"""
    A = np.concatenate([np.zeros((len(C), 1)), np.cumsum(C, 1)], 1); out = []
    for b, w, l, s in stripes:
        k = int(np.abs(TV.TILT - l).argmin()); i, j = (int(np.clip(round((v - az[0]) / TV.DA), 0, len(az))) for v in (b - w / 2, b + w / 2))
        if j > i and (q := (A[k, j] - A[k, i]) / (j - i)) >= NUM["stripe"]:
            out.append((float(b - w / 2), float(b + w / 2), float(s * q), float(l)))
    return out


def merged(R, S):
    """Runs; and beside them the painted stripes that lie in a run at least 1.5 times as wide: they part trunks that touch"""
    return R + [s for s in best(S) if any(s[0] > r[0] - NUM["in_run"] and s[1] < r[1] + NUM["in_run"] and r[1] - r[0] > NUM["times"] * (s[1] - s[0]) for r in R)]


def outline(az, q, ok, stripes, sides=True):
    """A photo's upright chance, which of it is in the picture, and 6.86's stripes of the same photo -> its trunks [(from, to, worth, lean)], bearings from its own middle"""
    C = leant((q > NUM["on"]).astype(np.float32), ok); return merged(runs(az, C, ok, sides), painted(az, C, stripes))


# ---------------------------------------------------------------- pictures of the marks' size (the exam's, and the trial's)

def upright(y, im, w):
    """Pictures half the marks' size turned upright about the row y (of the marks' size), the lens a phone's -> (bearings, each picture's band, ok). As the trial had it: a bearing here is px over the lens' length"""
    F, D = NUM["lens"], TV.DA; h = im[0].shape[0]; n = int(w / F / D); az = (np.arange(n) + .5) * D - w / 2 / F; mx = np.tile((az * F + w / 2 - .5).astype(np.float32), (len(TV.SL), 1)); my = np.repeat((y / 2 - TV.SL * F - .5).astype(np.float32)[:, None], n, 1)
    return az, [cv2.remap(a.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for a in im], (my > 1) & (my < h - 2)


def stripes_at(az, S, ok):
    """6.86's stripes of a grey band whose bearings are az, not a phone photo's own"""
    old = TV.AZ, TV.MOST; TV.AZ, TV.MOST = az, int(NUM["edges"] * len(az) * TV.DA / NUM["edges_per"])
    try:
        return TV.stripes_of(TV.edges_of(S, ok))
    finally:
        TV.AZ, TV.MOST = old


def finds(paint, grey, y, sides=True):
    """Paint of the marks' size, grey half as large, a row -> [(from, to)] px of the marks' size"""
    P = TP.halved(paint); w = P.shape[1]; az, (q, S), ok = upright(y, [P, grey], w); return [(int(round(a * NUM["lens"] * 2 + w)), int(round(b * NUM["lens"] * 2 + w))) for a, b, *_ in outline(az, q, ok, stripes_at(az, S, ok), sides)]


def examine(pictures, net, sides=True, say=print):
    """[(name, RGB of the marks' size, {row's name: y}, seed of its shake)] -> {still, shaken: {row's name: finds}}; each picture made as the phone's and painted once each way"""
    out = dict(still={}, shaken={})
    for nm, im, rows, seed in pictures:
        for k, px in (("still", 0), ("shaken", TP.NUM["shake"])):
            if rows:
                x = TP.as_phone(im, px, seed); p, g = TP.frame(x, net), TP.grey(x); out[k].update({r: finds(p, g, y, sides) for r, y in rows.items()})
        if say:
            say(nm, end=" ", flush=True)
    if say:
        say()
    return out


# ---------------------------------------------------------------- the four measures

def over(a, b):
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def count(M, D):
    """Marks {row: {T, U, P, W, L, S, O: [(from, to)]}} and finds {row: [(from, to)]} -> what (3) asks, and what lies beside it"""
    c = NUM["count"]; n = f = po = pc = false = good = unsure = cut = twice = 0; E, E14, kinds, size = [], [], {}, {"14-20": [0, 0], "20-60": [0, 0], "60+": [0, 0]}
    for k, m in M.items():
        L = [d for d in D[k] if d[1] - d[0] >= c["find"]]; T = [tuple(t) for t in m.get("T") or []]; hit = [0] * len(D[k])
        for t in T:
            w = t[1] - t[0]; near = [(abs(d[0] + d[1] - t[0] - t[1]) / 2, i) for i, d in enumerate(D[k]) if abs(d[0] + d[1] - t[0] - t[1]) / 2 <= max(c["near"], c["near_share"] * w) and w > 0 and c["wide"][0] <= (d[1] - d[0]) / w <= c["wide"][1]]
            if w >= c["least"]:
                s = size["14-20" if w < 20 else "20-60" if w < 60 else "60+"]; n += 1; f += bool(near); s[1] += 1; s[0] += bool(near)
                for _, i in near:
                    hit[i] += 1
            q = [v for v in near if D[k][v[1]][1] - D[k][v[1]][0] >= c["find"]]
            if w >= c["edge_least"] and q:
                d = D[k][min(q, key=lambda v: v[0])[1]]; e = [abs(d[0] - t[0]), abs(d[1] - t[1])]; E += e; E14 += e if w >= c["least"] else []
        twice += sum(h > 1 for h in hit)
        for d in L:
            w = d[1] - d[0]
            if max((over(d, (t[0] - c["leeway"], t[1] + c["leeway"])) for t in T), default=0) >= c["on_trunk"] * w:
                good += 1
            elif sum(over(d, u) for u in m.get("U") or []) >= c["unsure"] * w:
                unsure += 1
            else:
                b = max(((over(d, q), z) for z in KIND for q in m.get(z) or []), default=(0, "")); z = KIND[b[1]] if b[0] >= c["kind"] * w and b[1] else "nothing marked"; false += 1; kinds[z] = kinds.get(z, 0) + 1
        for p in m.get("P") or []:
            w = p[1] - p[0]
            if c["post"][0] <= w <= c["post"][1]:
                po += 1; pc += any(over(d, p) > c["on_post"] * w and d[1] - d[0] < c["post_wide"] * w for d in D[k])
    return dict(rows=len(M), trunks=n, found=f, found_share=f / n if n else None, false=false, false_row=false / len(M) if M else None, kinds=kinds, posts=po, called=pc, called_share=pc / po if po else None, edge=float(np.median(E)) if E else None, edge90=float(np.quantile(E, .9)) if E else None, edge_14=float(np.median(E14)) if E14 else None, size=size, on_trunk=good, not_counted=unsure, twice=twice)


def word(still, shaken, snow_rows=None):
    """-> (PASSES, CLOSED or NOT TOLD, [each line that must hold, and whether it does]). NOT TOLD: the set is smaller than (3) asks"""
    L = []; m = NUM["must"]
    for k, r in (("still", still), ("shaken", shaken)):
        for nm, v, sign in (("found", r["found_share"], 1), ("false", r["false_row"], -1), ("posts", r["called_share"], -1), ("edge", r["edge"], -1)):
            if nm in m[k]:
                L.append((f"{k}: {nm}", v, m[k][nm], v is not None and sign * (v - m[k][nm]) >= -1e-9))
    s = NUM["set"]; short = [f"{k} {v} of {s[k]}" for k, v in (("rows", still["rows"]), ("trunks", still["trunks"]), ("posts", still["posts"]), ("snow", snow_rows)) if v is not None and v < s[k]]
    return ("NOT TOLD, the set is short: " + ", ".join(short)) if short else "PASSES" if all(q[3] for q in L) else "CLOSED for this net", L


def line(nm, r):
    p = lambda a, b: f"{a} of {b}" + (f" ({100 * a / b:.0f}%)" if b else ""); g = lambda v: "none" if v is None else f"{v:.1f}"
    return f"{nm:16s} trunks found {p(r['found'], r['trunks'])} | false a row {0 if r['false_row'] is None else r['false_row']:.2f} ({r['false']} in {r['rows']}) | posts called trunk {p(r['called'], r['posts'])} | an edge off {g(r['edge'])} px in the middle, 9 in 10 under {g(r['edge90'])}\n{'':16s} by px wide " + ", ".join(f"{k}: {a} of {b}" for k, (a, b) in r["size"].items()) + f" | false on {r['kinds'] or 'nothing'} | outlines on trunks {r['on_trunk']}, on 'not sure' {r['not_counted']}, on two trunks at once {r['twice']} | edges, 14 px and over {g(r['edge_14'])}"


# ---------------------------------------------------------------- the exam's files

def tidy(m):
    """A row's marks as they come -> {kind: [(from, to)]}, each the right way round"""
    out = {}
    for k in "TUPWLSO":
        out[k] = sorted((float(min(a[:2])), float(max(a[:2]))) for a in (m or {}).get(k) or [])
    if odd := set(m or {}) - set("TUPWLSO"):
        print("marks of a kind the exam does not know, left out:", sorted(odd))
    return out


def cuts_of(path, folder, M):
    """cuts.json {name: {row, in the cut's own px; snow; file, if it is not <name>.png}} -> (pictures for examine, {name: snow}). Each cut brought to 1280 tall, as its marks are. What does not fit is an error, never a guess"""
    J = json.load(open(path)); J = {c["name"]: c for c in J} if isinstance(J, list) else J; P, snow, odd = [], {}, []
    for a, b in (("cut without marks, not asked", set(J) - set(M)), ("marks without a cut", set(M) - set(J))):
        if b:
            print(f"{a}: {', '.join(sorted(b))}")
    if set(M) - set(J):
        raise ValueError("marks without a cut")
    for k in sorted(M):
        c = J[k] if isinstance(J[k], dict) else dict(row=J[k]); f = str(c.get("file") or k); f = f if os.path.splitext(f)[1].lower() in (".png", ".jpg", ".jpeg") else f + ".png"; im = next((x for x in (cv2.imread(q) for q in (os.path.join(folder, f), os.path.join(folder, os.path.basename(f)), f) if os.path.exists(q)) if x is not None), None)
        if im is None or c.get("row") is None:
            raise ValueError(f"cut {k}: {'no picture' if im is None else 'no row'}")
        h, w = im.shape[:2]; s = 1280 / h; y = float(c["row"]) * s; W = round(w * s); im = im if h == 1280 else cv2.resize(im, (W, 1280), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA); far = max((b for L in M[k].values() for _, b in L), default=0)
        if not 0 <= y < 1280 or far > W + 8:
            raise ValueError(f"cut {k}: " + (f"a mark at {far:.0f} px, the cut is {W} wide at 1280 tall" if far > W + 8 else "its row is outside it"))
        if TP.steps(im[:, :TP.NUM["slice"]]).shape[1] != TP.NUM["size"][0] or W > TP.NUM["slice"]:
            odd.append(f"{k} ({W})")
        snow[k] = bool(c.get("snow")); P.append((k, im[:, :, ::-1].copy(), {k: y}, zlib.crc32(k.encode())))
    if odd:
        print(f"NOT A PHONE'S WIDTH (576 at 1280 tall), counted all the same: {', '.join(odd)}")
    return P, snow


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else open(b, "rb").read()).hexdigest()


def prints(weights=None):
    """What is frozen, by its sha256"""
    here = os.path.dirname(os.path.abspath(__file__)); return {**{f: sha(os.path.join(here, f)) for f in ("trunk_paint.py", "trunk_outline.py", "trunk_vote.py")}, "numbers": sha(json.dumps(NUM, sort_keys=True).encode()), **({"weights": sha(weights)} if weights else {})}


def exam(a):
    held(); p = prints(a.weights)
    if a.frozen:
        z = json.load(open(a.frozen)); bad = [k for k in p if z.get("sha256", z).get(k) != p[k]]
        if bad:
            raise SystemExit(f"NOT WHAT WAS FROZEN: {', '.join(bad)}; nothing read")
        print("as frozen:", ", ".join(f"{k} {v[:8]}" for k, v in p.items()))
    M = {k: tidy(m) for k, m in json.load(open(a.marks)).items()}; P, snow = cuts_of(a.cuts, a.dir or os.path.join(os.path.dirname(os.path.abspath(a.cuts)), "cuts"), M); D = examine(P, TP.Net(a.weights, a.threads)); R = {}
    for k in ("still", "shaken"):
        for part, K in (("", list(M)), (" snow", [q for q in M if snow[q]]), (" no snow", [q for q in M if not snow[q]])):
            R[k + part] = count({q: M[q] for q in K}, D[k])
            if K:
                print(line(k + part, R[k + part]))
    W = {k: im.shape[1] for k, im, *_ in P}; e = [(k, t) for k in M for t in M[k]["T"] if t[1] - t[0] >= NUM["count"]["least"] and (t[0] <= 2 or t[1] >= W[k] - 2)]; print(f"trunks marked that a side of the cut cuts, which the outline may not find: {len(e)} of {R['still']['trunks']}")
    w, L = word(R["still"], R["shaken"], sum(snow.values()))
    for nm, v, m, ok in L:
        print(f"  {'holds' if ok else 'FAILS'}  {nm} {'none' if v is None else round(v, 3)} (must be {'at least' if 'found' in nm else 'at most'} {m})")
    print("GATE ONE:", w)
    if a.out:
        json.dump(dict(word=w, lines=L, measures=R, finds=D, prints=p, side=len(e)), open(a.out, "w"), indent=1)
    return w


# ---------------------------------------------------------------- the self-test, on made-up paint

def selftest():
    """Every line must hold; an error if one does not"""
    import tempfile
    held(); bad = []; F2 = NUM["lens"] * 2; W, H, Y = 576, 1280, 700; yy, xx = np.mgrid[:H, :W].astype(np.float32); g = np.random.default_rng(1); wall = 120 + g.normal(0, 2, (H, W))
    def say(nm, ok, what=""):
        print("ok  " if ok else "BAD ", nm, what); bad.extend([] if ok else [nm])
    def stem(x, w, lean=0.):
        return np.abs(xx - x - lean * (Y - yy)) < w / 2
    def ask(P, G=None, sides=True):
        return sorted(finds((P * 255).astype(np.uint8), cv2.resize((wall if G is None else G).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA), Y, sides))
    near = lambda d, a, b, e=3: abs(d[0] - a) <= e and abs(d[1] - b) <= e
    d = ask(np.zeros((H, W))); say("blank paint, nothing", d == [], d)
    d = ask(np.full((H, W), .49)); say("paint under a half everywhere, nothing", d == [], d)
    d = ask(stem(300, 40) * .9); say("a clean trunk, one outline within 3 px", len(d) == 1 and near(d[0], 280, 320), d)
    d = ask(stem(300, 40, .12) * .9); say("a leaning trunk, the same", len(d) == 1 and near(d[0], 280, 320, 4), d)
    d = ask(stem(300, 4) * .9); say("a thread under 0.35 degrees, nothing", d == [], d)
    d = ask(stem(290, 280) * .9); say("paint over 16 degrees wide, nothing", d == [], d)
    d = ask(((np.abs(yy - Y + 40) < 25) & (xx > 100) & (xx < 500)) * .9); say("a limb across, nothing", d == [], d)
    d = ask((stem(300, 40) | (np.abs(yy - Y + 40 - .4 * (xx - 300)) < 14)) * .9); say("a trunk with a limb lying over it, the trunk alone", len(d) == 1 and near(d[0], 280, 320, 5), d)
    d = ask((stem(300, 40) & (yy < Y - 30)) * .9); say("paint in the upper rows alone, nothing", d == [], d)
    d = ask(stem(12, 40) * .9); e = ask(stem(12, 40) * .9, sides=False); say("a trunk the side cuts: not outlined; without that rule it is", d == [] and len(e) == 1, (d, e))
    G = np.where(stem(280, 40), 60, np.where(stem(320, 40), 25, 200)).astype(np.float32); G = cv2.GaussianBlur(G, (0, 0), 3) + g.normal(0, 2, (H, W)); d = ask((stem(280, 40) | stem(320, 40)) * .9, G); two = lambda L: count(dict(a=tidy(dict(T=[[260, 300], [300, 340]]))), dict(a=L)); say("two that touch: one run, and stripes beside it that find each, by the exam's own measure; the run alone finds neither", any(near(q, 260, 340) for q in d) and two(d)["found"] == 2 and two([q for q in d if near(q, 260, 340)])["found"] == 0 and two(d)["twice"] == 0 and two(d)["false"] == 0, d)
    d = ask(np.zeros((H, W)), G); say("the same two unpainted, nothing", d == [], d)
    d = ask((stem(200, 30) | stem(300, 50)) * .9); say("two apart, two", len(d) == 2 and near(d[0], 185, 215) and near(d[1], 275, 325), d)
    # the counting
    M = dict(a=tidy(dict(T=[[100, 140], [300, 316], [400, 409]], U=[[200, 240]], P=[[500, 520], [530, 534]], L=[[20, 60]])), b=tidy(dict(T=[[50, 90]], P=[[200, 230]])))
    r = count(M, dict(a=[(102, 143), (205, 235), (25, 55), (501, 519), (150, 155)], b=[(52, 170), (300, 330)])); say("counting: found 1 of 3, 3 false (limb, post, nothing marked), 1 on 'not sure', 1 of 2 posts, edge 2.5", (r["found"], r["trunks"], r["false"], r["not_counted"], r["called"], r["posts"], r["edge"], r["on_trunk"], r["twice"]) == (1, 3, 3, 1, 1, 2, 2.5, 2, 0) and r["kinds"] == {"limb": 1, "post": 1, "nothing marked": 1}, r)
    ok_ = dict(rows=40, trunks=100, found_share=.35, false_row=.15, posts=40, called_share=.1, edge=4.); sh = dict(ok_, found_share=.25, false_row=.2, edge=9.)
    say("the words", word(ok_, sh, 10)[0] == "PASSES" and all(word(dict(ok_, **{k: v}), sh, 10)[0].startswith("CLOSED") for k, v in (("found_share", .34), ("false_row", .16), ("called_share", .11), ("edge", 4.5), ("edge", None))) and all(word(ok_, dict(sh, **{k: v}), 10)[0].startswith("CLOSED") for k, v in (("found_share", .24), ("false_row", .21), ("called_share", .11))) and word(ok_, sh, 9)[0].startswith("NOT TOLD") and word(dict(ok_, trunks=79), sh, 10)[0].startswith("NOT TOLD"))
    # the reader, on cuts made up here: one 1280 tall, one smaller, one with odd marks; the net a stand-in that paints what is dark
    dark = lambda im: ((cv2.resize(im, (im.shape[1] // 4, im.shape[0] // 4), interpolation=cv2.INTER_AREA).mean(2) < 100).astype(np.float32) * .9, None)
    with tempfile.TemporaryDirectory() as t:
        pic = np.where(stem(300, 40)[..., None], 40, 200).astype(np.uint8).repeat(3, 2); cv2.imwrite(t + "/one.png", pic); cv2.imwrite(t + "/two.png", cv2.resize(pic, (307, 683), interpolation=cv2.INTER_AREA)); json.dump(dict(one=dict(row=700, scale=1, snow=1), two=dict(row=700 * 683 / 1280, scale=1280 / 683, snow=False), three=dict(row=900, file="two.png")), open(t + "/cuts.json", "w")); M = dict(one=tidy(dict(T=[[320, 280]], U=None)), two=tidy(dict(T=[[280, 320]], P=[])))
        P, snow = cuts_of(t + "/cuts.json", t, M); D = examine(P, dark, say=None); r, q = count(M, D["still"]), count(M, D["shaken"]); say("cuts read: both trunks found, still and shaken, at 1280 tall and at 683", (r["found"], q["found"], r["false"], snow) == (2, 2, 0, dict(one=True, two=False)), D)
        for nm, m, j in (("a mark past the cut's side", dict(one=tidy(dict(T=[[700, 740]]))), None), ("marks without a cut", dict(four=tidy({})), None), ("a row outside", dict(three=tidy({})), None)):
            try:
                cuts_of(t + "/cuts.json", t, m); say(nm + ": an error", False)
            except ValueError as e:
                say(nm + ": an error", True, e)
    # one trunk painted by a phone photo's grid, all the way
    k = np.zeros((160, 72), np.float32); k[:, 34:40] = .9; c = TP.chance(k); say("a grid to 288 x 640", c.shape == (640, 288) and abs(float(c[300].argmax()) / 4 - 37) < 3, c.shape)
    if bad:
        raise SystemExit("SELF-TEST FAILS: " + "; ".join(bad))
    print("self-test holds")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("do", choices=("exam", "selftest", "prints")); a.add_argument("--threads", type=int, default=3)
    for k in ("cuts", "dir", "marks", "weights", "frozen", "out"):
        a.add_argument("--" + k)
    a = a.parse_args(); cv2.setNumThreads(a.threads)
    selftest() if a.do == "selftest" else print(json.dumps(prints(a.weights), indent=1)) if a.do == "prints" else exam(a)
