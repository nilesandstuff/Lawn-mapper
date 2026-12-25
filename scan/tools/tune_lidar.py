"""
THE AERIAL LIDAR AND THE TWIN, EACH ASKED OF THE OTHER, SPOT BY SPOT (core session, 2026-12-23; docs/TWIN-TUNING.md M7).

The owner, 2026-12-23: "this actually might be a good opportunity to tune the aerial lidar too. The views aren't complete, but
there's an opportunity for a good feedback loop between the two to check other. So, look in one specific spot, compare it to
what the lidar thinks it should look like, then look in another spot and see if anything is missing from the model according
the lidar, and repeat. Just keep in mind that the views of trees in the model aren't complete."

So every THING is taken in turn (a building, its sides, its gutters; a crown, by height and by side; a trunk; a low thing; a
bank or a step of ground) and asked both ways:
  (a) the lidar has it: does the twin see it, see EMPTY AIR where it should be (two passes or more, none stopped, for the whole
      of it), or cannot say?
  (b) the twin saw it stand: has the lidar's model it, and if not, what did the laser do there?
  (c) both have it: how far apart are they?
  (d) which number of which file would change by that, by how much it helps on places it was not fitted to, and whom it could hurt.
And one more way, for the twin's own sake: what the lidar has, the captures' depth was STOPPED at, and the clean twin has not.

    node scan/tools/tune-lidar.mjs cells <raw walk folder> <cells dir> [--photo]
    python -I scan/tools/tune_lidar.py <clean.npz> <twin-map.json> <air-locked.npz|-> <air-second.npz|-> <cells dir> <out.json>
           [--built m1-lidar.json] [--lockbox] [--beside]
    python -I scan/tools/tune_lidar.py --selftest            (needs node on the path)

twin-map.json: laid by the walks' photos (tune_tie.py) or by the lidar (tune_onmap.py). clean.json must lie beside clean.npz.
--built: what lidar-built.mjs wrote for the walks, checked against the model it came from.
--beside (2026-12-25; without it every word is as it was): what is left out of a question because the LIDAR does not have it is counted
and sized beside the answer: the steps only the twin shows.
--lockbox: the numbers are fitted on the open folds as always and everything printed is of the lock box alone.

HOW IT KEEPS HONEST. Where the lidar's walls and trunks put the twin on the map (tune_onmap.py), each thing is judged by the
placing of the OTHER half of them; where the walks' photos did (tune_tie.py), nothing of the lidar had a part in it. Either
way the lidar's own sideways offset is never claimed: an overhang is half the sum of a building's two opposite sides, where any
shift cancels; a crown "grown or trimmed" must be so on opposite sides. FIRST THE PLACING ITSELF IS ASKED: would the lidar
stand better in what the video saw, moved? Where either half of the lot says so of the other it is moved (one move for the whole
lot, never claimed); else that is doubt, and over 20 in of doubt nothing is judged. A thing
is "not there" only when everything within that doubt of it was seen empty. A gap in the twin is "not seen". Every share is
given with its bounds, by things and zones drawn again. A step is asked about only where the lidar falls too, and what the
placing's doubt would make of it is said beside it. The ground's height and tilt as a whole are the placing's and are taken out.
What the laser struck five times and the twin sees empty stood there when it was flown: "changed since". A lone echo, or a
thing that stands 4 ft aside, is "changed or wrong: cannot tell which"; so is what the twin saw stand and the laser passed by,
but for a building or a solid low thing with the ground struck all through it, which was not there. (The AR walks are not asked:
they are of the captures' own month and cannot say what stood there at the flight.) One lot tunes nothing: section (d) is a finding for
the session that owns the file (the shade map's: public/shade), with the evidence said in words that can be sent.

PRIVATE: out.json (every finding with its place). The log says counts, inches, feet and shares, never a place, and nothing of
the lock box (fold 3) without --lockbox.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tune_clean as TC                                                       # noqa: E402
import tune_common as CO                                                      # noqa: E402
import tune_onmap as OM                                                       # noqa: E402
from tune_clean import FT, IN, SQ, fold_of, gmedian, in_square, square_key  # noqa: E402   (metres in a foot, in an inch)

BUILDING, TREE, SOLID_TREE, STRUCTURE, UNKNOWN = 1, 2, 3, 4, 5                # public/shade/structures.js
STAND = (0.4, 2.4)                                                            # the heights a person sees standing things at (scan/lib/locate.js BANDS)
BODY = (0.9, 1.3, 1.7, 2.1)                                                   # where a building's inside is asked of the air, m over the ground
SQFT = 10.7639
HEIGHTS = ((1.5, 5), (5, 8), (8, 15), (15, 30), (30, 999))                    # ft over the ground
SIDES = np.array([[1, 0], [-1, 0], [0, 1], [0, -1]])
MOST_DOUBT = 0.50                                                             # a placing less sure than this (20 in) judges no thing
T0 = time.time()
LINES, SEND = [], []


def say(s, send=False):
    """A line of the log (public: no place). send: kept as well for the session that owns the lidar's rules."""
    (SEND if send else []).append(s.strip())
    s = f"[{time.time() - T0:4.0f} s] {s}"[:890]
    LINES.append(s)
    print(s, flush=True)


def share(a, b):
    return f"{100 * a / b:.0f}%" if b else "-"


def inch(v, d=1):
    v = np.asarray(v, float)
    v = np.abs(v[np.isfinite(v)])
    return " / ".join(f"{np.percentile(v, p) / IN:.{d}f}" for p in (50, 80, 95)) + " in" if len(v) else "none"


def units(thing, xz):
    """The two codes `tune_common.sure` draws by: which thing (a building, a tree, a 15 ft tile; there is no walk in this), and which 8 m zone."""
    xz = np.asarray(xz, float).reshape(-1, 2)
    return np.asarray(thing, np.int64), CO.units("0", np.zeros(len(xz)), xz[:, 0], xz[:, 1])[1]


def middle(v, thing, xz, w=None):
    """The middle of v over things and zones, each (thing, zone) counting alike, with its bounds."""
    v = np.asarray(v, float)
    k = np.isfinite(v)
    if not k.any():
        return None
    s, z = units(np.asarray(thing)[k], np.asarray(xz).reshape(-1, 2)[k])
    w = CO.even(s, z, None if w is None else np.asarray(w, float)[k])
    return CO.sure(lambda q: CO.middle(v[k], q), s, z, w, n=200)


def said(s, unit="in", scale=1 / IN, d=1):
    if s is None:
        return "none"
    at, lo, hi = (float(np.ravel(s[k])[0]) * scale for k in ("at", "lo", "hi"))
    return f"{at:+.{d}f} {unit} ({f'{lo:+.{d}f} to {hi:+.{d}f}' if math.isfinite(lo + hi) else 'no bounds'}; {s['stretches']} things, {s['zones']} zones{'; THIN: cannot say' if s['thin'] else ''})"


def part_sure(there, of, thing, xz):
    """The share there / of over pieces, with its bounds by things and zones drawn again. ALL or NONE of few things is no certainty:
    with n of them the bound is no nearer than 3 / n. -> CO.sure's answer, or None"""
    there, of = np.asarray(there, float), np.asarray(of, float)
    t, z = units(thing, xz)
    u, i = np.unique(np.stack([t, z], 1), axis=0, return_inverse=True)
    T, S = np.bincount(i.ravel(), there, len(u)), np.bincount(i.ravel(), of, len(u))
    q = S > 0
    if not q.any():
        return None
    c = CO.sure(lambda w: CO.share(T[q] / S[q], w), u[q, 0], u[q, 1], S[q])
    few = 3 / max(3, c["stretches"])
    c["lo"], c["hi"] = max(0.0, min(float(c["lo"]), 1 - few) if c["at"] > 1 - 1e-9 else float(c["lo"])), min(1.0, max(float(c["hi"]), few) if c["at"] < 1e-9 else float(c["hi"]))
    return c


def held(r, gone=False):
    """A row's share there (or not there), with its bounds."""
    j = r["there"] + r["gone"]
    if not j:
        return "-"
    lo, hi = (r["lo"], r["hi"]) if not gone else (None if r["hi"] is None else 1 - r["hi"], None if r["lo"] is None else 1 - r["lo"])
    f = lambda v: f"{100 * min(1, max(0, v)):.0f}"
    return f"{share(r['gone' if gone else 'there'], j)}" + (f" ({f(lo)} to {f(hi)}; {r['things']} things, {r['zones']} zones{'; THIN: cannot say' if r['thin'] else ''})" if lo is not None else "")


def tag(s):
    """A number's own words for the table of constants: how sure it is."""
    return "nothing to say" if s is None else "THIN: too few things or zones" if s["thin"] else "said by the bounds"


# ------------------------------------------------------------------ the inputs

class Cells:
    """What tune-lidar.mjs wrote: the shade map's lidar model, column by column, row 0 the north, in the map's metres."""

    def __init__(self, d):
        p = os.path.join(d, "lc.json")
        if not os.path.exists(p):
            raise SystemExit("the cells dir holds no lc.json: run node scan/tools/tune-lidar.mjs cells first")
        self.j = j = json.load(open(p))
        self.d, self.w, self.h, self.x0, self.y1, self.cell, self.cellY = d, j["w"], j["h"], j["x0"], j["y1"], j["cell"], j["cellY"]
        self.area = self.cell * self.cellY
        P = np.fromfile(os.path.join(d, "lc-points.f32"), "<f4").astype(np.float64).reshape(-1, 8)
        if len(P) != j["points"] or not len(P):
            raise SystemExit("the lidar's points are not as many as lc.json says, or none")
        self.P = P
        for n, t in (("kind", "u1"), ("why", "u1"), ("top", "<f4"), ("roof", "<f4"), ("ground", "<f4"), ("low", "<f4"), ("above", "<u2"), ("split", "<u2"), ("down", "<u2"), ("firm", "<u2"), ("single", "<u2"), ("spread", "<f4"), ("crown", "<i4"), ("gsd", "<f4"), ("gn", "<u2"), ("again", "u1")):
            setattr(self, n, self.grid(f"lc-{n}.{ {'u1': 'u8', '<f4': 'f32', '<u2': 'u16', '<i4': 'i32'}[t]}", t))
        self.F = int(j["wallsF"])
        self.walls = np.fromfile(os.path.join(d, "lc-walls.u8"), "u1").reshape(self.h * self.F, self.w * self.F) > 0
        r, c = self.rc(P[:, :2])
        self.pr, self.pc = np.clip(r, 0, self.h - 1), np.clip(c, 0, self.w - 1)
        self.over = P[:, 2] - self.ground[self.pr, self.pc]
        self.up = (P[:, 4] != 2) & (self.over > 0.4)

    def grid(self, name, t="u1"):
        p = os.path.join(self.d, name)
        if not os.path.exists(p):
            raise SystemExit(f"STOPPED: the cells dir holds no {name}: run node scan/tools/tune-lidar.mjs cells again")
        a = np.fromfile(p, t)
        if a.size != self.w * self.h:
            raise SystemExit(f"{name} is not the size of the grid")
        return a.reshape(self.h, self.w).astype(np.float64 if t == "<f4" else np.int64)

    def rc(self, E):
        E = np.asarray(E, float)
        return np.floor((self.y1 - E[..., 1]) / self.cellY).astype(int), np.floor((E[..., 0] - self.x0) / self.cell).astype(int)

    def at(self, A, E, none=0):
        r, c = self.rc(E)
        ok = (r >= 0) & (c >= 0) & (r < self.h) & (c < self.w)
        return np.where(ok, A[np.clip(r, 0, self.h - 1), np.clip(c, 0, self.w - 1)], none)

    def mids(self):
        c, r = np.meshgrid(np.arange(self.w), np.arange(self.h))
        return np.stack([self.x0 + (c + 0.5) * self.cell, self.y1 - (r + 0.5) * self.cellY], -1)

    def between(self, A, E):
        """A grid read between its columns' middles, as lidar-built.mjs reads the ground for the walks."""
        fx, fy = (E[:, 0] - self.x0) / self.cell - 0.5, (self.y1 - E[:, 1]) / self.cellY - 0.5
        c0, r0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
        s = w = 0.0
        for dc in (0, 1):
            for dr in (0, 1):
                c, r, q = c0 + dc, r0 + dr, np.abs(1 - dc - (fx - c0)) * np.abs(1 - dr - (fy - r0))
                ok = (c >= 0) & (r >= 0) & (c < self.w) & (r < self.h)
                v = A[np.clip(r, 0, self.h - 1), np.clip(c, 0, self.w - 1)]
                ok &= np.isfinite(v)
                s, w = s + np.where(ok, np.nan_to_num(v) * q, 0), w + np.where(ok, q, 0)
        return np.where(w > 0.25, s / np.maximum(w, 1e-9), np.nan)


class Place:
    """The twin on the map. BY THE LIDAR (tune_onmap.py): each spot by the half of the walls and trunks that did not come from
    beside it. BY THE WALKS' PHOTOS (tune_tie.py, "by": "photos"): no wall or trunk placed it, so its one placing judges
    everything; its halves are the walks parted in two, and M may hold a size."""

    def __init__(self, path, C):
        J = json.load(open(path))
        if not J.get("ok"):
            raise SystemExit("STOPPED: the twin's place on the map is not settled (twin-map.json says so), so nothing of the lidar can be held against it.")
        m = lambda v: np.array(v, float).reshape(4, 4)
        self.sd, H, self.photos = J.get("sd", {}), J.get("halves") or [], J.get("by") == "photos"
        n = {k: len(C.T[a][b]) if a in C.T else 0 for k, a, b in (("faces", "f", "nu"), ("trunks", "t", "r"))}
        if any(i >= n[k] for q in H for k in n for i in q.get(k, [])) or not (C.T["g"]["judges"] & TC.BIT["placing"]).any():
            raise SystemExit("STOPPED: twin-map.json was not made from this clean twin (it names walls or trunks the clean twin has not, or no ground here could have placed it).")
        at, half = [], []
        for h, q in enumerate(H[:2] if not self.photos else []):
            at += [C.T["f"]["centre"][i][[0, 2]] for i in q["faces"]] + [C.T["t"]["foot"][i][[0, 2]] for i in q["trunks"]]
            half += [h] * (len(q["faces"]) + len(q["trunks"]))
        self.halves = [m(q["M"]) for q in H[:2]] if len(H) == 2 else []
        self.two = bool(self.halves) and len(set(half)) == 2
        self.M = [m(J["M"])] + (self.halves if self.two else [])
        self.size = float(np.cbrt(np.linalg.det(self.M[0][:3, :3])))
        if not 0.9 < self.size < 1.1:
            raise SystemExit("STOPPED: twin-map.json's M is no turn and shift (nor one with a size within a tenth of 1).")
        self.R, self.back = [M[:3, :3] / np.cbrt(np.linalg.det(M[:3, :3])) for M in self.M], [np.linalg.inv(M) for M in self.M]
        self.faces, self.trunks = ([{int(i): 2 - h for h in (0, 1) for i in H[h][k]} for k in ("faces", "trunks")] if self.two else ({}, {}))
        self.tree, self.half = (cKDTree(np.array(at)), np.array(half)) if self.two else (None, None)

    def which(self, xz):
        """Which placing judges a spot: 1 or 2, the half NOT made from the wall or trunk nearest it (0: there is one placing)."""
        xz = np.asarray(xz, float).reshape(-1, 2)
        return 2 - self.half[self.tree.query(xz, workers=-1)[1]] if self.two and len(xz) else np.zeros(len(xz), int)

    def to_map(self, P, w):
        P, w = np.asarray(P, float).reshape(-1, 3), np.broadcast_to(np.asarray(w), len(np.asarray(P).reshape(-1, 3)))
        out = np.empty(P.shape)
        for i, M in enumerate(self.M):
            out[w == i] = OM.laid(M, P[w == i])
        return out

    def to_twin(self, E, w=None):
        """-> the places in the twin's frame, and which placing was used"""
        E = np.asarray(E, float).reshape(-1, 3)
        w = self.which(OM.laid(self.back[0], E)[:, [0, 2]]) if w is None else np.broadcast_to(np.asarray(w), len(E))
        out = np.empty(E.shape)
        for i, B in enumerate(self.back):
            out[w == i] = OM.laid(B, E[w == i])
        return out, w

    def move(self, by, up=0.0):
        """Every place of the lidar's stands `by` (twin x, z, m) from where this placing put it, and the twin `up` higher on the map."""
        for M in self.M + (self.halves if not self.two else []):
            M[:3, 3] -= M[:3, :3] @ np.array([by[0], 0.0, by[1]]) - [0.0, 0.0, up]
        self.back = [np.linalg.inv(M) for M in self.M]

    def doubt(self, P):
        """How far the placing may be out across the ground at the places P (one standard deviation, m): what it says of itself,
        its turn at their far side, and half of what parts its two halves."""
        d = float(self.sd.get("shift_m", 0.15))
        if self.photos:                                                            # (tune_onmap.py's word holds the turn already)
            d = math.hypot(d, math.radians(float(self.sd.get("turn_deg", 0.3))) * np.percentile(np.hypot(*(P - np.median(P, 0))[:, [0, 2]].T), 80))
        if not math.isfinite(d):
            raise SystemExit("STOPPED: twin-map.json does not say how sure the placing is.")
        return max(d, OM.apart(*self.halves, P)[0] / 2) if self.halves else d


class Sight:
    """The two captures' word on the air, asked with the placing's doubt in mind: a place is EMPTY only when it and the places
    round it, out to R, are, and something STANDS there when two passes were stopped in any of them."""

    def __init__(self, paths, R):
        self.tmp = tempfile.mkdtemp()
        try:                                                                        # (tune_clean.Air calls a grid by its file's name)
            use = []
            for p, n in zip(paths, ("locked", "second")):
                if p != "-":
                    os.symlink(os.path.abspath(p), q := os.path.join(self.tmp, f"air-{n}.npz"))
                    use.append(q)
            self.air = TC.Air(use)
        finally:
            shutil.rmtree(self.tmp, ignore_errors=True)
        if not len(self.air):
            raise SystemExit("STOPPED: no air grid is fit to be used, so nothing could be said to be empty, or to stand.")
        self.R = R

    @staticmethod
    def round(R):
        """The places asked round a spot: rings 10 in apart at most out to R, four places on the inner ones, eight past 14 in."""
        return np.concatenate([np.zeros((1, 2))] + [r * (SIDES if r < 0.36 else np.r_[SIDES, np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]]) * math.sqrt(0.5)]) for r in R * np.arange(1, 1 + max(2, math.ceil(R / 0.25))) / max(2, math.ceil(R / 0.25))])

    def look(self, P, only=None, R=None):
        """-> 0 cannot say, 1 empty, 2 something stands, a place each"""
        P, O = np.asarray(P, float).reshape(-1, 3), self.round(self.R if R is None else R)
        most, empty = np.zeros(len(P), int), np.zeros(len(P), int)
        for o in O:
            _, h, e = self.air.at(P + [o[0], 0, o[1]], only)
            most, empty = np.maximum(most, h), empty + ((e > 0) & (h == 0))
        return np.where(most >= 2, 2, np.where((most == 0) & (empty >= 0.75 * len(O)), 1, 0))


class Book:
    """Every finding, with its place, kept for the private file; nothing of the lock box's unless it is what was asked for."""

    def __init__(self, box):
        self.box, self.finds, self.hid, self.rows, self.consts, self.short = box, [], 0, [], [], []

    def open(self, xz):
        xz = np.asarray(xz, float).reshape(-1, 2)
        return CO.open_only(xz[:, 0], xz[:, 1], self.box)

    def find(self, kind, way, what, why, at, on_map, **more):
        at = np.asarray(at, float)
        if not self.open(at[[0, 2]])[0]:
            self.hid += 1
            return
        self.finds.append(dict(id=len(self.finds) + 1, kind=kind, way=way, what=what, why=why, twin=[round(float(v), 2) for v in at], map=[round(float(v), 2) for v in np.ravel(on_map)[:3]],
                               zone=[int(v) for v in fold_of(at[:1], at[2:3])[0][0]], **more))

    def row(self, way, kind, there, gone, thing, xz, size=1.0, unit="things", more=""):
        """One line of the table. For each piece (none of the lock box's: the caller leaves them out): is it confirmed, is it
        refused (1 or 0, or a part of it), which thing it is of, where, and its size; what is neither was not seen. The share's
        bounds are by things and zones drawn again."""
        there, gone = np.asarray(there, float) * size, np.asarray(gone, float) * size
        n, a, b = float(np.sum(np.broadcast_to(size, there.shape))), float(there.sum()), float(gone.sum())
        r = dict(way=way, kind=kind, n=n, there=a, gone=b, unit=unit, more=more, lo=None, hi=None, thin=True)
        self.rows.append(r)
        if not n:
            say(f"    {kind}: none.")
            return r
        if a + b:
            c = part_sure(there, there + gone, thing, xz)
            r.update(lo=c["lo"], hi=c["hi"], thin=bool(c["thin"]), things=c["stretches"], zones=c["zones"])
        say(f"    {kind}: {n:,.0f} {unit}; not seen {share(n - a - b, n)}; of the {a + b:,.0f} it can speak of, there {held(r)}, not there {share(b, a + b)}{'; ' + more if more else ''}.")
        return r

    def constant(self, name, C, prefers, gain, sure, hurts, today=None, **more):
        c = C.j["constants"].get(name, dict(file="?", line=0, value="?"))
        self.consts.append(dict(name=name, file=c["file"], line=c["line"], today=c["value"] if today is None else today, prefers=prefers, gain=gain, sure=sure, hurts=hurts, **more))


class Lot:
    """Everything read once and laid together."""

    def __init__(self, clean, mapfile, airs, cells, box):
        self.C = C = TC.Clean(clean, box="lock box")                                   # (the whole twin says what stands where; the lock box is kept out of the COUNTS, by Book)
        for a, n in (("f", "walls"), ("g", "ground")):
            if a not in C.T:
                raise SystemExit(f"STOPPED: the clean twin holds no {n}")
        self.L, self.box, self.path = Cells(cells), box, clean
        self.at = Place(mapfile, C)
        G = C.T["g"]
        self.gk = np.flatnonzero((G["kind"] == TC.GROUND) & np.isin(G["prov"], (1, 2, 3)))
        gxz = np.stack([(G["ix"] + 0.5) * SQ, (G["iz"] + 0.5) * SQ], 1)
        ask = TC.ground_lookup(gxz[self.gk], G["y"][self.gk])
        n = G["passes"][self.gk] if "passes" in G else np.full(len(self.gk), 2)
        self.lawn = self.gk[n != 1]                                                             # (what one pass alone took for ground may be a floor seen through a door, or in a glass)
        self.gxz, self.ground_y = gxz, lambda q: ask(q) if len(q) else np.zeros(0)
        self.doubt = self.said_doubt = self.at.doubt(np.stack([gxz[self.gk, 0], G["y"][self.gk], gxz[self.gk, 1]], 1))
        self.see = Sight(airs, 0.20)
        # the lidar's returns in the twin's frame, once, and what the air says at each that stands over the ground
        L = self.L
        self.tw, self.pw = self.at.to_twin(L.P[:, :3])
        # do they stand where the video saw things stand? If they would by moving them all alike, and either half of the lot says so
        # of the other, they are moved, for this whole run; if the halves do not agree, it is only doubt
        self.off, self.slid = self.moved(), 0.0
        if self.off and self.off["far"] > max(2 * self.off["sd"], self.doubt):
            if self.off["agreed"]:
                self.slid = self.off["far"]
                self.at.move(self.off["at"])
                E = self.at.to_map(np.c_[gxz[self.gk, 0], G["y"][self.gk], gxz[self.gk, 1]], self.at.which(gxz[self.gk]))
                self.at.move([0.0, 0.0], float(np.nan_to_num(np.nanmedian(L.between(L.ground, E) - E[:, 2]))))             # (on a slope a move is a height too)
                self.tw, self.pw = self.at.to_twin(L.P[:, :3])
                self.doubt = max(self.doubt, self.off["sd"])
            else:
                self.doubt = self.off["far"]
        if self.doubt > MOST_DOUBT:
            how = "" if not self.off else f", {self.off['far'] / IN:.0f} by where the lidar stands best in what the video saw{'' if self.off['agreed'] else ', on which the two halves of the lot do not agree'}"
            raise SystemExit(f"STOPPED: the twin's place on the map may be out by {self.doubt / IN:.0f} in ({self.said_doubt / IN:.0f} by its own word{how}): over {MOST_DOUBT / IN:.0f} in nothing of the lidar can be held against it, thing by thing.")
        self.see.R = float(np.clip(1.6 * self.doubt + 0.04, 0.20, 0.90))                  # (1.6: the truth was up to that many times what a placing said of itself, on made-up lots; check of tune_onmap.py)
        self.eye = np.zeros(len(L.P), np.int8)
        k = np.flatnonzero(L.up)
        self.eye[k] = self.see.look(self.tw[k])                                          # 0 cannot say, 1 empty, 2 something stands,
        k = np.flatnonzero(self.eye == 1)                                               # 3 empty there, but something stands within 4 ft or on three sides: the rim of a thing, a gap in a bare crown
        self.stand, self.stand_over = self.standing()
        self.eye[k[self.beside(self.tw[k])]] = 3
        self.air = np.isin(self.eye, (1, 3))
        self.kind = L.kind[L.pr, L.pc]
        self.leafy = L.j.get("leaf") != "off"
        # the walls of the twin that are really there, foot by foot, and which way each looks
        F, c = C.T["f"], C.T["c"]
        self.real = (F["mark"] != TC.PHANTOM) & np.isin(F["prov"], (1, 2, 3))
        q = np.isin(c["state"], (TC.FACE, TC.NOJUDGE, TC.HIDDEN)) & self.real[c["face"]]
        self.wc = np.flatnonzero(q)
        f = c["face"][self.wc]
        low = F["centre"][f] - F["along"][f] * F["half_l"][f][:, None] - F["up"][f] * F["half_h"][f][:, None]
        self.wp, self.wf = low + ((c["cu"][self.wc] + 0.5) * SQ)[:, None] * F["along"][f] + ((c["cv"][self.wc] + 0.5) * SQ)[:, None] * F["up"][f], f
        self.wt = cKDTree(self.wp) if len(self.wp) else None
        T = C.T.get("t")
        self.tk = np.flatnonzero(np.isin(T["prov"], (1, 2, 3)) & (T["passes"] >= 2) & ~T["pole"].astype(bool)) if T is not None else np.zeros(0, int)
        self.tp = T["foot"][self.tk] + T["dir"][self.tk] / T["dir"][self.tk][:, 1:2] * 1.4 if len(self.tk) else np.zeros((0, 3))
        self.tt = cKDTree(self.tp[:, [0, 2]]) if len(self.tk) else None

    def moved(self, reach=1.0, step=0.125, most=40000):
        """WOULD THE LIDAR STAND BETTER IN WHAT THE VIDEO SAW, MOVED? Its returns 1.5 to 25 ft up, tried up to a yard off each way:
        at each, how many more fall where two passes were stopped than where the air was seen empty. -> dict(at: the best place,
        twin x and z; far: how far that is, m; sd: how far it wanders when the tiles are drawn again; agreed: found on either
        half of the tiles it serves the other half better than no move), or None where it cannot be told. Two numbers for the
        whole lot: no tree felled and no shed built can hide in them. It says nothing of whose fault it is, and is not claimed."""
        L = self.L
        k = np.flatnonzero(L.up & (L.over > 1.5 * FT) & (L.over < 25 * FT) & CO.open_only(self.tw[:, 0], self.tw[:, 2]))
        near = np.zeros(len(k), bool)                                                  # (only where somebody looked within a yard: asked of the spot alone, it would pick those that stand wrong)
        for a in reach * np.r_[np.zeros((1, 2)), SIDES / 2, SIDES]:
            t, h, _ = self.see.air.at(self.tw[k] + [a[0], 0, a[1]])
            near |= t + h > 0
        k = k[near]
        if len(k) < 200:
            return None
        k = np.random.default_rng(1).permutation(k)[:most]
        tile = np.unique(fold_of(self.tw[k, 0], self.tw[k, 2])[0], axis=0, return_inverse=True)[1].ravel()
        o = np.arange(-round(reach / step), round(reach / step) + 1) * step
        S = np.zeros((tile.max() + 1, len(o), len(o)))
        for i, a in enumerate(o):
            for j, b in enumerate(o):
                _, h, e = self.see.air.at(self.tw[k] + [a, 0, b])
                S[:, i, j] = np.bincount(tile, (h >= 2).astype(float) - ((e > 0) & (h == 0)), len(S))
        ball = np.hypot(*np.meshgrid(o, o, indexing="ij"))

        def best(w, all_=False):
            A = np.where(ball <= reach, ndimage.gaussian_filter(np.tensordot(w, S, 1), 1.0, mode="nearest"), -np.inf)
            i, j = np.unravel_index(np.argmax(A), A.shape)
            return A if all_ else np.array([o[i], o[j]])
        r = np.random.default_rng(2)
        one = np.ones(len(S))
        at, again = best(one), np.array([best(r.multinomial(len(S), one / len(S)).astype(float)) for _ in range(100)])
        sd = float(np.sqrt(np.mean(np.sum((again - at) ** 2, 1))))
        if sd >= 0.3:
            return None
        # either half of the tiles (those with the more to say shared out in turn), served by the other's answer
        half = np.zeros(len(S))
        half[np.argsort(-np.abs(S).sum((1, 2)))[::2]] = 1
        mid = len(o) // 2
        two, ok = [best(w) for w in (half, 1 - half)], True
        for w, v in ((half, two[1]), (1 - half, two[0])):
            A = best(w, True)
            ok &= bool(A[tuple(np.round(v / step).astype(int) + mid)] > A[mid, mid])
        return dict(at=at, far=float(np.hypot(*at)), sd=sd, agreed=ok and float(np.hypot(*(two[0] - two[1]))) < 0.35 and float(np.hypot(*at)) < 0.95 * reach)

    def standing(self):
        """Every 4 in cube two passes of one capture were stopped in, a foot or more over the ground. -> places, how high (m)"""
        P, H = [np.zeros((0, 3), np.float32)], [np.zeros(0, np.float32)]
        for o, c, _, h, _ in self.see.air.g:
            for x0 in range(0, len(h), 40):                                               # (a slab at a time: the whole grid's places would not fit)
                i = np.argwhere(h[x0:x0 + 40] >= 2)
                if not len(i):
                    continue
                p = o + (i + [x0, 0, 0] + 0.5) * c
                sq = np.floor(p[:, [0, 2]] / SQ).astype(np.int64)
                _, at, inv = np.unique(square_key(sq[:, 0], sq[:, 1]), return_index=True, return_inverse=True)
                up = p[:, 1] - self.ground_y((sq[at] + 0.5) * SQ)[inv.ravel()]
                k = (up > FT) & (up < 60 * FT)
                P.append(p[k].astype(np.float32)); H.append(up[k].astype(np.float32))
        return np.concatenate(P), np.concatenate(H)

    def beside(self, P, close=1.2, far=2.1, c=0.3):
        """Does something stand within 4 ft of each place, or on three sides of it within 7 ft (a gap in a bare crown)?"""
        P = np.asarray(P, float).reshape(-1, 3)
        if not len(P) or not len(self.stand):
            return np.zeros(len(P), bool)
        lo = np.minimum(P.min(0), self.stand.min(0)) - far - c
        dims = np.ceil((np.maximum(P.max(0), self.stand.max(0)) + far + c - lo) / c).astype(int)
        S = np.zeros(dims, bool)
        S[tuple(np.floor((self.stand - lo) / c).astype(int).T)] = True
        i = np.floor((P - lo) / c).astype(int)
        d = (ndimage.distance_transform_edt(~S) * c).astype(np.float32)
        near = d[tuple(i.T)] <= close
        sides = sum(np.any([d[i[:, 0] + n * a, i[:, 1], i[:, 2] + n * b] <= 1.5 * c for n in range(2, int(far / c) + 1)], 0).astype(int) for a, b in SIDES)
        return near | (sides >= 3)

    def near_wall(self, P, r):
        P = np.asarray(P, float).reshape(-1, 3)
        return np.isfinite(self.wt.query(P, distance_upper_bound=r, workers=-1)[0]) if self.wt is not None else np.zeros(len(P), bool)

    def near_trunk(self, P, r):
        P = np.asarray(P, float).reshape(-1, 3)
        return np.isfinite(self.tt.query(P[:, [0, 2]], distance_upper_bound=r, workers=-1)[0]) if self.tt is not None else np.zeros(len(P), bool)


def groups(xy, reach):
    """Places that join by steps of `reach` or less on the level. -> a number each"""
    n = len(xy)
    if not n:
        return np.zeros(0, int)
    p = cKDTree(xy).query_pairs(reach, output_type="ndarray")
    return connected_components(coo_matrix((np.ones(len(p)), (p[:, 0], p[:, 1])), shape=(n, n)), directed=False)[1]


def why_empty(D, idx):
    """The lidar's returns idx stand where the twin saw nothing. What says which it is: struck five times or more by the laser, a
    thing stood there when it was flown (a lone echo may be a bird or a twig); and is something standing a yard aside of it?"""
    n, split = len(idx), float((D.L.P[idx, 7] > 1).mean())
    aside = D.eye[idx] == 3
    if D.leafy and split >= 0.25:
        return "changed or wrong: cannot tell which", dict(returns=n, split=round(split, 2), why_so="flown in leaf, or on a day not known: a leaf is no twig")
    if n < 5:
        return "changed or wrong: cannot tell which", dict(returns=n, split=round(split, 2), why_so="under 5 echoes")
    if aside.mean() > 0.3:
        return "changed or wrong: cannot tell which", dict(returns=n, split=round(split, 2), why_so="something stands within 4 ft of it")
    return "changed since the flight", dict(returns=n, split=round(split, 2), why_so="struck %d times%s" % (n, ", its pulses split as a plant splits them" if split >= 0.25 else ""))


# ------------------------------------------------------------------ buildings

def buildings(D, B):
    """The buildings both ways: the lidar's roofs asked of the air, the twin's walls asked of the lidar's columns, the lidar's
    sides the clean twin has no wall for. -> the columns known to be a building and known not to be one (for section d)."""
    from tune_evidence import footprint, things_of
    L, see = D.L, D.see
    mid = L.mids()
    z = L.ground
    # which columns lie inside the twin's walls: 16 places a column
    o = (np.arange(4) + 0.5) / 4 - 0.5
    sub = (mid[:, :, None, None] + np.stack(np.meshgrid(o * L.cell, o * L.cellY, indexing="ij"), -1)[None, None]).reshape(-1, 2)
    X, _ = D.at.to_twin(np.c_[sub, np.repeat(z.ravel(), 16)])
    T = things_of(D.path)
    ins, _ = footprint(T["face"], T["cu"], T["cv"], T["of"], D.ground_y, X[:, [0, 2]])
    inside = ins.reshape(L.h, L.w, 16).mean(-1)
    here, _ = D.at.to_twin(np.c_[mid.reshape(-1, 2), z.ravel()])
    cxz = here[:, [0, 2]].reshape(L.h, L.w, 2)
    # the air inside each column, at a man's height
    body = np.zeros((L.h, L.w), np.int8)
    ask = np.argwhere((L.kind > 0) | (L.firm > 0) | (inside > 0))
    q5 = np.array([[0, 0], [0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]])
    P = np.concatenate([np.c_[mid[ask[:, 0], ask[:, 1]] + a, z[ask[:, 0], ask[:, 1]] + b] for a in q5 for b in BODY])
    P, _ = D.at.to_twin(P)
    _, h, e = see.air.at(P)
    h, e = h.reshape(20, -1), e.reshape(20, -1)
    body[ask[:, 0], ask[:, 1]] = np.where(h.max(0) >= 2, 2, np.where(((e > 0) & (h == 0)).mean(0) >= 0.6, 1, 0))
    # WHERE THE WALLS DO NOT CLOSE (a side nobody saw), "inside" spills into the yard: where the lawn was seen, or the air looked
    # through at a man's height, it is not known to be inside
    lawn = np.zeros((L.h, L.w), int)
    G = D.C.T["g"]
    r, c = L.rc(D.at.to_map(np.c_[D.gxz[D.lawn, 0], G["y"][D.lawn], D.gxz[D.lawn, 1]], D.at.which(D.gxz[D.lawn]))[:, :2])
    q = (r >= 0) & (c >= 0) & (r < L.h) & (c < L.w)
    np.add.at(lawn, (r[q], c[q]), 1)
    spilt = (inside > 0) & ((lawn * SQ * SQ >= 0.4 * L.area) | (body == 1))
    spill = spilt & (inside >= 0.5)
    inside = np.where(spilt, 0, inside)
    # and at its own returns over 2 m
    k = np.flatnonzero(L.up & (L.over > 2))
    col = L.pr[k] * L.w + L.pc[k]
    stand, clear = np.bincount(col, D.eye[k] == 2, L.w * L.h), np.bincount(col, D.air[k], L.w * L.h)
    roofeye = np.where(stand > 0, 2, np.where(clear >= np.maximum(1, 0.6 * np.bincount(col, minlength=L.w * L.h)), 1, 0)).reshape(L.h, L.w)
    # (the laser strikes a roof's top, the video its underside: over open air, does anything stand between a man's height and the roof?)
    k = np.argwhere((L.kind == BUILDING) & (body == 1) & (roofeye != 2))
    if len(k):
        r, c = k.T
        lid = np.clip(np.nan_to_num(np.where(np.isfinite(L.roof), L.roof, L.top)[r, c]), 2.2, 7.0)
        for t in np.linspace(0, 1, 24):
            P, _ = D.at.to_twin(np.concatenate([np.c_[mid[r, c] + a, z[r, c] + 2.1 + t * (lid - 2.1)] for a in q5]))
            roofeye[r, c] = np.where(see.air.at(P)[1].reshape(len(q5), -1).max(0) >= 2, 2, roofeye[r, c])
    call = (L.kind == BUILDING) | (L.kind == STRUCTURE)
    say("(a, b) THE BUILDINGS")
    roofs = ndimage.label(L.kind == BUILDING, np.ones((3, 3)))[0]
    # (a) the lidar's roofs, a column in from the edge (the edge itself stands past the walls)
    core = ndimage.binary_erosion(L.kind == BUILDING, np.ones((3, 3)))
    ok = B.open(cxz).reshape(L.h, L.w)
    n_core, n_all = np.bincount(roofs.ravel(), core.ravel()), np.bincount(roofs.ravel())
    n_gone = np.bincount(roofs.ravel(), ((body == 1) & (roofeye == 1) & (inside == 0)).ravel())
    core |= (roofs > 0) & ((n_core < 4) & (n_all >= 4) & (n_gone >= 0.5 * n_all))[roofs]                    # (a shed too small to have an inside, most of it empty air now: all of it)
    no_roof, porch = core & (body == 1) & (roofeye == 1) & (inside == 0), core & (body == 1) & (roofeye == 2) & (inside == 0)
    unsure = core & (body == 1) & (roofeye == 0) & (inside == 0)                           # (open air under it, the roof itself not seen: a porch, or a roof gone)
    there = core & ((inside > 0) | (body == 2)) & ~no_roof & ~porch
    f = lambda m: (m & ok).sum() * L.area * SQFT
    k = core & ok
    B.row("a", "the lidar's roofs, a yard in from their edges", (there | porch)[k], no_roof[k], roofs[k], cxz[k], L.area * SQFT, "sq ft", f"{f(porch):,.0f} sq ft of it a roof with OPEN AIR UNDER IT (a porch, a carport, or a room seen through its glass), which the model fills to the ground; {f(unsure):,.0f} more with open air under it whose roof itself the video did not see (counted as not seen)")
    for m, kind, what in ((no_roof, "roof", "the lidar has a roof here; the air was seen empty at its height and under it"), (porch, "roof open beneath", "open air from 3 to 7 ft up under it (posts; or a room seen through its glass)")):
        g, n = ndimage.label(m, np.ones((3, 3)))
        for i in range(1, n + 1):
            r, c = np.nonzero(g == i)
            if len(r) * L.area < (4 if kind != "roof" else 1.9):                              # (two columns a yard in from the edge are a shed 10 ft across)
                continue
            j = np.flatnonzero(L.up & (L.over > 2) & (g[L.pr, L.pc] == i))
            why, evd = why_empty(D, j) if kind == "roof" and len(j) else ("the rule: a roof is taken as solid to the ground", {})
            spot, on = np.median(cxz[r, c], 0), np.median(mid[r, c], 0)
            B.find(kind, "the lidar has it, the twin sees air" if kind == "roof" else "both, but different", what, why, [spot[0], float(D.ground_y(spot[None])[0]), spot[1]], [*on, float(np.median(z[r, c]))], sqft=round(len(r) * L.area * SQFT), **evd)
    # (b) the buildings the twin's walls close round
    g, n = ndimage.label(inside >= 0.5, np.ones((3, 3)))
    built, miss, since = [], [], np.zeros(g.shape, bool)
    for i in range(1, n + 1):
        m = g == i
        size = m.sum() * L.area
        if size < 4:
            g[m] = 0
            continue
        r, c = np.nonzero(m)
        at, on = np.median(cxz[r, c], 0), np.median(mid[r, c], 0)
        got = (call & m).sum() * L.area
        lost = m & ~call
        gate = gates(L, lost)
        n_ground, n_up = (L.down[m] > 0).mean(), (L.firm[m] > 0).mean()
        gone_since = n_ground > 0.5 and got < 0.3 * size                                      # (whatever hangs over it: a roof lets no pulse reach the ground inside its walls)
        hole = (L.firm[m] + L.down[m] == 0).mean() > 0.5
        since |= m & (gone_since or hole)
        why = "changed since the flight" if gone_since else "the lidar has a hole there (no return at all)" if hole else "the rule: " + "; ".join(f"{k} {v:.0f} sq ft" for k, v in sorted(gate.items(), key=lambda t: -t[1])[:3]) if lost.any() else ""
        b = dict(i=i, sqft=size * SQFT, called=got / size, gates=gate, since=gone_since, hole=hole, at=at, open=bool(B.open(at)[0]), returns=float((L.above[m]).sum() / max(size, 1e-9)), split=float(L.split[m].sum() / max(1, L.above[m].sum())), over=float(np.nanmedian(L.top[m]) if np.isfinite(L.top[m]).any() else np.nan), size=size)
        built.append(b)
        if lost.sum() * L.area >= max(2.0, 0.1 * size):
            B.find("building", "the twin saw it, the lidar model has not (all of) it", f"a building of {size * SQFT:.0f} sq ft by the twin's walls; the model calls {100 * got / size:.0f}% of it one", why, [at[0], float(D.ground_y(at[None])[0]), at[1]], [*on, float(np.median(z[r, c]))], sqft=round(size * SQFT), missed_sqft=round(lost.sum() * L.area * SQFT), gates={k: round(v) for k, v in gate.items()})
    k = [b for b in built if b["open"]]
    part = lambda v: np.array([0.0 if b["since"] or b["hole"] else v(b) for b in k])
    B.row("b", "ground inside the twin's own walls that the laser flew over", part(lambda b: b["called"]), part(lambda b: 1 - b["called"]), [b["i"] for b in k], np.array([b["at"] for b in k]).reshape(-1, 2), np.array([b["sqft"] for b in k]), "sq ft",
          "\"there\" is: the lidar's model calls it a building or a low structure" + (f"; {f(spill):,.0f} sq ft more lie within walls that do not close (lawn or open air was seen there) and are not asked" if f(spill) >= 1 else ""))
    seen = sorted((b for b in built if b["open"]), key=lambda b: (-(1 - b["called"]) * b["sqft"] if b["gates"] else 0, -b["sqft"]))
    for i, b in enumerate(seen):
        b["name"] = chr(65 + i) if i < 26 else str(i + 1)
        if not b["gates"]:
            continue
        if i < 8:
            say(f"      building {b['name']}, {b['sqft']:,.0f} sq ft inside its walls: the model calls {100 * b['called']:.0f}% of it built; {b['returns']:.1f} returns over 2 m a square metre, {100 * b['split']:.0f}% of them of split pulses. " + ("NOT THERE WHEN IT WAS FLOWN: the laser reached the ground all over it" if b["since"] else "A HOLE IN THE LIDAR: no return at all" if b["hole"] else "What it misses, by the test each column failed: " + ", ".join(f"{k} {v:,.0f} sq ft" for k, v in sorted(b["gates"].items(), key=lambda t: -t[1])[:4])) + ".", True)
        if not b["since"] and not b["hole"] and b["called"] < 0.7:
            miss.append(b)
    whole = [b for b in seen if not b["gates"]]
    if whole:
        say(f"      {len(whole)} more, of {min(b['sqft'] for b in whole):,.0f} to {max(b['sqft'] for b in whole):,.0f} sq ft: nothing missed.")
    for kd, name in ((STRUCTURE, "the lidar's low structures"), (UNKNOWN, "what the rule could not name (unknown; lidar-built.mjs leaves it out of what the walks are given)")):
        k = np.flatnonzero(L.up & (D.kind == kd))
        col = L.pr[k] * L.w + L.pc[k]
        st, cl, al = (np.bincount(col, v, L.w * L.h).reshape(L.h, L.w) for v in (D.eye[k] == 2, D.air[k], np.ones(len(k))))
        m = L.kind == kd
        st, cl = m & ((st > 0) | (inside >= 0.5)), m & (st == 0) & (inside < 0.5) & (cl >= np.maximum(1, 0.6 * al))
        k = m & ok
        B.row("a", name, st[k], cl[k], ndimage.label(m, np.ones((3, 3)))[0][k], cxz[k], L.area * SQFT, "sq ft", f"{f(m & (inside >= 0.5)):,.0f} sq ft of it is inside a building's walls" if kd == UNKNOWN else "")
    walls_behind(D, B, inside)
    twin_gaps(D, B, mid, z)
    # what is known, for the trials of the rule's numbers: yes inside the walls; no at a trunk clear of every wall, and where what
    # the laser struck stands to this day over open air and is no flat piece of a roof: a crown. (What it struck and the video sees
    # no more, a shed gone since, says nothing of the rule.)
    far = ~D.near_wall(here + [0, 1.4, 0], 2.0).reshape(L.h, L.w)
    flat = C["c"] if (C := D.C.T.get("p")) is not None and len(C["c"]) else None
    crown = far & (body == 1) & (roofeye == 2)
    if flat is not None:
        crown &= cKDTree(flat[:, [0, 2]]).query(here[:, [0, 2]])[0].reshape(L.h, L.w) > 1.0
    trunk = D.near_trunk(here, 0.6).reshape(L.h, L.w) & ~D.near_wall(here + [0, 1.4, 0], 1.5).reshape(L.h, L.w)
    yes, nay = (inside >= 0.5) & ~since & (g > 0), (inside == 0) & ~spill & (crown | trunk)
    for b in built:                                                                        # (a building is one thing, of the tile its middle lies in)
        cxz[(g == b["i"]) & yes] = b["at"]
    return dict(yes=yes, no=nay, thing=np.where(yes, g, -1), xz=cxz, built=built, miss=miss)


def gates(L, m):
    """Which test of structures.js each missed column failed, sq ft of each."""
    out, c, left = {}, L.j["constants"], m.copy()

    def take(k, name):
        nonlocal left
        k = k & left
        if k.any():
            out[name] = float(k.sum() * L.area * SQFT)
        left = left & ~k
    take((L.firm == 0) & (L.down == 0), "no return at all")
    take(L.why == 5, "a quarter of the patch's pulses split (why 5)")
    take(L.why == 6, "a patch under 4 m2 (why 6)")
    take(L.why == 7, "a small patch with a rough top (why 7)")
    take(L.above == 0, "nothing over 2 m came back")
    take(L.above < c["FLAT_MIN_RETURNS"]["value"], f"under {c['FLAT_MIN_RETURNS']['value']:.0f} returns over 2 m")
    take(L.spread >= c["FLAT_SPREAD_M"]["value"], f"returns spread {c['FLAT_SPREAD_M']['value']} m or more")
    take(L.down > 0, "a last echo on the ground")
    take(left, "another test")
    return out


def tall_walls(D):
    """The faces that may be a building's side: real, two passes, 5 ft or more over the ground, 3 ft or more long, no other face
    looking the other way close behind (a fence), and no open air or lawn behind (a fence, a low wall, a bank's). -> ids"""
    F, out = D.C.T["f"], []
    seen = np.bincount(D.wf, minlength=len(F["nu"]))
    top = np.full(len(F["nu"]), -np.inf)
    np.maximum.at(top, D.wf, D.wp[:, 1] + SQ / 2)
    gy = D.ground_y(F["centre"][:, [0, 2]] + F["normal"][:, [0, 2]] * 0.5)
    k = D.real & (F["passes"] >= 2) & (F["mark"] == TC.OK) & (2 * F["half_l"] >= 3 * FT) & (np.abs(F["normal"][:, 1]) < 0.3) & (seen > 3) & (top - gy > 5 * FT)
    near = cKDTree(D.gxz[D.lawn])
    for i in np.flatnonzero(k):
        u = np.arange(0.5, F["nu"][i]) * SQ - F["half_l"][i]
        u = u[2:-2] if len(u) >= 8 else u                                                      # (behind a wall's very ends lies what is round the corner)
        back = F["centre"][i] + u[:, None] * F["along"][i] - F["normal"][i] * 1.0
        g = D.ground_y(back[:, [0, 2]])
        d = near.query(back[:, [0, 2]])[0]
        lawn = (d < 0.25) & (np.abs(g - gy[i]) < 0.8 * (top[i] - gy[i]))
        P = np.concatenate([np.c_[back[:, 0], np.full(len(back), gy[i] + a), back[:, 2]] for a in (1.0, 1.5)])
        air = (D.see.look(P, R=0.1).reshape(2, -1) == 1).any(0)
        other = np.zeros(len(u), bool)
        for j in np.flatnonzero(D.real & (F["normal"] @ F["normal"][i] < -0.9)):
            v = (F["centre"][j] - back - F["normal"][i] * 1.0) @ F["normal"][i]
            a = (back - F["centre"][j]) @ F["along"][j]
            other |= (v < 0.02) & (v > -0.45) & (np.abs(a) < F["half_l"][j])
        if (lawn | air | other).mean() < 0.3:
            out.append(i)
    return np.array(out, int), top, gy


def walls_behind(D, B, inside):
    """(b) Every building wall the twin saw: does the lidar's model hold anything built just behind it?"""
    F, L = D.C.T["f"], D.L
    ids, top, gy = tall_walls(D)
    D.tall = ids
    kd, rows, loose = cKDTree(L.P[:, :2]), [], []
    for i in ids:
        w = D.at.faces.get(int(i), int(D.at.which(F["centre"][i][[0, 2]])[0]))
        u = np.arange(0.5, F["nu"][i]) * SQ - F["half_l"][i]
        q = [D.at.to_map(F["centre"][i] + u[:, None] * F["along"][i] - F["normal"][i] * a, w) for a in (0.5, 1.0)]
        has = np.any([np.isin(L.at(L.kind, p), (BUILDING, STRUCTURE)) for p in q], 0)
        n = [np.array(v, int) for v in kd.query_ball_point(q[1][:, :2], 0.7)]
        up, down = np.array([(L.over[v] > 1).sum() for v in n]), np.array([(L.over[v] < 0.4).sum() for v in n])
        since = ~has & (up == 0) & (down >= 2)
        rows.append((len(u), has.sum(), since.sum()))
        if has.mean() < 0.5 and np.mean([L.at(inside, p) > 0.3 for p in q]) < 0.5:              # (a wall no closed building was made of)
            c = F["centre"][i]
            why = "changed since the flight" if since.mean() > 0.6 else "the lidar has a hole there (no return at all)" if (up + down == 0).mean() > 0.6 else "the rule: the returns are there, called something else"
            loose.append(("wall", "the twin saw it, the lidar model has not", f"a wall {2 * F['half_l'][i] / FT:.0f} ft long with nothing built of the lidar's behind it", why, [c[0], float(gy[i]), c[2]], D.at.to_map(c, w)[0]))
    n, got, since = np.array(rows, float).T if rows else np.zeros((3, 0))
    ok = B.open(F["centre"][ids][:, [0, 2]]) if len(ids) else np.zeros(0, bool)
    B.row("b", "building walls the twin saw, by their length", (got / np.maximum(n, 1))[ok], ((n - got - since) / np.maximum(n, 1))[ok], ids[ok], F["centre"][ids][:, [0, 2]][ok], n[ok], "ft", f"\"there\" is: the lidar's model holds something built within a yard behind the wall; {since[ok].sum():.0f} ft more (counted as not seen) stand where the laser had reached the ground: built since")
    for x in loose:
        B.find(*x)


def twin_gaps(D, B, mid, z):
    """The third way: the lidar's own building sides, and whether the clean twin has a wall there."""
    L, F = D.L, D.C.T["f"]
    b = L.kind == BUILDING
    lab, n = ndimage.label(b, np.ones((3, 3)))
    big = np.isin(lab, np.flatnonzero(np.bincount(lab.ravel()) * L.area >= 10)[1:])
    # (the way a side looks is the outline's as a whole: a column's own side is a stair's tread or its riser)
    gr, gc = np.gradient(ndimage.gaussian_filter(big.astype(float), 1.5))
    E, N, own = [], [], []
    for dr, dc, v in ((-1, 0, (0, 1)), (1, 0, (0, -1)), (0, -1, (-1, 0)), (0, 1, (1, 0))):
        q = np.roll(b, (-dr, -dc), (0, 1))
        r, c = np.nonzero(big & ~q)
        E.append(np.c_[mid[r, c] + 0.5 * np.array(v) * [L.cell, L.cellY], z[r, c]]); N.append(np.c_[-gc[r, c], gr[r, c]]); own.append(lab[r, c])
    E, N, own = np.concatenate(E), np.concatenate(N), np.concatenate(own)
    if not len(E):
        return say("    the lidar's model holds no building to look for the walls of.")
    N /= np.maximum(np.hypot(*N.T), 1e-6)[:, None]
    P, w = D.at.to_twin(E)
    ok = B.open(P[:, [0, 2]])
    way = np.empty((len(N), 3))
    for i, M in enumerate(D.at.M):
        way[w == i] = np.c_[N, np.zeros(len(N))][w == i] @ D.at.R[i]
    wall = np.zeros(len(P), bool)
    if D.wt is not None:                                                                # a real wall from a yard and a half in to 1 ft out of the roof's edge, looking the same way (within 50 deg)
        T = cKDTree(D.wp[:, [0, 2]])
        for i, near in enumerate(T.query_ball_point(P[:, [0, 2]] - 0.6 * way[:, [0, 2]], 1.0)):
            wall[i] = len(near) > 0 and (F["normal"][D.wf[near]] @ way[i] > 0.64).any()
    y = D.ground_y(P[:, [0, 2]])
    y = np.where(np.isfinite(y), y, P[:, 1])
    Q = np.concatenate([np.c_[P[:, 0] - a * way[:, 0], y + h, P[:, 2] - a * way[:, 2]] for a in (0.0, 0.4, 0.8, 1.2) for h in (1.0, 1.5, 2.0)])
    v = D.see.look(Q, R=0.15).reshape(12, -1)
    stop, clear = (v == 2).any(0) & ~wall, (v == 1).mean(0) >= 0.6
    clear &= ~wall & ~stop
    f = lambda m: (m & ok).sum() * L.cell / FT
    say(f"    AND WHAT THE LIDAR SAYS IS MISSING FROM THE TWIN: of {f(np.ones(len(P), bool)):,.0f} ft of the lidar's building sides the clean twin has a wall at {share(f(wall), f(wall | True))}; its depth was stopped there but no wall was named at {share(f(stop), f(wall | True))}; seen open at {share(f(clear), f(wall | True))}; never looked at, {share(f(~wall & ~stop & ~clear), f(wall | True))}.")
    B.rows.append(dict(way="twin", kind="the lidar's building sides", n=f(wall | True), there=f(wall), gone=f(clear), stopped_not_named=f(stop), unit="ft"))
    for m in np.unique(own):
        k = np.flatnonzero((own == m) & stop)
        if len(k) >= 3:
            B.find("building side", "the lidar has it, the twin's depth stopped there, the clean twin has no wall", f"{len(k) * L.cell / FT:.0f} ft of a building's side", "the twin: a wall it could have named", np.median(P[k], 0), np.median(E[k], 0))


# ------------------------------------------------------------------ roof edges, walls under them, gutters

def edge_of(mask, x0, y1, cell, cellY, c, n, a, half):
    """How far out from a wall's line (c, looking along n, running along a) a mask of built cells ends, the middle along it, m."""
    u, s = np.arange(-half + 0.15, half - 0.14, 0.2), np.arange(-1.6, 2.6, 0.05)
    P = c + u[:, None, None] * a + s[None, :, None] * n
    q, r = np.floor((P[..., 0] - x0) / cell).astype(int), np.floor((y1 - P[..., 1]) / cellY).astype(int)
    ok = (q >= 0) & (r >= 0) & (r < mask.shape[0]) & (q < mask.shape[1])
    V = np.where(ok, mask[np.clip(r, 0, mask.shape[0] - 1), np.clip(q, 0, mask.shape[1] - 1)], False)
    out = np.full(len(u), np.nan)
    for i, v in enumerate(V):
        j = np.flatnonzero(v & (s <= 0.2))
        if not len(j):
            continue
        e = np.flatnonzero(~v[j[-1]:])                                                    # (from the built cell nearest the wall's line outward)
        if len(e):
            out[i] = s[j[-1] + e[0]] - 0.025
    return float(np.nanmedian(out)) if len(out) and np.isfinite(out).mean() >= 0.5 else np.nan


def edges(D, B):
    """(c) How far the lidar's roof reaches past the walls, its columns' edge, and where the shade map's rule then draws the
    walls: each by a building's two OPPOSITE sides, half the sum, so that no shift of the placing is in it."""
    L, C = D.L, D.C
    T, K = OM.Twin(D.path), OM.Lidar(L.P[:, :6].copy())
    F, ev = T.f, C.T.get("e")
    tall = set(D.tall.tolist())
    rows = []
    for i in range(len(F["id"])):
        if int(F["id"][i]) not in tall:
            continue
        w = D.at.faces.get(int(F["id"][i]), int(D.at.which(F["centre"][i][[0, 2]])[0]))
        M = D.at.M[w]
        n, a = M[:3, :3] @ F["normal"][i], M[:3, :3] @ F["along"][i]
        n, a, c = n[:2] / np.hypot(*n[:2]), a[:2] / np.hypot(*a[:2]), OM.laid(M, F["centre"][i][None])[0]
        e = OM.roof_edge(K, M, F, i, T.top[i])
        g = np.nan
        if ev is not None:
            k = (ev["face"] == F["id"][i]) & ((ev["judges"] & TC.BIT["eave_place"]) > 0)
            g = float(np.average(ev["over"][k], weights=np.linalg.norm((ev["b"] - ev["a"])[k], axis=1))) if k.any() else np.nan
        rows.append(dict(b=OM.building_of(T, K, M, i), n=n, W=2 * F["half_l"][i], kind=e[3] if e else "", ret=e[0] if e else np.nan, gutter=g, xz=F["centre"][i][[0, 2]],
                         mask=edge_of(L.kind == BUILDING, L.x0, L.y1, L.cell, L.cellY, c[:2], n, a, F["half_l"][i]), drawn=edge_of(L.walls, L.x0, L.y1, L.cell / L.F, L.cellY / L.F, c[:2], n, a, F["half_l"][i])))
    pairs, done = [], set()
    for x, r in enumerate(rows):
        if x in done:
            continue
        side = [[y for y, q in enumerate(rows) if q["b"] == r["b"] and q["n"] @ (s * r["n"]) > 0.985] for s in (1, -1)]
        done |= set(side[0]) | set(side[1])
        p = dict(b=r["b"], xz=np.mean([rows[y]["xz"] for y in side[0] + side[1]], 0), faces=len(side[0] + side[1]))
        for m in ("ret", "mask", "drawn", "gutter"):
            v = [[(rows[y][m], rows[y]["W"]) for y in s if np.isfinite(rows[y][m]) and -0.8 < rows[y][m] < 1.8 and (m != "ret" or rows[y]["kind"] == (r["kind"] or rows[y]["kind"]))] for s in side]
            v = [np.average([q[0] for q in s], weights=[q[1] for q in s]) if s else np.nan for s in v]
            p[m], p[m + "_left"] = (v[0] + v[1]) / 2, (v[0] - v[1]) / 2
        pairs.append(p)
    ok = [p for p in pairs if B.open(p["xz"])[0]]
    say(f"(c) ROOF EDGES AND THE WALLS UNDER THEM: {sum(bool(B.open(r['xz'])[0]) for r in rows)} of the twin's building walls stand under or beside a lidar roof; {sum(np.isfinite(p['mask']) for p in ok)} pairs of opposite sides (only these say how far a roof reaches: one side alone may be the placing's shift).")
    get = lambda m: middle([p[m] for p in ok], [p["b"] for p in ok], [p["xz"] for p in ok]) if ok else None
    S = {m: get(m) for m in ("ret", "mask", "drawn", "gutter")}
    seen = [r for r in rows if B.open(r["xz"])[0]]
    S["bias"] = middle([r["mask"] - r["ret"] for r in seen], [r["b"] for r in seen], [r["xz"] for r in seen]) if seen else None                  # (both of the lidar's, over one wall: no shift is in it, so every side speaks)
    S["over_gutter"] = middle([p["ret"] - p["gutter"] for p in ok], [p["b"] for p in ok], [p["xz"] for p in ok]) if ok else None
    core = ndimage.binary_erosion(L.kind == BUILDING, np.ones((3, 3)))
    struck = float(np.median(L.above[core]) / L.area) if core.any() else 0.0
    wide = f", and a building by its columns is {2 * float(np.ravel(S['mask']['at'])[0]) / FT:.1f} ft wider than its walls" if S["mask"] else ""
    say(f"    the roof reaches past the wall, by its own returns: {said(S['ret'], 'ft', 1 / FT)}; by its 1 m columns: {said(S['mask'], 'ft', 1 / FT)}; so the columns draw the edge {said(S['bias'])} farther out than the returns{wide}. (Roofs here were struck {struck:.0f} times a square metre: the denser the flight, the farther out its columns' edge.)", True)
    say(f"    the gutters the video saw stand out from the wall: {said(S['gutter'], 'ft', 1 / FT)}; the lidar's returns end past them by {said(S['over_gutter'])}.")
    say(f"    THE WALLS AS THE SHADE MAP'S RULE DRAWS THEM (wallsOf, {L.j['constants']['WALL_INSET_M']['value']} m in from the columns' edge) stand out from the true walls by {said(S['drawn'])}.", True)
    # and every side, seen from both ways round the house or not: ONE SHIFT of the whole lot, told by the sides that face different
    # ways (its roofs' reach a number each, eaves and gable ends apart), is taken out of each. Where the sides cannot tell it: nothing
    one = one_shift(rows)
    if one is None:
        say("    By every side seen: cannot say; the walls do not face enough ways to tell the lot's one shift from the roofs' reach.")
    else:
        q = [r for r in one if B.open(r["xz"])[0]]
        S1 = {m: middle([r[m] for r in q], [r["b"] for r in q], [r["xz"] for r in q]) if q else None for m in ("ret", "mask", "drawn")}
        S.update({"one_" + m: v for m, v in S1.items()})
        say(f"    By EVERY SIDE SEEN, {len(q)}, one shift of the whole lot told by their facing different ways and taken out (good to {one[0]['sure'] / IN:.0f} in): the roof reaches {said(S1['ret'], 'ft', 1 / FT)} past the wall by its returns, {said(S1['mask'], 'ft', 1 / FT)} by its columns; the rule's walls stand {said(S1['drawn'])} out from the true ones.", True)
    left = np.array([p["drawn_left"] for p in ok], float)
    if np.isfinite(left).any():
        say(f"    (what is left between the two sides, {inch(left)}, is the placing's own shift and the lidar's together: NOT a finding.)")
    for p in pairs:
        if np.isfinite(p["drawn"]) and abs(p["drawn"]) > 10 * IN:                   # (half a column is 20 in: less than half of that is the columns' own rounding)
            B.find("walls under a roof", "both, but different", f"the rule draws this building's opposite walls {p['drawn'] / IN:+.0f} in out from the true ones", "the rule: " + (f"its 1 m columns end {(p['mask'] - p['ret']) / IN:.0f} in past the roof's own returns, which reach {p['ret'] / FT:.1f} ft past the walls, and " if np.isfinite(p["ret"] + p["mask"]) else "") + "one inset is taken off every roof", [p["xz"][0], float(D.ground_y(p["xz"][None])[0]), p["xz"][1]], D.at.to_map([p["xz"][0], 0, p["xz"][1]], 0)[0], overhang_ft=round(p["ret"] / FT, 1) if np.isfinite(p["ret"]) else None)
    B.rows.append(dict(way="c", kind="roof edges and walls", n=len(ok), **{m: None if v is None else float(np.ravel(v["at"])[0]) for m, v in S.items()}, thin=bool(S["drawn"] is None or S["drawn"]["thin"])))
    # the inset each building asks for, and whether the others' would have served it better than today's
    now = float(L.j["constants"]["WALL_INSET_M"]["value"])
    best = [(p["b"], now + p["drawn"], p["xz"]) for p in pairs if np.isfinite(p["drawn"])]
    if len({x[0] for x in best}) < 2 and one is not None:                                      # (one number a building, of the sides it has)
        best = [(b, now + float(np.median([r["drawn"] for r in one if r["b"] == b and np.isfinite(r["drawn"])])), np.mean([r["xz"] for r in one if r["b"] == b], 0)) for b in sorted({r["b"] for r in one if np.isfinite(r["drawn"])})]
    judge = [x for x in best if B.open(x[2])[0]]
    fit = [x for x in best if CO.open_only(x[2][:1], x[2][1:])[0]]
    if judge and len({x[0] for x in fit}) >= 2:
        d = []
        for b, want, xz in judge:
            o = [x[1] for x in fit if x[0] != b]
            if o:
                d.append((abs(want - now) - abs(want - np.median(o)), b, xz))
        s = middle([x[0] for x in d], [x[1] for x in d], [x[2] for x in d]) if d else None
        gain = f"walls nearer the true ones by {said(s)} when each building is given the others' number"
    else:
        s, gain = None, "one building only (or none): nothing to try it on"
    want = middle([x[1] for x in fit], [x[0] for x in fit], [x[2] for x in fit]) if fit else None
    here = None if want is None else round(max(0.0, float(np.ravel(want["at"])[0])), 2)
    B.constant("WALL_INSET_M", L, here if s else None, gain if s or here is None else f"{gain}; {here} m would suit that one", tag(s) if s else "CANNOT SAY: fewer than two buildings whose sides tell it",
               "every lot whose eaves are deeper or shallower than this one's, or whose flight is denser (more of the edge's columns are called roof then); the AR's match and the water map read the same number", here=here)
    a, b, how = (S["one_ret"], S["one_drawn"], "every side seen, one shift taken out") if S.get("one_drawn") is not None else (S["ret"], S["drawn"], "opposite sides")
    B.short.append(f"the lidar's roofs reach {said(a, 'ft', 1 / FT)} past the walls by their returns, and the walls the shade map's rule draws stand {said(b)} out from the true ones (by {how})." if b is not None else "how far the lidar's roofs reach past the walls: CANNOT SAY, the walls seen do not face enough ways.")
    heights(D, B)
    return S


def one_shift(rows):
    """THE WHOLE LOT'S ONE SHIFT out of every side: a side reads its roof's reach and as much of the shift as lies along the way it
    looks. One reach a building and kind of edge (eave, gable end), two numbers of shift, least squares, a stray side outvoted; from
    the open folds' walls. -> the rows with the shift taken out of ret, mask and drawn (and `sure`, how well it is known, m), or
    None where the sides cannot tell it to 5 in."""
    use = [r for r in rows if np.isfinite(r["ret"]) and -0.8 < r["ret"] < 1.8]
    fit = [r for r in use if CO.open_only(r["xz"][:1], r["xz"][1:])[0]]
    roofs = sorted({(r["b"], r["kind"]) for r in fit})
    if len(fit) < len(roofs) + 3:
        return None
    A = np.array([[*r["n"], *(float((r["b"], r["kind"]) == k) for k in roofs)] for r in fit])
    y, w = np.array([r["ret"] for r in fit]), np.ones(len(fit))
    if np.linalg.matrix_rank(A, tol=1e-3) < A.shape[1]:
        return None
    for _ in range(10):
        x = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        e = y - A @ x
        w = 1 / np.sqrt(np.maximum(1, np.abs(e) / 0.08))
    sd = max(0.05, float(np.sqrt(np.sum((w * e) ** 2) / (len(fit) - A.shape[1])))) * float(np.sqrt(np.linalg.eigvalsh(np.linalg.inv((A * w[:, None]).T @ (A * w[:, None]))[:2, :2]).max()))
    if sd > 5 * IN:
        return None
    return [dict(r, sure=sd, **{m: r[m] - float(r["n"] @ x[:2]) for m in ("ret", "mask", "drawn")}) for r in use]


def heights(D, B):
    """(c) The lidar's roof over each gutter the video saw, by its returns; and a column's own height, roof and highest return."""
    L, ev = D.L, D.C.T.get("e")
    if ev is None:
        return say("    GUTTER HEIGHTS: the clean twin holds no gutters.")
    kd, got = cKDTree(L.P[:, :2]), []
    for i in np.flatnonzero((ev["judges"] & TC.BIT["eave_height"]) > 0):
        m = 0.5 * (ev["a"][i] + ev["b"][i])
        w = D.at.faces.get(int(ev["face"][i]), int(D.at.which(m[[0, 2]])[0]))
        a, b = D.at.to_map([ev["a"][i], ev["b"][i]], w)
        n = (D.at.M[w][:3, :3] @ ev["normal"][i])[:2]
        n, al, half = n / np.hypot(*n), (b - a)[:2] / np.hypot(*(b - a)[:2]), np.hypot(*(b - a)[:2]) / 2
        c = 0.5 * (a + b)
        k = np.array(kd.query_ball_point(c[:2], half + 1.5), int)
        if not len(k):
            continue
        v = L.P[k, :2] - c[:2]
        u, o, z = v @ al, -(v @ n), L.P[k, 2]
        q = (np.abs(u) < half) & (o > -0.15) & (o < 1.4) & (D.kind[k] == BUILDING) & (L.over[k] > 1.8) & (np.abs(z - c[2] - 0.4 * o) < 1.2)
        if q.sum() < 6:
            continue
        x = np.array([np.median(z[q]), 0.0])
        A = np.stack([np.ones(q.sum()), o[q]], 1)
        for _ in range(12):                                                            # (held to the lower side: a tree may hang over the edge)
            e = z[q] - A @ x
            r = np.where(e > 0, 1 / np.maximum(1, e / 0.03), 1 / np.maximum(1, -e / 0.10))
            x = np.linalg.lstsq(A * r[:, None], z[q] * r, rcond=None)[0]
        # the columns whose middle lies just inside the gutter: how high the model says their roof stands, and their highest return
        rr, cc = L.rc(c[:2] + np.arange(-half + 0.2, half - 0.1, 0.5)[:, None] * al - n * 0.6)
        g = (rr >= 0) & (cc >= 0) & (rr < L.h) & (cc < L.w)
        rr, cc = rr[g], cc[g]
        mid = np.stack([L.x0 + (cc + 0.5) * L.cell, L.y1 - (rr + 0.5) * L.cellY], 1)
        g = L.kind[rr, cc] == BUILDING
        plane = x[0] + x[1] * np.clip(-((mid - c[:2]) @ n), 0, 2)
        over = (L.ground[rr, cc] + L.roof[rr, cc] - plane)[g]
        got.append(dict(b=int(ev["face"][i]), xz=m[[0, 2]], d=float(x[0] - c[2]), cols=len(over), high=int((over > 0.9).sum()), by=float(np.max(over)) if len(over) else 0.0, why=L.why[rr, cc][g][over > 0.9].tolist(), roof=float(np.nanmedian((L.ground[rr, cc] + L.roof[rr, cc] - plane)[g])) if g.any() else np.nan, tree=float(np.nanmax((L.top[rr, cc] - L.roof[rr, cc])[g])) if g.any() and np.isfinite(L.roof[rr, cc][g]).any() else np.nan, n=int(q.sum())))
    got = [x for x in got if B.open(x["xz"])[0]]
    if not got:
        return say("    GUTTER HEIGHTS: no gutter that may judge a height has six of the lidar's roof returns over it.")
    f = lambda k: middle([x[k] for x in got], [x["b"] for x in got], [x["xz"] for x in got])
    tree = np.array([x["tree"] for x in got], float)
    say(f"    GUTTER HEIGHTS, {len(got)}: the lidar's roof, carried to the gutter, stands {said(f('d'))} over it (the gutter's own height is good to 2 in; the placing's to {D.at.sd.get('height_m', 0.05) / IN:.0f}); a column's own roof height stands {said(f('roof'))} over the roof there (a column takes its highest return, on a slope the upper edge's).", True)
    n, bad = sum(x["cols"] for x in got), sum(x["high"] for x in got)
    if bad:
        why = [w for x in got for w in x["why"]]
        say(f"    A TREE'S HEIGHT IS STILL GIVEN FOR A ROOF'S on {bad} of {n} columns just inside the gutters (up to {max(x['by'] for x in got) / FT:.0f} ft too high; called by why {', '.join(f'{a} ({why.count(a)})' for a in sorted(set(why)))}): the model gives a roof a height of its own only for why 10, 11 and 12.", True)
        B.constant("roofTop", L, "a height of its own for every roof column under a tree", f"{bad} of {n} columns at the gutters, up to {max(x['by'] for x in got) / FT:.0f} ft too high", f"{sum(x['high'] > 0 for x in got)} gutters", "a chimney or a dormer would lose its height")
    if (tree > 0.9).any():
        t = np.nanmax(np.where(tree > 0.9, tree, np.nan))
        e = np.median([abs(x["roof"]) for x in got if x["tree"] > 0.9])
        say(f"    under a tree {int((tree > 0.9).sum())} of them: the roof's own height (what lidar-built.mjs has given since 2026-12-23) is {e / IN:.0f} in off there in the middle; the column's highest return, given before, was up to {t / FT:.0f} ft too high.")
        B.constant("standsTo", D.L, "as it is", f"a roof under a tree stood up to {t / FT:.0f} ft too high before; now {e / IN:.0f} in off", f"{int((tree > 0.9).sum())} gutters under a tree", "nothing known")


# ------------------------------------------------------------------ trees and low things

def trees(D, B):
    """(a, b) Crowns by height, what stands low under them and in the open; the twin's trunks asked of the lidar."""
    L = D.L
    say("(a, b) THE TREES AND LOW THINGS. The twin never saw most of the tops: what is said is said of the parts it looked at.")
    plant = L.up & np.isin(D.kind, (TREE, SOLID_TREE, UNKNOWN)) & ~D.near_wall(D.tw, 0.5)
    crown = L.crown[L.pr, L.pc]
    ok = B.open(D.tw[:, [0, 2]])
    # how often "empty" is wrong of what the laser did strike: where one capture was stopped twice, what does the other say alone?
    if len(D.see.air) == 2:
        k = np.flatnonzero(plant & ok & (D.eye == 2))
        one, two = D.see.look(D.tw[k], 0), D.see.look(D.tw[k], 1)
        n, bad = ((one == 2) & (two > 0)).astype(float) + ((two == 2) & (one > 0)), ((one == 2) & (two == 1)).astype(float) + ((two == 2) & (one == 1))
        c = part_sure(bad, n, crown[k], D.tw[k][:, [0, 2]]) if n.sum() else None
        n, bad = int(n.sum()), int(bad.sum())
        D.wrong, D.wrong_hi = (bad / n, c["hi"]) if n else (np.nan, np.nan)
        how = f" ({100 * c['lo']:.0f} to {100 * c['hi']:.0f}; {c['stretches']} things{'; THIN: cannot say' if c['thin'] else ''})" if c else ""
        say(f"    HOW OFTEN \"EMPTY\" IS WRONG of a plant the laser struck: where one capture was stopped twice and the other could speak, the other calls it empty {share(bad, n)}{how} of {n:,} times{'; OVER 5%: take the shares of empty below as too high by about that' if n and bad / n > 0.05 else ''}.")
    else:
        D.wrong = D.wrong_hi = np.nan
        say("    one capture's air only: how often \"empty\" is wrong of a twig cannot be measured.")
    say("    (A return in empty air with something standing within 4 ft of it, or on three sides, is a crown's rim or a twig too thin to see: \"beside\" below, counted as not seen.)")
    ft = L.over / FT
    tree = np.where(crown >= 0, crown, -1 - np.unique(np.floor(D.tw[:, [0, 2]] / (15 * SQ)), axis=0, return_inverse=True)[1].ravel())           # (what hangs on no crown: a 15 ft tile is one thing)
    for lo, hi in HEIGHTS:
        m = plant & ok & (ft >= lo) & (ft < hi)
        B.row("a", f"the lidar's plant returns {lo:g}-{hi} ft up" if hi < 900 else f"the lidar's plant returns over {lo} ft up", D.eye[m] == 2, D.eye[m] == 1, tree[m], D.tw[m][:, [0, 2]], 1.0, "returns", f"beside, {share((D.eye[m] == 3).sum(), m.sum())} of all")
    m = plant & ok & (ft >= HEIGHTS[0][0])
    B.row("a", "ALL of the lidar's plant returns", D.eye[m] == 2, D.eye[m] == 1, tree[m], D.tw[m][:, [0, 2]], 1.0, "returns", f"beside, {share((D.eye[m] == 3).sum(), m.sum())} of all")
    # whole crowns, and the low part of one
    n_c, met = {"there": 0, "gone": 0, "low part gone": 0, "cannot say": 0}, []
    idx = np.flatnonzero(plant & (crown >= 0) & (ft >= 1.5))
    o = idx[np.argsort(crown[idx], kind="stable")]
    for s in np.split(o, np.flatnonzero(np.diff(crown[o])) + 1) if len(o) else []:
        c = np.median(D.tw[s], 0)
        parts = {}
        for name, a, b in (("low", 1.5, 10), ("high", 10, 45)):
            q = s[(ft[s] >= a) & (ft[s] < b)]
            v = D.eye[q]
            n1, n2 = (v == 1).sum(), (v == 2).sum()
            parts[name] = "gone" if n1 >= max(6, 0.3 * len(q)) and n2 <= 0.05 * n1 + 0.5 else "there" if n2 >= max(2, 0.2 * n1) or (v == 3).sum() > max(2, n1) else ""
        trunk = D.near_trunk(D.tw[s], 0.7).any()
        say_ = "gone" if "there" not in parts.values() and "gone" in parts.values() and parts["high"] != "" and not trunk else "low part gone" if parts["low"] == "gone" and not trunk and parts["high"] != "gone" else "there" if "there" in parts.values() or trunk else "cannot say"
        if B.open(c[[0, 2]])[0]:
            n_c[say_] += 1
            met.append((say_ in ("there", "low part gone"), say_ == "gone", crown[s[0]], c[0], c[2]))
        if say_ in ("gone", "low part gone"):
            q = s if say_ == "gone" else s[ft[s] < 10]
            why, evd = why_empty(D, q[D.air[q]])
            B.find("crown" if say_ == "gone" else "crown, under 10 ft", "the lidar has it, the twin sees air", f"a crown {np.max(ft[s]):.0f} ft high, {np.percentile(np.hypot(*(D.tw[s] - c)[:, [0, 2]].T), 90) * 2 / FT:.0f} ft across" + ("" if say_ == "gone" else ": what hung under 10 ft is not there"), why, c, np.median(L.P[s, :3], 0), **evd)
    gone_canopy(D, B, plant & (ft >= 5) & (ft < 45))
    met = np.array(met, float).reshape(-1, 5)
    B.row("a", "whole crowns of the lidar's", met[:, 0], met[:, 1], met[:, 2], met[:, 3:], 1.0, "crowns", f"of those there, {n_c['low part gone']} have lost what hung under 10 ft (seen empty)")
    # low things, each a group of returns: real, or in the air?
    k = np.flatnonzero(plant & (L.over >= STAND[0]) & (L.over <= STAND[1]))
    under = (np.nan_to_num(L.top)[L.pr[k], L.pc[k]] >= 3) & np.isin(D.kind[k], (TREE, SOLID_TREE))
    g = groups(L.P[k, :2], 0.6)
    low = {}
    for w, name in ((under, "under a crown"), (~under, "in the open")):
        t = []
        for i in np.unique(g[w]):
            q = k[(g == i) & w]
            v, c = D.eye[q], np.median(D.tw[q], 0)
            seen = v > 0
            here = (v == 2).any()
            gone = not here and seen.sum() >= max(1, 0.5 * len(q))
            if B.open(c[[0, 2]])[0]:
                t.append((here, gone, here and D.near_trunk(D.tw[q], 0.5).any(), i, c[0], c[2]))
            if gone and len(q) >= 3:
                why, evd = why_empty(D, q)
                B.find("low thing " + name, "the lidar has it, the twin sees air", f"{len(q)} returns {STAND[0] / FT:.0f} to {STAND[1] / FT:.0f} ft up", why, c, np.median(L.P[q, :3], 0), **evd)
        t = np.array(t, float).reshape(-1, 6)
        low[name] = B.row("a", f"low things of the lidar's {name}, 1.3 to 8 ft up", t[:, 0], t[:, 1], t[:, 3], t[:, 4:], 1.0, "groups of returns", f"{t[:, 2].sum():.0f} of those there are at one of the {len(D.tk)} trunks the twin can name (it names few: the others may be at a trunk too)")
    trunks(D, B)
    return low


def gone_canopy(D, B, m):
    """CANOPY THE LASER STRUCK AND THE VIDEO SAW EMPTY, whatever crown the lidar's own outlines put it in (a tree felled beside
    another is one crown with it to them): the columns whose returns the twin can speak of are empty, four in five or more, joined."""
    L = D.L
    k = np.flatnonzero(m)
    col = L.pr[k] * L.w + L.pc[k]
    n1, n2, n3 = (np.bincount(col, D.eye[k] == v, L.w * L.h).reshape(L.h, L.w) for v in (1, 2, 3))
    g = ndimage.label((n1 >= 2) & (n2 <= 0.25 * n1) & (n3 <= n1), np.ones((3, 3)))[0]
    kept = [np.array(f["twin"])[[0, 2]] for f in B.finds if f["kind"] == "crown"]
    seen = ndimage.label((n1 + n2 + n3) > 0, np.ones((3, 3)))[0]
    sq = np.zeros(2)
    c, r = np.meshgrid(np.arange(L.w), np.arange(L.h))
    P, _ = D.at.to_twin(np.c_[L.mids().reshape(-1, 2), np.nan_to_num(L.ground).ravel()])
    ok = B.open(P[:, [0, 2]]).reshape(L.h, L.w)
    big = np.isin(g, np.flatnonzero(np.bincount(g.ravel()) * L.area >= 8)[1:])
    j = ok & (n1 + n2 + n3 > 0)
    B.row("a", "the ground under the lidar's crowns, by what the twin saw 5 to 45 ft up", ((n2 > 0) | ((n3 > 0) & ~big))[j], (big & (n2 == 0))[j], seen[j], P[j.ravel()][:, [0, 2]], L.area * SQFT, "sq ft", "\"not there\" is a patch of 86 sq ft or more all seen empty")
    for i in np.unique(g[big]):
        q = k[(g.ravel()[col] == i) & (D.eye[k] == 1)]
        at = np.median(D.tw[q], 0)
        if any(np.hypot(*(at[[0, 2]] - p)) < 1.5 for p in kept):                            # (told already as a whole crown)
            continue
        why, evd = why_empty(D, q)
        B.find("canopy", "the lidar has it, the twin sees air", f"{(g == i).sum() * L.area * SQFT:.0f} sq ft of canopy, struck {np.percentile(L.over[q], 10) / FT:.0f} to {np.percentile(L.over[q], 90) / FT:.0f} ft up", why, at, np.median(L.P[q, :3], 0), sqft=round((g == i).sum() * L.area * SQFT), **evd)


def trunks(D, B):
    """(b) The twin's trunks: what did the laser leave of them? And the posts the AR's reader makes of the lidar's low returns."""
    L = D.L
    if not len(D.tk):
        return say("    the clean twin holds no trunk seen by two passes.")
    w = np.array([D.at.trunks.get(int(i), int(q)) for i, q in zip(D.tk, D.at.which(D.tp[:, [0, 2]]))])
    E = D.at.to_map(D.tp, w)
    ok = B.open(D.tp[:, [0, 2]])
    k = np.flatnonzero(L.up & (L.over >= STAND[0]) & (L.over <= STAND[1]) & ~np.isin(D.kind, (BUILDING, STRUCTURE)))
    low, high = cKDTree(L.P[k, :2]) if len(k) else None, cKDTree(L.P[L.up & (L.over > 2), :2]) if (L.up & (L.over > 2)).any() else None
    dist = lambda T, X: T.query(X)[0] if T is not None else np.full(len(X), np.inf)
    d, h = dist(low, E[:, :2]), dist(high, E[:, :2])
    # (a wood is full of low returns: a place 2 m aside of the trunk finds one as easily as this often)
    luck = np.mean([dist(low, E[:, :2] + 2.0 * s) < 0.5 for s in SIDES], 0)
    gr = cKDTree(L.P[L.P[:, 4] == 2, :2])
    down = np.array([len(v) for v in gr.query_ball_point(E[:, :2], 1.5)])
    got, none = d < 0.5, (h > 1.5) & (d > 1.0)
    B.row("b", "the twin's trunks and posts", ~none[ok], none[ok], D.tk[ok], D.tp[ok][:, [0, 2]], 1.0, "trunks", f"\"there\" is anything of the lidar's over it or beside it; a low return within 20 in of it on {share((ok & got).sum(), ok.sum())} (a place 7 ft aside has one on {100 * luck[ok].mean() if ok.any() else 0:.0f}%)")
    for i in np.flatnonzero(none):
        B.find("trunk or post", "the twin saw it, the lidar model has not", f"a trunk {2 * D.C.T['t']['r'][D.tk[i]] / IN:.0f} in thick with nothing of the lidar's within 5 ft", "changed or wrong: cannot tell which" if down[i] >= 3 else "the lidar has a hole there", D.tp[i], E[i], ground_returns=int(down[i]))
    # the AR's posts (scan/lib/lidar-load.js): patches of columns with something low under a crown, by how many columns they have
    c = L.j["constants"]
    st = np.isin(L.kind, (TREE, SOLID_TREE)) & (L.low >= STAND[0]) & (L.low <= STAND[1]) & (np.nan_to_num(L.top) >= c["TRUNK_CROWN_M"]["value"])
    lab, n = ndimage.label(st, np.ones((3, 3)))
    size = np.bincount(lab.ravel())
    at = lab[L.pr[k], L.pc[k]]
    bins = ((1, 1), (2, 2), (3, 4), (5, 8), (9, 9999))
    out = []
    near = D.near_trunk(D.tw[k], 0.6)
    for a, b in bins:
        r = np.zeros(4)
        for i in np.flatnonzero((size >= a) & (size <= b)):
            q = at == i
            if not i or not q.any() or not B.open(np.median(D.tw[k[q]], 0)[[0, 2]])[0]:
                continue
            v = D.eye[k[q]]
            r += [1, near[q].any(), not near[q].any() and (v == 2).any(), not near[q].any() and not (v == 2).any() and (v > 0).sum() >= max(1, 0.5 * len(v))]
        out.append(r)
    out = np.array(out)
    say("    THE AR'S POSTS (a patch of low returns under a crown is taken for a trunk when it is small): by columns in the patch, of those the twin can speak of: "
        + "; ".join(f"{a if a == b else f'{a}-{b}' if b < 999 else f'{a} or more'}: {r[1:].sum():.0f} of {r[0]:.0f}, a trunk {share(r[1], r[1:].sum())}, something stands {share(r[2], r[1:].sum())}, empty air {share(r[3], r[1:].sum())}" for (a, b), r in zip(bins, out)) + f". (The twin names {len(D.tk)} trunks: what \"stands\" may be another.)")
    enough = [i for i, r in enumerate(out) if r[1:].sum() >= 8]
    good = [i for i in enough if out[i][1] >= 0.6 * out[i][1:].sum()]
    if out[:, 1:].sum() >= 8:
        B.constant("TRUNK_MAX_COLUMNS", L, bins[max(good)][1] if good else None, f"of {out[:3, 1:].sum():.0f} posts it can speak of a named trunk stands at {share(out[:3, 1].sum(), out[:3, 1:].sum())} and nothing at {share(out[:3, 3].sum(), out[:3, 1:].sum())}", "one lot, by the count of patches" if good else "CANNOT SAY: the twin names too few trunks" if enough else "THIN: under 8 patches of any one size", "only the AR's match reads it, and it is switched off there today (treesInMatch)", today=c["TRUNK_MAX_COLUMNS"]["value"])


def crown_edges(D, B):
    """(c) Each crown about its own trunk, by 30 degrees and by height: where the lidar's returns end, against the twin's
    SURELY INSIDE and SURELY OUTSIDE. Between the two it cannot say, and most of the crowns were not seen."""
    L, C = D.L, D.C
    if "k" not in C.T or not len(D.tk):
        return say("(c) CROWN EDGES: the clean twin holds no crowns.")
    K, T, nb = C.T["k"], C.T["t"], TC.BANDS
    n = len(T["r"])
    if D.leafy:
        return say("(c) CROWN EDGES: not compared: the lidar was flown in leaf, or on a day not known, and the twin's trees are bare.")
    rin, rout = (np.where((K["judges"] & TC.BIT[b]) > 0, K[a], np.nan).reshape(n, 12, nb) for a, b in (("rin", "crown_in"), ("rout", "crown_out")))
    k = np.flatnonzero(L.up & np.isin(D.kind, (TREE, SOLID_TREE, UNKNOWN)) & (L.over > 5 * FT))
    y0, lean = T["foot"][:, 1], T["dir"][:, [0, 2]] / T["dir"][:, 1:2]
    ax = lambda t, y: T["foot"][t][:, [0, 2]] + lean[t] * np.clip(y - y0[t], 0, T["h1"][t])[:, None]
    t = cKDTree(ax(np.arange(n), y0 + T["h1"])).query(D.tw[k][:, [0, 2]])[1]                       # each return is the nearest trunk's, as Clean.crown_at has it
    w = np.array([D.at.trunks.get(i, int(q)) for i, q in enumerate(D.at.which(T["foot"][:, [0, 2]]))])
    P, _ = D.at.to_twin(L.P[k, :3], w[t])
    v = P[:, [0, 2]] - ax(t, P[:, 1])
    r, sec, band = np.hypot(*v.T), np.floor(np.degrees(np.arctan2(v[:, 1], v[:, 0])) / 30).astype(int) % 12, np.floor((P[:, 1] - y0[t] - 5 * FT) / (3 * FT)).astype(int)
    q = (band >= 0) & (band < nb) & (r < 30 * FT)
    k, t, r, sec, band = k[q], t[q], r[q], sec[q], band[q]
    ring = np.zeros((n, 12, nb, 32), np.int32)
    np.add.at(ring, (t, sec, band, np.minimum((r / FT).astype(int), 29)), 1)
    # past the twin's sure outside: returns that stand there AND in air seen empty (another tree may stand beyond)
    past = np.zeros((n, 12, nb))
    lim = rout[t, sec, band]
    b = np.isfinite(lim) & (r > lim + D.see.R) & D.air[k]
    np.maximum.at(past, (t[b], sec[b], band[b]), (r - np.nan_to_num(lim))[b])
    # short of the twin's sure inside: the outermost return, taken with the bands above and below (a band of one side of a tree holds few)
    wide = ndimage.uniform_filter1d(ring.astype(float), 3, axis=2, mode="constant") * 3
    some = wide.sum(-1) >= 2.5
    reach = np.where(some, (32 - np.argmax((wide > 0.5)[..., ::-1], -1)) * FT, 0.0)
    short = np.where(np.isfinite(rin) & some, np.maximum(0, rin - reach), 0.0)
    asked = (np.isfinite(rout) & (ring.sum(-1) > 0)) | (np.isfinite(rin) & some)
    d = np.where(past > 0, past, -short)
    ok = B.open(T["foot"][:, [0, 2]])[:, None, None] & asked
    held = B.open(T["foot"][:, [0, 2]])[:, None, None] & (ring.sum(-1) > 0)
    say(f"(c) CROWN EDGES, by 30 degrees and 3 ft of height round each trunk: the lidar has something in {int(held.sum()):,} such parts; the twin can judge {share((ok & held).sum(), held.sum())} of them (it did not see the rest).")
    m = np.arange(nb)
    for name, a, b_ in (("5-14 ft up", 0, 3), ("14-26 ft up", 3, 7), ("over 26 ft up", 7, nb)):
        q = ok & (m >= a) & (m < b_)
        if not q.sum():
            continue
        th, xz = np.nonzero(q)[0], T["foot"][np.nonzero(q)[0]][:, [0, 2]]
        s, z = units(th, xz)
        far = CO.sure(lambda c: CO.share(d[q] > 2 * FT, c), s, z, CO.even(s, z), n=200)
        near = CO.sure(lambda c: CO.share(d[q] < -2 * FT, c), s, z, CO.even(s, z), n=200)
        say(f"    {name}: {int(q.sum()):,} parts judged; the lidar's crown stands over 2 ft PAST the twin's sure outside in {said(far, '%', 100, 0).replace('+', '').replace(' %', '%')}; the twin's sure inside over 2 ft past the lidar's last return in {said(near, '%', 100, 0).replace('+', '').replace(' %', '%')}; neither, the rest.")
        B.rows.append(dict(way="c", kind=f"crown edges {name}", n=int(q.sum()), past=float(far["at"]), short=float(near["at"]), thin=far["thin"]))
    # opposite sides: past on both is a crown since cut back or drawn too big; past on one and short on the other is a shift, which is not claimed
    both = grown = slid = lost = 0
    # a side of a tree, all its heights together: past where a fifth or more of the returns the twin has an outside for are (two at
    # the least), by the outer ones of them; short by the middle of its parts
    side, known = t * 12 + sec, np.isfinite(lim)
    n_all, n_past = np.bincount(side, known, n * 12), np.bincount(side, b, n * 12)
    G = np.array([np.median(x) if len(x := -short.reshape(n * 12, nb)[s][asked.reshape(n * 12, nb)[s]]) >= 2 else np.nan for s in range(n * 12)])
    for s in np.flatnonzero((n_past >= 2) & (n_past >= 0.2 * n_all)):
        G[s] = np.percentile((r - np.nan_to_num(lim))[(side == s) & b], 80)
    G = G.reshape(n, 12)
    for i in range(n):
        g = G[i]
        a, c = g[:6], g[6:]
        q = np.isfinite(a) & np.isfinite(c)
        if q.sum() < 2:
            continue
        e = (a + c)[q] / 2
        shift = np.abs(a - c)[q] / 2
        o = B.open(T["foot"][i][[0, 2]])[0]
        both += o
        now = "cut" if np.median(e) > FT else "grown" if np.median(e) < -2 * FT else "slid" if np.median(shift) > 1.5 * FT else ""
        lost, grown, slid = lost + (o and now == "cut"), grown + (o and now == "grown"), slid + (o and now == "slid")
        if now in ("cut", "grown"):
            B.find("crown edge", "both, but different", f"the lidar's crown reaches {np.median(e) / FT:+.0f} ft {'past' if now == 'cut' else 'short of'} the twin's on opposite sides", "changed since the flight, or drawn so by the laser: cannot tell which", T["foot"][i], D.at.to_map(T["foot"][i], w[i])[0])
    say(f"    by opposite sides (no shift is in it): of {both} trees that could be asked, the lidar's crown is a foot or more too WIDE all round on {lost} (cut back since, or smeared), two feet or more too NARROW on {grown} (grown since, or its outer twigs struck too thinly); on {slid} it stands to one side, which may be the placing: not claimed.")
    return dict(trees=both, wide=lost, narrow=grown)


def twin_only(D, B):
    """(b) What the captures' depth was stopped at, on two passes, that is no wall, deck, ground or trunk of the clean twin: low
    things (1.5 to 7 ft up) and plant higher up. Has the lidar's model anything there?"""
    L, C = D.L, D.C
    G = C.T["g"]
    deck = (G["kind"] == TC.DECK)
    named = cKDTree(D.gxz[deck]) if deck.any() else None
    cnt, c = {}, 0.1
    for lo, hi, name, off in ((1.5, 7, "low", 0.45), (8, 60, "high", 1.0)):                  # (a gutter and a soffit hang a yard off their wall)
        q = np.flatnonzero((D.stand_over >= lo * FT) & (D.stand_over < hi * FT))
        q = q[~D.near_wall(D.stand[q], off)]
        cnt[name] = np.unique(np.c_[np.floor(D.stand[q][:, [0, 2]] / SQ), np.floor(D.stand_over[q] / c)].astype(np.int64), axis=0)       # (two captures may both hold a cube: counted once)
    say("(b) WHAT THE TWIN SAW STAND that is no wall, deck or trunk, against the lidar's own returns:" + (f" (MIND: {L.j['erased']:,} columns were rubbed out by hand in the shade map; what stood there reads as missing from the lidar)" if L.j.get("erased") else ""))
    kd = cKDTree(L.P[L.up, :2]) if L.up.any() else None
    iu = np.flatnonzero(L.up)
    down = cKDTree(L.P[(L.over < 0.4), :2])
    res = {}
    for name, least, big, what in (("low", 3, 6, "low things, 1.5 to 7 ft up"), ("high", 3, 10, "plant 8 to 60 ft up")):
        cell = cnt[name]
        sq, n = np.unique(cell[:, :2], axis=0, return_counts=True) if len(cell) else (np.zeros((0, 2), np.int64), np.zeros(0))
        sq = sq[n >= least]
        if name == "low":                                                                  # and the flat tops the clean twin knows for no deck and no ground: a tub, a hood, a low roof
            r = np.flatnonzero((G["kind"] == TC.RAISED) & np.isin(G["prov"], (1, 2, 3)) & (G["passes"] >= 2 if "passes" in G else True))
            up = G["y"][r] - D.ground_y(D.gxz[r])
            r = r[(up > 1.5 * FT) & (up < 7 * FT) & ~D.near_wall(np.c_[D.gxz[r, 0], G["y"][r], D.gxz[r, 1]], 0.45)] if len(r) else r
            sq = np.unique(np.r_[sq, np.stack([G["ix"][r], G["iz"][r]], 1).astype(np.int64)], axis=0)
        xz = (sq + 0.5) * SQ
        if len(sq) and name == "low":
            keep = ~D.near_trunk(np.c_[xz[:, 0], xz[:, 0], xz[:, 1]], 0.5)
            keep &= named.query(xz)[0] > 0.35 if named is not None else True
            sq, xz = sq[keep], xz[keep]
        if not len(sq):
            B.row("b", what, [], [], [], [])
            continue
        g = groups(xz, 1.5 * SQ)
        y = np.nan_to_num(D.ground_y(xz))
        E = D.at.to_map(np.c_[xz[:, 0], y, xz[:, 1]], D.at.which(xz))
        lo, hi = (0.4, 3.0) if name == "low" else (2.0, 60.0)
        # each square: has the laser anything at those heights within a yard; if not, did it reach the ground there?
        near = kd.query_ball_point(E[:, :2], 0.75 + D.doubt) if kd is not None else [[]] * len(E)
        has = np.array([((L.over[iu[v]] > lo) & (L.over[iu[v]] < hi)).any() if len(v) else False for v in near])
        hit = np.array([len(v) for v in down.query_ball_point(E[:, :2], 0.5)])
        size = np.bincount(g)
        ok = B.open(xz) & (size[g] >= big)
        miss = ok & ~has
        thin = (miss & (hit > 0)).sum()
        res[name] = B.row("b", what, has[ok], ~has[ok], g[ok], xz[ok], 1.0, "sq ft", f"where it is not, the laser had reached the ground on {share(thin, miss.sum())}: not there when it was flown, or too thin to stop it")
        for i in np.flatnonzero(size >= big):
            q = g == i
            if has[q].mean() > 0.2:
                continue
            m, down_ = np.median(xz[q], 0), int(hit[q].sum())
            B.find("low thing" if name == "low" else "plant", "the twin saw it, the lidar model has not", f"{size[i]} sq ft of something standing", ("changed since the flight" if size[i] >= 20 and name == "low" and down_ >= 6 else "changed since, or too thin for the laser: cannot tell which") if down_ >= 3 else "the lidar has a hole there", [m[0], float(np.median(y[q])), m[1]], np.median(E[q], 0), sqft=int(size[i]), ground_returns=down_)
    return res


# ------------------------------------------------------------------ the ground

def ground(D, B):
    """(c) The lidar's ground, as every reader is given it (one surface, read between its columns), against the twin's own squares;
    its height and tilt as a whole are the placing's and are taken out. And its steps and banks, and its noise."""
    L, C = D.L, D.C
    G = C.T["g"]
    may = np.zeros(len(G["y"]), bool)
    may[C.of("ground", "ground_height")["id"]] = True
    k = D.gk
    ix, iz = G["ix"][k] - G["ix"][k].min(), G["iz"][k] - G["iz"][k].min()
    # the twin's ground as a picture: one height a square (what may judge first)
    Y = np.full((ix.max() + 1, iz.max() + 1), np.nan)
    o = np.lexsort((G["y"][k], may[k]))
    Y[ix[o], iz[o]] = G["y"][k][o]
    sq = np.full(Y.shape, -1)
    sq[ix[o], iz[o]] = k[o]
    f = np.isfinite(Y)
    smooth = lambda A: ndimage.gaussian_filter(np.where(f, A, 0), 1.0, truncate=2) / np.maximum(ndimage.gaussian_filter(f.astype(float), 1.0, truncate=2), 1e-3)
    gx, gz = np.gradient(np.where(f, smooth(Y), np.nan), SQ)
    slope = np.hypot(gx, gz)
    high, low = ndimage.maximum_filter(np.where(f, Y, -1e6), 5), ndimage.minimum_filter(np.where(f, Y, 1e6), 5)
    fall, half = high - low, 0.5 * (high + low)
    d2 = np.maximum(*(np.abs(np.nan_to_num(np.roll(Y, -1, a) - np.roll(Y, 1, a))) for a in (0, 1)))
    d2[[0, -1]] = d2[:, [0, -1]] = 0
    step = np.zeros(len(G["y"]), bool)
    step[G["step"].astype(bool)] = True
    E = f & ((d2 > 0.35 * 2 * SQ) | (step[np.maximum(sq, 0)] & (sq >= 0) & (fall > 8 * IN)))                 # a step, a low wall's drop or a bank steeper than one in three
    lab, _ = ndimage.label(E, np.ones((3, 3)))
    E &= (np.bincount(lab.ravel())[lab] >= 6)
    r, near = ndimage.distance_transform_edt(~E, return_indices=True) if E.any() else (np.full(Y.shape, 99.0), np.zeros((2, *Y.shape), int))
    # every square that may judge
    J = np.argwhere((sq >= 0) & may[np.maximum(sq, 0)])
    s = sq[J[:, 0], J[:, 1]]
    if len(s) < 200:
        return say(f"(c) THE GROUND: only {len(s)} squares of the twin's may judge a height: nothing is said.")
    P = np.stack([D.gxz[s, 0], G["y"][s], D.gxz[s, 1]], 1)
    w = D.at.which(P[:, [0, 2]])
    Q = D.at.to_map(P, w)
    a = lambda A: A[J[:, 0], J[:, 1]]
    sl, rr, thing = a(slope), a(r) * 1.0, np.unique(np.c_[J // 15], axis=0, return_inverse=True)[1].ravel()                 # (a 15 ft tile is one thing)
    ok = B.open(P[:, [0, 2]])
    top, kd = np.nan_to_num(L.at(L.top, Q, np.nan)), L.at(L.kind, Q)
    crown = np.isin(kd, (TREE, SOLID_TREE)) & (top > 2)
    c2 = cKDTree(L.P[L.P[:, 4] == 2, :2])
    gd = c2.query(Q[:, :2])[0]
    wall = D.near_wall(P + [0, 0.8, 0], 1.2) | ndimage.binary_dilation(L.kind == BUILDING)[tuple(np.clip(v, 0, m - 1) for v, m in zip(L.rc(Q), (L.h, L.w)))]
    flat = (sl < 0.05) & (rr > 5) & ~crown & ~wall & (gd < 0.7)
    free = fold_of(P[:, 0], P[:, 2])[1] != CO.LOCK_BOX                                     # (no fit looks into the lock box)

    even_ = free & (rr > 5) & ~wall & (gd < 1)                                              # (what may say how the whole lies: no step, no wall, no guess of the lidar's)
    tiles = CO.even(thing, thing)

    def level(z):
        """Less one height for each placing and one tilt for the whole, by the even ground of the open folds, each 15 ft tile alike:
        they are the placing's (one put there by the walks' gravity may lean by an inch in 50 ft)."""
        q = np.isfinite(z) & even_
        if q.sum() < 300 or len(np.unique(thing[q])) < 12:
            q = np.isfinite(z) & free
            return z - (np.nanmedian(z[q]) if q.any() else 0.0)
        u, k = np.unique(w, return_inverse=True)
        c = np.median(Q[q][:, :2], 0)
        A = np.c_[np.eye(len(u))[k.ravel()], Q[:, :2] - c]
        r, x = np.ones(q.sum()), None
        for _ in range(12):
            W = tiles[q] * r
            x = np.linalg.solve((A[q] * W[:, None]).T @ A[q] + 1e-9 * np.eye(A.shape[1]), (A[q] * W[:, None]).T @ z[q])
            r = 1 / np.maximum(1, np.abs(z[q] - A[q] @ x) / (1.5 * IN))
        return z - A @ x
    d = level(L.between(L.ground, Q) - Q[:, 2])
    fine = np.isfinite(d) & np.isfinite(sl)
    own = np.hypot(np.nan_to_num(G["e_rand"][s], nan=IN), np.nan_to_num(G["e_shared"][s], nan=IN))
    say(f"(c) THE GROUND, {int((fine & ok).sum()):,} sq ft that may judge a height (their own error {np.median(own[ok]) / IN if ok.any() else np.nan:.1f} in in the middle); the lidar's height and tilt as a whole are taken out, they are the placing's:")
    kinds = (("flat and open", flat), ("sloping 5-15%, open", (sl >= 0.05) & (sl < 0.15) & (rr > 5) & ~crown & ~wall & (gd < 1)), ("sloping 15-35%, open", (sl >= 0.15) & (rr > 5) & ~crown & ~wall & (gd < 1)), ("under a crown, 5 ft or more from a step", crown & (rr > 5) & ~wall & (gd < 1)),
             ("on or within 4 ft of a step or a steep bank", (rr <= 4) & ~wall), ("within 4 ft of a wall", wall & (rr > 4)), ("no ground return within 7 ft (the lidar's guess)", gd > 2))
    tab, by = {}, d - beside_it(Q, d, fine & free & ~crown & ~wall & (rr > 5) & (gd < 1), 8.0, Q)
    for name, q in kinds:
        q = q & fine & ok
        if q.sum() < 30:
            say(f"    {name}: {int(q.sum())} sq ft, too few.")
            continue
        m = middle(d[q], thing[q], P[q][:, [0, 2]])
        tab[name] = dict(sqft=int(q.sum()), off_in=[round(float(np.percentile(np.abs(d[q]), p)) / IN, 2) for p in (50, 80, 95)], middle_in=float(m["at"]) / IN, thin=m["thin"])
        near_ = middle(by[q], thing[q], P[q][:, [0, 2]]) if "open" not in name and np.isfinite(by[q]).sum() >= 30 else None
        tab[name]["beside_in"] = None if near_ is None else float(near_["at"]) / IN
        say(f"    {name}: {int(q.sum()):,} sq ft, {inch(d[q])} off (50/80/95%); lies {said(m)}{'' if near_ is None else f'; against the open ground within 26 ft of it, {said(near_)}'}.")
        B.rows.append(dict(way="c", kind="ground, " + name, n=int(q.sum()), **tab[name]))
    noise(D, B, tab)
    i, j = a(near[0]), a(near[1])                                                          # the step nearest each square: which it is, how far it falls, and whether the square lies above it
    steps(D, B, d, ok & fine, a(Y) > half[i, j], rr, lab[i, j], fall[i, j], P, Q, Y, J)
    decks(D, B)
    slow = beside_it(Q, d, fine & even_, 4.6, Q)
    kernels(D, B, Q, w, level, np.nan_to_num(slow), fine, flat, rr, thing, P)
    return tab


def beside_it(Q, d, m, reach, at, most=9000):
    """How far the lidar's ground stands off the twin's in the middle of the squares `m` within `reach` of each place: the slow
    parting of the two surfaces (the video's path bends by inches over a lot). nan where under 20 such squares lie there."""
    k = np.flatnonzero(m)
    k = k[np.random.default_rng(3).permutation(len(k))[:most]]
    if len(k) < 20:
        return np.full(len(at), np.nan)
    g = np.round(at[:, :2] / 1.0).astype(int)                                                    # (asked once a square metre)
    u, i = np.unique(g, axis=0, return_inverse=True)
    v = np.array([np.median(d[k[q]]) if len(q) >= 20 else np.nan for q in cKDTree(Q[k, :2]).query_ball_point(u.astype(float), reach)])
    return v[i.ravel()]


def noise(D, B, tab):
    """How far one ground return stands off flat open ground: by the twin's squares, and by the laser alone (a return's
    scatter about its own neighbours, which owes the twin nothing)."""
    L, G = D.L, D.C.T["g"]
    k = np.flatnonzero(L.P[:, 4] == 2)
    j = np.flatnonzero((G["judges"] & TC.BIT["ground_height"]) > 0)
    key = square_key(G["ix"][j], G["iz"][j])
    o = np.argsort(key, kind="stable")
    j, key = j[o], key[o]
    X = D.tw[k]
    q = np.floor(X[:, [0, 2]] / SQ).astype(np.int64)
    off = X[:, [0, 2]] - (q + 0.5) * SQ
    d = np.full(len(X), np.inf)
    for i, ok in in_square(key, square_key(q[:, 0], q[:, 1])):
        g = np.stack([G["gx"][j[i]], G["gz"][j[i]]], 1)
        e = X[:, 1] - G["y"][j[i]] - (np.nan_to_num(g) * off).sum(1)
        d = np.where(ok & (np.hypot(*g.T) < 0.08) & ~G["step"][j[i]].astype(bool) & (np.abs(e) < np.abs(d)), e, d)
    f = (np.abs(d) < 0.5) & ~np.isin(D.kind[k], (BUILDING, STRUCTURE)) & B.open(X[:, [0, 2]])
    tile = np.unique(q[f] // 15, axis=0, return_inverse=True)[1].ravel() if f.any() else np.zeros(0, int)
    n = np.bincount(tile) if len(tile) else np.zeros(0)
    e = d[f] - gmedian(d[f], tile, len(n))[tile] if len(tile) else np.zeros(0)
    e = e[n[tile] >= 6] if len(tile) else e
    if len(e) < 60:
        return say("    THE LASER'S OWN NOISE: too few ground returns on flat open squares to say.")
    sd = 1.4826 * np.median(np.abs(e))
    own = np.nanmedian(G["e_rand"][j])
    mid = D.at.to_twin(np.c_[L.mids().reshape(-1, 2), np.nan_to_num(L.ground).ravel()])[0]
    flat = (L.gn >= 6) & (L.kind == 0) & np.isfinite(L.gsd) & B.open(mid[:, [0, 2]]).reshape(L.gn.shape)
    gy, gx = np.gradient(L.ground)
    flat &= np.hypot(gx, gy) < 0.03
    left = math.sqrt(max(0.0, sd ** 2 - own ** 2))
    alone = float(np.median(L.gsd[flat])) if flat.sum() >= 20 else np.nan
    tab["noise"] = dict(return_in=left / IN, alone_in=alone / IN, n=int(len(e)))
    say(f"    THE LASER'S OWN NOISE on flat open ground: a return stands {left / IN:.1f} in off the twin's square (one sigma, {len(e):,} returns, the squares' own {own / IN:.1f} in taken out); by the laser alone, off its neighbours, {'cannot say,' if not math.isfinite(alone) else f'{alone / IN:.1f} in'} on {int(flat.sum()):,} flat columns, seen by the video or not{' (the lock box left out)' if not B.box else ''}.", True)
    B.rows.append(dict(way="c", kind="one ground return's noise", n=int(len(e)), sigma_in=left / IN, alone_in=alone / IN))


def steps(D, B, d, ok, up, r, here, drop, P, Q, Y, J):
    """THE LIDAR ROUNDS A STEP OFF: by how much over how many feet, above it and below it. A step is asked about only when the
    lidar falls there too, by the ground 3 to 8 ft from it on either side carried to the edge: a square of the twin's own that reads high beside one that reads low
    looks like a step rounded off, and is none. And a step laid a few inches out sideways looks rounded too: what the placing's
    own doubt would make of the twin's own steps is said beside it."""
    q = ok & (r <= 8.1) & (r > 0)
    z = Q[:, 2] + d                                                                            # the lidar's ground, its height and tilt as a whole taken out
    ids, only, alone = [], 0, []
    for b in np.unique(here[q]):
        m = q & (here == b) & (r > 3)
        if min((m & up).sum(), (m & ~up).sum()) < 10:
            continue
        A = np.c_[up[m], ~up[m], np.where(up[m], r[m], 0), np.where(up[m], 0, r[m])].astype(float)          # (each side's own slope, carried to the edge)

        def jump(v):
            w = np.ones(m.sum())
            for _ in range(8):
                x = np.linalg.lstsq(A * w[:, None], v[m] * w, rcond=None)[0]
                w = 1 / np.sqrt(np.maximum(1, np.abs(v[m] - A @ x) / IN))
            return x[0] - x[1]
        t = jump(Q[:, 2])
        if t >= 5 * IN and jump(z) >= 0.5 * t:
            ids.append(b)
        else:
            only += 1
            alone.append((t, jump(z), int((q & (here == b)).sum())))
    q &= np.isin(here, ids)
    more = f" ({only} more that only the twin shows: its own error, or ground moved since; not asked)" if only else ""
    if getattr(D, "beside", False) and alone:                                                    # (--beside: the lidar smooths a step away, so its not falling there is no word against the step)
        A = np.array(alone, float)
        g = lambda v: " / ".join(f"{x / IN:.0f}" for x in np.percentile(v, (10, 50, 90)))
        k = A[:, 0] >= 5 * IN
        say(f"    BESIDE IT, NO JUDGEMENT: the {only} steps the lidar does not have hold {A[:, 2].sum():,.0f} sq ft within 8 ft of their edges. {k.sum()} of them fall 5 in and more by the twin's own ground carried to the edge" + (f": {g(A[k, 0])} in by the twin, {g(A[k, 1])} by the lidar (10 / 50 / 90%)" if k.any() else "") + f"; the other {(~k).sum()} are slopes or noise.", True)
        B.rows.append(dict(way="c", kind="steps only the twin has", n=only, five_in=int(k.sum()), sqft=int(A[:, 2].sum()), twin_in=[round(float(v) / IN, 1) for v in A[:, 0]], lidar_in=[round(float(v) / IN, 1) for v in A[:, 1]]))
    if q.sum() < 30:
        return say(f"    STEPS AND BANKS: too few squares beside one both have to say how the lidar rounds them{more}.")
    H = np.median([np.median(drop[q & (here == b)]) for b in ids])
    # the twin's own ground laid that far out, each of four ways: what would it read like?
    k = ndimage.distance_transform_edt(~np.isfinite(Y), return_indices=True)[1]
    full = Y[tuple(k)]
    slid = [ndimage.map_coordinates(full, (J + D.doubt / SQ * v).T, order=1, mode="nearest") - Y[J[:, 0], J[:, 1]] for v in SIDES]
    out, last = {}, 0
    band = ((0, 1.6), (1.6, 2.6), (2.6, 3.6), (3.6, 5.6), (5.6, 8.1))
    for side, name in ((up, "above"), (~up, "below")):
        out[name] = [middle(d[m], here[m], P[m][:, [0, 2]]) if (m := q & side & (r > a) & (r <= b)).sum() >= 10 else None for a, b in band]
    g = lambda v, m: float(np.median(v[m])) if m.sum() >= 10 else np.nan
    own = [max(abs(g(v, q & ~up & (r > a) & (r <= b)) - g(v, q & up & (r > a) & (r <= b))) / 2 for v in slid) for a, b in band]
    rnd = [np.nan if x is None or y is None else (float(y["at"]) - float(x["at"])) / 2 for x, y in zip(out["above"], out["below"])]          # (half the difference: no height of the placing is in it)
    for v, o, ft_ in zip(rnd, own, (1, 2, 3, 5, 8)):
        last = ft_ if np.isfinite(v) and v >= max(IN, np.nan_to_num(o)) else last
    f = lambda s: "-" if s is None else f"{float(s['at']) / IN:+.1f}"
    t = lambda v: ", ".join("-" if not np.isfinite(x) else f"{x / IN:.1f}" for x in v)
    first = [out[k][0] for k in ("above", "below")]
    thin = any(s is None or s["thin"] for s in first)
    sees = np.isfinite(rnd[0]) and rnd[0] > 1.5 * np.nan_to_num(own[0]) and rnd[0] >= IN
    end = "; THIN: cannot say" if thin else ""
    say(f"    STEPS AND BANKS, {len(ids)} of them{more}, falling {H / FT:.1f} ft in the middle: ABOVE the edge the lidar's ground stands {', '.join(f(s) for s in out['above'])} in off at 1, 2, 3, 4-5, 6-8 ft from it; BELOW it, {', '.join(f(s) for s in out['below'])}. ROUNDED OFF (half of what parts the two) {t(rnd)} in; the twin laid {D.doubt / IN:.0f} in out sideways would by itself read {t(own)}{end}.", True)
    say("    " + (f"So on {'these' if len(ids) > 1 else 'this one'} the lidar's ground is rounded off, an inch or more out to {last} ft either side" + ("; too few to say it of steps at large" if thin else "") if sees else "So whether the lidar rounds them CANNOT BE TOLD from the placing's own doubt") + ".", True)
    B.rows.append(dict(way="c", kind="steps and banks", n=len(ids), only_the_twin=only, fall_ft=H / FT, above_in=[None if s is None else float(s["at"]) / IN for s in out["above"]], below_in=[None if s is None else float(s["at"]) / IN for s in out["below"]],
                       rounded_in=[v / IN for v in rnd], by_the_placing_in=[v / IN for v in own], told=bool(sees), thin=bool(thin)))
    if None not in first:
        B.short.append(f"at a step or bank ({H / FT:.1f} ft of fall in the middle) the lidar's ground is " + (f"rounded off by {rnd[0] / IN:.0f} in a foot from the edge ({own[0] / IN:.0f} of that the placing's doubt could make), an inch or more out to {last} ft" if sees else f"{rnd[0] / IN:.0f} in rounded a foot from the edge, no more than the placing's doubt would make: cannot say") + (" (THIN: cannot say)" if thin else "") + ".")
    for b in ids:
        m = q & (here == b)
        a, c = m & up & (r < 3), m & ~up & (r < 3)
        if a.sum() < 4 or c.sum() < 4:
            continue
        x = np.median(d[c]) - np.median(d[a])
        if np.median(d[a]) < 0 < np.median(d[c]) and x > max(3 * IN, 1.5 * max(abs(np.median(v[c]) - np.median(v[a])) for v in slid)):
            B.find("step or bank", "both, but different", f"a fall of {np.median(drop[m]) / FT:.1f} ft: the lidar stands {np.median(d[a]) / IN:+.0f} in above it and {np.median(d[c]) / IN:+.0f} in below", "the lidar's own 1 m averaging, and the ground reader's", np.median(P[m], 0), np.median(Q[m], 0))


def decks(D, B):
    """A deck's boards taken for ground: how high the lidar's ground stands under them."""
    G = D.C.T["g"]
    k = np.flatnonzero((G["kind"] == TC.DECK) & np.isin(G["prov"], (1, 2, 3)))
    if len(k) < 20:
        return
    y = D.ground_y(D.gxz[k])
    P = np.stack([D.gxz[k, 0], G["y"][k], D.gxz[k, 1]], 1)
    z = D.L.between(D.L.ground, D.at.to_map(P, w := D.at.which(P[:, [0, 2]])))
    g = D.at.to_map(np.c_[P[:, 0], y, P[:, 2]], w)[:, 2]
    up, h = (z - g), G["y"][k] - y
    q = np.isfinite(up) & (h > FT) & B.open(P[:, [0, 2]])
    if q.sum() < 20:
        return
    bad = up[q] > 0.5 * h[q]
    B.row("c", "decks a foot or more up", ~bad, bad, G["comp"][k][q], D.gxz[k][q], 1.0, "sq ft", "\"not there\" is: the lidar's ground stands nearer the boards than the ground beside them")


def kernels(D, B, Q, w, level, slow, fine, flat, r, thing, P):
    """(d) THE GROUND'S KERNEL tried narrower and wider: what a bank gains and what flat ground loses. Chosen on two folds,
    judged on the third."""
    L = D.L
    fo = fold_of(P[:, 0], P[:, 2])[1]
    now = L.j["constants"]["KERNEL_SIGMA"]["value"]
    s, z = units(thing, P[:, [0, 2]])
    err = {}
    for v in L.j["kernels"]:
        A = np.fromfile(os.path.join(L.d, v["file"]), "<f4").reshape(L.h, L.w).astype(float)
        err[v["sigma"]] = np.abs(level(L.between(A, Q) - Q[:, 2]) - slow)
    edge = r <= 4
    ok = fine & np.all([np.isfinite(e) for e in err.values()], 0)
    open_, judge = ok & (fo != CO.LOCK_BOX), ok & B.open(P[:, [0, 2]])
    if judge.sum() < 100:
        return say("    THE GROUND'S KERNEL: too few squares to try it on.")
    # a middle a tile says of a kernel, each tile and zone counting alike
    wt = CO.even(s, z)
    loss = lambda e, q: float(np.sum(np.minimum(e[q], 0.5) * wt[q]) / wt[q].sum()) if q.any() else np.nan
    inch_ = lambda e, q: f"{loss(e, q) / IN:.2f}" if q.sum() >= 30 else "-"
    say("    THE GROUND'S KERNEL (how far each column's mean reaches): mean error, flat open / within 4 ft of a step / everywhere, in: " + "; ".join(f"sigma {k} m{' (today)' if k == now else ''} {inch_(e, judge & flat)} / {inch_(e, judge & edge)} / {inch_(e, judge)}" for k, e in err.items()) + ". (The two surfaces' slow parting over 15 ft and more, which no kernel changes, is taken out of each alike.)", True)
    gain, used = np.full(len(P), np.nan), []
    for held in ((3,) if B.box else (0, 1, 2)):
        fit, q = open_ & (fo != held), ok & (fo == held)
        if not fit.any() or not q.any():
            continue
        best = min(err, key=lambda k: loss(err[k], fit))
        used.append(best)
        gain[q] = np.minimum(err[now][q], 0.5) - np.minimum(err[best][q], 0.5)
    q = np.isfinite(gain)
    if not q.any():
        return
    a = CO.sure(lambda c: np.sum(gain[q] * c) / np.sum(c), s[q], z[q], wt[q], n=200)
    e = CO.sure(lambda c: np.sum((gain * edge)[q] * c) / max(1e-9, np.sum(c * edge[q])), s[q], z[q], wt[q], n=200) if (edge & q).sum() > 30 else None
    b = max(set(used), key=used.count)
    n, o = loss(err[b], judge & flat), loss(err[now], judge & flat)
    text = f"error {said(a, d=2)} less everywhere, out of fold{'' if e is None else f'; {said(e, d=2)} less within 4 ft of a step'}; on flat open ground {abs(n / o - 1) * 100:.0f}% {'more' if n > o else 'less'}"
    say(f"    chosen on some folds and judged on the other{'s' if not B.box else ' (the lock box)'}: sigma {' / '.join(str(v) for v in used)} m; {text}.", True)
    clear = float(a["lo"]) > 0 and not a["thin"] and float(a["at"]) >= max(0.1 * IN, 0.15 * loss(err[now], judge))          # (a gain nobody would notice is none)
    B.constant("KERNEL_SIGMA", L, b if clear and b != now else now, text, tag(a) if clear or a["thin"] else "no gain worth having: under 15% of today's error, or its bounds hold none", "a narrow kernel lets a sparse flight's noise through: the water map's 1 to 2 in hollows are found on this surface, and the light does not care")


# ------------------------------------------------------------------ (d) the rule's numbers, one at a time

HURTS = dict(
    FLAT_MIN_RETURNS="fewer lets crowns of a sparse flight read as roofs", FLAT_SPREAD_M="wider takes flat-topped evergreens for roofs", SOLID_TREE_SPLIT="higher keeps dense crowns as buildings (H73's crowns, the 49 lots)", SOLID_TREE_MAX_M2="smaller keeps small spruces as sheds; the owner's first lot set it",
    SOLID_SPECK_M2="smaller keeps specks of crown", SOLID_TREE_ROUGH_M="higher keeps lawn spruces as sheds", ROOF_FLOOR_M2="smaller lets a flat place inside a conifer read as a roof", ROOF_FLOOR_SHARE="lower the same", ROOF_FLOOR_MIN="lower the same", ROOF_FLOOR_ABOVE="higher the same", ROOF_FLOOR_STEP_M="higher the same", ROOF_FLOOR_BUMP_M="higher the same",
    EAVE_M="higher takes a crown beside a low roof for its eave", EDGE_BELOW_M="higher eats into crowns that touch a roof", EDGE_ABOVE_M="higher the same", EDGE_PASSES="two passes ate 157 labelled crown columns (shade findings 37)", STRUCTURE_FLOOR_M="lower calls low shrubs sheds", STRUCTURE_MAX_M="higher calls small evergreens sheds",
    STRUCTURE_MIN_CELLS="fewer calls bins and shrubs sheds (the owner: no structures where there are none)", STRUCTURE_TREE_RISE_M="higher calls a spruce's skirt a shed", STRUCTURE_TREE_RING="narrower the same", CROWN_ABOVE_M="lower takes tall shrubs into the crowns")


def rules(D, B, K):
    """(d) Every number of structures.js the twin can speak to, tried one at a time by the rule itself (tune-lidar.mjs), and
    scored on columns the twin knows to be a building and knows not to be: chosen on some folds, judged on the other."""
    L = D.L
    J = L.j
    yes, no = K["yes"], K["no"]
    fo = fold_of(K["xz"][..., 0].ravel(), K["xz"][..., 1].ravel())[1].reshape(yes.shape)
    known = (yes | no) & (fo != CO.LOCK_BOX if not B.box else True)
    if J.get("sameKind") is not None and J["sameKind"] < 0.97:
        say(f"(d) MIND: the rule run again gives the model's own kinds on only {100 * J['sameKind']:.1f}% of its columns, so these trials are not quite of what ships.")
    base = np.isin(L.again, (BUILDING, STRUCTURE))
    wrong = lambda c: (yes & ~c) | (no & c)
    ok = B.open(K["xz"].reshape(-1, 2)).reshape(yes.shape)
    f = lambda m: (m & ok).sum() * L.area * SQFT
    n_b = len({int(v) for v in np.unique(K["thing"][yes & ok])})
    say(f"(d) THE RULE'S NUMBERS, each tried alone on {f(yes):,.0f} sq ft inside {n_b} buildings' walls and {f(no):,.0f} sq ft known to hold none (a crown over open air, or a trunk): today it misses {f(yes & ~base):,.0f} and calls {f(no & base):,.0f} wrongly.{' FEWER THAN 3 BUILDINGS: whatever helps here is a finding, not a setting.' if n_b < 3 else ''}", True)
    tile = np.unique(np.floor(K["xz"].reshape(-1, 2) / (15 * SQ)), axis=0, return_inverse=True)[1].reshape(yes.shape)
    said_ = known & ok
    s, z = units(np.where(yes, K["thing"], -1 - tile)[said_], K["xz"][said_])
    by = {}
    for v in J["variants"]:
        c = np.isin(L.grid(v["file"]), (BUILDING, STRUCTURE)) if v["changed"] else base
        by.setdefault(v["name"], []).append((v["value"], wrong(c), v["changed"], c))
    # the split between a crown and a roof, and the features session's gate on it (its SHADE-FINDINGS 37), told whatever they do: the columns of a looser split that the gate keeps are the other's too
    for name in ("SOLID_TREE_SPLIT", "SPLIT_GATED"):
        for value, _, n_, c in by.get(name, []):
            say(f"    {name + ' 0.35, so many columns from a building at most:' if name == 'SPLIT_GATED' else name} {value}: {n_:,} columns change; of what is known, {f(yes & c & ~base):,.0f} sq ft of building found and {f(yes & ~c & base):,.0f} lost, {f(no & c & ~base):,.0f} called wrongly and {f(no & ~c & base):,.0f} put right; {(c & ~base & ~yes & ~no).sum() * L.area * SQFT:,.0f} more called building where the twin knows nothing.", True)
    helped, idle = [], []
    for name, tries in by.items():
        if not any(t[2] for t in tries):
            idle.append(name)
            continue
        now = wrong(base)
        gain, used = np.zeros(yes.shape), []
        for held in ((3,) if B.box else (0, 1, 2)):
            fit, q = known & (fo != held) & (fo != CO.LOCK_BOX), known & (fo == held)
            best = min([(J["constants"][name]["value"], now)] + [t[:2] for t in tries], key=lambda t: (t[1] & fit).sum())          # (a tie keeps today's)
            used.append(best[0])
            gain += np.where(q, now.astype(float) - best[1], 0)
        a = CO.sure(lambda w: np.sum(gain[said_] * w) * L.area * SQFT, s, z, n=400, level=0.99)
        whole = {t[0]: ((now & known & ok).sum() - (t[1] & known & ok).sum()) * L.area * SQFT for t in tries}
        parts = {t[0]: sum(((now & known & (fo == f_)).sum() > (t[1] & known & (fo == f_)).sum()) for f_ in range(4)) for t in tries}
        flips = {t[0]: (f(yes & t[3] & ~base) - f(yes & ~t[3] & base), f(no & t[3] & ~base) - f(no & ~t[3] & base)) for t in tries}
        top = max(whole, key=whole.get)
        chosen = max(set(used), key=used.count)
        helped.append(dict(name=name, gain=float(a["at"]), lo=float(a["lo"]), thin=a["thin"], used=used, best=top, best_gain=whole[top], flips=flips[top], chosen=chosen, folds=parts[top]))
    helped.sort(key=lambda t: (-t["gain"], -t["best_gain"]))
    tried = sum(len(v) for v in by.values())
    for t in helped:
        c = J["constants"][t["name"]]
        if t["best_gain"] < 5 * SQFT * 0.1 * 10 and t["gain"] <= 0:
            continue
        got, bad = t["flips"]
        text = f"{t['gain']:+.0f} sq ft put right out of fold; at {t['best']} here {got:+.0f} of building found, {bad:+.0f} called wrongly"
        sure = "CANNOT BE SHOWN HERE: all it puts right lies in one fold" if t["folds"] == 1 and t["gain"] <= 0 else "THIN: too few buildings or zones" if t["thin"] or n_b < 3 else "better by its bounds (99%, for many were tried)" if t["lo"] > 0 else "its bounds hold no gain"
        B.constant(t["name"], L, t["chosen"], text, sure, HURTS.get(t["name"], "not known"))
    say(f"    {tried} settings of {len(by)} numbers tried; {len(helped)} numbers change a column that is known; no effect at all on this lot: {', '.join(idle) if idle else 'none'}.{'' if J.get('photo') else ' NO PHOTO was asked for, so no low structure is called by the trials: the STRUCTURE_ numbers are not tried.'}", True)
    return helped


# ------------------------------------------------------------------ all of it

def check_built(D, path):
    """What lidar-built.mjs gives the walks, against the model it is made of: the same kinds, the same ground?"""
    import base64
    import zlib
    j, L = json.load(open(path)), D.L
    un = lambda k, t: np.frombuffer(zlib.decompress(base64.b64decode(j[k])), t).reshape(j["h"], j["w"])
    kinds, tops = un("kinds", "u1"), un("tops", "u1") / 10.0
    E = np.stack(np.meshgrid((j["i0"] + np.arange(j["w"]) + 0.5) * j["cellM"], (j["j0"] + np.arange(j["h"]) + 0.5) * j["cellM"]), -1).reshape(-1, 2)
    k = L.at(np.where(np.isin(L.kind, (BUILDING, STRUCTURE)), L.kind, 0), E)
    b = kinds.ravel() == BUILDING
    roof = L.at(L.roof, E, np.nan)
    q = b & np.isfinite(roof)
    text = f"kinds the same on {100 * np.mean(k == kinds.ravel()):.1f}% of its squares, a building's height within {np.percentile(np.abs(np.minimum(roof, 25.4) - tops.ravel())[q], 95) / FT if q.any() else np.nan:.1f} ft of the roof's own on 95%"
    if "ground" in j:
        g = un("ground", "<i2").ravel().astype(float)
        g = np.where(g > -32768, g / 100 + j["groundBaseM"], np.nan)
        text += f", its ground within {np.nanpercentile(np.abs(g - L.between(L.ground, E)), 99) / IN:.1f} in on 99%"
    say(f"WHAT THE WALKS ARE GIVEN (lidar-built.mjs) against the model it came from: {text}.")


def run(clean, mapfile, airs, cells, out, built=None, lockbox=False, beside=False):
    LINES.clear(), SEND.clear()
    B = Book("lock box" if lockbox else "")
    D = Lot(clean, mapfile, airs, cells, B.box)
    D.beside = beside
    L, j = D.L, D.L.j
    if lockbox:
        say("THE LOCK BOX IS OPEN: everything below is of fold 3 alone, by numbers fitted on the other folds.")
    say(f"THE TWIN ON THE MAP, laid by {'photos of the walks: no wall, trunk or roof of the lidar placed it, only its ground the height' if D.at.photos else 'the lidar itself, each thing judged by the half it had no part in' if D.at.two else 'the lidar itself, with NO TWO HALVES: walls and trunks judge what placed them'}"
        + (f"; a foot of it is {D.at.size:.4f} of one on the map" if abs(D.at.size - 1) > 1e-4 else "") + f". Sure to {D.said_doubt / IN:.0f} in across by its own word"
        + ("; whether the lidar would stand better in what the video saw if it were moved cannot be told" if D.off is None else f"; the lidar stands best in what the video saw {D.off['far'] / IN:.0f} in from where it was laid (give or take {D.off['sd'] / IN:.0f})"
           + (", and either half of the lot says so of the other: IT IS MOVED THERE for all that follows (the placing's error and the lidar's own offset together: not claimed as either's)" if D.slid else ": MORE THAN ITS WORD, BUT THE HALVES OF THE LOT DO NOT AGREE: taken as doubt" if D.doubt > D.said_doubt else ""))
        + f". So a place is empty only when all within {D.see.R / IN:.0f} in of it is.")
    say(f"THE LIDAR: {len(L.P):,} returns, {(L.P[:, 4] == 2).sum() / max(1, (L.gn > 0).sum()):.1f} ground returns a square metre where there are any; flown {str(j['yearsBefore']) + ' years before the video' if j.get('yearsBefore') is not None else 'on a day not known'}, leaves {j.get('leaf')}{'. CROWNS AND LOW PLANTS ARE NOT TO BE COMPARED with a bare twin: said, never as a change' if D.leafy else ''}.")
    k = L.up & B.open(D.tw[:, [0, 2]])
    say(f"Of its {int(k.sum()):,} returns over the ground the twin can speak of {share((D.eye[k] > 0).sum(), k.sum())}; {'both captures' if len(D.see.air) == 2 else 'ONE capture'} asked.")
    if built:
        check_built(D, built)
    say("(a) is what the lidar has, asked of the twin; (b) what the twin saw stand, asked of the lidar. \"There\" and \"not there\" are of what the other could see.")
    K = buildings(D, B)
    low = trees(D, B)
    only = twin_only(D, B)
    edges(D, B)
    crown_edges(D, B)
    tab = ground(D, B)
    H = rules(D, B, K)
    for c in B.consts:
        say(f"    {c['name']}, {c['file']}:{c['line']}: today {c['today']}; here {c['prefers'] if c['prefers'] is not None else 'nothing to say'}; {c['gain']}. {c['sure']}. It could hurt: {c['hurts']}.", True)
    # the spots: every 8 m tile that holds anything, and what was found in it
    tiles = {}
    for f in B.finds:
        tiles.setdefault(tuple(f["zone"]), []).append(f["way"])
    looked = np.unique(fold_of(*D.tw[(D.eye > 0) & B.open(D.tw[:, [0, 2]])][:, [0, 2]].T)[0], axis=0)
    ways = {}
    for f in B.finds:
        ways.setdefault((f["way"], f["why"].split(":")[0]), []).append(f["kind"])
    say(f"THE SPOTS: {len(looked)} tiles of 26 ft that both can speak of; in {len(looked) - len({t for t in tiles} & {tuple(int(v) for v in x) for x in looked})} of them nothing was found to differ. {len(B.finds)} findings kept with their places{'' if lockbox else ' (none of the lock box: not in the file either)'}:")
    for (way, why), v in sorted(ways.items(), key=lambda t: -len(t[1]))[:12]:
        u, n = np.unique(v, return_counts=True)
        say(f"    {way} - {why}: {', '.join(f'{b} {a}' for a, b in sorted(zip(u, n), key=lambda t: -t[1])[:6])}.")
    # the lines worth reading
    row = {(r["way"], r["kind"]): r for r in B.rows}
    say("IN SHORT" + (" (THE LOCK BOX)" if lockbox else "") + ":")
    b = row.get(("b", "ground inside the twin's own walls that the laser flew over"))
    if b and b["there"] + b["gone"]:
        say(f"  1. BUILDINGS: of {b['there'] + b['gone']:,.0f} sq ft inside the twin's walls the lidar's model calls {held(b)} built" + (". Worst: " + "; ".join(f"building {m['name']} ({m['sqft']:,.0f} sq ft, {100 * m['called']:.0f}% called), mostly for: {max(m['gates'], key=m['gates'].get)}" for m in K["miss"][:2]) if K["miss"] else "") + ".")
    p, c = row[("a", "ALL of the lidar's plant returns")], row[("a", "whole crowns of the lidar's")]
    say(f"  2. TREES: the twin can speak of {share(p['there'] + p['gone'], p['n'])} of the lidar's plant returns; of those {held(p, True)} stand in air it saw empty" + ("; how often it is wrong about that is not known" if not np.isfinite(D.wrong) else f" (one capture calls what stopped the other empty {100 * D.wrong:.0f}% of the time, {100 * D.wrong_hi:.0f}% at most)")
        + f"; {c['gone']:.0f} whole crowns of the {c['there'] + c['gone']:.0f} it can speak of are gone" + "".join(f"; the lidar has nothing over {held(only[k], True)} of the {only[k]['n']:,.0f} sq ft of {what} the twin saw" for k, what in (("high", "high plant"), ("low", "low things")) if k in only) + ".")
    t = low["under a crown"]
    if t["there"] + t["gone"]:
        say(f"  3. LOW RETURNS UNDER CROWNS: of {t['there'] + t['gone']:.0f} groups it can speak of {held(t, True)} stand in empty air; something stands at the rest.")
    for i, x in enumerate(B.short):
        say(f"  {i + 4}. {x[0].upper()}{x[1:]}")
    move = [c for c in B.consts if c["prefers"] not in (None, c["today"], "as it is") and not str(c["sure"]).startswith(("THIN", "CANNOT", "its bounds", "no gain", "one lot"))]
    say("  TO CHANGE (for the session that owns the file, and first on its own 49 lots: nothing is set by one lot): " + ("" if move else "NO number is shown to be better by more than its doubt."))
    for c in move[:4]:
        say(f"    {c['name']}, {c['file']}:{c['line']}: {c['today']} -> {c['prefers']}. {c['gain'][0].upper()}{c['gain'][1:]}.")
    may = [h for h in H if h["best_gain"] > 20 and not any(c["name"] == h["name"] for c in move)]
    if may:
        say("    worth a trial elsewhere, NOT SHOWN here: " + "; ".join(f"{h['name']} {j['constants'][h['name']]['value']} -> {h['best']} ({h['flips'][0]:+,.0f} sq ft of building found here, {h['flips'][1]:+,.0f} called wrongly)" for h in may[:3]) + ".")
    ask = [dict(c, line_of_code=f"{c['file']}:{c['line']}") for c in B.consts]
    j_ = lambda v: j_(v.tolist()) if isinstance(v, np.ndarray) else {str(a): j_(b) for a, b in v.items()} if isinstance(v, dict) else [j_(a) for a in v] if isinstance(v, (list, tuple)) else v.item() if isinstance(v, np.generic) else v
    clean_ = lambda v: None if isinstance(v, float) and not math.isfinite(v) else {a: clean_(b) for a, b in v.items()} if isinstance(v, dict) else [clean_(a) for a in v] if isinstance(v, list) else v
    ans = clean_(j_(dict(v=1, what="M7: the aerial lidar and the twin, spot by spot. PRIVATE: findings hold places (twin: x, y up, z metres; map: east, north, up metres)", lockbox=lockbox, folds_judged=[3] if lockbox else [0, 1, 2], left_out_of_lock_box=B.hid,
                          placed=dict(sd=D.at.sd, doubt_m=D.doubt, reach_m=D.see.R, halves=D.at.two, by="photos" if D.at.photos else "lidar", lidar_better_off_by=D.off, moved_m=D.slid), model={k: j.get(k) for k in ("modelAt", "build", "yearsBefore", "leaf", "photo", "sameKind", "photoOfModel")}, empty_wrong=D.wrong, findings=B.finds, table=B.rows, ground=tab or {}, constants=ask,
                          for_the_shade_session=list(SEND), said=[x.split("] ", 1)[1] for x in LINES])))
    json.dump(ans, open(out, "w"), indent=1)
    print(f"KEPT: {len(B.finds)} findings, private.", flush=True)
    return ans


def main():
    if "--selftest" in sys.argv:
        return selftest()
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ("clean", "twin_map", "air_locked", "air_second", "cells", "out"):
        a.add_argument(n)
    a.add_argument("--built")
    a.add_argument("--lockbox", action="store_true")
    a.add_argument("--beside", action="store_true")
    o = a.parse_args()
    for p in (o.clean, o.clean[:-4] + ".json", o.twin_map, o.cells, *(x for x in (o.air_locked, o.air_second, o.built) if x and x != "-")):
        if not os.path.exists(p):
            raise SystemExit(f"STOPPED: an input is not there: {os.path.basename(p)}")
    if o.air_locked == o.air_second == "-":
        raise SystemExit("STOPPED: at least one capture's air is wanted")
    run(o.clean, o.twin_map, (o.air_locked, o.air_second), o.cells, o.out, o.built, o.lockbox, o.beside)
    return 0


# ------------------------------------------------------------------ the made-up yard

def made_up(d, faults=True, seed=1, slip=0.0, boxed=False, like=None):
    """A yard with every answer known, in the map's metres: a house, a garage, a neighbour's shed, trees on a lawn that falls 2%;
    the laser's returns of it as it was WHEN FLOWN, and the twin of it as it is NOW. faults: the garage lies under a dense crown
    (the rule takes it for a tree); a shed was built since; a tree was felled since; two trees grew where the laser found none; the
    laser left low returns in empty air under a crown; a porch stands on posts; a hedge was planted since; the roofs reach 22 in past their walls, which the rule draws a foot out (its columns are wider than the roof); three crowns
    were cut back 4 ft all round; a bank falls 3 ft; the laser's ground is noisy to 1.5 in. slip: the twin's place on the map off by so
    much (m), as a fit may be: no finding may come of it. boxed: the garage lies in the lock box. like: the folder of
    a yard with the same cloud (its cells are taken, node is not run again, and its crowns are not measured again)."""
    rng = np.random.default_rng(seed)
    over = 0.55 if faults else 0.30                                                       # (the columns draw a roof's edge about a foot out, so the rule's 2 ft suits 1 ft eaves)
    h = lambda e, n: 100 + 0.02 * np.asarray(e) + 0.09 * np.maximum(0, np.asarray(e) - 12) + (0.9 / (1 + np.exp(-(np.asarray(n) + 9.0) / 0.10)) if faults else 0.0)
    house = lambda n, c, az, a, b, wall, **k: dict(name=n, c=np.array(c, float), az=az, a=a / 2, b=b / 2, wall=wall, base=float(h(*c)), **dict(dict(laser=True, twin=True, slope=0.35, open=False), **k))
    H = [house("house", (4, 3), 8, 11, 8, 2.8), house("garage", (-11, 3), -6, 5.4, 4.6, 2.5), house("next", (15, -4), 20, 6, 5, 2.4)]
    if faults:
        H += [house("built since", (-3, -5), 0, 3.6, 3.0, 2.4, laser=False), house("porch", (-16.8, -12.8), 0, 5.4, 5.0, 2.4, open=True)]
    tree = lambda p, R=2.2, laser=True, twin=True, cut=0.0: dict(p=np.array(p, float), R=R, laser=laser, twin=twin, cut=cut, r=0.16, h0=2.6, h1=8.5)
    c = 1.25 if faults else 0.0
    W = [tree((-15, 12), cut=c), tree((-7, 13), cut=c), tree((1, 12.5), cut=c), tree((9, 13)), tree((16, 10)), tree((17, 3)), tree((-17, -4)), tree((8, -6))]
    if faults:
        W += [tree((3, -13.5), 1.8, twin=False), tree((-12, -13), 1.8, laser=False), tree((13, -13), 1.8, laser=False), dict(tree((-11.2, 2.8), 4.3), r=0, dense=True, h0=3.6), dict(tree((7.2, 7.0), 1.6), r=0, h0=5.0)]
    rect = lambda b, q, more: (np.abs((q - b["c"]) @ np.array([[math.cos(math.radians(b["az"])), -math.sin(math.radians(b["az"]))], [math.sin(math.radians(b["az"])), math.cos(math.radians(b["az"]))]])) < np.array([b["a"], b["b"]]) + more).all(1)
    turn_ = lambda b: np.array([[math.cos(math.radians(b["az"])), math.sin(math.radians(b["az"]))], [-math.sin(math.radians(b["az"])), math.cos(math.radians(b["az"]))]])
    # the laser: 10 pulses a square metre, each given to what it meets on its way down
    n = int(10 * 60 * 48)
    G = np.stack([rng.uniform(-30, 30, n), rng.uniform(-24, 24, n)], 1)
    z, cls = h(*G.T) + rng.normal(0, (1.5 if faults else 0.4) * IN, n), np.full(n, 2)
    for t in W:
        if t["laser"] and t["r"]:
            k = (np.hypot(*(G - t["p"]).T) < 0.3) & (rng.random(n) < 0.9)
            z[k], cls[k] = z[k] + rng.uniform(0.5, 2.3, k.sum()), 1
    if faults:                                                                              # low returns in empty air under a crown
        for p in ((8.9, 11.7), (16.9, 11.2)):
            k = np.hypot(*(G - p).T) < 0.45
            z[k], cls[k] = z[k] + rng.uniform(0.8, 1.6, k.sum()), 1
    for b in H:
        if b["laser"]:
            k = rect(b, G, over)
            q = (G[k] - b["c"]) @ turn_(b).T
            z[k], cls[k] = b["base"] + b["wall"] + 0.12 + b["slope"] * (b["b"] + over - np.abs(q[:, 1])) + rng.normal(0, 0.02, k.sum()), 1
    P = [np.zeros((0, 7))]
    for t in W:
        if not t["laser"]:
            continue
        r = np.hypot(*(G - t["p"]).T)
        k = np.flatnonzero(r < t["R"] + 0.0)
        k = k[rng.random(len(k)) < (0.97 if t.get("dense") else 0.6)]
        for _ in range(2 if t.get("dense") else 1):
            zz = h(*t["p"]) + rng.uniform(t["h0"], t["h1"], len(k))
            P.append(np.c_[G[k], zz, np.full(len(k), 40), np.ones(len(k)), np.full((len(k), 2), -1)])
    P = np.concatenate(P)
    X = np.concatenate([P, np.c_[G, z, np.where(cls == 2, 90, 60), cls, np.full((n, 2), -1)]])
    key = np.unique(np.round(X[:, :2], 6), axis=0, return_inverse=True)[1].ravel()             # one pulse's returns, from the top down
    o = np.lexsort((-X[:, 2], key))
    X, key = X[o], key[o]
    st = np.flatnonzero(np.r_[True, np.diff(key) != 0])
    many = np.diff(np.r_[st, len(key)])
    X[:, 5], X[:, 6] = np.arange(len(key)) - np.repeat(st, many) + 1, np.repeat(many, many)
    cells = os.path.join(d, "cells")
    os.makedirs(cells, exist_ok=True)
    X.astype("<f4").tofile(os.path.join(cells, "made-points.f32"))
    json.dump(dict(x0=-30, y1=24, w=60, h=48, green=[[b["c"][0] - b["a"] - 1, b["c"][0] + b["a"] + 1, b["c"][1] - b["b"] - 1, b["c"][1] + b["b"] + 1] for b in H if b["laser"]]), open(os.path.join(cells, "made.json"), "w"))
    if like:
        assert open(os.path.join(cells, "made-points.f32"), "rb").read() == open(os.path.join(like, "cells", "made-points.f32"), "rb").read(), "not the same cloud"
        shutil.copytree(os.path.join(like, "cells"), cells, dirs_exist_ok=True)
    else:
        q = subprocess.run(["node", os.path.join(HERE, "tune-lidar.mjs"), "made", cells], capture_output=True, text=True)
        print("  " + q.stdout.strip().replace("\n", "\n  "))
        assert q.returncode == 0, q.stdout[-600:] + q.stderr[-600:]
    # the twin: the same yard as it is now, in a frame of its own whose tiles leave what is asked about out of the lock box
    want = np.array([[*b["c"], 0] for b in H] + [[*t["p"], 0] for t in W if t["r"]] + [[8.9, 11.7, 0], [16.9, 11.2, 0]] + ([[-10, -9, 0], [0, -9, 0]] if faults else []))
    for _ in range(4000):
        true = OM.matrix(rng.uniform(0, 6.28), (0, 0), 100.0, np.radians(0.2) * np.array([math.cos(1), math.sin(1)]), np.array([8.0 * rng.integers(-40, 40) + rng.uniform(0, 8), 0.4, 8.0 * rng.integers(-40, 40) + rng.uniform(0, 8)]))
        inv = np.linalg.inv(true)
        q = OM.laid(inv, want + [0, 0, 100])
        f = fold_of(q[:, 0], q[:, 2])[1]
        if (f != 3).all() and len(set(f[:len(H)].tolist())) >= 2 or boxed and f[1] == 3 and (f[:3] == 3).sum() == 1:
            break
    else:
        raise AssertionError("no frame leaves the yard out of the lock box")
    tw = lambda E: OM.laid(inv, np.asarray(E, float).reshape(-1, 3))
    F, C, E = [], [], []
    corners = tw([[a, b, c] for a in (-21, 21) for b in (-17, 17) for c in (98.5, 110)])
    o, top = np.floor(corners.min(0) * 10) / 10, corners.max(0)
    dims = np.ceil((top - o) / 0.1).astype(int)
    A, S = np.full(dims, 3, np.uint8), np.zeros(dims, np.uint8)

    def paint(Q, through=None, hit=None):
        i = np.floor((tw(Q) - o) / 0.1).astype(int)
        i = tuple(i[((i >= 0) & (i < dims)).all(1)].T)
        if through is not None:
            A[i] = through
        if hit is not None:
            S[i] = hit
    # nobody looked under the ground, higher than 26 ft, or past the yard's edge
    cx, cz = np.meshgrid((np.arange(dims[0]) + 0.5) * 0.1 + o[0], (np.arange(dims[2]) + 0.5) * 0.1 + o[2], indexing="ij")
    flat = np.stack([cx, np.zeros_like(cx), cz], -1).reshape(-1, 3)
    m = OM.laid(true, flat)
    gy = ((h(m[:, 0], m[:, 1]) - m[:, 2]) / true[2, 1]).reshape(cx.shape)
    yy = (np.arange(dims[1]) + 0.5) * 0.1 + o[1]
    A[(yy[None, :, None] < gy[:, None]) | (yy[None, :, None] > gy[:, None] + 8)] = 0
    A.transpose(0, 2, 1)[((np.abs(m[:, 0]) > 20) | (np.abs(m[:, 1]) > 16)).reshape(cx.shape)] = 0
    S[np.abs(yy[None, :, None] - gy[:, None]) < 0.06] = 3
    g3 = lambda a, b, c, s: np.stack(np.meshgrid(np.arange(-a, a, s), np.arange(-b, b, s), np.arange(0, c, s), indexing="ij"), -1).reshape(-1, 3)
    if faults:                                                                              # a hedge planted since
        Q = g3(1.2, 0.8, 1.2, 0.05)
        paint(np.c_[Q[:, :2] + [-3, 9], Q[:, 2] + h(Q[:, 0] - 3, Q[:, 1] + 9)], through=0, hit=3)
    for b in H:
        R = turn_(b)
        if b["open"]:                                                                       # a roof on posts: its underside, and nothing under it
            Q = g3(b["a"] + over, b["b"] + over, 6.0, 0.08)
            paint(np.c_[Q[:, :2] @ R + b["c"], Q[:, 2] + b["base"] + b["wall"]], through=0, hit=0)
            Q = g3(b["a"], b["b"], 0.2, 0.05)
            paint(np.c_[Q[:, :2] @ R + b["c"], Q[:, 2] + b["base"] + b["wall"]], through=0, hit=3)
            continue
        Q = g3(b["a"], b["b"], 9.0, 0.07)
        paint(np.c_[Q[:, :2] @ R + b["c"], Q[:, 2] + b["base"]], through=0, hit=0)               # inside, and over the roof: not seen
        ring = g3(b["a"] + over, b["b"] + over, 9.0, 0.09)
        ring = ring[ring[:, 2] > b["wall"] + 0.1]
        paint(np.c_[ring[:, :2] @ R + b["c"], ring[:, 2] + b["base"]], through=0, hit=0)
        for nn, half, out in (([0, 1], b["a"], b["b"]), ([0, -1], b["a"], b["b"]), ([1, 0], b["b"], b["a"]), ([-1, 0], b["b"], b["a"])):
            p, al = np.array(nn, float) @ R, np.array([-nn[1], nn[0]], float) @ R
            for s_, t_, u_ in ((out, 0, b["wall"]), (out + over, b["wall"] - 0.05, b["wall"] + 0.12)):         # the wall; the gutter at the roof's end
                u, v = (x.ravel() for x in np.meshgrid(np.arange(-half, half, 0.05), np.arange(t_, u_, 0.05)))
                paint(np.c_[b["c"] + p * s_ + u[:, None] * al, b["base"] + v], through=0, hit=3)
            mid = tw([[*(b["c"] + p * (out + rng.normal(0, 0.01))), b["base"] + b["wall"] / 2]])[0]
            nr, a_, up_ = TC.frame_of(inv[:3, :3] @ np.r_[p, 0.0])
            nu, nv = int(2 * half / SQ), int(b["wall"] / SQ)
            C.append((np.full(nu * nv, len(F)), np.repeat(np.arange(nu), nv), np.tile(np.arange(nv), nu)))
            if nn[0] == 0:
                e = b["c"] + p * (out + over)
                E.append(dict(a=tw([[*(e - al * half), b["base"] + b["wall"] + 0.10]])[0], b=tw([[*(e + al * half), b["base"] + b["wall"] + 0.10]])[0], normal=nr, face=len(F), over=over, judges=TC.BIT["eave_place"] | TC.BIT["eave_height"]))
            F.append(dict(centre=mid, normal=nr, along=a_, up=up_, half_l=nu * SQ / 2, half_h=nv * SQ / 2, nu=nu, nv=nv, mark=TC.OK, prov=3, passes=6, judges=TC.BIT["placing"] | TC.BIT["wall_place"], b=b["name"]))
    T = []
    for t in W:
        g0 = float(h(*t["p"]))
        if not t["twin"]:
            continue
        if t["r"]:
            q = g3(t["r"], t["r"], 4.0, 0.05)
            q = q[np.hypot(q[:, 0], q[:, 1]) < t["r"]]
            paint(np.c_[q[:, :2] + t["p"], q[:, 2] + g0], through=0, hit=3)
            T.append(dict(foot=tw([[*t["p"], g0]])[0], h0=0.4, h1=3.5, r=t["r"], prov=3, passes=6, pole=False, judges=TC.BIT["placing"] | TC.BIT["trunk_place"] | TC.BIT["trunk_across"]))
        R_ = t["R"] - t["cut"]
        k = 1500
        a, rr, zz = rng.uniform(0, 2 * np.pi, k), R_ * np.sqrt(rng.random(k)), rng.uniform(t["h0"], min(t["h1"], 8.4), k)
        c0 = np.c_[t["p"][0] + rr * np.cos(a), t["p"][1] + rr * np.sin(a), g0 + zz]
        paint((c0[:, None] + rng.uniform(-0.15, 0.15, (k, 24, 3))).reshape(-1, 3), through=1)            # among twigs few passes can say
        paint((c0[:400, None] + rng.normal(0, 0.05, (400, 8, 3))).reshape(-1, 3), through=0, hit=3)
    os.makedirs(d, exist_ok=True)
    for name, cut in (("locked", 0), ("second", 7)):
        np.savez(os.path.join(d, f"r-air-{name}.npz"), origin=o + [0.1 * cut, 0, 0], cell=0.1, dims=np.array(A[cut:].shape), through=A[cut:], hit=S[cut:], unsaid=np.zeros_like(A[cut:]), lines=A[cut:], said=np.array(json.dumps({"need": 2, "met": True, "false_empty_flat_pct": 0.1})))
    x, zz = (v.ravel() for v in np.meshgrid(np.arange(math.floor(o[0] / SQ), math.ceil(top[0] / SQ)), np.arange(math.floor(o[2] / SQ), math.ceil(top[2] / SQ))))
    P = np.stack([(x + 0.5) * SQ, np.zeros(len(x)), (zz + 0.5) * SQ], 1)
    for _ in range(5):
        m = OM.laid(true, P)
        P[:, 1] += h(m[:, 0], m[:, 1]) - m[:, 2]
    k = (np.abs(m[:, 0]) < 19) & (np.abs(m[:, 1]) < 15.5) & ~np.any([rect(b, m[:, :2], 0.1) for b in H if not b["open"]], 0)
    parts = dict(f={a: np.array([f[a] for f in F]) for a in F[0]}, c=dict(zip(("face", "cu", "cv"), (np.concatenate(v) for v in zip(*C)))))
    parts["c"]["state"] = np.full(len(parts["c"]["face"]), TC.FACE)
    lo = np.stack([h(m[k, 0] + a, m[k, 1] + b) for a in (-0.15, 0.15) for b in (-0.15, 0.15)]).min(0)
    hi = np.stack([h(m[k, 0] + a, m[k, 1] + b) for a in (-0.15, 0.15) for b in (-0.15, 0.15)]).max(0)
    step = hi - lo > 3 * IN
    nq = int(k.sum())
    parts["g"] = dict(ix=x[k], iz=zz[k], y=P[k, 1] + rng.normal(0, 0.3 * IN, nq), gx=np.zeros(nq), gz=np.zeros(nq), lo=lo - 100, hi=hi - 100, step=step, kind=np.zeros(nq, np.uint8), prov=np.full(nq, 3), e_rand=np.full(nq, 0.3 * IN), e_shared=np.full(nq, 0.5 * IN), judges=np.where(step, 0, TC.BIT["ground_height"] | TC.BIT["placing"]).astype(np.uint32), comp=np.zeros(nq, int))
    parts["t"] = {a: np.array([t[a] for t in T]) for a in T[0]}
    parts["t"]["dir"] = np.tile(inv[:3, 2], (len(T), 1))
    parts["e"] = {a: np.array([e[a] for e in E]) for a in E[0]}
    porch = [b for b in H if b["open"]]                                                         # (its roof, as the video's own flat pieces)
    q = np.concatenate([np.c_[(g3(b["a"], b["b"], 0.2, 0.3)[:, :2]) @ turn_(b) + b["c"], np.full(len(g3(b["a"], b["b"], 0.2, 0.3)), b["base"] + b["wall"])] for b in porch]) if porch else np.zeros((0, 3))
    parts["p"] = dict(c=tw(q) if len(q) else q, n=np.tile([0.0, 1, 0], (len(q), 1)))
    parts["z"] = dict(pole=np.zeros((0, 4)), erased=np.zeros((0, 3), np.int32))
    for a, xz in (("f", parts["f"]["centre"][:, [0, 2]]), ("g", P[k][:, [0, 2]]), ("t", parts["t"]["foot"][:, [0, 2]]), ("e", 0.5 * (parts["e"]["a"] + parts["e"]["b"])[:, [0, 2]])):
        parts[a]["zone"], parts[a]["fold"] = fold_of(*xz.T)
    names = parts["f"].pop("b")
    tmp = os.path.join(d, "a")
    os.makedirs(tmp, exist_ok=True)
    shutil.copy(os.path.join(d, "r-air-locked.npz"), os.path.join(tmp, "air-locked.npz"))
    nt = len(T)
    if not like:
        air = TC.Air([os.path.join(tmp, "air-locked.npz")])                                  # (both captures saw the same here)
        rin, rout, sh = TC.crown_reach(parts["t"], TC.crown_blocks(air, parts["f"]["centre"][:0]))
        K = dict(trunk=np.repeat(np.arange(nt), 12 * TC.BANDS), sector=np.tile(np.repeat(np.arange(12), TC.BANDS), nt), band=np.tile(np.arange(TC.BANDS), 12 * nt), rin=rin.ravel(), rout=rout.ravel(), shared=sh.ravel())
        K["zone"], K["fold"] = parts["t"]["zone"][K["trunk"]], parts["t"]["fold"][K["trunk"]]
        K["judges"] = TC.bits(crown_in=np.isfinite(K["rin"]), crown_out=np.isfinite(K["rout"]))
        parts["k"] = K
    TC.write_clean(os.path.join(d, "r-clean.npz"), parts, {})
    nudge = lambda s, a: np.r_[np.c_[np.eye(3), [s * math.cos(a), s * math.sin(a), 0]], [[0, 0, 0, 1]]] @ true
    of = np.array([sorted(set(names)).index(v) for v in names])
    halves = [dict(M=nudge(0.04 + slip, 0.7 + 3.1 * i * (slip == 0)).ravel().tolist(), faces=np.flatnonzero(of % 2 == i).tolist(), trunks=list(range(i, nt, 2))) for i in (0, 1)]
    json.dump(dict(v=1, ok=True, M=nudge(slip, 0.7).ravel().tolist(), sd=dict(shift_m=0.05 + slip, turn_deg=0.1, height_m=0.03, tilt_deg=0.05), halves=halves), open(os.path.join(d, "r-twin-map.json"), "w"))
    return d


def selftest():
    import re
    top = tempfile.mkdtemp()
    try:
        def go(name, lockbox=False, again=False, **k):
            d = os.path.join(top, name)
            if not again:
                os.makedirs(d)
                made_up(d, **k)
            print(f"== {name}{', the lock box' if lockbox else ''}", flush=True)
            j = lambda n: os.path.join(d, n)
            R = run(j("r-clean.npz"), j("r-twin-map.json"), (j("r-air-locked.npz"), j("r-air-second.npz")), j("cells"), j("out.json"), lockbox=lockbox)
            assert json.load(open(j("out.json")))["v"] == 1
            for s in LINES:
                assert len(s) <= 890 and not re.search(r"\d\.\d{3,}", s), s                           # nothing finer than a hundredth, so no place
            return R, {(f["kind"], f["why"].split(":")[0].split(",")[0]): f for f in R["findings"]}
        R, F = go("faults", faults=True)
        kinds = [k[0] for k in F]
        C = {c["name"]: c for c in R["constants"]}
        T = {r["kind"]: r for r in R["table"]}
        g = [f for f in R["findings"] if f["kind"] == "building" and f["sqft"] > 200]
        assert g and g[0]["why"].startswith("the rule") and g[0]["missed_sqft"] > 100, "the garage under a crown is not found, or not laid to the rule"
        assert ("building", "changed since the flight") in F, "the shed built since is not told from one the rule misses"
        assert ("crown", "changed since the flight") in F, "the felled tree is not found"
        assert "low thing under a crown" in kinds, "returns in empty air are not found"
        assert [f for f in R["findings"] if f["kind"] == "plant"], "the trees grown since are not found"
        assert "roof open beneath" in kinds and "low thing" in kinds, "the porch, or the hedge planted since"
        assert not [k for k in kinds if k in ("roof", "building side", "trunk")], kinds
        near_ = C["WALL_INSET_M"]["here"]
        assert "roofTop" in C, "a tree's height given for a roof's is not found"
        far = {m: next(r[m] for r in R["table"] if r["kind"] == "roof edges and walls") for m in ("ret", "gutter")}
        assert abs(far["ret"] - 0.55) < 0.08 and abs(far["gutter"] - 0.55) < 0.05, far
        assert T["one ground return's noise"]["sigma_in"] > 1.1, T["one ground return's noise"]
        s = T["steps and banks"]
        assert s["above_in"][0] < -1.5 and s["below_in"][0] > 1.5, s
        assert sum(f["kind"] == "crown edge" and "past" in f["what"] for f in R["findings"]) >= 2, "crowns cut back all round are not found"
        assert not [c for c in R["constants"] if c["name"] == "WALL_INSET_M" and c["prefers"] is not None], "one building's eaves are given as an answer"
        lot = lambda d, m="r-twin-map.json": Lot(os.path.join(d, "r-clean.npz"), os.path.join(d, m), (os.path.join(d, "r-air-locked.npz"), os.path.join(d, "r-air-second.npz")), os.path.join(d, "cells"), "")
        # a tree felled among others whose crowns the lidar's own outlines join to it
        D, B = lot(os.path.join(top, "faults")), Book("")
        D.L.crown = np.where(D.L.crown >= 0, 0, -1)
        trees(D, B)
        assert "canopy" in [f["kind"] for f in B.finds] and not [f for f in B.finds if f["kind"] == "crown"], "a tree felled beside others is not found"
        # the garage in the lock box: not a word of it, and told of alone when the box is opened
        R, F = go("boxed", faults=True, boxed=True, like=os.path.join(top, "faults"))
        fold = lambda R: {int(fold_of([f["twin"][0]], [f["twin"][2]])[1][0]) for f in R["findings"]}
        assert R["left_out_of_lock_box"] >= 1 and 3 not in fold(R) and not [f for f in R["findings"] if f["kind"] == "building" and f["why"].startswith("the rule")] and not any("building" in s and "split (why 5)" in s for s in LINES)
        R, F = go("boxed", lockbox=True, again=True)
        assert fold(R) == {3} and [f for f in R["findings"] if f["kind"] == "building" and f["why"].startswith("the rule")], "the lock box, opened, does not tell of the garage"
        # a yard with none of it, and the twin laid 4 in off: nothing may be found
        R, F = go("none", faults=False, slip=0.10)
        T = {r["kind"]: r for r in R["table"]}
        C = {c["name"]: c for c in R["constants"]}
        assert not R["findings"], [(f["kind"], f["what"], f["why"]) for f in R["findings"]]
        # (the roofs reach 10 in less here: the inset the rule would need must be as much less, whatever the columns add to both)
        assert 0.15 < near_ - C["WALL_INSET_M"]["here"] < 0.38 and "roofTop" not in C, (near_, C["WALL_INSET_M"])
        far = {m: T["roof edges and walls"][m] for m in ("ret", "gutter")}
        assert abs(far["ret"] - 0.3) < 0.08 and abs(far["gutter"] - 0.3) < 0.05, far
        assert T["one ground return's noise"]["sigma_in"] < 0.8 and "steps and banks" not in T
        # THE TWIN LAID BY PHOTOS: M may hold a size, and the way back is its inverse; a placing that is out is seen to be, and
        # too far out it stops
        d = os.path.join(top, "none")
        J = json.load(open(os.path.join(d, "r-twin-map.json")))
        M = np.array(J["M"]).reshape(4, 4)

        def photos(name, move=0.0, size=1.0):
            X = np.r_[np.c_[np.eye(3), [0.6 * move, 0.8 * move, 0]], [[0, 0, 0, 1]]] @ M
            X[:3, :3] *= size
            json.dump(dict(J, M=X.ravel().tolist(), by="photos", sd=dict(shift_m=0.05, turn_deg=0.1), halves=[dict(M=X.ravel().tolist(), faces=[], trunks=[])] * 2), open(os.path.join(d, name), "w"))
            return name
        A = Place(os.path.join(d, photos("sized.json", size=1.02)), TC.Clean(os.path.join(d, "r-clean.npz"), box="lock box"))
        P = np.random.default_rng(5).uniform(-40, 40, (50, 3))
        assert np.allclose(A.to_twin(A.to_map(P, 0))[0], P) and A.photos and not A.two and abs(A.size - 1.02) < 1e-9
        D = lot(d, photos("near.json"))
        assert D.doubt < 0.2 and D.see.R < 0.4 and not D.slid, (D.doubt, D.off)
        far = lot(d, photos("out.json", move=0.60))
        assert far.slid and OM.apart(far.at.M[0], M, P)[0] < 0.25 and abs(far.slid - 0.60) < 0.25, (far.slid, far.off)
        try:
            json.dump(dict(json.load(open(os.path.join(d, "near.json"))), sd=dict(shift_m=0.6)), open(os.path.join(d, "unsure.json"), "w"))
            lot(d, "unsure.json")
            raise AssertionError("a placing sure to 2 ft was used")
        except SystemExit as e:
            assert "may be out by" in str(e)
        # the twin's own noise, 3.5 in from place to place, is no step the lidar rounds off
        G, B = D.C.T["g"], Book("")
        N = ndimage.gaussian_filter(np.random.default_rng(9).normal(0, 1, (400, 400)), 1.0)
        G["y"] = G["y"] + (N / N.std())[G["ix"] % 400, G["iz"] % 400] * 0.09
        ground(D, B)
        assert not [r for r in B.rows if r["kind"] == "steps and banks" and r["told"]] and sum(f["kind"] == "step or bank" for f in B.finds) <= 2, "the twin's own noise reads as steps rounded off"
        # --beside: a step 20 in high the lidar has smoothed away is counted and sized; not asked for, not a word more than before
        e = np.random.default_rng(3).uniform(-8, 8, 600)
        X = np.c_[e, np.zeros(600), np.where(e > 0, 20 * IN, 0)]
        for on in (False, True):
            D.beside, B, was = on, Book(""), len(LINES)
            steps(D, B, 10 * IN - X[:, 2], np.ones(600, bool), e > 0, np.abs(e), np.zeros(600, int), np.full(600, 20 * IN), X, X, None, None)
            K = [r for r in B.rows if r["kind"] == "steps only the twin has"]
            assert len(LINES) - was == 1 + on and len(K) == on, LINES[was:]
        assert K[0]["n"] == K[0]["five_in"] == 1 and abs(K[0]["twin_in"][0] - 20) < 0.2 and abs(K[0]["lidar_in"][0]) < 0.2 and len(LINES[was]) < 890, K
        # an input that is not settled stops it
        json.dump(dict(J, ok=False), open(os.path.join(d, "bad.json"), "w"))
        try:
            run(os.path.join(d, "r-clean.npz"), os.path.join(d, "bad.json"), (os.path.join(d, "r-air-locked.npz"), "-"), os.path.join(d, "cells"), os.path.join(d, "x.json"))
            raise AssertionError("a placing that is not settled was used")
        except SystemExit as e:
            assert "not settled" in str(e)
        print(f"tune_lidar: ok ({time.time() - T0:.0f} s)")
        return 0
    finally:
        shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
