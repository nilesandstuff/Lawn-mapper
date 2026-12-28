"""
THE BLIND LOOK FOR TREE TRUNKS (core session, 2026-12-28; docs/TWIN-TUNING.md 6.83 (4) STEP 2, whose rule is frozen: no number of it is a word here.)

trunk_probe.py asked the phone's depth where a trunk is KNOWN to stand. Here nobody says where: in each walk by itself the same question (something AT THAT DISTANCE on the middle of the stem, and
both its sides seen farther) is asked everywhere, 3 in by 3 in; and each thing so found is then asked of every OTHER walk, by the probe's own question, as if it were a known place.

    python -I scan/tools/trunk_blind.py run <out.json> --walk <raw> <photos> <mended grids | -> [--walk ..].. [--twin <clean.npz> <twin-map.json>] [--draw <folder> <run>] [--why <counts.json> [--tapped <raw> <photos> <mended grids | ->]]
    python -I scan/tools/trunk_blind.py --selftest [table]          (table: the made-up woods, line by line; some minutes)

  --walk   as trunk_probe.py has it. A walk without grids in their pictures' own frame is VOID: not asked, and never "nothing found"
  --twin   the clean twin's uprights, told beside and in no rule. What the twin lacks is NOT KNOWN, never false
  --draw   <folder>/<walk>/edgelook-trunks.json: a walk's finds on its own photos, PRIVATE, in the shape edges.html reads (edges_look.py write)
  --why    after all that, which it does not touch: at which step of this look each upright KNOWN to stand is lost (trunk_why.py). --tapped, for that alone: the walk whose trunks the owner tapped
Reads no lidar. Drops nothing: what stands by a wall, a deck or a fence is told apart. No map and no live step reads any of it. The log: counts, shares, inches. The out file holds places: private.

HOW THE RULE WAS READ WHERE IT CAN BE READ IN TWO WAYS (the harder way to pass is taken, but for LOOKED THROUGH):
  - LAID TOGETHER: a walk's photos in runs of 3 s at most, none over a loss of tracking, by the phone's own path between them; the run is put on the map as a whole, by its middle photo.
  - A PHOTO SHOWS a place when its run shows stem and both sides (the probe's shares, half and more) and the photo itself has the stem: 3 cells or more on it, half of them at its distance.
  - COULD SEE IT: the probe's own word for a photo that counts, so also one that has no depth there at all.
  - A FIND: in one of the two distances and for one thickness, 4 photos show it, a third of those that could, and each side is told by 4 of them. Two finds of a walk stand 2 ft apart or more: the one that more photos show stays.
  - BY A WALL: within 2 ft of a 6 in square where 3 photos or more of one walk, ANY walk, and a third of its photos with depth there name most of it a building, a wall, a window, a deck or a fence, at any height up to 10 ft.
  - LOOKED THROUGH: not shown, and wherever within 12 in it is put, most of the photos with 3 cells or more on its line see 1 ft or more past it (the thinnest stem's line).
    This is the EASIER way to a GO: the question of (1) has the slide in it, so the slide is kept here. The third bar's word with no slide is printed beside it. Made-up walks laid 18 in apart: GO by the
    one, BETWEEN by the other; laid well, both say GO.
  - A PLACE is finds of any walks within 2 ft of one another. It has one vote: the middle over the walks that could be asked (the mean).
  - MOVED PLACES, 5 ft off, eight ways, asked alike. As fair as the find: the finding walk had 4 photos or more that could see it there too, from the same distance; free of walls where the find is; and
    2 ft clear of the finding walk's OWN finds. What ANOTHER walk found there is not taken out: that would make the moved places empty by hand.
  - A SHRUB passes the rule as a trunk does (made-up woods of 80 shrubs and no trunk say GO). The rule is not changed for it: the three bars are told once more of the finds that go on up past 4 ft
    alone, in no rule. A SHRUB OR A HEDGE OVER 4 FT PASSES THAT TOO (3 of 5 made-up woods of tall shrubs say GO twice), so neither word is a gate: no finder is written before the owner has looked at
    the drawn finds. The shares by thickness are printed as a hint, no more.
  - TRUNKS.PY DOES AS WELL when its own word by the same three bars is GO, as it is or without its "standing free", and, where the blind look says GO, the middle walk has as many finds of it or more.
  - THE MIDDLE WALK of an even number: the poorer of the two in the middle.
  - A WORD on shares needs the places (2) asks for: 6 for a GO, 8 for a STOP. No moved place looked through: no word on that.
"""
import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402
import eaves as EV  # noqa: E402
import photo_ties as PT  # noqa: E402
import trunk_probe as T  # noqa: E402

FT, IN, NX, NY, HALF, FAR, CLEAR = T.FT, T.IN, T.NX, T.NY, T.HALF, T.FAR, T.CLEAR
STEP, RUN, NEAR, NODE = 3 * IN, 3., 13 * FT, FT          # places every 3 in; 3 s; 13 ft; the ground asked a foot apart
PASS = 40.                                               # s between two passes of one walk
NAMES = {**EV.OVER, "deck": 6, "pergola": 6, "other open": 6, "stairs": 6}      # 1 building, 2 plant or tree, 3 fence, 4 sky, 5 ground, 6 deck
SAID = {1: "a building", 2: "a plant or a tree", 3: "a fence", 4: "sky", 5: "the ground", 6: "a deck", 0: "no name"}
WALLS = (1, 3, 6)
say, pc = T.say, lambda x: "none asked" if x is None or math.isnan(x) else f"{100 * x:.0f}%"


# ---------------------------------------------------------------- one photo at many places

@njit(cache=False)
def cells_at(a, y, ta, ty, tf, d, b, lo, hi, cell, half, out):
    """trunk_probe.near and .ask's counts for one photo at many places at once. a, y: bearing (sorted) and slope of every cell; ta, ty, tf: of the told ones, and their flat distance; d, b: how far each
    place is, and its bearing; lo, hi: the slopes the stem lies between. out (n, 25): 0 not in the picture / 1 counts / 2 something in the way; for each thickness cells on the stem, at its distance,
    on the left, of them farther, on the right, of them farther"""
    IN12, OUT, PAST, STEM, BEY, HID = 12 * .0254, 14 * .0254, 4 * .0254, 8 * .0254, .3048, 2 * .3048; reach = half[-1] + OUT; m = len(half)
    for i in range(len(d)):
        D, B = d[i], b[i]; h = (.5 * D * cell + .005) / D; k = 0
        for j in range(np.searchsorted(a, B - h), len(a)):
            if a[j] >= B + h:
                break
            if abs(a[j] - B) < h and lo[i] < y[j] < hi[i]:
                k += 1
                if k == 3:
                    break
        if k < 3:
            continue
        k = 0; w = 1.1 / D
        for j in range(np.searchsorted(a, B - w), len(a)):
            if a[j] >= B + w or k == 12:
                break
            k += lo[i] < y[j] < hi[i]
        if k < 12:
            continue
        t = n = 0; w = reach / D; on = .5 * D * cell + .005
        for j in range(np.searchsorted(ta, B - w), len(ta)):
            x = (ta[j] - B) * D
            if x >= reach:
                break
            if not lo[i] < ty[j] < hi[i]:
                continue
            e = tf[j] - D
            if abs(x) < IN12:
                t += 1; n += e < -HID
            for r in range(m):
                q, v = half[r], 1 + 6 * r
                if abs(x) < max(.7 * q, on):
                    out[i, v] += 1; out[i, v + 1] += abs(e + q) < STEM
                if -q - OUT < x < -q - PAST:
                    out[i, v + 2] += 1; out[i, v + 3] += e > BEY
                elif q + PAST < x < q + OUT:
                    out[i, v + 4] += 1; out[i, v + 5] += e > BEY
        out[i, 0] = 2 if t and 2 * n > t else 1


def ready(q):
    """A photo's cells by their bearing from its middle, for cells_at"""
    a, y, F = q["az"].ravel(), q["up"].ravel(), q["F"].ravel(); m = math.atan2(np.sin(a).mean(), np.cos(a).mean()); a = T.wrap(a - m); o = np.argsort(a); t = o[F[o] > 0]; return dict(mid=m, a=a[o], y=y[o], ta=a[t], ty=y[t], tf=F[t].astype(float), wide=float(np.abs(a).max()))


def at_places(q, P, Z):
    """One photo at the places P (n, 2) on ground Z -> (n, 25) as cells_at has it, how far each is, which it passed within 20 ft with no ground known there, and which it passed at all"""
    q["k"] = k = ready(q) if q.get("k") is None else q["k"]; v = P - q["c"][:2]; d = np.hypot(v[:, 0], v[:, 1]); b = T.wrap(np.arctan2(v[:, 0], v[:, 1]) - k["mid"]); out = np.zeros((len(P), 1 + 6 * len(HALF)), np.int32); by = i = (d > .6) & (d < FAR) & (np.abs(b) < k["wide"] + .02); bare = i & ~np.isfinite(Z); i = np.flatnonzero(i & ~bare)
    if len(i):
        s = np.zeros((len(i), out.shape[1]), np.int32); u = (Z[i] - q["c"][2]); cells_at(k["a"], k["y"], k["ta"], k["ty"], k["tf"], d[i], b[i], (T.LOW + u) / d[i], (T.HIGH + u) / d[i], q["cell"], HALF, s); out[i] = s
    return out, d, bare, by


def runs(r):
    """A walk's photos in runs of 3 s, each put on the map as one piece by its middle photo; between them the phone's own path. -> [photos], (their numbers in r["G"])"""
    G, W = r["G"], r["W"]; t = np.array([W["t"][q["i"]] for q in G]); part = np.searchsorted(np.sort(W["bounds"]), t); o = np.argsort(t); groups = []
    for j in o:
        if groups and part[groups[-1][0]] == part[j] and t[j] - t[groups[-1][0]] <= RUN:
            groups[-1].append(int(j))
        else:
            groups.append([int(j)])
    out = []
    for g in groups:
        m = G[g[len(g) // 2]]["i"]; L = []
        for j in g:
            q = G[j]; i = q["i"]; v = W["C"][i] - W["C"][m]; c = W["place"][m] + W["size"][m] * np.r_[PT.spin(v[:2], W["turn"][m]), v[2]]; s = W["size"][m] / W["size"][i]; L.append(dict(q, c=c, az=T.wrap(q["az"] - (W["turn"][m] - W["turn"][i])), F=q["F"] * s, k=None))
        out.append((L, g))
    return out


def together(S, skip="", steps=None):
    """One run's photos together at the places: S (rows, 25), place: which place each row is of -> for each row and thickness: does this photo show it, does it tell the left side, the right.
    skip: a step of SKIPS left out (trunk_why.py, which only counts; the look itself leaves none out). steps: a list, to be given what each photo still had, thickness by thickness, after each step"""
    S, place = S; _, u = np.unique(place, return_inverse=True); n = u.max() + 1; on, shows, sides = np.ones((n, len(HALF)), bool), [], []; least = 1 if skip == "depth" else 3; led = [[], [], []]

    def share(part, of, r, what):
        k = of >= least; c = np.bincount(u[k], minlength=n); ok = (c > 0) & (np.bincount(u[k], part[k] / of[k], n) >= .5 * np.maximum(c, 1))
        if skip != what:
            on[:, r] &= ok | (c == 0) if skip == "untold" and what == "sides" else ok
        return k, c > 0, ok
    for r in range(len(HALF)):
        k, at, l, lf, g, gf = S[:, 1 + 6 * r:7 + 6 * r].T; own, _, stem = share(at, k, r, "stem"); told = own; own = own & (2 * at >= k) if skip != "stem" else own; (a, a0, _), (b, b0, _) = share(lf, l, r, "sides"), share(gf, g, r, "sides"); s = on[u, r]; shows.append(own & s); sides.append((a & s, b & s))
        for v, x in zip(led, (told, own, own & (stem & a0 & b0)[u])):
            v.append(x)
    if steps is not None:
        steps += [np.stack(v, 1) for v in led + [shows]]
    out = [np.stack(shows, 1), np.stack([v[0] for v in sides], 1), np.stack([v[1] for v in sides], 1)]; return tuple(np.repeat(v.any(1)[:, None], len(HALF), 1) for v in out) if skip == "width" else tuple(out)


# ---------------------------------------------------------------- a walk by itself

def yard(walks):
    """One lattice for all the walks: 3 in, from 21 ft outside the outermost photo -> its corner, how many squares each way"""
    c = np.concatenate([[q["c"][:2] for q in r["G"]] for r in walks]); lo = c.min(0) - FAR - FT; n = np.ceil((c.max(0) + FAR + FT - lo) / STEP).astype(int); return lo, n


def ground_of(r, lo, n):
    """The walk's own ground (trunk_probe.py's, asked a foot apart where a photo is within 21 ft) at each square of the lattice; nan where it has none"""
    from scipy.spatial import cKDTree
    m = np.ceil(n * STEP / NODE).astype(int) + 1; X, Y = np.meshgrid(np.arange(m[0]), np.arange(m[1]), indexing="ij"); p = lo + NODE * np.stack([X, Y], -1).reshape(-1, 2); near = cKDTree(np.array([q["c"][:2] for q in r["G"]])).query(p)[0] < FAR + FT; z = np.full(len(p), np.nan)
    for i in np.flatnonzero(near):
        g = r["ground"](p[i]); z[i] = np.nan if g is None else g
    z = z.reshape(m); i, j = (np.round((np.arange(k) + .5) * STEP / NODE).astype(int) for k in n); return z[np.ix_(i, j)]


# the steps that trunk_why.py asks to have left out, one at a time; "" is the look itself, and nothing else here asks for another
SKIPS = ("", "hidden", "depth", "stem", "untold", "sides", "width", "band")


def gather(r, lo, n, Z, skips=("",), steps=False):
    """Every photo of a walk at every square of ground Z, laid together by runs -> for each of skips dict(show, left, right (squares, thicknesses, 2): the photos that show it and that tell each side, could
    (squares, 2): that could see each square from within 13 ft and from farther, told: of them with depth there; steps: how many photos were left after each step, by together); and lost (squares): photos that passed it where the walk has no ground"""
    size = int(n[0] * n[1]); K = len(HALF); u16 = lambda *k: np.zeros((size, *k), np.uint16); A = {k: dict(show=u16(K, 2), left=u16(K, 2), right=u16(K, 2), could=u16(2), told=u16(2)) for k in skips}; lost = u16()  # noqa: E731
    if steps:
        A[""].update(steps=u16(4, 2), frame=u16(2), passed=u16(), box=np.tile(np.float32([np.inf, np.inf, -np.inf, -np.inf]), (size, 1)))
    for L, _ in runs(r):
        rows = {k: [] for k in skips}
        for q in L:
            q["k"] = ready(q); c = (q["c"][:2] - lo) / STEP - .5; w = FAR / STEP; a, b = (np.arange(max(0, math.ceil(c[k] - w)), min(n[k], math.floor(c[k] + w) + 1)) for k in (0, 1)); X, Y = np.meshgrid(a, b, indexing="ij"); X, Y = X.ravel(), Y.ravel(); p = lo + STEP * (np.stack([X, Y], 1) + .5)
            S, d, bare, by = at_places(q, p, Z[X, Y]); at = X * n[1] + Y; lost[at[bare]] += 1; far = (d >= NEAR).astype(int)
            for s in skips:
                k = np.flatnonzero(S[:, 0] == 1 if s != "hidden" else S[:, 0] > 0); rows[s].append((S[k], at[k], far[k] if s != "band" else 0 * k))
            if steps:
                B = A[""]; B["passed"][at[by]] += 1; k = S[:, 0] > 0; np.add.at(B["frame"], (at[k], far[k]), 1); k = at[S[:, 0] == 1]; B["box"][k] = np.c_[np.minimum(B["box"][k, :2], q["c"][:2]), np.maximum(B["box"][k, 2:], q["c"][:2])]
        for skip, B in A.items():
            S, at, far = (np.concatenate(v) for v in zip(*rows[skip]))
            if not len(at):
                continue
            np.add.at(B["could"], (at, far), 1); np.add.at(B["told"], (at, far), S[:, 1 + 6] >= 3); led = [] if "steps" in B else None; s, a, b = together((S, at), skip, led)
            for M, v in ((B["show"], s), (B["left"], a), (B["right"], b)):
                i, k = np.nonzero(v); np.add.at(M, (at[i], k, far[i]), 1)
            for j, v in enumerate(led or []):
                i = np.flatnonzero(v.any(1)); np.add.at(B["steps"], (at[i], j, far[i]), 1)
    return A, lost


def hits(A, skip=""):
    """Which squares hold a find, by thickness and distance: 4 photos show it, each side is told by 4 of them, and they are a third of those that could see it"""
    least = T.LEAST if skip != "four" else 1; ok = A["show"] >= least
    if skip not in ("sides", "untold"):
        ok &= (A["left"] >= least) & (A["right"] >= least)
    return ok if skip == "third" else ok & (3 * A["show"] >= A["could"][:, None])


def seek(r, lo, n):
    """The stem and its two sides looked for everywhere by one walk -> its finds, best first: [dict(at, thick m, band, show, could, photos)]; could (nx, ny, 2): how many photos could see each square from within 13 ft and from farther"""
    Z = ground_of(r, lo, n); A, lost = gather(r, lo, n, Z); A = A[""]; r["loose"] = pick(hits(A, "third") & (3 * A["show"] >= A["told"][:, None]), A["show"], A["could"], lo, n); r["could"] = A["could"].reshape(*n, 2); r["Z"] = Z; r["held"], r["bare"] = int((A["could"] >= T.LEAST).any(1).sum()), int((lost >= T.LEAST).sum()); return pick(hits(A), A["show"], A["could"], lo, n)


def pick(hit, show, could, lo, n):
    """The squares that hold a find -> the finds, 2 ft apart or more: the square most photos show, moved to the middle of the hitting squares within 12 in"""
    i = np.flatnonzero(hit.any((1, 2)))
    if not len(i):
        return []
    v = np.where(hit[i], show[i], 0).reshape(len(i), -1); top, how = v.max(1), v.argmax(1); share = top / np.maximum(could[i, how % 2], 1); p = lo + STEP * (np.stack([i // n[1], i % n[1]], 1) + .5); out, free = [], np.ones(len(i), bool)
    for j in np.lexsort((-share, -top.astype(int))):
        if not free[j]:
            continue
        near = np.flatnonzero(free & (np.hypot(*(p - p[j]).T) <= 12 * IN)); w = top[near].astype(float) ** 2; m = (p[near] * w[:, None]).sum(0) / w.sum(); k = near[np.hypot(*(p[near] - m).T).argmin()]; free &= np.hypot(*(p - p[k]).T) >= CLEAR; free[k] = free[j] = False
        if all(np.hypot(*(p[k] - o["at"])) >= CLEAR for o in out):
            out.append(dict(at=p[k], thick=float(2 * HALF[how[k] // 2]), r=int(how[k] // 2), band=int(how[k] % 2), show=int(top[k]), could=int(could[i[k], how[k] % 2])))
    return out


def by_photo(r, P, Z):
    """Which photos of a walk could see these places, and which show them -> could (photos, places), show, and how far: the finder's own counts, photo by photo"""
    N = len(r["G"]); could, show, far = np.zeros((N, len(P)), bool), np.zeros((N, len(P), len(HALF)), bool), np.full((N, len(P)), np.nan)
    for L, g in runs(r) if len(P) else []:
        rows = []
        for q, j in zip(L, g):
            S, d, *_ = at_places(q, P, Z); k = np.flatnonzero(S[:, 0] == 1); could[j, k] = True; far[j, k] = d[k]; rows.append((S[k], k, np.full(len(k), j)))
        S, k, j = (np.concatenate(v) for v in zip(*rows))
        if len(k):
            show[j, k] = together((S, k))[0]
    return could, show, far


# ---------------------------------------------------------------- what stands beside: the names in the photos

def name(r, raw, photos, grids):
    """Each photo's names at its depth's cells: the yard labeller's, else the phone's own in the picture's frame. -> how many have the one, the other; and the share of all their cells that has any name.
    A photo without the labeller's own file is not the labeller's, and a grid that names nothing is no grid: either would hide that no wall can be told apart"""
    kinds, W, n, some = None, r["W"], [0, 0], []
    for d in (photos, raw):
        f = os.path.join(d, "yard-kinds.json")
        if kinds is None and os.path.exists(f):
            kinds = json.load(open(f)); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds
    for q in r["G"]:
        path, stem, left, *_ = W["jobs"][q["i"]]; own = path.rsplit(".", 1)[0]; g = EV.names_in(own, kinds, NAMES, {}) if kinds and os.path.exists(own + ".yk") else None; g = g if g is not None and g.any() else None; n[0] += g is not None
        if g is None and "sem" not in left:                # (an old walk's own labels lie where its depth did: the mended ones are wanted)
            g = EV.names_in(stem, None, NAMES, EV.OVER_PHONE); g = g if g is not None and g.any() else None; n[1] += g is not None
        q["lab"] = None if g is None else g[(T.CELLS[..., 1] * g.shape[0]).astype(int), (T.CELLS[..., 0] * g.shape[1]).astype(int)]; some.append(0. if g is None else (q["lab"] > 0).mean())
    return n, float(np.mean(some)) if some else 0.


def walls(walks, lo, n):
    """The 6 in squares that the photos name a building, a wall, a deck or a fence: 3 photos or more of one walk, and a third of those with depth there -> places (k, 2)"""
    m = np.ceil(n / 2).astype(int) + 1; out = []
    for r in walks:
        a, b = np.zeros(m[0] * m[1], np.int32), np.zeros(m[0] * m[1], np.int32)
        for q in r["G"]:
            t = (q["F"] > 0) & (q["F"] < FAR)
            if q.get("lab") is None or not t.any():
                continue
            F, z, w = q["F"][t], q["az"][t], np.isin(q["lab"][t], WALLS); p = q["c"][:2] + F[:, None] * np.stack([np.sin(z), np.cos(z)], 1); i = np.floor((p - lo) / (2 * STEP)).astype(int); in_ = ((i >= 0) & (i < m)).all(1); i, w, F, up = i[in_], w[in_], F[in_], q["up"][t][in_]
            g = r["Z"][tuple(np.minimum(2 * i, n - 1).T)]; high = q["c"][2] + F * up - np.where(np.isfinite(g), g, q["c"][2] - 5 * FT) > 10 * FT; i, w = i[~high], w[~high]; j, k = np.unique(i[:, 0] * m[1] + i[:, 1], return_inverse=True); a[j] += 1; b[j] += 2 * np.bincount(k, w, len(j)) >= np.bincount(k, minlength=len(j))
        k = np.flatnonzero((b >= 3) & (3 * b >= a)); out.append(lo + 2 * STEP * (np.stack([k // m[1], k % m[1]], 1) + .5))
    return np.concatenate(out) if out else np.zeros((0, 2))


def named(r, f, show):
    """What the photos that show a find name it: each by the most of its cells on the stem -> the code most say (0: they have no name for it, or no labels)"""
    v = []
    for j in np.flatnonzero(show):
        q = r["G"][j]; u = f["at"] - q["c"][:2]; d = math.hypot(*u); on = (np.abs(T.wrap(q["az"] - math.atan2(*u)) * d) < max(.35 * f["thick"], .5 * d * q["cell"] + .005)) & (np.abs(q["F"] - d + f["thick"] / 2) < T.STEM) & (q["F"] > 0)
        if q.get("lab") is not None and on.any():
            v.append(int(np.bincount(q["lab"][on]).argmax()))
    return int(np.bincount(v).argmax()) if v else 0


def upper(r, f):
    """Does what a find stands on go on up? Of the cells on its stem 4 to 6 ft over the ground, all the photos that could see it together: 1 most lie at its distance, -1 most see past it (a shrub is short), 0 too few told"""
    g = r["ground"](f["at"]); n = np.zeros(2, int)
    for q, az, F, d, b in T.near(r["G"], f["at"], g)[0] if g is not None else []:
        y = q["c"][2] - g + d * q["up"][b]; on = (F > 0) & (y > 4 * FT) & (np.abs(T.wrap(az - math.atan2(*(f["at"] - q["c"][:2]))) * d) < max(.35 * f["thick"], .5 * d * q["cell"] + .005)); n += (on & (np.abs(F - d + f["thick"] / 2) < T.STEM)).sum(), (on & (F - d > T.BEYOND)).sum()
    return 0 if n.sum() < 12 else 1 if n[0] >= n[1] else -1


# ---------------------------------------------------------------- asked of the other walks

def through(L, u):
    """Do most photos see past it, wherever within 12 in it is put? -> that, and the same at the place as given"""
    C = np.array([q["c"][:2] for q, *_ in L]); cell = np.array([q["cell"] for q, *_ in L]); n = len(L); p = np.repeat(np.arange(n), [len(q[1]) for q in L]); az, F = np.concatenate([q[1] for q in L]), np.concatenate([q[2] for q in L]); t = F > 0; p, az, F = p[t], az[t], F[t]; got = []
    for s in T.SLIDE:
        v = u + s - C; d = np.hypot(*v.T); on = np.abs(T.wrap(az - np.arctan2(*v.T)[p]) * d[p]) < np.maximum(.7 * HALF[0], .5 * d * cell + .005)[p]; k = np.bincount(p[on], minlength=n); ok = k >= 3; past = np.bincount(p[on], (F - d[p] > T.BEYOND)[on], n); got.append(np.mean(2 * past[ok] > k[ok]) if ok.sum() >= T.LEAST else math.nan)
    g = np.array(got); return bool(np.isfinite(g).any() and np.nanmin(g) > .5), bool(g[0] > .5)


def put(r, u):
    """trunk_probe.py's question at one place, and whether the walk looks through it -> dict, or why it was not asked"""
    a, L, hid, g = T.put(r["G"], u, r["ground"])
    if isinstance(a, str):
        return a
    s = (False, False) if a["shown"] else through(L, u); return a | dict(through=s[0], through_given=s[1], photos=len(L), near=float(np.median([q[3] for q in L])))


def moved(r, f, own, W, lo):
    """The eight places 5 ft off a find where the walk that found it looked as well as at the find"""
    out = []
    for v in T.ring(f["at"], T.AWAY, own):
        if v is not None:
            i = tuple(np.floor((v - lo) / STEP).astype(int)); out += [v] if all(0 <= k < m for k, m in zip(i, r["could"].shape)) and r["could"][i][f["band"]] >= T.LEAST and by_wall(v, W) == f["wall"] else []
    return out


by_wall = lambda u, W: bool(len(W) and np.hypot(*(W - u).T).min() < CLEAR)  # noqa: E731


def asked(walks, finds, W, lo, places=True):
    """Every find of every walk asked of every other walk, and its moved places alike. finds: [[find]], a list a walk -> one row an asking"""
    F = [(a, f) for a, L in enumerate(finds) for f in L]; at = np.array([f["at"] for _, f in F]).reshape(-1, 2); out = []; lead = []
    for j in sorted(range(len(F)), key=lambda j: -F[j][1].get("show", 0)):          # (which place each find is of: the best seen first, those within 2 ft of it with it)
        near = next((i for i, c in enumerate(lead) if np.hypot(*(at[j] - c)) < CLEAR), None); F[j][1]["place"] = len(lead) if near is None else near; lead += [at[j]] if near is None else []
    for a, f in F:
        own = np.array([x["at"] for x in finds[a] if x is not f]).reshape(-1, 2); f["moved"] = moved(walks[a], f, own, W, lo); f["asked"] = []
        for b, r in enumerate(walks):
            if b == a:
                continue
            g = put(r, f["at"]); o = dict(lot="by a wall" if f["wall"] else "free", thing=f["place"], by=a, of=b, moved=[], lost=0); out.append(o); f["asked"].append(o)
            if isinstance(g, str):
                o["why_not"] = g; continue
            o.update(g)
            for v in f["moved"]:
                m = put(r, v)
                if isinstance(m, str):
                    o["lost"] += 1
                else:
                    o["moved"].append({k: m[k] for k in ("shown", "through", "through_given", "photos", "near")} | dict(to=v, clear=not any(c != a and np.hypot(*(x["at"] - v)) < CLEAR for c, x in F)))
    return out


def laying(walks, finds):
    """In no rule: every asking of a find standing free that is not shown, and every moved place alike, asked again 2 ft off, eight ways, by the probe's own aside -> [finds shown there], [moved places: 300 of them, evenly taken, are enough for a share and cost a minute or two]"""
    F = [f for L in finds for f in L]; at, place = np.array([f["at"] for f in F]).reshape(-1, 2), np.array([f["place"] for f in F]); a, m = [], []
    for f in F:
        for o in f["asked"] if not f["wall"] else []:
            if "why_not" not in o:
                r = walks[o["of"]]; a += [] if o["shown"] else [T.aside(r["G"], f["at"], at[place != f["place"]], r["ground"])]; m += [(r, x["to"]) for x in o["moved"] if not x["shown"]]
    return a, [T.aside(r["G"], u, at, r["ground"]) for r, u in m[::max(1, math.ceil(len(m) / 300))]]


def votes(A, what="shown"):
    return T.votes([o if "why_not" in o else dict(o, shown=o[what], moved=[dict(shown=m[what]) for m in o["moved"]]) for o in A])


# ---------------------------------------------------------------- the rule: no number of it moves

def bars(counts, S, M, n, X, Y):
    """counts: finds a walk; S, M: shown, and of the moved places, of n places; X, Y: looked through -> the word, and each bar's own"""
    e = 1e-9; mid = sorted(counts)[(len(counts) - 1) // 2] if counts else 0; a = "GO" if mid >= 8 else "STOP" if mid < 4 else "BETWEEN"

    def of(go, stop):
        w = "STOP" if stop else "GO" if go else "BETWEEN"; return "NOT TOLD" if n < dict(STOP=8, GO=6).get(w, 1) else w
    nan = math.isnan; b = "NOT TOLD" if nan(M) and S >= .25 else of(S >= .45 and M <= S / 4 + e, S < .25 or S < 2 * M - e); c = "NOT TOLD" if nan(Y) or Y == 0 and X == 0 else of(X <= Y / 3 + e, X >= Y * 2 / 3 - e); w = [a, b, c]
    return ("STOP" if "STOP" in w else "GO" if set(w) == {"GO"} else "NOT TOLD" if "NOT TOLD" in w else "BETWEEN"), w, mid


# ---------------------------------------------------------------- beside it, in no rule

def passes(walks, finds):
    """The same between passes of one walk 40 s apart: a find that ONE pass makes by itself, asked of the walk's other passes, and its moved places alike"""
    out = []
    for a, (r, L) in enumerate(zip(walks, finds)):
        if not L:
            continue
        t = np.array([r["W"]["t"][q["i"]] for q in r["G"]]); P = np.array([f["at"] for f in L]); could, show, far = by_photo(r, P, r["Z"][tuple(np.floor((P - r["lo"]) / STEP).astype(int).T)])
        for j, f in enumerate(L):
            i = np.flatnonzero(could[:, j]); i = i[np.argsort(t[i])]; part = np.split(i, np.flatnonzero(np.diff(t[i]) > PASS) + 1); band = lambda p: (far[p, j] >= NEAR) == bool(f["band"])  # noqa: E731
            first = next((p for p in part if (k := show[p[band(p)], j, f["r"]].sum()) >= T.LEAST and 3 * k >= band(p).sum()), None)
            if first is None or len(part) < 2:
                continue
            for p in part:
                if p is first:
                    continue
                s = r | dict(G=[r["G"][k] for k in range(len(t)) if t[p].min() - 1 <= t[k] <= t[p].max() + 1]); g = put(s, f["at"]); o = dict(lot="by a wall" if f["wall"] else "free", thing=(a, j), moved=[]); out.append(o)
                if isinstance(g, str):
                    o["why_not"] = g; continue
                o.update(g, moved=[m for v in f["moved"] for m in [put(s, v)] if not isinstance(m, str)])
    return out


def old_way(raw, r):
    """trunks.py's trunks of a walk's own points, on the map -> [finds as its rule has them], [the same with its "standing free" left out], whether the points have names, how many points"""
    import trunks as TR
    import tune_shapes as TS
    import walk_graph as WG
    recs, kind, flags = TR.read_walk(raw); out = []
    for free in (True, False):
        L = TR.find_in_walk(recs, kind, flags, TS.cut_of(raw), free)[0] if len(recs) else []; P = []
        for t in L:
            k = np.flatnonzero((np.hypot(recs[:, 2] - t["x"], recs[:, 4] - t["z"]) < .5) & (recs[:, 3] - recs[:, 5] > .2)); k = k if len(k) else np.array([int(np.nanargmin(np.hypot(recs[:, 2] - t["x"], recs[:, 4] - t["z"])))]); m = k[np.argsort(recs[k, 0])[len(k) // 2]]      # (where the map has the moment it was seen at)
            if not EV.laid_at(raw, recs[m:m + 1, 0])[0]:
                continue
            M = WG.today(dict(raw=raw), np.array([float(recs[m, 1])]))[0]
            if np.isfinite(M).all():
                P.append(dict(at=M[3] * PT.spin(np.array([t["x"], -t["z"]]), M[0]) + M[1:3], thick=float(t["across"]), band=None, show=int(t["points"])))
        out.append(P)
    return out[0], out[1], kind is not None, len(recs)


def beside(walks, L, W, lo):
    """Another tool's finds on the same terms: by a wall or not, and from which distance their walk looked at them most (for the moved places)"""
    for r, F in zip(walks, L):
        F[:] = [f for f in F if all(0 <= k < m for k, m in zip(np.floor((f["at"] - lo) / STEP).astype(int), r["could"].shape))]
        for f in F:
            f["wall"] = by_wall(f["at"], W); f["band"] = int(r["could"][tuple(np.floor((f["at"] - lo) / STEP).astype(int))].argmax())
    return L


# ---------------------------------------------------------------- on the walk's own photos

def onto(W, i, X):
    """Places on the map (n, 3) in photo i, as u, v of it; nan behind it"""
    p = (np.asarray(X, float) - W["place"][i]) / W["size"][i]; own = np.c_[PT.spin(p[:, :2], -W["turn"][i]), p[:, 2]] + W["C"][i]; return PT.pixels(own, W["C"][i], W["R"][i], W["lens"][i]) / W["wh"][i]


def outline(W, i, f, g):
    """Round a found stem, 1.5 to 6 ft over its ground, as photo i sees it -> the pieces of it inside the picture"""
    v = f["at"] - W["place"][i][:2]; s = np.array([v[1], -v[0]]) / math.hypot(*v) * f["thick"] / 2; h = np.linspace(T.LOW, T.HIGH, 25) + g; a, b = (np.c_[np.tile(f["at"] + k * s, (25, 1)), h] for k in (-1, 1)); q = onto(W, i, np.concatenate([a, b[::-1], a[:1]])); ok = np.isfinite(q).all(1) & (q >= 0).all(1) & (q <= 1).all(1)
    if ok.all():
        return [q[[0, 24, 25, 49, 0]].tolist()]
    cut = np.flatnonzero(~ok); return [q[[m[0], *(k for k in m[1:-1] if k in (24, 25)), m[-1]]].tolist() for m in np.split(np.arange(len(q)), np.unique(np.r_[cut, cut + 1])) if len(m) > 1 and ok[m[0]]]


def kind_of(f):
    a = [o for o in f["asked"] if "why_not" not in o]; return "placed" if any(o["shown"] for o in a) else "other" if any(o["through"] for o in a) else "alone"


def draw(walks, finds, folder, run_, say=say):
    """Each walk's finds on its own photos: every find from its best look, then photos by how much they show, and one in four where nothing was found"""
    import edges
    import edges_look as EL
    for r, L in zip(walks, finds):
        W, N = r["W"], len(r["G"]); P = np.array([f["at"] for f in L]).reshape(-1, 2); Z = r["Z"][tuple(np.floor((P - r["lo"]) / STEP).astype(int).T)] if len(L) else np.zeros(0); could, show, far = by_photo(r, P, Z); t = np.array([W["t"][q["i"]] for q in r["G"]]); has = np.stack([show[:, j, f["r"]] for j, f in enumerate(L)], 1) if L else np.zeros((N, 0), bool)
        shape = [[(f, j, q) for j, f in enumerate(L) if could[k, j] for q in outline(W, r["G"][k]["i"], f, Z[j])] for k in range(N)]; worth = np.array([sum((1. if has[k, j] else .2) / max(6., far[k, j] / FT) for _, j, _ in shape[k]) for k in range(N)]); got = []
        for j in range(len(L)):
            k = np.where(has[:, j] & [any(x[1] == j for x in s) for s in shape], worth, 0)
            if k.max(initial=0) > 0 and not any(has[g, j] for g in got) and len(got) < EL.MOST:
                got.append(int(k.argmax()))
        for want, most in ((True, 30), (False, EL.MOST)):          # (none found: where many of its cells name a plant, for a trunk missed is looked for there)
            w = worth if want else np.array([(1 + (q["lab"] == 2).mean() if q.get("lab") is not None else 1.) * (x == 0) for q, x in zip(r["G"], worth)])
            for k in np.argsort(-w, kind="stable"):
                if len(got) < most and w[k] > 0 and k not in got and all(abs(t[k] - t[g]) > 3 for g in got):
                    got.append(int(k))
        photos = []
        for k in sorted(got, key=lambda k: t[k]):
            i, S = r["G"][k]["i"], []
            for f, j, q in shape[k]:
                n = [o for o in f["asked"] if "why_not" not in o]; s, x = sum(o["shown"] for o in n), sum(o["through"] for o in n); word = f"{SAID[f['name']]} by the photos' own labels" if f["name"] else "the photos' labels have no name for it"
                S.append(dict(kind=kind_of(f), pts=q, ft=round(far[k, j] / FT, 1), photos=f["show"], say=f"something upright, about {f['thick'] / IN:.0f} in thick; {f['show']} photos agree, of the {f['could']} that could see it from {'13 to 20 ft' if f['band'] else 'within 13 ft'}; " + (f"of {len(n)} other walk{'s' if len(n) != 1 else ''} that came near, {s} show{'s' if s == 1 else ''} it and {x} look{'s' if x == 1 else ''} through it" if n else "no other walk came near enough to ask") + f"; {word}" + ("; it stands by a wall, a deck or a fence" if f["wall"] else "") + ("; higher up the photos see past it, so it may be a shrub" if f["upper"] < 0 else "") + ("" if has[k, j] else "; this photo has no piece of it, it is drawn where it should be")))
            m = {j: kind_of(L[j]) for _, j, _ in shape[k]}; c = [list(m.values()).count(v) for v in ("placed", "alone", "other")]; photos.append(dict(key=os.path.basename(W["jobs"][i][0]), t=float(t[k]), why=(f"{len(m)} upright thing{'s' if len(m) != 1 else ''} found here: {c[0]} that another walk shows too, {c[1]} by this walk only, {c[2]} that another walk looks through" if m else "nothing upright was found in this photo's reach"), shapes=S))
        EL.write(edges, folder, "trunks", W["id"], run_, "Tree trunks and other upright things found by the phone's depth alone, nobody having told it where: something at one distance with both its sides farther. The box is the piece from 1.5 to 6 ft over the ground, which is all it looks at; how thick is only a rough guess. It cannot tell a trunk from a post.", photos)
        say(f"   walk {W['id']}: {len(photos)} photos drawn, {sum(bool(p['shapes']) for p in photos)} with a find on them, {len({j for k in got for _, j, _ in shape[k]})} of its {len(L)} finds.")


# ---------------------------------------------------------------- the run

def run(out, walks, twin=None, folder=None, run_="", say=say, why=None):
    """why: a file: once all is told and kept, at which step each known upright is lost (trunk_why.py), told besides and in no rule"""
    t0 = time.time(); void, R, raws, dirs = 0, [], [], []
    if any(T.PROOF in x for w in walks for x in w):
        raise SystemExit(f"walk {T.PROOF} is kept for the one proof: refused")
    say("TREE TRUNKS LOOKED FOR BLIND in each walk's raw depth, and each find asked of every other walk (docs/TWIN-TUNING.md 6.83 (4) step 2). No lidar is read; nothing is dropped.")
    for w in walks:
        name_ = os.path.basename(os.path.normpath(w[0])).replace("raw-", "")
        try:
            r = T.read(*w, False)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            r = f"could not be read ({type(e).__name__})"
        if isinstance(r, str):
            void += 1; say(f"  walk {name_}: VOID, not asked: {r}."); continue
        n, some = name(r, *w); say(f"  walk {name_}: {r['said']}. Names: the yard labeller's on {n[0]}, the phone's own on {n[1]}, none on {len(r['G']) - sum(n)}; {100 * some:.0f}% of all their cells have one."); R.append(r); raws.append(w[0]); dirs.append(w[:2])
    done = tell(out, R, raws, void, len(walks), twin, folder, run_, say, t0)
    if why:
        import trunk_why
        trunk_why.run(why["out"], R, dirs, twin, why.get("tapped"), say, done[2])
    return done


def tell(out, R, raws, void, asked_, twin, folder, run_, say, t0):
    if len(R) < 2:
        say(f"THE RULE: VOID. {len(R)} walk{'s' if len(R) != 1 else ''} could be read, and each find is to be asked of another: nothing is told, and it is no STOP."); json.dump(dict(v=1, whole=True, word="VOID", void=void, walks=asked_), open(out, "w")); return "VOID", None, None
    lo, n = yard(R); finds = []
    for r in R:
        t1 = time.time(); r["lo"] = lo; finds.append(seek(r, lo, n)); r["took"] = time.time() - t1
    W = walls(R, lo, n); nolab = [sum(q.get("lab") is None for q in r["G"]) > .5 * len(r["G"]) for r in R]
    for r, L in zip(R, finds):
        P = np.array([f["at"] for f in L]).reshape(-1, 2); s = by_photo(r, P, r["Z"][tuple(np.floor((P - lo) / STEP).astype(int).T)])[1] if len(L) else None
        for j, f in enumerate(L):
            f["wall"] = by_wall(f["at"], W); f["name"], f["upper"] = named(r, f, s[:, j, f["r"]]), upper(r, f)
    free = [[f for f in L if not f["wall"]] for L in finds]; count = [len(L) for L in free]
    for r, L, F in zip(R, finds, free):
        q = np.array([f["show"] / f["could"] for f in F]) if F else np.zeros(0); say(f"  walk {r['W']['id']}: {len(F)} finds, and {len(L) - len(F)} by a wall, a deck or a fence, from {len(r['G'])} photos ({r['took']:.0f} s)." + (f" Shown by {PT.cuts([f['show'] for f in F], (20, 50, 80), d=0)} photos (20/50/80%), {PT.cuts(q, (20, 50, 80), 100, 0)}% of those that could see them; {sum(f['band'] == 0 for f in F)} from within 13 ft." if F else "") + f" If a photo with no depth there did not count as one that could see it: {len(r['loose'])} in all.")
    SQ = (STEP / FT) ** 2; say("HOW MUCH WAS LOOKED AT, a walk: sq ft that could have held a find (4 photos or more could see it): " + " / ".join(f"{r['held'] * SQ:.0f}" for r in R) + "; and sq ft that 4 photos or more passed within 20 ft and that were NOT SEARCHED, for the walk has no ground of its own there: " + " / ".join(f"{r['bare'] * SQ:.0f} ({100 * r['bare'] / max(1, r['bare'] + r['held']):.0f}%)" for r in R) + ". Trunks stand in beds and brush, where the ground is missed first: a large share lowers the first bar by itself.")
    A = asked(R, finds, W, lo); word, w, end = judge(A, finds, count, len({f['place'] for L in free for f in L}), "", say); B = [o for o in A if "why_not" not in o and o["lot"] == "free"]
    if any(nolab):
        say(f"NAMES ARE MISSING on more than half the photos of {sum(nolab)} of {len(R)} walks: a wall's corner may stand among the finds as if it were free.")
        if all(nolab) and word != "STOP":
            word = "NOT TOLD"
    J = dict(v=1, whole=False, word=word, void=void, walks=asked_, ids=[r["W"]["id"] for r in R], **end); plain = lambda f: {k: (v.tolist() if isinstance(v, np.ndarray) else [x.tolist() for x in v] if k == "moved" else v) for k, v in f.items() if k != "asked"} | dict(asked=[{k: v for k, v in o.items() if k != "moved"} for o in f["asked"]])  # noqa: E731

    def keep():                                          # (first as soon as the rule has its word, so that nothing told besides can lose it)
        J["finds"] = [[plain(f) for f in L] for L in finds]; json.dump(J, open(out, "w"), default=lambda x: x.item())
    rule_ = f"{word}. Finds a walk, the middle walk: {end['middle']} ({w[0]}; GO 8, STOP under 4). Shown by the others: {pc(end['shown'])}, moved {pc(end['moved'])} ({w[1]}; GO 45% and 4 times the moved, STOP under 25% or under twice). Looked through: {pc(end['through'])}, moved {pc(end['through_moved'])} ({w[2]}; GO a third of the moved at most, STOP two thirds). {end['places']} places asked; {len(R)} walks, {void} VOID."; keep(); say(f"THE WORD OF THE THREE BARS, before anything else is asked (what it means is told at the end): {rule_}")
    old = trunks_py(raws, R, W, lo, say) if raws else {}; J.update(old); best = max((o for o in old.values() if o["word"] == "GO"), key=lambda o: o["middle"], default=None); well = best is not None and (word != "GO" or best["middle"] >= end["middle"]); J["trunks_as_well"] = well if old else None
    if B:
        s = [o for o in B if o["shown"]]; m = [x for o in B for x in o["moved"]]; g = votes(B, "through_given"); say(f"  Where another walk shows it, it slid {PT.cuts([o['slide'] for o in s], d=0)} in (50/80/95%). Not shown, and why: " + "; ".join(f"{v} {sum(o['why'] == i for o in B if not o['shown'])}" for i, v in enumerate(T.WHY)) + f". THE THIRD BAR READ THE HARDER WAY, at the place as given and not slid, in no rule: looked through {pc(g[0])}, moved {pc(g[1])}: {bars(count, end['shown'] or 0., math.nan if end['moved'] is None else end['moved'], g[2], *g[:2])[1][2]}.")
        say(f"  ARE THE MOVED PLACES LOOKED AT AS WELL? Photos of the other walk, the middle asking: {np.median([o['photos'] for o in B]):.0f} at a find, {np.median([x['photos'] for x in m]) if m else math.nan:.0f} at a moved place; from {np.median([o['near'] for o in B]) / FT:.0f} and {np.median([x['near'] for x in m]) / FT if m else math.nan:.0f} ft; {sum(o['lost'] for o in B)} moved places had too few photos or no ground, {len(m)} were asked. With those left out where another walk found something of its own, moved {pc(votes([dict(o, moved=[x for x in o['moved'] if x['clear']]) for o in B])[1])}.")
        a, b = laying(R, finds); end_ = sum(o["slide"] > 10.5 for o in s); J["aside"] = [sum(a), len(a), sum(b), len(b)]
        say(f"  IS IT THE LAYING? In no rule. Asked again 2 ft off, eight ways, are shown: {sum(a)} of the {len(a)} askings not shown, {sum(b)} of {len(b)} moved places not shown. A share far over the moved places' says that the walks lie beside each other there, and a STOP is then the laying's and no word on the depth. Of the {len(s)} shown, {end_} slid 11 to 12 in, as far as it may" + (": MOST STAND AT THE END OF THE SLIDE, as made-up walks laid a foot apart or more do." if s and 2 * end_ > len(s) else "."))
    c = lambda F: ", ".join(f"{SAID[k]} {sum(f['name'] == k for f in F)}" for k in SAID if any(f["name"] == k for f in F)) or "none"  # noqa: E731
    say("  WHAT THE PHOTOS NAME THEM: " + c([f for L in free for f in L]) + ". By a wall, a deck or a fence: " + c([f for L in finds for f in L if f["wall"]]) + "."); say("  Of the finds, 4 to 6 ft up: {} go on at the same distance, {} are seen past there (a shrub is short), {} not told.".format(*(sum(f["upper"] == k for L in free for f in L) for k in (1, -1, 0))))
    part = lambda g: (lambda v, x: f"shown {pc(v[0])}, moved {pc(v[1])}; looked through {pc(x[0])}, moved {pc(x[1])}; {v[2]} places" if v[2] else "none could be asked")(votes(g), votes(g, "through"))  # noqa: E731
    own = lambda test: [o for o in A if o["lot"] == "free" and any(o is x for f in finds[o["by"]] if test(f) for x in f["asked"])]  # noqa: E731
    say("  BY THICKNESS (rough; tall shrubs of made-up woods were mostly told 16 or 24 in and hardly ever 5, trunks 5 or 10: a hint, no more). " + ". ".join(f"{2 * h / IN:.0f} in: {sum(f['r'] == r for L in free for f in L)} finds, {part(own(lambda f: f['r'] == r))}" for r, h in enumerate(HALF)) + ".")
    for k in (2, 0):
        say(f"  Of those the photos name {SAID[k]} alone: {part(own(lambda f: f['name'] == k))}.")
    up = [[f for f in L if f["upper"] == 1] for L in free]; high = judge(own(lambda f: f["upper"] == 1), up, [len(L) for L in up], len({f["place"] for L in up for f in L}), "  OF THOSE THAT GO ON UP PAST 4 ft ALONE, in no rule: ", say); J["going_up"] = dict(high[2], word=high[0]); keep()
    A2 = [o for o in passes(R, finds) if o["lot"] == "free"]; say(f"BETWEEN PASSES OF ONE WALK 40 s APART, in no rule: {part(A2)}.")
    if twin:
        try:
            twins(R, finds, twin, say)
        except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError, SystemExit) as e:
            say(f"THE TWIN'S UPRIGHTS could not be told ({e if isinstance(e, SystemExit) else type(e).__name__}): the rest stands.")
    drawn = False
    if folder:
        try:
            draw(R, finds, folder, run_, say); drawn = True
        except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError) as e:
            say(f"THE DRAWINGS were not made ({type(e).__name__}): the rest stands.")
    J["whole"] = True; keep(); say("--------------------------------------------------------------"); say(f"THE RULE: {rule_}")
    say("TRUNKS.PY BESIDE IT, by the same three bars: " + ("; ".join(f"{NM[k]} {o['word']} (finds a walk {' / '.join(map(str, o['counts']))}, the middle {o['middle']}; shown {pc(o['shown'])}, moved {pc(o['moved'])}; looked through {pc(o['through'])}, moved {pc(o['through_moved'])}; {o['places']} places)" for k, o in old.items()) + ". It does " + ("AS WELL" if well else "NOT do as well") + " (its own word GO, and where the blind look says GO as many finds in the middle walk)." if old else "NOT ASKED, so whether it does as well is not told."))
    say("WHAT IT MEANS: " + meaning(word, w, end, high, well if old else None, sum(len(r["G"]) for r in R), sum(r["held"] for r in R) * SQ, sum(nolab), len(R), drawn)); say(f"{time.time() - t0:.0f} s."); return word, J, finds


def meaning(word, w, end, high, well, photos, feet, nolab, walks, drawn):
    """The rule's last clauses in words. well: does trunks.py do as well (None: it was not asked)"""
    kept = "trunks.py does as well there: IT IS KEPT AND NOTHING IS BUILT. " if well else ""
    if word == "STOP":
        return kept + (f"a STOP BY THE COUNT ALONE: {end['places']} places could be asked, 8 are wanted, so the shares were NOT TOLD. It comes from {photos} photos and {feet:.0f} sq ft that could have held a find. Nothing is built; it says that so much looking found too few, and is no word on whether the depth holds a trunk." if w[0] == "STOP" and end["places"] < T.PHOTOS else "closed for this depth, unless IS IT THE LAYING above says the walks lie beside each other.")
    if word != "GO":
        return kept + ("" if well else "no finder: the owner's taps on a walk of the second lot are wanted.")
    return (kept or ("" if well is False else "trunks.py was not asked, so whether a finder is wanted is not told; if it is, ") + "a finder may be next, but NOT BEFORE THE OWNER HAS LOOKED AT THE DRAWN FINDS" + (". " if drawn else ", which were not made. ")) + "A SHRUB OR A HEDGE OVER 4 FT PASSES THE RULE, and the word on those that go on up past 4 ft as well; that word is " + high[0] + (f" ({', '.join(high[1])}), so this GO may be the low shrubs'." if high[0] != "GO" else ".") + (f" The names are missing on {nolab} of {walks} walks: corners of walls may be among them." if nolab else "")


NM = dict(trunks="as it is", trunks_not_free='without its "standing free"')


def trunks_py(raws, R, W, lo, say):
    """trunks.py asked by the same three bars, as it is and without its "standing free" -> {which: its counts, shares, bars, word}; {}: it could not be asked"""
    J = {}
    try:
        O = [old_way(d, r) for d, r in zip(raws, R)]; say("TRUNKS.PY ON THE SAME TERMS" + ("" if all(o[2] for o in O) else " (its points have no names here: everything that stands is tried)") + ("" if all(o[3] for o in O) else f"; of {sum(not o[3] for o in O)} of {len(O)} walks no points of the walk were here, and that is no STOP") + ":")
        if not any(o[3] for o in O):
            return {}
        for k, nm in enumerate(NM):
            L = beside(R, [o[k] for o in O], W, lo); f = [[x for x in F if not x["wall"]] for F in L]; x = judge(asked(R, L, W, lo), L, [len(F) for F in f], len({x["place"] for F in f for x in F}), f"  {NM[nm]}: ", say); J[nm] = dict(x[2], word=x[0])
    except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError, SystemExit) as e:
        say(f"TRUNKS.PY could not be asked ({type(e).__name__})."); return {}
    return J


def judge(A, finds, count, places, head, say):
    """The three bars on the finds that stand free; those by a wall told apart"""
    F, G = [o for o in A if o["lot"] == "free"], [o for o in A if o["lot"] != "free"]; (S, M, n), (X, Y, _) = votes(F), votes(F, "through"); word, w, mid = bars(count, S, M, n, X, Y); no = [o["why_not"] for o in F if "why_not" in o]
    say(f"{head}THE FINDS STANDING FREE: {' / '.join(map(str, count))} a walk, {places} places. Asked of the other walks: {sum('why_not' not in o for o in F)} askings of {len(F)} ({no.count('too few photos')} too few photos, {no.count('hidden')} hidden, {no.count('no ground')} no ground), {n} places. SHOWN {pc(S) if n else 'none asked'}, moved places {pc(M)}; LOOKED THROUGH {pc(X) if n else 'none asked'}, moved {pc(Y)}. By the bars: {', '.join(w)}.")
    if G:
        v, x = votes(G), votes(G, "through"); say(f"{head}  By a wall, a deck or a fence, told apart: {' / '.join(str(len(L) - c) for L, c in zip(finds, count))} a walk; " + (f"shown {pc(v[0])}, moved {pc(v[1])}; looked through {pc(x[0])}, moved {pc(x[1])}; {v[2]} places." if v[2] else "none could be asked."))
    return word, w, {k: None if isinstance(v, float) and (math.isnan(v) or not n) else v for k, v in dict(counts=count, bars=w, middle=mid, shown=S, moved=M, through=X, through_moved=Y, places=n).items()}


def twins(R, finds, twin, say):
    P, two, apart, one, may, _, _ = T.uprights(*twin); rows = []; every = np.array([f["at"] for L in finds for f in L]).reshape(-1, 2); off = lambda u, Q: float(np.hypot(*(Q - u).T).min()) if len(Q) else 99.  # noqa: E731
    for set_, m in (("counted", two), ("in a clump, or the pole", apart), ("seen by one pass", one)):
        a = []
        for i in np.flatnonzero(m):
            for r, L in zip(R, finds):
                g = r["ground"](P[i]); near = T.near(r["G"], P[i], g)[0] if g is not None else []
                if len(near) and T.enough(near):
                    a.append((i, off(P[i], np.array([f["at"] for f in L]).reshape(-1, 2))))
        a = np.array(a).reshape(-1, 2); f = lambda k: f"{sum(a[:, 1] <= k)} of {len(a)}"; g = lambda k: f"{sum(off(P[i], every) <= k for i in np.flatnonzero(m))} of {m.sum()}"; rows.append(f"{set_}: found by a walk that could see it within 12 in {f(FT)}, within 3 ft {f(3 * FT)}; by any walk {g(FT)} and {g(3 * FT)}")  # noqa: E731
    say("THE TWIN'S UPRIGHTS, in no rule (what the twin lacks is not known). " + ". ".join(rows) + ".")


def main(a):
    import argparse
    if a[:1] == ["--selftest"]:
        import trunk_blind_test
        return trunk_blind_test.selftest("table" in a)
    p = argparse.ArgumentParser(prog="trunk_blind.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--twin", nargs=2); p.add_argument("--draw", nargs=2); p.add_argument("--why"); p.add_argument("--tapped", nargs=3); o = p.parse_args(a)
    if o.tapped and not o.why:
        p.error("nobody tapped where this looks: --tapped only with --why")
    run(o.out, o.walk, o.twin, *(o.draw or (None, "")), why=dict(out=o.why, tapped=o.tapped) if o.why else None)


if __name__ == "__main__":
    main(sys.argv[1:])
