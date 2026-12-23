"""
THE CLEAN TWIN: THE LOCKED REFERENCE WRITTEN DOWN AS ITS THINGS (core session, 2026-12-23; docs/TWIN-TUNING.md I5).

The twin is a cloud of points. To judge the AR by it one has to say WHAT stands there (a wall's face, a level of
ground, a trunk, a crown), WHERE, HOW SURE that is, WHO SAW IT, and WHAT IT MAY JUDGE. This makes that list, the
element file clean.npz + clean.json, and a reader (class Clean) that REFUSES to let a thing judge what it may not: a
comment in a document would not stop a later script.

THE CLOUD SAYS ONLY WHERE TO LOOK. A fused sheet is thin whether it is right or not, and with passes 2.5 in apart it
stands 2 in behind the true wall in the middle (made-up data, the review of 2026-12-23). So a thing's place comes from
the captures' own depth pictures PASS BY PASS (scan/tools/tune_witness.py): the middle of the passes, each capture
counted alike. Its error is given twice: `e_rand`, which averages down over many cells, and `e_shared`, the place of the
whole thing, which does not. Both are held to how far the two captures really stand apart.

    seeds    the things to look for, out of the page's own file (walls chained box by box, gutters, trunks)
    (then)   tune_witness.py faces | trunks | ground | air, once a capture: what each pass says of them
    make     the elements, from the seeds, both captures' passes and the air grids
    roofs    the lidar's own roof planes moved by twin-map.json (tune_onmap.py), for the eye and for the AR's raw depth
    page     a view for the owner's eye (reference-<made>.bin)

    python -I scan/tools/tune_clean.py seeds <work> --view reference-locked2.bin --erased <erased-reference-*.json>... [--store <store dir>...]
        writes <work>/faces.npz, trunks.npz, cloud.npz
    python -I scan/tools/tune_witness.py faces  locked <store> <model> <work>/faces.npz  <work>/passes-faces-locked.npz     (and second)
    python -I scan/tools/tune_witness.py trunks locked <store> <model> <work>/trunks.npz <work>/passes-trunks-locked.npz    (and second)
        and <work>/passes-ground-<cap>.npz, <work>/air-<cap>.npz of the same tool
    python -I scan/tools/tune_clean.py make  <work> [--tapes tapes.json]                    writes <work>/clean.npz, clean.json
    python -I scan/tools/tune_clean.py roofs <work> --map twin-map.json --lidar sky-points.bin        adds the roofs to it
    python -I scan/tools/tune_clean.py page  <work> --made <new name> --walk <id> --out <dir>         writes reference-<name>.bin
    python -I scan/tools/tune_clean.py --selftest

Everything is in the twin's frame (metres, y up). RULES KEPT: no wall is snapped to an angle or a lean (one building
has a truly slightly angled section: the owner); a bend or a step in a wall is taken only where two passes show it; a
hole in a wall is never called an opening (glass gives the depth of the room, or of a reflection); what the owner
rubbed out, what was made up and what is borrowed from the lidar says so and judges nothing it should not. A gap is
"not seen", never "not there".

The log is public: counts, distances and shares only. Plain counts are of everything; the errors and agreements printed
for walls, ground, trunks and crowns leave out the lock box's tiles (fold 3).
"""
import argparse
import json
import math
import os
import sys
import time
import zlib

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_ref as VR   # noqa: E402
import view_mend as VM   # noqa: E402

FT, IN = 0.3048, 0.0254
SQ = FT                                   # a cell of a face, a square of ground: 1 ft
PROV = ("none", "locked", "second", "both", "carried", "lidar", "made up", "erased")
LOCK = 3                                  # the lock box's fold (docs/TWIN-TUNING.md section 5)
# WHAT AN ELEMENT MAY JUDGE, a bit each. "placing" is not a judgement of the AR: it is what tune_onmap.py may use.
JUDGES = ("wall_place", "wall_shape", "wall_edge", "ground_height", "ground_rule", "deck_height", "level_height", "trunk_place", "trunk_across",
          "crown_in", "crown_out", "eave_place", "eave_height", "roof_raw_depth", "placing")
BIT = {k: 1 << i for i, k in enumerate(JUDGES)}
NEVER, FACE, NOJUDGE, HIDDEN, ERASED = 0, 1, 2, 3, 4          # a wall cell's states
UNSEEN, CORNER, FREE, ROOFLINE, GROUNDED = 0, 1, 2, 3, 4      # an edge's states
OK, PHANTOM, SLATS, DOUBLE, INHOLE = 0, 1, 2, 3, 4            # a face's mark
GROUND, DECK, RAISED = 0, 1, 2                                # a level's kind
ERASE_VOX = 0.06                                              # 2.4 in: what the owner rubbed out, as cubes

T0 = time.time()


def say(s):
    print(f"[{time.time() - T0:5.0f} s] {s}"[:890], flush=True)


# ------------------------------------------------------------------ small tools

def fold_of(x, z):
    """The tile (8 m) a place lies in and its fold: crc32("tt1:ix:iz") mod 4 (docs/TWIN-TUNING.md section 5)."""
    t = np.stack([np.floor(np.asarray(x, float) / 8), np.floor(np.asarray(z, float) / 8)], -1).reshape(-1, 2).astype(np.int64)
    if not len(t):
        return np.zeros((0, 2), np.int32), np.zeros(0, np.uint8)
    u, inv = np.unique(t, axis=0, return_inverse=True)
    f = np.array([zlib.crc32(f"tt1:{a}:{b}".encode()) % 4 for a, b in u], np.uint8)
    return t.astype(np.int32), f[inv.ravel()]


def gmedian(v, g, n):
    """The middle of v in each group 0..n-1 (nan where a group is empty)."""
    out = np.full(n, np.nan)
    if not len(v):
        return out
    o = np.lexsort((v, g))
    v = np.asarray(v, np.float64)[o]
    c = np.bincount(g, minlength=n)
    st = np.r_[0, np.cumsum(c)[:-1]]
    k = c > 0
    out[k] = (v[(st + (c - 1) // 2)[k]] + v[(st + c // 2)[k]]) / 2
    return out


# a spread read from 2, 3, 4... values by their middle distance off their middle reads small; the usual corrections
_SMALL = np.array([1, 1, 1.196, 1.495, 1.363, 1.206, 1.200, 1.140, 1.129, 1.107])


def gspread(v, g, n, one=3 * IN):
    """How far the values of each group scatter (a standard deviation, by the middle distance off the middle); a group
    of one says nothing of itself: `one` (3 in: a guess, set against the captures' own difference below)."""
    m = gmedian(v, g, n)
    c = np.bincount(g, minlength=n)
    s = 1.4826 * gmedian(np.abs(v - m[g]), g, n) if len(v) else np.full(n, np.nan)
    s = s * _SMALL[np.minimum(c, 9)]
    return np.where(c == 1, one, s), c


def steadied(s, n, like=8):
    """A SPREAD READ FROM A FEW PASSES IS ITSELF A GUESS, and what is picked for reading small is picked for luck (made-up
    passes, four a place: of the surest quarter only half lay within twice what they said; 19 in 20 ought to). So each
    thing's own spread s, of n passes, is drawn toward its whole kind's, as if eight passes more had shown that one (then
    nine in ten do). One pass alone: left as it is."""
    s, n = np.asarray(s, float), np.asarray(n)
    k = (n >= 2) & np.isfinite(s)
    if not k.any():
        return s
    kind = (np.minimum(s[k], 3 * np.median(s[k])) ** 2 * (n[k] - 1)).sum() / (n[k] - 1).sum()
    return np.where(k, np.sqrt((n * np.nan_to_num(s) ** 2 + like * kind) / (n + like)), s)


def counted(n1, n2):
    """How many passes a middle of the two captures, counted alike, is worth: six and one are not seven."""
    n1, n2 = np.asarray(n1, float), np.asarray(n2, float)
    return np.where((n1 > 0) & (n2 > 0), 4 / (1 / np.maximum(n1, 1) + 1 / np.maximum(n2, 1)), np.maximum(n1 + n2, 1))


def two_captures(v, g, cap, n):
    """THE PLACE: the middle of the passes of each capture, the two captures counted alike.
    -> (place, locked's own, second's own, passes of locked, passes of second)."""
    a, b = cap == 0, cap == 1
    ma, mb = gmedian(v[a], g[a], n), gmedian(v[b], g[b], n)
    na, nb = np.bincount(g[a], minlength=n), np.bincount(g[b], minlength=n)
    return np.where(np.isnan(ma), mb, np.where(np.isnan(mb), ma, (ma + mb) / 2)), ma, mb, na, nb


def prov_of(na, nb, other):
    """Who saw it: passes of either capture; where no pass did, the layer of the cloud it came from."""
    return np.where((na > 0) & (nb > 0), 3, np.where(na > 0, 1, np.where(nb > 0, 2, other))).astype(np.uint8)


def pct(v, q):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return float(np.percentile(v, q)) if len(v) else float("nan")


def inches(v):
    return " / ".join(f"{pct(v, q) / IN:.1f}" for q in (50, 80, 95)) + " in"


class Near:
    """Points looked up by where they stand: sorted by 1 m tile of the ground."""

    def __init__(self, P):
        self.P = np.asarray(P, np.float32).reshape(-1, 3)
        q = np.floor(self.P[:, [0, 2]]).astype(np.int64)
        self.lo = q.min(0) if len(q) else np.zeros(2, np.int64)
        self.w = int(q[:, 1].max() - self.lo[1] + 1) if len(q) else 1
        key = (q[:, 0] - self.lo[0]) * self.w + q[:, 1] - self.lo[1]
        self.o = np.argsort(key, kind="stable")
        self.k = key[self.o]

    def box(self, lo, hi):
        """The numbers of the points in an upright box (lo, hi: 3 numbers each)."""
        a, b = np.floor(np.asarray(lo)[[0, 2]]).astype(np.int64) - self.lo, np.floor(np.asarray(hi)[[0, 2]]).astype(np.int64) - self.lo
        z0, z1 = max(0, int(a[1])), min(self.w - 1, int(b[1]))
        if z1 < z0 or not len(self.k):
            return np.zeros(0, np.int64)
        xs = np.arange(max(0, int(a[0])), int(b[0]) + 1)
        s, e = np.searchsorted(self.k, xs * self.w + z0), np.searchsorted(self.k, xs * self.w + z1, "right")
        i = np.concatenate([self.o[p:q] for p, q in zip(s, e)]) if len(xs) else np.zeros(0, np.int64)
        P = self.P[i]
        return i[((P >= np.asarray(lo, np.float32)) & (P <= np.asarray(hi, np.float32))).all(1)]


class Air:
    """The air grids of both captures (tune_witness.py): in each 4 in cube the passes that looked THROUGH it, the passes
    that STOPPED in it, and the passes that could not say (255: rubbed out, judged neither way)."""

    def __init__(self, paths):
        self.g, self.said = [], {}
        for p in paths:
            z = np.load(p)
            q, name = json.loads(str(z["said"])) if "said" in z else {}, os.path.basename(p)[4:-4]
            need, wrong, lost = q.get("need", 2), q.get("false_empty_flat_pct"), 2 * (q.get("frames_left_out") or 0) > max(1, q.get("frames_told") or 0)
            self.said[name] = {k: q[k] for k in ("met", "need", "false_empty_flat_pct", "judges_things_over_in") if k in q}
            bad = lost or (wrong is not None and wrong >= 0.5)
            say(f"THE AIR of the {name} capture: " + (f"calls {wrong:.2f}% of known flat things empty (under 0.5% wanted)" if wrong is not None else "NOT CALIBRATED, taken as it is") + ("; over half its frames do not stand where the known things do" if lost else "")
                + (f"; it is proved on things over {q['judges_things_over_in']} in thick only" if q.get("judges_things_over_in") else "") + (": LEFT OUT, nothing is called empty by it." if bad else "; IT FINDS FEWER THAN 9 IN 10 OF THE EMPTY PLACES it was tried on: what it does not call empty says nothing." if q.get("met") is False else "."))
            if bad:
                continue
            t, h, u = z["through"], z["hit"], z["unsaid"]
            # the witness's one rule for empty air: `need` passes through, none stopped, 40% unsaid at most (tune_witness.air_of)
            e = np.zeros(t.shape, bool)
            for x in range(len(t)):                                                    # (a slab at a time: the whole grid in larger numbers would not fit)
                e[x] = (t[x] >= need) & (h[x] == 0) & (3 * u[x].astype(np.int16) <= 2 * (t[x].astype(np.int16) + h[x]))
            self.g.append((z["origin"].astype(np.float64), float(z["cell"]), t, h, e))

    def __len__(self):
        return len(self.g)

    def at(self, P, only=None):
        """-> passes through, passes stopped, and how many captures say "empty", at the places P (both captures added, or one)."""
        P = np.asarray(P, np.float64)
        t = [np.zeros(P.shape[:-1], np.int32) for _ in range(3)]
        for k, (o, c, *A) in enumerate(self.g):
            if only is None or k == only:
                i = np.floor((P - o) / c).astype(np.int64)
                ok = ((i >= 0) & (i < np.array(A[0].shape))).all(-1)
                j = tuple(i[ok].T)
                for a, b in zip(t, A):
                    a[ok] += b[j]
        return t

    def empty(self, P, only=None):
        """Seen to be empty air: one capture says so by its own rule and no pass of either stopped there."""
        _, h, e = self.at(P, only)
        return (e > 0) & (h == 0)


# ------------------------------------------------------------------ the page's file, read

def role_of(name, kind):
    """What a layer of the view is, by its own name (view_mend.py, video_ref.do_align write them)."""
    n = name.lower()
    if kind == "path":
        return "path" if "by the video" in n else None
    if kind != "ref":
        return None
    if "made up" in n:
        return "madeup"
    if "taken out" in n:
        return None
    if "matched points" in n:
        return "matched"
    if "saw through" in n:
        return "soft" if "not on a flat" in n else "through"
    if n.startswith("added by another walk"):
        return "carried" if "carried" in n else "second"
    return "locked" if n.startswith("the video, dense") else None


def clouds_of(path):
    """The view's points by what they are: {role: (n,3) metres}, and its header."""
    hdr, layers, pos, col = VM.read_view(path)
    mid = np.array(hdr.get("middle") or [0, 0, 0], np.float64)
    out, a, odd = {}, 0, 0
    for l in layers:
        r = role_of(l["name"], l["kind"])
        if r:
            out.setdefault(r, []).append((pos[a:a + l["n"]] / 100.0 + mid).astype(np.float32))
        elif l["kind"] == "ref" and l["n"] and "taken out" not in l["name"].lower():
            odd += 1
        a += l["n"]
    out = {k: np.concatenate(v) for k, v in out.items()}
    say("THE VIEW READ: " + ", ".join(f"{k} {len(v):,}" for k, v in out.items()) + f" points{f'; {odd} layers whose name says nothing to this tool left out' if odd else ''}.")
    return out, hdr


def erased_voxels(paths):
    """What the owner rubbed out, as cubes of 2.4 in: (k,3) whole numbers of cubes."""
    V = [np.zeros((0, 3), np.int32)]
    for p in paths:
        E = np.frombuffer(VR.erased_cm(json.load(open(p))), "<i4").reshape(-1, 3)
        V.append(np.unique(np.floor(E / 100.0 / ERASE_VOX).astype(np.int32), axis=0))
    V = np.unique(np.concatenate(V), axis=0)
    say(f"RUBBED OUT BY THE OWNER: {len(paths)} files, {len(V):,} cubes of 2.4 in.")
    return V


# ------------------------------------------------------------------ the seeds: walls

def box_sheets(P, near=0.03, least=25):
    """THE FLAT PIECES OF EACH 1 FT BOX, up to two (a fence's two sides, a corner's two walls): the heaviest level along
    the box's thinnest way, a plane fitted to it and fitted again, then the same on what is left. Brush fills a box
    evenly and has no such level: a sheet must hold 6 in 10 of the points within 3 in of it.
    -> middles (k,3), normals (k,3), points (k,), and for each point its sheet or -1."""
    n = len(P)
    of = np.full(n, -1, np.int64)
    C, N, M = [np.zeros((0, 3))], [np.zeros((0, 3))], [np.zeros(0, np.int64)]
    if not n:
        return C[0], N[0], M[0], of
    q = np.floor(P / SQ).astype(np.int64)
    q -= q.min(0)
    key = (q[:, 0] * (q[:, 1].max() + 1) + q[:, 1]) * (q[:, 2].max() + 1) + q[:, 2]
    o = np.argsort(key, kind="stable")
    st = np.flatnonzero(np.r_[True, np.diff(key[o]) != 0])
    cnt = np.diff(np.r_[st, n])
    big = np.flatnonzero(cnt >= least)
    part = np.cumsum(cnt[big]) // 1_500_000 if len(big) else np.zeros(0, int)
    tot = 0
    for part_ in np.unique(part):
        bx = big[part == part_]
        idx = np.concatenate([o[st[b]:st[b] + cnt[b]] for b in bx])
        Q, m = P[idx].astype(np.float64), len(bx)
        b = np.repeat(np.arange(m), cnt[bx])
        free = np.ones(len(Q), bool)

        def fit(w):
            s = np.maximum(np.bincount(b, w, m), 1.0)
            mean = np.stack([np.bincount(b, w * Q[:, k], m) for k in range(3)], 1) / s[:, None]
            X = Q - mean[b]
            cov = np.zeros((m, 3, 3))
            for i in range(3):
                for j in range(i, 3):
                    cov[:, i, j] = cov[:, j, i] = np.bincount(b, w * X[:, i] * X[:, j], m) / s
            ev, V = np.linalg.eigh(cov)
            return mean, V[:, :, 0], ev, (X * V[:, :, 0][b]).sum(1)
        for _ in (0, 1):
            mean, nr, ev, d = fit(free.astype(float))
            H = np.bincount(b * 64 + np.clip(np.floor((d + 0.32) / 0.01).astype(int), 0, 63), free.astype(float), m * 64).reshape(m, 64)
            H = ndimage.uniform_filter1d(H, 5, axis=1, mode="constant")
            d = d - ((H.argmax(1) + 0.5) * 0.01 - 0.32)[b]
            for wide in (0.05, 0.04, near, near):
                mean, nr, ev, d = fit((free & (np.abs(d) < wide)).astype(float))
            on = free & (np.abs(d) <= near)
            c_on, c_by = np.bincount(b, on, m), np.bincount(b, free & (np.abs(d) <= 0.075), m)
            good = (c_on >= least) & (c_on >= 0.6 * c_by) & (ev[:, 1] >= 0.06 ** 2)
            num = np.full(m, -1)
            num[good] = tot + np.arange(int(good.sum()))
            tot += int(good.sum())
            k = on & good[b]
            of[idx[k]] = num[b[k]]
            C.append(mean[good]); N.append(nr[good]); M.append(c_on[good].astype(np.int64))
            free &= np.abs(d) > 0.05
            free &= good[b]                                                # nothing found: what is left is not asked again
    return np.concatenate(C), np.concatenate(N), np.concatenate(M), of


def plane_fit(u, v, d, w, tilt=True):
    """d ~ a + b u + c v, weighted, what stands off it counting for less (a shutter, a pipe). -> (a, b, c)."""
    ones = np.ones_like(u)
    A = np.stack([ones, u, v] if tilt else [ones, u], 1)
    r = np.ones_like(u)
    x = np.zeros(A.shape[1])
    for _ in range(12):
        k = w * r
        x = np.linalg.solve((A * k[:, None]).T @ A + np.diag([1e-9, 1e-6, 1e-6][:A.shape[1]]) * max(k.sum(), 1e-9), (A * k[:, None]).T @ d)
        e = np.abs(d - A @ x)
        r = 1 / np.maximum(1, e / (0.5 * IN + 1.5 * np.median(e)))
    return (x[0], x[1], x[2]) if tilt else (x[0], x[1], 0.0)


def frame_of(n):
    """A face's own axes from the way it looks: along (level, to the right as one stands before it) and up (in the face)."""
    n = n / np.linalg.norm(n)
    a = np.cross([0.0, 1.0, 0.0], n)
    a = a / np.linalg.norm(a)
    return n, a, np.cross(n, a)


def looks_out(c, n, cams):
    """Which side of a face the cameras stood on: the share of them, near ones counting most, before it. nan: none near."""
    if not len(cams):
        return float("nan")
    s = c[:: max(1, len(c) // 40)]
    v = cams[None] - s[:, None]
    d2 = (v ** 2).sum(-1)
    h = (v @ n)
    w = np.where(d2 < 144, np.abs(h) / np.maximum(d2, 0.25) ** 1.5, 0)
    t = w.sum()
    return float((w * (h > 0)).sum() / t) if t > 0 else float("nan")


def wall_seeds(P, src, cams):
    """WALLS, CHAINED BOX BY BOX. A flat piece is joined to its NEIGHBOUR (looking the same way within 12 deg, stepping
    under 2.4 in), never to one plane for the whole wall, so a wall with a slightly angled end stays one chain. Pieces
    of one plane parted by a shrub or a window (up to 6 ft) are joined after. 15 deg of lean is a gate for what is
    looked at, not a rule about walls: the lean that comes out is free.
    P (n,3) the cloud, src (n,) its layer. -> (faces, cells, each point's face or -1, the flat pieces of any lean)."""
    c, n, m, of = box_sheets(P)
    up = np.flatnonzero(np.abs(n[:, 1]) <= math.sin(math.radians(15)))
    say(f"FLAT PIECES of 1 ft: {len(c):,}, upright {len(up):,}.")
    C, N, W = c[up], n[up].copy(), m[up].astype(float)
    empty = dict(centre=np.zeros((0, 3)), normal=np.zeros((0, 3)), along=np.zeros((0, 3)), up=np.zeros((0, 3)), half_l=np.zeros(0), half_h=np.zeros(0), nu=np.zeros(0, int), nv=np.zeros(0, int), side=np.zeros(0), src=np.zeros(0, int), role=np.zeros(0, int), parent=np.zeros(0, int))
    cells0 = dict(face=np.zeros(0, int), cu=np.zeros(0, int), cv=np.zeros(0, int), d=np.zeros(0), n=np.zeros(0, int))
    of_face = np.full(len(P), -1, np.int32)
    if len(up) < 4:
        return empty, cells0, of_face, (c, n, m)
    pr = cKDTree(C).query_pairs(0.58, output_type="ndarray")
    a, b = pr[:, 0], pr[:, 1]
    v = C[b] - C[a]
    ok = (np.abs((N[a] * N[b]).sum(1)) >= math.cos(math.radians(12))) & (np.abs((v * N[a]).sum(1)) <= 0.06) & (np.abs((v * N[b]).sum(1)) <= 0.06)
    lab = connected_components(coo_matrix((np.ones(int(ok.sum())), (a[ok], b[ok])), shape=(len(C), len(C))), directed=False)[1]
    # a chain that turns more than 25 deg (a round thing, a hedge) is cut where it does
    groups = []
    o = np.argsort(lab, kind="stable")
    for g in np.split(o, np.flatnonzero(np.diff(lab[o])) + 1):
        while len(g) >= 3:
            n0 = N[g[np.argmax(W[g])]]
            near = np.abs(N[g] @ n0) >= math.cos(math.radians(25))
            if near.sum() >= 3:
                groups.append(g[near])
            g = g[~near]

    def plane(g):
        n0 = N[g[np.argmax(W[g])]]
        s = np.sign(N[g] @ n0)
        nn, al, uu = frame_of((N[g] * (s * W[g])[:, None]).sum(0))
        mid = np.average(C[g], axis=0, weights=W[g])
        for _ in range(2):
            X = C[g] - mid
            a_, b_, c_ = plane_fit(X @ al, X @ uu, X @ nn, W[g], tilt=np.ptp(X @ uu) > 0.5)
            if np.ptp(X @ al) < 0.5:
                b_ = 0.0
            mid = mid + a_ * nn
            nn, al, uu = frame_of(nn - b_ * al - c_ * uu)
        X = C[g] - mid
        return dict(g=g, n=nn, a=al, u=uu, mid=mid, box=(np.min(X @ al), np.max(X @ al), np.min(X @ uu), np.max(X @ uu)), w=len(g))
    F = sorted((plane(g) for g in groups), key=lambda f: -f["w"])
    # joined over a gap: the smaller's own pieces lie in the bigger's plane and within 6 ft of what it holds
    for _ in range(3):
        out, joined = [], 0
        for f in F:
            X = C[f["g"]]
            for h in out:
                if abs(f["n"] @ h["n"]) < math.cos(math.radians(8)):
                    continue
                Y = X - h["mid"]
                u, v_, d = Y @ h["a"], Y @ h["u"], Y @ h["n"]
                b_ = h["box"]
                gap = max(0, b_[0] - u.max(), u.min() - b_[1]), max(0, b_[2] - v_.max(), v_.min() - b_[3])
                if np.median(np.abs(d)) <= 0.04 and max(gap) <= 1.83:
                    h.update(plane(np.concatenate([h["g"], f["g"]])))
                    joined += 1
                    break
            else:
                out.append(f)
        F = sorted(out, key=lambda f: -f["w"])
        if not joined:
            break
    # its cells, from the points themselves; too small a thing is no wall
    node_face = np.full(len(c), -1, np.int64)
    for i, f in enumerate(F):
        node_face[up[f["g"]]] = i
    pf = np.where(of >= 0, node_face[np.maximum(of, 0)], -1)
    o = np.argsort(pf, kind="stable")
    o = o[pf[o] >= 0]
    R, K = [], []
    for pts in np.split(o, np.flatnonzero(np.diff(pf[o])) + 1) if len(o) else []:
        f = F[pf[pts[0]]]
        X = P[pts] - f["mid"]
        u, v_, d = X @ f["a"], X @ f["u"], X @ f["n"]
        side = looks_out(C[f["g"]], f["n"], cams)
        flip = side == side and side < 0.5
        if flip:                                                             # it looks the other way
            u, d, side = -u, -d, 1 - side
        nn, al, uu = frame_of(-f["n"] if flip else f["n"])
        cu, cv = np.floor((u - u.min()) / SQ).astype(int), np.floor((v_ - v_.min()) / SQ).astype(int)
        nu, nv = int(cu.max()) + 1, int(cv.max()) + 1
        k, kn = np.unique(cu * nv + cv, return_counts=True)
        held = kn >= 5
        if held.sum() < 8 or len(np.unique(k[held] // nv)) < 3 or len(np.unique(k[held] % nv)) < 2:
            continue
        d0 = gmedian(d, np.searchsorted(k, cu * nv + cv), len(k))
        low = f["mid"] + u.min() * al + v_.min() * uu
        i = len(R)
        of_face[pts] = i
        R.append(dict(centre=low + al * nu * SQ / 2 + uu * nv * SQ / 2, normal=nn, along=al, up=uu, half_l=nu * SQ / 2, half_h=nv * SQ / 2, nu=nu, nv=nv, side=side, src=np.bincount(src[pts], minlength=5).argmax(), role=0, parent=-1))
        K.append((np.full(int(held.sum()), i), k[held] // nv, k[held] % nv, d0[held], kn[held]))
    if not R:
        return empty, cells0, of_face, (c, n, m)
    faces = {k: np.array([r[k] for r in R]) for k in R[0]}
    cells = dict(zip(("face", "cu", "cv", "d", "n"), (np.concatenate(x) for x in zip(*K))))
    # A FENCE'S TWO SIDES: where cameras stood on both sides and its partner stands within 10 in, each looks away from the other
    turned = 0
    for i in np.flatnonzero((faces["side"] < 0.85) | np.isnan(faces["side"])):
        for j in range(len(R)):
            if j == i or faces["normal"][i] @ faces["normal"][j] < 0.985:
                continue
            e = (faces["centre"][j] - faces["centre"][i]) @ faces["normal"][i]
            if 0.03 < e < 0.25 and overlap(faces, cells, i, j) > 0.5:       # the partner stands before it: it is the back of the two
                faces["normal"][i] *= -1
                faces["along"][i] *= -1
                k = cells["face"] == i
                cells["cu"][k] = faces["nu"][i] - 1 - cells["cu"][k]
                cells["d"][k] *= -1
                faces["side"][i] = 1 - faces["side"][i]
                turned += 1
                break
    say(f"WALL SEEDS: {len(R)} upright faces, {len(cells['face']):,} sq ft drawn; {turned} turned to look away from a partner within 10 in (the two sides of one fence).")
    return faces, cells, of_face, (c, n, m)


def place_of(F, i, u, v, d=0.0):
    """A place on a face: u, v metres from its lower left, d before it."""
    low = F["centre"][i] - F["along"][i] * F["half_l"][i] - F["up"][i] * F["half_h"][i]
    u, v, d = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(d, float))
    return low + u[..., None] * F["along"][i] + v[..., None] * F["up"][i] + d[..., None] * F["normal"][i]


def on_face(F, i, P):
    """Places in a face's own numbers: u, v from its lower left and d before it (metres)."""
    X = np.asarray(P, np.float64) - F["centre"][i]
    return X @ F["along"][i] + F["half_l"][i], X @ F["up"][i] + F["half_h"][i], X @ F["normal"][i]


def covered(F, A, a, B, b, inside=False):
    """The share of face a's cells (of the list A) that fall on cells of face b (of the list B), seen square on. inside:
    only a's cells with a on all four sides, where it has any (a chimney's edge shares its feet with the wall behind it)."""
    k, h = np.flatnonzero(A["face"] == a), B["face"] == b
    if not len(k) or not h.any():
        return 0.0
    if inside:
        q = np.zeros((F["nu"][a] + 2, F["nv"][a] + 2), bool)
        q[A["cu"][k] + 1, A["cv"][k] + 1] = True
        q = ndimage.binary_erosion(q)[A["cu"][k] + 1, A["cv"][k] + 1]
        k = k[q] if q.any() else k
    u, v, _ = on_face(F, b, place_of(F, a, (A["cu"][k] + 0.5) * SQ, (A["cv"][k] + 0.5) * SQ))
    have = np.zeros((F["nu"][b] + 2, F["nv"][b] + 2), bool)
    have[B["cu"][h] + 1, B["cv"][h] + 1] = True
    return float(have[np.clip(np.floor(u / SQ).astype(int) + 1, 0, F["nu"][b] + 1), np.clip(np.floor(v / SQ).astype(int) + 1, 0, F["nv"][b] + 1)].mean())


def overlap(F, cells, i, j, inside=False):
    """The share of the smaller face's drawn cells that the other face has too."""
    a, b = (i, j) if (cells["face"] == i).sum() <= (cells["face"] == j).sum() else (j, i)
    return covered(F, cells, a, cells, b, inside)


def eave_seeds(F, cells, near, ground_y):
    """GUTTERS AND EAVES: a level line of points standing out before a wall's upper part, 3 in to 3.6 ft. For each 1 ft
    of the wall's length the points before it are put on 2 in squares of (how far out, how high); a square that half
    the lengths fill is a line, and the outermost such square is the gutter's face. Each is asked of the passes as a
    face 1 ft high of its own. (A gable's sloping edge is not looked for.) -> rows to add to the faces."""
    R = []
    for i in range(len(F["nu"])):
        if F["nu"][i] < 4:
            continue
        top = F["centre"][i][1] + F["half_h"][i]
        gy = ground_y(F["centre"][i][None, [0, 2]])[0]
        if top - (gy if np.isfinite(gy) else top - 2 * F["half_h"][i]) < 1.8:
            continue
        cor = np.concatenate([place_of(F, i, [0, F["nu"][i] * SQ], 0, d) for d in (0.0, 1.1)])
        lo, hi = cor.min(0), cor.max(0)
        lo[1], hi[1] = max(F["centre"][i][1], top - 1.5), top + 1.0
        Q = near.P[near.box(lo, hi)].astype(np.float64)
        if len(Q) < 40:
            continue
        u, _, d = on_face(F, i, Q)
        k = (d > 0.08) & (d < 1.1) & (u > 0) & (u < F["nu"][i] * SQ)
        u, d, y = u[k], d[k], Q[k, 1]
        if len(u) < 40:
            continue
        cu, bd, by = np.floor(u / SQ).astype(int), np.floor(d / 0.05).astype(int), np.floor((y - lo[1]) / 0.05).astype(int)
        nu, nb, ny = F["nu"][i], 23, int(by.max()) + 2
        H = np.zeros((nu, nb, ny), bool)
        H[cu, bd, by] = True
        H = ndimage.maximum_filter(H, size=(1, 2, 2))
        occ = H.sum(0)
        good = occ >= max(4, 0.5 * nu)
        if not good.any():
            continue
        b0 = np.flatnonzero(good.any(1)).max()
        y0 = int(np.argmax(occ[b0]))
        s = (np.abs(d - b0 * 0.05) < 0.08) & (np.abs(y - lo[1] - y0 * 0.05) < 0.12)
        cols = np.unique(cu[s])
        if len(cols) < 4:
            continue
        a_, b_, _ = plane_fit(u[s] - u[s].mean(), u[s], d[s], np.ones(int(s.sum())), tilt=False)
        dd, yy = gmedian(d[s], np.searchsorted(cols, cu[s]), len(cols)), gmedian(y[s], np.searchsorted(cols, cu[s]), len(cols))
        if np.median(np.abs(dd - np.median(dd))) > 0.05 or np.median(np.abs(yy - np.median(yy))) > 0.05:
            continue
        nn, al, uu = frame_of(np.array([F["normal"][i][0], 0, F["normal"][i][2]]))
        half = (cols.max() - cols.min() + 1) * SQ / 2
        mid = place_of(F, i, (cols.min() + cols.max() + 1) * SQ / 2, F["half_h"][i], np.median(dd))
        mid[1] = np.median(yy)
        R.append(dict(centre=mid, normal=nn, along=al, up=uu, half_l=half, half_h=SQ / 2, nu=int(round(2 * half / SQ)), nv=1, side=1.0, src=F["src"][i], role=1, parent=i))
    return R


# ------------------------------------------------------------------ the seeds: ground under the cloud, trunks

def lying_points(P):
    """The cloud's points that lie on a sheet that lies down (video_ref.lying), and are not part of a wall."""
    if len(P) < 100:
        return np.zeros(len(P), bool)
    return VR.lying(P, np.floor(P.min(0) / 0.06).astype(np.int64) - 8)[0]


def trunk_seeds(P, ground_y):
    """UPRIGHTS: clumps of points 1 to 36 in across in slices 10 in high, 1.5 to 13 ft over the ground, that follow one
    another up for 5 slices or more. The lean is free (up to 35 deg looked for). P: the points of no wall and no
    ground. -> dict foot, axis, lo, hi (the stretch up the axis from the foot), r, as tune_witness.trunk_passes asks."""
    none = dict(foot=np.zeros((0, 3)), axis=np.zeros((0, 3)), lo=np.zeros(0), hi=np.zeros(0), r=np.zeros(0))
    if len(P) < 50:
        return none
    P = P.astype(np.float64)
    h = P[:, 1] - ground_y(P[:, [0, 2]])
    s = np.floor((h - 1.5 * FT) / 0.254).astype(int)
    k = np.isfinite(h) & (s >= 0) & (s < 14)
    P, s, h = P[k], s[k], h[k]
    if len(P) < 50:
        return none
    lo = P[:, [0, 2]].min(0) - 0.1
    q = np.floor((P[:, [0, 2]] - lo) / 0.04).astype(int)
    shape = q.max(0) + 2
    open_, done = [], []
    for z in range(14):
        i = np.flatnonzero(s == z)
        B = []
        if len(i):
            img = np.zeros(shape, bool)
            img[q[i, 0], q[i, 1]] = True
            lb, nb = ndimage.label(ndimage.binary_dilation(img), np.ones((3, 3)))       # (an arc broken in two is one thing)
            w = lb[q[i, 0], q[i, 1]] - 1
            c = np.bincount(w, minlength=nb)
            for a, sl in enumerate(ndimage.find_objects(lb)):
                e = [(t.stop - t.start - 2) * 0.04 for t in sl]
                if c[a] >= 6 and max(e) <= 0.92 and max(e) <= 3.5 * min(e) + 0.04:
                    m = i[w == a] if nb < 200 else None
                    B.append((a, max(e) / 2, m))
            if B and nb >= 200:                                              # (many clumps: their points found in one go)
                oo = np.argsort(w, kind="stable")
                st = np.r_[0, np.cumsum(c)]
                B = [(a, r, i[oo[st[a]:st[a + 1]]]) for a, r, _ in B]
        now = [dict(p=P[m][:, [0, 2]].mean(0), y=P[m, 1].mean(), h=h[m].mean(), r=r, n=len(m)) for a, r, m in B]
        used = set()
        if now and open_:
            T = cKDTree(np.array([b["p"] for b in now]))
            for t in sorted(open_, key=lambda t: -len(t["s"])):
                L = t["s"]
                g = L[-1]["p"] + ((L[-1]["p"] - L[-4 if len(L) > 3 else 0]["p"]) / max(1e-9, L[-1]["h"] - L[-4 if len(L) > 3 else 0]["h"]) * (0.254 * (z - t["z"])) if len(L) > 2 else 0)
                d, j = T.query(g, k=min(4, len(now)), distance_upper_bound=0.15 * (z - t["z"]) + 0.03)
                for dd, jj in zip(np.atleast_1d(d), np.atleast_1d(j)):
                    if np.isfinite(dd) and jj not in used and 0.4 < now[jj]["r"] / t["r"] < 2.5:
                        used.add(jj)
                        L.append(now[jj])
                        t["z"], t["r"] = z, float(np.median([x["r"] for x in L]))
                        break
        open_ += [dict(s=[b], z=z, r=b["r"]) for j, b in enumerate(now) if j not in used]
        done += [t for t in open_ if z - t["z"] >= 2]
        open_ = [t for t in open_ if z - t["z"] < 2]
    R = []
    for t in done + open_:
        L = t["s"]
        if len(L) < 5 or L[-1]["h"] - L[0]["h"] < 1.1:
            continue
        # (its bark drawn: a third of the points that half its round would hold at one a 1.2 in; brush in a clump is thinner)
        if np.median([x["n"] for x in L]) < math.pi * max(t["r"], 0.04) * 0.254 / 9e-4 / 3:
            continue
        y, p = np.array([x["y"] for x in L]), np.array([x["p"] for x in L])
        ax, az = np.polyfit(y, p[:, 0], 1), np.polyfit(y, p[:, 1], 1)
        off = np.hypot(p[:, 0] - np.polyval(ax, y), p[:, 1] - np.polyval(az, y))
        if math.hypot(ax[0], az[0]) > math.tan(math.radians(35)) or np.sqrt((off ** 2).mean()) > 0.10:
            continue
        g = ground_y(np.array([[np.polyval(ax, y[0]), np.polyval(az, y[0])]]))[0]
        d = np.array([ax[0], 1.0, az[0]])
        R.append((np.array([np.polyval(ax, g), g, np.polyval(az, g)]), d / np.linalg.norm(d), 1.5 * FT, min(13 * FT, L[-1]["h"] + 0.13), t["r"], len(L)))
    R.sort(key=lambda r: -r[5])
    keep = []
    for r in R:                                                             # the same upright found twice
        if all(np.hypot(*(r[0] + r[1] * 1.5 - k_[0] - k_[1] * 1.5)[[0, 2]]) > 0.25 for k_ in keep):
            keep.append(r)
    if not keep:
        return none
    return dict(zip(("foot", "axis", "lo", "hi", "r"), (np.array([r[k] for r in keep]) for k in range(5))))


def ground_lookup(xz, y, reach=2.0):
    """A height of the ground at places (the middle of the nearest few squares' heights within `reach`)."""
    if not len(xz):
        return lambda q: np.full(len(q), np.nan)
    T = cKDTree(xz)

    def f(q):
        d, i = T.query(np.asarray(q, float), k=min(5, len(xz)), distance_upper_bound=reach, workers=-1)
        d, i = d.reshape(len(q), -1), i.reshape(len(q), -1)
        v = np.where(np.isfinite(d), y[np.minimum(i, len(y) - 1)], np.nan)
        out = np.full(len(q), np.nan)
        k = np.isfinite(v).any(1)
        out[k] = np.nanmedian(v[k], axis=1)
        return out
    return f


# ------------------------------------------------------------------ the walls, from the passes

# WHEN A FACE MAY JUDGE (the review, "twin-limits" 3): two passes, its place known to 1.5 in, the captures 2 in apart at
# most where both saw it, and 30 of the video's matched points on it, an inch off at most in the middle (they owe the
# depth model nothing).
TRUST = dict(passes=2, e=1.5 * IN, gap=2 * IN, matched=30, matched_off=1 * IN)


def line_costs(y, w, least):
    """The misfit of one straight line over every run of columns [i, j) (infinite for a run too short)."""
    x = np.arange(len(y)) * SQ
    ok = np.isfinite(y)
    y0, w = np.where(ok, y, 0), np.where(ok, w, 0)
    S = [np.r_[0, np.cumsum(k)] for k in (w, w * x, w * x * x, w * y0, w * x * y0, w * y0 * y0, ok.astype(float))]
    A, X, XX, Y, XY, YY, N = (s[None, :] - s[:, None] for s in S)
    with np.errstate(all="ignore"):
        D = A * XX - X * X
        c = YY - np.where(D > 1e-9, (XX * Y * Y - 2 * X * Y * XY + A * XY * XY) / np.where(D > 1e-9, D, 1), 0)
    m = len(y) + 1
    i, j = np.mgrid[:m, :m]
    return np.where((j - i >= least) & (N >= least - 0.5), np.maximum(c, 0), np.inf)


def breaks_of(y, sig, least=3, gain=12.0):
    """WHERE A WALL'S LINE BREAKS, one to three straight runs, by dynamic programming: a run is 3 ft or longer (2.5 was
    asked; the cells are 1 ft), and one more run must better the misfit by 12 (chi-square). -> the columns it breaks at."""
    m = np.stack([np.r_[y[0], y[:-1]], y, np.r_[y[1:], y[-1]]])
    med = np.where(np.isfinite(m).any(0), np.nanmedian(np.where(np.isfinite(m).any(0), m, 0), 0), np.nan)
    y = np.where(np.abs(y - med) > 4 * sig, med, y)
    C = line_costs(y, np.full(len(y), 1 / sig ** 2), least)
    n = len(y)
    best, back = [C[0]], [None]
    for _ in range(2):
        T = best[-1][:, None] + C
        back.append(T.argmin(0))
        best.append(T.min(0))
    k = 0
    while k < 2 and np.isfinite(best[k + 1][n]) and (not np.isfinite(best[k][n]) or best[k][n] - best[k + 1][n] >= gain):
        k += 1
    out, j = [], n
    for t in range(k, 0, -1):
        j = int(back[t][j])
        out.append(j)
    return out[::-1]


def break_shown(y, a, k, b):
    """Does ONE pass show the break at column k of [a, b)? Two lines against one, on its own columns. -> (yes, which way)"""
    x = np.arange(len(y))
    best = (0.0, 0.0)
    for kk in (k - 1, k, k + 1):
        L, R = [np.flatnonzero(np.isfinite(y) & (x >= s) & (x < e)) for s, e in ((a, kk), (kk, b))]
        if len(L) < 3 or len(R) < 3:
            continue
        pl, pr = np.polyfit(L, y[L], 1), np.polyfit(R, y[R], 1)
        two = ((y[L] - np.polyval(pl, L)) ** 2).sum() + ((y[R] - np.polyval(pr, R)) ** 2).sum()
        al = np.r_[L, R]
        one = ((y[al] - np.polyval(np.polyfit(al, y[al], 1), al)) ** 2).sum()
        s2 = max((0.3 * IN) ** 2, two / max(1, len(al) - 4))
        e = np.polyval(pr, R[-1]) - np.polyval(pl, R[-1])
        if (one - two) / s2 > best[0]:
            best = ((one - two) / s2, e)
    return best[0] >= 8, np.sign(best[1])


def nanmed3(A):
    """The middle of each cell and its eight neighbours, empty ones left out."""
    B = np.pad(A, 1, constant_values=np.nan)
    S = np.stack([B[1 + i:B.shape[0] - 1 + i, 1 + j:B.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    out = np.full(A.shape, np.nan)
    k = np.isfinite(A)
    out[k] = np.nanmedian(S[:, k], axis=0)
    return out


def bounded(face, nu, nv):
    """Cells with a face cell somewhere to the left, the right, above and below: 3 of the 4 at least."""
    f = face.reshape(nu, nv)
    L = np.maximum.accumulate(f, 0)
    R = np.maximum.accumulate(f[::-1], 0)[::-1]
    D = np.maximum.accumulate(f, 1)
    U = np.maximum.accumulate(f[:, ::-1], 1)[:, ::-1]
    return (L.astype(int) + R + D + U >= 3) & ~f


def rows_of(work, what):
    """Both captures' rows of one kind (tune_witness.py's files passes-<what>-<cap>.npz), one after the other; `cap` is 0
    for the locked walk, 1 for the second capture. -> (rows, the captures there)."""
    got = []
    for c, name in enumerate(("locked", "second")):
        p = os.path.join(work, f"passes-{what}-{name}.npz")
        if os.path.exists(p):
            z = dict(np.load(p))
            z["cap"] = np.full(len(z["pas"]), c)
            if "tile_off" in z:
                z["tile_cap"] = np.full(len(z["tile_off"]), c)
            got.append(z)
    if not got:
        return None, 0
    return {k: np.concatenate([z[k] for z in got]) for k in got[0] if all(k in z for z in got)}, len(got)


def pass_ids(what, cap, t, gap=30.0):
    """THE PASSES OF EACH WHOLE THING: its rows' moments, one capture at a time, parted where nothing of it was looked at
    for 30 s (tune_witness.py numbers them foot by foot). -> a number for each row, one a pass."""
    o = np.lexsort((t, cap, what))
    new = np.r_[True, (np.diff(what[o]) != 0) | (np.diff(cap[o]) != 0) | (np.diff(t[o]) > gap)] if len(o) else np.zeros(0, bool)
    out = np.zeros(len(o), np.int64)
    out[o] = np.cumsum(new) - 1
    return out


def better_tied(thing, pas, weak):
    """The rows to use: the locked walk's weakly tied stretch (1:00 to 3:00, its path 15 to 28 in from the app's) speaks of
    a thing only where fewer than two better passes do."""
    weak = np.asarray(weak, bool)
    u, i = np.unique(thing, return_inverse=True)
    i = i.ravel()
    good = np.unique(np.stack([i[~weak], np.asarray(pas)[~weak]], 1), axis=0)[:, 0].astype(int)
    return ~weak | (np.bincount(good, minlength=len(u))[i] < 2)


def shape_of(off, cell, cap, pid, nc):
    """A WALL'S SHAPE, each pass's own offset told from it: off = shape[cell] + place[pass], turn about. Taken as they
    come, the middles of a wall whose left half one pass saw, 3 in out, bend or turn where that pass ends (made-up yards).
    The middle of the passes' places, each capture counted alike, stays in the shape: it is where the wall stands."""
    up, pi, n = np.unique(pid, return_inverse=True, return_counts=True)
    pc = gmedian(cap, pi, len(up))
    big = n >= min(3, n.max(initial=0))
    at = np.zeros(len(up))
    for _ in range(12):
        at = gmedian(off - gmedian(off - at[pi], cell, nc)[cell], pi, len(up))
        at -= np.mean([np.median(at[big & (pc == c)]) for c in (0, 1) if (big & (pc == c)).any()])
    return gmedian(off - at[pi], cell, nc)


def wall_elements(F, K, R, air, matched, er):
    """The faces as the passes put them. F, K: the seeds and their cells; R: every pass's rows; matched: the video's
    matched points (Near); er: what was rubbed out. -> (faces, cells, a line for the log)."""
    outF, outC, places = [], [], []
    n_seed = len(F["nu"])
    pid_ = pass_ids(R["face"], R["cap"], R["t"])
    o = np.argsort(R["face"], kind="stable")
    st = np.searchsorted(R["face"][o], np.arange(n_seed + 1))
    ko = np.argsort(K["face"], kind="stable")
    ks = np.searchsorted(K["face"][ko], np.arange(n_seed + 1))
    n_broken = n_refused = 0
    for i in np.flatnonzero(F["role"] == 0):
        nu, nv = int(F["nu"][i]), int(F["nv"][i])
        nc, g = nu * nv, np.arange(nu * nv)
        k = ko[ks[i]:ks[i + 1]]
        D0 = np.full((nu, nv), np.nan)
        D0[K["cu"][k], K["cv"][k]] = K["d"][k]
        dr = np.isfinite(D0).ravel()
        D0 = D0[tuple(ndimage.distance_transform_edt(~np.isfinite(D0), return_indices=True)[1])].ravel()
        r = o[st[i]:st[i + 1]]
        r = r[(R["ia"][r] < nu) & (R["iu"][r] < nv)]
        cell, cap, pid, off, weak = R["ia"][r] * nv + R["iu"][r], R["cap"][r], pid_[r], R["off"][r], R["weak"][r]
        U, V = (g // nv + 0.5) * SQ, (g % nv + 0.5) * SQ
        rel = off - D0[cell]
        past = R["beyond"][r] / np.maximum(1 - R["before"][r] - R["unsaid"][r], 0.05)       # of the looks that got there, those that went 2 ft past
        count = lambda m: np.bincount(cell[m], minlength=nc)
        # IS THE SHEET THAT WAS DRAWN REAL? For each foot of it: the passes that end ON it, and those that end BEHIND it. A
        # whole pass may stand 2 in off, so 3.5 in parts the two; sheets closer than that are told apart further down
        with np.errstate(invalid="ignore"):
            on, behind = count(np.abs(rel) <= 0.09), count((rel < -0.09) | (np.isnan(rel) & (past > 0.5)))
            leak = count((np.abs(rel) <= 0.09) & (past >= 0.15)) >= 2           # landed on AND looked through, on two passes: slats, a screen, glass
            hid = count((np.isnan(rel) & (R["before"][r] > 0.5)) | (rel > 0.15)) > 0
            use = np.abs(rel) <= 0.15                                             # within 6 in of the drawn sheet: what places it
            use &= (dr | (count(use) >= count(rel > 0.15)))[cell]                 # (where nothing was drawn and most passes rest on something before it, a chimney, that is not this wall)
        clear = air.empty(place_of(F, i, U, V, D0)) if len(air) else np.zeros(nc, bool)
        gone = ((behind >= 2) & (behind > on)) | (clear & (on < 2))
        known = dr & ((on + behind > 0) | clear)
        mark = OK
        if known.sum() >= 4 and gone[known].mean() > 0.5:
            mark = PHANTOM
        elif (dr & (on >= 1)).sum() >= 8 and leak[dr & (on >= 1)].mean() >= 0.3:
            mark = SLATS
        every = cell
        use[use] = better_tied(np.zeros(int(use.sum()), int), pid[use], weak[use]) if use.any() else use[use]      # the weakly tied stretch speaks only where nothing better does
        cell, cap, pid, off, weak = cell[use], cap[use], pid[use], off[use], weak[use]
        n1, n2 = (np.bincount(cell[cap == c], minlength=nc) for c in (0, 1))
        cm = shape_of(off, cell, cap, pid, nc) if len(off) else np.full(nc, np.nan)
        have = np.isfinite(cm)
        seen = have.sum() >= 6
        if not seen:                                                              # no pass speaks of it: the cloud's own sheet, which judges nothing
            cm = np.where(dr, D0, np.nan)
            have, cell, cap, pid, off, weak = dr, cell[:0], cap[:0], pid[:0], off[:0], weak[:0]
        up, pi = np.unique(pid, return_inverse=True)
        cuts = []
        if have.sum() < 4:
            continue
        # WHAT LIES OVER 2 IN BEHIND THE FACE WITH FACE ON THREE SIDES (a door, a garage, glass and what it mirrors) has no
        # say in where the wall stands or breaks, and is never judged
        one, two, lean = plane_fit(U[have] - U[have].mean(), V[have] - V[have].mean(), cm[have], np.ones(int(have.sum())), tilt=np.ptp(V[have]) > 2 * SQ)
        deep = have & (np.nan_to_num(cm) - one - two * (U - U[have].mean()) - lean * (V - V[have].mean()) < -2 * IN)
        hole = deep & bounded(have & ~deep, nu, nv).ravel()
        have = have & ~hole
        if seen and nu >= 6 and mark == OK:
            y = gmedian(cm[have] - lean * V[have], g[have] // nv, nu)
            Y = np.stack([gmedian((off - lean * V[cell])[q], (cell // nv)[q], nu) for q in ((pi == p) & ~hole[cell] for p in range(len(up)))])
            E = Y - y
            E = E - np.array([np.median(e[np.isfinite(e)]) if np.isfinite(e).any() else 0 for e in E])[:, None]
            s = 1.4826 * np.median(np.abs(E[np.isfinite(E)])) if np.isfinite(E).any() else IN
            sig = math.hypot(s / math.sqrt(max(1.0, np.median(np.isfinite(Y).sum(0)))), 0.4 * IN)      # (0.4 in: trim and the laps of siding, a guess)
            x, fin = np.arange(nu), np.isfinite(y)
            if fin.sum() >= 6:
                res = np.where(fin, y - np.polyval(np.polyfit(x[fin], y[fin], 1), x), np.nan)
                run = [res[max(0, q - 1):q + 2] for q in x]
                if max(abs(z[np.isfinite(z)].mean()) if np.isfinite(z).any() else 0 for z in run) > IN:   # one line leaves over an inch somewhere: bent, or stepped?
                    ask = breaks_of(y, sig)
                    ends = [0] + ask + [nu]
                    for t, b in enumerate(ask):
                        _, way = break_shown(y, ends[t], b, ends[t + 2])
                        say_so = [break_shown(Y[q], ends[t], b, ends[t + 2]) for q in range(len(up))]
                        if sum(bool(a) and w == way for a, w in say_so) >= 2:
                            cuts.append(b)
                        else:
                            n_refused += 1
        n_broken += len(cuts)
        for c0, c1 in zip([0] + cuts, cuts + [nu]):
            m = have & (g // nv >= c0) & (g // nv < c1)
            if m.sum() < 4:
                continue
            um, vm = U[m].mean(), V[m].mean()
            a, b, c = plane_fit(U[m] - um, V[m] - vm, cm[m], n1[m] + n2[m] + 1e-3, tilt=np.ptp(V[m]) > 2 * SQ)
            pl = lambda u, v: a + b * (u - um) + c * (v - vm)
            nn, al, uu = frame_of(F["normal"][i] - b * F["along"][i] - c * F["up"][i])
            hl, hh, G, shape = (c1 - c0) * SQ / 2, nv * SQ / 2, g[(g // nv >= c0) & (g // nv < c1)], (c1 - c0, nv)
            res = np.where(hole[G], np.nan, cm[G] - pl(U[G], V[G]))
            sm = nanmed3(res.reshape(shape))
            # HOW SURE: each pass's own offset over the piece is its PLACE; what is left cell by cell is the SHAPE
            q = (cell // nv >= c0) & (cell // nv < c1) & ~hole[cell]
            e = off[q] - pl(U[cell[q]], V[cell[q]])
            uq, qi = np.unique(pid[q], return_inverse=True)
            qc = gmedian(cap[q], qi, len(uq))
            ap, big = gmedian(e, qi, len(uq)), np.bincount(qi, minlength=len(uq)) >= min(3, max(1, m.sum() // 4))
            A = [float(np.median(ap[big & (qc == t)])) if (big & (qc == t)).any() else float("nan") for t in (0, 1)]
            scat = er_ = float("nan")
            if big.any():
                scat = float(gspread(ap[big], np.zeros(int(big.sum()), int), 1)[0][0])
                left = e - ap[qi]
                left = np.abs(left - gmedian(left, cell[q], nc)[cell[q]])
                per = np.bincount(cell[q], minlength=nc)
                er_ = math.hypot((1.4826 * np.median(left[left > 0]) if (left > 0).any() else IN) / math.sqrt(max(1, np.median(per[per > 0]))), 0.25 * IN)
            npc = (n1 + n2)[G]
            f, sf = np.isfinite(sm).ravel(), sm.ravel()
            flat = f & (np.abs(np.nan_to_num(sf, nan=9)) <= IN)
            state = np.where(f, FACE, np.where(hid[G], HIDDEN, NEVER))
            state[f & ~flat & (npc < 2) & seen] = NOJUDGE                         # relief one pass alone shows
            state[leak[G] & (mark == OK)] = NOJUDGE
            state[hole[G]] = NOJUDGE
            state[bounded(state == FACE, *shape).ravel()] = NOJUDGE                # a gap with face on three sides: never "an opening"
            pad = np.pad(sm, 1, constant_values=np.nan)
            nb = np.stack([pad[1:-1, 1:-1], pad[2:, 1:-1], pad[:-2, 1:-1], pad[1:-1, 2:], pad[1:-1, :-2]])
            lo, hi = np.nan_to_num(nb, nan=np.inf).min(0).ravel(), np.nan_to_num(nb, nan=-np.inf).max(0).ravel()
            on_it = np.zeros(nc, bool)
            on_it[G] = state == FACE
            j = len(outF)
            places.append(ap[big])
            outF.append(dict(centre=place_of(F, i, c0 * SQ, 0, pl(c0 * SQ, 0)) + al * hl + uu * hh, normal=nn, along=al, up=uu, half_l=hl, half_h=hh, nu=c1 - c0, nv=nv, chain=i, mark=mark, src=F["src"][i],
                             p1=int((big & (qc == 0)).sum()), p2=int((big & (qc == 1)).sum()), weak=bool(len(weak[q]) and weak[q].all()), e_rand=er_, scatter=scat, gap=A[1] - A[0], on=float(np.median(on[G][dr[G]])) if dr[G].any() else 0.0, past=float(past[on_it[every]].mean()) if on_it[every].any() else float("nan"),
                             flat=float(flat.sum() / max(1, f.sum())), lean=math.degrees(math.asin(np.clip(nn[1], -1, 1)))))
            outC.append(dict(face=np.full(len(G), j), cu=G // nv - c0, cv=G % nv, state=state, r=res, lo=np.where(f & ~flat, lo, 0.0), hi=np.where(f & ~flat, hi, 0.0), pas=npc))
    if not outF:
        return None, None, "WALLS: none."
    W, C = {k: np.array([f[k] for f in outF]) for k in outF[0]}, {k: np.concatenate([c[k] for c in outC]) for k in outC[0]}
    n = len(W["nu"])
    W["passes"] = W["p1"] + W["p2"]
    W["e_shared"] = np.hypot(steadied(W["scatter"], W["passes"]) / np.sqrt(counted(W["p1"], W["p2"])), 0.43 * IN)
    cs = np.searchsorted(C["face"], np.arange(n + 1))
    # RUBBED OUT: a cell with 5 cubes of 2.4 in (of its 25) within 2.4 in of its surface; a face with over a tenth of its
    # cells so is ERASED whole (the review: no surface, no air, no edge).
    # AND THE VIDEO'S MATCHED POINTS on it: how far they stand off it owes nothing to the depth model.
    W["erased"], W["matched"], W["matched_n"] = np.zeros(n), np.full(n, np.nan), np.zeros(n, int)
    E = Near((er + 0.5) * ERASE_VOX)
    for j in range(n):
        c, sh = slice(cs[j], cs[j + 1]), (int(W["nu"][j]), int(W["nv"][j]))
        cor = np.concatenate([place_of(W, j, [0, 2 * W["half_l"][j]], h, d) for h in (0, 2 * W["half_h"][j]) for d in (-0.2, 0.2)])
        for N, reach in ((E, ERASE_VOX), (matched, 3 * IN)):
            if N is None or not len(N.P):
                continue
            u, v, d = on_face(W, j, N.P[N.box(cor.min(0) - 0.05, cor.max(0) + 0.05)])
            a, b = np.floor(u / SQ).astype(int), np.floor(v / SQ).astype(int)
            k = (a >= 0) & (a < sh[0]) & (b >= 0) & (b < sh[1])
            q, d = a[k] * sh[1] + b[k], d[k]
            d = d - np.nan_to_num(C["r"][c])[q]
            q, d = q[np.abs(d) <= reach], d[np.abs(d) <= reach]
            face = C["state"][c] == FACE
            if N is E:
                bad = np.bincount(q, minlength=sh[0] * sh[1]) >= 5
                W["erased"][j] = (bad & face).sum() / max(1, face.sum())
                C["state"][c] = np.where(bad, ERASED, C["state"][c])
            else:
                d = d[face[q]]
                W["matched_n"][j], W["matched"][j] = len(d), np.median(d) if len(d) else np.nan
    # TWO SHEETS LOOKING THE SAME WAY, one before the other by 2 to 24 in: one that a single pass drew is a phantom; where
    # neither can be told, both are "double" and judge nothing (a real step of siding never overlaps itself)
    kc, kh = ({k: C[k][m] for k in ("face", "cu", "cv")} for m in (np.isfinite(C["r"]), C["state"] == NOJUDGE))
    pairs = 0
    for a in range(n):
        for b in range(a + 1, n):
            v = W["centre"][b] - W["centre"][a]
            if W["normal"][a] @ W["normal"][b] < 0.97 or PHANTOM in (W["mark"][a], W["mark"][b]) or not 0.05 <= abs(v @ W["normal"][a]) <= 0.61:
                continue
            if abs(v @ W["along"][a]) > W["half_l"][a] + W["half_l"][b] or abs(v[1]) > W["half_h"][a] + W["half_h"][b]:
                continue
            back, front = (b, a) if v @ W["normal"][a] < 0 else (a, b)
            if covered(W, kc, back, kh, front) >= 0.6:                            # a door's own face, or what a window mirrors: as its hole, no judge
                W["mark"][back] = INHOLE
                continue
            if overlap(W, kc, a, b, inside=True) < 0.3:
                continue
            pairs += 1
            sa, sb = ((places[q] * np.sign(e) < abs(e) / 2).sum() for q, e in ((a, v @ W["normal"][a]), (b, -v @ W["normal"][b])))        # the passes that lie nearer the one than the other
            if min(sa, sb) <= 1 and max(sa, sb) >= 2:
                W["mark"][a if sa < sb else b] = PHANTOM
            else:
                W["mark"][[a, b]] = np.where(W["mark"][[a, b]] == OK, DOUBLE, W["mark"][[a, b]])
    W["prov"] = prov_of(W["p1"], W["p2"], np.array([0, 1, 2, 4, 1])[np.clip(W["src"], 0, 4)])
    W["prov"][W["erased"] > 0.10] = 7
    num = lambda m: f"{int(m.sum())}"
    return W, C, (f"WALLS: {n} faces of {int((F['role'] == 0).sum())} chains; breaks two passes show {n_broken}, breaks the shape asked for and two passes do not show {n_refused}; phantoms {num(W['mark'] == PHANTOM)}, slats or screens {num(W['mark'] == SLATS)}, "
                  f"faces inside another's hole (doors, glass) {num(W['mark'] == INHOLE)}, double sheets not told apart {num(W['mark'] == DOUBLE)} ({pairs} pairs 2-24 in apart); rubbed out {num(W['prov'] == 7)} (a further {num((W['erased'] > 0) & (W['erased'] <= 0.1))} in part).")


def edge_states(W, C, air, eaves, ground_y):
    """What each edge of a face is: a corner (another face meets it), free (air seen just beyond), its roofline (a gutter
    found over it), the ground, or unseen. A point past an unseen edge is not to be judged."""
    n = len(W["nu"])
    E = np.zeros((n, 4), np.uint8)
    cs = np.searchsorted(C["face"], np.arange(n + 1))
    real = np.flatnonzero((W["mark"] == OK) & (W["prov"] != 7))
    for j in range(n):
        f = (C["state"][cs[j]:cs[j + 1]] == FACE).reshape(int(W["nu"][j]), int(W["nv"][j]))
        if not f.any():
            continue
        cu, cv = np.flatnonzero(f.any(1)), np.flatnonzero(f.any(0))
        ends = [(cu.min(), None, 0), (cu.max() + 1, None, 1), (None, cv.max() + 1, 2), (None, cv.min(), 3)]
        for a, b, w in ends:
            if a is not None:
                rows = np.flatnonzero(f[min(a, f.shape[0] - 1) if w == 0 else a - 1])
                vv = (rows + 0.5) * SQ
                P = place_of(W, j, a * SQ, vv)
                step = W["along"][j] * (-1 if w == 0 else 1)
            else:
                cols = np.flatnonzero(f[:, b - 1 if w == 2 else b])
                P = place_of(W, j, (cols + 0.5) * SQ, b * SQ)
                step = np.array([0.0, 1.0 if w == 2 else -1.0, 0.0])
            Q = P.mean(0)
            if w < 2:
                for k in real:
                    if k == j or abs(W["normal"][k] @ W["normal"][j]) > math.cos(math.radians(30)) and W["chain"][k] != W["chain"][j]:
                        continue
                    u, v, d = on_face(W, k, Q[None])
                    if abs(d[0]) < 0.35 and -0.5 < u[0] < 2 * W["half_l"][k] + 0.5 and -0.6 < v[0] < 2 * W["half_h"][k] + 0.6:
                        E[j, w] = CORNER
                        break
            if w == 2 and any(e["parent"] == W["chain"][j] and abs(e["centre"][1] - Q[1]) < 0.9 for e in eaves):
                E[j, w] = ROOFLINE
            if w == 3:
                gy = ground_y(Q[None, [0, 2]] + 0.3 * W["normal"][j][None, [0, 2]])[0]
                if np.isfinite(gy) and Q[1] - gy < 0.6:
                    E[j, w] = GROUNDED
            if E[j, w] == UNSEEN and len(air):
                beyond = np.concatenate([P + step * t for t in (0.3, 0.45, 0.6)])
                if air.empty(beyond).mean() > 0.6:
                    E[j, w] = FREE
    return E


# ------------------------------------------------------------------ the ground, as levels

def cloud_levels(P, src, least=8):
    """The lying points square by square (1 ft), in levels 4 in or more apart, each with its own slope, how rough it is
    (its 3 in sub-squares off that slope) and how far it reaches from low to high."""
    sq = np.floor(P[:, [0, 2]] / SQ).astype(np.int64)
    o = np.lexsort((P[:, 1], sq[:, 1], sq[:, 0]))
    P, src, sq = P[o].astype(np.float64), src[o], sq[o]
    new = np.r_[True, (np.diff(sq, axis=0) != 0).any(1) | (np.diff(P[:, 1]) > 0.10)]
    g = np.cumsum(new) - 1
    n = int(g[-1]) + 1
    c = np.bincount(g)
    y = gmedian(P[:, 1], g, n)
    first = np.flatnonzero(new)
    sub = np.clip(np.floor((P[:, [0, 2]] / SQ - sq) * 4).astype(int), 0, 3)
    s = g * 16 + sub[:, 0] * 4 + sub[:, 1]
    us, inv, sc = np.unique(s, return_inverse=True, return_counts=True)
    sy = np.bincount(inv.ravel(), P[:, 1]) / sc
    k = sc >= 2
    us, sy = us[k], sy[k]
    sg, sx, sz = us // 16, ((us % 16) // 4 - 1.5) * SQ / 4, ((us % 16) % 4 - 1.5) * SQ / 4
    m = lambda v: np.bincount(sg, v, n)
    N, X, Z, Y = m(np.ones(len(sg))), m(sx), m(sz), m(sy)
    A = np.stack([np.stack([N, X, Z], -1), np.stack([X, m(sx * sx), m(sx * sz)], -1), np.stack([Z, m(sx * sz), m(sz * sz)], -1)], -2)
    ok = (N >= 6) & (np.linalg.det(A) > 1e-7)
    co = np.full((n, 3), np.nan)
    if ok.any():
        co[ok] = np.linalg.solve(A[ok], np.stack([Y, m(sx * sy), m(sz * sy)], -1)[ok][..., None])[..., 0]
    e = sy - (co[sg, 0] + co[sg, 1] * sx + co[sg, 2] * sz)

    def ptp(v):
        a, b = np.full(n, -np.inf), np.full(n, np.inf)
        np.maximum.at(a, sg, v); np.minimum.at(b, sg, v)
        return a, b
    hi, lo = ptp(sy)
    rh, rl = ptp(np.nan_to_num(e))
    keep = c >= least
    out = dict(ix=sq[first, 0], iz=sq[first, 1], y=y, n=c, gx=co[:, 1], gz=co[:, 2], lo=lo, hi=hi, rough=np.where(ok, rh - rl, np.nan),
               src=np.array([1, 2, 3])[np.stack([np.bincount(g, src == t, n) for t in (1, 2, 3)]).argmax(0)])
    return {k_: v[keep] for k_, v in out.items()}


def square_key(ix, iz):
    return (np.asarray(ix, np.int64) + (1 << 20)) * (1 << 21) + np.asarray(iz, np.int64) + (1 << 20)


def in_square(key, want):
    """The rows of a sorted list of square keys that stand in each wanted square, up to 6 of them: (row, is there one)."""
    s = np.searchsorted(key, want)
    for k in range(6):
        j = np.minimum(s + k, len(key) - 1)
        yield j, (s + k < len(key)) & (key[j] == want)


def ground_elements(G, L, air, er, over):
    """THE GROUND AS LEVELS. G: every pass's height of a square (tune_witness.ground_passes); L: the cloud's own levels
    (cloud_levels: the slope and the roughness inside a square, and what lies past the 13 ft the passes are asked within);
    over: points that stand over the ground (for "covered").
    Heights are the LOCKED walk's (thin snow on it): the second capture's (snow melted) are brought onto them by one
    offset a 15 ft tile, which is kept (`snow`). -> (levels, how far the second stands off the locked, m)."""
    n_rows = len(G["y"])
    if "weak" in G and np.any(G["weak"]):
        k = better_tied(square_key(G["ix"], G["iz"]), G["cap"] * 1000 + G["pas"], G["weak"])
        say(f"  of the locked walk's weakly tied stretch {int((np.asarray(G['weak'], bool) & k).sum()):,} rows of ground are used, where fewer than two better passes speak; {int((~k).sum()):,} are not.")
        G = {a: v[k] if not a.startswith("tile_") and len(v) == n_rows else v for a, v in G.items()}
        if "tile_t" in G:
            w = (G["tile_cap"] == 0) & (G["tile_t"] >= 60) & (G["tile_t"] <= 180)
            k = better_tied(square_key(G["tile_ix"], G["tile_iz"]) * 2 + G["tile_cap"], G["tile_pas"], w)
            G = {a: v[k] if a.startswith("tile_") else v for a, v in G.items()}
    o = np.lexsort((G["y"], G["iz"], G["ix"]))
    ix, iz, y, cap = (G[k][o] for k in ("ix", "iz", "y", "cap"))
    ys = (G["ys"] if "ys" in G else G["y"])[o]
    first = np.r_[True, (np.diff(ix) != 0) | (np.diff(iz) != 0) | (np.diff(y) > 0.10)]
    g, gx, gz = np.cumsum(first) - 1, ix[first], iz[first]
    n = len(gx)
    only_weak = np.bincount(g, ~np.asarray(G["weak"], bool)[o], n) == 0 if "weak" in G else np.zeros(n, bool)
    ut, ti = np.unique(np.stack([gx // 15, gz // 15], 1), axis=0, return_inverse=True)
    ti, nt = ti.ravel(), len(ut)
    _, m1, m2, n1, n2 = two_captures(y, g, cap, n)
    both = np.isfinite(m1) & np.isfinite(m2) & (np.abs(m2 - m1) < 0.10)
    whole = float(np.median((m2 - m1)[both])) if both.any() else 0.0
    # (a tile's own offset only where two passes or more of the locked walk say where its ground is: else one bad pass of it
    # would be laid under all the second capture saw there)
    enough = (np.bincount(ti[both], minlength=nt) >= 8) & (np.nan_to_num(gmedian(n1[both], ti[both], nt)) >= 2)
    off = np.where(enough, np.nan_to_num(gmedian((m2 - m1)[both], ti[both], nt), nan=whole), whole)
    y, ys = y - np.where(cap == 1, off[ti[g]], 0), ys - np.where(cap == 1, off[ti[g]], 0)
    h, m1, m2, n1, n2 = two_captures(y, g, cap, n)
    # HOW SURE: a pass's one offset and lean over a 15 ft tile is its PLACE (shared by all the tile's squares); what is
    # left is the SHAPE. A square whose own passes scatter worse than its tile's is given its own.
    N = n1 + n2
    many = N[g] >= 2
    left = ys - gmedian(ys, g, n)[g]
    shape = np.nan_to_num(gspread(left[many], ti[g][many], nt)[0], nan=IN)
    if "tile_off" in G:
        tk = np.unique(np.concatenate([ut, np.stack([G["tile_ix"], G["tile_iz"]], 1)]), axis=0, return_inverse=True)[1].ravel()
        own_t = tk[nt:] * 2 + G["tile_cap"]                                    # (each capture's passes about their own middle, then the two put together)
        place, c = gspread(G["tile_off"], own_t, 2 * (tk.max() + 1))
        w = np.maximum(c - 1, 0).reshape(-1, 2)
        place = np.sqrt((np.nan_to_num(steadied(place, c)).reshape(-1, 2) ** 2 * w).sum(1) / np.maximum(1, w.sum(1)))
        place = np.where(w.sum(1) > 0, place, 3 * IN)[tk[:nt]]
    else:
        place = np.full(nt, IN)
    own = np.where(N >= 2, gspread(y, g, n)[0], 3 * IN)
    place = np.maximum(np.where(N >= 2, place[ti], 3 * IN), np.sqrt(np.maximum(0, own ** 2 - (2 * shape[ti]) ** 2)))
    e_rand, e_shared = np.hypot(shape[ti] / np.sqrt(N), 0.25 * IN), np.hypot(place / np.sqrt(counted(n1, n2)), 0.43 * IN)
    # the slope and the roughness inside each square, from the cloud's level nearest in height; and what only the cloud holds
    Lk = square_key(L["ix"], L["iz"])
    o = np.argsort(Lk, kind="stable")
    L, Lk = {k: v[o] for k, v in L.items()}, Lk[o]
    best, bd, taken = np.full(n, -1), np.full(n, 0.20), np.zeros(len(Lk), bool)
    for j, ok in in_square(Lk, square_key(gx, gz)):
        d = np.where(ok, np.abs(L["y"][j] - h), 9.0)
        taken[j[d < 0.20]] = True
        best, bd = np.where(d < bd, j, best), np.minimum(d, bd)
    pick = lambda k: np.where(best >= 0, L[k][np.maximum(best, 0)], np.nan)
    rest = np.flatnonzero(~taken)
    z = lambda v: np.full(len(rest), v)
    Q = {k: np.concatenate(v) for k, v in dict(
        ix=(gx, L["ix"][rest]), iz=(gz, L["iz"][rest]), y=(h, L["y"][rest]), p1=(n1, z(0)), p2=(n2, z(0)), weak=(only_weak, z(False)), m1=(m1, z(np.nan)), m2=(m2, z(np.nan)),
        e_rand=(e_rand, z(np.nan)), e_shared=(e_shared, z(np.nan)), snow=(off[ti], z(whole)), gx=(pick("gx"), L["gx"][rest]), gz=(pick("gz"), L["gz"][rest]),
        rough=(pick("rough"), L["rough"][rest]), src=(np.nan_to_num(pick("src")).astype(int), L["src"][rest]),
        lo=(h + pick("lo") - pick("y"), L["lo"][rest]), hi=(h + pick("hi") - pick("y"), L["hi"][rest])).items()}
    # A STEP: over 3 in from the square's low to its high, and not by its slope alone (1.5 in off it): never a plane
    Q["step"] = (Q["hi"] - Q["lo"] > 3 * IN) & (Q["rough"] > 1.5 * IN)
    for k in ("gx", "gz"):
        Q[k] = np.where(np.isfinite(Q[k]) & ~Q["step"], np.clip(Q[k], -1.5, 1.5), np.nan)
    key = square_key(Q["ix"], Q["iz"])
    o = np.lexsort((Q["y"], key))
    Q, key = {k: v[o] for k, v in Q.items()}, key[o]
    n, xz = len(key), np.stack([(Q["ix"] + 0.5) * SQ, (Q["iz"] + 0.5) * SQ], 1)
    # PIECES THAT JOIN: neighbours whose heights agree, or agree along their own slopes (a bank is one piece with the lawn;
    # a deck, a tread and a wall's cap are not)
    A, B = [], []
    for dx, dz in ((1, 0), (0, 1), (1, 1), (1, -1)):
        for j, ok in in_square(key, square_key(Q["ix"] + dx, Q["iz"] + dz)):
            dy = Q["y"][j] - Q["y"]
            by = np.nan_to_num(0.5 * ((Q["gx"] + Q["gx"][j]) * dx + (Q["gz"] + Q["gz"][j]) * dz) * SQ, nan=9.0)
            ok = ok & ~Q["step"] & ~Q["step"][j] & ((np.abs(dy) <= 0.08) | (np.abs(dy - by) <= 0.08))
            A.append(np.flatnonzero(ok)); B.append(j[ok])
    A, B = np.concatenate(A), np.concatenate(B)
    join = lambda k: connected_components(coo_matrix((np.ones(int(k.sum())), (A[k], B[k])), shape=(n, n)), directed=False)[1]
    comp = join(np.ones(len(A), bool))
    size = np.bincount(comp)
    nc = len(size)
    # HOLLOW BENEATH: another level a foot or so under it, or air seen under it: a deck, not a bank
    hollow = np.zeros(n, bool)
    for j, ok in in_square(key, key):
        hollow |= ok & (Q["y"][j] < Q["y"] - 0.25)
    for d in (0.35, 0.5) if len(air) else ():
        t, hit, _ = air.at(np.stack([xz[:, 0], Q["y"] - d, xz[:, 1]], 1))
        hollow |= (t >= 1) & (hit == 0)
    # (asked of a piece's inside: at its edge the lawn at the foot of a terrace's wall shares the square, and is not under it)
    sides = np.zeros(n, int)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        hit = np.zeros(n, bool)
        for j, ok in in_square(key, square_key(Q["ix"] + dx, Q["iz"] + dz)):
            hit |= ok & (comp[j] == comp)
        sides += hit
    inner = sides == 4
    inner |= np.bincount(comp, inner, nc)[comp] < 8
    hollow = np.bincount(comp, hollow & inner, nc) / np.maximum(1, np.bincount(comp, inner, nc))
    looked = np.bincount(comp, Q["p1"] + Q["p2"] > 0, nc) / size
    # WHAT IS GROUND: the largest piece, and each piece that meets ground without a step of a foot. A hollow piece is a
    # deck; what stands a foot or more over the ground beside it and is not seen to be hollow (a deck with a skirt, a
    # terrace on its wall, a tread, a car's hood) is only "raised": compared as a height, never as ground.
    kind = np.full(nc, -1)
    kind[(size >= 8) & (hollow >= 0.10)] = DECK
    kind[int(size.argmax())] = GROUND

    def over_ground():
        k = kind[comp] == GROUND
        d, i = cKDTree(xz[k]).query(xz, k=1, distance_upper_bound=1.0, workers=-1)
        f = np.isfinite(d)
        return gmedian((Q["y"] - Q["y"][k][np.minimum(i, int(k.sum()) - 1)])[f], comp[f], nc)
    for _ in range(3):
        dh = over_ground()
        kind[(kind == -1) & (((size >= 30) & (dh < FT)) | ((size >= 100) & np.isnan(dh)))] = GROUND
    kind[(kind == -1) & (size >= 1000) & (looked >= 0.1)] = GROUND             # (a terrace: no deck is 1,000 sq ft)
    dh = over_ground()
    kind[(kind == DECK) & (dh < 0.10) & (hollow < 0.5)] = GROUND
    kind = np.where(kind == -1, np.where(np.nan_to_num(dh) >= FT, RAISED, GROUND), kind)
    # (what no pass within 13 ft looked down on, but for a stray square in ten, and lies aloft or in scraps, a wall's top, a
    # limb, a roof, is no ground and no deck)
    aloft = ((kind != GROUND) & (looked < 0.1)) | ((size < 30) & (looked == 0))
    Q["kind"], Q["comp"] = np.where(aloft, 9, kind)[comp].astype(np.uint8), comp
    # flags: 1 something low stands over it, 2 under a deck, 4 the captures differ there over a patch (a pile), 8 rubbed out
    def standing(P, lo, hi):
        c = np.zeros(n, int)
        for j, ok in in_square(key, square_key(*np.floor(P[:, [0, 2]] / SQ).astype(np.int64).T)):
            d = P[:, 1] - Q["y"][j]
            c += np.bincount(j[ok & (d > lo) & (d < hi)], minlength=n)
        return c
    fl = np.where(standing(over, 0.10, 1.2) >= 5, 1, 0) if len(over) else np.zeros(n, int)
    if len(er):
        fl |= np.where(standing((er + 0.5) * ERASE_VOX, -0.07, 0.07) >= 3, 8, 0)      # 3 of the 25 cubes a square has: a tenth
    for j, ok in in_square(key, key):
        fl |= np.where(ok & (Q["kind"][j] == DECK) & (Q["y"][j] > Q["y"] + 0.2), 2, 0)
    d = Q["m2"] - Q["m1"]
    odd = np.isfinite(d) & (np.abs(d) > 2 * IN)
    pc = join(odd[A] & odd[B] & (np.sign(d[A]) == np.sign(d[B])))
    Q["flags"] = (fl | np.where(odd & (np.bincount(pc)[pc] >= 4), 4, 0)).astype(np.uint8)
    Q["prov"] = prov_of(Q["p1"], Q["p2"], np.array([0, 1, 2, 4])[Q["src"]])
    Q["prov"][(Q["flags"] & 8) > 0] = 7
    return {k: v[Q["kind"] != 9] for k, v in Q.items()}, whole


# ------------------------------------------------------------------ trunks and crowns

def trunk_elements(S, R, made):
    """TRUNKS from the passes' slices (10 in; tune_witness.trunk_passes). A pass sees one side: its middle is right
    across the sight and only as good as the radius along it, so a trunk's place is whole only where passes looked from 60
    deg apart or more. The lean is free; two stems within 2 ft are a clump, whose lean says nothing. made: where the
    made-up pole stands (x, z) or None. -> (trunks, their slices)."""
    n = len(S["r"])
    T = dict(foot=np.array(S["foot"], float), dir=np.array(S["axis"], float), h0=np.array(S["lo"], float), h1=np.array(S["hi"], float), r=np.array(S["r"], float))
    T.update({k: np.full(n, np.nan) for k in ("curve", "gap", "scatter", "spread", "view")}, p1=np.zeros(n, int), p2=np.zeros(n, int))
    rows = []
    pid = pass_ids(R["trunk"], R["cap"], R["t"])
    weak = np.asarray(R["weak"], bool) if "weak" in R else np.zeros(len(pid), bool)
    k = better_tied(R["trunk"], pid, weak)
    R, pid, weak = {a: v[k] for a, v in R.items() if len(v) == len(k)}, pid[k], weak[k]
    T["weak"] = np.bincount(R["trunk"], ~weak, n) == 0
    order = np.argsort(R["trunk"], kind="stable")
    st = np.searchsorted(R["trunk"][order], np.arange(n + 1))
    for t in range(n):
        k = order[st[t]:st[t + 1]]
        up, pi = np.unique(pid[k], return_inverse=True)
        cap, sl = R["cap"][k], R["slice"][k]
        pc = gmedian(cap, pi, len(up))
        T["p1"][t], T["p2"][t] = (pc == 0).sum(), (pc == 1).sum()
        if len(np.unique(sl)) < 3:
            continue
        h, ns = R["y"][k] - T["foot"][t][1], sl.max() + 1
        (x, x1, x2, c1, c2), (z, z1, z2, _, _) = two_captures(R["x"][k], sl, cap, ns), two_captures(R["z"][k], sl, cap, ns)
        f, hh = np.isfinite(x), gmedian(h, sl, ns)
        w = np.ones(int(f.sum()))
        a, b, _ = plane_fit(hh[f], hh[f], x[f], w, tilt=False)
        c, d, _ = plane_fit(hh[f], hh[f], z[f], w, tilt=False)
        T["foot"][t] = [a, T["foot"][t][1], c]
        T["dir"][t] = np.array([b, 1.0, d]) / np.linalg.norm([b, 1.0, d])
        T["r"][t] = np.median(R["r"][k])
        T["curve"][t] = np.percentile(np.hypot(x[f] - a - b * hh[f], z[f] - c - d * hh[f]), 90)
        q = np.isfinite(x1) & np.isfinite(x2)
        if q.sum() >= 3:
            T["gap"][t] = np.hypot(np.median((x2 - x1)[q]), np.median((z2 - z1)[q]))
        az = np.array([np.angle(np.exp(1j * np.radians(R["az"][k][pi == p])).sum()) for p in range(len(up))])
        T["spread"][t], T["view"][t] = np.degrees(np.max(np.arccos(np.clip(np.cos(az[:, None] - az[None]), -1, 1)))), np.degrees(az[0])
        zero = np.zeros(len(up), int)
        T["scatter"][t] = np.hypot(*(gspread(gmedian(v, pi, len(up)), zero, 1, one=2 * IN)[0][0] for v in (R["x"][k] - a - b * h, R["z"][k] - c - d * h))) / math.sqrt(2)
        rr = gmedian(R["r"][k], sl, ns)
        rows += [(t, hh[q], x[q], T["foot"][t][1] + hh[q], z[q], rr[q], c1[q] + c2[q]) for q in np.flatnonzero(f)]
    T["passes"], T["e_rand"] = T["p1"] + T["p2"], np.full(n, 0.5 * IN)
    T["e_shared"] = np.hypot(steadied(T["scatter"], T["passes"]) / np.sqrt(counted(T["p1"], T["p2"])), 0.5 * IN)
    T["e_along"] = np.where(T["spread"] >= 60, T["e_shared"], np.fmax(T["r"], T["e_shared"]))
    T["lean"] = np.degrees(np.arccos(np.clip(T["dir"][:, 1], -1, 1)))
    at = T["foot"] + T["dir"] * 1.5
    d = np.hypot(at[:, None, 0] - at[None, :, 0], at[:, None, 2] - at[None, :, 2]) + 99 * np.eye(n)
    for a, b in np.argwhere(np.triu(d < 0.15)):                                          # one trunk looked for twice: the lesser of the two is dropped
        k = a if T["passes"][a] < T["passes"][b] or (T["passes"][a] == T["passes"][b] and T["h1"][a] < T["h1"][b]) else b
        d[k], d[:, k], T["passes"][k], T["p1"][k], T["p2"][k] = 99, 99, 0, 0, 0
    T["clump"] = d.min(1) < 2 * FT if n else np.zeros(0, bool)
    T["pole"] = np.hypot(T["foot"][:, 0] - made[0], T["foot"][:, 2] - made[1]) < 0.35 if made is not None else np.zeros(n, bool)
    T["h1"] = np.where(T["pole"], np.minimum(T["h1"], 5 * FT), T["h1"])                # (its top is made up: 1.5 to 5 ft only)
    T["prov"] = prov_of(T["p1"], T["p2"], np.zeros(n, int))
    if "rub" in R and len(R["rub"]):                                                    # rubbed out: over a tenth of its slices are, by what any pass saw of them
        u, i = np.unique(R["trunk"] * 1000 + R["slice"], return_inverse=True)
        gone = np.bincount(i, R["rub"] > 0.10) > 0
        T["prov"][np.bincount(u // 1000, gone, n) > 0.10 * np.maximum(1, np.bincount(u // 1000, minlength=n))] = 7
    names = ("trunk", "h", "x", "y", "z", "r", "passes")
    return T, {k: np.array([w[i] for w in rows]) for i, k in enumerate(names)}


BLK, RINGS, BANDS = 0.3, 30, 20            # the crowns' blocks (3 cubes of the air grid), 1 ft rings out to 30 ft, 3 ft bands from 5 ft up


def crown_blocks(air, sheets, only=None):
    """The air grids in 1 ft blocks: which are AIR (half their cubes seen empty, none stopped) and which hold a PIECE (a
    cube that two passes stopped in), the blocks of flat things (walls, roofs, floors) left out of the pieces."""
    o, c, A, *_ = air.g[0] if only is None else air.g[only]
    lo = np.floor(np.min([g[0] for g in air.g], 0) / BLK).astype(int)
    hi = np.ceil(np.max([g[0] + np.array(g[2].shape) * g[1] for g in air.g], 0) / BLK).astype(int) + 1
    dims = hi - lo
    n_air, n_all, hit2, hit1 = (np.zeros(dims, np.uint8) for _ in range(4))
    k = int(round(BLK / c))
    off = (np.arange(k) + 0.5) * c
    t_said = time.time()
    for x0 in range(0, dims[0], 16):                                          # (a slab at a time: the whole grid of places would not fit in memory)
        X = np.arange(x0, min(dims[0], x0 + 16))
        if time.time() - t_said > 60:
            t_said = time.time()
            say(f"    the air in blocks: {100 * x0 / dims[0]:.0f}% done.")
        cen = np.stack(np.meshgrid((X[:, None] + 0.0).ravel(), np.arange(dims[1]), np.arange(dims[2]), indexing="ij"), -1) * BLK + lo * BLK
        for a in off:
            for b in off:
                for d in off:
                    _, h, e = air.at(cen + np.array([a, b, d]), only)
                    n_air[X] += ((e > 0) & (h == 0)).astype(np.uint8)
                    n_all[X] += 1
                    hit2[X] |= h >= 2
                    hit1[X] |= h >= 1
    if len(sheets):
        i = np.floor(sheets / BLK).astype(int) - lo
        i = i[((i >= 0) & (i < dims)).all(1)]
        flat = np.zeros(dims, bool)
        flat[tuple(i.T)] = True
        hit2 &= ~ndimage.binary_dilation(flat)
    return lo, (2 * n_air >= n_all) & (hit1 == 0), hit2.astype(bool)


def crown_reach(T, B, use=None):
    """EACH CROWN AS AN INTERVAL about its own trunk, by 30 deg of the compass and 3 ft of height: `rin`, the outermost
    piece that joins on by gaps of 6 ft at most (surely crown inside it), and `rout`, the nearest place beyond it, and
    beyond what the parts beside, over and under it hold, past which four in five blocks are seen empty for 3 ft (surely
    outside past it: empty air between two limbs is inside a crown, not out of it). Between them: cannot say.
    Crowns that touch share an outline: a place nearer another trunk ends the reading. -> (trunks, 12, BANDS) arrays."""
    lo, AIRB, HIT = B
    n = len(T["h0"])
    rin = np.zeros((n, 12, BANDS), int)
    clear, stop = np.zeros((n, 12, BANDS, RINGS - 2), bool), np.zeros((n, 12, BANDS), int)
    tops = T["foot"] + T["dir"] * (T["h1"] / np.maximum(T["dir"][:, 1], 0.5))[:, None]
    tree = cKDTree(tops[:, [0, 2]])
    m = int(math.ceil(RINGS * FT / BLK)) + 1
    gx, gz = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1), indexing="ij")
    for t in range(n):
        if use is not None and not use[t]:
            continue
        c = np.floor(tops[t] / BLK).astype(int) - lo
        ix, iz = c[0] + gx, c[2] + gz
        ok = (ix >= 0) & (iz >= 0) & (ix < HIT.shape[0]) & (iz < HIT.shape[2])
        ix, iz = ix[ok], iz[ok]
        px, pz = (ix + lo[0] + 0.5) * BLK, (iz + lo[2] + 0.5) * BLK
        y0 = T["foot"][t][1]
        d2 = tree.query(np.stack([px, pz], 1), k=1)[1] == t if n > 1 else np.ones(len(px), bool)
        for b in range(BANDS):
            ys = y0 + 5 * FT + (b + np.array([0.0, 1.0])) * 3 * FT
            j0, j1 = int(np.floor(ys[0] / BLK)) - lo[1], int(np.floor(ys[1] / BLK)) - lo[1]
            if j1 <= 0 or j0 >= HIT.shape[1]:
                continue
            ax = tops[t] if ys[0] > tops[t][1] else T["foot"][t] + T["dir"][t] * ((ys.mean() - y0) / T["dir"][t][1])
            r = np.hypot(px - ax[0], pz - ax[2])
            ring = np.floor(r / FT).astype(int)
            sec = (np.floor(np.degrees(np.arctan2(pz - ax[2], px - ax[0])) / 30).astype(int)) % 12
            k = ring < RINGS
            cell = (sec * RINGS + ring)[k]
            H, E = HIT[ix[k], max(0, j0):j1, iz[k]], AIRB[ix[k], max(0, j0):j1, iz[k]]
            mine = d2[k]
            tot = np.bincount(cell, minlength=12 * RINGS).reshape(12, RINGS) * max(1, H.shape[1])
            hit = np.bincount(cell, H.sum(1) * mine, 12 * RINGS).reshape(12, RINGS) > 0
            emp = np.bincount(cell, E.sum(1), 12 * RINGS).reshape(12, RINGS)
            oth = np.bincount(cell, ~mine, 12 * RINGS).reshape(12, RINGS) * 2 > np.maximum(1, tot / max(1, H.shape[1]))
            for s in range(12):
                q = np.flatnonzero(hit[s])
                q = q[: 1 + np.flatnonzero(np.r_[np.diff(q) > 6, True])[0]] if len(q) and q[0] <= 6 else q[:0]
                end = np.flatnonzero(oth[s])
                rin[t, s, b], stop[t, s, b] = q[-1] + 1 if len(q) else 0, end[0] if len(end) else RINGS
            E3, T3 = (np.stack([v[:, i:RINGS - 2 + i] for i in range(3)]).sum(0) for v in (emp, tot))
            clear[t, :, b] = (T3 > 0) & (E3 >= 0.8 * T3)
    shared = (stop <= rin + 3) & (stop < RINGS)
    past = ndimage.maximum_filter(rin, size=(1, 3, 1), mode="wrap")
    past = ndimage.maximum_filter(past, size=(1, 1, 3), mode="nearest")
    r = np.arange(RINGS - 2)
    w = clear & (r >= past[..., None]) & (r + 1 <= stop[..., None])
    rout = np.where(w.any(-1), w.argmax(-1) * FT, np.nan)
    return np.where(rin > 0, rin * FT, np.nan), rout, shared


# ------------------------------------------------------------------ the file, and its reader

WHAT = dict(wall=("f", ("wall_place", "wall_shape", "wall_edge", "placing")), ground=("g", ("ground_height", "ground_rule", "deck_height", "level_height", "placing")),
            trunk=("t", ("trunk_place", "trunk_across", "placing")), crown=("k", ("crown_in", "crown_out")), eave=("e", ("eave_place", "eave_height", "placing")), roof=("r", ("roof_raw_depth",)))


def bits(**k):
    """A bit a judgement: {name: which rows may} -> one number a row."""
    return sum(np.where(v, BIT[n], 0).astype(np.uint32) for n, v in k.items()).astype(np.uint32)


def write_clean(path, parts, meta):
    """parts: {letter: {name: array}} -> clean.npz (letter_name) and clean.json beside it."""
    np.savez_compressed(path, **{f"{a}_{k}": v for a, T in parts.items() for k, v in T.items()})
    json.dump(meta, open(path[:-4] + ".json", "w"), indent=1)


class Refused(Exception):
    """The clean twin was asked to judge something it may not."""


class Clean:
    """THE CLEAN TWIN, READ. It answers only what its elements may judge and raises Refused otherwise. The lock box (fold
    3) is left out unless opened by name: Clean(path, box="lock box"). Lengths are metres in the twin's frame.

    .T[letter][name]    everything as it lies in the file (f walls, c their cells, g ground, t trunks, s slices, k crowns,
                        e eaves, r roofs, q roof cells, p roof pieces seen, z places that judge nothing): for drawing only
    .of(kind, what)     the elements that may judge `what`: their columns and `id`
    .need(kind, ids, what)   raises unless every one of them may"""

    def __init__(self, path, box=""):
        if box not in ("", "lock box"):
            raise Refused('the lock box opens by its name: box="lock box"')
        z = np.load(path)
        self.T = {}
        for k in z.files:
            a, n = k.split("_", 1)
            self.T.setdefault(a, {})[n] = z[k]
        self.meta = json.load(open(path[:-4] + ".json"))
        self.closed = box == ""
        self._cells = np.searchsorted(self.T["c"]["face"], np.arange(len(self.T["f"]["nu"]) + 1)) if "f" in self.T else None
        self._sq = None

    def may(self, kind, what):
        """Which rows of a kind may judge `what` (the lock box's left out while it is closed)."""
        if kind not in WHAT:
            raise Refused(f"no such kind: {kind} (there are {', '.join(WHAT)})")
        a, can = WHAT[kind]
        if what not in can:
            raise Refused(f"a {kind} of the clean twin may not judge '{what}' (it may be asked for {', '.join(can)})"
                          + ("; a roof's slopes, ridges and tops are the lidar's own" if kind == "roof" else ""))
        T = self.T.get(a)
        if T is None:
            raise Refused(f"the file holds no {kind}")
        k = (T["judges"] & BIT[what]) > 0
        return k & (T["fold"] != LOCK) if self.closed and what != "placing" else k          # (placing the twin on the map judges no AR)

    def of(self, kind, what):
        k = self.may(kind, what)
        return dict({n: v[k] for n, v in self.T[WHAT[kind][0]].items()}, id=np.flatnonzero(k))

    def need(self, kind, ids, what):
        k = self.may(kind, what)[np.asarray(ids)]
        if not np.all(k):
            raise Refused(f"{int((~k).sum())} of the {kind}s asked may not judge '{what}'{' (or lie in the lock box)' if self.closed else ''}")

    def silent(self, P):
        """Places where the twin may judge NOTHING whatever stands there: round the made-up top of the pole, and what the
        owner rubbed out."""
        P = np.asarray(P, float).reshape(-1, 3)
        out = np.zeros(len(P), bool)
        z = self.T.get("z", {})
        for x, zz, r, y0 in z.get("pole", np.zeros((0, 4))):
            out |= (np.hypot(P[:, 0] - x, P[:, 2] - zz) < r) & (P[:, 1] > y0)
        if len(z.get("erased", ())):
            out |= cKDTree((z["erased"] + 0.5) * ERASE_VOX).query(P, distance_upper_bound=ERASE_VOX, workers=-1)[0] < np.inf
        return out

    def wall_hits(self, o, d, what="wall_place"):
        """SIGHT LINES AGAINST THE WALLS: o, d (n,3) from the camera along the sight. -> dict: face (-1 none), t (along d),
        cell, state, ok (it met a cell of a face, seen, that may judge `what`). The first face's rectangle met counts,
        whatever its cell says: a line through a part nobody saw is not to be judged by what lies behind it. Things that
        are no wall (a shrub before it) are not in here: ask the air (tune_witness.air_at) of the 5 ft before."""
        may, F, C = self.may("wall", what), self.T["f"], self.T["c"]
        o, d = np.broadcast_arrays(np.asarray(o, float), np.asarray(d, float))
        n = len(d)
        best, face, cell = np.full(n, np.inf), np.full(n, -1), np.zeros(n, int)
        for f in np.flatnonzero(F["mark"] != PHANTOM):
            dn = d @ F["normal"][f]
            with np.errstate(all="ignore"):
                t = ((F["centre"][f] - o) @ F["normal"][f]) / dn
            k = np.flatnonzero((dn < 0) & (t > 0.05) & (t < best))
            u, v, _ = on_face(F, f, o[k] + t[k, None] * d[k])
            a, b = np.floor(u / SQ).astype(int), np.floor(v / SQ).astype(int)
            q = (a >= 0) & (a < F["nu"][f]) & (b >= 0) & (b < F["nv"][f])
            k = k[q]
            best[k], face[k], cell[k] = t[k], f, self._cells[f] + a[q] * F["nv"][f] + b[q]
        hit = face >= 0
        state = np.where(hit, C["state"][cell], NEVER)
        return dict(face=face, t=np.where(hit, best, np.nan), cell=cell, state=state, ok=hit & (state == FACE) & may[np.maximum(face, 0)])

    def wall_error(self, face, cell, P, what="wall_place"):
        """How far each place P stands off its own face (metres, + is out, toward the cameras; `face`, `cell` from
        wall_hits). Nothing within the wall's own relief there is an error. Raises if a face may not judge."""
        self.need("wall", face, what)
        F, C = self.T["f"], self.T["c"]
        s = ((np.asarray(P, float) - F["centre"][face]) * F["normal"][face]).sum(1)
        return s - np.clip(s, C["lo"][cell], C["hi"][cell])

    def ground_at(self, P, what="ground_height"):
        """Places held against the NEAREST LEVEL of their own square foot. -> dict: id (-1 none), err (metres, + the
        place is higher; 0 anywhere inside a step cell's reach, an inch over and under), e_rand, e_shared, kind, ok."""
        may, G = self.may("ground", what), self.T["g"]
        if self._sq is None:
            self._sq = square_key(G["ix"], G["iz"])
        P = np.asarray(P, float).reshape(-1, 3)
        q = np.floor(P[:, [0, 2]] / SQ).astype(np.int64)
        f = P[:, [0, 2]] - (q + 0.5) * SQ
        best, idx = np.full(len(P), np.inf), np.full(len(P), -1)
        for j, ok in in_square(self._sq, square_key(q[:, 0], q[:, 1])):
            y = P[:, 1] - np.nan_to_num(G["gx"][j]) * f[:, 0] - np.nan_to_num(G["gz"][j]) * f[:, 1]
            e = np.where(G["step"][j], y - np.clip(y, G["lo"][j] - IN, G["hi"][j] + IN), y - G["y"][j])
            w = ok & (np.abs(e) < np.abs(best))
            best, idx = np.where(w, e, best), np.where(w, j, idx)
        i = np.maximum(idx, 0)
        hit = idx >= 0
        return dict(id=idx, err=np.where(hit, best, np.nan), e_rand=np.where(hit, G["e_rand"][i], np.nan), e_shared=np.where(hit, G["e_shared"][i], np.nan), kind=np.where(hit, G["kind"][i], 255), ok=hit & may[i])

    def crown_at(self, P):
        """Places held against the crown whose trunk stands nearest: say 1 surely inside, 2 surely outside (`over`: how far
        past the outside, metres), 0 cannot say."""
        a, b = self.may("crown", "crown_in"), self.may("crown", "crown_out")
        K, T = self.T["k"], self.T["t"]
        P = np.asarray(P, float).reshape(-1, 3)
        ax = lambda t, y: T["foot"][t][:, [0, 2]] + T["dir"][t][:, [0, 2]] / T["dir"][t][:, 1:2] * np.clip(y - T["foot"][t][:, 1], 0, T["h1"][t])[:, None]
        t = cKDTree(ax(np.arange(len(T["r"])), T["foot"][:, 1] + T["h1"])).query(P[:, [0, 2]])[1]
        v = P[:, [0, 2]] - ax(t, P[:, 1])
        band = np.floor((P[:, 1] - T["foot"][t][:, 1] - 5 * FT) / (3 * FT)).astype(int)
        sec = np.floor(np.degrees(np.arctan2(v[:, 1], v[:, 0])) / 30).astype(int) % 12
        ok = (band >= 0) & (band < BANDS)
        i = (t * 12 + sec) * BANDS + np.clip(band, 0, BANDS - 1)
        r = np.hypot(*v.T)
        rin, rout = np.where(a, K["rin"], -1.0)[i], np.where(b, K["rout"], np.inf)[i]
        rin, rout = np.nan_to_num(rin, nan=-1), np.nan_to_num(rout, nan=np.inf)
        say_ = np.where(ok & (r <= rin), 1, np.where(ok & (r >= rout), 2, 0))
        return dict(say=say_, over=np.where(say_ == 2, r - rout, 0.0), trunk=t)

    def roof_hits(self, o, d, what="roof_raw_depth"):
        """Sight lines against the roofs built of the lidar's slopes. ONLY for the AR's RAW depth on roofs (it owes the
        lidar nothing): -> dict roof (-1 none), t, ok (not in the outer 1 ft, and that roof fits the gutters seen)."""
        may, R, Q = self.may("roof", what), self.T["r"], self.T["q"]
        o, d = np.broadcast_arrays(np.asarray(o, float), np.asarray(d, float))
        best, roof, edge = np.full(len(d), np.inf), np.full(len(d), -1), np.zeros(len(d), bool)
        for f in range(len(R["rms"])):
            m = Q["roof"] == f
            key = square_key(Q["ix"][m], Q["iz"][m])
            s = np.argsort(key)
            with np.errstate(all="ignore"):
                t = ((R["point"][f] - o) @ R["normal"][f]) / (d @ R["normal"][f])
            t = np.where(np.isfinite(t) & (t > 0.05), t, np.inf)
            p = o + np.where(np.isfinite(t), t, 0)[:, None] * d
            w = square_key(np.floor(p[:, 0] / SQ), np.floor(p[:, 2] / SQ))
            j = np.minimum(np.searchsorted(key[s], w), max(0, len(key) - 1))
            k = (t < best) & (key[s][j] == w) if len(key) else np.zeros(len(d), bool)
            best, roof, edge = np.where(k, t, best), np.where(k, f, roof), np.where(k, Q["edge"][m][s][j], edge) if len(key) else edge
        hit = roof >= 0
        return dict(roof=roof, t=np.where(hit, best, np.nan), ok=hit & ~edge & may[np.maximum(roof, 0)])


# ------------------------------------------------------------------ the commands

def do_seeds(work, view, erased, stores):
    """The things to look for, out of the page's own file -> faces.npz and trunks.npz (as tune_witness.py asks for them)
    and cloud.npz (what `make` needs of the cloud)."""
    os.makedirs(work, exist_ok=True)
    P_, _ = clouds_of(view)
    er = erased_voxels(erased)
    names = [k for k in ("locked", "second", "carried") if k in P_]                # (what another walk saw through is no seed)
    P, src = np.concatenate([P_[k] for k in names]), np.concatenate([np.full(len(P_[k]), {"locked": 1, "second": 2, "carried": 3}[k], np.uint8) for k in names])
    path = P_.get("path", np.zeros((0, 3), np.float32))
    cams = [path[:: max(1, len(path) // 1500)]]
    for d in stores:
        c = np.load(os.path.join(d, "c2w.npy"))[:, :3, 3]
        cams.append(c[:: max(1, len(c) // 1500)])
    cams = np.concatenate(cams).astype(np.float64)
    lie = lying_points(P)
    say(f"LYING on a sheet (ground, floors, low roofs): {int(lie.sum()):,} of {len(P):,}.")
    F, K, of, (sc, sn, _) = wall_seeds(P, src, cams)
    lie &= of < 0
    # a first ground for heights over it: the lowest lying level of each 2 ft
    G = P[lie].astype(np.float64)
    q = np.floor(G[:, [0, 2]] / (2 * FT)).astype(int)
    u, inv, c = np.unique(q, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    o = np.lexsort((G[:, 1], inv))
    y = G[o, 1][np.r_[0, np.cumsum(c)[:-1]] + np.minimum(c // 10, 40)]
    ground_y = ground_lookup((u[c >= 8] + 0.5) * 2 * FT, y[c >= 8])
    E = eave_seeds(F, K, Near(P[(of < 0) & ~lie]), ground_y)
    for k in F:
        F[k] = np.concatenate([F[k], np.array([e[k] for e in E])]) if E else F[k]
    F["half"] = np.stack([F["half_l"], F["half_h"]], 1)
    np.savez_compressed(os.path.join(work, "faces.npz"), **F, **{f"k_{k}": v for k, v in K.items()})
    T = trunk_seeds(P[(of < 0) & ~lie], ground_y)
    M = P_.get("madeup", np.zeros((0, 3)))
    pole = np.zeros((0, 4))
    if len(M):                                                                     # the pole's made-up top: nothing within 24 in of its line from 5 ft up
        x, z = np.median(M[:, 0]), np.median(M[:, 2])
        gy = ground_y(np.array([[x, z]]))[0]
        gy = gy if np.isfinite(gy) else M[:, 1].min() - 5 * FT
        pole = np.array([[x, z, 24 * IN, min(M[:, 1].min(), gy + 5 * FT)]])
        k = np.hypot(T["foot"][:, 0] - x, T["foot"][:, 2] - z) > 0.35                # (its real part is short: asked for by its place, 1.5 to 5 ft up)
        T = {n: np.concatenate([v[k], [w]]) for (n, v), w in zip(T.items(), ([x, gy, z], [0.0, 1.0, 0.0], 1.5 * FT, 5 * FT, 0.12))}
        say(f"THE MADE-UP POLE TOP: {len(M):,} points; nothing within 24 in of its line is judged from 5 ft up.")
    np.savez_compressed(os.path.join(work, "trunks.npz"), **T)
    np.savez(os.path.join(work, "cloud.npz"), P=P, src=src, flag=np.where(lie, 1, np.where(of >= 0, 2, 0)).astype(np.uint8), matched=P_.get("matched", np.zeros((0, 3), np.float32)),
             path=path, erased=er, pole=pole, sheet_c=sc, sheet_n=sn)
    say(f"SEEDS: {int((F['role'] == 0).sum())} walls, {len(E)} gutters or eaves, {len(T['r'])} uprights.")


def calibrate(what, gap, own, fold, k=1.0):
    """THE CAPTURES AGAINST EACH OTHER: two in three of their differences ought to lie within what the errors said of
    themselves allow. Where they do not, every error of the kind is multiplied up. (The lock box's are not counted.)"""
    q = np.isfinite(gap) & np.isfinite(own) & (fold != LOCK)
    if q.sum() < 8:
        say(f"  {what}: only {int(q.sum())} seen by both captures: their errors stand as each says of itself, UNCHECKED.")
        return 1.0, dict(n=int(q.sum()), stretch=None)
    r = pct(np.abs(gap[q]) / (2 * k * own[q]), 68)
    say(f"  {what}: {int(q.sum()):,} seen by both captures, {inches(np.abs(gap[q]))} apart (50 / 80 / 95%); one capture's own error by that {1.4826 * np.median(np.abs(gap[q])) / math.sqrt(2) / IN:.1f} in at the least; errors said of themselves multiplied by {max(1, r):.2f}.")
    return max(1.0, r), dict(n=int(q.sum()), stretch=round(max(1, r), 3), apart_in=[round(pct(np.abs(gap[q]), p) / IN, 2) for p in (50, 80, 95)], one_capture_in=round(1.4826 * float(np.median(np.abs(gap[q]))) / math.sqrt(2) / IN, 2))


def do_make(work, trust=None, tapes=None):
    """The elements, from the seeds and what both captures' passes and air grids say -> clean.npz, clean.json."""
    trust = dict(TRUST, **(trust or {}))
    j_ = lambda n: os.path.join(work, n)
    F, S, cl = dict(np.load(j_("faces.npz"))), dict(np.load(j_("trunks.npz"))), np.load(j_("cloud.npz"))
    K = {k[2:]: F.pop(k) for k in list(F) if k.startswith("k_")}
    air = Air([p for p in (j_("air-locked.npz"), j_("air-second.npz")) if os.path.exists(p)])
    (Rf, nf), (Rg, ng), (Rt, nt) = rows_of(work, "faces"), rows_of(work, "ground"), rows_of(work, "trunks")
    if Rf is None or Rg is None:
        raise SystemExit("make: the passes of the faces and the ground are wanted (tune_witness.py faces | ground)")
    say(f"READ: passes of the faces by {nf} capture(s), of the ground by {ng}, of the trunks by {nt}; air grids {len(air)}.{' ONE CAPTURE ONLY: nothing checks it.' if min(nf, ng) < 2 else ''}")
    ok = (Rf["face"] < len(F["nu"])) & (Rf["face"] >= 0)
    if not ok.all() or not ((Rf["ia"] < F["nu"][Rf["face"]]) & (Rf["iu"] < F["nv"][Rf["face"]])).all() or (Rt is not None and len(Rt["trunk"]) and Rt["trunk"].max() >= len(S["r"])):
        raise SystemExit("make: the passes are of other seeds than these faces and trunks: run tune_witness.py again on this folder's faces.npz and trunks.npz")
    P, src, flag, er = cl["P"], cl["src"], cl["flag"], cl["erased"]
    meta = dict(v=1, air=air.said, prov=list(PROV), judges=list(JUDGES), fold='crc32("tt1:" + ix + ":" + iz) % 4 on 8 m tiles; fold 3 is the lock box', trust={k: round(v / IN, 3) if k in ("e", "gap", "matched_off") else v for k, v in trust.items()}, floors={}, said=[])
    # ground
    L = cloud_levels(P[flag == 1], src[flag == 1])
    G, snow = ground_elements(Rg, L, air, er, P[(flag == 0)])
    say("GROUND done.")
    G["zone"], G["fold"] = fold_of((G["ix"] + 0.5) * SQ, (G["iz"] + 0.5) * SQ)
    deck = G["kind"] == DECK                                                        # a deck is one thing: it lies in the tile of its middle
    if deck.any():
        n = G["comp"].max() + 1
        G["zone"][deck], G["fold"][deck] = fold_of(gmedian((G["ix"] + 0.5) * SQ, G["comp"], n)[G["comp"][deck]], gmedian((G["iz"] + 0.5) * SQ, G["comp"], n)[G["comp"][deck]])
    gap = G["m2"] - G["m1"]
    # (with each tile's own offset still in it, only the whole's taken out: that offset IS the captures' disagreement there)
    f, meta["floors"]["ground"] = calibrate("ground squares", gap + G["snow"] - snow, np.where((G["p1"] > 0) & (G["p2"] > 0), np.hypot(G["e_rand"], G["e_shared"]), np.nan), G["fold"])
    G["e_rand"], G["e_shared"] = G["e_rand"] * f, np.fmax(G["e_shared"] * f, np.abs(gap) / 2)
    e, two, bad = np.hypot(G["e_rand"], G["e_shared"]), G["p1"] + G["p2"] >= 2, ((G["flags"] & 12) > 0) | G["weak"]
    G["passes"] = G["p1"] + G["p2"]
    G["sure"] = (G["p1"] >= 2) & (G["p2"] >= 1) & (np.abs(gap) <= IN) & (e <= 0.7 * IN) & ~G["step"] & (G["kind"] == GROUND) & (G["flags"] == 0) & ~G["weak"]
    fine = two & (e <= 2 * IN) & ~bad
    G["judges"] = bits(ground_height=fine & (G["kind"] == GROUND), ground_rule=G["sure"], deck_height=fine & deck, level_height=fine, placing=(G["kind"] == GROUND) & ~bad & ~G["step"] & ((G["passes"] >= 1) | (G["src"] == 1)) & (G["prov"] != 4))
    tiles = len(np.unique(np.stack([G["ix"][G["sure"]] // 15, G["iz"][G["sure"]] // 15], 1), axis=0)) if G["sure"].any() else 0
    o = G["fold"] != LOCK
    say(f"GROUND LEVELS: {len(G['y']):,} square feet of level ({int((G['kind'] == GROUND).sum()):,} ground, {int(deck.sum()):,} deck in {len(np.unique(G['comp'][deck]))} pieces, {int((G['kind'] == RAISED).sum()):,} raised and not known to be either); steps {int(G['step'].sum()):,}; "
        f"two passes or more {int(two.sum()):,}, only the cloud (past 13 ft) {int((G['passes'] == 0).sum()):,}; rubbed out {int(((G['flags'] & 8) > 0).sum()):,}, the captures over 2 in apart in a patch {int(((G['flags'] & 4) > 0).sum()):,}. "
        f"The second capture lies {snow / IN:+.1f} in off the locked (snow, placing, or both), taken out tile by tile.")
    say(f"  its error, where two passes speak: random {inches(G['e_rand'][two & o])}, shared {inches(G['e_shared'][two & o])}. May judge a height: {int(fine.sum()):,}. SURE (may set a threshold): {int(G['sure'].sum()):,} in {tiles} tiles of 15 ft"
        + (": UNDER 500 OR UNDER 5 TILES: they may rank rules, not set a mark" if G["sure"].sum() < 500 or tiles < 5 else "") + ".")
    # half the passes held out: do the other half's heights lie within what is claimed?
    h = pass_ids(square_key(Rg["ix"], Rg["iz"]), Rg["cap"], Rg["t"]) % 2
    lv = np.unique(np.stack([Rg["ix"], Rg["iz"], np.round(Rg["level"]).astype(int)], 1), axis=0, return_inverse=True)[1].ravel()
    n = lv.max() + 1
    y = Rg["y"] - np.where(Rg["cap"] == 1, snow, 0)
    a, b = gmedian(y[h == 0], lv[h == 0], n), gmedian(y[h == 1], lv[h == 1], n)
    (sa, na), (sb, nb) = gspread(y[h == 0], lv[h == 0], n), gspread(y[h == 1], lv[h == 1], n)
    q = (na >= 2) & (nb >= 2)
    i = np.zeros(n, int)
    i[lv] = np.arange(len(lv))
    q &= fold_of((Rg["ix"][i] + 0.5) * SQ, (Rg["iz"][i] + 0.5) * SQ)[1] != LOCK
    if q.sum() >= 50:
        c = np.hypot(np.hypot(sa / np.sqrt(np.maximum(na, 1)), 0.5 * IN), np.hypot(sb / np.sqrt(np.maximum(nb, 1)), 0.5 * IN))
        say(f"  CHECK, every other pass held out: {100 * np.mean(np.abs(a - b)[q] <= 2 * c[q]):.0f}% of {int(q.sum()):,} squares' two halves lie within twice their said error (95% wanted).")
    ground_y = ground_lookup(np.stack([(G["ix"] + 0.5) * SQ, (G["iz"] + 0.5) * SQ], 1)[G["kind"] == GROUND], G["y"][G["kind"] == GROUND])
    # walls
    W, C, line = wall_elements(F, K, Rf, air, Near(cl["matched"]), er)
    say(line)
    parts = dict(g={k: v for k, v in G.items() if k not in ("comp",)})
    E = [{k: F[k][i] for k in F} for i in np.flatnonzero(F["role"] == 1)]
    if W is not None:
        parts["g"]["comp"] = G["comp"].astype(np.int32)
        W["zone"], W["fold"] = fold_of(W["centre"][:, 0], W["centre"][:, 2])
        f, meta["floors"]["wall"] = calibrate("wall faces", W["gap"], W["e_shared"], W["fold"])
        W["e_shared"] = np.fmax(W["e_shared"] * f, np.abs(W["gap"]) / 2)                       # (nor surer than half of what parts the captures there)
        k = np.isfinite(W["gap"]) & (W["mark"] == OK) & (W["fold"] != LOCK)
        if k.sum() >= 5:                                                               # is it one shift of the whole second capture? (said, never taken out)
            N = W["normal"][k][:, [0, 2]]
            shift = np.linalg.lstsq(N, W["gap"][k], rcond=None)[0]
            meta["floors"]["wall"].update(one_shift_in=round(float(np.hypot(*shift)) / IN, 2), left_in=round(float(np.median(np.abs(W["gap"][k] - N @ shift))) / IN, 2))
            say(f"  of what parts the captures on the walls, one shift of the whole second capture ({np.hypot(*shift) / IN:.1f} in) would explain all but {inches(np.abs(W['gap'][k] - N @ shift))}. It is not taken out.")
        W["edge"] = edge_states(W, C, air, E, ground_y)
        real = (W["mark"] == OK) & np.isin(W["prov"], (1, 2, 3))
        passes, close, agree = W["passes"] >= trust["passes"], W["e_shared"] <= trust["e"], ~(np.abs(W["gap"]) > trust["gap"])
        points = (W["matched_n"] >= trust["matched"]) & ~(np.abs(W["matched"]) > trust["matched_off"])
        good = real & passes & close & agree & points & ~W["weak"]
        W["judges"] = bits(wall_place=good, wall_shape=good & (2 * W["half_l"] >= 8 * FT), wall_edge=good, placing=real & passes)
        sq = np.bincount(C["face"][C["state"] == FACE], minlength=len(W["nu"]))
        no = lambda m: f"{int((real & ~m).sum())} ({sq[real & ~m].sum():,} sq ft)"
        say(f"  TRUSTED: {int(good.sum())} faces, {sq[good].sum():,} sq ft seen, of {int(real.sum())} real ones with {sq[real].sum():,}. Not trusted for want of two passes {no(passes)}; place not known to {trust['e'] / IN:.1f} in {no(close)}; captures over {trust['gap'] / IN:.0f} in apart {no(agree)}; "
            f"under {trust['matched']} matched points or those over {trust['matched_off'] / IN:.0f} in off {no(points)}; only the weakly tied stretch {no(~W['weak'])}.")
        g = good & (W["fold"] != LOCK)
        say(f"  trusted faces: place known to {inches(W['e_shared'][g])} (shared), a foot's own {inches(W['e_rand'][g])}; the matched points stand {inches(np.abs(W['matched'][g]))} off them (middle {pct(W['matched'][g], 50) / IN:+.1f}); lean {pct(np.abs(W['lean'][g]), 50):.1f} / {pct(np.abs(W['lean'][g]), 80):.1f} / {pct(np.abs(W['lean'][g]), 95):.1f} deg; "
            f"flat to an inch over {100 * np.average(W['flat'][g], weights=sq[g] + 1e-9) if g.any() else 0:.0f}% of their cells; looks that went 2 ft past them {100 * np.average(W['past'][g], weights=sq[g] + 1e-9) if g.any() else float('nan'):.1f}% (under 1% wanted). Edges: " + ", ".join(f"{n} {int((W['edge'][good] == i).sum())}" for i, n in enumerate(("unseen", "corner", "free", "roofline", "ground"))) + ".")
        parts["f"], parts["c"] = W, {k: v.astype(np.float32) if v.dtype == float else v.astype(np.int32) if k != "state" else v.astype(np.uint8) for k, v in C.items()}
    # gutters and eaves: the strip each was asked for as, moved to where the passes put it
    R = []
    pid = pass_ids(Rf["face"], Rf["cap"], Rf["t"])
    for i, e in zip(np.flatnonzero(F["role"] == 1), E):
        k = np.flatnonzero((Rf["face"] == i) & np.isfinite(Rf["off"]))
        k = k[np.abs(Rf["off"][k]) < 0.15]
        k = k[better_tied(np.zeros(len(k), int), pid[k], Rf["weak"][k])] if len(k) else k
        rub = bool("rub" in Rf and len(k) and (Rf["rub"][k] > 0.10).mean() > 0.10)
        up, pi = np.unique(pid[k], return_inverse=True)
        c, ap = gmedian(Rf["cap"][k], pi, len(up)), gmedian(Rf["off"][k], pi, len(up))
        d, a, b, p1, p2 = (x[0] for x in two_captures(ap, np.zeros(len(up), int), c, 1))
        s = gspread(ap, np.zeros(len(up), int), 1)[0][0] if len(up) else float("nan")
        mid = e["centre"] + e["normal"] * np.nan_to_num(d)
        par = np.flatnonzero((parts["f"]["chain"] == e["parent"])) if "f" in parts else np.zeros(0, int)
        at = [on_face(parts["f"], j, mid[None]) for j in par]                         # (a wall in pieces: the piece it hangs over first)
        par = par[np.argsort([not 0 <= u[0] <= 2 * parts["f"]["half_l"][j] for j, (u, _, _) in zip(par, at)], kind="stable")] if len(par) else par
        over = [on_face(parts["f"], j, mid[None])[2][0] for j in par[:1]]
        R.append(dict(a=mid - e["along"] * e["half_l"], b=mid + e["along"] * e["half_l"], normal=e["normal"], face=par[0] if len(par) else -1, over=over[0] if over else np.nan, p1=p1, p2=p2, passes=p1 + p2, scatter=s, e_rand=IN, e_height=2 * IN, src=e["src"], rub=rub, weak=bool(len(k) and Rf["weak"][k].all())))
    if R:
        Ev = {k: np.array([r[k] for r in R]) for k in R[0]}
        Ev["prov"] = np.where(Ev.pop("rub"), 7, prov_of(Ev["p1"], Ev["p2"], np.array([0, 1, 2, 4, 1])[Ev["src"]])).astype(np.uint8)
        f = parts["f"] if "f" in parts else dict(scatter=np.zeros(0), passes=np.zeros(0, int))                                    # (few lines: their passes scatter as the walls' do)
        Ev["e_shared"] = np.hypot(steadied(np.r_[f["scatter"], Ev["scatter"]], np.r_[f["passes"], Ev["passes"]])[len(f["passes"]):] / np.sqrt(counted(Ev["p1"], Ev["p2"])), 0.5 * IN)
        Ev["zone"], Ev["fold"] = fold_of(*(0.5 * (Ev["a"] + Ev["b"]))[:, [0, 2]].T)
        good = (Ev["passes"] >= 2) & (Ev["e_shared"] <= 2 * IN) & (Ev["prov"] != 7) & ~Ev["weak"]
        Ev["judges"] = bits(eave_place=good, eave_height=good, placing=good)
        parts["e"] = Ev
        say(f"GUTTERS AND EAVES: {len(R)} lines, two passes or more {int(good.sum())}; standing out {pct(Ev['over'], 20) / FT:.1f} to {pct(Ev['over'], 80) / FT:.1f} ft from their walls (the middle three in five). Their height is the cloud's, taken as good to 2 in (a guess).")
    # trunks and crowns
    if len(S["r"]) and Rt is None:
        say(f"UPRIGHTS: {len(S['r'])} looked for, NO PASSES OF THEM (tune_witness.py trunks): no trunk and no crown is kept.")
    if len(S["r"]) and Rt is not None:
        T, Sl = trunk_elements(S, Rt, cl["pole"][0, :2] if len(cl["pole"]) else None)
        T["zone"], T["fold"] = fold_of(T["foot"][:, 0], T["foot"][:, 2])
        f, meta["floors"]["trunk"] = calibrate("trunks (across the ground)", T["gap"], T["e_shared"], T["fold"], 1.51)
        T["e_shared"], T["e_along"] = T["e_shared"] * f, T["e_along"] * f
        two = (T["passes"] >= 2) & (T["prov"] != 7) & ~T["weak"]
        T["judges"] = bits(trunk_place=two & ~T["clump"] & ~T["pole"] & (T["e_along"] <= 2 * IN) & ~(T["gap"] > 2 * IN), trunk_across=two & ~T["clump"] & ~T["pole"] & (T["e_shared"] <= 2 * IN), placing=two & ~T["clump"])
        say(f"UPRIGHTS (trunks, posts): {len(two)}; rubbed out {int((T['prov'] == 7).sum())}; seen by two passes or more {int(two.sum())}, from 60 deg apart {int((T['spread'] >= 60).sum())}; in clumps {int(T['clump'].sum())}; may judge a place {int(((T['judges'] & BIT['trunk_place']) > 0).sum())}, only across the sight {int(((T['judges'] & (BIT['trunk_across'] | BIT['trunk_place'])) == BIT['trunk_across']).sum())}; lean {pct(T['lean'][two], 50):.0f} / {pct(T['lean'][two], 80):.0f} / {pct(T['lean'][two], 95):.0f} deg; half thickness {inches(T['r'][two])}.")
        for i in np.flatnonzero(T["pole"]):
            say(f"  CHECK, the tape post, 1.5 to 5 ft up: {2 * np.median(Sl['r'][(Sl['trunk'] == i) & (Sl['h'] < 5 * FT)]) / IN if ((Sl['trunk'] == i) & (Sl['h'] < 5 * FT)).any() else float('nan'):.1f} in across (9 to 10 wanted).")
        parts["t"], parts["s"] = T, Sl
        if len(air):
            tall = (T["prov"] > 0) & (T["prov"] != 7)
            flat = cl["sheet_c"]
            B = crown_blocks(air, flat)
            say(f"  the air in blocks of a foot: {100 * B[1].mean():.0f}% of the whole box seen empty, {int(B[2].sum()):,} blocks hold a piece that is no wall, roof or ground.")
            rin, rout, sh = crown_reach(T, B, tall)
            Kc = dict(trunk=np.repeat(np.arange(len(two)), 12 * BANDS), sector=np.tile(np.repeat(np.arange(12), BANDS), len(two)), band=np.tile(np.arange(BANDS), 12 * len(two)), rin=rin.ravel(), rout=rout.ravel(), shared=sh.ravel())
            Kc["zone"], Kc["fold"], Kc["prov"] = T["zone"][Kc["trunk"]], T["fold"][Kc["trunk"]], np.where(np.isfinite(Kc["rin"]) | np.isfinite(Kc["rout"]), 3 if len(air) > 1 else 1, 0).astype(np.uint8)
            tree = ~T["pole"][Kc["trunk"]]
            Kc["judges"] = bits(crown_in=np.isfinite(Kc["rin"]) & tree, crown_out=np.isfinite(Kc["rout"]) & tree)
            hold = np.isfinite(Kc["rin"]) & (Kc["fold"] != LOCK)
            up10 = hold & (Kc["band"] >= 2)
            fin = lambda m: 100 * np.isfinite(Kc["rout"][m]).mean() if m.any() else float("nan")
            say(f"CROWNS, by 30 deg and 3 ft of height: {int(hold.sum()):,} parts hold a piece; WITH A SURE OUTSIDE {fin(hold):.0f}%, over 11 ft up {fin(up10):.0f}%{' (UNDER 30%: nothing of the twin judges a crown up there)' if fin(up10) < 30 else ''}; sharing an outline with another crown {100 * Kc['shared'][hold].mean() if hold.any() else 0:.0f}%; between the sure inside and the sure outside {pct((Kc['rout'] - Kc['rin'])[hold], 50) / FT:.0f} / {pct((Kc['rout'] - Kc['rin'])[hold], 80) / FT:.0f} ft.")
            if len(air) > 1:
                (ia, oa, _), (ib, ob, _) = (crown_reach(T, crown_blocks(air, flat, k), tall) for k in (0, 1))
                x = [(p - q)[np.isfinite(p) & np.isfinite(q)] > 1.5 * FT for p, q in ((ia, ob), (ib, oa))]
                x = np.concatenate(x)
                say(f"  CHECK, each capture alone: one's sure inside lies 2 ft or more past the other's sure outside in {100 * x.mean() if len(x) else float('nan'):.1f}% of {len(x):,} (under 5% wanted).")
                meta["floors"]["crown"] = dict(n=len(x), crossed=float(x.mean()) if len(x) else None)
            parts["k"] = Kc
    # flat pieces over a man's height that are neither wall nor ground: the roof the video itself saw
    sc, sn = cl["sheet_c"], cl["sheet_n"]
    over = sc[:, 1] - ground_y(sc[:, [0, 2]])
    k = (np.abs(sn[:, 1]) > 0.5) & (over > 2.2)
    parts["p"] = dict(c=sc[k].astype(np.float32), n=sn[k].astype(np.float32))
    say(f"ROOF PIECES the video itself saw (flat, over 7 ft up): {int(k.sum()):,} of 1 ft.")
    parts["z"] = dict(pole=cl["pole"], erased=er)
    meta["snow_in"] = round(snow / IN, 2)
    write_clean(j_("clean.npz"), parts, meta)
    if tapes and "f" in parts:
        read_tapes(j_("clean.npz"), tapes)
    say(f"KEPT: clean.npz, {os.path.getsize(j_('clean.npz')) / 1e6:.1f} MB.")


def read_tapes(path, tapes):
    """THE OWNER'S TAPES, READ AGAIN ON THE CLEAN FACES: each end that was tapped on a trusted face is moved straight
    onto that face; the tape must still read as it did. Lengths only are printed."""
    C = Clean(path, "lock box")
    F, good = C.T["f"], C.may("wall", "wall_place")
    out = []
    for t in json.load(open(tapes)).get("tapes") or []:
        if t.get("w") != 1 or not t.get("a") or not t.get("b") or not t.get("tape"):
            continue
        E, moved = np.array([t["a"], t["b"]], float), 0
        was = np.linalg.norm(E[0] - E[1])
        for e in E:
            d = [(abs(w[0]), f, w[0]) for f in np.flatnonzero(good) for u, v, w in [on_face(F, f, e[None])] if abs(w[0]) < 0.15 and 0 <= u[0] <= 2 * F["half_l"][f] and 0 <= v[0] <= 2 * F["half_h"][f]]
            if d:
                e -= min(d)[2] * F["normal"][min(d)[1]]
                moved += 1
        out.append(f"{(was - t['tape']) / IN:+.1f} -> {(np.linalg.norm(E[0] - E[1]) - t['tape']) / IN:+.1f} ({moved} ends on trusted faces)")
    say(f"  CHECK, the tapes, the twin's length less the tape's (in), as tapped -> on the clean faces: {'; '.join(out) or 'none kept in the walk frame'}.")
    return out


def roof_planes(P, rng):
    """THE LIDAR'S ROOF SLOPES out of its own returns (n,3), y up: over and over the plane that holds most returns in one
    joined patch (15 at least, 2 in rms at most), tried from three neighbours at a time. -> [(rows, point, normal, rms)]"""
    out, left = [], np.arange(len(P))
    while len(left) >= 15 and len(out) < 60:
        Q = P[left]
        T = cKDTree(Q)
        s = rng.integers(0, len(Q), 400)
        nb = T.query(Q[s], k=min(12, len(Q)))[1]
        i, j = nb[np.arange(len(s)), rng.integers(1, nb.shape[1], len(s))], nb[np.arange(len(s)), rng.integers(1, nb.shape[1], len(s))]
        n = np.cross(Q[i] - Q[s], Q[j] - Q[s])
        ln = np.linalg.norm(n, axis=1)
        ok = (ln > 0.02) & (np.abs(n[:, 1]) > 0.45 * ln)
        if not ok.any():
            break
        n, s = n[ok] / ln[ok, None], s[ok]
        near = np.abs((Q[None] - Q[s][:, None]) @ n[:, :, None])[..., 0] < 0.08
        best = None
        for c in np.argsort(-near.sum(1))[:12]:                                 # (the best dozen, each only where it is one joined patch)
            k = np.flatnonzero(near[c])
            if best is not None and len(k) <= len(best):
                break
            lb = VR.pieces(Q[k] * [1, 0, 1], cell=1.0)
            k = k[lb == np.bincount(lb).argmax()]
            if best is None or len(k) > len(best):
                best = k
        for _ in range(3):
            c = Q[best].mean(0)
            v = np.linalg.svd(Q[best] - c, full_matrices=False)[2][2]
            r = np.abs((Q - c) @ v)
            k = np.flatnonzero(r < 0.08)
            k = k[cKDTree(Q[best]).query(Q[k], distance_upper_bound=1.5)[0] < np.inf]
            if len(k) < 15:
                break
            best = k
        c = Q[best].mean(0)
        v = np.linalg.svd(Q[best] - c, full_matrices=False)[2][2]
        rms = float(np.sqrt((((Q[best] - c) @ v) ** 2).mean()))
        if len(best) < 15:
            break
        if rms <= 2 * IN and abs(v[1]) > 0.45 and np.linalg.svd((Q[best] - c)[:, [0, 2]], compute_uv=False)[1] / math.sqrt(len(best)) > 0.25:
            out.append((left[best], c, v if v[1] > 0 else -v, rms))
        left = np.delete(left, best)
    return out


def do_roofs(work, mapfile, lidar, seed=0):
    """THE ROOFS OF THE LIDAR'S SLOPES. Planes fitted to the lidar's own returns on what the shade map calls a building,
    moved into the twin by the one placing (tune_onmap.py) and by nothing else: never raised or trimmed to a wall (a wall
    seen from the ground ends at the soffit, a foot under its roof). As far out as their outermost returns; the last foot
    is not known. Where the video saw the gutter, the plane's height over it is said, and past 6 in that roof is not to
    be used. They judge the AR's RAW depth on roofs and nothing the lidar fed."""
    p = os.path.join(work, "clean.npz")
    C = Clean(p, "lock box")
    J = json.load(open(mapfile))
    if not J.get("ok", True):
        say("ROOFS: the twin's place on the map is not settled (twin-map.json says so): none built.")
        return
    M = np.array(J["M"], float).reshape(4, 4)
    X = np.fromfile(lidar, "<f4").reshape(-1, 6).astype(np.float64)
    X = X[(X[:, 5] == 1) & (X[:, 4] != 2) & (X[:, 4] != 7) & (X[:, 4] != 18)]        # returns in the columns called a building
    if len(X) < 15:
        say("ROOFS: the lidar holds no building returns.")
        return
    P = (X[:, :3] - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
    lb = VR.pieces(P * [1, 0, 1], cell=1.2)
    R, Q = [], []
    rng = np.random.default_rng(seed)
    pts, own = [], []
    for b in np.flatnonzero(np.bincount(lb) >= 15):
        k = np.flatnonzero(lb == b)
        for rows, c, n, rms in roof_planes(P[k], rng):
            pts.append(P[k][rows]); own.append(np.full(len(rows), len(R)))
            R.append(dict(point=c, normal=n, rms=rms, returns=len(rows)))
    if not R:
        say("ROOFS: no plane of 15 returns.")
        return
    A, o = np.concatenate(pts), np.concatenate(own)
    T = cKDTree(A[:, [0, 2]])
    disc = np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2
    lo = np.floor(A[:, [0, 2]].min(0) / SQ).astype(int) - 6
    dims = np.floor(A[:, [0, 2]].max(0) / SQ).astype(int) - lo + 7
    for r in range(len(R)):
        g = np.zeros(dims, bool)
        q = np.floor(A[o == r][:, [0, 2]] / SQ).astype(int) - lo
        g[q[:, 0], q[:, 1]] = True
        g = ndimage.binary_closing(g, disc)
        ix, iz = np.nonzero(g)
        cen = (np.stack([ix, iz], 1) + lo + 0.5) * SQ
        mine = o[T.query(cen)[1]] == r                                          # where two planes meet, each foot goes to the nearer return's
        inner = ndimage.binary_erosion(g)[ix, iz]
        Q.append((np.full(int(mine.sum()), r), ix[mine] + lo[0], iz[mine] + lo[1], ~inner[mine]))
    R = {k: np.array([x[k] for x in R]) for k in R[0]}
    Q = dict(zip(("roof", "ix", "iz", "edge"), (np.concatenate(x) for x in zip(*Q))))
    hgt = lambda r, x, z: R["point"][r][1] - ((x - R["point"][r][0]) * R["normal"][r][0] + (z - R["point"][r][2]) * R["normal"][r][2]) / R["normal"][r][1]
    R["gutter"] = np.full(len(R["rms"]), np.nan)
    if "e" in C.T:
        for i in np.flatnonzero((C.T["e"]["judges"] & BIT["eave_height"]) > 0):
            s = C.T["e"]["a"][i] + (C.T["e"]["b"][i] - C.T["e"]["a"][i]) * np.linspace(0.1, 0.9, 9)[:, None]
            d, j = cKDTree((np.stack([Q["ix"], Q["iz"]], 1) + 0.5) * SQ).query(s[:, [0, 2]], distance_upper_bound=1.5 * FT + 0.2)
            j = j[np.isfinite(d)]
            if len(j) >= 5:
                r = np.bincount(Q["roof"][j]).argmax()
                gap = float(np.median(hgt(r, s[:, 0], s[:, 2]) - s[:, 1]))
                R["gutter"][r] = gap if not abs(R["gutter"][r]) < abs(gap) else R["gutter"][r]
    sd = J.get("sd", {})
    slope = np.hypot(R["normal"][:, 0], R["normal"][:, 2]) / R["normal"][:, 1]
    shift, high = float(sd.get("shift_m", 0.15)), float(sd.get("height_m", 0.05))
    R["e_shared"] = np.maximum(np.sqrt((shift * slope) ** 2 + high ** 2 + np.nan_to_num(R["gutter"]) ** 2), 8 * IN)      # (8 in at the least: the review's floor)
    R["e_rand"], R["prov"] = R["rms"], np.full(len(slope), 5, np.uint8)
    cx = np.array([[(Q["ix"][Q["roof"] == r].mean() + 0.5) * SQ, (Q["iz"][Q["roof"] == r].mean() + 0.5) * SQ] if (Q["roof"] == r).any() else R["point"][r][[0, 2]] for r in range(len(slope))])
    R["zone"], R["fold"] = fold_of(cx[:, 0], cx[:, 1])
    bad = np.abs(R["gutter"]) > 6 * IN
    R["judges"] = bits(roof_raw_depth=~bad)
    C.T.update(r=R, q=Q)
    write_clean(p, C.T, C.meta)
    g = R["gutter"][np.isfinite(R["gutter"]) & (R["fold"] != LOCK)]                       # (the lidar's gutters are asked about later: the lock box's are not said)
    say(f"ROOFS OF THE LIDAR'S SLOPES: {len(slope)} planes of {len(A):,} of {len(P):,} building returns (rms {inches(R['rms'])}), {len(Q['ix']):,} sq ft, slope {pct(slope, 50) * 12:.1f} in 12 in the middle. "
        f"Against the gutters the video saw ({len(g)} roofs): the plane stands {pct(g, 50) / IN:+.1f} in over them in the middle, {inches(np.abs(g))} off; not to be used (over 6 in) {int(bad.sum())}. Sure to {inches(R['e_shared'])}. They judge only the AR's raw depth on roofs.")


# ------------------------------------------------------------------ the page for the owner's eye

def do_page(work, made, walk, out):
    """THE CLEAN TWIN DRAWN, a layer a kind of thing, each named for what it is; what is borrowed or made up says so."""
    C = Clean(os.path.join(work, "clean.npz"), "lock box")
    cl = np.load(os.path.join(work, "cloud.npz"))
    T, rng = C.T, np.random.default_rng(0)
    layers = []

    def add(name, P, col):
        P = np.concatenate(P) if isinstance(P, list) and P else np.asarray(P, float).reshape(-1, 3)
        if len(P):
            col = np.concatenate(col) if isinstance(col, list) else np.asarray(col)
            layers.append((name, "ref", "", P, np.broadcast_to(col, (len(P), 3)).astype(np.uint8), None))

    def hue(i, light=1.0):
        h = (i * 0.61803) % 1 * 6
        c = [np.clip(abs((h + k) % 6 - 3) - 1, 0, 1) for k in (0, 4, 2)]
        return (np.array(c) * 150 + 90) * light
    if "f" in T:
        F, c = T["f"], T["c"]
        a = (np.arange(10) + 0.5) / 10
        du, dv = (x.ravel() for x in np.meshgrid(a, a))
        for name, pick in (("Walls the twin may judge by: flat faces, a colour each", (F["judges"] & BIT["wall_place"]) > 0),
                           ("Walls seen, not sure enough to judge by", ((F["judges"] & BIT["wall_place"]) == 0) & (F["mark"] == OK) & (F["prov"] != 7)),
                           ("Drawn twice, looked through, or rubbed out: taken out of the walls", (F["mark"] != OK) | (F["prov"] == 7))):
            P, K = [], []
            for f in np.flatnonzero(pick):
                k = slice(C._cells[f], C._cells[f + 1])
                s = np.flatnonzero(c["state"][k] == FACE)
                if len(s):
                    r = np.where((c["lo"][k] == 0) & (c["hi"][k] == 0), 0, np.nan_to_num(c["r"][k]))[s]
                    P.append(place_of(F, f, ((c["cu"][k][s, None] + du) * SQ).ravel(), ((c["cv"][k][s, None] + dv) * SQ).ravel(), np.repeat(r, 100)))
                    K.append(np.tile(hue(f), (len(P[-1]), 1)))
            add(name, P, K)
    G = T["g"]
    d = (np.arange(6) + 0.5) / 6 - 0.5
    dx, dz = (x.ravel() * SQ for x in np.meshgrid(d, d))
    for name, k, col in (("Ground sure enough to set a rule by", G["sure"], (74, 160, 90)), ("Ground, two looks or more", (G["kind"] == GROUND) & ~G["sure"] & (G["passes"] >= 2), (130, 175, 110)),
                         ("Ground, one look or far off (judges nothing)", (G["kind"] == GROUND) & (G["passes"] < 2), (150, 150, 130)), ("Steps and rough spots in the ground", G["step"], (230, 140, 50)),
                         ("Decks", G["kind"] == DECK, (170, 120, 80)), ("Raised, not known to be deck or ground", G["kind"] == RAISED, (190, 150, 190))):
        k = np.flatnonzero(k & (G["prov"] != 7) & (G["step"] == (name.startswith("Steps"))))
        if len(k):
            y = G["y"][k, None] + np.nan_to_num(G["gx"][k, None]) * dx + np.nan_to_num(G["gz"][k, None]) * dz
            if name.startswith("Steps"):
                y = G["lo"][k, None] + (G["hi"] - G["lo"])[k, None] * rng.random((len(k), len(dx)))
            P = np.stack([(G["ix"][k, None] + 0.5) * SQ + dx, y, (G["iz"][k, None] + 0.5) * SQ + dz], -1).reshape(-1, 3)
            add(name, P, col)
    if "t" in T:
        t_, P, K = T["t"], [], []
        for t in np.flatnonzero(t_["prov"] > 0):
            h, w = np.meshgrid(np.arange(0, t_["h1"][t], 0.05), np.arange(0, 2 * np.pi, 0.03 / max(0.03, t_["r"][t])))
            p = t_["foot"][t] + t_["dir"][t] / t_["dir"][t][1] * h.ravel()[:, None] + t_["r"][t] * np.stack([np.cos(w.ravel()), 0 * w.ravel(), np.sin(w.ravel())], 1)
            P.append(p); K.append(np.tile((120, 80, 50) if t_["judges"][t] & BIT["trunk_place"] else (165, 145, 125), (len(p), 1)))
        add("Trunks and posts as cylinders (pale: not sure enough to judge by)", P, K)
        if "k" in T:
            k = T["k"]
            q = np.flatnonzero((k["judges"] & BIT["crown_in"]) > 0)
            n = np.maximum(20, (k["rin"][q] * 40).astype(int))
            i = np.repeat(q, n)
            a = np.radians((k["sector"][i] + rng.random(len(i))) * 30)
            y = 5 * FT + (k["band"][i] + rng.random(len(i))) * 3 * FT
            c0 = t_["foot"][k["trunk"][i]] + (t_["dir"] / t_["dir"][:, 1:2])[k["trunk"][i]] * np.minimum(y, t_["h1"][k["trunk"][i]])[:, None]
            add("Crowns: how far out a piece was surely seen", np.stack([c0[:, 0] + k["rin"][i] * np.cos(a), t_["foot"][k["trunk"][i]][:, 1] + y, c0[:, 2] + k["rin"][i] * np.sin(a)], 1), (60, 120, 70))
    if "e" in T:
        E, P = T["e"], []
        for i in range(len(E["over"])):
            s = np.arange(0, 1, 0.02 / max(0.1, np.linalg.norm(E["b"][i] - E["a"][i])))
            for d in (-0.05, -0.025, 0, 0.025, 0.05):
                P.append(E["a"][i] + (E["b"][i] - E["a"][i]) * s[:, None] + [0, d, 0])
        add("Gutters and eaves the video saw", P, (235, 235, 245))
    if "p" in T and len(T["p"]["c"]):
        c, n = T["p"]["c"], T["p"]["n"]
        n = n * np.sign(n[:, 1:2])
        P = np.stack([c[:, None, 0] + dx, c[:, None, 1] - (n[:, 0:1] * dx + n[:, 2:3] * dz) / n[:, 1:2], c[:, None, 2] + dz], -1).reshape(-1, 3)
        add("Roof pieces the video saw itself", P, (180, 90, 80))
    if "r" in T:
        R, Q, r = T["r"], T["q"], T["q"]["roof"]
        x, z = (Q["ix"][:, None] + 0.5) * SQ + dx, (Q["iz"][:, None] + 0.5) * SQ + dz
        y = R["point"][r][:, 1:2] - ((x - R["point"][r][:, 0:1]) * R["normal"][r][:, 0:1] + (z - R["point"][r][:, 2:3]) * R["normal"][r][:, 2:3]) / R["normal"][r][:, 1:2]
        add("Roofs: the lidar's slopes, not seen by the video", np.stack([x, y, z], -1).reshape(-1, 3), (110, 120, 200))
    add("Where the pole's top was made up (made up, not measured; judges nothing)", [np.array([[p[0], p[3] + h, p[1]] for h in np.arange(0, 2, 0.02)]) for p in cl["pole"]], (240, 60, 160))
    layers.append(("The camera's path by the video", "path", "", cl["path"].astype(float), np.tile(np.array([[250, 204, 21]], np.uint8), (len(cl["path"]), 1)), None))
    os.makedirs(out, exist_ok=True)
    f = os.path.join(out, f"reference-{made}.bin")
    h = VR.write_view(f, {"walk": str(walk), "made": made, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "numbers": {}, "madeFrom": "clean"}, layers)
    json.dump({"walk": str(walk), "made": made, "numbers": {}, "layers": h["layers"], "middle": h["middle"]}, open(f[:-4] + ".json", "w"))
    say(f"FOR THE PAGE: reference-{made}.bin, {os.path.getsize(f) / 1e6:.1f} MB: " + "; ".join(f"{l['name']} {l['n']:,}" for l in h["layers"]))


def main():
    if "--selftest" in sys.argv:
        return selftest()
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("task", choices=("seeds", "make", "roofs", "page"))
    a.add_argument("work")
    a.add_argument("--view"); a.add_argument("--erased", nargs="*", default=[]); a.add_argument("--store", nargs="*", default=[])
    a.add_argument("--tapes"); a.add_argument("--matched", type=int, default=TRUST["matched"])
    a.add_argument("--map"); a.add_argument("--lidar")
    a.add_argument("--made", default="clean1"); a.add_argument("--walk", default=""); a.add_argument("--out", default="out")
    w = a.parse_args()
    if w.task == "seeds":
        do_seeds(w.work, w.view, w.erased, w.store)
    elif w.task == "make":
        do_make(w.work, dict(matched=w.matched), w.tapes)
    elif w.task == "roofs":
        do_roofs(w.work, w.map, w.lidar)
    else:
        if w.made in ("locked1", "locked2", "fill15", "tsdf7"):
            raise SystemExit("a view of that name is kept for good: another name")
        do_page(w.work, w.made, w.walk, w.out)
    return 0


# ------------------------------------------------------------------ the made-up yard

def made_up_yard(work, faults=True, seed=3):
    """A yard whose every surface is known: a house (a wall whose last 2.5 m turns 4 deg, a wall with a 4 in step, a wall
    with shutters, a window and a door, a plain one), a fence, a slatted screen, a deck, stairs, a bank, six leaning
    trunks with crowns, a pole with a made-up top; the view, the passes and the air as the real ones come. The fused
    cloud is put 0.8 in BEHIND every wall, as a real one stands. faults=False: no bend, step, phantom or slats."""
    os.makedirs(work, exist_ok=True)
    rng = np.random.default_rng(seed)
    gy = lambda x, z: 0.03 * x + 0.25 * np.sin(np.asarray(z) / 7) + 1.6 / (1 + np.exp(-(np.asarray(x) - 10.5) / 0.55))        # a bank of up to 70% at x = 10.5
    S = []                                                                          # true upright surfaces: lower left, along, normal, length, height, what

    def wall(x, z, az, L, H, y0=-0.4, what="wall"):
        n = np.array([math.sin(math.radians(az)), 0, math.cos(math.radians(az))])
        S.append(dict(low=np.array([x, y0, z], float), a=frame_of(n)[1], n=n, L=L, H=H, what=what))
        return S[-1]
    b = 4.0 if faults else 0.0
    w1 = wall(-4, 3, 0, 5.5, 3.3, what="south")                                     # looks +z
    e = w1["low"] + w1["a"] * 5.5
    w2 = wall(e[0], e[2], b, 2.5, 3.3, what="south end")
    e = w2["low"] + w2["a"] * 2.5
    wall(e[0], e[2], 90, 6.0, 3.3, what="east")                                     # looks +x: the plain one with shutters, a window, a door
    wall(e[0], e[2] - 6.0, 180, 4.0, 3.3, what="north")
    wall(e[0] - 4.0, e[2] - 6.0 - (0.10 if faults else 0), 180, 4.1, 3.3, what="north far")
    wall(-4, -3.0, 270, 6.0, 3.3, what="west")
    wall(-9, 9, 0, 6.0, 1.8, what="fence front")
    wall(-3, 8.9, 180, 6.0, 1.8, what="fence back")
    screen = wall(2, -7.5, 180, 3.0, 2.0, what="screen")
    # sheets that only some passes see: one a foot before the west wall, by a single pass (a phantom); and a wall put at two
    # places 8 in apart, one by each capture (nothing tells which: "double")
    ghost = [dict(low=np.array([x, y, z]), a=frame_of(np.array([n, 0.0, 0]))[1], n=np.array([n, 0.0, 0]), L=L, H=H, what="ghost", who=who) for x, y, z, n, L, H, who in
             ((-4.35, -0.4, -2.0, -1, 4.0, 2.6, lambda c, p: c == 0 and p == 0), (-12.0, -0.6, -4.0, 1, 3.0, 2.2, lambda c, p: c == 0), (-11.8, -0.6, -4.0, 1, 3.0, 2.2, lambda c, p: c == 1))] if faults else []
    deck = (-9.5, -5.0, -3.0, 1.0, 0.75)                                            # x0, x1, z0, z1, over the ground
    dy = 0.75 + float(gy(-7, -1))
    treads = [(-9.5 - 0.3 * k - 0.3, -9.5 - 0.3 * k, -2.0, -0.8, dy - 0.19 * (k + 1)) for k in range(3)]

    def relief(s, u, v):
        """What stands off a wall's plane: shutters an inch and a half proud beside the window; the door 4 in in. nan: a window (looked through)."""
        r = np.zeros(np.broadcast(u, v).shape)
        if s["what"] == "east":
            r = np.where((np.abs(np.abs(u - 2.1) - 0.75) < 0.2) & (v > 1.2) & (v < 2.6), 1.5 * IN, r)
            r = np.where((np.abs(u - 2.1) < 0.5) & (v > 1.3) & (v < 2.5), np.nan, r)
            r = np.where((np.abs(u - 4.6) < 0.47) & (v < 2.4), -0.10, r)
        return r
    pts, src = [], []

    def put(P, role, off=0.0):
        pts.append(P + rng.normal(0, 0.004, P.shape) + off); src.append(np.full(len(P), role))
    for s in S:
        u, v = np.meshgrid(np.arange(0.015, s["L"], 0.03), np.arange(0.015, s["H"], 0.03))
        u, v = u.ravel(), v.ravel()
        r = relief(s, u, v)
        P = s["low"] + u[:, None] * s["a"] + v[:, None] * [0, 1, 0] + (np.nan_to_num(r) - 0.02)[:, None] * s["n"]
        k = np.isfinite(r) & (P[:, 1] > gy(P[:, 0], P[:, 2]))
        k &= (np.floor(v / 0.10).astype(int) % 2 == 0) | (s["what"] != "screen") | (not faults)
        put(P[k] + (0.02 * s["n"] if "fence" in s["what"] else 0), 1)                       # (a thin thing's two sides come out about 4 in apart)
    for q in ghost:
        u, v = (x.ravel() for x in np.meshgrid(np.arange(0.2, q["L"], 0.03), np.arange(0.6, q["H"], 0.03)))
        put(q["low"] + u[:, None] * q["a"] + v[:, None] * [0, 1, 0], 1)
    g = [w1, 0.45]                                                                  # its gutter: 18 in out, its face 5 in high, over the straight part
    u, v = (x.ravel() for x in np.meshgrid(np.arange(0, 5.5, 0.03), np.arange(0, 0.13, 0.03)))
    put(w1["low"] + u[:, None] * w1["a"] + (3.0 + v)[:, None] * [0, 1, 0] + 0.45 * w1["n"], 1)
    x, z = (q.ravel() for q in np.meshgrid(np.arange(-14, 14, 0.035), np.arange(-13, 13, 0.035)))
    inside = (x > -4) & (x < e[0]) & (z > e[2] - 6) & (z < 3)
    x, z = x[~inside], z[~inside]
    put(np.stack([x, gy(x, z), z], 1)[(x < 11.8)], 1)
    put(np.stack([x, gy(x, z), z], 1)[(x >= 11.8)], 2)
    x, z = (q.ravel() for q in np.meshgrid(np.arange(deck[0], deck[1], 0.03), np.arange(deck[2], deck[3], 0.03)))
    put(np.stack([x, np.full(len(x), dy), z], 1), 1)
    for t in treads:
        x, z = (q.ravel() for q in np.meshgrid(np.arange(t[0], t[1], 0.03), np.arange(t[2], t[3], 0.03)))
        put(np.stack([x, np.full(len(x), t[4]), z], 1), 1)
    trunks = []
    for x, z, lean, az, r in ((-12, 11, 0, 0, 0.12), (-6, 12, 8, 40, 0.2), (0, 12, 12, 200, 0.15), (7, 11, 3, 100, 0.25), (8, -8, 5, 300, 0.18), (-11, -9, 0, 0, 0.1)):
        d = np.array([math.tan(math.radians(lean)) * math.sin(math.radians(az)), 1, math.tan(math.radians(lean)) * math.cos(math.radians(az))])
        trunks.append(dict(foot=np.array([x, gy(x, z), z], float), d=d, r=r, R=2.4))
    trunks.append(dict(foot=np.array([6.0, float(gy(6, 6)), 6.0]), d=np.array([0, 1.0, 0]), r=0.12, R=0))        # the pole
    for t in trunks:
        h, w = (q.ravel() for q in np.meshgrid(np.arange(0.05, 4.2 if t["R"] else 1.52, 0.03), np.arange(0, 2 * np.pi, 0.03 / t["r"])))
        put(t["foot"] + h[:, None] * t["d"] + t["r"] * np.stack([np.cos(w), 0 * w, np.sin(w)], 1), 1)
    bits_ = []                                                                      # the crowns: 60 pieces each, out to R
    for t in trunks[:-1]:
        for _ in range(90):
            a, h, r = rng.uniform(0, 2 * np.pi), rng.uniform(2.5, 8), t["R"] * math.sqrt(rng.uniform(0.02, 1))
            c = t["foot"] + min(h, 4.2) * t["d"] + [0, max(0, h - 4.2), 0] + [r * math.cos(a), 0, r * math.sin(a)]
            bits_.append(c)
            put(c + rng.normal(0, 0.04, (25, 3)), 1)
    pole = trunks[-1]["foot"]
    top = np.stack([np.full(400, pole[0]), pole[1] + np.linspace(1.53, 4, 400), np.full(400, pole[2])], 1)
    matched = np.concatenate([s["low"] + u[:, None] * s["a"] + v[:, None] * [0, 1, 0] + rng.normal(0, 0.012, (300, 1)) * s["n"] for s in S for u, v in [(rng.uniform(0, s["L"], 300), rng.uniform(0.8, s["H"], 300))]])
    cams = np.concatenate([np.stack([9.0 * np.cos(q), 1.6 + gy(9.0 * np.cos(q), 11.0 * np.sin(q)), 11.0 * np.sin(q)], 1) for q in [np.linspace(0, 2 * np.pi, 400)]])
    cams = np.concatenate([cams, np.stack([np.linspace(-8, 6, 60), np.full(60, 1.6), np.full(60, 6.5)], 1)])
    P, src_ = np.concatenate(pts), np.concatenate(src)
    grey = lambda n: np.full((n, 3), 128, np.uint8)
    L = [("The video, dense, locked", "ref", "", P[src_ == 1], grey((src_ == 1).sum()), None), ("Added by another walk (locked with the view locked2)", "ref", "", P[src_ == 2], grey((src_ == 2).sum()), None),
         ("The video, matched points", "ref", "", matched, grey(len(matched)), None), (VM.MADE_UP, "ref", "", top, grey(len(top)), None), ("The camera's path by the video", "path", "", cams, grey(len(cams)), None)]
    VR.write_view(os.path.join(work, "view.bin"), {"walk": "0", "made": "test"}, L)
    er = np.stack([rng.uniform(2, 3, 9000), np.zeros(9000), rng.uniform(6, 7, 9000)], 1)               # a square of lawn the owner rubbed out by mistake
    er[:, 1] = gy(er[:, 0], er[:, 2])
    json.dump({"v": 1, "made": "x", "n": len(er), "cm": __import__("base64").b64encode(np.round(er * 100).astype("<i4").tobytes()).decode()}, open(os.path.join(work, "erased.json"), "w"))
    return dict(S=S, ghost=ghost, gy=gy, deck=deck, dy=dy, treads=treads, trunks=trunks, bits=bits_, relief=relief, house=(-4, e[0], e[2] - 6, 3), screen=screen, gutter=g, faults=faults, rng=rng)


def made_up_passes(work, Y):
    """What tune_witness.py would write for that yard: three passes a capture, each an inch off as a whole, the second
    capture with 0.6 in less snow; and the air."""
    rng = Y["rng"]
    F, T = dict(np.load(os.path.join(work, "faces.npz"))), dict(np.load(os.path.join(work, "trunks.npz")))
    sheets = Y["S"] + Y["ghost"]
    gut, over = Y["gutter"]
    for c, cap in enumerate(("locked", "second")):
        put = rng.normal(0, 1.0, (4, 3)) * [1.0 * IN, 0.6 * IN, 1.0 * IN]                # each pass's cameras, off as a whole
        rows = []
        for f in range(len(F["nu"])):
            ia, iu = (q.ravel() for q in np.meshgrid(np.arange(F["nu"][f]), np.arange(F["nv"][f]), indexing="ij"))
            cen = place_of(F, f, (ia + 0.5) * SQ, (iu + 0.5) * SQ)
            n = F["normal"][f]
            for p in range(3):
                best, past = np.full(len(ia), -9.0), np.zeros(len(ia))
                for s in sheets:
                    if s["n"] @ n < 0.3 or not s.get("who", lambda c, p: True)(c, p):
                        continue
                    t = ((s["low"] - cen) @ s["n"]) / (n @ s["n"])                      # along the face's own normal to that sheet
                    X = cen + t[:, None] * n - s["low"]
                    u, v = X @ s["a"], X[:, 1]
                    r = Y["relief"](s, u, v)
                    o = t + np.nan_to_num(r)
                    k = (u > 0) & (u < s["L"]) & (v > 0) & (v < s["H"]) & (o < 0.6) & (o > best)
                    best = np.where(k, o, best)
                    past = np.where(k, np.where(np.isnan(r), 0.9, 0.4 if s["what"] == "screen" and Y["faults"] else 0.0), past)
                    best = np.where(k & np.isnan(r), -9.0, best)
                if F["role"][f] == 1:
                    X = cen - gut["low"] - over * gut["n"]
                    best, past = -(X @ gut["n"]), np.zeros(len(ia))
                there = (cen[:, 1] > Y["gy"](cen[:, 0], cen[:, 2]) + 0.05) & (rng.random(len(ia)) < 0.93)
                off = np.where(np.abs(best) < 0.6, best + put[p] @ n + rng.normal(0, 0.4 * IN, len(ia)), np.nan)
                past = np.where(np.isnan(off), 0.9, past)
                k = there
                z = np.full(int(k.sum()), 0.0)
                rows.append(np.stack([z + f, ia[k], iu[k], z + p, off[k], z + 40, z + 0.02, z + 5, z + 0.8, z, past[k], z + 0.05, z + 100 + 200 * p + 10 * c, z], 1))
        X = np.concatenate(rows)
        np.savez(os.path.join(work, f"passes-faces-{cap}.npz"), **{k: X[:, i].astype(int) if k in ("face", "ia", "iu", "pas", "n") else X[:, i] > 0.5 if k == "weak" else X[:, i] for i, k in enumerate(("face", "ia", "iu", "pas", "off", "n", "iqr", "rng", "inc", "before", "beyond", "unsaid", "t", "weak"))})
        # the ground
        ix, iz = (q.ravel() for q in np.meshgrid(np.arange(-44, 45), np.arange(-42, 43)))
        x, z = (ix + 0.5) * SQ, (iz + 0.5) * SQ
        h, d, tr = Y["house"], Y["deck"], np.full(len(x), np.nan)
        lawn = np.where((x > h[0]) & (x < h[1]) & (z > h[2]) & (z < h[3]), np.nan, Y["gy"](x, z))
        onto = np.where((x > d[0]) & (x < d[1]) & (z > d[2]) & (z < d[3]), Y["dy"], np.nan)
        for t in Y["treads"]:
            tr = np.where((x > t[0]) & (x < t[1]) & (z > t[2]) & (z < t[3]), t[4], tr)
        G = []
        for p in range(3):
            for v, share in ((np.where(np.isfinite(tr), np.nan, lawn), np.where(np.isfinite(onto), 0.5, 0.9)), (onto, 0.9), (tr, 0.9)):
                k = np.isfinite(v) & (rng.random(len(x)) < share)
                sh = rng.normal(0, 0.35 * IN, int(k.sum()))
                G.append(np.stack([ix[k], iz[k], np.full(int(k.sum()), p), v[k] + sh + put[p][1] - 0.6 * IN * c, v[k] + sh - 0.6 * IN * c + np.median(put[:3, 1]), np.full(int(k.sum()), 100.0 + 200 * p)], 1))
        G = np.concatenate(G)
        tiles = np.unique(np.stack([G[:, 0] // 15, G[:, 1] // 15, G[:, 2]], 1), axis=0)
        np.savez(os.path.join(work, f"passes-ground-{cap}.npz"), ix=G[:, 0].astype(int), iz=G[:, 1].astype(int), pas=G[:, 2].astype(int), y=G[:, 3], ys=G[:, 4], t=G[:, 5], level=np.zeros(len(G), int),
                 tile_ix=tiles[:, 0].astype(int), tile_iz=tiles[:, 1].astype(int), tile_pas=tiles[:, 2].astype(int), tile_off=put[tiles[:, 2].astype(int), 1] - np.median(put[:3, 1]))
        # the trunks
        X = []
        for t in range(len(T["r"])):
            true = min(Y["trunks"], key=lambda q: np.hypot(*(q["foot"] - T["foot"][t])[[0, 2]]))
            for s in range(int((T["hi"][t] - T["lo"][t]) / 0.254 + 0.05) if np.hypot(*(true["foot"] + true["d"] * 1.5 - T["foot"][t] - T["axis"][t] * 1.5)[[0, 2]]) < 0.4 else 0):
                y = T["lo"][t] + (s + 0.5) * 0.254
                for p in range(3):
                    az = 80.0 * p + 30 * c
                    m = true["foot"] + true["d"] * y + put[p] + rng.normal(0, 0.3 * IN, 3)
                    X.append((t, s, p, m[0], T["foot"][t][1] + y, m[2], true["r"] + rng.normal(0, 0.004), az, 100 + 200 * p))
        X = np.array(X).reshape(-1, 9)
        np.savez(os.path.join(work, f"passes-trunks-{cap}.npz"), **{k: X[:, i].astype(int) if i < 3 else X[:, i] for i, k in enumerate(("trunk", "slice", "pas", "x", "y", "z", "r", "az", "t"))})
        # the air: seen through everywhere over the ground but in things
        o = np.array([-16.0, -1.6, -15.0])
        A = np.full((320, 110, 300), 3, np.uint8)
        H = np.zeros_like(A)
        cx, cy, cz = (o[i] + (np.arange(A.shape[i]) + 0.5) * 0.1 for i in range(3))
        gg = Y["gy"](cx[:, None], cz[None])
        A[np.broadcast_to(cy[None, :, None] < gg[:, None], A.shape)] = 0
        H[np.abs(cy[None, :, None] - gg[:, None]) < 0.05] = 3
        A[np.ix_((cx > h[0]) & (cx < h[1]), cy < 3, (cz > h[2]) & (cz < h[3]))] = 0

        def solid(P):
            i = np.floor((P - o) / 0.1).astype(int)
            i = i[((i >= 0) & (i < A.shape)).all(1)]
            H[tuple(i.T)], A[tuple(i.T)] = 3, 0
        for s in Y["S"]:
            u, v = (q.ravel() for q in np.meshgrid(np.arange(0, s["L"], 0.05), np.arange(0, s["H"], 0.05)))
            solid(s["low"] + u[:, None] * s["a"] + v[:, None] * [0, 1, 0])
        u, v = (q.ravel() for q in np.meshgrid(np.arange(d[0], d[1], 0.05), np.arange(d[2], d[3], 0.05)))
        solid(np.stack([u, np.full(len(u), Y["dy"]), v], 1))
        for t in Y["trunks"]:
            solid(t["foot"] + np.arange(0, 4.2, 0.05)[:, None] * t["d"])
        for b in Y["bits"]:
            solid(b + rng.normal(0, 0.04, (25, 3)))
        A[:, cy > 7.5] = 0                                                              # nobody looked that high
        np.savez(os.path.join(work, f"air-{cap}.npz"), origin=o, cell=0.1, dims=np.array(A.shape), through=A, hit=H, unsaid=np.zeros_like(A), lines=A, said=np.array(json.dumps({"need": 2})))


def small_checks(work):
    """The checker's own cases (2026-12-23), each a fault found in the first form of this file: no yard, only tables."""
    rng = np.random.default_rng(11)
    os.makedirs(work, exist_ok=True)
    # 1. the captures' differences say the errors are right, or 1.6 times too small: and no more than that
    n = 4000
    for k in (1.0, 1.6):
        f, _ = calibrate("made-up differences", rng.normal(0, k * IN, n), np.full(n, IN / 2), np.zeros(n, int))
        assert abs(f - k) < 0.08, f"errors {k} times too small multiplied by {f:.2f}"
    # 2. squares picked for reading sure are as sure as they say: 400 places of 4 passes, 2 in off each
    v = rng.normal(0, 2 * IN, (400, 4))
    s, c = gspread(v.ravel(), np.repeat(np.arange(400), 4), 400)
    raw, e, off = s / 2, steadied(s, c) / 2, np.abs(np.median(v, 1))
    pick = np.argsort(raw)[:100]
    assert np.mean(off[pick] < 2 * raw[pick]) < 0.7 < 0.85 < np.mean(off[pick] < 2 * e[pick]), "a lucky spread is believed"
    # 3. a flat wall whose two halves two passes saw 3 in apart does not bend; a wall 4 in stepped does
    cu, cv = (q.ravel() for q in np.meshgrid(np.arange(16), np.arange(6), indexing="ij"))
    R = []
    for p, (a, b, o) in enumerate(((0, 9, 3.0), (7, 16, -3.0), (0, 16, 0.5), (0, 16, -0.5))):
        k = (cu >= a) & (cu < b)
        R.append(np.stack([cu[k] * 6 + cv[k], np.full(k.sum(), p % 2), np.full(k.sum(), p), o * IN + rng.normal(0, 0.2 * IN, k.sum())], 1))
    R = np.concatenate(R)
    cell, cap, pid = (R[:, i].astype(int) for i in range(3))
    y = gmedian(shape_of(R[:, 3], cell, cap, pid, 96), cu, 16)
    assert np.ptp(y) < 0.4 * IN and abs(np.median(y)) < 0.5 * IN and np.ptp(gmedian(two_captures(R[:, 3], cell, cap, 96)[0], cu, 16)) > IN, f"passes that saw half a wall bend it by {np.ptp(y) / IN:.1f} in"
    assert abs(np.ptp(gmedian(shape_of(R[:, 3] + (cell // 6 >= 10) * 4 * IN, cell, cap, pid, 96), cu, 16)) - 4 * IN) < 0.5 * IN, "a real step is taken for the passes'"
    # 4. a chimney 10 in before a wall, nothing drawn behind it, one pass of six resting between the two: both judge
    F = dict(centre=np.array([[0, 1.2, 0], [0, 1.2, 0.25]]), normal=np.array([[0, 0, 1.0]] * 2), along=np.array([[1.0, 0, 0]] * 2), up=np.array([[0, 1.0, 0]] * 2),
             half_l=np.array([10, 2]) * SQ, half_h=np.array([4, 4]) * SQ, nu=np.array([20, 4]), nv=np.array([8, 8]), role=np.zeros(2, int), parent=np.full(2, -1), src=np.ones(2, int))
    a, b = (q.ravel() for q in np.meshgrid(np.arange(20), np.arange(8), indexing="ij"))
    hid = (a >= 8) & (a < 12)
    c, d = (q.ravel() for q in np.meshgrid(np.arange(4), np.arange(8), indexing="ij"))
    K = dict(face=np.r_[np.zeros((~hid).sum(), int), np.ones(32, int)], cu=np.r_[a[~hid], c], cv=np.r_[b[~hid], d], d=np.zeros((~hid).sum() + 32))
    T = []
    for p in range(6):
        o = rng.normal(0, 0.5 * IN)
        T += [np.stack([0 * a, a, b, 0 * a + p % 2, np.where(hid, 0.09 if p == 0 else 0.25, 0) + o + rng.normal(0, 0.2 * IN, len(a)), 0 * a + 100 * p], 1), np.stack([0 * c + 1, c, d, 0 * c + p % 2, o + rng.normal(0, 0.2 * IN, len(c)), 0 * c + 100 * p], 1)]
    T = np.concatenate(T)
    R = dict(face=T[:, 0].astype(int), ia=T[:, 1].astype(int), iu=T[:, 2].astype(int), cap=T[:, 3].astype(int), off=T[:, 4], t=T[:, 5], weak=np.zeros(len(T), bool), before=np.zeros(len(T)), beyond=np.zeros(len(T)), unsaid=np.zeros(len(T)))
    W, C, _ = wall_elements(F, K, R, Air([]), None, np.zeros((0, 3), np.int32))
    m = C["face"] == 0
    assert len(W["nu"]) == 2 and (W["mark"] == OK).all() and not (C["state"][m & (C["cu"] >= 8) & (C["cu"] < 12)] == FACE).any(), f"a chimney and the wall behind it: marks {W['mark']}"
    # 5. a terrace of 1,300 sq ft on its wall is ground; a deck with a skirt is not told; one with lawn seen under it is a deck; a
    # roof the cloud drew, with one stray square looked down on, is neither
    sq = lambda x0, x1, z0, z1, y: np.stack([*(q.ravel() for q in np.meshgrid(np.arange(x0, x1), np.arange(z0, z1), indexing="ij")), np.full((x1 - x0) * (z1 - z0), y)], 1)
    skirt, deck, terrace, roof = sq(5, 17, 5, 17, 0.6), sq(30, 42, 5, 17, 0.6), sq(0, 60, 40, 62, 0.9), sq(5, 25, 24, 39, 3.5)
    lawn = sq(0, 60, 0, 41, 0.0)
    lawn = lawn[~((lawn[:, 0] >= 5) & (lawn[:, 0] < 17) & (lawn[:, 1] >= 5) & (lawn[:, 1] < 17))]
    S = np.concatenate([lawn, skirt, deck, terrace])
    G = np.concatenate([np.c_[np.r_[S, roof[:1]], np.full(len(S) + 1, p % 2), np.full(len(S) + 1, 100.0 * p)] for p in range(4)])
    G = dict(ix=G[:, 0].astype(int), iz=G[:, 1].astype(int), y=G[:, 2] + rng.normal(0, 0.2 * IN, len(G)), cap=G[:, 3].astype(int), t=G[:, 4])
    A = np.concatenate([S, roof])
    L = dict(ix=A[:, 0].astype(int), iz=A[:, 1].astype(int), y=A[:, 2], n=np.full(len(A), 50), gx=np.zeros(len(A)), gz=np.zeros(len(A)), lo=A[:, 2], hi=A[:, 2], rough=np.zeros(len(A)), src=np.ones(len(A), int))
    o = np.lexsort((L["y"], L["iz"], L["ix"]))
    Q, _ = ground_elements(G, {k: v[o] for k, v in L.items()}, Air([]), np.zeros((0, 3), np.int32), np.zeros((0, 3)))
    is_ = lambda P: set(Q["kind"][np.isin(square_key(Q["ix"], Q["iz"]), square_key(P[:, 0], P[:, 1])) & (np.abs(Q["y"] - P[0, 2]) < 0.1)].tolist())
    assert is_(terrace) == {GROUND} and is_(lawn) == {GROUND} and is_(skirt) == {RAISED} and is_(deck) == {DECK} and is_(roof) == set(), f"terrace {is_(terrace)}, lawn {is_(lawn)}, skirted deck {is_(skirt)}, deck {is_(deck)}, roof {is_(roof)}"
    # 6. one pass of the locked walk 3 in high, two of the second capture right: its height is not laid under theirs
    P = sq(0, 30, 0, 30, 0.0)
    G = np.concatenate([np.c_[P[:, :2], np.full(900, 3 * IN if p == 0 else 0.0), np.full(900, int(p > 0)), np.full(900, 100.0 * p)] for p in range(3)])
    G = dict(ix=G[:, 0].astype(int), iz=G[:, 1].astype(int), y=G[:, 2] + rng.normal(0, 0.2 * IN, len(G)), cap=G[:, 3].astype(int), t=G[:, 4], tile_ix=np.repeat([0, 0, 1, 1], 2), tile_iz=np.repeat([0, 1, 0, 1], 2), tile_off=np.zeros(8), tile_cap=np.ones(8, int))
    G["y"][(G["ix"] >= 15) & (G["cap"] == 0)] -= 3 * IN                                   # (on half the lot that pass is right: so it is no snow)
    L = dict(ix=P[:, 0].astype(int), iz=P[:, 1].astype(int), y=P[:, 2], n=np.full(900, 50), gx=np.zeros(900), gz=np.zeros(900), lo=P[:, 2], hi=P[:, 2], rough=np.zeros(900), src=np.ones(900, int))
    Q, _ = ground_elements(G, L, Air([]), np.zeros((0, 3), np.int32), np.zeros((0, 3)))
    k = Q["ix"] < 15
    assert np.ptp([np.median(Q["y"][k]), np.median(Q["y"][~k])]) < 1.9 * IN, "one bad pass laid under what two good ones saw"
    # 7. a trunk whose slices the owner rubbed out judges nothing; two weakly tied passes 1 ft off have no say; an air grid that failed its own proof is not used
    S = dict(foot=np.array([[0.0, 0, 0], [9, 0, 0]]), axis=np.array([[0, 1.0, 0]] * 2), lo=np.full(2, 0.45), hi=np.full(2, 3.0), r=np.full(2, 0.15))
    t, s, p = (q.ravel() for q in np.meshgrid(np.arange(2), np.arange(8), np.arange(4), indexing="ij"))
    R = dict(trunk=t, slice=s, cap=p % 2, x=9.0 * t + rng.normal(0, 0.005, len(t)), y=0.45 + 0.254 * (s + 0.5), z=rng.normal(0, 0.005, len(t)), r=np.full(len(t), 0.15), az=90.0 * p, t=100.0 * p, rub=np.where((t == 1) & (s < 3), 0.5, 0.0))
    T, _ = trunk_elements(S, R, None)
    assert T["prov"].tolist() == [3, 7], "a trunk that was rubbed out"
    R = dict(R, rub=np.zeros(len(t)), weak=(t == 0) & (p >= 2), x=R["x"] + 0.3 * (p >= 2))
    T, _ = trunk_elements(S, R, None)
    assert abs(T["foot"][0][0]) < IN < abs(T["foot"][1][0] - 9) and T["p1"].tolist() == [1, 2], "the weakly tied stretch speaks beside two better passes"
    for wrong, lost, use in ((0.2, 5, 1), (2.0, 5, 0), (0.2, 60, 0)):
        np.savez(os.path.join(work, "air-locked.npz"), origin=np.zeros(3), cell=0.1, dims=np.array([4, 4, 4]), through=np.full((4, 4, 4), 3, np.uint8), hit=np.zeros((4, 4, 4), np.uint8), unsaid=np.zeros((4, 4, 4), np.uint8),
                 said=np.array(json.dumps(dict(need=2, false_empty_flat_pct=wrong, frames_left_out=lost, frames_told=100))))
        assert len(Air([os.path.join(work, "air-locked.npz")])) == use, "an air grid that calls walls empty is used"


def selftest():
    """Each check has a known answer; the faults are put in once and left out once."""
    import shutil
    import tempfile
    top = tempfile.mkdtemp()

    def refused(f, *a, **k):
        try:
            f(*a, **k)
        except Refused:
            return True
        return False
    try:
        small_checks(os.path.join(top, "small"))
        for faults in (True, False):
            work = os.path.join(top, "with" if faults else "without")
            Y = made_up_yard(work, faults)
            do_seeds(work, os.path.join(work, "view.bin"), [os.path.join(work, "erased.json")], [])
            made_up_passes(work, Y)
            do_make(work)
            C = Clean(os.path.join(work, "clean.npz"), box="lock box")
            F, c = C.T["f"], C.T["c"]
            near = lambda s, m: [f for f in np.flatnonzero(m) if F["normal"][f] @ s["n"] > 0.985 and abs(on_face(F, f, (s["low"] + s["a"] * s["L"] / 2 + [0, 1.6, 0])[None])[2][0]) < 0.15 and -0.3 < on_face(F, f, (s["low"] + s["a"] * s["L"] / 2 + [0, 1.6, 0])[None])[0][0] < 2 * F["half_l"][f] + 0.3]
            by = {s["what"]: near(s, F["mark"] == OK) for s in Y["S"]}
            for s in Y["S"]:
                if s["what"] == "screen" and faults:
                    continue
                assert by[s["what"]], f"no face found for the {s['what']} wall"
            az = lambda f: math.degrees(math.atan2(F["normal"][f][0], F["normal"][f][2]))
            a, b = by["south"][0], by["south end"][0]
            if faults:
                assert a != b and abs((az(b) - az(a)) - 4) < 0.8, f"the 4 deg bend: {az(b) - az(a):.2f}"
                u = on_face(F, a, (Y["S"][1]["low"])[None])[0][0]
                assert abs(u - 2 * F["half_l"][a]) < 0.75, "the bend is not where it is"
                assert by["north"][0] != by["north far"][0], "the 4 in step was not found"
                assert (F["mark"] == PHANTOM).sum() == 1 and (F["mark"] == SLATS).sum() == 1 and (F["mark"] == DOUBLE).sum() == 2, f"phantoms {(F['mark'] == PHANTOM).sum()}, slats {(F['mark'] == SLATS).sum()}, doubles {(F['mark'] == DOUBLE).sum()}"
            else:
                assert a == b and by["north"][0] == by["north far"][0], "a break where there is none"
                assert not np.isin(F["mark"], (PHANTOM, SLATS, DOUBLE)).any(), "a phantom, slats or a double where there is none"
            assert len(set(by["east"])) == 1, "shutters taken for a break"
            # the place comes from the passes (the middle of six, an inch off each), not from the cloud, 0.8 in behind
            for s in Y["S"]:
                for f in by[s["what"]][:1]:
                    d = -on_face(F, f, (s["low"] + s["a"] * s["L"] / 2 + [0, 1.6, 0])[None])[2][0]
                    assert abs(d) < 1.6 * IN and abs(d) < 3.2 * F["e_shared"][f], f"{s['what']} stands {d / IN:.2f} in off, said {F['e_shared'][f] / IN:.2f}"
            assert abs(np.median([-on_face(F, by[s["what"]][0], (s["low"] + s["a"] * s["L"] / 2 + [0, 1.6, 0])[None])[2][0] for s in Y["S"] if by[s["what"]]])) < 0.7 * IN
            assert F["normal"][by["fence front"][0]][2] > 0.9 and F["normal"][by["fence back"][0]][2] < -0.9, "the fence's two sides"
            east = by["east"][0]
            k = slice(C._cells[east], C._cells[east + 1])
            u, v = (c["cu"][k] + 0.5) * SQ + on_face(F, east, place_of(F, east, 0, 0)[None])[0][0], (c["cv"][k] + 0.5) * SQ + place_of(F, east, 0, 0)[1] + 0.4
            win, door = (np.abs(u - 2.1) < 0.3) & (v > 1.5) & (v < 2.3), (np.abs(u - 4.6) < 0.3) & (v > 0.6) & (v < 2.1)
            assert (c["state"][k][win | door] == NOJUDGE).mean() > 0.9, "a window or a door judges"
            assert (F["edge"][east][:2] == CORNER).all() and F["edge"][east][3] == GROUNDED, f"edges {F['edge'][east]}"
            assert F["edge"][a][2] == ROOFLINE
            E = C.T["e"]
            assert abs(E["over"][np.argmin(np.abs(E["over"] - 0.45))] - 0.45) < 1.6 * IN, f"the gutter's reach {E['over']}"
            # the ground
            G = C.T["g"]
            x, z = (G["ix"] + 0.5) * SQ, (G["iz"] + 0.5) * SQ
            d = Y["deck"]
            on = (x > d[0] + 0.3) & (x < d[1] - 0.3) & (z > d[2] + 0.3) & (z < d[3] - 0.3)
            assert (G["kind"][on & (G["y"] > Y["dy"] - 0.1)] == DECK).all() and (G["kind"][on & (G["y"] < Y["dy"] - 0.4)] == GROUND).all()
            bank = (x > 9.5) & (x < 11.5)
            assert (G["kind"][bank] == GROUND).mean() > 0.97 and G["step"][bank].mean() < 0.03, "the bank is not ground"
            t = (x < d[0]) & (x > d[0] - 0.65) & (z > -1.9) & (z < -0.9)
            t &= G["y"] > Y["gy"](x, z) + 0.15
            assert t.sum() >= 4 and (G["kind"][t] != GROUND).all(), "the stairs read as ground"
            s = np.flatnonzero(G["sure"])
            err = G["y"][s] - Y["gy"](x[s], z[s])
            err = err - np.median(err)
            assert len(s) > 500 and pct(np.abs(err), 95) < 1.2 * IN, f"sure squares {len(s)}, off by {inches(np.abs(err))}"
            rub = (x > 2.2) & (x < 2.8) & (z > 6.2) & (z < 6.8)
            assert (G["prov"][rub] == 7).all() and not (G["judges"][rub] > 0).any(), "what was rubbed out judges"
            assert abs(C.meta["snow_in"] + 0.6) < 1.3
            # trunks and crowns
            T = C.T["t"]
            for t in Y["trunks"]:
                j = np.argmin(np.hypot(*(T["foot"] - t["foot"])[:, [0, 2]].T))
                assert np.hypot(*(T["foot"][j] - t["foot"])[[0, 2]]) < 1.6 * IN, "a trunk is out of its place"
                assert np.degrees(np.arccos(T["dir"][j] @ t["d"] / np.linalg.norm(t["d"]))) < (1.0 if t["R"] else 3.0), "a trunk's lean"        # (the pole is 3 ft of post)
                assert T["pole"][j] == (t["R"] == 0)
            K = C.T["k"]
            i, o = np.isfinite(K["rin"]) & (K["band"] >= 1) & (K["band"] <= 4), np.isfinite(K["rout"]) & (K["band"] >= 1) & (K["band"] <= 4)
            assert (K["rin"][i] <= 2.4 + 0.65).mean() > 0.97 and (K["rout"][o & i] <= 2.4 + 0.95).mean() > 0.95, "the crowns' bounds"
            assert np.isfinite(K["rout"][i]).mean() > 0.8 and not np.isfinite(K["rout"][K["band"] >= 9]).any(), "a sure outside where nobody looked"
            # the reader refuses
            R = Clean(os.path.join(work, "clean.npz"))
            assert refused(R.of, "roof", "roof_slope") and refused(R.of, "wall", "ground_height") and refused(R.of, "roof", "roof_raw_depth") and refused(Clean, os.path.join(work, "clean.npz"), box="please")
            shut = np.flatnonzero((F["fold"] == LOCK) & ((F["judges"] & BIT["wall_place"]) > 0))
            assert not (R.of("wall", "wall_place")["fold"] == LOCK).any() and (not len(shut) or refused(R.need, "wall", shut[:1], "wall_place")) and not (len(shut) and refused(C.need, "wall", shut[:1], "wall_place"))
            weak = np.flatnonzero((F["judges"] & BIT["wall_place"]) == 0)
            assert not len(weak) or refused(C.need, "wall", weak[:1], "wall_place")
            # sight lines: at the east wall's face from 13 ft; a place 3 in before it reads +3; one an inch proud on a shutter reads 0
            Q = place_of(F, east, [0.6, 3.6], [2.0, 2.0])
            o = Q + 4 * F["normal"][east]
            h = C.wall_hits(o, Q - o)
            assert (h["face"] == east).all() and h["ok"].all() and np.allclose(h["t"], 1, atol=0.02)
            assert np.allclose(C.wall_error(h["face"], h["cell"], Q + 3 * IN * F["normal"][east]) / IN, 3, atol=0.05)
            g = C.ground_at(np.array([[2.0, Y["gy"](2.0, 5.0) + 4 * IN, 5.0], [-7.0, Y["dy"] + 1 * IN, -1.0]]), "level_height")
            assert abs(g["err"][0] / IN - 4) < 1.8 and abs(g["err"][1] / IN - 1) < 1.8 and list(g["kind"]) == [GROUND, DECK], str(g)
            q = Y["trunks"][0]["foot"]
            say_ = C.crown_at(np.array([q + [0.7, 4, 0.1], q + [0.1, 4, -4.2]]))["say"]
            assert say_[1] == 2 and say_[0] != 2
            assert C.silent(np.array([[6.0, 3.0, 6.3], [6.0, 0.5, 6.3], [2.5, Y["gy"](2.5, 6.5), 6.5]])).tolist() == [True, False, True]
            # a tape from the house to the fence, tapped on the cloud (0.8 in behind the wall): moved onto the faces it reads true
            json.dump({"tapes": [{"w": 1, "a": [-3.5, 1.5, 2.98], "b": [-5.0, 1.2, 8.90], "tape": float(np.linalg.norm([1.5, 0.3, 5.90])), "note": "x"}]}, open(os.path.join(work, "tapes.json"), "w"))
            t = read_tapes(os.path.join(work, "clean.npz"), os.path.join(work, "tapes.json"))
            assert "(2 ends" in t[0] and abs(float(t[0].split("->")[1].split("(")[0])) < 1.6, t
            # roofs: a gable of 6 in 12 whose eaves stand at the gutter; put a foot high, it is not to be used
            for lift in (0.0, 0.30):
                rng = np.random.default_rng(1)
                n = 900
                X, Z = rng.uniform(-4.6, 4.5, n), rng.uniform(-3.5, 3.45, n)
                yr = Y["S"][0]["low"][1] + 3.05 + 0.5 * (3.45 - np.abs(Z + 0.02)) + lift
                pts = np.stack([X, -Z, yr + rng.normal(0, 0.02, n), 0 * X, 0 * X + 1, 0 * X + 1], 1).astype("<f4")
                pts.tofile(os.path.join(work, "sky.bin"))
                json.dump({"M": [1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1], "ok": True, "sd": {"shift_m": 0.1, "height_m": 0.03}}, open(os.path.join(work, "map.json"), "w"))
                do_roofs(work, os.path.join(work, "map.json"), os.path.join(work, "sky.bin"))
                C = Clean(os.path.join(work, "clean.npz"), box="lock box")
                r = C.T["r"]
                assert len(r["rms"]) == 2 and np.allclose(np.hypot(r["normal"][:, 0], r["normal"][:, 2]) / r["normal"][:, 1], 0.5, atol=0.03), "the roof's two slopes"
                s = np.nanargmin(np.abs(r["gutter"]))
                assert abs(r["gutter"][s] - lift) < 0.10 and ((r["judges"][s] > 0) == (lift == 0)), f"the roof over its gutter {r['gutter']}"
            assert C.roof_hits(np.array([[1.0, 9, 1.0]]), np.array([[0.0, -1, 0]]))["roof"][0] >= 0
            do_page(work, "test1", "0", work)
            hdr, layers, pos, _ = VM.read_view(os.path.join(work, "reference-test1.bin"))
            assert any("not seen by the video" in l["name"] for l in layers) and any(l["kind"] == "path" for l in layers) and len(pos) == hdr["n"]
        print("tune_clean: ok")
        return 0
    finally:
        shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
