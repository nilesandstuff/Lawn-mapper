#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF THE STUDY WORDS deck-why AND deck-own (docs/TWIN-TUNING.md 6.106).
  python -I scan/tools/deck_own_yard.py             by hand, square by square; then two yards through surfaces.py whole, one flat with a lidar, one falling 12% with none (about a minute and a half on two cores)
  python -I scan/tools/deck_own_yard.py hand        the first part alone, seconds
  BESIDE=<another commit's scan/tools/surfaces.py>  and that one's files and log against this one's with the words off, to the byte
They prove the code, and no number of a lot.
"""
import base64
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import deck_own as DO  # noqa: E402

FT = .3048


# ---------------------------------------------------------------- by hand

class Hand:
    """A yard of 40 by 24 squares, two walks with a zero of their own each, the ground falling `slope` along x; cells and planes are put on it, and ask() is asked"""

    def __init__(self, slope=0., asc=1.):
        self.H, self.W, self.slope, self.asc = 24, 40, slope, asc; self.zero = (2., -3.); self.walks, self.b, self.floors = [], [], []; y, x = np.indices((24, 40)); self.x, self.y = x.ravel(), y.ravel(); self.ground = np.ones((24, 40), bool); self.solid = np.zeros((24, 40), bool); self.up = {}

    def box(self, x0, x1, y0, y1):
        m = np.zeros((self.H, self.W), bool); m[y0:y1, x0:x1] = True; return m

    def g(self, q, x):
        """walk q's own ground there, m of its own"""
        return (self.zero[q] - self.slope * x) * FT

    def cells(self, m, up, kind=9, q=0, pics=(1, 2), each=3):
        """each picture's cells on these squares, `up` ft over the ground there: a number, or (low, high) for a wall"""
        y, x = np.nonzero(m)
        for p in pics:
            for i in range(each):
                h = np.full(len(x), up if np.isscalar(up) else up[0] + (up[1] - up[0]) * (i + .5) / each) * FT; self.b.append((y * self.W + x, h, np.full(len(x), kind), np.full(len(x), q * 100000 + p)))

    def plane(self, m, up_at, q=0, near=None):
        """walk q's floor plane over these squares, level, `up` ft over the ground at x = at; painted on `near`"""
        up, at = up_at; self.floors.append((q, m, m if near is None else near, self.g(q, at) + up * FT))

    def ask(self, say=lambda *_: None, acts=True):
        import surfaces as SF
        H, W, n = self.H, self.W, self.H * self.W; gone = {q: self.up.get(q, np.zeros((H, W))) for q in (0, 1)}; walks = []
        for q in (0, 1):
            s = (self.ground | (gone[q] > 0)).ravel(); k = np.repeat(np.flatnonzero(s), 4); gy = self.g(q, self.x[k]) + gone[q].ravel()[k] * FT; walks.append(dict(e=(self.x[k] + .5) * FT, n=(self.y[k] + .5) * FT, h=np.zeros(len(k)), kind=np.full(len(k), 1), q=np.full(len(k), 2), used=np.ones(len(k)), gy=gy / self.asc, asc=self.asc, ce=(self.x[k] + .5) * FT, cn=(self.y[k] + .5) * FT, spell={}, name=str(q), pic=k * 0))
        key, h, kind, src = (np.concatenate(v) for v in zip(*self.b)) if self.b else (np.zeros(0, int),) * 4; h = h / self.asc; ga = np.where(self.ground, 4, 0)

        def sq_stats(m):
            o = [np.zeros((H, W)) for _ in range(5)]
            for s in np.unique(key[m]):
                v = np.sort(h[m & (key == s)]); o[0].flat[s], o[1].flat[s], o[2].flat[s], o[3].flat[s], o[4].flat[s] = len(v), v[0], v[len(v) // 2], v[-1], len(np.unique(src[m & (key == s)]))
            return o
        c, p10, p50, p90, ns = sq_stats(np.ones(len(key), bool)); enough = (c >= 3) & (2 * c >= ga); shape = enough & (p90 - p10 < SF.FLAT_M) & (p50 >= SF.DECK_M[0]) & (p50 <= SF.DECK_M[1]); named = np.bincount(key[kind == 9], minlength=n).reshape(H, W); ld = enough & (named >= .6 * np.maximum(c, 1)) & (p50 >= SF.DECK_M[0]) & (ns >= 2) & (named >= 3); flat0 = shape | ld; ev = (named > 0) | flat0; flat = flat0 & (ns >= 2); painted, pf = np.zeros((H, W), bool), np.zeros((H, W)); FL, PM, FO = [], ([[], [], []], [[], [], []]), [[], []]
        for q, m, on, lev in self.floors:
            hm = np.median((lev - self.g(q, self.x.reshape(H, W)[m]))); FL.append((q, len(PM[q][1]), on)); PM[q][1].append((m, hm)); FO[q].append((lev / self.asc, 0.)); painted |= on; pf[on] = hm
        boards = (flat | painted) & ~self.solid
        S = dict(H=H, W=W, i0=0, j0=0, CELL=FT, CLOUD_MAP=walks, Ps=[0, 0], bstat=dict(_boards=boards, _flat=flat, _flat0=flat0, _floors=FL, _ev=ev), PM=PM, FLOOR_OF=FO, FLOOR_FILL_FT=3, DECK_M=SF.DECK_M, STRUCT_TOP_M=4, bkey=key, BH=h, BK=kind, BS=src, bok=np.ones(len(key), bool), bin_=np.ones(len(key), bool), ground_all=ga, plane_floor=pf, sq_stats=sq_stats, deck_sq=boards, solid_sq=self.solid); return DO.ask(S, acts, say)


def hand(say):
    said = []
    for slope, asc in ((0., 1.), (.12, 1.), (.12, 1.03)):
        for up in (1.2, 3.):
            y = Hand(slope, asc); d = y.box(10, 22, 6, 14); y.ground &= ~d; at = 16; lift = up + slope * 6; m = y.box(10, 16, 6, 14)      # (the boards level, `lift` ft over the ground at x = 16, `up` at its low end's other side)
            for x in range(10, 16):
                y.cells(y.box(x, x + 1, 6, 14), lift + slope * (x - at), pics=(1, 2), each=2)
            y.plane(d, (lift, at), near=y.box(10, 19, 6, 14)); y.plane(d, (lift + .2, at), q=1, near=y.box(10, 19, 6, 14)); J = y.ask(said.append); assert not J["let"].any() and int(J["alone"].sum()) == 24, (slope, up, int(J["let"].sum())); r = J["rise"][m] / FT
            y = Hand(slope, asc); y.ground &= ~d; y.cells(y.box(10, 16, 6, 14), 3.6 if up < 2 else 1., pics=(1, 2), each=2); y.plane(d, (lift, at), near=y.box(10, 19, 6, 14)); J = y.ask(); let = J["let"].sum(); assert let == J["alone"].sum() >= 24, (slope, up, let)
    say("  by hand: a deck 1.2 and 3 ft up, level over flat ground and over ground that falls 12%, its walk's own size 3% off: the 24 squares only its planes tell, within 3 ft of its cells, stay; the same plane with cells 2 ft over or under it: all 24 go")
    y = Hand(); d = y.box(8, 24, 6, 14); y.cells(y.box(8, 12, 6, 14), 3., each=2); y.ground &= ~d; y.plane(d, (3., 10)); J = y.ask(); want = y.box(15, 24, 6, 14); assert (J["let"] == want).all(), "a true deck's unseen part more than 3 ft from any cell that bears it goes"; say(f"  a true deck's outline painted farther than 3 ft from what bears it (by other scraps): {int(J['let'].sum())} squares go, and that is its price")
    y = Hand(.12); m = y.box(10, 24, 6, 12); y.cells(y.box(11, 14, 6, 12), .7); y.plane(m, (8 / 12, 17), near=y.box(10, 17, 6, 12)); J = y.ask(); say(f"  a level plane 8 in over a lawn that falls 12%, on a scrap 8 in high at its uphill end: {int(J['let'].sum())} of {int(J['alone'].sum())} go"); assert J["let"].sum() == J["alone"].sum() == 42; y = Hand(.12); y.cells(y.box(22, 24, 6, 12), .7); y.plane(m, (8 / 12, 17), near=y.box(19, 24, 6, 12)); J = y.ask(); assert J["let"].sum() == J["alone"].sum() == 30, "at its downhill end the plane lies 1.3 to 1.5 ft up and the scrap does not bear it"
    y = Hand(.12); y.cells(y.box(19, 22, 6, 12), 1.05); y.plane(m, (8 / 12, 17), near=y.box(16, 24, 6, 12)); J = y.ask(); s = J["alone"] & ~J["let"]; say(f"  WHAT IT CANNOT TELL: a scrap 1 ft high just where that plane is as high: {int(s.sum())} of {int(J['alone'].sum())} stay, those where it lies 1 ft up"); assert 0 < s.sum() < J["alone"].sum()
    y = Hand(); m = y.box(10, 20, 6, 14); w = y.box(14, 15, 6, 14); y.solid |= w; y.cells(w, (0.6, 6.), kind=8, each=9); y.plane(m, (2., 15)); J = y.ask(); assert J["let"].sum() == J["alone"].sum() == 72 and not J["borne"].any(); say("  a wall 6 ft high through a false plane 2 ft up: its cells cross that height and do not bear it, 72 of 72 go")
    y = Hand(); y.cells(y.box(14, 15, 6, 14), (0.6, 6.), kind=9, each=9); y.solid |= w; y.plane(m, (2., 15)); J = y.ask(); say(f"  WHAT IT CANNOT TELL: the same wall with all its cells named a floor: {int((J['alone'] & ~J['let']).sum())} of 72 stay")
    y = Hand(); y.cells(y.box(10, 20, 6, 14), 2., pics=(1,), each=6); y.plane(m, (2., 15)); J = y.ask(); assert (J["let"] == J["alone"]).all() and J["let"].sum() == 80; y.b.clear(); y.cells(m, 2., pics=(1, 2), each=1, q=1); J = y.ask(); assert (J["let"] == J["alone"]).all(), "two cells are too few"; y.cells(m, 2., pics=(3,), each=1, q=1); J = y.ask(); assert not J["let"].any(), "three cells of three pictures of another walk, whose zero lies 5 ft off, bear it"; say("  one picture alone bears nothing, however many cells; two cells are too few; three pictures of the other walk do, whose own zero of height lies 5 ft off")
    y = Hand(); y.cells(m, 2., each=1, pics=(1, 2, 3), kind=9); y.ground |= m; J = y.ask(); y.plane(m, (2., 15)); a = y.ask(); assert not a["alone"].any(); y.b.clear(); y.cells(m, .8, each=1, pics=(1,)); y.cells(m, 2., each=1, pics=(1,)); y.plane(m, (2., 15)); a = y.ask(); assert a["let"].sum() == 80, "a slatted deck of which the ground shows and one picture has two cells"; say("  slats the ground shows through: with three cells of three pictures on a square they are boards by their cells, and no plane is asked; with less they go")
    # A WALK THAT TOOK THE BOARDS FOR ITS GROUND: they stand 2 ft over the yard, and its plane lies on them
    y = Hand(); y.ground &= ~m; y.up = {0: np.where(m, 2., 0.), 1: np.where(m, 2., 0.)}; y.plane(m, (2., 15)); y.cells(y.box(10, 12, 6, 14), 1., pics=(1,), each=1); J = y.ask(); assert not J["let"].any() and (J["up"][m]).all(); say(f"  a deck both walks took for their ground: {int(J['alone'].sum())} squares, none goes, the ground itself stands 2 ft over the yard")
    y = Hand(); y.ground &= ~y.box(4, 30, 0, 24); y.cells(y.box(10, 14, 6, 14), 2.); y.plane(m, (2., 15), near=y.box(10, 17, 6, 14)); J = y.ask(); assert not J["known"].any() or J["known"].sum() < J["alone"].sum(); assert not J["let"].any(); say("  a deck with no ground seen within 3 ft of it: how high the plane lies is not known there, its cells bear it, and it stays")
    a, b = Hand().ask(), []; assert not a["let"].any() and a["planes"] == []; assert all(len(s) < 890 and "built things for the fused model" in s for s in said), max(map(len, said))
    m = np.arange(50) < 40; assert [DO.true_deck(np.arange(50) < n, m)[2] for n in (10, 11)] == ["HOLDS", "FAILS"] and DO.true_deck(~m, np.arange(50) < 39)[2] == "NOT TOLD"
    k = np.array([5, 5, 5, 7, 7]); assert DO.by_middle(k, np.array([3., 1., 2., 4., 6.]), 9)[[5, 7]].tolist() == [2., 5.] and DO.pictures(k, np.array([1, 1, 2, 3, 3]), 9)[[5, 7]].tolist() == [2, 1]; return b


# ---------------------------------------------------------------- through surfaces.py

FLAT = dict(deck=(-14, -6, -6, 0), low=(-4, 3, -6, 0), mostly=(5, 14, -6, 0), patio=(16, 22, -6, 0), pile=(25, 31, -6, 0), stair=(34, 39, -5, 0), bed=(42, 47, -6, -1))
FALLS = dict(deck=(-14, -4, -6, 0), scrap=(2, 7, -6, 0), lawn=(0, 14, -6, 0), slats=(20, 28, -6, 0))
FILES = ("surfaces-map.json", "mapcloud.bin", "square-tops.npz", "structures.json")


def yard(d, falls):
    """-> the yard's walks as the app leaves them. Flat: a house along n = 0; a deck 3 ft up; one 1.2 ft up; one 3 ft up whose boards the labeller names on its first 3 ft alone; a patio 4 in up with a plane 9 in up; two garden walls with a heap 10 in high between them and a plane 2 ft up over it; a stair of three treads; a raised bed.
    Falling 12% to the east, no house: a level deck 2 to 3 ft up; a lawn with a plane 8 in over its middle, and a scrap 8 in high; a deck of slats"""
    import square_looks_yard as YD
    B = YD.BUILT; s = -.12 if falls else 0.; r = lambda q, a, z: (*q, a, z, B)  # noqa: E731
    if falls:
        lev = {"deck": 3.7, "slats": -.4}; boxes = [r(FALLS["deck"], lev["deck"] - .3, lev["deck"])] + [(e, e + .5, -6, 0, lev["slats"] - .1, lev["slats"], B) for e in range(20, 28)] + [(e, e + 1, -6, 0, s * (e + .5), s * (e + .5) + .7, B) for e in range(2, 7)]; named = lambda e, n, h: (np.abs(h - lev["deck"]) < .5) & (e < -3.5) | (np.abs(h - lev["slats"]) < .4) & (e > 19.5) | (e > 1.8) & (e < 7.2) & (h - s * e > .3); planes = {0: [(FALLS["deck"], lev["deck"]), (FALLS["lawn"], s * 7 + 8 / 12), (FALLS["slats"], lev["slats"])], 1: [(FALLS["deck"], lev["deck"] + .1)]}  # noqa: E731
    else:
        q = FLAT; boxes = [(-16, 49, 0, 16, 0, 18, B), r(q["deck"], 2.7, 3.), r(q["low"], .9, 1.2), r(q["mostly"], 2.7, 3.), r(q["patio"], 0, .33), (23, 23.8, -6, 0, 0, 6., B), (32.2, 33, -6, 0, 0, 6., B), r(q["pile"], 0, .85), (34, 39, -1.5, 0, 0, 1.8, B), (34, 39, -3, -1.5, 0, 1.2, B), (34, 39, -4.5, -3, 0, .6, B), r(q["bed"], 0, 1.)]
        named = lambda e, n, h: (h < 3.5) & (n < -.2) & ((e < 8) | (e > 25.4) & (e < 30.6) & (h < 1.4) | (e > 33.5) & (e < 39.5) | (e > 15.8) & (e < 22.2)); planes = {0: [(q["deck"], 3.), (q["low"], 1.2), (q["mostly"], 3.), (q["patio"], .75), ((25, 31, -6, 0), 2.), (q["stair"], 1.2), (q["bed"], 1.)], 1: [(q["deck"], 3.1), (q["mostly"], 2.9)]}  # noqa: E731
    yk = ["other", "building", "turf", "tree", "sky"]; G = YD.shoot(21 + falls, boxes, walks=2, photos=110, apart=1, east=(-15, 48) if not falls else (-15, 29), off=(7.5, 11), pitch=(-42, -8), scale=.01, bump=.01, slope=s)
    for q, w in enumerate(G):
        YD.files(f"{d}/w{q}", w, [(0, [(x[0], x[2], z), (x[1], x[2], z), (x[1], x[3], z), (x[0], x[3], z)]) for x, z in planes[q]], yk); f = f"{d}/w{q}/cloud-0.bin"; c = np.fromfile(f, "<f4").reshape(-1, 6); c[:, 3] += s * c[:, 2]; c[:, 5] += s * c[:, 2]; c.astype("<f4").tofile(f)
        for i, k in enumerate(w["ask"]):
            P = k["V"][:3, 3] + k["r"].reshape(-1, 1) * (YD.RAYS @ k["V"][:3, :3].T); e, n, h = P[:, 0] / FT, P[:, 1] / FT, P[:, 2] / FT - w["zero"]; on = k["r"].ravel() > 0; up = h - s * e; f = f"{d}/w{q}/key-{i:04d}"; a = np.fromfile(f + ".ade", np.uint8); y = np.fromfile(f + ".yk", np.uint8); m = np.fromfile(f + ".sem", np.uint8); nn = on.size; built = on & (up > .3); lab = np.where(built, np.where(named(e, n, h), 9, 8), np.where(on, 1, 0))
            if not falls:
                lab = np.where(built & (e > 8) & (e < 14.5) & (n < -.3) & (h < 3.6), 0, lab)      # (the third deck's boards past its first 3 ft: the labeller has no name for them)
            a[4:4 + nn] = lab; y[4:4 + nn] = np.where(on, np.where(built, yk.index("building"), yk.index("turf")), y[4:4 + nn]); m[4:4 + nn] = np.where(on, np.where(built, 2, 6), 0); a.astype(np.uint8).tofile(f + ".ade"); y.astype(np.uint8).tofile(f + ".yk"); m.astype(np.uint8).tofile(f + ".sem")


def whole(say):
    import roof_open_yard as RO
    import square_looks_yard as YD
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="deck-own-"); enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); raw = lambda p: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(p).read(), count=1) if p.endswith(".bin") else open(p, "rb").read()  # noqa: E731
    try:
        def make(a):
            nm, word, falls, py = a; lidar = not falls; out = f"{d}/{nm}-{'falls' if falls else 'flat'}"; os.makedirs(out)
            p = subprocess.run([sys.executable, py, *[f"{d}/{'falls' if falls else 'flat'}/w{q}" for q in range(2)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "default asked-share tops" + word, "OPENBLAS_NUM_THREADS": "1"}); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; return out, RO.plain(p.stdout + p.stderr, out)
        i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > -16) & (e < 49))[None] & ((n > 0) & (n < 16))[:, None]; json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w"))
        for falls in (0, 1):
            yard(f"{d}/{'falls' if falls else 'flat'}", falls)
        jobs = [(nm, word, f, f"{here}/surfaces.py") for f in (0, 1) for nm, word in (("off", ""), ("why", " deck-why"), ("own", " deck-own"))] + ([("was", "", f, os.environ["BESIDE"]) for f in (0, 1)] if os.environ.get("BESIDE") else [])
        with ThreadPoolExecutor(2) as X:
            R = {(j[0], j[2]): r for j, r in zip(jobs, X.map(make, jobs))}
        for falls in (0, 1):
            (off, said), (why, told), (own, let) = (R[k, falls] for k in ("off", "why", "own")); nm = "falling 12%, no lidar" if falls else "flat, a house and its lidar"; new = [q for q in told.splitlines() if q not in said.splitlines()]; assert not [q for q in said.splitlines() if q not in told.splitlines()]
            assert all(raw(f"{off}/{f}") == raw(f"{why}/{f}") for f in FILES if f != "square-tops.npz") and 6 <= len(new) <= 7 and all(len(q) < 890 and "built things for the fused model" in q for q in new), [(len(q), q) for q in new]; x, y, z = (dict(np.load(f"{q}/square-tops.npz")) for q in (off, why, own)); assert all(np.array_equal(x[q], y[q], equal_nan=x[q].dtype.kind == "f") for q in x) and {q[:4] for q in y.keys() - x.keys()} == {"why_"}
            A, B = (json.load(open(f"{q}/structures.json")) for q in (off, own)); a, b = (RO.sheet(q, "kinds") for q in (A, B)); w0, w3, line = DO.against(off, own); at = FALLS if falls else FLAT; c = {q: (int((a == 5)[YD.box(v)].sum()), int((b == 5)[YD.box(v)].sum()), int(YD.box(v).sum())) for q, v in at.items() if q != "scrap"}; say(f"  {nm}: open as made today, and with deck-own, of the squares there are: " + ", ".join(f"{q} {x_} to {y_} of {z_}" for q, (x_, y_, z_) in c.items())); say("    | " + line)
            assert w0 == "HOLDS" and len(line) < 890 and ((a == 4) == (b == 4)).all() and DO.against(off, why) is None, line; assert c["deck"][0] == c["deck"][1] >= .7 * c["deck"][2], c
            q = subprocess.run([sys.executable, f"{here}/solids_beside.py", off, own], capture_output=True, text=True); assert q.stdout.splitlines()[-1].strip() == line, q.stderr      # (the bench prints that tool's last line alone)
            if falls:
                m = YD.box(at["lawn"]); g0, g1 = z["grid"][:2]; put = lambda v: v[YD.J0 - g1:YD.J0 - g1 + YD.H, YD.I0 - g0:YD.I0 - g0 + YD.W]; st, mk = put(z["why_state"]), put(z["why_made"]); assert ((st == DO.LET) & m).sum() >= 5 and not ((st == DO.IN_MAP) & (mk == DO.PLANE) & m).any() and ((a == 5) & m & (mk != DO.PLANE)).sum() == c["lawn"][1] and c["slats"][1] == c["slats"][0] >= 30, c; say(f"    the plane over the lawn: every open square it made alone goes ({int(((st == DO.LET) & m).sum())}); {c['lawn'][1]} stay that the scrap's own cells make by their name, which this word does not ask")
            else:
                near = YD.box((5, 11, -6, 0)); far = YD.box((11, 14, -6, 0)); assert (a[near] == b[near]).all() and (b[near] == 5).sum() >= 24 and not (b[far] == 5).any(), "the deck its plane tells: what lies within 3 ft of its named boards stays, and the rest, which the patio's names alone had painted, goes"; say(f"    the deck told mostly by its plane: {int((b[near] == 5).sum())} squares within 3 ft of its boards' cells stay, {int((a[far] == 5).sum())} farther off go: they are a true deck's, and the price"); assert c["low"][1] >= .8 * c["low"][0] and c["pile"][0] >= 12 and c["pile"][1] == 0 and not (b == 4)[YD.box((26, 30, -5, -1))].any() and c["patio"][1] <= 2, c
            [say("    | " + q.strip()) for q in let.splitlines() if "built things for the fused model" in q and q not in said.splitlines() and "deck-own; built" in q]
            if os.environ.get("BESIDE"):
                was, w_said = R["was", falls]; assert w_said == said and all(raw(f"{was}/{f}") == raw(f"{off}/{f}") for f in FILES), "off is not the commit's"; say(f"  {nm}: off, against the other commit's surfaces.py: {len(FILES)} files and the log ({len(said.splitlines())} lines) the same to the byte")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


def main(what="", say=print):
    t0 = time.time(); hand(say)
    if what != "hand":
        whole(say)
    say(f"deck-own selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:2])
