"""
SOLIDS AND PLANTS AS THE MAPS ARE GIVEN THEM, AGAINST THE CLEAN TWIN (core session, 2026-12-23; docs/TWIN-TUNING.md, M5, M6).

Everything here is on the PRODUCT ledger: the walks as they lie on the map (the study pack's folders, moved there by
twin-onref.mjs), the twin put on the map once (twin-map.json). One part asks the DEPTH ledger as well (each moment's own
photo placing), only to say WHY a wall is drawn where it is, and says so.

  1. SOLIDS. Along every foot of wall the twin may judge, a line square to it: how far past the wall the map's solid runs on
     without a gap (outward: the bulge), into air the twin saw empty or into something that stands there; and how much of the
     wall has a solid square within a foot. The squares the wall itself runs through are right and count for nothing. Then
     WHERE THE BULGE COMES FROM, part by part: the real cells' own scatter with NO LEAN AT ALL (the middle of each wall and
     distance put on the wall, each picture's distances off it turned about it at random; it alone can read 2-3 ft wide by
     the squares' rule); their lean; cells over 4 ft off or stopped by a plant; cells that looked at something else; ARCore's
     own walls. A CELL'S LEAN IS READ BY HOW FAR THE WALL TRULY WAS, of all the cells: BUILT_MAX_M asks the distance AS READ, so of a
     wall just past it only what reads too near gets in, and a scatter alone would pass for a lean. Then whether the whole
     is laid wrong or drawn too wide, what the squares out there are made of, and every number of the drawing tried, fitted on
     some walks and places, judged on others. The squares are drawn again here by surfaces.py's own rule (built_of and "the
     walks' walls first"); the selftest holds the two to each other square by square. The lidar's part of the map's solids is
     read from the finished map, never drawn.
  2. PLANTS. Every walk's boxes made again by plants.py itself, pooled by plants-pool.mjs itself; each cubic foot of them
     looked up in the evidence of tune_evidence.py: a plant stands there, the air was seen empty, a wall, or nobody saw. By
     how far the phone was, height, label, times seen, walks. Whole squares read some false with nothing wrong: the same boxes are
     drawn again WITH EVERY POINT THAT LIES IN EMPTY AIR TAKEN OUT (an oracle, no rule), and what they read is printed beside
     each number ("at best"): what is false then is the drawing's, not the phone's. Crowns are judged by their reach from the
     trunk outward (Clean.crown_at): a limb 2 ft to the side is no error, 2 ft farther out in air seen empty is; what stands
     past a crown the twin knows and is another thing is none.
  3. OPEN AIR the walks claimed (seen, seenHigh, clearHigh) where the twin says something stands.
  4. TRUNKS: trunks.py's on the same points, against the twin's.
  5. All of it for each walk alone and for the walks together.

    python -I scan/tools/tune_shapes.py <pack dir> <grid dir> <evidence dir> <clean.npz> <twin-map.json> <out.json>
        (options last) [--walks id,id]  [--made <run folder with structures.json or surfaces-map.json>]  [--only solids,plants,air,trunks]
        [--raw <dir with raw-<walk>>]  [--placed walk-*.npz]  [--lag lag-*.npz]  [--mend <dir with mend-<walk>>]
        [--air-rules]  [--anyway]  [--lockbox --rule <key> ...]
    python -I scan/tools/tune_shapes.py --selftest

The pack dir is the study pack untarred: m<n>-dirs.txt, m<n>-<walk> folders, m<n>-lidar.json, m<n>-edits.json. clean.json lies
beside clean.npz. --made: a run folder of S12's bench (maps-<name>: structures.json and plants-<walk>.json, the walks' open
air by today's plants.py) or the first walk's folder after surfaces.py; without it the open air is the pack's, of the day it
was packed. Needs node on the path (the pooling). Fold 3 is left out of every number about the twin and every fit unless
--lockbox, which prints fold 3 alone, fits nothing there, and tries only the rules named by --rule (their keys as the open run
printed them, "far=26" or "BUILT_MAX_M=4+kept"). The out file is counts, but PRIVATE all the same. The log: counts, distances
and shares only.
"""
import argparse
import base64
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ground_fill as GF     # noqa: E402
import plants as PL          # noqa: E402
import segment_study as SS   # noqa: E402
import surfaces as SF        # noqa: E402
import trunks as TR          # noqa: E402
import tune_clean as TC      # noqa: E402
import tune_common as TU     # noqa: E402
import tune_evidence as TE   # noqa: E402

FT, IN = 0.3048, 0.0254
SQ = SF.CELL                                   # the map's squares, 1 ft
NONE, PLANT, BUILT, EMPTY = TE.NONE, TE.PLANT, TE.BUILT, TE.EMPTY
JOBS = min(4, os.cpu_count() or 1)
REACH_FT = 8.0                                 # how far off a wall, either way, its squares are looked at
STEP_FT = 0.125                                # every inch and a half along that line
GAP_FT, OFF_FT = 1.0, 3.0                      # a gap of over a foot ends what is joined to a wall; a wall drawn up to 3 ft off it is still that wall
OWN_FT = 4.0                                   # a cell within this of the wall it looked at measured that wall (past it, something else)
WORTH_GOES, WORTH_STAYS, FLOOR = 0.60, 0.80, 0.13          # docs/TWIN-TUNING.md 5: a bin under 60% right goes, over 80% stays; the second is let down by what a record without a fault loses there to its squares, 13 points at the most
PLANT_LOSS, SOLID_LOSS = 0.03, 0.05            # and what a rule may cost: 3 points of true plant, 5 of wall found
FAR_FT = (0, 6.5, 13, 20, 26, 33, 49, 1e9)     # the phone's distance
FROM_FT = (0, 6.5, 10, 13, 16.4, 26, 1e9)      # and from walls, truly (BUILT_MAX_M ends the drawing's at 16.4 ft AS READ)
HIGH_FT = (0, 3, 8, 15, 30, 1e9)
SAY_FT = (0, 8, 15, 30, 1e9)                   # how often the twin has a word for a cell, by height
RATE_LEAST, RATE_CELLS, RATE_ZONES = 0.02, 100, 5          # under this share, on fewer cells or zones, it cannot be told (tune-score.mjs's own)
T0 = time.time()


SAID = []


def say(s):
    """One line of the log; a list too long for a line goes on in the next, cut at a "; ". """
    while s:
        k = len(s) if len(s) <= 870 else max(s.rfind("; ", 200, 868) + 1, 0) or 870
        SAID.append(f"[{time.time() - T0:4.0f} s] {s[:k]}"); print(SAID[-1], flush=True); s = "      " + s[k:].strip() if s[k:].strip() else ""


def names(edges, unit="ft"):
    return [f"{a:g}-{b:g} {unit}" if b < 1e8 else f"over {a:g} {unit}" for a, b in zip(edges[:-1], edges[1:])]


def where(name, file="surfaces.py", as_=None):
    """A rule's home, "surfaces.py:224", found in the file as it stands now."""
    try:
        for i, l in enumerate(open(os.path.join(HERE, file), encoding="utf8"), 1):
            if re.search(as_ or rf"^(export const )?{name}\b", l):
                return f"{file}:{i}"
    except OSError:
        pass
    return f"{file}:?"


@contextlib.contextmanager
def changed(mod, **k):
    old = {n: getattr(mod, n) for n in k}
    try:
        for n, v in k.items():
            setattr(mod, n, v)
        yield
    finally:
        for n, v in old.items():
            setattr(mod, n, v)


def pct(a, b=1.0):
    return f"{100 * a / b:.0f}%" if b > 0 and np.isfinite(a) else "-"


# ------------------------------------------------------------------ how sure, and a rule judged where it was not fitted

def ratio(a, b, stretch, zone, less=None):
    """How sure sum(a) / sum(b) is (tune_common.sure), pieces of evidence first put together by stretch and zone. less: another
    (a, b) to take from it, the two drawn together."""
    cols = [np.asarray(q, np.float64) for q in ((a, b) + (tuple(less) if less else ()))]
    k = np.zeros(len(cols[0]), bool)
    for c in cols:
        k |= c != 0
    if not k.any():
        return None
    s, si = np.unique(np.asarray(stretch)[k], return_inverse=True); z, zi = np.unique(np.asarray(zone)[k], return_inverse=True)
    u, q = np.unique(si.astype(np.int64) * len(z) + zi, return_inverse=True)
    c = [np.bincount(q, v[k], len(u)) for v in cols]
    r = lambda w, i: (w * c[i]).sum() / max((w * c[i + 1]).sum(), 1e-12)  # noqa: E731
    return TU.sure((lambda w: r(w, 0) - r(w, 2)) if less else (lambda w: r(w, 0)), s[u // len(z)], z[u % len(z)], n=200)


def middling(v, stretch, zone, unit=" in", d=1):
    """The middle of v (a value a wall, or a wall and a picture) as text, with how sure it is"""
    v = np.asarray(v, float); k = np.isfinite(v)
    return told(TU.sure(lambda w: TU.middle(v[k], w), np.asarray(stretch)[k], np.asarray(zone)[k], n=200), 1, unit, d) if k.any() else "none"


def told(q, scale=100, unit="%", d=0):
    if q is None:
        return "nothing to say it by"
    if not np.isfinite(float(q["lo"])):
        return f"{float(q['at']) * scale:.{d}f}{unit} (THIN: cannot say)"
    return f"{float(q['at']) * scale:.{d}f}{unit} ({float(q['lo']) * scale:.{d}f} to {float(q['hi']) * scale:.{d}f}{'; THIN: cannot say' if q['thin'] else ''})"


def held_out(tab, base, cost, fold, walk, loss, least=0.0):
    """A RULE FITTED ON SOME WALKS AND PLACES, JUDGED ON THE OTHERS. tab: {setting: (units, 3) of bad, good, size}; cost(bad,
    good, size) -> the number wanted small. For each walk and fold the setting is chosen on the OTHER walks and the OTHER
    folds: the least cost among those that keep all but `loss` of the good; a gain under a twentieth of the cost, or under
    `least`, is none. (One walk, or a pool: other folds only.)
    -> (the units as those choices leave them, how often each was chosen, the choice on all that is counted)"""
    walks, folds = np.unique(walk), np.unique(fold)

    def best(k):
        s = {n: t[k].sum(0) for n, t in tab.items()}
        ok = [n for n in s if s[n][1] >= (1 - loss) * s[base][1]]
        c = {n: cost(*s[n]) for n in ok}
        at = min(ok, key=lambda n: (round(c[n], 6), n != base))
        return at if c[at] < 0.95 * c[base] and c[at] < c[base] - least else base
    out, picks = np.zeros_like(tab[base]), Counter()
    for w in walks:
        for f in folds:
            test = (walk == w) & (fold == f)
            train = (fold != f) & ((walk != w) | (len(walks) == 1))
            if not test.any():
                continue
            p = best(train) if train.any() else base
            picks[p] += 1
            out[test] = tab[p][test]
    return out, picks, best(np.ones(len(fold), bool))


def chosen(picks, final):
    """What the end of the log says of a rule: how often the walks and places it was not judged on chose THIS one."""
    n = sum(picks.values()); k = picks.get(final, 0)
    return f"chosen {k} of {n} times where it was not judged" + ("" if 2 * k > n else ": THE CHOICE TURNS ON THE PLACES, so the gain said is that of whichever was chosen, not of this one")


def as_named(title, tab, cost, stretch, zone, word):
    """IN THE LOCK BOX nothing is fitted: each rule named (--rule) against what stands, and nothing else. -> (kept, a line)"""
    b, L, J = tab["as it is"], [], []
    for k, t in tab.items():
        if k != "as it is":
            of = (lambda x: x[:, 0] + x[:, 1]) if title.startswith("PLANTS") else (lambda x: x[:, 2])
            q = ratio(t[:, 0], of(t), stretch, zone, less=(b[:, 0], of(b))); g = t[:, 1].sum() / max(b[:, 1].sum(), 1e-9)
            L.append(f"{word.get(k, k)}: {cost(*b.sum(0)):.3f} -> {cost(*t.sum(0)):.3f} (change {told(q, 1, '', 3)}), true kept {pct(g)}"); J.append(dict(rule=k, before=float(cost(*b.sum(0))), after=float(cost(*t.sum(0))), change=[float(q[x]) for x in ("at", "lo", "hi")] if q else None, kept=float(g), thin=bool(q["thin"]) if q else True))
    x = f"{title}, IN THE LOCK BOX, nothing fitted: " + ("; ".join(L) or f"as it is {cost(*b.sum(0)):.3f}; no rule was named (--rule)")
    say("  " + x)
    return dict(named=J, as_it_is=float(cost(*b.sum(0)))), x


# ------------------------------------------------------------------ the twin, on the map

class Twin:
    """The twin's place on the map, its things, and its evidence on the fused grid. `mine`: what may be counted (all but the
    lock box; with --lockbox, the lock box alone)."""

    def __init__(self, grid, ev, clean, on_map, box="", anyway=False):
        on = json.load(open(on_map))
        if on.get("ok") is False:
            say("THE PLACING OF THE TWIN ON THE MAP SAYS OF ITSELF THAT IT IS NOT TO BE TRUSTED" + (": gone on with, as asked." if anyway else "; stopped (--anyway goes on)."))
            if not anyway:
                raise SystemExit(1)
        self.box = box
        self.M = np.array(on["M"], float).reshape(4, 4); self.back = np.linalg.inv(self.M)
        self.sd = float((on.get("sd") or {}).get("shift_m") or 0.1)
        if not self.sd < 1:
            say("MIND: the placing does not say how sure it is (or over 3 ft): 4 in is taken for a right record's own floor."); self.sd = 0.1
        G = self.G = TE.read_grid(grid)
        j = json.load(open(os.path.join(ev, "evidence.json")))
        if (j["w"], j["h"], j["nz"]) != (G["w"], G["h"], G["nz"]) or abs(j["z0"] - G["z0"]) > 1e-3:
            raise SystemExit("the evidence was made on another grid")
        if j.get("placed") is False or False in (j.get("met") or []):
            say("MIND: the evidence says a capture's own calibration was not met, or that it was made on an untrusted placing.")
        n, shape = G["w"] * G["h"], (G["h"], G["w"], G["nz"])
        rd = lambda f, t="u1": np.fromfile(os.path.join(ev, f), t)  # noqa: E731
        self.v, self.fill, self.trunk, self.flip = (rd(f"ev-{k}.u8") for k in ("verdict", "fill", "trunk", "flip"))
        f = os.path.join(ev, "ev-why.u8"); why = np.fromfile(f, "u1") if os.path.exists(f) else None
        if why is None:
            say("MIND: the evidence has no ev-why: cells the twin COULD not speak of (against a wall, never looked at) are taken as cells it was silent on.")
        for k, a in (("verdict", self.v), ("fill", self.fill), ("trunk", self.trunk), ("flip", self.flip)):
            if len(a) != n * G["nz"]:
                raise SystemExit(f"ev-{k} is not the size of the grid")
        # an opening inside a crown (plant within 5 ft on three sides or more) is neither right nor wrong (tune-score.mjs openings)
        P = (self.v == PLANT).reshape(shape)
        sides = np.zeros(shape, np.uint8)
        for ax in (0, 1):
            for way in (1, -1):
                k = np.zeros(shape, bool)
                for d in (1, 2, 3):
                    a, b = [slice(None)] * 3, [slice(None)] * 3
                    a[ax], b[ax] = (slice(0, -d), slice(d, None)) if way > 0 else (slice(d, None), slice(0, -d))
                    k[tuple(a)] |= P[tuple(b)]
                sides += k
        gap = (self.v == EMPTY) & (sides.ravel() >= 3)
        self.v = np.where(gap, NONE, self.v).astype(np.uint8)
        self.can = (self.v != NONE) | (~np.isin(why, (1, 5, 6)) & ~gap if why is not None else ~gap)          # (could it have said anything: not where no look went, against a wall or the ground, set aside, or an opening)
        self.fair, self.told_plant, self.told_empty = (np.ones(len(self.v), np.float32) for _ in range(3)); self.wide = np.zeros(len(self.v), np.float32)          # (how_often: till then, every cell alike)
        self.C = TC.Clean(clean, box=box); self.all = self.C if box else TC.Clean(clean, box="lock box")      # (`all`: where things stand, never a judge)
        self.T = TE.things_of(clean)
        # the ground a height is counted from: the clean twin's own where it has it, else the lidar's
        g = np.full(n, np.nan)
        if len(self.T["ground_y"]):
            p = self.to_map(np.c_[self.T["ground_xz"][:, 0], self.T["ground_y"], self.T["ground_xz"][:, 1]])
            i = self.square(p[:, 0], p[:, 1]); k = i >= 0
            c = np.bincount(i[k], minlength=n)
            with np.errstate(all="ignore"):
                g = np.bincount(i[k], p[k, 2], n) / c
        self.twin_ground = np.isfinite(g)
        self.g = np.where(self.twin_ground, g, G["ground"].ravel())
        E, N = np.meshgrid(G["east"], G["north"])
        x = np.stack([E, N, np.where(np.isfinite(self.g), self.g, np.nanmedian(self.g)).reshape(E.shape)], -1).reshape(-1, 3)
        x = self.to_twin(x)
        self.zone = TU.units("0", 0.0, x[:, 0], x[:, 2])[1]
        self.fold = TU.fold(x[:, 0], x[:, 2])[1]
        self.mine, self.open = TU.open_only(x[:, 0], x[:, 2], box), TU.open_only(x[:, 0], x[:, 2])
        q = self.v.reshape(n, -1)[self.mine]
        say(f"THE TWIN ON THE MAP: {int((self.twin_ground & self.mine).sum()):,} fused squares stand on its own ground; of the cells it can speak of {np.count_nonzero(q):,} are {'in the LOCK BOX' if box else 'outside the lock box'} (plant {pct((q == PLANT).sum(), max(1, np.count_nonzero(q)))}, built {pct((q == BUILT).sum(), max(1, np.count_nonzero(q)))}, empty {pct((q == EMPTY).sum(), max(1, np.count_nonzero(q)))}); {int(gap.reshape(n, -1)[self.mine].sum()):,} openings inside crowns not judged.")

    def to_map(self, P):
        return np.asarray(P, float) @ self.M[:3, :3].T + self.M[:3, 3]

    def to_twin(self, P):
        return np.asarray(P, float) @ self.back[:3, :3].T + self.back[:3, 3]

    def of(self, kind, what):
        """The clean twin's things that may judge `what`, and may be counted."""
        d = self.C.of(kind, what)
        k = d["fold"] == TU.LOCK_BOX if self.box else np.ones(len(d["id"]), bool)
        return {n: v[k] for n, v in d.items()}

    def square(self, e, n):
        """Map metres -> the fused square, -1 outside."""
        G = self.G
        c = np.floor((np.asarray(e) - G["east"][0]) / ((G["east"][-1] - G["east"][0]) / (G["w"] - 1)) + 0.5)
        r = np.floor((G["north"][0] - np.asarray(n)) / ((G["north"][0] - G["north"][-1]) / (G["h"] - 1)) + 0.5)
        ok = (c >= 0) & (r >= 0) & (c < G["w"]) & (r < G["h"])
        return np.where(ok, np.where(ok, r, 0) * G["w"] + np.where(ok, c, 0), -1).astype(np.int64)

    def cell(self, e, n, h, where=None):
        """Map metres and a height over the ground -> (the fused cell, its square); -1 where there is none or it may not be counted
        (where: another mask of squares than `mine`)."""
        s = self.square(e, n); G = self.G
        l = np.floor((self.g[s] + h - G["z0"]) / G["dz"])
        ok = (s >= 0) & (self.mine if where is None else where)[s] & (l >= 0) & (l < G["nz"])
        return np.where(ok, s * G["nz"] + np.where(ok, l, 0), -1).astype(np.int64), np.where(ok, s, -1)

    def verdict(self, i):
        return np.where(i >= 0, self.v[i], NONE)

    def up(self, e, n, h):
        """Map metres and a height over the ground -> the twin's frame (nan where no ground is known)."""
        s = self.square(e, n)
        return self.to_twin(np.c_[e, n, np.where(s >= 0, self.g[s], np.nan) + h])


def share(R, F, s, z, k=1.0, wide=0.0):
    """How sure the right share is: R right, F false (m3 or points), k how many times each false one counts (the twin says "empty"
    less often than "a plant stands here": how_often), wide: how unsure ln k is. As tune_common.sure gives it, widened by that."""
    F = F * k; q = ratio(R, R + F, s, z); u = float((F * wide).sum() / max(F.sum(), 1e-12))
    if q is None or not u or not np.isfinite(float(q["lo"])):
        return q
    o = lambda p: float(np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))); at = o(float(q["at"])); p = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731
    return {**q, "lo": p(at - np.hypot(at - o(float(q["lo"])), u)), "hi": p(at + np.hypot(o(float(q["hi"])) - at, u))}


def how_often(tw, own, near, claimed):
    """THE TWIN SAYS "SOMETHING STANDS HERE" FAR MORE EASILY THAN "THE AIR IS EMPTY HERE" (docs/TWIN-TUNING.md 6.9: under 30 ft
    empty of 0-1% of the cells), so of what it has a word for the false is too little by just that much. Put back by HOW OFTEN
    IT CAN SAY each where the answer is hardly in question, by height (tune-score.mjs does the same for the fused model): EMPTY
    of the air the walks saw open and drew no plant in, a metre or more from any and within four of some; PLANT of what two
    walks or more drew from within 26 ft (far ones may be false, both of them). Measured outside the lock box, also when that
    is opened. It rests on this: that air where a walk drew a false plant is as easily seen empty as the air round about.
    own, near: each walk's boxes, and those of them seen from near; claimed: each walk's [(claims, their square's size)].
    Sets tw.fair (how many times a false cell counts; 0 where it cannot be told, and nothing there is judged), tw.wide (how
    unsure ln of it is), tw.told_plant, tw.told_empty. -> a dict per height"""
    G = tw.G; shape = (G["h"], G["w"], G["nz"]); n = len(tw.v); any_, firm, open_ = np.zeros(n, np.uint8), np.zeros(n, np.uint8), np.zeros(n, bool); whole = 0.25 * G["dz"]
    for B, N in zip(own, near):
        _, e, m, h, w = samples(B); i, _ = tw.cell(e, m, h, tw.open); any_ |= np.bincount(i[i >= 0], minlength=n) > 0
        _, e, m, h, w = samples(N); i, _ = tw.cell(e, m, h, tw.open); k = i >= 0; firm += np.bincount(i[k], w[k], n) >= whole / 4
    for Q, c in (q for L in claimed for q in L):
        _, e, m, h, w = samples(Q, c); i, _ = tw.cell(e, m, h, tw.open); k = i >= 0; open_ |= np.bincount(i[k], w[k], n) >= whole / 2
    about_ = lambda r: ndimage.maximum_filter(any_.reshape(shape), size=(2 * r + 1, 2 * r + 1, 1)).ravel() > 0  # noqa: E731
    by, round_ = about_(2), about_(8); up = ((G["z0"] + (np.arange(G["nz"]) + 0.5) * G["dz"])[None] - tw.g[:, None]).ravel() / FT; mine = np.repeat(tw.open, G["nz"]) & tw.can & (up > 1.7); zone = np.repeat(tw.zone, G["nz"]); L = []
    two = min(2, sum(len(B) >= 200 for B in own)); stands = mine & (firm >= max(two, 1)) & np.isin(tw.v, (PLANT, NONE)); tw.fair[:], tw.told_plant[:], tw.told_empty[:], tw.wide[:] = 0, 0, 0, 0
    for a, b, nm in zip(SAY_FT[:-1], SAY_FT[1:], names(SAY_FT)):
        at = (up >= a) & (up < b); k = mine & at; air = k & (any_ == 0) & round_ & np.isin(tw.v, (EMPTY, NONE)); c = air & ~by & open_; seen_ = c.sum() >= RATE_CELLS; c = c if seen_ else air & ~by; near_ = air & by & (open_ if seen_ else True); p = k & stands; few = p.sum() < RATE_CELLS or len(np.unique(zone[p])) < RATE_ZONES; p = stands if few else p          # (too few plants at this height: how often it says "a plant" is taken from all heights, and is that much less sure)
        U = np.unique(zone[c | p]); z = np.searchsorted(U, zone); t = np.stack([np.bincount(z[q], minlength=len(U)) for q in (c & (tw.v == EMPTY), c, p & (tw.v == PLANT), p)], 1).astype(float) if len(U) else np.zeros((0, 4)); r = t.sum(0); e_, p_ = r[0] / max(r[1], 1), r[2] / max(r[3], 1)
        d = dict(bin=nm, air=int(r[1]), empty=float(e_), beside=float((tw.v[near_] == EMPTY).mean()) if near_.sum() >= RATE_CELLS else None, plant=int(r[3]), stands=float(p_), claimed=bool(seen_), all_heights=bool(few), k=None)
        if min(r[1], r[3]) >= RATE_CELLS and min(e_, p_) >= RATE_LEAST and min((t[:, 1] > 0).sum(), (t[:, 3] > 0).sum()) >= RATE_ZONES:
            f = lambda w: np.log(max((w * t[:, 2]).sum(), .5) / max((w * t[:, 3]).sum(), 1) * max((w * t[:, 1]).sum(), 1) / max((w * t[:, 0]).sum(), .5))  # noqa: B023, E731
            q = TU.sure(f, np.zeros(len(U), int), U, np.ones(len(U)), n=200); q.update({x: q["at"] + np.sign(q[x] - q["at"]) * np.hypot(q[x] - q["at"], 0.35 * few) for x in ("lo", "hi")}); d.update(k=float(np.exp(q["at"])), lo=float(np.exp(q["lo"])), hi=float(np.exp(q["hi"])))
            tw.fair[at] = d["k"]; tw.wide[at] = max(float(q["hi"] - q["at"]), float(q["at"] - q["lo"]))
        if r[3] >= RATE_CELLS and p_ >= RATE_LEAST:
            tw.told_plant[at] = p_
        if r[1] >= RATE_CELLS and e_ >= RATE_LEAST:
            tw.told_empty[at] = e_
        L.append(d)
    say(f"  HOW OFTEN THE TWIN CAN SAY EITHER THING, by height (empty: of open air a metre or more from any plant the walks drew and within four of some; a plant: of what {'two walks or more' if two > 1 else 'the one walk'} drew from within 26 ft; the lesser is made up for in every share of plant below): "
        + "; ".join(f"{d['bin']} empty {100 * d['empty']:.1f}% of {d['air']:,}{'' if d['claimed'] else ' (no walk claimed it open)'}" + (f" ({100 * d['beside']:.1f}% right beside plants)" if d["beside"] is not None else "") + f", a plant {100 * d['stands']:.0f}% of {d['plant']:,}{' (of all heights: too few here)' if d['all_heights'] else ''}: "
                    + (f"a false cell counts {d['k']:.1f} times ({d['lo']:.1f} to {d['hi']:.1f})" + (", MIND: beside plants it says empty half as often or less, so more yet is false" if d["beside"] is not None and d["beside"] < d["empty"] / 2 else "") if d["k"] else "CANNOT SAY, nothing at this height is judged") for d in L if d["air"]) + ".")
    return L


# ------------------------------------------------------------------ the pack

def read_pack(d, walks=None):
    """-> [(walk, folder)] newest first, and the lidar's squares, the erasures (paths or None)."""
    dirs = sorted(f for f in os.listdir(d) if re.fullmatch(r"m\d+-dirs\.txt", f))
    if dirs:
        n = dirs[0].split("-")[0]
        L = [(x.split("-", 1)[1], os.path.join(d, x)) for x in open(os.path.join(d, dirs[0])).read().split()]
    else:
        n = "m1"; L = [(x.split("-", 1)[1], os.path.join(d, x)) for x in sorted(os.listdir(d), reverse=True) if re.fullmatch(r"m\d+-\d{6,}", x)]
        say("  the pack has no list of its walks (m1-dirs.txt): the folders are taken newest first.")
    if walks:
        L = [x for x in L if x[0] in walks]
    miss = [w for w, f in L if not os.path.isdir(f)]
    L = [x for x in L if os.path.isdir(x[1])]
    if miss:
        say(f"  named in the pack and not in it: {', '.join(miss)}")
    if not L:
        raise SystemExit("no walk of the pack is here")
    f = [os.path.join(d, f"{n}-{q}.json") for q in ("lidar", "edits")]
    return L, *(p if os.path.exists(p) else None for p in f)


def fit_of(d):
    try:
        f = json.load(open(os.path.join(d, "fit.json")))
    except (OSError, ValueError):
        f = {}
    return f if f.get("ok") and f.get("T") else None


def cut_of(d):
    c = 0.0
    for f in ("view.json", "start.json"):
        try:
            c = max(c, float(json.load(open(os.path.join(d, f))).get("startCutS") or 0))
        except (OSError, ValueError, TypeError):
            pass
    return c


def mapper(T):
    s = float(T.get("s") or 1.0); c, n = np.cos(T["theta"]) * s, np.sin(T["theta"]) * s
    return lambda x, z: (c * x + n * z + T["tx"], n * x - c * z + T["ty"])


def nearest(track, t):
    i = np.clip(np.searchsorted(track[:, 0], t), 1, len(track) - 1)
    return np.where(np.abs(track[i - 1, 0] - t) < np.abs(track[i, 0] - t), i - 1, i)


# ------------------------------------------------------------------ plants: a walk's points, its boxes, the pool

@contextlib.contextmanager
def for_plants(d, fit, lidar=None, raw=None):
    """A walk's folder as plants.py is given it in S4: the pictures' near tree cells beside its points (cast_plants.py), the
    ground under each point put right (plants.ground_under). In a folder of links, so nothing in the pack is written.
    -> (the folder, its points with that ground, flags, how many are the walk's own, their voted kinds, the track, what was done)"""
    tmp, said = tempfile.mkdtemp(prefix="shapes-"), []
    try:
        for f in os.listdir(d):
            if re.match(r"(cloud|labels|track|keys|near)-|key-.*\.(sem|rdepth|sdepth)$|view|start|fit|ground-own", f) and not re.match(r"(cloud|labels)-9000\.", f):          # (cast_plants.py writes those two: never through a link into the pack)
                os.symlink(os.path.abspath(os.path.join(d, f)), os.path.join(tmp, f))
        R0, vote, _ = TR.read_walk(tmp); n0, mine = len(R0), os.path.join(tmp, "ground-own.bin")
        if not os.path.exists(mine) and fit.get("by") and raw and os.path.isdir(raw):
            Rw = TR.read_walk(raw)[0]
            if len(Rw) == n0:                                       # whose ground each point carries, read before the walk was stretched
                PL.own_floor(raw, Rw).astype(np.uint8).tofile(mine)
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "cast_plants.py"), tmp], capture_output=True, text=True)
        said.append("" if p.returncode == 0 else "; THE PICTURES' OWN PLANTS COULD NOT BE ADDED")
        recs, _, flags = TR.read_walk(tmp); track = PL.read_track(tmp); track = track[np.isfinite(track).all(1)]; lg = PL.lidar_ground(lidar) if lidar else None
        if lg is None or not (os.path.exists(mine) or not fit.get("by")):
            said.append("the ground under its points is LEFT AS THE PHONE WROTE IT (" + ("no lidar ground in the pack" if lg is None else "the pack is older than ground-own.bin: --raw gives it") + ")")
        else:
            try:
                g, st = PL.ground_under(recs, flags, PL.own_floor(tmp, recs), track, cut_of(d), fit["T"], lg, PL.near_ground(tmp, track)); recs = recs.copy(); recs[:, 5] = g
                said.append(f"the ground under {st['byOwn']:,} far points is the walk's own there, under {st['byLidar']:,} the lidar's ({st['lidar']}), {st['left']:,} left as written" if "byOwn" in st else "every point's ground is left as the phone wrote it")
            except Exception as ex:                                 # (as plants.py: this step failing costs the walk no plants)
                said.append(f"the ground under its points is LEFT AS THE PHONE WROTE IT, the step failed ({type(ex).__name__})")
        yield tmp, recs, flags, n0, vote, track, said
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def label_bytes(d):
    """[ARCore's label + 1, its confidence, the depth's, flags] of every point, in the cloud parts' order; zeros where not kept."""
    out = []
    for f in sorted(f for f in os.listdir(d) if re.fullmatch(r"cloud-\d+\.bin", f)):
        n, l = os.path.getsize(os.path.join(d, f)) // 24, os.path.join(d, f.replace("cloud-", "labels-")); a = np.fromfile(l, np.uint8) if os.path.exists(l) else np.zeros(0, np.uint8)
        out.append(a.reshape(-1, 4) if len(a) == 4 * n else np.zeros((n, 4), np.uint8))
    return np.concatenate(out) if out else np.zeros((0, 4), np.uint8)


def plant_points(walk, d, lidar=None, raw=None):
    """The points plants.py makes a walk's boxes from, and what is known of each. -> a dict, or a dict with only `why`."""
    fit = fit_of(d)
    if not fit:
        return {"walk": walk, "why": "it has no place on the map"}
    with for_plants(d, fit, lidar, raw) as (tmp, recs, flags, n0, vote, track, said):
        kind = PL.phone_kinds(tmp, len(recs)); phone = kind is not None; cut, T = cut_of(d), fit["T"]
        if not phone:
            kind = np.r_[vote, np.zeros(len(recs) - n0, vote.dtype)] if vote is not None else None
        if kind is None or len(track) < 10:
            return {"walk": walk, "why": "neither the phone's labels nor voted kinds were kept" if kind is None else "it has no camera track"}
        labs = label_bytes(tmp)
    k_ = float(T.get("s") or 1.0)
    h = (recs[:, 3].astype(float) - recs[:, 5]) * k_
    veg, oth = (np.isin(kind, [TR.KINDS.index(q) for q in w]) for w in (PL.WANT, PL.OTHER))
    k = (veg | oth) & np.isfinite(recs[:, 2:6]).all(1) & (recs[:, 0] >= cut) & ((flags & 3) == 0) & (h >= 0.1) & (h <= PL.TOP + 1)
    i = np.flatnonzero(k); recs, kind = recs[i], kind[i].astype(np.uint8)
    e, n = mapper(T)(recs[:, 2].astype(float), recs[:, 4].astype(float))
    rng = np.linalg.norm(recs[:, 2:5].astype(float) - track[nearest(track, recs[:, 0]), 1:4], axis=1) * k_
    return dict(walk=walk, recs=recs, kind=kind, veg=veg[i], flags=flags[i], cut=cut, T=T, phone=phone, e=e, n=n, h=h[i], t=recs[:, 0].astype(float), rng=rng, sure=labs[i, 1], deep=labs[i, 2],
                vote=(np.r_[vote, np.zeros(len(k) - n0, vote.dtype)][i] if vote is not None else None), cast=i >= n0, index=i, own=n0, said=said, path=mapper(T)(track[:, 1], track[:, 3]))


def boxes_of(P, far=None, sure=0, cast=True, times=1, less=None, **const):
    """The walk's boxes [i, j, lo, hi] (feet of the map, decimetres over the ground), as plants.py main writes them; `const`
    its own numbers changed; far (ft), sure (label's confidence, 0-255), cast, times: rules it does not have; less: a mask of points left out."""
    kind, drop = P["kind"], np.zeros(len(P["kind"]), bool)
    if far:
        drop |= P["rng"] > far * FT
    if sure:
        drop |= P["sure"] < sure
    if not cast:
        drop |= P["cast"]
    if less is not None:
        drop |= less
    if drop.any():
        kind = np.where(drop & P["veg"], 0, kind).astype(np.uint8)
    with changed(PL, **const):
        S, _ = PL.shapes_of(P["recs"], kind, P["flags"], P["cut"], P["T"])
    c = np.array([c for s in S for c in s["cells"]]).reshape(-1, 4)
    B = np.unique(np.c_[np.floor(c[:, :2] / PL.CELL), np.round(c[:, 2:] * 10)].astype(np.int64), axis=0)
    if times > 1 and len(B):
        B = B[about(P, B)["times"] >= times]
    return B


def about(P, B):
    """What stands behind each box: its points' middle distance from the phone, moment, label's sureness, how many, in how many
    separate 10 s stretches; and for each point of the walk its box (-1: in none)."""
    key = lambda i, j: (np.asarray(i, np.int64) + 100000) * 1000003 + np.asarray(j, np.int64) + 100000  # noqa: E731
    o = np.lexsort((B[:, 2], key(B[:, 0], B[:, 1]))); kb = key(B[o, 0], B[o, 1])
    kp = key(np.floor(P["e"] / PL.CELL), np.floor(P["n"] / PL.CELL)); at = np.searchsorted(kb, kp)
    of, q = np.full(len(kp), -1), 0
    while len(kb):
        i = np.minimum(at + q, len(kb) - 1); same = (at + q < len(kb)) & (kb[i] == kp)
        if not same.any():
            break
        k = same & P["veg"] & (P["h"] >= B[o[i], 2] / 10 - .051) & (P["h"] <= B[o[i], 3] / 10 + .051)
        of[k] = o[i[k]]; q += 1
    k = of >= 0; m = len(B); b = of[k]
    med = lambda v: TC.gmedian(np.asarray(v, float)[k], b, m)  # noqa: E731
    st = np.unique(b * 100003 + np.floor(P["t"][k] / TU.STRETCH_S).astype(np.int64))
    # (a box over a square none of its crown's own points fell in takes the middle of its neighbours')
    r, t, s, many = med(P["rng"]), med(P["t"]), med(P["sure"]), np.bincount(st // 100003, minlength=m)
    no = ~np.isfinite(r)
    if no.any() and (~no).any():
        j = cKDTree(np.c_[B[~no, :2], B[~no, 2:] / 6.0]).query(np.c_[B[no, :2], B[no, 2:] / 6.0])[1]
        for v in (r, t, s, many):
            v[no] = v[~no][j]
    return dict(rng=r, t=t, sure=s, points=np.bincount(b, minlength=m), times=many, of=of)


def samples(B, cell=SQ, unit=0.1, step=0.25):
    """Boxes as places in them: four to the square, every 10 in of height. -> (box, east, north, height, m3 each stands for)"""
    B = np.asarray(B, float).reshape(-1, 4)
    if not len(B):                                                            # (a walk too short to have a plant)
        return np.zeros(0, int), *(np.zeros(0) for _ in range(4))
    hi = B[:, 3] * unit - B[:, 2] * unit; k = np.maximum(1, np.ceil(hi / step - 1e-9)).astype(int)
    b = np.repeat(np.arange(len(B)), 4 * k); q = np.arange(len(b)) - np.repeat(np.r_[0, np.cumsum(4 * k)[:-1]], 4 * k)
    s, l = q % 4, q // 4
    return b, (B[b, 0] + 0.25 + 0.5 * (s % 2)) * cell, (B[b, 1] + 0.25 + 0.5 * (s // 2)) * cell, B[b, 2] * unit + (l + 0.5) * hi[b] / k[b], (cell * cell / 4 * hi / k)[b]


POOL_JS = os.path.join(HERE, "plants-pool.mjs")


def pool(docs, edits=None, outvote=None, alone=True):
    """The walks' plants as one, by plants-pool.mjs itself (docs newest first); outvote, alone: a copy of it with that number,
    or without what one walk saw by itself. -> its document"""
    tmp = tempfile.mkdtemp(prefix="pool-")
    try:
        js = POOL_JS
        if outvote is not None or not alone:
            s = open(js, encoding="utf8").read()
            for a, b, on in ((r"export const OUTVOTE = 1 / 3;", f"export const OUTVOTE = {outvote};", outvote is not None), (r"else if (n === 1 && !no)", "else if (false)", not alone)):
                if on:
                    if s.count(a) != 1:
                        raise SystemExit("plants-pool.mjs has moved on: this copy's change no longer fits it")
                    s = s.replace(a, b)
            js = os.path.join(tmp, "plants-pool.mjs"); open(js, "w", encoding="utf8").write(s)
        dirs = []
        for i, doc in enumerate(docs):
            q = os.path.join(tmp, f"w{i}"); os.mkdir(q); dirs.append(q)
            json.dump(doc, open(os.path.join(q, "plants-map.json"), "w"))
        out = os.path.join(tmp, "out"); os.mkdir(out)
        p = subprocess.run(["node", js, out, *dirs, *(["--edits", os.path.abspath(edits)] if edits else [])], capture_output=True, text=True)
        f = os.path.join(out, "plants-map.json")
        if p.returncode or not os.path.exists(f):
            raise SystemExit(f"plants-pool.mjs gave nothing (code {p.returncode}): {p.stderr.strip().splitlines()[-1][:200] if p.stderr.strip() else ''}")
        return json.load(open(f))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def by_walks(B, own):
    """For each pooled box: how many walks had plant there, and the nearest any of them stood to it."""
    n, near = np.zeros(len(B), int), np.full(len(B), np.inf)
    for b, r in own:
        t = {}
        for q, (i, j, lo, hi) in enumerate(b.tolist()):
            t.setdefault((i, j), []).append((lo, hi, r[q]))
        for q, (i, j, lo, hi) in enumerate(B.tolist()):
            x = [r_ for a, c, r_ in t.get((i, j), ()) if a <= hi and c >= lo]
            if x:
                n[q] += 1; near[q] = min(near[q], min(x))
    return n, near


# ------------------------------------------------------------------ plants: what the twin says of them

def judged(tw, B):
    """Each fused cell of a set of boxes: (cell, square, m3 of plant put in it, the twin's verdict)."""
    b, e, n, h, w = samples(B)
    i, s = tw.cell(e, n, h); k = i >= 0
    u, q = np.unique(i[k], return_inverse=True)
    return u, u // tw.G["nz"], np.bincount(q, w[k], len(u)), tw.v[u]


def tally(tw, B, U):
    """[false, right, all] m3 of a set of boxes by zone (U: the zones' own list); the false made up for how often the twin says "empty" (how_often)."""
    i, s, w, v = judged(tw, B); z, k = np.searchsorted(U, tw.zone[s]), tw.fair[i]
    return np.stack([np.bincount(z, w * (v == EMPTY) * k, len(U)), np.bincount(z, w * (v == PLANT) * (k > 0), len(U)), np.bincount(z, w, len(U))], 1)


def crowns(tw, e, n, h, w, v=None, times=1.0):
    """PLANT AGAINST THE CROWNS' REACH, from the trunk outward. The twin has few of a wood's trunks: past the edge of a crown
    it knows may stand a tree it does not, so a place past the edge is an error only where the AIR WAS SEEN EMPTY there (v: the
    twin's verdict on each place; times: how many times each such place counts: once over how often it says so), and is left out of the reach otherwise. -> (each place: 1 surely inside, 2 surely outside, 0 cannot say;
    how far past the outside, m; the trunk), and by part of a crown (30 deg of the compass, 3 ft of height): how far out the
    plant reaches there against the twin's surely-inside and surely-outside."""
    t = tw.C.T
    if "k" not in t or not len(t["t"]["r"]):
        return None
    P = tw.up(e, n, h); ok = np.isfinite(P).all(1)
    a = tw.C.crown_at(np.where(ok[:, None], P, 0.0))
    mine = ok & ((t["t"]["fold"][a["trunk"]] == TU.LOCK_BOX) == bool(tw.box))
    v_ = tw.verdict(tw.cell(e, n, h)[0]) if v is None else v; past = a["say"] == 2; sayd = np.where(mine & ~(past & (v_ != EMPTY)), a["say"], 0)
    # the reach, part by part, about the same trunk
    K, T = t["k"], t["t"]
    y = np.clip(P[:, 1] - T["foot"][a["trunk"], 1], 0, T["h1"][a["trunk"]])
    ax = T["foot"][a["trunk"]][:, [0, 2]] + T["dir"][a["trunk"]][:, [0, 2]] / T["dir"][a["trunk"]][:, 1:2] * y[:, None]
    v = P[:, [0, 2]] - ax; r = np.hypot(*v.T); nb = TC.BANDS
    band = np.floor((P[:, 1] - T["foot"][a["trunk"], 1] - 5 * FT) / (3 * FT)); sec = np.floor(np.degrees(np.arctan2(v[:, 1], v[:, 0])) / 30) % 12
    k = mine & (band >= 0) & (band < nb) & (r < 30 * FT) & ~(past & (v_ != EMPTY)); tile = TU.units("0", 0.0, T["foot"][:, 0], T["foot"][:, 2])[1]
    part = ((a["trunk"] * 12 + np.nan_to_num(sec)) * nb + np.nan_to_num(band)).astype(np.int64)
    reach = np.full(len(K["rin"]), np.nan)
    if k.any():
        o = np.lexsort((r[k], part[k])); pk, rk = part[k][o], r[k][o]; st = np.flatnonzero(np.r_[True, np.diff(pk) > 0]); en = np.r_[st[1:], len(pk)]
        reach[pk[st]] = rk[st + np.floor(0.95 * (en - st - 1)).astype(int)]
    lock = (K["fold"] == TU.LOCK_BOX) == bool(tw.box)
    rin = np.where(tw.C.may("crown", "crown_in") & lock, K["rin"], np.nan); rout = np.where(tw.C.may("crown", "crown_out") & lock, K["rout"], np.nan)
    return dict(say=sayd, over=np.where(sayd == 2, a["over"], 0.0), trunk=a["trunk"], reach=reach, rin=rin, rout=rout, share=float(w[sayd > 0].sum() / max(w.sum(), 1e-9)), other=float(w[mine & past & (v_ == PLANT)].sum() / max(w.sum(), 1e-9)), zone=tile[a["trunk"]], part_zone=tile[K["trunk"]], k=np.where(sayd == 2, times, 1.0))


def crowns_said(name, c, w, st):
    """st: each place's stretch (zeros for the walks together)"""
    if c is None:
        return f"  {name}: the clean twin holds no crowns: nothing can be said of their reach."
    w = w * c["k"]; j = c["say"] > 0; far = c["over"] > 2 * FT; z = np.zeros(len(c["reach"]), int); q = ratio(w * far, w * j, st, c["zone"])
    a, b, f = np.isfinite(c["reach"]) & np.isfinite(c["rout"]), np.isfinite(c["rin"]), np.isfinite(c["reach"]); part = lambda x, of: told(ratio(x & of, of, z, c["part_zone"]))  # noqa: E731
    with np.errstate(invalid="ignore"):
        long_, short = c["reach"] - c["rout"] > 2 * FT, f & (c["rin"] - c["reach"] > 2 * FT)
    return (f"  {name}: {pct(c['share'])} of its plant can be told by a crown's reach ({pct(c['other'])} more lies past a crown the twin knows, where something else stands: no error); of that {told(q)} lies OVER 2 FT PAST where the crown surely ends, in air seen empty (made up for how often it says so). By parts of crowns (30 deg by 3 ft; what is past the outside by the places it has a word for, no more): "
            f"the plant reaches over 2 ft past the outside in {part(long_, a)} of {int(a.sum()):,}; of {int(b.sum()):,} parts the twin has crown in, {part(~f, b)} hold no plant of the walks and {part(short, b)} stop over 2 ft short.")


def by_bins(head, val, edges, labels, v, w, s, z, best=None, k=1.0, wide=0.0):
    """One line: right share of what the twin can judge in each bin, and what follows by the marks of docs 5. k, wide: how many
    times each false cubic foot counts, and how unsure that is (how_often; 0: not judged). best: (val, v, w, k)
    of the same boxes drawn WITH NO WRONG POINT IN THEM: what a bin could read at the most, its squares being whole ones (a
    fringe can read under 60% with nothing wrong but its squares, and is said so). -> (text, [per bin])"""
    out, L = [], []
    for a, b, name in zip(edges[:-1], edges[1:], labels):
        m = (val >= a) & (val < b)
        if not w[m].sum() > 0:
            continue
        R, F = w * (v == PLANT) * m * (k > 0), w * (v == EMPTY) * m * (k > 0); q = share(R, F, s, z, k, wide); al = w[m].sum(); top = None
        if best is not None:
            m0 = (best[0] >= a) & (best[0] < b); r0, f0 = (best[2] * (best[1] == PLANT) * (best[3] > 0))[m0].sum(), (best[2] * (best[1] == EMPTY) * best[3])[m0].sum(); top = float(r0 / (r0 + f0)) if (r0 + f0) * 35.3 > 20 else None
        if q is None:
            out.append(f"{name}: none of {al * 35.3:,.0f} cu ft seen"); L.append(dict(bin=name, cuft=al * 35.3, right=None)); continue
        lo, hi, at = float(q["lo"]), float(q["hi"]), float(q["at"]); stay = WORTH_STAYS - min(1 - top if top is not None else 0, FLOOR)
        call = "cannot say" if q["thin"] else ("GOES, but for its squares: at best it is no better" if top is not None and top < WORTH_GOES + 0.05 else "GOES") if hi < WORTH_GOES else "stays" if lo > stay else "under 60, not surely" if at < WORTH_GOES else "over 80, not surely" if at > stay else "between"
        out.append(f"{name} {100 * at:.0f}%{f' ({100 * lo:.0f}-{100 * hi:.0f})' if np.isfinite(lo) else ''}{f', at best {100 * top:.0f}' if top is not None else ''}, seen {pct((R + F).sum(), al)} of {al * 35.3:,.0f}, wall {pct(w[m & (v == BUILT)].sum(), al)}: {call}")
        L.append(dict(bin=name, cuft=al * 35.3, right=at, lo=lo, hi=hi, thin=q["thin"], seen=(R + F).sum() / al, wall=w[m & (v == BUILT)].sum() / al, best=top, call=call))
    return f"  {head}: " + ("; ".join(out) or "nothing"), L


# what may be changed, and where it lives: (name, home, setting -> how boxes_of / pool take it)
PLANT_RULES = [("drop plant seen from past {} ft", ("shapes_of", "plants.py", r"^\s+ok = veg & base"), "far", (49, 33, 26, 20, 16, 13)),
               ("COARSE 3 -> {} (the squares a crown is drawn on)", ("COARSE", "plants.py"), "COARSE", (2, 1)), ("HIGH_FT 8 -> {} (so no loose rule up high)", ("HIGH_FT", "plants.py"), "HIGH_FT", (99.0,)),
               ("MIN_PTS 5 -> {}", ("MIN_PTS", "plants.py"), "MIN_PTS", (8, 15, 30)), ("HIGH_PTS 6 -> {}", ("HIGH_PTS", "plants.py"), "HIGH_PTS", (12, 30)),
               ("HIGH_GAP_FT 6 -> {}", ("HIGH_GAP_FT", "plants.py"), "HIGH_GAP_FT", (2.0,)), ("CROWN_PATCH 3 -> {}", ("CROWN_PATCH", "plants.py"), "CROWN_PATCH", (8,)),
               ("MIN_SHAPE_PTS 40 -> {}", ("MIN_SHAPE_PTS", "plants.py"), "MIN_SHAPE_PTS", (150,)),
               ("drop labels under {} sure (of 255)", ("shapes_of", "plants.py", r"^\s+ok = veg & base"), "sure", (128, 200)),
               ("a box seen in {} stretches of 10 s or more", ("shapes_of", "plants.py", r"^\s+once \+= 1"), "times", (2, 3)),
               ("the pictures' cells left out (cast_plants reach 4 m -> 0)", ("reach", "cast_plants.py", r"^\s+reach = "), "cast", (False,))]
POOL_RULES = [("OUTVOTE 1/3 -> {}", ("OUTVOTE", "plants-pool.mjs"), "outvote", (0.5, 0.67)),
              ("what one walk alone saw left out", ("one walk", "plants-pool.mjs", r"else if \(n === 1 && !no\)"), "alone", (False,)),
              ("what one walk alone saw, from past {} ft, left out", ("one walk", "plants-pool.mjs", r"else if \(n === 1 && !no\)"), "alone_far", (26, 20, 13))]


def spelled(rules):
    """-> [(key, words with the home, the argument's name, its value)]"""
    return [(f"{a}={v}", f"{t.format(v)} [{where(*(h if len(h) < 3 else (h[0], h[1], h[2])))}]", a, v) for t, h, a, vs in rules for v in vs]


_W = {}                                        # what the workers share (forked, never sent)


def _boxes_job(a):
    i, kw = a
    return boxes_of(_W["P"][i], **{**kw, **({"less": _W["wrong"][i]} if kw.get("less") else {})})


def in_parallel(fn, jobs, workers=JOBS):
    if len(jobs) < 2 or workers < 2:
        return [fn(j) for j in jobs]
    with ProcessPoolExecutor(min(workers, len(jobs)), mp_context=get_context("fork")) as ex:
        return list(ex.map(fn, jobs))


def _solid_job(a):
    q, more = a; t = _W["wl"](_W["sq"].solid(None if q is None else [q], **more))
    return {k: t[k] for k in ("out", "found", "past")}


def _load_job(a):
    fn, args = a
    try:
        return globals()[fn](*args)
    except Exception as ex:                       # (one walk that cannot be read must not cost the others; never its text)
        tb = ex.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        return {"walk": args[0], "why": f"it could not be read ({type(ex).__name__} at {os.path.basename(tb.tb_frame.f_code.co_filename)}:{tb.tb_lineno})"}


def loaded(fn, jobs, what, workers=JOBS):
    out = []
    for r in in_parallel(_load_job, [(fn, j) for j in jobs], workers):
        if r is None or "why" in r:
            say(f"  walk {r['walk'] if r else '?'}: {what} NOT READ, {r['why'] if r else 'nothing there'}: LEFT OUT.")
        else:
            out.append(r)
    return out


def air_docs(P, folders, made=None):
    """Each walk's own claims of open air: from the run folder of --made when it has them (plants-<walk>.json, as S12's bench keeps
    them), else from its folder in the pack (plants-map.json, MADE BY THE plants.py OF THE DAY IT WAS PACKED); made again for a walk
    whose folder holds the pool's (S4 pools into the newest walk's folder). -> {walk: ({seen, seenHigh, clearHigh}, boxes kept)}, how many of each"""
    out, of = {}, Counter()
    for p in P:
        d = None
        for name, f in ((("bench", os.path.join(made, f"plants-{p['walk']}.json")),) if made else ()) + (("pack", os.path.join(folders[p["walk"]], "plants-map.json")),):
            try:
                d = json.load(open(f)); of[name] += 1; break
            except (OSError, ValueError):
                d = None
        if d and "pooled" not in d and not (d.get("walks") or 0) > 1:
            out[p["walk"]] = ({k: d[k] for k in ("seen", "seenHigh", "clearHigh") if d.get(k)}, len(d.get("boxes") or []))
        else:
            out[p["walk"]] = (None, None); of[name] -= d is not None; of["again"] += 1
    return out, of


def air_again(walk, d, lidar, raw=None, blocks=False):
    """A walk's open air by plants.py's own seen_of and clear_of. blocks: the metres of line in each block kept, for the number
    CLEAR_NEED_M. -> dict"""
    fit = fit_of(d)
    with for_plants(d, fit, lidar, raw) as (_, recs, flags, _, _, track, _):
        cut = cut_of(d); seen, _ = PL.seen_of(recs, flags, track, cut, fit["T"])
    if not seen:
        return {"walk": walk, "why": "too few points or too wide a walk for its open air"}
    high = seen.pop("_high", None); ch, st = PL.clear_of(recs, flags, track, cut, fit["T"], (seen["i0"], seen["j0"], seen["w"], seen["h"]), want_blocks=blocks)
    out = {"walk": walk, "seen": seen, "seenHigh": high, "clearHigh": ch}
    if blocks and ch:
        i = np.flatnonzero((st["_path"].ravel() >= 1) & (st["_seen"].ravel() == 0))
        out["blocks"] = dict(i=i, path=st["_path"].ravel()[i].astype(np.float32), ns=st["_ns"], i0=ch["i0"], j0=ch["j0"], w=ch["w"])
    return out


def plants_part(tw, folders, lidar, edits, raws, rules=(PLANT_RULES, POOL_RULES), made=None, placed=None, off=None):
    """-> (what is kept in the out file, the lines for the end)"""
    P = loaded("plant_points", [(w, d, lidar, raws.get(w)) for w, d in folders], "its plants")
    if not P:
        return {"why": "no walk's plants could be read"}, ["PLANTS: no walk could be read."]
    _W["P"] = P; J = {}; end = []
    F = dict(folders); docs, of = air_docs(P, F, made)
    again = [p["walk"] for p in P if docs[p["walk"]][0] is None]
    if again:
        for r in loaded("air_again", [(w, F[w], lidar, raws.get(w)) for w in again], "its open air"):
            docs[r["walk"]] = ({k: r[k] for k in ("seen", "seenHigh", "clearHigh") if r.get(k)}, None)
    own = in_parallel(_boxes_job, [(i, {}) for i in range(len(P))])
    at = [about(p, b) for p, b in zip(P, own)]
    as_doc = lambda p, b: {"v": 1, "cellM": PL.CELL, "boxes": b.tolist(), **(docs[p["walk"]][0] or {})}  # noqa: E731
    say(f"PLANTS, {len(P)} walks, their boxes made again by plants.py as it stands (the counts of boxes and points: the whole lot, before the twin is asked). The open air they claimed (it speaks against a box in the pool, and is judged below): " + ", ".join(f"{t} {of[k]}" for k, t in (("bench", "from the run folder given"), ("pack", "as the pack holds it, made by the plants.py of the day it was packed"), ("again", "made again")) if of[k]) + ".")
    for p, b in zip(P, own):
        kept, lab = docs[p["walk"]][1], "the phone's" if p["phone"] else "the pictures' voted"; odd = made and kept is not None and abs(kept - len(b)) > 0.1 * max(kept, len(b), 100)
        held_ = " (its folder holds the pool)" if kept is None else f" (its kept file holds {kept:,}{': MIND, not the same drawing or placing' if odd else ''})"
        say(f"  walk {p['walk']}: {len(b):,} boxes on {len(np.unique(b[:, 0] * 100003 + b[:, 1])):,} sq ft{held_}; by {lab} labels, {int(p['cast'].sum()):,} of {len(p['e']):,} points the pictures' own cells; {p['said'][1]}{p['said'][0]}.")

    # ---- the walks one by one, every cubic foot with what stands behind it
    def asked(own, at):
        S = []
        for q, (p, b, a) in enumerate(zip(P, own, at)):
            if not len(b):
                continue
            x, e, n, h, w = samples(b); i, s = tw.cell(e, n, h); k = i >= 0
            S.append(dict(v=tw.v[i[k]], k=tw.fair[i[k]], wide=tw.wide[i[k]], empty=tw.told_empty[i[k]], still=tw.flip[i[k]] == 0, w=w[k], e=e[k], n=n[k], h=h[k], rng=a["rng"][x[k]] / FT, sure=a["sure"][x[k]], times=np.where(a["points"][x[k]] > 0, a["times"][x[k]], 0), points=a["points"][x[k]],
                          s=TU.units(p["walk"], a["t"][x[k]], 0 * h[k], 0 * h[k])[0], z=tw.zone[s[k]], fold=tw.fold[s[k]], walk=np.full(int(k.sum()), q)))
        return {k: np.concatenate([s[k] for s in S]) for k in S[0]} if S else None
    said_ = how_often(tw, own, [b[a["rng"] < 26 * FT] for b, a in zip(own, at)], [[c for c in (claims(docs[p["walk"]][0] or {}, q) for q in ("seen", "seenHigh", "clearHigh")) if len(c[0])] for p in P]); J["how_often"] = said_
    A = asked(own, at)
    if A is None or not len(A["v"]):
        return {"why": "no box lies where the twin may be asked"}, ["PLANTS: no box lies where the twin may be asked."]
    v, w, h = A["v"], A["w"], A["h"]
    # THE SAME BOXES WITH NO WRONG POINT IN THEM: every point that lies in air seen empty taken out first. An oracle, no rule: what
    # is false then is the drawing's own (whole squares, 3 ft ones up high), whatever the phone's depth does
    wrong = _W["wrong"] = [p["veg"] & (tw.verdict(tw.cell(p["e"], p["n"], p["h"])[0]) == EMPTY) for p in P]
    own0 = in_parallel(_boxes_job, [(i, {"less": True}) for i in range(len(P))]); at0 = [about(dict(p, veg=p["veg"] & ~u), b) for p, b, u in zip(P, own0, wrong)]; A0 = asked(own0, at0)
    if A0 is None:
        A0 = {k: q[:0] for k, q in A.items()}
    mute = any(d["k"] and d["empty"] < .5 for d in said_)          # (it says empty of under half of open air: most wrong points cannot be told, so "at best" would be told too low)
    top = lambda k, scale=1.0: None if mute else (A0[k] * scale, A0["v"], A0["w"], A0["k"])  # noqa: E731

    # A RIGHT RECORD'S OWN FLOOR: the places the twin says are right, laid a few inches out each of eight ways
    d = max([float(np.hypot(tw.sd, 3 * IN)), *(off or {}).values()]) if off else float(np.hypot(tw.sd, 3 * IN)); kf = v == PLANT          # (as far as the walks are known to lie off, when their photos say)
    turn = np.zeros(len(v)); jd = np.zeros(len(v))
    for a_ in np.arange(8) * np.pi / 4:
        i, _ = tw.cell(A["e"][kf] + d * np.cos(a_), A["n"][kf] + d * np.sin(a_), h[kf]); u = tw.verdict(i); q_ = np.where(i >= 0, tw.fair[i], 0) * (u == EMPTY)
        turn[kf] += q_ / 8; jd[kf] += (q_ + (u == PLANT)) / 8
    floor = lambda k: float((w * turn)[k].sum() / max((w * jd)[k].sum(), 1e-9))  # noqa: E731
    al = np.ones(len(v), bool)
    K, dark = A["k"], A["k"] <= 0; R, F1 = w * (v == PLANT) * ~dark, w * (v == EMPTY) * ~dark; F_ = F1 * K
    q0 = share(R, F1, A["s"], A["z"], K, A["wide"])
    say(f"  EACH WALK BY ITSELF, all of them: of {w.sum() * 35.3:,.0f} cu ft of plant {pct(R.sum(), w.sum())} stands where the twin saw something, {pct(F1.sum(), w.sum())} IN AIR IT SAW EMPTY, {pct(w[v == BUILT].sum(), w.sum())} on a wall or a deck, {pct(w[v == NONE].sum(), w.sum())} not known{f', {pct(w[dark].sum(), w.sum())} at heights where it cannot be judged' if dark.any() else ''}. RIGHT of what can be judged, made up for how often the twin can say either: {told(q0)} (by its words alone {pct(R.sum(), (R + F1).sum())}). {'' if mute else '(AT BEST, below: what the same boxes read with no wrong point in them.) '}By the cells whose answer stands when the twin is slid ({pct(A['still'][np.isin(v, (PLANT, EMPTY))].mean())} of them) {pct(R[A['still']].sum(), (R + F_)[A['still']].sum())}. A right record laid {d / IN:.0f} in out reads {pct(floor(al))} false by its edges alone (and one without a fault reads 6-13% by cells, 1-4% by how much it stops, from whole squares: tune-score.mjs on made-up yards).")
    end.append(f"PLANTS, each walk by itself: RIGHT {told(q0)} of what can be judged, made up for how often the twin can say either thing (by its words alone {pct(R.sum(), (R + F1).sum())}); it has a word for {pct((R + F1).sum(), w.sum())} of the walks' plant" + (f", and {pct(w[dark].sum(), w.sum())} stands at heights where it cannot be judged" if dark.any() else "") + ".")
    J["alone_all"] = dict(cuft=w.sum() * 35.3, right=float(R.sum() / max((R + F_).sum(), 1e-9)), words=float(R.sum() / max((R + F1).sum(), 1e-9)), sure=[float(q0[x]) for x in ("at", "lo", "hi")] if q0 else None, floor=floor(al), unseen=float(w[v == NONE].sum() / w.sum()))
    line, J["by_distance"] = by_bins("BY HOW FAR THE PHONE WAS (a box: its points' middle)", A["rng"], FAR_FT, names(FAR_FT), v, w, A["s"], A["z"], top("rng"), K, A["wide"])
    say(line)
    # THE DISTANCE PAST WHICH PLANT IS NOT WORTH ADDING (docs 5: under 60% right goes): what is kept is worth most when a cubic
    # foot right counts 0.4 and one false 0.6 against it, chosen on the other walks and the other places
    worth = (1 - WORTH_GOES) * R - WORTH_GOES * F_

    def least(k):
        s = {D: worth[k & (A["rng"] < D)].sum() for D in FAR_FT[1:-1]}; D = max(s, key=s.get)
        return D if s[D] > worth[k].sum() + 1e-9 else None
    gone, picks = np.zeros(len(v), bool), Counter()
    for q in np.unique(A["walk"]):
        for f in np.unique(A["fold"]):
            test = (A["walk"] == q) & (A["fold"] == f); train = (A["fold"] != f) & ((A["walk"] != q) | (len(P) == 1))
            if test.any() and train.any() and not tw.box:
                D = least(train); picks["no distance" if D is None else f"{D:g} ft"] += 1; gone |= test & (A["rng"] >= (np.inf if D is None else D))
    D = least(al) if not tw.box else None; q = share(R * gone, F1 * gone, A["s"], A["z"], K, A["wide"])
    if picks:
        x = (f"THE DISTANCE PAST WHICH PLANT IS NOT WORTH ADDING (60% right is the mark): {'none' if D is None else f'{D:g} ft'} on all that is counted; chosen on the other walks and places " + ", ".join(f"{k} {n}x" for k, n in picks.most_common(4))
             + (f". There, where it was not fitted, what lies past it is {told(q)} right; leaving it out would take away {pct(F_[gone].sum(), F_.sum())} of all that is false and {pct(R[gone].sum(), R.sum())} of all that is right ({PLANT_LOSS * 100:.0f} is what a rule may cost)" if q else ""))
        say("  " + x + "."); J["worth"] = dict(distance_ft=D, picks=dict(picks), right_past=float(q["at"]) if q else None, hi=float(q["hi"]) if q else None, thin=q["thin"] if q else True, false_gone=float(F_[gone].sum() / max(F_.sum(), 1e-9)), right_gone=float(R[gone].sum() / max(R.sum(), 1e-9)))
        end.append(f"PLANTS, {where('shapes_of', 'plants.py', r'^    ok = veg & base')}: " + x + ".")
    line, J["by_height"] = by_bins("BY HEIGHT over the ground", h / FT, HIGH_FT, names(HIGH_FT), v, w, A["s"], A["z"], top("h", 1 / FT), K, A["wide"])
    say(line)
    cross = []
    for a_, b_, nm in zip(HIGH_FT[:-1], HIGH_FT[1:], names(HIGH_FT)):
        c = []
        for c_, d_ in zip(FAR_FT[:-1], FAR_FT[1:]):
            k = (h >= a_ * FT) & (h < b_ * FT) & (A["rng"] >= c_) & (A["rng"] < d_); t = (R + F_)[k].sum()
            c.append(f"{100 * R[k].sum() / t:.0f}" if t * 35.3 > 50 else "-")
        cross.append(f"{nm}: {' '.join(c)}")
    say(f"  RIGHT % BY HEIGHT AND DISTANCE TOGETHER ({', '.join(names(FAR_FT))}; - under 50 cu ft judged): " + "; ".join(cross))
    line, J["by_sure"] = by_bins("BY HOW SURE THE PHONE WAS OF ITS LABEL", A["sure"] / 2.55, (0, 50, 70, 90, 101), ("under 50%", "50-70%", "70-90%", "over 90%"), v, w, A["s"], A["z"], top("sure", 1 / 2.55), K, A["wide"])
    say(line)
    line, J["by_times"] = by_bins("BY HOW MANY STRETCHES OF 10 s SAW IT", A["times"], (0, 1, 2, 3, 5, 1e9), ("filled in by its crown", "1", "2", "3-4", "5 or more"), v, w, A["s"], A["z"], top("times"), K, A["wide"])
    say(line)
    line, J["by_points"] = by_bins("BY HOW MANY POINTS", A["points"], (1, 10, 30, 100, 1e9), ("under 10", "10-29", "30-99", "100 or more"), v, w, A["s"], A["z"], top("points"), K, A["wide"])
    say(line)
    # the points themselves: no box between them and the twin
    pt = []
    for q, (p, a) in enumerate(zip(P, at)):
        k = a["of"] >= 0; i, s = tw.cell(p["e"][k], p["n"][k], p["h"][k]); m = i >= 0
        pt.append((tw.v[i[m]], p["rng"][k][m] / FT, TU.units(p["walk"], p["t"][k][m], 0 * p["t"][k][m], 0 * p["t"][k][m])[0], tw.zone[s[m]], p["vote"][k][m] if p["vote"] is not None else np.full(int(m.sum()), 255), p["cast"][k][m], tw.fair[i[m]], tw.wide[i[m]]))
    pv, pr, ps, pz, pk, pc, pf, pw = (np.concatenate([x[i] for x in pt]) for i in range(8)); right = lambda k: share((k & (pv == PLANT) & (pf > 0)).astype(float), (k & (pv == EMPTY) & (pf > 0)).astype(float), ps, pz, pf, pw)  # noqa: E731
    J["points_by_distance"] = []; c = []
    for a_, b_, nm in zip(FAR_FT[:-1], FAR_FT[1:], names(FAR_FT)):
        k = (pr >= a_) & (pr < b_); q = right(k)
        if k.any():
            c.append(f"{nm} {told(q)} of {int((k & np.isin(pv, (PLANT, EMPTY))).sum()):,}"); J["points_by_distance"].append(dict(bin=nm, points=int(k.sum()), right=float(q["at"]) if q else None, thin=q["thin"] if q else True))
    say("  THE POINTS IN THEM, by how far the phone was, right of those judged: " + "; ".join(c))
    # and the same points on the other ledger: is it the depth, or where the map has the walk?
    two = []
    for p, a in zip(P, at):
        if placed and placed.get(p["walk"]) and raws.get(p["walk"]):
            try:
                k, i = points_in_depth(tw, p, a["of"], raws[p["walk"]], placed[p["walk"]])
            except (OSError, ValueError, KeyError) as ex:
                say(f"  walk {p['walk']}: its points could not be put on the depth ledger ({type(ex).__name__})."); continue
            i0, s0 = tw.cell(p["e"][k], p["n"][k], p["h"][k]); m = (i >= 0) & (i0 >= 0)
            two.append((tw.v[i0[m]], tw.v[i[m]], tw.fair[i0[m]], tw.fair[i[m]], p["rng"][k][m] / FT, TU.units(p["walk"], p["t"][k][m], 0 * p["t"][k][m], 0 * p["t"][k][m])[0], tw.zone[s0[m]]))
    if two and sum(len(x[0]) for x in two) >= 500:
        a_, b_, fa, fb, r_, s1, z1 = (np.concatenate([x[i] for x in two]) for i in range(7)); f = lambda v_, k_, m: share((m & (v_ == PLANT) & (k_ > 0)).astype(float), (m & (v_ == EMPTY) & (k_ > 0)).astype(float), s1, z1, k_)  # noqa: E731
        c = [(nm, f(a_, fa, m), f(b_, fb, m), int(m.sum())) for x, y, nm in ((0, 13, "within 13 ft"), (13, 26, "13-26 ft"), (26, 1e9, "farther")) for m in [(r_ >= x) & (r_ < y)] if m.sum() >= 100]
        x = "IS IT THE DEPTH OR THE PLACING? The walks' own points in their boxes near a placed photo, right where the map has them (PRODUCT) and right where their own photos put them (DEPTH): " + "; ".join(f"{nm} {told(p_)} and {told(d_)} of {n_:,}" for nm, p_, d_, n_ in c)
        say("  " + x + "."); J["ledgers"] = [dict(bin=nm, product=float(p_["at"]) if p_ else None, depth=float(d_["at"]) if d_ else None, points=n_) for nm, p_, d_, n_ in c]; end.append("PLANTS: " + x + ".")
    if (pk != 255).any():
        c = [f"{nm} {(lambda q: told(q))(right(pk == i))} of {int((pk == i).sum()):,}, on a wall {pct((pv[pk == i] == BUILT).mean())}" for i, nm in enumerate(TR.KINDS) if (pk == i).sum() >= 200]
        say("  BY WHAT THE PICTURES' VOTE CALLED THE SAME POINTS (the phone called all of them tree): " + "; ".join(c))
    else:
        say("  By the pictures' vote: cannot say (no walk here kept one).")
    if pc.any():
        q = [right(k) for k in (pc, ~pc & (pr < 13))]
        say(f"  The pictures' own cells (cast_plants.py, within 13 ft) are right {told(q[0])}, the walks' live points within 13 ft {told(q[1])}.")
    say(crowns_said("CROWNS, each walk by itself", crowns(tw, A["e"], A["n"], h, w, v, 1 / np.maximum(A["empty"], RATE_LEAST)), w, A["s"]))

    # ---- the walks together, and every rule tried
    trial, ptrial = spelled(rules[0]), spelled(rules[1])
    boxes = in_parallel(_boxes_job, [(i, {a: x}) for _, _, a, x in trial for i in range(len(P))])
    per = {k: boxes[q * len(P):(q + 1) * len(P)] for q, (k, *_) in enumerate(trial)}; args = {k: {a: x} for k, _, a, x in ptrial}

    def made(k, skip=None):
        """The pool with one rule changed, and maybe one walk left out. -> its boxes, its document"""
        use = [i for i in range(len(P)) if i != skip]; B = per.get(k, own); a = dict(args.get(k, {})); far = a.pop("alone_far", None)
        doc = pool([as_doc(P[i], B[i]) for i in use], edits, **a); b = np.array(doc["boxes"], np.int64).reshape(-1, 4)
        if far:
            n, near = by_walks(b, [(own[i], at[i]["rng"] / FT) for i in use]); b = b[~((n <= 1) & (near > far))]
        return b, doc
    todo = ["as it is", *per, *args]
    with ThreadPoolExecutor(JOBS) as ex:
        got = list(ex.map(made, todo))
    pooled, base = {k: g[0] for k, g in zip(todo, got)}, got[0][1]; B0 = pooled["as it is"]; nw, near = by_walks(B0, [(b, a["rng"] / FT) for b, a in zip(own, at)])
    best = np.array(pool([as_doc(p, b) for p, b in zip(P, own0)], edits)["boxes"], np.int64).reshape(-1, 4); nw0, near0 = by_walks(best, [(b, a["rng"] / FT) for b, a in zip(own0, at0)])
    U = np.unique(tw.zone[tw.mine]); fz = np.zeros(len(U), int); fz[np.searchsorted(U, tw.zone[tw.mine])] = tw.fold[tw.mine]
    tab = {k: tally(tw, b, U) for k, b in pooled.items()}
    cost = lambda bad, good, size: bad / max(bad + good, 1e-9)  # noqa: E731
    t_ = [np.sum([tally(tw, b, U).sum(0) for b in own0], 0), tally(tw, best, U).sum(0), np.sum([tally(tw, b, U).sum(0) for b in own], 0), tab["as it is"].sum(0)]; J["drawing"] = dict(alone=float(cost(*t_[0])), together=float(cost(*t_[1])), as_it_is=[float(cost(*t_[2])), float(cost(*t_[3]))], points_wrong=float(np.concatenate(wrong).sum() / max(1, sum(p["veg"].sum() for p in P))))
    x = f"HOW MUCH OF WHAT IS FALSE IS THE DRAWING'S OWN: with every point that lies in air seen empty taken out first (an oracle, no rule), {pct(cost(*t_[0]))} is still false of the {pct(cost(*t_[2]))} for a walk alone, {pct(cost(*t_[1]))} of the {pct(cost(*t_[3]))} together: whole squares, 3 ft ones up high, and walks laid beside each other. No better depth takes that away; only another way of drawing does." + (" MIND: the twin says empty of under half of open air, so wrong points were left in, and the drawing's part is told TOO HIGH." if mute else "")
    say("  " + x); end.append("PLANTS: " + x)
    word = {"as it is": "no change", **{k: t for k, t, *_ in trial + ptrial}}

    def said(title, tab, fold, walk, s, z):
        b = tab["as it is"]; t0 = b.sum(0); L = []
        for k in tab:
            t = tab[k].sum(0); L.append((k, cost(*t), t[1] / max(t0[1], 1e-9), t[2] / max(t0[2], 1e-9)))
        say(f"  {title}: FALSE {pct(cost(*t0))} of what can be judged as it is. Each rule tried, on all that is counted (false; true plant kept; all plant kept): " + "; ".join(f"{k} {pct(f)}, {pct(g)}, {pct(a)}" for k, f, g, a in L[1:]))
        if tw.box:
            return as_named(f"PLANTS, {title}", tab, cost, s, z, word)
        held, picks, final = held_out(tab, "as it is", cost, fold, walk, PLANT_LOSS, 0.01)
        dq = ratio(held[:, 0], held[:, 0] + held[:, 1], s, z, less=(b[:, 0], b[:, 0] + b[:, 1])); kp = held[:, 1].sum() / max(b[:, 1].sum(), 1e-9)
        real = final != "as it is"; sure_ = bool(dq and not dq["thin"] and dq["hi"] < 0)
        tail = (f"JUDGED WHERE IT WAS NOT FITTED: false {pct(cost(*t0))} -> {pct(cost(*held.sum(0)))} (change {told(dq, d=1)}), true plant kept {pct(kp)}; chosen: " + ", ".join(f"{k} {n}x" for k, n in picks.most_common(4)))
        say(f"  {tail}")
        return dict(false=cost(*t0), held=float(cost(*held.sum(0))), change=[float(dq[q]) for q in ("at", "lo", "hi")] if dq else None, kept=float(kp), thin=bool(dq["thin"]) if dq else True, final=final, sure=sure_, tried=[dict(rule=k, false=f, right_kept=g, all_kept=a) for k, f, g, a in L]), \
            (f"PLANTS, {title}: {word[final]}; false {pct(cost(*t0))} -> {pct(cost(*held.sum(0)))} on places it was not fitted on, true plant kept {pct(kp)}; {chosen(picks, final)}: " + ("NO GAIN where it was not fitted" if cost(*held.sum(0)) > 0.95 * cost(*t0) else "costs too much true plant" if kp < 1 - PLANT_LOSS - 0.005 else "sure of its sign" if sure_ else "NOT SURE" if not (dq and dq["thin"]) else "THIN, cannot say") if real else f"PLANTS, {title}: no rule tried here lowers what is false (as it is {told(ratio(b[:, 0], b[:, 0] + b[:, 1], s, z))}) within the 3 points of true plant that may be lost.")
    # each walk alone: the rule chosen on the OTHER walks and the other places
    nW, nU = len(P), len(U)
    al_ = {"as it is": np.concatenate([tally(tw, b, U) for b in own])}
    for k in per:
        al_[k] = np.concatenate([tally(tw, b, U) for b in per[k]])
    fw, ww = np.tile(fz, nW), np.repeat(np.arange(nW), nU)
    J["alone"], a1 = said("ONE WALK ALONE", al_, fw, ww, ww, np.tile(U, nW))
    J["together"], a2 = said(f"THE WALKS TOGETHER ({nW})", tab, fz, 0 * fz, 0 * fz, U)
    # what the pool rests on
    x, e, n, hh, ww_ = samples(B0); i, s = tw.cell(e, n, hh); k = i >= 0; vv = tw.v[i[k]]
    x0, e0, n0, h0, w0 = samples(best); i0, _ = tw.cell(e0, n0, h0); k0 = i0 >= 0; v0, f0 = tw.v[i0[k0]], tw.fair[i0[k0]]; fk, fw = tw.fair[i[k]], tw.wide[i[k]]
    line, J["by_walks"] = by_bins("TOGETHER, BY HOW MANY WALKS SAW IT", nw[x[k]], (0, 2, 3, 4, 1e9), ("one", "two", "three", "four or more"), vv, ww_[k], 0 * s[k], tw.zone[s[k]], None if mute else (nw0[x0[k0]], v0, w0[k0], f0), fk, fw)
    say(line)
    o1 = nw[x[k]] <= 1
    line, J["one_walk_by_distance"] = by_bins("  of them, what ONE walk alone saw, by how far it was", np.where(o1, near[x[k]], -1), FAR_FT, names(FAR_FT), vv, ww_[k], 0 * s[k], tw.zone[s[k]], None if mute else (np.where(nw0[x0[k0]] <= 1, near0[x0[k0]], -1), v0, w0[k0], f0), fk, fw)
    say(line)
    cr = crowns(tw, e[k], n[k], hh[k], ww_[k], vv, 1 / np.maximum(tw.told_empty[i[k]], RATE_LEAST)); say(crowns_said("CROWNS, the walks together", cr, ww_[k], 0 * s[k]))
    J["crowns"] = None if cr is None else dict(told=cr["share"], over2ft=float(ww_[k][(cr["over"] > 2 * FT)].sum() / max(ww_[k][cr["say"] > 0].sum(), 1e-9)))
    if nW > 1:
        k = J["together"].get("final", "as it is"); jobs = [(r, q) for q in range(nW) for r in dict.fromkeys(("as it is", k))]          # does it turn on one of the walks?
        with ThreadPoolExecutor(JOBS) as ex:
            got = dict(zip(jobs, ex.map(lambda a: tally(tw, made(*a)[0], U).sum(0), jobs)))
        c = [(cost(*got["as it is", q]), cost(*got[k, q]), got["as it is", q][1], got[k, q][1]) for q in range(nW)]; full = max(tab["as it is"][:, 1].sum(), 1e-9)
        say("  The pool with one walk left out (false; its true plant against the whole pool's), walk by walk: " + "; ".join(f"{pct(a)}, {pct(t, full)}" for a, _, t, _ in c))
        if k != "as it is":
            say(f"    and with {word[k]}: " + "; ".join(f"{pct(b)}, {pct(t, full)}" for _, b, _, t in c) + (": less false whichever walk is left out." if all(b < a for a, b, *_ in c) else ": NOT less false with every walk left out."))
        J["one_left_out"] = [dict(false=float(a), with_rule=float(b)) for a, b, *_ in c]
        one = [al_["as it is"][ww == q].sum(0) for q in range(nW)]
        say("  ONE WALK ALONE, walk by walk (false; its true plant against the pool's): " + "; ".join(f"{pct(cost(*t))}, {pct(t[1], tab['as it is'][:, 1].sum())}" for t in one))
        J["one_by_one"] = [dict(walk=p["walk"], false=float(cost(*t)), true_of_pool=float(t[1] / max(tab["as it is"][:, 1].sum(), 1e-9))) for p, t in zip(P, one)]
    good = [b["bin"] for b in J["by_distance"] if (b.get("call") or "").startswith("GOES")]; thin = [b["bin"] for b in J["by_distance"] if b.get("call") in ("cannot say", None)]
    end += ["PLANTS BY DISTANCE, each walk by itself: " + "; ".join(f"{b['bin']} {pct(b['right']) if b['right'] is not None else 'not seen'}{' ' + b['call'] if b.get('call') else ''}" for b in J["by_distance"]) + ". " + (f"Not worth adding: {', '.join(good)}." if good else "No distance is surely under 60% right.") + (f" Cannot say: {', '.join(thin)}." if thin else ""), a1, a2]
    _W["docs"] = {p["walk"]: docs[p["walk"]][0] for p in P}; _W["pooled"] = base
    return J, end


# ------------------------------------------------------------------ open air

def claims(doc, what):
    """[i, j, lo, hi] of one of a plants file's grids of open air, in its own squares and decimetres."""
    s = doc.get(what) or {}
    raw = s.get("clearTo") or s.get("bands")
    if not raw:
        return np.zeros((0, 4)), 0.6096
    a = np.frombuffer(zlib.decompress(base64.b64decode(raw)), np.uint8); ns, n, dm = s.get("notSeen", 255), s["w"] * s["h"], s.get("unitDm") or (2 if what == "seenHigh" else 1)
    if what == "seen":
        lo, hi = np.zeros(n), np.where(a[:n] == ns, 0, np.minimum(a[:n], s.get("capDm", 24)))
    else:
        b = a[:2 * n].reshape(n, 2).astype(float); lo, hi = b[:, 0] * dm, np.where((b == ns).all(1), 0, b[:, 1] * dm)
    k = np.flatnonzero(hi > lo)
    return np.c_[k % s["w"] + s["i0"], k // s["w"] + s["j0"], lo[k], hi[k]].astype(float), float(s["cellM"])


def air_said(tw, name, Q, cell, walk, J):
    """One kind of claim: false clear by height, and what stands there."""
    if not len(Q):
        say(f"  {name}: none claimed."); return None
    x, e, n, h, w = samples(Q, cell); i, s = tw.cell(e, n, h); k = (i >= 0) & (h >= 0.5)
    if not k.any():
        say(f"  {name}: nowhere the twin may be asked."); return None
    i, s, h, w, wk = i[k], s[k], h[k], w[k], np.asarray(walk)[x[k]]
    v = tw.v[i]; thin_ = (v == PLANT) & (tw.fill[i] <= 2) & (tw.trunk[i] < 5)      # hardly anything of the cell filled: a twig, or the claim's own edge
    # (what stands there is told more often than what is empty: false of ALL that is claimed where the twin could have spoken, made up for how often it says a plant)
    can = tw.can[i] & ~thin_; tp = np.where(tw.told_plant[i] > 0, tw.told_plant[i], 1.0); bad = np.isin(v, (PLANT, BUILT)) & can; fb = w * bad / np.where(v == PLANT, tp, 1.0); z = tw.zone[s]
    q = ratio(fb, w * can, wk, z); c, L = [], []
    for a, b, nm in zip(HIGH_FT[:-1], HIGH_FT[1:], names(HIGH_FT)):
        m = (h >= a * FT) & (h < b * FT)
        if w[m].sum() > 0:
            r = ratio(fb * m, w * can * m, wk, z); L.append(dict(bin=nm, cuft=w[m].sum() * 35.3, false=float(r["at"]) if r else None, thin=r["thin"] if r else True))
            c.append(f"{nm} {told(r)}, the twin has a word for {pct((w * (bad | (v == EMPTY)) * m).sum(), w[m].sum())} of {w[m].sum() * 35.3:,.0f} cu ft")
    kind = np.select([tw.trunk[i] >= 5, v == BUILT, h < 8 * FT], [0, 1, 2], 3); t = np.bincount(kind[bad], fb[bad], 4); T = max(t.sum(), 1e-9)
    say(f"  {name}: FALSE CLEAR {told(q, d=1)} of what is claimed where the twin could speak (what it is silent on counted as clear); by height " + "; ".join(c) + f". What stands there: a trunk {pct(t[0], T)}, a wall, a deck or a building's inside {pct(t[1], T)}, a shrub or low limb under 8 ft {pct(t[2], T)}, a crown over it {pct(t[3], T)}. Touching a cell with only a twig in it, not counted either way: {pct(w[thin_].sum(), w.sum())}.")
    J[name] = dict(cuft=float(w.sum() * 35.3), false=float(q["at"]) if q else None, thin=q["thin"] if q else True, by_height=L, stands=dict(trunk=t[0] / T, wall=t[1] / T, low=t[2] / T, crown=t[3] / T))
    return q


def air_part(tw, folders, lidar, rules=False):
    J, end = {}, []
    docs, pooled = _W.get("docs"), _W.get("pooled")
    if not docs:
        return {"why": "no walk's claims"}, ["OPEN AIR: no walk's claims were read (it needs the plants' part)."]
    say("OPEN AIR THE WALKS CLAIMED, where the twin says something stands (heights under 20 in are not judged):")
    for what, home in (("seen", "SEEN_PASSES"), ("seenHigh", "SEEN_PASSES"), ("clearHigh", "CLEAR_NEED_M")):
        got = [(i, *claims(d or {}, what)) for i, d in enumerate(docs.values())]
        cell = got[0][2]; Q = np.concatenate([q for _, q, _ in got]); W = np.concatenate([np.full(len(q), i) for i, q, _ in got])
        a = air_said(tw, f"{what}, each walk by itself", Q, cell, W, J)
        Q, cell = claims(pooled, what); b = air_said(tw, f"{what}, the walks together", Q, cell, np.zeros(len(Q), int), J)
        if a is not None or b is not None:
            end.append(f"OPEN AIR ({what}, {where(home, 'plants.py')}): false clear {told(a, d=1)} for a walk alone, {told(b, d=1)} together; 5% or less is wanted.")
        else:
            end.append(f"OPEN AIR ({what}): none claimed where the twin may be asked.")
    if rules:
        R = loaded("air_again", [(w, d, lidar, None, True) for w, d in folders if w in docs], "its lines of sight", 2)          # (two at a time: a walk of 3 million points takes 3 GB and minutes)
        c = []
        for need in (2, 4, 8, 16, 32):
            bad = ok = 0.0; vol = 0.0
            for r in R:
                b = r.get("blocks")
                if not b:
                    continue
                m = b["path"] >= need; i = b["i"][m]; sq, l = i // b["ns"], i % b["ns"]
                e, n, h = (sq % b["w"] + b["i0"] + 0.5) * PL.SEEN_CELL, (sq // b["w"] + b["j0"] + 0.5) * PL.SEEN_CELL, PL.CLEAR_FROM + (l + 0.5) * PL.CLEAR_SLAB
                q, _ = tw.cell(e, n, h); v = tw.verdict(q); thin_ = (v == PLANT) & (tw.fill[q] <= 2) & (tw.trunk[q] < 5)
                bad += (np.isin(v, (PLANT, BUILT)) & ~thin_).sum(); ok += (v == EMPTY).sum(); vol += (q >= 0).sum()
            c.append(f"{need} m {pct(bad, max(1, bad + ok))} of {int(bad + ok):,} blocks judged, {int(vol):,} claimed")
        say(f"  CLEAR_NEED_M tried ({where('CLEAR_NEED_M', 'plants.py')}, now {PL.CLEAR_NEED_M:g} m), false clear by blocks, each walk by itself (EXPLORATORY): " + "; ".join(c))
    return J, end


# ------------------------------------------------------------------ solids: a walk's built cells

def built_cells(walk, d, grids=None, sky=None):
    """A walk's cells on built things as surfaces.py makes them (load_walk, cast_pictures: S4's own switches, --reach 12
    --smooth --ade), each with what surfaces.py forgets: the depth's own confidence, whether it was the smoothed fill, the
    camera. And its ground cells counted by square, its ARCore walls. grids: another folder for the depth and the phone's
    labels (the mended ones). The selftest holds what comes of it to surfaces.py's own squares."""
    fit = fit_of(d)
    if not fit:
        return {"walk": walk, "why": "it has no place on the map"}
    if float(fit.get("worstM") or 0) > SF.BUILT_FIT_M and fit.get("by") not in SF.BY_OTHERS:
        return {"walk": walk, "why": f"its corners agree no better than {SF.BUILT_FIT_M / IN:.0f} in and it was not placed by the reference: surfaces.py takes no built thing of it"}
    T, scale, cut = fit["T"], float(fit.get("castScale") or 1.0), cut_of(d); put = mapper(T)
    recs, vote, flags = TR.read_walk(d); n = len(recs)
    lb = label_bytes(d)
    if len(lb) != n:
        lb = np.zeros((n, 4), np.uint8)
    t, x, y, z, g = (recs[:, i].astype(float) for i in (0, 2, 3, 4, 5))
    fin = np.isfinite(recs[:, 2:6]).all(1) & (t >= cut) & ((flags & 3) == 0)
    if fin.sum() <= 100:
        return {"walk": walk, "why": "it has too few points"}
    ij = np.floor(np.stack([x[fin], z[fin]], 1)).astype(np.int64); o = np.lexsort((ij[:, 1], ij[:, 0])); gs, gy = ij[o], g[fin][o]
    br = np.flatnonzero(np.r_[True, (np.diff(gs, axis=0) != 0).any(1)]); med = np.array([np.median(gy[a:b]) for a, b in zip(br, np.r_[br[1:], len(gy)])]); tree = cKDTree(gs[br].astype(float))
    under = lambda X, Z: med[tree.query(np.floor(np.stack([X, Z], 1)))[1]]  # noqa: E731
    track = PL.read_track(d); track = track[np.isfinite(track).all(1)]
    sq = lambda E, N: (np.floor(E / SQ).astype(np.int64) + 100000) * 1000003 + np.floor(N / SQ).astype(np.int64) + 100000  # noqa: E731
    G, out = [], []

    def keep(X, Z, H, kind, pic, rng, lab, conf, fill, when, cam, camh):
        E, N = put(X, Z); m = len(E); f = lambda v, q: np.broadcast_to(np.asarray(v, q), (m,)).copy()  # noqa: E731
        ce, cn = put(cam[:, 0], cam[:, 2]) if cam.ndim == 2 else (np.full(m, v) for v in put(cam[0], cam[2]))
        out.append((E.astype(np.float32), N.astype(np.float32), f(H, np.float32), f(kind, np.uint8), f(pic, np.int32), f(rng, np.float32), f(lab, np.int16), f(conf, np.uint8), f(fill, bool), f(when, np.float32), ce.astype(np.float32), cn.astype(np.float32), f(camh, np.float32)))
    gr = fin & (np.abs(y - g) <= SF.GROUND_M); G.append(sq(*put(x[gr], z[gr])))
    hk = y - g; vb = vote == TR.KINDS.index("built") if vote is not None else np.zeros(n, bool); soft = np.isin(vote, [TR.KINDS.index(q) for q in ("tree", "plant", "grass")]) if vote is not None else np.zeros(n, bool)
    sk = fin & (hk > 0.3) & (hk <= SF.STRUCT_TOP_M) & (((lb[:, 0] == 3) & ~soft) | (vb & ~np.isin(lb[:, 0].astype(np.int16) - 1, SF.NOT_BUILT)))
    if sk.any() and len(track) > 1:
        cam = track[nearest(track, t[sk]), 1:4]
        keep(x[sk], z[sk], hk[sk], 8, -1, np.linalg.norm(np.stack([x, y, z], 1)[sk] - cam, axis=1), lb[sk, 0].astype(np.int16) - 1, lb[sk, 2], False, t[sk], cam, cam[:, 1] - under(cam[:, 0], cam[:, 2]))
    keys = []
    for f in sorted(f for f in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", f)):
        keys += json.load(open(os.path.join(d, f)))
    SS.pose_keys(keys, SS.read_track(d)); used = 0
    for no, k in enumerate(keys):
        if k.get("t", 0) < cut:
            continue
        at = lambda q, base=None: os.path.join(base or d, k["name"].replace(".jpg", q))  # noqa: E731
        fs, fr = at(".sem", grids), at(".rdepth", grids)
        if not (os.path.exists(fs) and os.path.exists(fr)):
            continue
        b, r = np.fromfile(fs, np.uint8), np.fromfile(fr, "<u2"); nx, ny = int(r[0]), int(r[1]); m_ = nx * ny
        if len(r) < 2 + 2 * m_ or len(b) < 4 + m_ or (int(b[0]) | (int(b[1]) << 8)) != nx:
            continue
        grid = lambda q, off: (lambda a: a[4:4 + m_] if a is not None and len(a) >= 4 + m_ and (int(a[0]) | (int(a[1]) << 8)) == nx else None)(np.fromfile(at(q), np.uint8) if os.path.exists(at(q)) else None)  # noqa: E731
        dist, conf, lab = r[2:2 + m_] / 1000.0 * scale, r[2 + m_:2 + 2 * m_] / 255.0, b[4:4 + m_].astype(np.int16)
        sure = b[4 + m_:4 + 2 * m_] >= 128 if len(b) >= 4 + 2 * m_ else np.ones(m_, bool)
        m = (dist > 0.4) & (dist <= 12.0) & (conf >= SF.CAST_CONF) & (lab < 12) & sure; hole = np.zeros(m_, bool)
        fd = at(".sdepth", grids)
        if os.path.exists(fd):
            s = np.fromfile(fd, "<u2")
            if len(s) >= 2 + m_ and int(s[0]) == nx and int(s[1]) == ny:
                s = s[2:2 + m_] / 1000.0 * scale
                hole = ~((dist > 0.4) & (conf >= SF.CAST_CONF)) & (s > 0.4) & (s <= 12.0) & (lab < 12) & sure; dist = np.where(hole, s, dist); m = m | hole
        yk, ak = grid(".yk", 0) if sky is not None else None, grid(".ade", 0)
        if yk is not None:
            m = m & (yk != sky)
        if not m.any():
            continue
        i = np.flatnonzero(m); jj, ii = np.divmod(i, nx); V, Pi = k["c2w"], np.linalg.inv(np.asarray(k["proj"], float).reshape(4, 4).T)
        u, v = 2 * (ii + 0.5) / nx - 1, 1 - 2 * (jj + 0.5) / ny; one = np.ones_like(u)
        a4, b4 = np.stack([u, v, -one, one], 1) @ Pi.T, np.stack([u, v, one, one], 1) @ Pi.T
        w = (b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]) @ V[:3, :3].T; w /= np.linalg.norm(w, axis=1, keepdims=True)
        P = V[:3, 3] + w * dist[i][:, None]; h = P[:, 1] - under(P[:, 0], P[:, 2]); used += 1
        lo = np.abs(h) <= SF.GROUND_M; G.append(sq(*put(P[lo, 0], P[lo, 2])))
        kd = ak[i] if ak is not None else np.zeros(len(i), np.uint8)
        q = ~lo & np.isin(kd, (8, 9)) & (h > 0.15) & (h <= SF.STRUCT_TOP_M)
        if q.any():
            c = V[:3, 3]; keep(P[q, 0], P[q, 2], h[q], kd[q], no, dist[i][q], lab[i][q], np.round(conf[i][q] * 255), hole[i][q], float(k.get("t", 0)), c, float(c[1] - under(c[None, 0], c[None, 2])[0]))
    walls = []
    try:
        pj = json.load(open(os.path.join(d, "planes.json"))).get("planes") or []
    except (OSError, ValueError):
        pj = []
    for p in pj:
        a = np.asarray(p[3], float).reshape(-1, 3) if len(p) > 3 and len(p[3]) >= 9 else None
        if a is not None and int(p[1]) == 2 and np.isfinite(a).all():
            walls.append((*put(a[:, 0], a[:, 2]), a[:, 1] - under(a[:, 0], a[:, 2])))
    if not out:
        return {"walk": walk, "why": "it saw nothing built"}
    kg, ng = np.unique(np.concatenate(G), return_counts=True)
    return dict(walk=walk, cells=[np.concatenate(c) for c in zip(*out)], ground=(kg, ng), walls=walls, pictures=used, names=[k["name"] for k in keys])


COLS = ("e", "n", "h", "kind", "pic", "rng", "lab", "conf", "fill", "t", "ce", "cn", "ch")
SOLID0 = dict(HALO_SHARE=SF.HALO_SHARE, BUILT_MAX_M=SF.BUILT_MAX_M, MIN_PTS=SF.MIN_PTS, STAND_M=SF.STAND_M, STAND_TOP_M=SF.STAND_TOP_M, WALL_SHARE=SF.WALL_SHARE, WALK_ONLY_SQFT=SF.WALK_ONLY_SQFT, CAST_CONF=SF.CAST_CONF, sources=2, raw=False, kept=False, across=0.0)


class Squares:
    """The walks' cells on the map's square feet, and surfaces.py's rule for what is solid (built_of; own=True, the default:
    and what "the walks' walls first" makes of it) drawn again with any of its numbers changed."""

    def __init__(self, W, frame=None, deck_label=True):
        self.deck_label = deck_label                                          # (S4 and S6 say --deck-label only when the map has yard-kinds.json)
        self.c = {k: np.concatenate([w["cells"][i] for w in W]) for i, k in enumerate(COLS)}
        self.w = np.concatenate([np.full(len(w["cells"][0]), q, np.int16) for q, w in enumerate(W)]); self.W = W
        c = self.c
        gi = [((w["ground"][0] // 1000003 - 100000), (w["ground"][0] % 1000003 - 100000)) for w in W]
        ci, cj = np.floor(c["e"] / SQ).astype(int), np.floor(c["n"] / SQ).astype(int)
        lo = frame[:2] if frame else (min(int(ci.min()), *(int(a.min()) for a, _ in gi)) - 12, min(int(cj.min()), *(int(b.min()) for _, b in gi)) - 12)
        hi = frame[2:] if frame else (max(int(ci.max()), *(int(a.max()) for a, _ in gi)) + 13, max(int(cj.max()), *(int(b.max()) for _, b in gi)) + 13)
        self.frame = (*lo, *hi); self.w_, self.h_ = hi[0] - lo[0], hi[1] - lo[1]
        self.ground = [np.bincount(((b - lo[1]) * self.w_ + a - lo[0])[(a >= lo[0]) & (b >= lo[1]) & (a < hi[0]) & (b < hi[1])], w["ground"][1][(a >= lo[0]) & (b >= lo[1]) & (a < hi[0]) & (b < hi[1])], self.w_ * self.h_).reshape(self.h_, self.w_) for w, (a, b) in zip(W, gi)]
        self.src = self.w.astype(np.int64) * 100000 + np.where(c["pic"] >= 0, c["pic"], 99999); self.sorted_by()
        self.put(ci, cj)
        self.lines = [[self.line(*p) for p in w["walls"]] for w in W]

    def sorted_by(self):
        self.s = np.unique(self.src, return_inverse=True)[1]; self.oh, self.os = np.argsort(self.c["h"], kind="stable"), np.argsort(self.s, kind="stable")

    def only(self, k):
        """The same squares, holding only some of the cells."""
        q = Squares.__new__(Squares); q.__dict__.update(self.__dict__); q.c = {n: v[k] for n, v in self.c.items()}; q.w, q.src = self.w[k], self.src[k]; q.sorted_by()
        return q

    def put(self, ci, cj):
        i0, j0, i1, j1 = self.frame; ok = (ci >= i0) & (cj >= j0) & (ci < i1) & (cj < j1)
        self.key = np.where(ok, (cj - j0) * self.w_ + ci - i0, self.w_ * self.h_).astype(np.int64)          # (outside: a square of their own, read by nobody)
        self.byh, self.bys = (o[np.argsort(self.key[o], kind="stable")] for o in (self.oh, self.os))

    def index(self, e, n):
        i, j = np.floor(np.asarray(e) / SQ).astype(int) - self.frame[0], np.floor(np.asarray(n) / SQ).astype(int) - self.frame[1]
        ok = (i >= 0) & (j >= 0) & (i < self.w_) & (j < self.h_)
        return np.where(ok, np.where(ok, j, 0) * self.w_ + np.where(ok, i, 0), -1)

    def line(self, pe, pn, ph):
        """An ARCore wall as its line of squares (surfaces.py plane_masks), or None."""
        if ph.max() < 0.5 or np.ptp(ph) < 0.5:
            return None
        xy = np.stack([pe, pn], 1); mu = xy.mean(0); w, v = np.linalg.eigh(np.cov((xy - mu).T)); ax = v[:, np.argmax(w)]; t = (xy - mu) @ ax
        if np.ptp(t) < 0.6:
            return None
        s = np.arange(t.min(), t.max(), SQ / 3); i = self.index(mu[0] + s * ax[0], mu[1] + s * ax[1]); m = np.zeros(self.w_ * self.h_, bool); m[i[i >= 0]] = True
        return m.reshape(self.h_, self.w_)

    def stats(self, k):
        n = self.w_ * self.h_ + 1; o = self.byh[k[self.byh]]; kk, hh = self.key[o], self.c["h"][o].astype(float)
        a = np.flatnonzero(np.r_[True, np.diff(kk) != 0]) if len(kk) else np.zeros(0, int); c = np.diff(np.r_[a, len(kk)]); N, lo, hi, S = (np.zeros(n) for _ in range(4))
        q = lambda f: hh[a + np.minimum(c - 1, np.floor(f * (c - 1) + 0.5).astype(int))]  # noqa: E731
        if len(a):
            N[kk[a]], lo[kk[a]], hi[kk[a]] = c, q(0.1), q(0.9)
            o = self.bys[k[self.bys]]; kk, ss = self.key[o], self.s[o]; new = np.r_[True, (np.diff(kk) != 0) | (np.diff(ss) != 0)]; S = np.bincount(kk[new], minlength=n).astype(float)
        return tuple(v[:-1].reshape(self.h_, self.w_) for v in (N, lo, hi, S))

    def use(self, p, only=None):
        """The cells that count, by the vetoes on a cell."""
        c = self.c; k = np.isin(c["kind"], (8, 9)) & (c["h"] > 0.15) & (c["h"] <= SF.STRUCT_TOP_M) & ~np.isin(c["lab"], SF.NOT_BUILT)
        k &= ~((c["pic"] >= 0) | p["kept"]) | (c["rng"] <= p["BUILT_MAX_M"])
        if p["raw"]:
            k &= ~c["fill"]
        if p["CAST_CONF"] > SF.CAST_CONF:
            k &= c["conf"] >= 255 * p["CAST_CONF"]
        return k if only is None else k & only

    def solid(self, walks=None, own=True, cells=None, planes=True, **more):
        p = {**SOLID0, **more}; walks = range(len(self.W)) if walks is None else walks
        k = self.use(p, cells)
        if len(walks) < len(self.W):
            k &= np.isin(self.w, list(walks))
        N, lo, hi, S = self.stats(k); g = sum(self.ground[q] for q in walks); nf = np.bincount(self.key[k & (self.c["kind"] == 9)], minlength=self.w_ * self.h_ + 1)[:-1].reshape(N.shape)
        enough = (N >= p["MIN_PTS"]) & (2 * N >= g); three = np.ones((3, 3))
        ld = np.zeros(N.shape, bool)
        if self.deck_label and nf.any():                                      # a deck by its label (deck_by_label)
            n9, l9, h9, s9 = self.stats(k & (self.c["kind"] == 9)); o = self.stats50(k & (self.c["kind"] == 9))
            ld = (n9 >= p["MIN_PTS"]) & (n9 >= SF.DECK_LABEL_SHARE * N) & (o >= SF.DECK_M[0]) & (s9 >= 2) & ~((g >= np.maximum(p["MIN_PTS"], N)) & (h9 - l9 >= 0.92)) & enough
        st = enough & (hi - lo >= p["STAND_M"]) & (hi >= p["STAND_TOP_M"]) & ~ld & (S >= p["sources"])
        s = st & ~SF.smear_of(st, N, p["HALO_SHARE"], p["across"])
        lab, m = ndimage.label(s, structure=three)
        if m:
            sz = np.bincount(lab.ravel()); low = (sz <= GF.SPECK_SQFT) & (np.asarray(ndimage.maximum(hi, lab, index=np.arange(m + 1))) < 1.2); low[0] = False; s = s & ~low[lab]
        near, add = ndimage.binary_dilation(s, structure=three) if s.any() else s, np.zeros_like(s)
        for q in walks:
            for l in self.lines[q] if planes else ():
                if l is not None and (l & near).sum() >= 0.3 * l.sum():
                    add |= l
        s = s | add
        if own:                                                               # the walks' walls first
            s = s & SF.dense_only(s, N, p["WALL_SHARE"], max(1, int(round(SF.WALL_NEAR_FT))))
            lab, m = ndimage.label(s, structure=three)
            if m:
                big = np.bincount(lab.ravel()) >= p["WALK_ONLY_SQFT"]; big[0] = False; s = big[lab]
        return s

    def stats50(self, k):
        o = self.byh[k[self.byh]]; kk, hh = self.key[o], self.c["h"][o].astype(float); out = np.zeros(self.w_ * self.h_ + 1)
        a = np.flatnonzero(np.r_[True, np.diff(kk) != 0]); c = np.diff(np.r_[a, len(kk)]); out[kk[a]] = hh[a + np.minimum(c - 1, np.floor(0.5 * (c - 1) + 0.5).astype(int))]
        return out[:-1].reshape(self.h_, self.w_)


# ------------------------------------------------------------------ solids: the twin's walls, foot by foot

class Walls:
    """Every foot of wall the clean twin may judge (3 ft tall or more), and a line square to it from 8 ft behind to 8 ft before.
    A place before a wall belongs to it only while no other wall is nearer and no building's inside is reached."""

    def __init__(self, tw, sq, roof=None):
        F, C, A = tw.all.T["f"], tw.all.T["c"], tw.of("wall", "wall_place")
        g = cKDTree(tw.T["ground_xz"]) if len(tw.T["ground_y"]) else None

        def ground(xz, y0):
            if g is None:
                return np.zeros(len(xz)) + y0
            r, i = g.query(xz); return np.where(r < 3 * FT, tw.T["ground_y"][np.minimum(i, len(tw.T["ground_y"]) - 1)], y0)
        real = np.flatnonzero((F["mark"] != TC.PHANTOM) & np.isin(F["prov"], (1, 2, 3))); st = np.searchsorted(C["face"], np.arange(len(F["nu"]) + 1)); feet, foot3, runs = [], [], []
        may = set(A["id"].tolist())
        for f in real:
            a, b = st[f], st[f + 1]; cu, cv, s = C["cu"][a:b].astype(int), C["cv"][a:b].astype(int), C["state"][a:b]
            wall = np.isin(s, (TC.FACE, TC.NOJUDGE, TC.HIDDEN)); nl = F["normal"][f][[0, 2]] / max(np.hypot(*F["normal"][f][[0, 2]]), 1e-9)
            for c in np.unique(cu[wall]):
                k = wall & (cu == c); y = TC.place_of(F, f, (c + 0.5) * FT, (cv[k] + 0.5) * FT); y0 = ground(y[:1, [0, 2]], y[:, 1].min() - FT / 2)[0]; up = y[:, 1] - y0
                if up.max() + FT / 2 < 3 * FT:
                    continue
                m = y[np.argmin(np.abs(up - 1.0))]; foot3.append(m[[0, 2]]); runs.append(m + F["along"][f] * np.linspace(-0.5, 0.5, 5)[:, None] * FT)
                if f in may:
                    low = k & ((lambda q: (q > 0.4) & (q < 2.2))(TC.place_of(F, f, (c + 0.5) * FT, (cv + 0.5) * FT)[:, 1] - y0)); seen = s[low] == TC.FACE
                    if not seen.any():
                        continue
                    r = C["r"][a:b][low][seen]; feet.append((f, c, float(np.median(r[np.isfinite(r)])) if np.isfinite(r).any() else 0.0, y0, seen.mean() >= 0.5, *nl))
        self.n = len(feet); self.tw, self.sq, self.edge0 = tw, sq, None
        self.S = np.arange(-REACH_FT, REACH_FT + 1e-9, STEP_FT); self.i0 = int(np.argmin(np.abs(self.S)))
        if not self.n:
            return
        a = np.array(feet); self.face, self.cu = a[:, 0].astype(int), a[:, 1].astype(int); self.zone = TU.units("0", 0.0, *F["centre"][self.face][:, [0, 2]].T)[1]; self.fold = F["fold"][self.face].astype(int)
        nl = a[:, 5:7]; q = self.face; P = np.stack([F["centre"][q] + F["along"][q] * ((self.cu + u) * FT - F["half_l"][q])[:, None] + F["normal"][q] * a[:, 2:3] for u in (0.25, 0.75)], 1)          # (n, 2, 3): the wall as seen, its own relief in
        self.P, self.nl = P, nl                                              # (kept for walls_why.py: where each foot stands in the twin, as seen, and which way it looks; nothing here reads them)
        s = self.S[None, None, :] * FT; X, Z = P[..., 0, None] + nl[:, None, None, 0] * s, P[..., 2, None] + nl[:, None, None, 1] * s
        near = cKDTree(np.array(foot3)).query(np.stack([X, Z], -1).reshape(-1, 2), workers=-1)[0].reshape(X.shape)
        ins, _ = TE.footprint(tw.T["face"], tw.T["cu"], tw.T["cv"], tw.T["of"], lambda q: ground(q, np.full(len(q), np.nan)), np.stack([X, Z], -1).reshape(-1, 2))
        clear = (near >= s - 0.75 * FT) & ~(ins.reshape(X.shape) & (s > 0.5 * FT))
        clear[..., self.i0:] = np.logical_and.accumulate(clear[..., self.i0:], -1)
        self.free = clear | (s <= 0)
        E = tw.to_map(np.stack([X, np.broadcast_to(a[:, 3, None, None] + 1.0, X.shape), Z], -1).reshape(-1, 3)); self.at = sq.index(E[:, 0], E[:, 1]).reshape(X.shape)
        # what the twin says of the air there, 2 to 6 ft up; right before a wall seen from there it is open air (the looks at the wall went through it)
        got = np.stack([tw.v[np.maximum(i, 0)] * (i >= 0) for i in (self.cell(E, h) for h in (0.75, 1.25, 1.75))]).reshape(3, *X.shape)
        by, seen = s < 2.5 * FT, a[:, 4].astype(bool)[:, None, None]
        thing = (got == PLANT).any(0) | ((got == BUILT).any(0) & ~by); air = ~thing & ((got == EMPTY).any(0) | (by & seen))
        # A SQUARE THE WALL ITSELF RUNS THROUGH IS RIGHT, however little of it lies behind the wall: nothing of it counts as past it
        r = tw.to_map(np.concatenate(runs)); i = sq.index(r[:, 0], r[:, 1]); self.runs = np.zeros(sq.h_ * sq.w_, bool); self.runs[i[i >= 0]] = True
        self.cls = np.where((self.S > 0) & ~(self.runs[np.maximum(self.at, 0)] & (self.at >= 0)), np.where(thing, 2, np.where(air, 1, 3)), 0) * self.free
        self.eave = roof.ravel()[np.maximum(self.at, 0)] & (self.at >= 0) if roof is not None else None

    def cell(self, E, h):
        """The fused cell at a height over the ground there, the lock box NOT left out (these feet go by their wall's own tile)."""
        tw = self.tw; s = tw.square(E[:, 0], E[:, 1]); l = np.floor((tw.g[s] + h - tw.G["z0"]) / tw.G["dz"]); ok = (s >= 0) & (l >= 0) & (l < tw.G["nz"])
        return np.where(ok, s * tw.G["nz"] + np.where(ok, l, 0), -1).astype(np.int64)

    def __call__(self, solid):
        """A drawing against the walls. -> by foot: found (a solid square within a foot of the wall), out (sq ft past it joined to it,
        a foot of wall: in air / where something stands / nobody saw), past (of that in air, beyond the lidar's roof), edge (ft,
        + out: where the drawing ends, against where a right drawing on whole squares would), loose (other solid before it, sq ft); and the lines themselves, joined past the wall."""
        B = solid.ravel()[np.maximum(self.at, 0)] & (self.at >= 0) & self.free; n, two, m = B.shape; i0, one = self.i0, int(round(1 / STEP_FT))
        found = B[..., i0 - one:i0 + one + 1].any(-1)
        reach, gap, on = np.full((n, two), -1), np.zeros((n, two), int), np.ones((n, two), bool); any_ = B[..., i0 - int(1.5 * one):i0 + 1].any(-1)
        for k in range(i0 + 1, m):
            hit = B[..., k] & on; reach[hit] = k; any_ |= hit; gap = np.where(B[..., k], 0, gap + 1); on &= gap <= np.where(any_, GAP_FT, OFF_FT) * one
        K = np.arange(m); join = B & (K > i0) & (K <= reach[..., None]); back = np.where(B & (K <= i0), K, -1).max(-1)
        edge = np.where(reach >= 0, self.S[np.maximum(reach, 0)] + STEP_FT / 2, np.where(back >= 0, np.minimum(self.S[np.maximum(back, 0)] + STEP_FT / 2, 0), np.nan))
        out = np.stack([(join & (self.cls == c)).sum(-1).mean(1) * STEP_FT for c in (1, 2, 3)], 1)
        past = (join & (self.cls == 1) & ~self.eave).sum(-1).mean(1) * STEP_FT if self.eave is not None else np.full(n, np.nan)
        if self.edge0 is None:                                                # where a right drawing ends: the squares the walls run through
            self.edge0 = 0.0; self.edge0 = self(self.runs.reshape(solid.shape))["ends"]
        ends, edge = edge, edge - self.edge0; k = np.isfinite(edge); edge = np.where(k.any(1), np.where(k, edge, 0).sum(1) / np.maximum(k.sum(1), 1), np.nan)
        return dict(found=found.mean(1), out=out, past=past, edge=edge, ends=ends, loose=(B & ~join & (K > i0)).sum(-1).mean(1) * STEP_FT, join=join)


def looked_at(tw, sq):
    """THE WALL EACH CELL LOOKED AT: its own line of sight, from where its camera stood on the map, against the twin's walls.
    -> face (-1 none), how far before that wall the cell lies (m, + out), the wall's normal on the map (e, n), how far off
    the wall truly was (m), and how square on it was looked at (the cosine)"""
    c = sq.c; o, P = tw.up(c["ce"].astype(float), c["cn"].astype(float), c["ch"].astype(float)), tw.up(c["e"].astype(float), c["n"].astype(float), c["h"].astype(float))
    ok = np.isfinite(o).all(1) & np.isfinite(P).all(1); face, off, true, square = np.full(len(ok), -1), np.full(len(ok), np.nan), np.full(len(ok), np.nan), np.ones(len(ok))
    for a in range(0, len(ok), 400000):
        k = np.flatnonzero(ok[a:a + 400000]) + a
        if len(k):
            d = P[k] - o[k]; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); q = tw.all.wall_hits(o[k], d); m = (q["face"] >= 0) & np.isin(q["state"], (TC.FACE, TC.NOJUDGE)); f = q["face"][m]
            face[k[m]] = f; true[k[m]] = q["t"][m]; F = tw.all.T["f"]; rel = np.nan_to_num(tw.all.T["c"]["r"][q["cell"][m]]); off[k[m]] = ((P[k[m]] - F["centre"][f]) * F["normal"][f]).sum(1) - rel; square[k[m]] = -(d[m] * F["normal"][f]).sum(1)
    nm = tw.all.T["f"]["normal"] @ tw.M[:2, :3].T
    return face, off, nm, true, square


def stands_off(tw, d, placed):
    """HOW FAR A WALK LIES ON THE MAP FROM WHERE ITS OWN PHOTOS HAVE IT, moment by moment within 3 s of one (the lock box's ground
    left out). -> metres (k,), or None"""
    import tune_place as TP
    z, fit = TP.load(placed), fit_of(d); tr = PL.read_track(d); tr = tr[np.isfinite(tr).all(1)]
    if not fit or len(tr) < 10:
        return None
    t = np.arange(z["t"][0], z["t"][-1], 1.0); C, _, _, near, _, _ = TP.moment(z, t); j = nearest(tr, t); q = z["doubt"][np.clip(np.searchsorted(z["t"], t), 0, len(z["t"]) - 1)].astype(bool) if "doubt" in z else np.zeros(len(t), bool)
    k = (near < 3) & np.isfinite(C).all(1) & ~q & (np.abs(tr[j, 0] - t) < 0.5); k[k] = TU.open_only(C[k, 0], C[k, 2], tw.box); m = tw.to_map(C[k]); e, n = mapper(fit["T"])(tr[j[k], 1], tr[j[k], 3])
    return np.hypot(m[:, 0] - e, m[:, 1] - n) if k.sum() >= 20 else None


def points_in_depth(tw, p, of, raw, placed):
    """A walk's own points that lie in its boxes, each put in the twin by the photos round its own moment. -> (which of the walk's
    points, the twin's cell each lies in, -1 where none)"""
    import tune_place as TP
    R = TR.read_walk(raw)[0]; k = np.flatnonzero((of >= 0) & ~p["cast"])
    if len(R) != p["own"] or not len(k):
        return np.zeros(0, int), np.zeros(0, int)
    z = TP.load(placed); t = p["t"][k]; X = TP.put(z, R[p["index"][k]][:, 2:5].astype(float), t, within=3)
    if "doubt" in z:
        X[z["doubt"][np.clip(np.searchsorted(z["t"], t), 0, len(z["t"]) - 1)].astype(bool)] = np.nan
    m = np.isfinite(X).all(1); k, U = k[m], tw.to_map(X[m]); s = tw.square(U[:, 0], U[:, 1])
    return k, tw.cell(U[:, 0], U[:, 1], U[:, 2] - np.where(s >= 0, tw.g[s], np.nan))[0]


def shape_of(v, s, pic):
    """A wall as drawn against the wall as it is: s(v) = a + b v + c (3 v^2 - 1) / 2, v from -1 to 1 along it: a how far it
    stands off, b its turn (end against middle), 1.5 c its bow (ends against middle). Each picture's middle in each fifth
    of the wall one vote, far ones held down. -> (a, b, c) or None (under 4 fifths, or 6 votes)"""
    f = np.minimum(((v + 1) * 2.5).astype(int), 4); u, g = np.unique(np.asarray(pic, np.int64) * 5 + f, return_inverse=True)
    if len(u) < 6 or len(np.unique(u % 5)) < 4:
        return None
    y, x = TC.gmedian(s, g, len(u)), TC.gmedian(v, g, len(u)); A = np.c_[np.ones(len(x)), x, (3 * x * x - 1) / 2]; w = np.ones(len(x))
    for _ in range(12):
        q = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]; r = np.abs(y - A @ q); w = np.sqrt(1 / np.maximum(1, r / max(1.5 * 1.4826 * np.median(r), 1e-3)))
    return q


def shift_or_bulge(face, off, use, faces, nm):
    """THE WHOLE LAID WRONG, OR DRAWN TOO WIDE? One shift moves walls that face each other opposite ways; a bulge moves all of
    them out. Of each wall's middle offset: off = out + (its normal) . shift. -> (out m, shift m, what is left m, walls, what
    there was to explain m) or None (under 4 walls, or none that face three ways)"""
    f = [i for i in faces if (use & (face == i)).sum() >= 100]
    if len(f) < 4:
        return None
    y, n = np.array([np.median(off[use & (face == i)]) for i in f]), nm[f] / np.maximum(np.linalg.norm(nm[f], axis=1, keepdims=True), 1e-9); A = np.c_[np.ones(len(f)), n]; w = np.ones(len(f))
    if np.linalg.svd(A / np.sqrt(len(f)), compute_uv=False)[-1] < 0.25:
        return None
    for _ in range(10):
        q = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]; r = np.abs(y - A @ q); w = np.sqrt(1 / np.maximum(1, r / max(1.5 * 1.4826 * np.median(r), 5e-3)))
    r = np.abs(y - A @ q); k = np.arange(len(f)) != (np.argmax(r) if len(f) > 5 else -1); rms = lambda v: float(np.sqrt(np.mean(v[k] ** 2)))  # noqa: E731          (one wall with a fault of its own must not hide the shift of all)
    return float(q[0]), float(np.hypot(*q[1:])), rms(r), len(f), rms(y)


def shapes_said(rows, title, J, zone):
    """rows: [(face, (a, b, c)[, walk])] of faces 8 ft and longer; zone: each face's tile"""
    if not rows:
        say(f"  {title}: no wall 8 ft long seen over 4 fifths of it: cannot say."); return
    q = np.array([r[1] for r in rows]) / IN; st, zn = np.array([r[2] if len(r) > 2 else 0 for r in rows]), zone[[r[0] for r in rows]]; mid = lambda v: f"{np.median(v):.1f}, four in five under {np.percentile(v, 80):.1f}"  # noqa: E731
    say(f"  {title}, {len(rows)} walls 8 ft and longer: OFF {middling(q[:, 0], st, zn)} in the middle, wall by wall {np.percentile(q[:, 0], 10):+.1f} to {np.percentile(q[:, 0], 90):+.1f} (+ is out); TURNED, end to end, {mid(2 * np.abs(q[:, 1]))} in; BOWED, ends against middle, {middling(1.5 * q[:, 2], st, zn)} in the middle, any way {mid(1.5 * np.abs(q[:, 2]))} in ({pct((q[:, 2] < 0).mean())} stand out in the middle).")
    J.append(dict(what=title, walls=len(rows), off_in=float(np.median(q[:, 0])), off_10_90=[float(np.percentile(q[:, 0], p)) for p in (10, 90)], turn_in=float(np.median(2 * np.abs(q[:, 1]))), bow_in=float(np.median(1.5 * q[:, 2]))))


def planes_off(tw, W, faces):
    """THE WALLS ARCORE ITSELF FOUND, against the twin's: they are taken before the cells where a lidar shape's edge is moved
    (surfaces.py plane_all). -> [(face, how far out it stands m, walk's number)] of those along a wall that may judge (within 3 ft
    of it, 15 deg and a foot of overlap), how many run along some other wall of the twin, how many along none"""
    F, out, other, none = tw.all.T["f"], [], 0, 0; wall = np.flatnonzero((F["mark"] != TC.PHANTOM) & np.isin(F["prov"], (1, 2, 3)))
    for q, w in enumerate(W):
        for pe, pn, ph in w["walls"]:
            if ph.max() < 0.5 or np.ptp(ph) < 0.5:                                # (as surfaces.py plane_masks: too low to be a wall)
                continue
            P = tw.up(pe, pn, ph); P = P[np.isfinite(P).all(1)]
            if len(P) < 3:
                continue
            m = P.mean(0); ax = np.linalg.eigh(np.cov((P[:, [0, 2]] - m[[0, 2]]).T))[1][:, 1]; x = P[None] - F["centre"][wall][:, None]          # (walls, corners, 3)
            u, d = (x * F["along"][wall][:, None]).sum(2), np.median((x * F["normal"][wall][:, None]).sum(2), 1); lap = np.minimum(u.max(1), F["half_l"][wall]) - np.maximum(u.min(1), -F["half_l"][wall])
            k = (np.abs(F["along"][wall][:, 0] * ax[0] + F["along"][wall][:, 2] * ax[1]) > np.cos(np.radians(15))) & (lap > FT) & (np.abs(d) < 3 * FT)
            if not k.any():
                none += 1; continue
            i = np.flatnonzero(k)[np.argmin(np.abs(d[k]))]
            if wall[i] in faces:
                out.append((int(wall[i]), float(d[i]), q))
            else:
                other += 1
    return out, other, none


def in_depth(tw, walk, d, raw, placed, lag, may):
    """THE SAME PICTURES ON THE TWO LEDGERS, for the cells the phone itself calls a building. DEPTH: the depth picture's own
    camera (tune_lag.py) put in the twin by the photos round that moment (tune_place.py). PRODUCT: the same grid as the map
    reads it, along the picture's rays, where the map has the walk. Cells by how far the wall truly was (BUILT_MAX_M), not by
    the distance read: cut by that, what reads near stays, what reads far goes, and a lean comes of nothing. -> {ledger: (face, v along it, off it m, picture)}"""
    import tune_lag as TL
    import tune_place as TP
    z, L = TP.load(placed), TL.load(lag); fit = fit_of(d); put, scale = mapper(fit["T"]), float(fit.get("castScale") or 1.0)
    keys = []
    for f in sorted(f for f in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", f)):
        keys += json.load(open(os.path.join(d, f)))
    SS.pose_keys(keys, SS.read_track(d)); onm = {k["name"]: k for k in keys}
    recs, _, flags = TR.read_walk(d); fin = np.isfinite(recs[:, 2:6]).all(1) & ((flags & 3) == 0)
    ij = np.floor(recs[fin][:, [2, 4]]).astype(np.int64); u, inv = np.unique(ij, axis=0, return_inverse=True); med = TC.gmedian(recs[fin, 5].astype(float), inv.ravel(), len(u)); tree = cKDTree(u.astype(float))
    under = lambda X, Z: med[tree.query(np.floor(np.stack([X, Z], 1)))[1]]  # noqa: E731
    F, out, n = tw.all.T["f"], {"depth": [], "product": []}, [0, 0]
    for no, k in enumerate(TL.read_keys(raw)[0]):
        i = TL.row_of(L, k["name"], "rdepth"); m = onm.get(k["name"])
        if i < 0 or m is None or not L["ok"][i]:
            continue
        n[0] += 1
        _, _, _, ns, _, _ = TP.moment(z, k["t"])
        if not ns[0] < 3 or ("doubt" in z and z["doubt"][min(len(z["t"]) - 1, np.searchsorted(z["t"], k["t"]))]):
            continue
        f = os.path.join(d, k["name"].replace(".jpg", ".rdepth")); g, sem = TL.read_grid(f), np.fromfile(f.replace(".rdepth", ".sem"), "u1") if os.path.exists(f.replace(".rdepth", ".sem")) else None
        if g is None or sem is None or len(sem) < 4 + TL.NX * TL.NY:
            continue
        P, _, cf, c = TL.grid_points((L, i), g); q = (sem[4:][c] == 2) & (np.nan_to_num(cf) >= SF.CAST_CONF) & (g[0][c] <= 12)
        if q.sum() < 20:
            continue
        n[1] += 1; c = c[q]; cam = TP.put(z, L["gl"][i][None, :3, 3], k["t"])[0]; D = TP.put(z, P[q], np.full(int(q.sum()), k["t"]))
        V, Pi = m["c2w"], np.linalg.inv(np.asarray(m["proj"], float).reshape(4, 4).T); uv = TL.CELL_UV[c]; a = np.c_[2 * uv[:, 0] - 1, 1 - 2 * uv[:, 1]]; one = np.ones(len(a))
        a4, b4 = np.c_[a, -one, one] @ Pi.T, np.c_[a, one, one] @ Pi.T; w = (b4[:, :3] / b4[:, 3:] - a4[:, :3] / a4[:, 3:]) @ V[:3, :3].T; w /= np.linalg.norm(w, axis=1, keepdims=True); X = V[:3, 3] + w * (g[0][c] * scale)[:, None]
        E, N = put(X[:, 0], X[:, 2]); ce, cn = put(V[0, 3], V[2, 3])
        for name, o, p in (("depth", cam, D), ("product", tw.up(np.array([ce]), np.array([cn]), np.array([V[1, 3] - under(V[None, 0, 3], V[None, 2, 3])[0]]))[0], tw.up(E, N, X[:, 1] - under(X[:, 0], X[:, 2])))):
            if not np.isfinite(o).all() or not np.isfinite(p).any():
                continue
            p = p[np.isfinite(p).all(1)]; r = p - o; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); h = tw.all.wall_hits(np.broadcast_to(o, r.shape), r)
            j = np.flatnonzero(h["ok"] & np.isin(h["face"], may) & (h["t"] <= SF.BUILT_MAX_M)); fc = h["face"][j]
            if len(j):
                x = p[j] - F["centre"][fc]; s = (x * F["normal"][fc]).sum(1) - np.nan_to_num(tw.all.T["c"]["r"][h["cell"][j]]); v = (x * F["along"][fc]).sum(1) / F["half_l"][fc]; e = (np.abs(s) < OWN_FT * FT) & (np.abs(v) <= 1.05); out[name].append((fc[e], np.clip(v[e], -1, 1), s[e], np.full(int(e.sum()), no)))
    return {k: tuple(np.concatenate(c) for c in zip(*v)) if v else None for k, v in out.items()}, n


SOLID_RULES = [("HALO_SHARE", (0.3, 0.4, 0.5, 0.7)), ("BUILT_MAX_M", (4.0, 3.0, 2.5)), ("STAND_M", (0.8, 1.2)), ("STAND_TOP_M", (1.2, 1.8)), ("MIN_PTS", (10, 40)), ("WALL_SHARE", (0.2, 0.3, 0.5)), ("CAST_CONF", (0.5, 0.8))]
NEW_RULES = [("sources", 4, "a square on 4 sources, not 2", r"stands = stands0 & \(ns >= 2\)"), ("raw", True, "the smoothed fill never makes a wall", r"BL, NOT_BUILT\)"), ("kept", True, "the walk's own points cut at BUILT_MAX_M too", r"veto_far = ")]


def solid_rules():
    """-> {key: (words with the home, the numbers changed)}"""
    R = {f"{n}={v:g}": (f"{n} {SOLID0[n]:g} -> {v:g} [{where(n)}]", {n: v}) for n, vs in SOLID_RULES for v in vs}
    R.update({n: (f"{t} (new) [{where(n, as_=p)}]", {n: v}) for n, v, t, p in NEW_RULES})
    for b in (0.4, 0.55, 0.7, 0.85):
        R[f"across={b:g}"] = (f"a wall thinned ACROSS its own run to {b:g} of its crest (new) [{where('THIN_ACROSS')}]", dict(across=b))
        R[f"across={b:g}+BUILT_MAX_M=4+kept"] = (f"the same, and nothing past 4 m, the walk's own points too (new) [{where('THIN_ACROSS')}]", dict(across=b, BUILT_MAX_M=4.0, kept=True))
    far, halo = (lambda a: f"BUILT_MAX_M {SOLID0['BUILT_MAX_M']:g} -> {a:g} [{where('BUILT_MAX_M')}]"), (lambda b: f"HALO_SHARE {SOLID0['HALO_SHARE']:g} -> {b:g} [{where('HALO_SHARE')}]")
    for a in (4.0, 3.0):
        R[f"BUILT_MAX_M={a:g}+kept"] = (f"{far(a)}, the walk's own points cut there too (new) [{where('veto_far', as_=r'veto_far = ')}]", dict(BUILT_MAX_M=a, kept=True))
        for b in (0.3, 0.4):
            R[f"BUILT_MAX_M={a:g}+kept+HALO_SHARE={b:g}"] = (f"{far(a)}, the walk's own points too, and {halo(b)}", dict(BUILT_MAX_M=a, kept=True, HALO_SHARE=b))
    return R


def on_frame(j, sq, kinds=(4,)):
    """A kinds grid of the map's files (structures.json, surfaces-map.json, the lidar's squares) laid on these squares."""
    a = np.isin(np.frombuffer(zlib.decompress(base64.b64decode(j["kinds"])), np.uint8).reshape(j["h"], j["w"]), kinds)
    if abs(float(j["cellM"]) - SQ) > 1e-6:
        raise SystemExit("the map's squares are not a foot")
    out = np.zeros((sq.h_, sq.w_), bool); r, c = np.nonzero(a); r, c = r + int(j["j0"]) - sq.frame[1], c + int(j["i0"]) - sq.frame[0]
    k = (r >= 0) & (c >= 0) & (r < sq.h_) & (c < sq.w_); out[r[k], c[k]] = True
    return out


def by_the_square(tw, sq, solid):
    """A whole drawing against the twin, a square foot at a time and not only along its walls: of what lies inside a building's own walls how
    much is solid; of what is solid outside them, what the twin says of the air 2 to 6 ft up. -> dict of square feet"""
    r, c = np.nonzero(np.ones((sq.h_, sq.w_), bool)); E = np.stack([(c + sq.frame[0] + .5) * SQ, (r + sq.frame[1] + .5) * SQ], 1); i = tw.square(E[:, 0], E[:, 1]); g = np.where(i >= 0, tw.g[np.maximum(i, 0)], np.nan)
    k = np.isfinite(g) & (i >= 0); k[k] &= tw.mine[i[k]]; E, g, i, B = E[k], g[k], i[k], solid.ravel()[k]; P = tw.to_twin(np.c_[E, g]); t = tw.T; G = cKDTree(t["ground_xz"]) if len(t["ground_y"]) else None

    def ground(q):
        d, j = G.query(q); return np.where(d < 10 * FT, t["ground_y"][np.minimum(j, len(t["ground_y"]) - 1)], np.nan)
    ins, _ = TE.footprint(t["face"], t["cu"], t["cv"], t["of"], ground if G is not None else lambda q: np.full(len(q), np.nan), P[:, [0, 2]]); nz, z0, dz = tw.G["nz"], tw.G["z0"], tw.G["dz"]; v = np.zeros((3, len(E)), np.uint8)
    for n, h in enumerate((.75, 1.25, 1.75)):
        l = np.floor((g + h - z0) / dz); ok = (l >= 0) & (l < nz); v[n] = np.where(ok, tw.v[i * nz + np.where(ok, l, 0).astype(np.int64)], 0)
    built, plant, air = (v == BUILT).any(0), (v == PLANT).any(0) & ~(v == BUILT).any(0), ((v == EMPTY).any(0) & ~(v == BUILT).any(0) & ~(v == PLANT).any(0)); o = B & ~ins; q = float(SQ * SQ) * 10.7639
    return dict(inside=ins.sum() * q, solid_inside=(ins & B).sum() * q, outside=o.sum() * q, built=(o & built).sum() * q, plant=(o & plant).sum() * q, air=(o & air).sum() * q, open_air=(air & ~ins).sum() * q)


def sky_of(folders):
    for _, d in folders:
        try:
            return json.load(open(os.path.join(d, "yard-kinds.json")))["kinds"].index("sky")
        except (OSError, ValueError, KeyError):
            continue
    say("  no yard-kinds.json in the pack: cells the yard labeller calls sky are NOT cut (S4 cuts them)."); return None


def solids_part(tw, folders, lidar, made, raws, placed, lags, mend, rules=None, draws=8):
    if "f" not in tw.all.T:
        return {"why": "the clean twin has no walls"}, ["SOLIDS: the clean twin has no walls: cannot say."]
    sky = sky_of(folders); W = loaded("built_cells", [(w, d, None, sky) for w, d in folders], "its built things"); J, end = {}, []
    if not W:
        return {"why": "no walk's built things could be read"}, ["SOLIDS: no walk's built things could be read."]
    sq = Squares(W, deck_label=sky is not None); say(f"SOLIDS, {len(W)} walks: " + "; ".join(f"{w['walk']} {len(w['cells'][0]):,} built cells of {w['pictures']} pictures, {len(w['walls'])} ARCore walls" for w in W))
    roof = on_frame(json.load(open(lidar)), sq, (1, 4)) if lidar else None
    wl = Walls(tw, sq, roof)
    if not wl.n:
        return {"why": "no wall of the clean twin may judge a place here"}, ["SOLIDS: no foot of wall the clean twin may judge: cannot say."]
    nW = len(W); one = np.ones(wl.n); z0 = np.zeros(wl.n, int)
    say(f"  THE WALLS JUDGED: {wl.n:,} feet of {len(np.unique(wl.face))} faces, 3 ft tall or more, in {len(np.unique(wl.zone))} zones. All that follows is SQUARE FEET OF SOLID PAST THE WALL, JOINED TO IT, FOR EACH FOOT OF WALL (so: how many feet it bulges), in air the twin saw empty, the squares the wall itself runs through not counted (they stand half a foot out as it is); and the share of the wall found (a solid square within a foot).")

    def told_of(t, st=z0, zn=wl.zone, w=one):
        q = ratio(t["out"][:, 0] * w, w, st, zn); return told(q, 1, " ft", 2)

    def row(name, t):
        J.setdefault("rows", []).append(dict(what=name, out_air=float(t["out"][:, 0].mean()), out_thing=float(t["out"][:, 1].mean()), out_unseen=float(t["out"][:, 2].mean()), past_eaves=float(np.nanmean(t["past"])) if np.isfinite(t["past"]).any() else None, found=float(t["found"].mean()), loose=float(t["loose"].mean()), edge_ft=float(np.nanmedian(t["edge"])) if np.isfinite(t["edge"]).any() else None))
        r = J["rows"][-1]; say(f"  {name}: {told_of(t)} in air; {r['out_thing']:.2f} where something stands, {r['out_unseen']:.2f} nobody saw" + (f"; of the air {r['past_eaves']:.2f} past the lidar's roof, which is what the shade map gets" if r["past_eaves"] is not None else "") + f"; wall found {pct(r['found'])}; the drawing ends {r['edge_ft'] if r['edge_ft'] is not None else float('nan'):+.1f} ft from where a right one would, in the middle (+ out); {pct((t['edge'] < -1).mean())} of the wall is drawn over a foot short, {pct(np.isnan(t['edge']).mean())} not at all; other solid before it {r['loose']:.2f}.")
        return t
    # the finished map, when it is given
    if made:
        f = next((os.path.join(made, n) for n in ("structures.json", "surfaces-map.json") if os.path.exists(os.path.join(made, n))), None)
        if f:
            km = on_frame(json.load(open(f)), sq); t = row(f"THE MAP AS MADE ({os.path.basename(f)}, the lidar's shapes and the walks')", wl(km))
            end.append(f"THE MAP AS MADE: {told_of(t)} of solid past each foot of wall in air seen empty" + (f", {np.nanmean(t['past']):.2f} of it past the lidar's roof (what the shade map gets)" if np.isfinite(t["past"]).any() else "") + f"; wall found {pct(t['found'].mean())}.")
        else:
            made = None
    if not made:
        say("  THE MAP AS MADE: not given (--made, a folder with structures.json): what follows is the walks' own walls, as \"the walks' walls first\" draws them, without the lidar's shapes.")
    own = sq.solid(); t0 = row(f"THE WALKS' OWN WALLS, {nW} together", wl(own))
    for nm, m_ in ((("the map as made", km),) if made else ()) + ((("the lidar alone", roof),) if roof is not None else ()) + (("the walks' own walls", own),):
        a_ = by_the_square(tw, sq, m_); J.setdefault("squares", {})[nm] = {k: float(v) for k, v in a_.items()}
        l_ = (f"BY THE SQUARE FOOT, {nm}: inside the twin's own buildings' walls {a_['solid_inside']:,.0f} of {a_['inside']:,.0f} sq ft is solid ({pct(a_['solid_inside'] / max(a_['inside'], 1))}); outside them {a_['outside']:,.0f} sq ft is, of which the twin sees something built on {a_['built']:,.0f}, "
              f"plant on {a_['plant']:,.0f}, OPEN AIR ON {a_['air']:,.0f} (of {a_['open_air']:,.0f} it sees open 2 to 6 ft up), and says nothing of the rest.")
        say("  " + l_); end.append(l_)
    if t0["found"].mean() < 0.3:
        say("  MIND: under a third of the twin's walls have a solid square within a foot. The walks saw few of them, or the twin or the walks are LAID WRONG on the map: read nothing below before that is settled."); end.append("SOLIDS: UNDER A THIRD OF THE WALLS WERE FOUND AT ALL: the placing is to be settled before anything here is believed.")
    if made:
        r_, c_ = np.nonzero(km); i_ = tw.square((c_ + sq.frame[0] + .5) * SQ, (r_ + sq.frame[1] + .5) * SQ); i_ = (i_ >= 0) & tw.mine[np.maximum(i_, 0)]          # (the lock box's squares not counted)
        r2, c2 = np.nonzero(own); j_ = tw.square((c2 + sq.frame[0] + .5) * SQ, (r2 + sq.frame[1] + .5) * SQ); j_ = (j_ >= 0) & tw.mine[np.maximum(j_, 0)]; share_ = float(km[r2[j_], c2[j_]].mean()) if j_.any() else float("nan")
        say(f"    of the map's solid square feet {pct(own[r_[i_], c_[i_]].sum(), max(1, i_.sum()))} are the walks' own walls; of what bulges in it, {pct((wl(km & own)['out'][:, 0]).sum(), max(wl(km)['out'][:, 0].sum(), 1e-9))} (the rest is the lidar's shapes moved by them, and what was filled in). {pct(share_)} of the walks' walls drawn here are solid in it{' (decks of the lidar take some)' if share_ > .9 else ': UNDER NINE IN TEN, so that map was made of other walks, other grids or other words (SURF_STUDY) than these'}.")
    each = [wl(sq.solid([q])) for q in range(nW)]
    if nW > 1:
        say("  ONE WALK ALONE (feet out in air; wall found): " + "; ".join(f"{w['walk']} {t['out'][:, 0].mean():.2f}, {pct(t['found'].mean())}" for w, t in zip(W, each)) + f". In the middle {np.median([t['out'][:, 0].mean() for t in each]):.2f} ft and {pct(np.median([t['found'].mean() for t in each]))}, against {t0['out'][:, 0].mean():.2f} and {pct(t0['found'].mean())} together.")
        J["alone"] = [dict(walk=w["walk"], out_air=float(t["out"][:, 0].mean()), found=float(t["found"].mean())) for w, t in zip(W, each)]

    # ---- WHERE THE BULGE COMES FROM
    face, off, nm, true, square = looked_at(tw, sq); base, free = sq.use(SOLID0), sq.use({**SOLID0, "BUILT_MAX_M": np.inf}); ztile = TU.units("0", 0.0, *tw.all.T["f"]["centre"][:, [0, 2]].T)[1]; faces = np.unique(wl.face)
    # (a cell in a place the twin says a plant stands in was stopped by that, not by the wall behind it)
    i_ = wl.cell(np.c_[sq.c["e"], sq.c["n"]].astype(float), sq.c["h"].astype(float)); k = (face >= 0) & (np.abs(off) < OWN_FT * FT) & ~((i_ >= 0) & (tw.v[np.maximum(i_, 0)] == PLANT)); kf = k & free
    mine_ = kf & np.isin(face, faces); near5 = mine_ & (true <= SF.BUILT_MAX_M)          # (near5: by how far the wall TRULY was; the lock box's walls left out of both)
    if (k & base).sum() < 200:
        say("  WHERE THE BULGE COMES FROM: under 200 cells looked at a wall of the twin: cannot say.")
    else:
        # each cell's lean: the middle of what looked at the same wall from about as far. BY THE WALL'S TRUE DISTANCE, AND OF ALL
        # THE CELLS, NOT OF THOSE THE DRAWING TAKES: BUILT_MAX_M asks the distance AS READ, so of a wall 18 ft off it lets in the cells that read
        # it too near and no others, and a scatter without any lean looks like one (5 in, on a made-up yard)
        clean = lambda **m: sq.solid(planes=False, **m)  # noqa: E731
        t2, t3, t4 = wl(clean(cells=k)), wl(clean(cells=face >= 0)), wl(clean()); D = np.searchsorted(FROM_FT[1:-1], np.nan_to_num(true) / FT, "right"); nd = len(FROM_FT) - 1; q = np.maximum(face, 0) * nd + D
        med = TC.gmedian(off[kf], q[kf], len(nm) * nd); med = np.where(np.bincount(q[kf], minlength=len(med)) >= 30, med, np.repeat(np.nan_to_num(TC.gmedian(off[kf], face[kf], len(nm))), nd)); lean_ = np.nan_to_num(med)[q]
        # a cell put to the other side of its lean reads that much farther or nearer, and BUILT_MAX_M is asked again; those it could let in neither way are left out
        slope = np.maximum(square, 0.2); far_ = lambda m, i: np.where(sq.c["pic"][i] >= 0, sq.c["rng"][i] + (off[i] - m) / slope[i], sq.c["rng"][i])  # noqa: E731
        i = np.flatnonzero(kf); i = i[(sq.c["pic"][i] < 0) | (np.minimum(far_(off[i] - lean_[i], i), far_(lean_[i] - off[i], i)) <= SF.BUILT_MAX_M)]; kk = np.zeros(len(face), bool); kk[i] = True
        f, some, got, rnd = face[i], sq.only(kk), [], np.random.default_rng(1); e, n = some.c["e"].astype(float), some.c["n"].astype(float)
        grp = np.unique((some.src.astype(np.int64) * len(nm) + f) * 10000 + np.where(some.c["pic"] >= 0, 0, np.floor(some.c["t"] / TU.STRETCH_S)).astype(np.int64), return_inverse=True)[1].ravel()
        for _ in range(draws):
            at = np.where(rnd.random(grp.max() + 1) < 0.5, -1.0, 1.0)[grp] * (off[i] - lean_[i]); mv = at - off[i]; some.c = {**some.c, "rng": far_(at, i).astype(np.float32)}
            some.put(np.floor((e + mv * nm[f, 0]) / SQ).astype(int), np.floor((n + mv * nm[f, 1]) / SQ).astype(int)); got.append(wl(some.solid(planes=False)))
        t1 = {q: np.mean([g[q] for g in got], 0) for q in ("out", "found")}
        b, c, c3, c4, d = (float(t["out"][:, 0].mean()) for t in (t1, t2, t3, t4, t0)); lean = ratio(t2["out"][:, 0], one, z0, wl.zone, less=(t1["out"][:, 0], one))
        say(f"  WHERE IT COMES FROM, part by part: a wall drawn without any error makes none (its own squares are not counted); (1) the real cells' own SCATTER WITH NO LEAN AT ALL (the middle of each wall and distance put on the wall, each picture's distances off it turned about it at random, the cut at BUILT_MAX_M asked again; {draws} draws) {b:.2f} ft; (2) THEIR LEAN {told(lean, 1, ' ft', 2)}; (3) cells OVER {OWN_FT:.0f} FT OFF the wall they looked at, or stopped by a plant before it, {c3 - c:+.2f}; (4) cells that looked at NO WALL of the twin, or another way, {c4 - c3:+.2f}; (5) the walls ARCORE ITSELF drew {d - c4:+.2f} (here; the most of what they do is to move the lidar's shapes, which only the finished map shows). Together {d:.2f}.")
        # by the wall's true distance, a picture and a wall one vote
        u, g_ = np.unique((sq.src[mine_].astype(np.int64) * len(nm) + face[mine_]) * nd + D[mine_], return_inverse=True); u = np.stack([u // nd // len(nm), u // nd % len(nm), u % nd], 1); g_ = g_.ravel(); mid = TC.gmedian(off[mine_], g_, len(u)); many = np.bincount(g_) >= 5
        st_ = np.zeros(len(u), np.int64)
        for q_, w in enumerate(W):
            m_ = sq.w[mine_] == q_; v_ = np.zeros(len(u)); np.maximum.at(v_, g_[m_], sq.c["t"][mine_][m_]); r_ = u[:, 0] // 100000 == q_; st_[r_] = TU.units(w["walk"], v_[r_], 0 * v_[r_], 0 * v_[r_])[0]
        q = TC.gmedian(off[near5], face[near5], len(nm))[faces] / IN; q = q[np.isfinite(q)]; by_ = []
        for g1, nm_ in enumerate(names(FROM_FT)):
            m_ = mine_ & (D == g1); r_ = many & (u[:, 2] == g1); cut_ = m_ & base
            if m_.sum() >= 100 and r_.any():
                x = TU.sure(lambda w_: TU.middle(mid[r_], w_), st_[r_], ztile[u[r_, 1]], n=200)  # noqa: B023
                by_.append(dict(bin=nm_, cells=int(m_.sum()), off_in=float(np.median(off[m_]) / IN), sure=x, scatter_in=float(1.4826 * np.median(np.abs(off[m_] - np.median(off[m_]))) / IN), let_in=float(cut_.sum() / m_.sum()), off_let_in=float(np.median(off[cut_]) / IN) if cut_.sum() >= 100 else None, long_pct=float(np.median(-off[m_] / (slope[m_] * true[m_])) * 100)))
        J["out_by_wall"] = q.tolist()
        say("    THE CELLS OFF THEIR WALLS BY HOW FAR THE WALL TRULY WAS (+ is out, toward the phone; a picture and a wall one vote; as a share of the way there along the sight; then the scatter, one standard deviation; and the same of only those the drawing lets in): " + "; ".join(f"{x['bin']} {told(x['sure'], 1 / IN, ' in', 1)}, which is read {abs(x['long_pct']):.1f}% {'long' if x['long_pct'] > 0 else 'short'}, scatter {x['scatter_in']:.1f}" + (f", let in {pct(x['let_in'])}: {x['off_let_in']:+.1f}" if x["off_let_in"] is not None else ", none let in") for x in by_)
            + f". Walls nearer than {SF.BUILT_MAX_M / FT:.0f} ft, wall by wall: {np.median(q) if len(q) else float('nan'):+.1f} in the middle, {np.percentile(q, 10) if len(q) else float('nan'):+.1f} to {np.percentile(q, 90) if len(q) else float('nan'):+.1f}; about their lean the cells scatter {pcts(np.abs(off[near5] - lean_[near5]) / IN)} in (50/80/95%).")
        for x in by_:
            z = x.pop("sure"); x.update(lo_in=float(z["lo"]) / IN, hi_in=float(z["hi"]) / IN, thin=bool(z["thin"]))
        L = [(nm_, shift_or_bulge(face, off, near5 & m_, faces, nm)) for nm_, m_ in [("the walks together", np.ones(len(face), bool))] + ([(w["walk"], sq.w == q_) for q_, w in enumerate(W)] if nW > 1 else [])]
        if any(x for _, x in L):
            say("    LAID WRONG OR DRAWN TOO WIDE (one shift of everything, which is the placing's, against so much OUT on every side at once; what the walls stand off before and after both are taken out, root mean square, the worst wall left aside; when half or more is left it is NEITHER, but some walls by themselves): " + "; ".join(f"{nm_} shifted {x_[1] / IN:.1f} in, out {x_[0] / IN:+.1f} in, {x_[4] / IN:.1f} before and {x_[2] / IN:.1f} left, {x_[3]} walls{': NEITHER' if x_[2] > 0.5 * x_[4] and x_[4] > 2 * IN else ''}" if x_ else f"{nm_} cannot say" for nm_, x_ in L) + ".")
            if L[0][1]:
                x_ = L[0][1]; end.append(f"SOLIDS, LAID WRONG OR DRAWN TOO WIDE: the walks together stand {x_[1] / IN:.1f} in to one side and {x_[0] / IN:+.1f} in out on all; of {x_[4] / IN:.1f} in the walls stand off, {x_[2] / IN:.1f} is left when both are taken out ({x_[3]} walls)" + (": NEITHER, but some walls by themselves." if x_[2] > 0.5 * x_[4] and x_[4] > 2 * IN else "."))
            J["placing"] = [dict(who=nm_, out_in=x_[0] / IN, shift_in=x_[1] / IN, left_in=x_[2] / IN, before_in=x_[4] / IN, walls=x_[3]) for nm_, x_ in L if x_]
        J["cause"] = dict(scatter=b, looked=c, over_4ft=c3 - c, other=c4 - c3, planes=d - c4, all=d, lean=float(lean["at"]), lean_lo=float(lean["lo"]), lean_hi=float(lean["hi"]), thin=bool(lean["thin"]), off_in=float(np.median(q)) if len(q) else None, by_distance=by_)
        end.append(f"SOLID PAST THE WALLS, {d:.2f} ft for each foot of wall together ({np.median([t['out'][:, 0].mean() for t in each]):.2f} for one walk): the cells' scatter with no lean at all {b:.2f}, their lean {told(lean, 1, ' ft', 2)}, cells over {OWN_FT:.0f} ft off or stopped by a plant {c3 - c:+.2f}, cells that looked at no wall {c4 - c3:+.2f}, ARCore's own walls {d - c4:+.2f}.")

    # ---- WHAT IT IS MADE OF: the cells in the squares out there against those on the walls
    s_ = np.broadcast_to(wl.S, wl.at.shape); m = wl.at >= 0; n_ = np.bincount(wl.at[m], minlength=sq.h_ * sq.w_); mid = np.bincount(wl.at[m], s_[m], sq.h_ * sq.w_) / np.maximum(n_, 1)
    outq = np.zeros(sq.h_ * sq.w_ + 1, bool); j = t0["join"] & (wl.cls == 1); outq[wl.at[j]] = True; onq = np.zeros_like(outq); onq[wl.at[m & (np.abs(s_) < 0.6)]] = True
    outq[:-1] &= mid > 0.6; onq &= ~outq; ko, kw = outq[sq.key] & base, onq[sq.key] & base; c = sq.c
    if ko.sum() >= 50 and kw.sum() >= 50:
        cl = [(nm_, (c["rng"] >= a_ * FT) & (c["rng"] < b_ * FT)) for a_, b_, nm_ in zip((0, 6.5, 10, 13), (6.5, 10, 13, 1e9), ("under 6.5 ft", "6.5-10 ft", "10-13 ft", "over 13 ft"))]
        cl += [("the walks' own points", c["pic"] < 0), ("smoothed fill", c["fill"]), ("raw, confidence under half", ~c["fill"] & (c["conf"] < 128) & (c["pic"] >= 0)), ("raw, over half", ~c["fill"] & (c["conf"] >= 128) & (c["pic"] >= 0))]
        cl += [("the phone says building", c["lab"] == 2), ("structure or thing", np.isin(c["lab"], (7, 8))), ("no label or other", ~np.isin(c["lab"], (2, 7, 8))), ("labelled a floor", c["kind"] == 9)] + [(f"walk {w['walk']}", sq.w == q) for q, w in enumerate(W)]
        if (face >= 0).any():
            cl += [("looked at another wall or none", face < 0)]
        L = [(nm_, float((q & ko).sum() / ko.sum()), float((q & kw).sum() / kw.sum())) for nm_, q in cl]; J["made_of"] = [dict(what=a_, out=b_, on=c_) for a_, b_, c_ in L]
        say(f"  WHAT THE SQUARES OUT THERE ARE MADE OF ({int(outq.sum()):,} sq ft in air, {int(ko.sum()):,} cells), a class's share of them against its share of the cells ON the walls ({int(kw.sum()):,}): " + "; ".join(f"{a_} {pct(b_)} against {pct(c_)}" for a_, b_, c_ in L if max(b_, c_) >= 0.02))
        say(f"    A square out there holds {np.median(np.bincount(sq.key[ko], minlength=len(outq))[outq]):.0f} cells in the middle, one on a wall {np.median(np.bincount(sq.key[kw], minlength=len(onq))[onq & (np.bincount(sq.key[kw], minlength=len(onq)) > 0)]):.0f}.")
    else:
        say("  WHAT THE SQUARES OUT THERE ARE MADE OF: too few cells out there to say.")

    # ---- THE RULES OF THE DRAWING, TRIED
    R = rules if rules is not None else solid_rules(); col = lambda t: np.stack([t["out"][:, 0], t["found"], one], 1)  # noqa: E731
    tg, ta = {"as it is": col(t0)}, {"as it is": np.concatenate([col(t) for t in each])}; _W.update(sq=sq, wl=wl)
    jobs = [(q, more) for _, more in R.values() for q in [None] + (list(range(nW)) if nW > 1 else [])]; got = in_parallel(_solid_job, jobs); per = len(jobs) // max(len(R), 1); lost = {}
    for i, k_ in enumerate(R):
        g = got[i * per:(i + 1) * per]; tg[k_] = col(g[0]); lost[k_] = g[0]["past"]; ta[k_] = np.concatenate([col(t) for t in g[1:]]) if nW > 1 else tg[k_]
    cost = lambda bad, good, size: bad / max(size, 1e-9)  # noqa: E731
    say("  EVERY NUMBER OF THE DRAWING TRIED, the walks together, on all that is counted (feet out in air; share of the wall found): as it is " + ", ".join(f"{k_} {t.sum(0)[0] / wl.n:.2f} {pct(t.sum(0)[1], wl.n)}" for k_, t in tg.items()).replace("as it is ", "", 1))
    J["tried"] = [dict(rule=k_, out_air=float(t.sum(0)[0] / wl.n), found=float(t.sum(0)[1] / wl.n), past_eaves=float(np.nanmean(lost[k_])) if k_ in lost and np.isfinite(lost[k_]).any() else None) for k_, t in tg.items()]
    for title, tab, fold, walk, st, zn in ((f"THE WALKS TOGETHER ({nW})", tg, wl.fold, z0, z0, wl.zone), ("ONE WALK ALONE", ta, np.tile(wl.fold, nW), np.repeat(np.arange(nW), wl.n), np.repeat(np.arange(nW), wl.n), np.tile(wl.zone, nW))):
        if title == "ONE WALK ALONE" and nW < 2:
            continue
        if tw.box:
            g, x = as_named(f"SOLIDS, {title}", tab, cost, st, zn, {k_: t for k_, (t, _) in R.items()}); J.setdefault("held", []).append(dict(g, who=title)); end.append(x); continue
        held, picks, final = held_out(tab, "as it is", cost, fold, walk, SOLID_LOSS, 0.02); b = tab["as it is"]; dq = ratio(held[:, 0], held[:, 2], st, zn, less=(b[:, 0], b[:, 2])); x, y = b[:, 0].sum() / b[:, 2].sum(), held[:, 0].sum() / b[:, 2].sum(); f0, f1 = b[:, 1].sum() / b[:, 2].sum(), held[:, 1].sum() / b[:, 2].sum()
        say(f"  {title}, JUDGED WHERE IT WAS NOT FITTED: {x:.2f} -> {y:.2f} ft out (change {told(dq, 1, ' ft', 2)}), wall found {pct(f0)} -> {pct(f1)}; chosen: " + ", ".join(f"{k_} {n_}x" for k_, n_ in picks.most_common(4)))
        eaves = f"; past the lidar's roof, all counted, {np.nanmean(t0['past']):.2f} -> {np.nanmean(lost[final]):.2f} ft (the walks together: what the shade map gets)" if final in lost and np.isfinite(lost[final]).any() and np.isfinite(t0["past"]).any() else ""
        halved, kept = y <= 0.5 * x, f1 >= (1 - SOLID_LOSS) * f0; J.setdefault("held", []).append(dict(who=title, out=x, held=y, change=[float(dq[q]) for q in ("at", "lo", "hi")] if dq else None, found=f0, found_held=f1, final=final, thin=bool(dq["thin"]) if dq else True, halved=bool(halved and kept)))
        end.append(f"SOLIDS, {title}: " + (f"{R[final][0]}: {x:.2f} -> {y:.2f} ft out on places it was not fitted on, wall found {pct(f0)} -> {pct(f1)}{eaves}; {chosen(picks, final)}: " + ("NO GAIN where it was not fitted" if y > 0.95 * x else "HALVED within what may be lost" if halved and kept else "NOT halved" if kept else "costs too much wall") + ("; THIN, cannot say" if dq and dq["thin"] else "" if dq and dq["hi"] < 0 else "; not sure of its sign") if final != "as it is" else f"no number of the drawing tried here lessens it within 5% of the wall lost (as it is {told(ratio(b[:, 0], b[:, 2], st, zn), 1, ' ft', 2)})."))

    k_ = next((h["final"] for h in J.get("held", []) if h.get("final")), "as it is")
    if nW > 1 and k_ != "as it is":
        c = [[float(wl(sq.solid([i for i in range(nW) if i != q], **m))["out"][:, 0].mean()) for m in ({}, R[k_][1])] for q in range(nW)]
        say(f"    {k_}, the walks together with one left out, walk by walk (feet out in air): " + "; ".join(f"{a:.2f} -> {b:.2f}" for a, b in c) + (": less whichever is left out." if all(b < a for a, b in c) else ": NOT less with every walk left out."))
    # ---- THE WALLS' OWN SHAPE AS DRAWN
    J["shape"] = []; F = tw.all.T["f"]; long_ = np.unique(wl.face)[2 * F["half_l"][np.unique(wl.face)] >= 8 * FT]; rows = []
    for f in long_:
        m = (wl.face == f) & np.isfinite(t0["edge"]) & (np.abs(t0["edge"]) < 6)
        q = shape_of((wl.cu[m] + 0.5) * FT / F["half_l"][f] - 1, t0["edge"][m] * FT, np.arange(int(m.sum())) // 5) if m.sum() >= 6 else None
        if q is not None:
            rows.append((f, q))
    shapes_said(rows, "THE WALLS AS DRAWN (where the solid ends, against a right drawing on the same squares)", J["shape"], ztile)
    P_ = tw.up(sq.c["e"].astype(float), sq.c["n"].astype(float), sq.c["h"].astype(float)); rows = []
    for f in long_:
        for q in range(nW):
            m = near5 & (face == f) & (sq.w == q)
            if m.sum() >= 60:
                r = shape_of(np.clip(((P_[m] - F["centre"][f]) @ F["along"][f]) / F["half_l"][f], -1, 1), off[m], sq.src[m])
                if r is not None:
                    rows.append((f, r, q))
    shapes_said(rows, "THE CELLS THAT LOOKED AT THEM from nearer than 16 ft, a walk and a wall at a time (PRODUCT)", J["shape"], ztile)
    L, other, none = planes_off(tw, W, set(faces.tolist()))
    if L:
        o = np.array([x[1] for x in L]) / IN; x = f"THE WALLS ARCORE ITSELF FOUND, which come before the cells where a lidar shape is moved [{where('plane_all', as_='walls = .wall_w.*plane_all')}]: {len(L)} along a wall that may judge stand {middling(o, [x[2] for x in L], ztile[[x[0] for x in L]])} out in the middle, one by one {np.percentile(o, 10):+.1f} to {np.percentile(o, 90):+.1f}, {middling(np.abs(o), [x[2] for x in L], ztile[[x[0] for x in L]])} off either way"
        say(f"  {x}; {other} more lie along another wall of the twin, {none} along none it knows (cannot say)."); J["planes"] = dict(n=len(L), out_in=float(np.median(o)), either_in=float(np.median(np.abs(o))), other=other, none=none); end.append(x + ".")
    elif other + none:
        say(f"  THE WALLS ARCORE ITSELF FOUND: {other + none}, none of them along a wall that may judge: cannot say.")
    both = {"depth": [], "product": []}; F_ = dict(folders)
    for w in W:
        i = w["walk"]
        if i in placed and i in lags and raws.get(i):
            try:
                g, n_ = in_depth(tw, i, F_[i], raws[i], placed[i], lags[i], long_)
            except (OSError, ValueError, KeyError) as ex:
                say(f"  walk {i}: its photo placing or its lag file could not be read ({type(ex).__name__})."); continue
            say(f"  walk {i} on both ledgers: {n_[1]} of {n_[0]} pictures with their own camera lie within 3 s of a placed photo and see a building.")
            for f in long_:
                r = {k_: shape_of(*(c_[v_[0] == f] for c_ in v_[1:])) if v_ is not None and (v_[0] == f).sum() >= 60 else None for k_, v_ in g.items()}
                if r["depth"] is not None and r["product"] is not None:
                    both["depth"].append((f, r["depth"], int(TU.REPLAY_OF.get(i, i)) % 1000000)); both["product"].append((f, r["product"], int(TU.REPLAY_OF.get(i, i)) % 1000000))
    if both["depth"]:
        shapes_said(both["product"], "THE SAME PICTURES' WALLS, PRODUCT (as the map has them)", J["shape"], ztile); shapes_said(both["depth"], "THE SAME PICTURES' WALLS, DEPTH (each put in the twin by its own photos: explains, never judges)", J["shape"], ztile)
        d_ = np.array([(a[1] - b[1]) / IN for a, b in zip(both["product"], both["depth"])]); a_ = np.array([b[1][0] / IN for b in both["depth"]]); p_ = np.array([b[1][0] / IN for b in both["product"]])
        w_, zn_ = np.array([r[2] for r in both["depth"]]), ztile[[r[0] for r in both["depth"]]]; m_ = lambda v: middling(v, w_, zn_)  # noqa: E731
        x = f"WHY THE WALLS STAND WHERE THEY DO, {len(d_)} walls and walks: they stand off {m_(np.abs(p_))} in the middle, either way (PRODUCT); {m_(np.abs(a_))} when each picture has its own camera (DEPTH: the depth itself, and the photos' own placing); the walk's place on the map and the pictures' lag together move them {m_(np.abs(d_[:, 0]))} ({np.median(d_[:, 0]):+.1f} with its sign), turn them {np.median(2 * np.abs(d_[:, 1])):.1f} end to end and bow them {np.median(1.5 * np.abs(d_[:, 2])):.1f}."
        say("  " + x); J["why"] = dict(walls=len(d_), product_in=float(np.median(np.abs(p_))), depth_in=float(np.median(np.abs(a_))), place_in=float(np.median(np.abs(d_[:, 0])))); end.append(x)
    else:
        say("  DEPTH LEDGER: no walk has its photo placing, its lag file and its raw folder all given, or none sees a long wall: whether it is depth or place cannot be said here.")

    # ---- THE LAG UNDONE, DRAWN AGAIN
    if mend:
        jobs = [(w, d, os.path.join(mend, f"mend-{w}"), sky) for w, d in folders if os.path.isdir(os.path.join(mend, f"mend-{w}")) and w in {q["walk"] for q in W}]; M = loaded("built_cells", jobs, "its mended pictures")
        if M:
            same = [q for q, w in enumerate(W) if w["walk"] in {m["walk"] for m in M}]; M = [next(m for m in M if m["walk"] == W[q]["walk"]) for q in same]; s2 = Squares(M, sq.frame, sq.deck_label); told_, n_ = 0, [0, 0]
            put_ = np.zeros(len(s2.w), bool); was = np.zeros(len(sq.w), bool)                          # the cells of the pictures whose own camera WAS found, mended and as they were
            for q2, (q, m) in enumerate(zip(same, M)):
                left = lag_left(os.path.join(mend, f"mend-{m['walk']}")); told_ += left is not None; nm_ = m["names"]; good = np.array([left is None or n not in left for n in nm_] + [True]); n_[0] += int(good[:-1].sum()); n_[1] += len(nm_)          # (the last: the walk's own points, which never lagged)
                for k_, z, at in ((put_, s2, q2), (was, sq, q)):
                    i = z.w == at; k_[i] = good[np.where(z.c["pic"][i] >= 0, z.c["pic"][i], len(nm_))]
            a, b, c, d = wl(sq.solid(same)), wl(s2.solid()), wl(sq.solid(same, cells=was)), wl(s2.solid(cells=put_)); dq = ratio(d["out"][:, 0], one, z0, wl.zone, less=(c["out"][:, 0], one)); v = lambda t: f"{t['out'][:, 0].mean():.2f} ft and {pct(t['found'].mean())}"  # noqa: E731
            x = f"THE PICTURES' LAG UNDONE, {len(M)} walks, the same drawing (feet out in air; wall found): THE SAME {n_[0]:,} PICTURES before {v(c)}, after {v(d)} (change {told(dq, 1, ' ft', 2)}); with the {n_[1] - n_[0]:,} pictures whose camera was not found left in as they are {v(a)} -> {v(b)}" + ("" if told_ == len(M) else "; MIND: a mended folder has no keys saying which it left, and all its pictures are taken as mended") + "."
            say("  " + x); end.append(x); J["mended"] = dict(before=float(c["out"][:, 0].mean()), after=float(d["out"][:, 0].mean()), found=[float(c["found"].mean()), float(d["found"].mean())], all_before=float(a["out"][:, 0].mean()), all_after=float(b["out"][:, 0].mean()), pictures=n_)
        else:
            say("  THE PICTURES' LAG UNDONE: no mended folder could be read.")
    return J, end


def lag_left(d):
    """The pictures of a mended folder whose raw depth stays the old way (tune_lag.py mend: "left" in its keys), or None when it says nothing"""
    f = [x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)]
    return {k.get("name") for x in f for k in json.load(open(os.path.join(d, x))) if "rdepth" in (k.get("left") or [])} if f else None


def pcts(v, q=(50, 80, 95), d=1):
    return " / ".join(f"{x:.{d}f}" for x in np.percentile(v, q)) if len(v) else "-"


# ------------------------------------------------------------------ trunks

def walk_trunks(walk, d):
    """trunks.py's trunks of one walk on the map: its trunks.json where the folder holds one, else its own rule on the same
    points. -> dict(line=[(height, e, n, half thickness)] a trunk, path: where the phone went)"""
    fit = fit_of(d)
    if not fit:
        return {"walk": walk, "why": "it has no place on the map"}
    T = fit["T"]; put, k_ = mapper(T), float(T.get("s") or 1.0); f = os.path.join(d, "trunks.json"); track = PL.read_track(d); track = track[np.isfinite(track).all(1)]
    L = json.load(open(f)).get("trunks") if os.path.exists(f) else TR.find_in_walk(*TR.read_walk(d), cut_of(d))[0]
    out = [np.array([(s[0] * k_, *put(s[1], s[2]), s[3] * k_) for s in t["slices"]], float) for t in L or [] if t.get("slices")]
    return dict(walk=walk, trunks=out, path=np.stack(put(track[:, 1], track[:, 3]), 1), given=os.path.exists(f))


def trunks_part(tw, folders):
    J, end = {}, []
    if "t" not in tw.C.T:
        return {"why": "the clean twin has no trunks"}, ["TRUNKS: the clean twin has none: cannot say."]
    t = tw.C.T["t"]; k = np.isin(t["prov"], (1, 2, 3)) & (t["passes"] >= 2) & (t["h1"] - t["h0"] > 0.5) & ((t["fold"] == TU.LOCK_BOX) == bool(tw.box)); may = tw.C.may("trunk", "trunk_place")[k]; t = {n: v[k] for n, v in t.items()}          # (FOUND asks only that the twin knows a trunk there, by two passes; HOW FAR OFF, one that may judge a place)
    W = loaded("walk_trunks", [(w, d) for w, d in folders], "its trunks")
    if not len(t["r"]) or not W:
        return {"why": "nothing to hold together"}, ["TRUNKS: the twin knows none here by two passes, or no walk's could be read: cannot say."]
    at = lambda f, d, y: f + d / d[..., 1:2] * (y - f[..., 1])[..., None]  # noqa: E731

    def match(tr):
        """Each of the twin's trunks to the nearest of these, 3 ft at the most, one to one. -> (index or -1, off m, half thickness less the twin's m)"""
        n = len(t["r"]); D = np.full((n, len(tr)), 9.0); K = np.full((n, len(tr)), np.nan)
        for j, s in enumerate(tr):
            P = tw.up(s[:, 1], s[:, 2], s[:, 0])
            for i in range(n):
                h = P[:, 1] - t["foot"][i, 1]; k = np.isfinite(h) & (h >= t["h0"][i] - 0.25) & (h <= t["h1"][i] + 0.25)
                if k.sum() < 2:
                    k = np.isfinite(h) & (h < 2)
                if k.any():
                    q = at(np.broadcast_to(t["foot"][i], P[k].shape), np.broadcast_to(t["dir"][i], P[k].shape), P[k, 1]); D[i, j] = np.median(np.hypot(P[k, 0] - q[:, 0], P[k, 2] - q[:, 2])); K[i, j] = np.median(s[k, 3]) - t["r"][i]
        who, off, th = np.full(n, -1), np.full(n, np.nan), np.full(n, np.nan)
        while D.size and D.min() < 3 * FT:
            i, j = np.unravel_index(np.argmin(D), D.shape); who[i], off[i], th[i] = j, D[i, j], K[i, j]; D[i] = 9; D[:, j] = 9
        return who, off, th
    F = tw.to_map(at(t["foot"], t["dir"], t["foot"][:, 1] + 1.0)); allT = tw.all.T["t"]; every = cKDTree(tw.to_map(at(allT["foot"], allT["dir"], allT["foot"][:, 1] + 1.0))[:, :2]); rows, extra, res = [], [], []
    for q, w in enumerate(W):
        who, off, th = match(w["trunks"]); near = cKDTree(w["path"]).query(F[:, :2])[0] / FT; rows.append(np.stack([np.full(len(who), q), who >= 0, off / IN, 2 * th / IN, near], 1))
        for j, s in enumerate(w["trunks"]):
            if j not in who:
                e, n = np.median(s[:, 1]), np.median(s[:, 2]); i, _ = tw.cell(np.full(3, e), np.full(3, n), np.array([0.8, 1.3, 1.8])); v = tw.verdict(i)
                if (i >= 0).any() and every.query([e, n])[0] > 3 * FT:
                    extra.append(1 if (v == PLANT).any() else 2 if (v == BUILT).any() else 0 if (v == EMPTY).any() else 3)
        res.append(f"{w['walk']} {int((who >= 0).sum())} of {len(who)}{' (its own trunks.json)' if w['given'] else ''}")
    A = np.concatenate(rows); ok = A[:, 1] > 0; good = ok & np.tile(may, len(W)); nt = len(t["r"]); zn = np.tile(TU.units("0", 0.0, t["foot"][:, 0], t["foot"][:, 2])[1], len(W)); st = np.array([int(TU.REPLAY_OF.get(w["walk"], w["walk"])) % 1000000 for w in W])[A[:, 0].astype(int)]
    found = ratio(ok, np.ones(len(A)), st, zn); m_ = lambda k, i: middling(A[k, i], st[k], zn[k], d=0)  # noqa: E731
    say(f"TRUNKS, trunks.py's rule on the walks' points, against {nt} trunks the twin knows by two passes, {int(may.sum())} of them sure enough to judge a place: found {told(found)}, a walk and a trunk one vote; walk by walk " + "; ".join(res) + ". By how near the walk came: " + ", ".join(f"{nm} {pct(ok[k].sum(), max(1, k.sum()))} of {int(k.sum())}" for a, b, nm in zip((0, 6.5, 13, 20, 33), (6.5, 13, 20, 33, 1e9), ("under 6.5 ft", "6.5-13 ft", "13-20 ft", "20-33 ft", "farther")) for k in [(A[:, 4] >= a) & (A[:, 4] < b)] if k.any()))
    if good.any():
        q = [f"{nm} {np.median(A[k, 2]):.0f} in" for a, b, nm in zip((0, 13), (13, 1e9), ("from within 13 ft", "from farther")) for k in [good & (A[:, 4] >= a) & (A[:, 4] < b)] if k.any()]
        say(f"  Where found, by those that may judge ({int(good.sum())} finds): {m_(good, 2)} off in the middle ({pcts(A[good, 2], d=0)} in at 50/80/95%; {'; '.join(q)}) and {m_(good, 3)} thicker ({np.percentile(A[good, 3], 10):+.0f} to {np.percentile(A[good, 3], 90):+.0f}).")
    elif ok.any():
        say("  How far off they stand: cannot say, none found is of the twin's that may judge a place.")
    n = np.bincount(extra, minlength=4) if extra else np.zeros(4, int)
    say(f"  FOUND WHERE THE TWIN HAS NO TRUNK within 3 ft: {int(n.sum())}: in air it saw empty {n[0]}, where something else stands {n[1]}, at a wall or a deck {n[2]}, nobody saw {n[3]}.")
    any_ = np.array([ok[(np.arange(len(A)) % len(t["r"])) == i].any() for i in range(len(t["r"]))])
    say(f"  BY ANY WALK: {int(any_.sum())} of {len(any_)}; one walk alone finds {pct(ok.mean())}.")
    J = dict(twin=nt, may_judge=int(may.sum()), found_alone=float(ok.mean()), found_any=float(any_.mean()), off_in=float(np.median(A[good, 2])) if good.any() else None, thicker_in=float(np.median(A[good, 3])) if good.any() else None, extra=n.tolist())
    end.append(f"TRUNKS (trunks.py; landmarks only, no map reads them): one walk finds {told(found)} of the twin's {nt}, any walk {pct(any_.mean())}" + (f"; {m_(good, 2)} off and {m_(good, 3)} thicker in the middle" if good.any() else "") + f"; {n[0]} stand in empty air.")
    return J, end


# ------------------------------------------------------------------ the run

def run(pack, grid, ev, clean, on_map, out, walks=None, made=None, only=None, raw=None, placed=(), lag=(), mend=None, air_rules=False, box="", anyway=False, plant_rules=(PLANT_RULES, POOL_RULES), rules=None, draws=8):
    folders, lidar, edits = read_pack(pack, walks); tw = Twin(grid, ev, clean, on_map, box, anyway); only = set(only or ("solids", "plants", "air", "trunks"))
    if TU.REPLAY_OF.keys() & {w for w, _ in folders}:
        say("  A replay is among the walks: it counts as the walk it replays in how sure a number is, and as a walk of its own in the pool.")
    of = lambda files, stem: {m.group(1): f for f in files or () for m in [re.match(rf"{stem}-(\d+)", os.path.basename(f))] if m}  # noqa: E731
    placed, lags = of(placed, "walk"), of(lag, "lag"); raws = {w: os.path.join(raw, f"raw-{w}") for w, _ in folders if raw and os.path.isdir(os.path.join(raw, f"raw-{w}"))}
    say(f"THE PACK: {len(folders)} walks; the lidar's squares {'yes' if lidar else 'NO (no ground under far points, no roofs)'}, erasures {'yes' if edits else 'none'}; raw folders {len(raws)}, photo placings {len(placed)}, lag files {len(lags)}.")
    J, end = dict(v=1, box=box or "all but the lock box", walks=[w for w, _ in folders]), []; off = {}
    for w, d in folders:
        if w in placed:
            try:
                o = stands_off(tw, d, placed[w])
            except (OSError, ValueError, KeyError) as ex:
                say(f"  walk {w}: its photo placing could not be read ({type(ex).__name__})."); continue
            if o is not None:
                off[w] = float(np.median(o)); J.setdefault("stands_off", []).append(dict(walk=w, in_50=float(np.median(o) / IN), in_95=float(np.percentile(o, 95) / IN)))
    if off:
        x = "WHERE THE MAP HAS EACH WALK, against its own photos (in, the middle and one in twenty): " + "; ".join(f"{q['walk']} {q['in_50']:.1f} / {q['in_95']:.1f}" for q in J["stands_off"]) + ". That much of every error on the PRODUCT ledger below is the placing's, not the depth's or the drawing's."
        say(x); end.append(x)
    if "solids" in only:
        J["solids"], e = solids_part(tw, folders, lidar, made, raws, placed, lags, mend, rules, draws); end += e
    if only & {"plants", "air"}:
        J["plants"], e = plants_part(tw, folders, lidar, edits, raws, plant_rules if "plants" in only else ((), ()), made, placed, off); end += e if "plants" in only else []
    if "air" in only:
        J["air"], e = air_part(tw, folders, lidar, air_rules); end += e
    if "trunks" in only:
        J["trunks"], e = trunks_part(tw, folders); end += e
    _W.clear()
    plain = lambda x: {str(k): plain(v) for k, v in x.items()} if isinstance(x, dict) else [plain(v) for v in x] if isinstance(x, (list, tuple)) else x.item() if isinstance(x, np.generic) else x  # noqa: E731
    json.dump(plain(J), open(out, "w"), indent=1)
    say("--------------------------------------------------------------")
    say(f"IN SHORT ({'THE LOCK BOX, opened' if box else 'fold 3 left out'}; PRODUCT ledger unless said; sure means 19 in 20, stretches and zones drawn together):")
    for l in end:
        say("  " + l)
    return J


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--walks"); ap.add_argument("--made"); ap.add_argument("--only"); ap.add_argument("--raw"); ap.add_argument("--mend")
    ap.add_argument("--rule", nargs="*", default=[]); ap.add_argument("--placed", nargs="*", default=[]); ap.add_argument("--lag", nargs="*", default=[])
    for f in ("--air-rules", "--lockbox", "--anyway", "--selftest"):
        ap.add_argument(f, action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if len(a.paths) != 6:
        ap.error("the pack, the grid, the evidence, clean.npz, twin-map.json and the out file")
    miss = [p for p in a.paths[:5] + [a.paths[3][:-4] + ".json", a.made, a.raw, a.mend] + a.placed + a.lag if p and not os.path.exists(p)]
    if miss:
        ap.error(f"not there: {', '.join(os.path.basename(os.path.normpath(p)) for p in miss)}")
    only = a.only.split(",") if a.only else None
    if only and set(only) - {"solids", "plants", "air", "trunks"}:
        ap.error("--only takes solids, plants, air, trunks")
    pick, solid, known = (PLANT_RULES, POOL_RULES), None, {k for r in (PLANT_RULES, POOL_RULES) for k, *_ in spelled(r)}
    if a.lockbox or a.rule:                                                   # only the rules named
        bad = [k for k in a.rule if k not in known and k not in solid_rules()]
        if bad:
            ap.error(f"no such rule: {', '.join(bad)}")
        pick = tuple([(t, h, n, tuple(v for v in vs if f"{n}={v}" in a.rule)) for t, h, n, vs in r] for r in pick); solid = {k: v for k, v in solid_rules().items() if k in a.rule}
    run(*a.paths, plant_rules=pick, rules=solid, walks=a.walks.split(",") if a.walks else None, made=a.made, only=only, raw=a.raw, placed=a.placed, lag=a.lag, mend=a.mend, air_rules=a.air_rules, box="lock box" if a.lockbox else "", anyway=a.anyway)


# ------------------------------------------------------------------ the selftest: a made-up yard, walks as the phone writes them

SLOPE, ZG = 0.03, 99.6                                          # the yard rises 3% to the east; its height over the sea where e = 0
HOUSES = ((-4.5, 4.5, 6.0, 12.0), (10.0, 15.0, -2.0, 2.0), (-16.0, -11.0, 10.0, 14.0), (-20.5, -16.0, -11.0, -7.0), (15.5, 20.5, 13.5, 17.5))          # e0, e1, n0, n1; walls 3 m tall
TREES = ((-9, -4), (-2, -9), (6, -8), (20, 6), (-17, 2.5), (10.5, 11), (-7, 17.5), (3, 18), (16, -9))          # crowns: balls of 2 m, their middles 4.2 m up; trunks 1 ft thick
SHRUBS = ((-3.0, -3.0), (6.5, 2.5), (-14.5, 7.0))               # 1.6 m square, 1.4 m tall
FALSE_CLEAR = 3                                                 # the tree one walk says it saw the air empty through (the fault)


def ground_of(e, n):
    return SLOPE * np.asarray(e, float)


def house_walls():
    for e0, e1, n0, n1 in HOUSES:
        yield from (((e0 + e1) / 2, n0, 0, -1, (e1 - e0) / 2), ((e0 + e1) / 2, n1, 0, 1, (e1 - e0) / 2), (e0, (n0 + n1) / 2, -1, 0, (n1 - n0) / 2), (e1, (n0 + n1) / 2, 1, 0, (n1 - n0) / 2))


def look(o, D, rng):
    """Rays from o (e, n, up) along D: how far each goes and what stops it (0 sky, 1 ground, 2 wall, 3 crown, shrub or trunk)."""
    with np.errstate(all="ignore"):
        t = (SLOPE * o[0] - o[2]) / (D[:, 2] - SLOPE * D[:, 0]); best = np.where(t > 0, t, np.inf); what = np.where(t > 0, 1, 0)

        def take(t, k, w):
            k = k & (t > 0.05) & (t < best); best[k] = t[k]; what[k] = w
        for e, n, ne, nn, half in house_walls():
            t = ((e - o[0]) * ne + (n - o[1]) * nn) / (D[:, 0] * ne + D[:, 1] * nn); p = o + t[:, None] * D; al = (p[:, 0] - e) * nn - (p[:, 1] - n) * ne; h = p[:, 2] - ground_of(p[:, 0], 0)
            take(t, (np.abs(al) <= half) & (h > 0) & (h < 3.0), 2)
        for e, n in TREES:
            c = np.array([e, n, SLOPE * e + 4.2]) - o; b = D @ c; q = b * b - (c @ c - 4.0); s = np.sqrt(np.maximum(q, 0)); a = np.maximum(b - s, 0) + rng.exponential(1 / 1.2, len(D)); take(a, (q > 0) & (a < b + s), 3)
            x, y = o[0] - e, o[1] - n; A = D[:, 0] ** 2 + D[:, 1] ** 2; B = x * D[:, 0] + y * D[:, 1]; q = B * B - A * (x * x + y * y - 0.0225); t = (-B - np.sqrt(np.maximum(q, 0))) / A; h = (o[2] + t * D[:, 2]) - SLOPE * e; take(t, (q > 0) & (h > 0) & (h < 4.0), 3)
        for e, n in SHRUBS:
            lo, hi = np.array([e - .8, n - .8, SLOPE * e]), np.array([e + .8, n + .8, SLOPE * e + 1.4]); a, b = (lo - o) / D, (hi - o) / D; t0, t1 = np.minimum(a, b).max(1), np.maximum(a, b).min(1); t = np.maximum(t0, 0) + rng.exponential(0.15, len(D)); take(t, (t1 > t0) & (t < t1), 3)
    return best, what


def made_walk(d, seed, faults, pics=120, shift=(0.0, 0.0), raw=None, twin=None, mend=None):
    """A walk's folder as the study pack holds it, on the map. faults: "bulge" (a wall seen from over 15 ft reads 18 in
    too near), "far" (what stands on trees from over 21 ft lands a tenth to a half too far off). shift: the whole
    walk laid that far out on the map. "loose": every distance scattered by 5%, none leaning. raw, twin: also its raw folder, lag-*.npz and walk-*.npz (the photos' own placing). mend: a folder for
    the same grids without the bulge, but for every sixth picture, "left" as it was."""
    rng = np.random.default_rng(seed); os.makedirs(d); nx, ny = 72, 128
    if mend:
        os.makedirs(mend)
    P = [(-8, 2.9), (7, 2.9), (7.2, -5), (17.8, -5), (18, 4.6), (13, 8), (12.8, 15), (13, 20), (22.5, 20), (23, 11), (13, 10.8), (7.3, 5), (7.2, 15), (-7.7, 15.2), (-8, 17), (-18.5, 17), (-19, 7.3), (-8, 7.5), (-13.3, -1), (-13.3, -13.5), (-23, -13.5), (-23, -4.5), (-13, -4.4), (3, -6), (3, 2.7), (-8, 2.9)]
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; tt = np.arange(0, pics, 0.2); s = tt / pics * L[-1]
    cam = np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], 1) + rng.normal(0, 0.15, 2); cam = np.c_[cam, ground_of(cam[:, 0], 0) + 1.45 + 0.1 * np.sin(tt / 9)]
    pj = np.array([[1.9, 0, 0, 0], [0, 1.9 * nx / ny, 0, 0], [0, 0, -1.002, -0.1], [0, 0, -1, 0]]); jj, ii = np.divmod(np.arange(nx * ny), nx); ray = np.stack([(2 * (ii + .5) / nx - 1) / pj[0, 0], (1 - 2 * (jj + .5) / ny) / pj[1, 1], -np.ones(nx * ny)], 1); ray /= np.linalg.norm(ray, axis=1, keepdims=True)
    aims = [np.array([e - q * nn * half, n + q * ne * half, 1.6 + SLOPE * e]) for e, n, ne, nn, half in house_walls() for q in (-.7, 0, .7)] + [np.array([e, n, 3.4 + SLOPE * e]) for e, n in TREES] + [np.array([e, n, .8 + SLOPE * e]) for e, n in SHRUBS]
    keys, recs, labs, glr, off = [], [], [], [], np.array([*shift, 0.0]); th = 0.6; Rs = np.array([[np.cos(th), 0, np.sin(th)], [0, 1, 0], [-np.sin(th), 0, np.cos(th)]]); ts = np.array([4.0, -1.0, 2.5])          # the walk's own frame: turned and slid
    for p in range(pics):
        i = min(len(tt) - 1, 5 * p + 2); o = cam[i]; r = np.array([np.linalg.norm(a[:2] - o[:2]) for a in aims]); w = np.where((r > 1.5) & (r < 13), 1 / (r + 1), 0) * np.where(np.arange(len(r)) < 12 * len(HOUSES), 1, 4); a = aims[rng.choice(len(aims), p=w / w.sum())]
        f = np.array([a[0], a[2], -a[1]]) - np.array([o[0], o[2], -o[1]]); f /= np.linalg.norm(f); right = np.cross(f, [0, 1, 0]); right /= np.linalg.norm(right); R = np.stack([right, np.cross(right, f), -f], 1)          # camera to the map's own axes x = east, y = up, z = south
        D = ray @ R.T; t, what = look(o, np.stack([D[:, 0], -D[:, 2], D[:, 1]], 1), rng); r = t * (1 + 0.006 * rng.normal() + (0.05 if "loose" in faults else 0.012) * rng.normal(size=len(t)))
        r0 = r
        if "bulge" in faults:
            r = np.where((what == 2) & (t > 4.5), r - 0.45, r)
        if "far" in faults:
            r = np.where((what == 3) & (t > 6.5), r * (1.1 + 0.4 * rng.random(len(t))), r)
        ok = np.isfinite(r) & (r < 60); mm = np.where(ok, np.round(r * 1000), 0); rawd = np.where((rng.random(len(r)) < 0.1) | (r > 9), 0, mm); lab = np.array([1, 6, 2, 3])[what]; nm = os.path.join(d, f"key-{p:04d}")
        np.r_[nx, ny, rawd, np.where(rawd > 0, 200, 0)].astype("<u2").tofile(nm + ".rdepth"); np.r_[nx, ny, mm].astype("<u2").tofile(nm + ".sdepth")
        if mend and p % 6 == 5:
            for end in (".rdepth", ".sdepth"):
                shutil.copy(nm + end, mend)
        elif mend:
            for end, x in ((".rdepth", np.r_[nx, ny, np.where((rawd > 0) & (what == 2), np.round(np.where(ok, r0, 0) * 1000), rawd), np.where(rawd > 0, 200, 0)]), (".sdepth", np.r_[nx, ny, np.where(what == 2, np.round(np.where(ok, r0, 0) * 1000), mm)])):
                x.astype("<u2").tofile(os.path.join(mend, os.path.basename(nm) + end))
        if mend:
            np.r_[nx, 0, ny, 0, lab, np.full(nx * ny, 220)].astype(np.uint8).tofile(os.path.join(mend, os.path.basename(nm) + ".sem"))
        np.r_[nx, 0, ny, 0, lab, np.full(nx * ny, 220)].astype(np.uint8).tofile(nm + ".sem"); np.r_[nx, 0, ny, 0, np.array([0, 1, 8, 6])[what]].astype(np.uint8).tofile(nm + ".ade")
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = [o[0] + off[0], o[2], -(o[1] + off[1])]; keys.append(dict(name=f"key-{p:04d}.jpg", t=float(tt[i]), odo=float(s[i]), view=np.linalg.inv(M).T.ravel().tolist(), proj=pj.T.ravel().tolist()))
        N = np.eye(4); N[:3, :3] = Rs @ R; N[:3, 3] = Rs @ np.array([o[0], o[2], -o[1]]) + ts; glr.append(N)
        k = np.flatnonzero(ok & (r < 20) & (what > 0) & (rng.random(len(r)) < 0.08)); q = M[:3, 3] + D[k] * r[k, None]; recs.append(np.c_[np.full(len(k), tt[i]), np.full(len(k), s[i]), q, ground_of(q[:, 0] - off[0], 0)]); labs.append(np.c_[lab[k] + 1, np.full(len(k), 220), np.full(len(k), 200), np.zeros(len(k))])
    recs, labs = np.concatenate(recs).astype("<f4"), np.concatenate(labs).astype(np.uint8); recs.tofile(os.path.join(d, "cloud-0000.bin")); labs.tofile(os.path.join(d, "labels-0000.bin")); np.ones(len(recs), np.uint8).tofile(os.path.join(d, "ground-own.bin"))
    tr = np.zeros((len(tt), 10), "<f4"); tr[:, 0], tr[:, 1], tr[:, 2], tr[:, 3], tr[:, 4], tr[:, 8] = tt, s, cam[:, 0] + off[0], cam[:, 2], -(cam[:, 1] + off[1]), 1; tr.tofile(os.path.join(d, "track-0000.bin"))
    if mend:
        json.dump([dict(k, **({"left": ["rdepth", "sdepth", "sem"]} if p % 6 == 5 else {})) for p, k in enumerate(keys)], open(os.path.join(mend, "keys-0000.json"), "w"))
    if "bulge" in faults:                                                       # two walls ARCore found: one along a house, a foot out, and one along nothing
        flat = lambda e, n, h: [float(v) for a, b, c in zip(e, n, h) for v in (a + off[0], c + SLOPE * a, -(b + off[1]))]  # noqa: E731
        json.dump({"planes": [[1, 2, 0, flat((-4, 4, 4, -4), (5.7,) * 4, (0, 0, 2.2, 2.2))], [2, 2, 0, flat((0, 6, 6, 0), (-1,) * 4, (0, 0, 2, 2))]]}, open(os.path.join(d, "planes.json"), "w"))
    json.dump(keys, open(os.path.join(d, "keys-0000.json"), "w")); json.dump({"ok": True, "T": {"theta": 0, "tx": 0, "ty": 0, "s": 1}, "n": 3, "worstM": 0.1, "by": "the reference", "castScale": 1.0}, open(os.path.join(d, "fit.json"), "w"))
    if raw:
        os.makedirs(raw); X = np.stack([cam[:, 0], cam[:, 2], -cam[:, 1]], 1); S = X @ Rs.T + ts; q = tr.copy(); q[:, 2:5] = S; q.tofile(os.path.join(raw, "track-0000.bin")); q = recs.copy(); q[:, 2:5] = (recs[:, 2:5] - [off[0], 0, -off[1]]) @ Rs.T + ts; q.tofile(os.path.join(raw, "cloud-0000.bin")); labs.tofile(os.path.join(raw, "labels-0000.bin")); Q = twin[:3, :3] @ np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]) @ Rs.T          # the walk's own frame to the twin's
        json.dump([dict(k, view=np.linalg.inv(g).T.ravel().tolist()) for k, g in zip(keys, glr)], open(os.path.join(raw, "keys-0000.json"), "w")); w = os.path.basename(raw)[4:]; g = np.array(glr); C = np.c_[cam[:, :2], cam[:, 2] + ZG] @ twin[:3, :3].T + twin[:3, 3]; m = len(tt)
        np.savez(os.path.join(os.path.dirname(raw), f"walk-{w}-t.npz"), t=tt, C=C, R=np.repeat(Q[None], m, 0), cs=S, broken=np.zeros(m, bool), near_s=np.zeros(m), sd_m=np.zeros(m), sd_deg=np.zeros(m), size=1.0, doubt=np.zeros(m, bool))
        np.savez(os.path.join(os.path.dirname(raw), f"lag-{w}.npz"), name=np.array([k["name"] for k in keys]), kind=np.array(["rdepth"] * pics), ok=np.ones(pics, bool), gl=g, lens=np.tile([pj[0, 0] / 2, pj[1, 1] / 2, .5, .5], (pics, 1)), page=g[:, :3, 3])
    return cam


def inside_of(e, n, h, grow=0.0):
    """What truly stands at a place: 2 a wall or a building's inside, 1 plant, 0 air"""
    out = np.zeros(np.shape(e), int)
    for x, y in TREES:
        out[((e - x) ** 2 + (n - y) ** 2 + (h + SLOPE * (e - x) - 4.2) ** 2 < (2 + grow) ** 2) | ((np.hypot(e - x, n - y) < 0.15 + grow) & (h < 4))] = 1
    for x, y in SHRUBS:
        out[(np.abs(e - x) < .8 + grow) & (np.abs(n - y) < .8 + grow) & (h < 1.4 + grow)] = 1
    for a, b, c, d in HOUSES:
        out[(e > a) & (e < b) & (n > c) & (n < d) & (h < 3)] = 2
    return out


def made_truth(d):
    """The grid, the evidence and the clean twin of that yard, straight from what stands there (their own tools have their own
    tests): the twin's frame turned 37 degrees, its zero elsewhere. -> the twin's back transform"""
    a = np.radians(37); M = np.eye(4); M[:3, :3] = np.array([[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]); M[:3, 3] = [3.3, -7.7, ZG - 1.4]; back = np.linalg.inv(M); turn = lambda v: np.asarray(v, float) @ back[:3, :3].T  # noqa: E731
    json.dump(dict(v=1, ok=True, M=M.ravel().tolist(), sd=dict(shift_m=0.08)), open(f"{d}/twin-map.json", "w")); os.makedirs(f"{d}/grid"); os.makedirs(f"{d}/ev")
    W, H, nz, z0 = 100, 88, 12, ZG - 1; e, n = np.arange(W) * .5 - 24.75, 26.25 - np.arange(H) * .5; g = np.broadcast_to(ZG + ground_of(e, 0), (H, W))
    for f, x in (("east", e), ("north", n), ("ground", g)):
        np.ascontiguousarray(x).astype("<f4").tofile(f"{d}/grid/grid-{f}.f32")
    json.dump(dict(w=W, h=H, nz=nz, z0=z0, dz=1.0), open(f"{d}/grid/grid.json", "w")); json.dump(dict(w=W, h=H, nz=nz, z0=z0, dz=1.0, met=[True, True], placed=True), open(f"{d}/ev/evidence.json", "w"))
    q = np.array([-.1875, -.0625, .0625, .1875]); E, N, U = np.meshgrid((e[:, None] + q).ravel(), (n[:, None] - q).ravel(), z0 + np.arange(nz * 4) / 4 + .125); h = U - ZG - ground_of(E, 0); w = inside_of(E, N, h)
    f = lambda k: k.reshape(H, 4, W, 4, nz, 4).mean((1, 3, 5))  # noqa: E731
    pl, bu, up = f(w == 1), f(w == 2), z0 + np.arange(nz) + .5 - g[..., None]; v = np.where(bu >= .1, BUILT, np.where(pl >= .03, PLANT, EMPTY)); v[(up < .5) | (up > 9)] = NONE
    tr = f(np.logical_or.reduce([(np.hypot(E - x, N - y) < .15) & (h < 4) & (h > 0) for x, y in TREES]))
    # and the same evidence as the first real run had it: nine in ten of the empty cells and four in ten of the plants "could not say", by patches
    os.makedirs(f"{d}/mute"); shutil.copy(f"{d}/ev/evidence.json", f"{d}/mute"); u = ndimage.gaussian_filter(np.random.default_rng(3).normal(size=v.shape), (1.2, 1.2, .8)); u = ((np.argsort(np.argsort(u.ravel())) + .5) / u.size).reshape(v.shape); quiet = ((v == EMPTY) & (u > .1)) | ((v == PLANT) & (u > .6))
    for name, x in (("verdict", v), ("why", np.where((up < .5) | (up > 9), 5, 0)), ("fill", np.ceil(16 * pl)), ("trunk", np.ceil(100 * tr)), ("flip", 0 * tr)):
        x.astype(np.uint8).tofile(f"{d}/ev/ev-{name}.u8"); np.where(quiet, dict(verdict=NONE, why=4).get(name, x), x).astype(np.uint8).tofile(f"{d}/mute/ev-{name}.u8")
    F, c = {k: [] for k in ("centre", "normal", "along", "up", "half_l", "half_h", "nu", "nv")}, []
    for i, (x, y, ne, nn, half) in enumerate(house_walls()):
        b = ZG + float(ground_of(x, 0)); nu, nv = int(2 * half / FT), int(3.0 / FT); al = turn([-nn, ne, 0]); half = nu * FT / 2
        for k, u in (("centre", (np.array([x, y, b + nv * FT / 2, 1]) @ back.T)[:3]), ("normal", turn([ne, nn, 0])), ("along", al), ("up", turn([0, 0, 1])), ("half_l", half), ("half_h", nv * FT / 2), ("nu", nu), ("nv", nv)):
            F[k].append(u)
        c += [(i, u, k) for u in range(nu) for k in range(nv)]
    F, c = {k: np.array(x) for k, x in F.items()}, np.array(c); m = len(F["nu"]); F.update(mark=np.full(m, TC.OK), prov=np.full(m, 3), fold=TC.fold_of(F["centre"][:, 0], F["centre"][:, 2])[1], judges=np.full(m, TC.BIT["wall_place"], np.uint32)); z = np.zeros(len(c))
    x, y = np.meshgrid(np.arange(-24, 24, .25), np.arange(-17, 25, .25)); p = np.stack([x, y, ZG + ground_of(x, 0), np.ones_like(x)], -1).reshape(-1, 4)[inside_of(x, y, 0 * x + .1).ravel() != 2] @ back.T
    q, i = np.unique(np.floor(p[:, [0, 2]] / FT).astype(int), axis=0, return_index=True); k = len(q); G = dict(ix=q[:, 0], iz=q[:, 1], y=p[i, 1], gx=np.zeros(k), gz=np.zeros(k), lo=p[i, 1], hi=p[i, 1], step=np.zeros(k, bool), kind=np.full(k, TC.GROUND), prov=np.full(k, 3), fold=TC.fold_of((q[:, 0] + .5) * FT, (q[:, 1] + .5) * FT)[1], judges=np.full(k, TC.BIT["ground_height"], np.uint32))
    ft = np.array([[x, y, ZG + SLOPE * x, 1] for x, y in TREES]) @ back.T; k = len(ft); fold = TC.fold_of(ft[:, 0], ft[:, 2])[1]
    T = dict(foot=ft[:, :3], dir=np.repeat(turn([[0, 0, 1]]), k, 0), h0=np.full(k, .3), h1=np.full(k, 3.5), r=np.full(k, .15), prov=np.full(k, 3), passes=np.full(k, 4), fold=fold, judges=np.full(k, TC.BIT["trunk_place"] | TC.BIT["trunk_across"], np.uint32))
    b = np.tile(np.arange(TC.BANDS), 12 * k); hb = (5 + 3 * b + 1.5) * FT; r = np.sqrt(np.maximum(4 - (hb - 4.2) ** 2, 0)); K = dict(trunk=np.repeat(np.arange(k), 12 * TC.BANDS), sector=np.tile(np.repeat(np.arange(12), TC.BANDS), k), band=b, rin=np.where(r > .8, r - .5, np.nan), rout=np.where(r > .8, r + .3, np.nan), prov=np.full(12 * TC.BANDS * k, 3))
    K["fold"] = fold[K["trunk"]]; K["judges"] = np.where(r > .8, TC.BIT["crown_in"] | TC.BIT["crown_out"], 0).astype(np.uint32)
    TC.write_clean(f"{d}/clean.npz", dict(f=F, c=dict(face=c[:, 0], cu=c[:, 1], cv=c[:, 2], state=np.full(len(c), TC.FACE, np.uint8), r=z, lo=z, hi=z), g=G, t=T, k=K), dict(v=1))
    # the lidar's squares: the houses with 1 ft of eaves, and its ground
    i0, j0, w, h = -90, -60, 180, 150; x, y = np.meshgrid((np.arange(w) + i0 + .5) * SQ, (np.arange(h) + j0 + .5) * SQ); kd = np.zeros((h, w), np.uint8)
    for a, b, p, q in HOUSES:
        kd[(x > a - .3) & (x < b + .3) & (y > p - .3) & (y < q + .3)] = 1
    enc = lambda a: base64.b64encode(zlib.compress(a.tobytes())).decode()  # noqa: E731
    json.dump(dict(v=1, cellM=SQ, i0=i0, j0=j0, w=w, h=h, kinds=enc(kd), tops=enc(kd * 35), ground=enc(np.round(ground_of(x, 0) * 100).astype("<i2")), groundBaseM=ZG), open(f"{d}/lidar.json", "w"))
    return back


def made_pack(d, truth, faults, walks=("1700000000003", "1700000000002", "1700000000001"), seed=0):
    """The pack: the walks' folders, what each kept of plants and open air, trunks.json. "clear" among the faults: the second
    walk says the air was empty in any season right through one crown."""
    os.makedirs(d); names_ = []; enc = lambda a: base64.b64encode(zlib.compress(a.tobytes())).decode()  # noqa: E731
    for q, w in enumerate(walks):
        f = os.path.join(d, f"m1-{w}"); names_.append(f"m1-{w}"); made_walk(f, seed + 10 * q + 1, faults, mend=os.path.join(d, f"mend-{w}") if faults else None)
        c, i0, j0, W, H = .6096, -38, -26, 76, 68; x, y = np.meshgrid((np.arange(W) + i0 + .5) * c, (np.arange(H) + j0 + .5) * c); low = np.ones((H, W), bool); high = np.ones((H, W), bool)
        for h in np.arange(.2, 2.4, .2):
            low &= inside_of(x, y, 0 * x + h, .5) == 0
        for h in np.arange(2.6, 6, .3):
            high &= inside_of(x, y, 0 * x + h, .5) == 0
        if "clear" in faults and q == 1:
            high |= np.hypot(x - TREES[FALSE_CLEAR][0], y - TREES[FALSE_CLEAR][1]) < 1.5
        grid = dict(cellM=c, i0=i0, j0=j0, w=W, h=H, notSeen=255); band = np.stack([np.where(high, 25, 0), np.where(high, 60, 0)], -1).astype(np.uint8)
        json.dump(dict(v=1, cellM=SQ, boxes=[], seen=dict(grid, capDm=24, clearTo=enc(np.where(low, 24, 0).astype(np.uint8))), clearHigh=dict(grid, unitDm=1, bands=enc(band)), **({"pooled": {}} if q == 0 else {})), open(os.path.join(f, "plants-map.json"), "w"))
        # its trunks: all but the last; the second a foot off; and one where there is nothing
        T = [(x + (.3 if i == 1 else 0), y) for i, (x, y) in enumerate(TREES[:-1])] + [(-4.0, 1.0)]
        if faults or q:                                                          # (one walk's are left to trunks.py itself)
            json.dump(dict(v=3, trunks=[dict(slices=[[h, x, -y, .2] for h in np.arange(.3, 3, .25)]) for x, y in T]), open(os.path.join(f, "trunks.json"), "w"))
    open(os.path.join(d, "m1-dirs.txt"), "w").write(" " + " ".join(names_)); shutil.copy(os.path.join(truth, "lidar.json"), os.path.join(d, "m1-lidar.json"))


def against_surfaces(d, W):
    """The squares drawn here against surfaces.py's own, run on the same walks with no lidar given: every square."""
    out = os.path.join(d, "kept"); os.makedirs(out); f = os.path.join(out, "surfaces-map.json")
    p = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), *W, "--reach", "12", "--smooth", "--ade", "--keep", f], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "sky-label"})
    assert p.returncode == 0 and os.path.exists(f), "surfaces.py on the made-up walks: " + p.stderr[-800:]
    sq = Squares([built_cells(os.path.basename(w), w) for w in W]); a, b = on_frame(json.load(open(f)), sq), sq.solid(own=False)
    assert sum(l is not None for w in sq.lines for l in w) == 2 * len(W) and a.sum() > 100 and (a == b).all(), f"the squares drawn here are not surfaces.py's: {int((a != b).sum())} of {int(a.sum())} differ"
    return int(a.sum())


def small_checks(tw):
    rng = np.random.default_rng(5)
    # a crown's plant slid 2 ft ROUND the trunk is no error; slid 4 ft OUT it is
    x, y = TREES[2]; a, r, h = rng.uniform(0, 2 * np.pi, 4000), 1.2 * np.sqrt(rng.random(4000)), rng.uniform(3.2, 5.2, 4000); w = np.ones(4000); at = lambda a, r: crowns(tw, x + r * np.cos(a), y + r * np.sin(a), h, w)  # noqa: E731
    c = [(q["over"] > 2 * FT).mean() for q in (at(a, r), at(a + 2 * FT / np.maximum(r, .3), r), at(a, r + 4 * FT))]
    if tw.C.T["t"]["fold"][2] != TU.LOCK_BOX:
        assert c[0] < .01 and c[1] < .02 and c[2] > .3, f"a crown's reach: {c}"
        assert not (crowns(tw, x + (r + 4 * FT) * np.cos(a), y + (r + 4 * FT) * np.sin(a), h, w, np.full(4000, PLANT))["over"] > 0).any()          # (another tree beside it, its trunk not known, is no error)
    # a map laid 8 in off is told from walls drawn 5 in too far out
    f = np.repeat(np.arange(8), 150); nm = np.array([[1, 0], [0, 1], [-1, 0], [0, -1]] * 2, float); s = nm[f] @ np.array([.16, .12]) + rng.normal(0, .02, len(f)); q = shift_or_bulge(f, s, f >= 0, np.arange(8), nm), shift_or_bulge(f, 0 * s + .127, f >= 0, np.arange(8), nm)
    assert abs(q[0][0]) < .01 and abs(q[0][1] - .2) < .01 and abs(q[1][0] - .127) < .01 and q[1][1] < .01 and shift_or_bulge(f, s, f >= 0, np.arange(3), nm) is None, q
    # a wall's offset, turn and bow
    v = rng.uniform(-1, 1, 3000); pic = np.repeat(np.arange(60), 50); s = .05 + .08 * v - .06 * (3 * v * v - 1) / 2 + rng.normal(0, .05, 60)[pic] + rng.normal(0, .1, 3000); q = shape_of(v, s, pic)
    assert np.allclose(q, (.05, .08, -.06), atol=.025), q
    # a rule that helps only by luck on the places it was fitted on is not believed on the others
    f = np.repeat([0, 1, 2], 20); b = np.c_[np.ones(60), np.ones(60), np.ones(60)]; bad = b.copy(); bad[f == 0, 0] = .2; bad[f != 0, 0] = 1.6; good = b.copy(); good[:, 0] = .4; costly = b * [0, .9, 1]; cost = lambda x, y, z: x / z  # noqa: E731
    out, _, last = held_out({"as it is": b, "lucky": bad, "costly": costly}, "as it is", cost, f, 0 * f, .05); assert last == "as it is" and out[:, 0].sum() >= 60
    out, _, last = held_out({"as it is": b, "good": good, "costly": costly}, "as it is", cost, f, 0 * f, .05); assert last == "good" and abs(out[:, 0].mean() - .4) < 1e-9
    # the pool's changed copies do what they say, and a shrub under a limb stays two boxes
    B = [[0, 0, 5, 12], [0, 0, 30, 40], [5, 5, 5, 20]]; docs = [dict(v=1, cellM=PL.CELL, boxes=B), dict(v=1, cellM=PL.CELL, boxes=B[:2])]
    assert len(pool(docs)["boxes"]) == 3 and len(pool(docs, alone=False)["boxes"]) == 2 and by_walks(np.array(B), [(np.array(B), np.arange(3)), (np.array(B[:2]), np.array([5, 0]))])[0].tolist() == [2, 2, 1]


def selftest():
    top = tempfile.mkdtemp(prefix="shapes-self-"); few = ([PLANT_RULES[0][:3] + ((26, 20, 13),), PLANT_RULES[1][:3] + ((15,),)], [POOL_RULES[0][:3] + ((0.5,),), POOL_RULES[1], POOL_RULES[2][:3] + ((20,),)])
    few_solid = {k: v for k, v in solid_rules().items() if k in ("HALO_SHARE=0.4", "BUILT_MAX_M=4", "BUILT_MAX_M=4+kept", "STAND_M=0.8")}; SAID.clear()
    try:
        back = made_truth(top); jobs = [(f"{top}/bad", ("bulge", "far", "clear")), (f"{top}/good", ())]
        with ProcessPoolExecutor(2, mp_context=get_context("fork")) as ex:
            list(ex.map(made_pack, [j[0] for j in jobs], [top] * 2, [j[1] for j in jobs], [("1700000000003", "1700000000002", "1700000000001"), ("1700000000003", "1700000000002")]))
            os.makedirs(f"{top}/loose"); list(ex.map(made_walk, [f"{top}/loose/m1-170000000000{q}" for q in (8, 7)], [31, 32], [("loose",)] * 2, [110, 4]))
        say("the made-up yard and its walks are drawn.")
        made_walk(f"{top}/m1-1700000000009", 77, (), pics=60, shift=(0.25, 0.0), raw=f"{top}/raw-1700000000009", twin=back)
        tw = Twin(f"{top}/grid", f"{top}/ev", f"{top}/clean.npz", f"{top}/twin-map.json"); small_checks(tw)
        n = against_surfaces(top, [f"{top}/bad/m1-1700000000003", f"{top}/bad/m1-1700000000002"]); say(f"the squares are surfaces.py's own, all {n}.")
        # the two ledgers told apart: a walk laid 10 in to the east on the map, its depth right
        may = tw.of("wall", "wall_place")["id"]; g, _ = in_depth(tw, "x", f"{top}/m1-1700000000009", f"{top}/raw-1700000000009", f"{top}/walk-1700000000009-t.npz", f"{top}/lag-1700000000009.npz", may); ne = (tw.C.T["f"]["normal"] @ tw.M[:2, :3].T)[:, 0]
        for k, want in (("depth", 0.0), ("product", 0.25)):
            f, _, s, _ = g[k]; o = [np.median(s[f == i]) - want * ne[i] for i in np.unique(f) if (f == i).sum() > 300]; assert len(o) >= 3 and np.max(np.abs(o)) < .05, f"{k}: {np.round(o, 3)}"
        o = stands_off(tw, f"{top}/m1-1700000000009", f"{top}/walk-1700000000009-t.npz"); assert abs(np.median(o) - .25) < .01, np.median(o)
        p = plant_points("1700000000009", f"{top}/m1-1700000000009"); k, i = points_in_depth(tw, p, about(p, boxes_of(p))["of"], f"{top}/raw-1700000000009", f"{top}/walk-1700000000009-t.npz"); q = (tw.v[i[i >= 0]] == EMPTY).mean(); i = tw.cell(p["e"][k], p["n"][k], p["h"][k])[0]; assert len(k) > 1000 and q < .02 < 2 * (tw.v[i[i >= 0]] == EMPTY).mean(), (len(k), q)
        J = {}
        for name in ("bad", "good"):
            say(f"---- the yard {'WITH the faults' if name == 'bad' else 'without any'}"); J[name] = run(f"{top}/{name}", f"{top}/grid", f"{top}/ev", f"{top}/clean.npz", f"{top}/twin-map.json", f"{top}/{name}.json", plant_rules=few, rules=few_solid, draws=4, made=f"{top}/kept" if name == "bad" else None, mend=f"{top}/bad" if name == "bad" else None)
        b, g = J["bad"], J["good"]; sb, sg = b["solids"], g["solids"]
        # solids: the lean found, its cause, its cure; and none found where there is none
        d = {q["bin"]: q for q in sb["cause"]["by_distance"]}; assert d["16.4-26 ft"]["off_in"] > 6 and d["16.4-26 ft"]["lo_in"] > 3 and abs(d["10-13 ft"]["off_in"]) < 1 and all(abs(q["off_in"]) < 1 for q in sg["cause"]["by_distance"]), d
        assert sb["cause"]["lean_lo"] > 0 and sb["cause"]["all"] > sg["cause"]["all"] + .1 and abs(sg["cause"]["lean"]) < .06 and sb["cause"]["lean"] > sg["cause"]["lean"] + .08, (sb["cause"], sg["cause"])
        # a scatter without any lean is not called one, though the cells BUILT_MAX_M lets in stand well out; and a walk of four pictures stops nothing
        say("---- a yard whose distances scatter by 5%, none leaning, and a walk of four pictures"); l = run(f"{top}/loose", f"{top}/grid", f"{top}/ev", f"{top}/clean.npz", f"{top}/twin-map.json", f"{top}/l.json", only=["solids", "plants", "air"], plant_rules=((), ()), rules={}, draws=4, air_rules=True)["solids"]["cause"]
        x = {q["bin"]: q for q in l["by_distance"]}["16.4-26 ft"]; assert abs(l["lean"]) < .05 and l["scatter"] > .1 and abs(x["off_in"]) < 1.5 and x["off_let_in"] > 3, l
        # a twin that hardly ever says "empty" (one in ten) still gives the far plants away, its silence made up for
        say("---- the yard WITH the faults, asked of a twin that is mostly silent"); l = run(f"{top}/bad", f"{top}/grid", f"{top}/mute", f"{top}/clean.npz", f"{top}/twin-map.json", f"{top}/m.json", walks=["1700000000003", "1700000000002"], only=["plants"], plant_rules=((), ()))["plants"]
        x = {r["bin"]: r["right"] for r in l["by_distance"]}; assert abs(l["alone_all"]["right"] - b["plants"]["alone_all"]["right"]) < .13 and l["alone_all"]["words"] > b["plants"]["alone_all"]["right"] + .15 and x["33-49 ft"] < .6 < .85 < x["6.5-13 ft"], (l["alone_all"], b["plants"]["alone_all"], x)
        # ARCore's own walls held against the twin's
        x = sb["planes"]; assert x["n"] == 3 and abs(x["out_in"] - 11.8) < 1 and x["none"] == 3 and "planes" not in sg, x
        m = {q["what"]: q for q in sb["made_of"]}; assert m["over 13 ft"]["out"] > .9 and m["over 13 ft"]["on"] < .4, m
        t = {q["rule"]: q for q in sb["tried"]}; assert t["BUILT_MAX_M=4+kept"]["out_air"] < .5 * t["as it is"]["out_air"] and t["STAND_M=0.8"]["out_air"] > .9 * t["as it is"]["out_air"], t
        assert all(q["final"] == "as it is" or q["held"] > .5 * q["out"] for q in sg["held"]) and sb["mended"]["after"] < .75 * sb["mended"]["before"] and sb["mended"]["pictures"] == [300, 360], (sg["held"], sb["mended"])
        assert abs(sg["placing"][0]["out_in"]) < 1 and sg["placing"][0]["shift_in"] < 1, sg["placing"]
        assert sb["rows"][0]["what"].startswith("THE MAP AS MADE") and sb["rows"][0]["out_air"] > .1, sb["rows"][0]
        # plants: the distance found, the rule chosen and held up; and none where every plant is right
        q, z = b["plants"], g["plants"]; assert q["worth"]["distance_ft"] in (26, 33) and set(q["worth"]["picks"]) <= {"26 ft", "33 ft"} and q["worth"]["hi"] < .6 and q["worth"]["false_gone"] > .6 and z["worth"]["distance_ft"] is None, (q["worth"], z["worth"])
        assert q["drawing"]["alone"] < .5 * q["drawing"]["as_it_is"][0] and z["drawing"]["alone"] > .8 * z["drawing"]["as_it_is"][0], (q["drawing"], z["drawing"])          # how much of it is the squares' own
        t = {r["rule"]: r for r in q["alone"]["tried"]}; assert t["far=20"]["false"] < .4 * t["as it is"]["false"] and q["alone_all"]["right"] < z["alone_all"]["right"] - .1 and all(not r["call"].startswith("GOES") for r in z["by_distance"] if r["right"] is not None), (t, z["by_distance"])
        near_ = {r["bin"]: r["right"] for r in q["by_distance"]}; assert near_["6.5-13 ft"] > .9 and near_["33-49 ft"] < .6, near_
        # open air: the false clearing found where it is, and what stands there
        a, z = (q["air"].get("clearHigh, each walk by itself") for q in (b, g)); x, y = (u["false"] * (u["stands"]["crown"] + u["stands"]["trunk"]) for u in (a, z)); assert x > .002 and x > 8 * y, (a, z)
        t = b["trunks"]; assert t["found_any"] < 1 or TC.fold_of(*tw.C.T["t"]["foot"][-1:, [0, 2]].T)[1][0] == 3; assert t["extra"][0] >= 3 and t["off_in"] < 1 and abs(t["thicker_in"] - 3.9) < 1, t
        assert all(len(l) <= 890 for l in SAID); say(f"{len(SAID)} lines, the longest {max(map(len, SAID))}")
    finally:
        shutil.rmtree(top, ignore_errors=True)
    print("tune_shapes: ok")


if __name__ == "__main__":
    main()
