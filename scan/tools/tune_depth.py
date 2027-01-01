"""
THE PHONE'S DEPTH AGAINST THE TWIN, CELL BY CELL (core session, 2026-12-23; docs/TWIN-TUNING.md M1, M2, M3: the DEPTH ledger).

Each kept depth cell and each live point is asked one thing: how far away is what stands on ITS OWN sight line? Its depth
frame's own camera (tune_lag.py) is put in the twin by the walk's photos (tune_place.py), the cell's ray is cast at the
clean twin (tune_clean.py), and what the phone said is held against what the ray meets. A cell belongs to the thing its
TRUE ray meets, never to the thing it lies near. Every number here is of a moment's OWN photo placing: it explains a cell;
it accepts no live rule (that is the PRODUCT ledger's).

    python -I scan/tools/tune_depth.py <work> <out depth.npz> --walks <id,id,...> --run <place run> --clean <twin run> [--lockbox] [--bent] [--dusk id,id]
    python -I scan/tools/tune_depth.py --selftest

  read from <work>, under the names S12 and S13 give them:
    <clean>-clean.npz, <clean>-clean.json, <clean>-air-locked.npz, <clean>-air-second.npz
    raw-<walk>/            track-*.bin, keys-*.json (the walk as the phone sent it, never moved onto the map)
    m1-<walk>/ or raw-<walk>/   key-*.rdepth, .sdepth, .depth, .sem, and .ade (the yard labeller's) where there is one
    lag-<walk>.npz, walk-<walk>-<run>.npz
  --lockbox  fold 3 ALONE is printed, by rules fitted on the other folds. Once, when the rules are frozen.
  --bent     every ray drawn with the lens' bend (only if line 4 says the depth wants the bend taken out)

WHAT COUNTS. A cell is judged when a photo stands within 3 s, its ray meets a piece of the twin that may judge, met less than
75 degrees from square on, not beside an edge, and the air of both captures says nothing stands before it. In the last 5
ft before the piece at least half has to have been SEEN empty, so a shrub is not blamed on the wall. RIGHT: within 4 in or
3% of the distance, whichever is more. GROSSLY WRONG: off by over 1 ft and over 10%. Right or wrong is said only where the
judge's own error along the ray is under half of what is allowed. By TRUE distance for causes; by the phone's OWN for rules
(binned by its own, unbiased depth reads long far off and short near by). Everything else stands on air alone: a point is
wrong when every box within 2 ft of it was seen empty, right when something was seen to stand that near, else nothing is said.
AMONG BARE BRANCHES MOST AIR IS UNSAID, and a wrong point is then hardly ever called so. So each such point is asked again put 5
and 15 ft wrong on purpose, and a share wrong is what was called wrong over how often one put wrong is (Rows.trees); under 3 in 10
nothing is said. How far tree points stand past the first thing the twin has on their line (5a) needs no empty air. A rule for
walls and ground is read only from cells whose line meets one: a point short of a wall whose way is not said clear would
be counted wrong and the right one behind it not at all.

THE CAUSES TOLD APART (causes()): one sum over all frames at once. What a cell is off by = the depth picture's age x how
the sight line sweeps the surface + the lens' bend x what the bend does there + the lens' length x what that does + size x
distance + a curve with distance + a fixed stand-off of walls, ground and trunks; for every face, trunk and 8 m of ground a
stand-off of its own (held to 1.2 in: an inch of a wall's place at 8 ft is 1% of size), and for every frame its own small turn
and shift, held to what tune_place.py says of its error. A second lag, made of another moment's turning, has to come out nothing.

Counts, inches, feet, shares and seconds only are printed.

THE NPZ (private; metres in the twin, the walk's own size taken; no cell of the lock box unless it was opened): a column a
judged cell. walk (its place in names), t, src 0 live 1 raw grid 2 smoothed, kind (KIND), id (the row of clean.npz's f, g, t or
r), patch (the square foot), true and ar (how far, along the ray; true is nan for a point judged by the air), near_side and
far_side (the piece's own relief), bent (true distance with the lens' bend / without), angle (degrees from square on), conf,
label (the phone's), group (GROUPS), turn (deg/s), u, v, e_judge (the judge's error along the ray), edge, alt (what stands beside
it), right, gross, told (right or wrong may be said; false for a point the air says nothing of), moved, moved3 (a point judged by
the air: how often it is called wrong when put 5 ft, 15 ft nearer and farther: 0, a half, 1; a surface's cell 1), dout, ahead,
behind, first (m: to air not seen empty; to what stands farther on and farther back on its line; the first thing on the line), stretch, zone, fold, pic, cell, rconf (the raw's confidence, for a
smoothed cell), pair, lsure (the label half sure), high (m over the ground), seen, seen_tree (pictures with a cell, a tree there).
coverage: [all | judged][live | pictures][GROUPS][QUALITY][OWN] counts. said: the last part's numbers as JSON.

OTHERS MAY CALL  Twin(clean.npz, airs), cast(o, at, D, twin.T) (rays from many cameras against walls, ground and trunks),
way_to(...) (what the air says of the way there), aside(...) (a point in the air), rays(...), causes(...), rule_against_today(...).
"""
import argparse
import json
import os
import sys
import time
from collections import namedtuple
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_lag as TL  # noqa: E402  (first: it holds the matrix sums to one thread a process)
import tune_place as TP  # noqa: E402
import numpy as np  # noqa: E402
import numba as nb  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
from scipy.special import erfc  # noqa: E402
import tune_common as TC  # noqa: E402
import tune_witness as TW  # noqa: E402
from tune_clean import FACE, GROUND, PHANTOM, SQ, Clean, in_square, square_key  # noqa: E402

FT, IN = TC.FT, TC.IN
NEAR_S = 3.0                                  # s to a photo, at most (tune_place.py)
BEND = 0.05                                   # the lens' bend as the video solves have it, at the phone's own length (docs 6.1, 6.3)
MOST_PIECES = 80                              # the pieces most seen have an offset of their own, the rest one between them
PIECE_M = 1.2 / 39.37                         # how far a face, a trunk or a tile of ground may stand off by itself (docs 6.5: 0.8 to 1.2 in)
LONGER = 0.02                                 # or a straight lens this much longer than the phone says, which fits the photos as well (docs 6.11)
RIGHT_M, RIGHT, GROSS_M, GROSS = 4 / IN, 0.03, 1 / FT, 0.10
PLANT_M = 2 / FT                              # a plant's point may stand this far from anything (the owner: a branch 2 ft to a side is no error)
WRONG_M = (5 / FT, 15 / FT)                   # and the same points put this far wrong on purpose, nearer and farther on their own line, say how often the twin CAN call one wrong
LEAN = 75.0                                   # degrees from square on: past it a ray's error is the place's
REACH = 20.0                                  # m: past it the ground and the walls are not judged
WALL, EARTH, DECK, TRUNK, ROOF, PLANT = 1, 2, 3, 4, 5, 6
KIND = {WALL: "walls", EARTH: "ground", DECK: "decks", TRUNK: "trunks", ROOF: "roofs (the lidar's slopes)", PLANT: "plants and air"}
LIVE, RAW, SMOOTH = 0, 1, 2                   # where a cell comes from
GROUPS = ("built", "ground", "tree", "other")
BY_PHONE = np.full(256, 3, np.uint8); BY_PHONE[[2, 7]] = 0; BY_PHONE[[4, 5, 6]] = 1; BY_PHONE[3] = 2          # the phone's own labels
BY_YARD = np.full(256, 3, np.uint8); BY_YARD[[8, 9, 10]] = 0; BY_YARD[[1, 3, 4]] = 1; BY_YARD[6] = 2          # the yard labeller's twelve (.ade)
QUALITY = {LIVE: ("sure 0.5 or more", "0.2 to 0.5", "weak, under 0.2"), RAW: ("raw, 0.5 or more", "raw, 0.3 to 0.5", "filled from the smoothed")}
OWN = np.array([0, 6, 10, 13.12, 16.4, 19.69, 26, 33, 39.37, 1e3]) / FT                # by the phone's own distance; 13, 16, 20 and 39 ft are today's lines (4, 5, 6, 12 m)
TRUE = np.array([3, 6, 10, 13, 20, 30, 50, 66]) / FT
NOD, NOG, NOQ = len(OWN) - 1, len(GROUPS), 3
TAUS = np.round(np.arange(-.30, .301, .05), 3)
DRAWS, MOST = 200, 30000                      # how often `sure` draws; cells a number is taken from, at most (its evidence is stretches and zones)
LIVE_MOST = 1_200_000
COLUMNS = "walk t src kind id patch true ar bent near_side far_side angle conf label group turn u v e_judge edge alt right gross told moved moved3 dout ahead behind first stretch zone fold pic cell rconf pair lsure high seen seen_tree"
T0 = time.time()


# ---------------------------------------------------------------- the twin, as rays see it

Things = namedtuple("Things", "FC FN FA FU FL FH FNU FNV FM FK FE CS CO CR CL CH g0 gn gs gc GY GX GZ GL GH GST GG GM GE gtop TF TD TR TA TB TM TE")
Grids = namedtuple("Grids", "S1 o1 S2 o2 cell")


class Twin:
    """The clean twin and both captures' air, made ready for rays. It asks Clean what each piece may judge."""

    def __init__(self, clean, airs=(), box="", say=print, bent=False):
        self.k = BEND if bent else 0.; self.clean = C = Clean(clean, box=box); T = C.T; self.zone = {}
        may = lambda letter, kind, *what: np.any([C.may(kind, w) for w in what], 0) if letter in T else np.zeros(0, bool)
        E = lambda *s: np.zeros(s)
        F, K = T.get("f"), T.get("c")
        if F is None:
            F = dict(centre=E(0, 3), normal=E(0, 3), along=E(0, 3), up=E(0, 3), half_l=E(0), half_h=E(0), nu=E(0), nv=E(0), mark=E(0), e_rand=E(0), e_shared=E(0), zone=E(0, 2)); K = dict(face=E(0), state=E(0), r=E(0), lo=E(0), hi=E(0))
            say("  THE CLEAN TWIN HOLDS NO WALL.")
        lo, hi, r = (np.nan_to_num(np.asarray(K[k], float)) for k in ("lo", "hi", "r")); proud = (lo != 0) | (hi != 0)      # (a flat cell's own r is noise)
        a = lambda v, t=np.float64: np.ascontiguousarray(np.asarray(v, t))
        wall = [a(F[k]) for k in ("centre", "normal", "along", "up", "half_l", "half_h")] + [a(F["nu"], np.int64), a(F["nv"], np.int64), a(may("f", "wall", "wall_place"), bool), a(F["mark"] != PHANTOM, bool), a(np.hypot(F["e_rand"], F["e_shared"])),
                a(np.searchsorted(K["face"], np.arange(len(F["nu"]) + 1)), np.int64), a(np.asarray(K["state"]) == FACE, bool), a(np.where(proud, r, 0)), a(lo), a(hi)]
        self.zone[WALL] = np.asarray(F["zone"], float).reshape(-1, 2) * 8 + 4
        G = T.get("g")
        if G is None or not len(G["y"]):
            raise SystemExit("the clean twin holds no ground")
        self.rows = o = np.lexsort((G["y"], G["iz"], G["ix"])); G = {k: np.asarray(v)[o] for k, v in G.items() if len(v) == len(o)}
        gm = may("g", "ground", "ground_height", "deck_height", "level_height")[o]; ix, iz = G["ix"].astype(np.int64), G["iz"].astype(np.int64); key = square_key(ix, iz); y = G["y"].astype(float); slopes = []
        for n, dx, dz in (("gx", 1, 0), ("gz", 0, 1)):                                # a square with no slope of its own takes its neighbours'
            side = []
            for s in (1, -1):
                best = np.full(len(y), np.nan)
                for j, ok in in_square(key, square_key(ix + s * dx, iz + s * dz)):
                    d = np.where(ok, y[j] - y, np.nan); best = np.where(np.abs(d) < np.nan_to_num(np.abs(best), nan=.3), d, best)
                side.append(best * s / SQ)
            m = np.where(np.isfinite(side[0]) & np.isfinite(side[1]), (side[0] + side[1]) / 2, np.where(np.isfinite(side[0]), side[0], side[1])); g = np.asarray(G[n], float); slopes.append(np.where(np.isfinite(g), g, m))
        gx, gz = slopes; step = G["step"].astype(bool); gm = gm & np.isfinite(gx) & np.isfinite(gz) & ((G["flags"] & 1) == 0) & ~step          # (flag 1: something low stands over it)
        g0 = np.array([ix.min(), iz.min()]); gn = np.array([ix.max(), iz.max()]) - g0 + 1; gs, gc = np.zeros(gn, np.int32), np.zeros(gn, np.int32); f = np.flatnonzero(np.r_[True, np.diff(key) != 0]); gs[ix[f] - g0[0], iz[f] - g0[1]] = f; gc[ix[f] - g0[0], iz[f] - g0[1]] = np.diff(np.r_[f, len(key)])
        gx, gz = np.nan_to_num(gx), np.nan_to_num(gz); earth = G["kind"] == GROUND; lo = np.where(np.isfinite(G["lo"]), G["lo"], y); hi = np.where(np.isfinite(G["hi"]), G["hi"], y)
        ground = [a(g0, np.int64), a(gn, np.int64), gs, gc, a(y), a(gx), a(gz), a(lo), a(hi), step, a(earth, bool), a(gm, bool), a(np.hypot(np.nan_to_num(G["e_rand"], nan=.1), np.nan_to_num(G["e_shared"], nan=.1))), float(hi.max())]
        self.zone[EARTH] = self.zone[DECK] = np.asarray(G["zone"], float).reshape(-1, 2) * 8 + 4
        xz = np.stack([(ix + .5) * SQ, (iz + .5) * SQ], 1); self._earth = cKDTree(xz[earth]), y[earth]
        t = T.get("t") or dict(foot=E(0, 3), dir=E(0, 3) + [0, 1, 0], r=E(0), h0=E(0), h1=E(0), e_along=E(0), e_rand=E(0), zone=E(0, 2))
        trunk = [a(t["foot"]), a(t["dir"]), a(t["r"]), a(t["h0"]), a(t["h1"]), a(may("t", "trunk", "trunk_place"), bool), a(np.hypot(t["e_along"], t["e_rand"]))]; self.zone[TRUNK] = np.asarray(t["zone"], float).reshape(-1, 2) * 8 + 4
        self.rand = {WALL: a(np.nan_to_num(F["e_rand"], nan=.02)), EARTH: ground[-2], TRUNK: a(np.nan_to_num(t["e_rand"], nan=.02))}      # how far a piece is off from one place on it to the next (a tile of ground: all of it)
        self.T = Things(*wall, *ground, *trunk); self.roofs = "r" in T and len(T["r"]["rms"]) > 0
        if self.roofs:
            self.zone[ROOF] = np.asarray(T["r"]["zone"], float).reshape(-1, 2) * 8 + 4 if "zone" in T["r"] else T["r"]["point"][:, [0, 2]]
        say(f"  THE TWIN: walls that may judge {int(self.T.FM.sum())} of {len(self.T.FM)}, squares of ground and deck {int(gm.sum()):,} of {len(y):,}, trunks {int(self.T.TM.sum())} of {len(self.T.TM)}{', the lidar roofs ' + str(len(T['r']['rms'])) if self.roofs else ''}" + ("; THE LOCK BOX IS OPEN" if box else "; the lock box left out"))
        A = [x for x in (air_of(p, say) for p in airs) if x]; none = (np.zeros((1, 1, 1), np.uint8), np.full(3, 1e9)); A2 = [(s, o) for s, o, _ in A] + [none] * (2 - len(A)); self.airs = len(A)
        self.air = Grids(A2[0][0], A2[0][1], A2[1][0], A2[1][1], A[0][2] if A else .1)

    def over_ground(self, P):
        """Height over the nearest square of ground within 3 ft (nan: none)."""
        d, i = self._earth[0].query(P[:, [0, 2]], distance_upper_bound=.95, workers=-1); ok = np.isfinite(d); out = np.full(len(P), np.nan); out[ok] = P[ok, 1] - self._earth[1][i[ok]]; return out


def air_of(path, say):
    """One capture's air as one byte a box: 1 seen empty by the witness's one rule, 2 stopped on two passes, 4 stopped on
    any, 8 rubbed out. An air that failed its own proof is left out, as tune_clean.py does."""
    with np.load(path) as z:
        q = json.loads(str(z["said"])) if "said" in z.files else {}; t, h, u, o, c = z["through"], z["hit"], z["unsaid"], z["origin"].astype(float), float(z["cell"])
    wrong = q.get("false_empty_flat_pct"); lost = 2 * (q.get("frames_left_out") or 0) > max(1, q.get("frames_told") or 0); name = "locked" if "locked" in os.path.basename(path) else "second"
    if lost or (wrong is not None and wrong >= .5):
        say(f"  THE AIR of the {name} capture is LEFT OUT: it failed its own proof (known flat things called empty {wrong}%)."); return None
    S = np.zeros(t.shape, np.uint8)
    for i in range(len(t)):
        S[i] = TW.air_of(t[i], h[i], u[i], q.get("need", 2)).astype(np.uint8) + 2 * (h[i] >= 2) + 4 * (h[i] >= 1) + 8 * (u[i] == 255)
    say(f"  the air of the {name} capture: {S.size / 1e6:.0f} million boxes, empty {100 * np.mean(S[::7] & 1):.0f}%, " + ("not calibrated" if not q or wrong is None else f"calls {wrong:.2f}% of known flat things empty" + ("" if q.get("met") else "; it finds fewer than 9 in 10 of the empty places it was tried on"))); return S, o, c


def shared(work, n, *a, hands=4):
    """work(from, to, *a) over 0..n by four threads (a numba loop compiled for one is done in a third of the time)."""
    e = np.linspace(0, n, hands + 1 if n >= 4 * hands else 2).astype(int)
    if len(e) == 2:
        return work(0, n, *a)
    with ThreadPoolExecutor(hands) as ex:
        list(ex.map(lambda q: work(q[0], q[1], *a), zip(e[:-1], e[1:])))


def rays(M, lens, at, uv, k=0., du=0., dv=0.):
    """Each cell's ray in the twin, 1 long along the camera's axis (so "t along the ray" IS the phone's depth); k the bend taken out."""
    D = np.empty((at[-1], 3)); shared(_dirs, len(at) - 1, M, lens, at, uv, float(k), float(du), float(dv), D); return D


@nb.njit(nogil=True, cache=True)
def _dirs(f0, f1, M, lens, at, uv, k, du, dv, D):
    for f in range(f0, f1):
        fx, fy, cx, cy = lens[f]
        for i in range(at[f], at[f + 1]):
            xd, yd = (uv[i, 0] + du - cx) / fx, (cy - uv[i, 1] - dv) / fy; x, y = xd, yd
            if k != 0.:
                for _ in range(8):
                    g = 1 + k * (x * x + y * y); x, y = xd / g, yd / g
            for a in range(3):
                D[i, a] = M[f, a, 0] * x + M[f, a, 1] * y - M[f, a, 2]


def cast(o, at, D, T, reach=REACH):
    """Rays against walls (Clean.wall_hits' own rule: the first face's rectangle met counts, whatever its cell says), the
    ground's squares walked one after another, and trunks. -> t, kind, id, cell, ok (seen and may judge), normal, the near
    and far side of the piece's own relief, its error along the normal."""
    n = at[-1]; got = np.full(n, np.inf), np.zeros(n, np.uint8), np.full(n, -1, np.int32), np.full(n, -1, np.int32), np.zeros(n, bool), np.zeros((n, 3)), np.zeros(n), np.zeros(n), np.zeros(n); shared(_cast, len(at) - 1, o, at, D, T, float(reach), *got); return got


@nb.njit(nogil=True, cache=True)
def _cast(f0, f1, o, at, D, T, reach, t, kind, ident, cell, ok, N, lo, hi, e):
    for f in range(f0, f1):
        ox, oy, oz = o[f]; F = np.empty(len(T.FM), np.int64); nf = 0; K = np.empty(len(T.TM), np.int64); nk = 0
        for j in range(len(T.FM)):
            a, b, c = T.FC[j, 0] - ox, T.FC[j, 1] - oy, T.FC[j, 2] - oz
            if T.FK[j] and a * T.FN[j, 0] + b * T.FN[j, 1] + c * T.FN[j, 2] < 0 and np.sqrt(a * a + b * b + c * c) - np.hypot(T.FL[j], T.FH[j]) < reach:
                F[nf] = j; nf += 1
        for j in range(len(T.TM)):
            if np.hypot(T.TF[j, 0] - ox, T.TF[j, 2] - oz) < reach + 2:
                K[nk] = j; nk += 1
        for i in range(at[f], at[f + 1]):
            dx, dy, dz = D[i]; L = np.sqrt(dx * dx + dy * dy + dz * dz); best = reach / L
            for q in range(nf):
                j = F[q]; nx, ny, nz = T.FN[j]; dn = dx * nx + dy * ny + dz * nz
                if dn >= 0:
                    continue
                th = ((T.FC[j, 0] - ox) * nx + (T.FC[j, 1] - oy) * ny + (T.FC[j, 2] - oz) * nz) / dn
                if th <= .05 or th >= best:
                    continue
                X, Y, Z = ox + th * dx - T.FC[j, 0], oy + th * dy - T.FC[j, 1], oz + th * dz - T.FC[j, 2]
                a = int(np.floor((X * T.FA[j, 0] + Y * T.FA[j, 1] + Z * T.FA[j, 2] + T.FL[j]) / SQ)); b = int(np.floor((X * T.FU[j, 0] + Y * T.FU[j, 1] + Z * T.FU[j, 2] + T.FH[j]) / SQ))
                if a < 0 or b < 0 or a >= T.FNU[j] or b >= T.FNV[j]:
                    continue
                c = T.CS[j] + a * T.FNV[j] + b; best = th; kind[i] = WALL; ident[i] = j; cell[i] = c; ok[i] = T.CO[c] and T.FM[j]; N[i, 0], N[i, 1], N[i, 2] = nx, ny, nz; t[i] = th + T.CR[c] / dn; lo[i] = th + T.CH[c] / dn; hi[i] = th + T.CL[c] / dn; e[i] = T.FE[j]
            for q in range(nk):
                j = K[q]; ax, ay, az = T.TD[j]; wx, wy, wz = ox - T.TF[j, 0], oy - T.TF[j, 1], oz - T.TF[j, 2]; s = wx * ax + wy * ay + wz * az; wx -= s * ax; wy -= s * ay; wz -= s * az; s = dx * ax + dy * ay + dz * az; px, py, pz = dx - s * ax, dy - s * ay, dz - s * az
                A, B, C = px * px + py * py + pz * pz, wx * px + wy * py + wz * pz, wx * wx + wy * wy + wz * wz - T.TR[j] ** 2; q2 = B * B - A * C
                if q2 <= 0 or C <= 0 or A < 1e-9:
                    continue
                th = (-B - np.sqrt(q2)) / A; h = oy + th * dy - T.TF[j, 1]
                if th <= .05 or th >= best or h < -.3 or h > T.TB[j] + 3:                  # (its unseen top and foot stand in the way, and judge nothing)
                    continue
                best = th; kind[i] = TRUNK; ident[i] = j; cell[i] = j; ok[i] = T.TM[j] and T.TA[j] <= h <= T.TB[j]; t[i] = lo[i] = hi[i] = th; e[i] = T.TE[j]; N[i, 0], N[i, 1], N[i, 2] = (wx + th * px) / T.TR[j], (wy + th * py) / T.TR[j], (wz + th * pz) / T.TR[j]
            if dy >= 0 and oy > T.gtop:
                continue
            ix, iz = int(np.floor(ox / SQ)), int(np.floor(oz / SQ)); sx, sz = (1 if dx > 0 else -1), (1 if dz > 0 else -1); gx = SQ / abs(dx) if dx != 0 else np.inf; gz = SQ / abs(dz) if dz != 0 else np.inf
            tx = ((ix + (dx > 0)) * SQ - ox) / dx if dx != 0 else np.inf; tz = ((iz + (dz > 0)) * SQ - oz) / dz if dz != 0 else np.inf; ta = 0.; gap = np.inf
            while ta < best:
                tb = min(tx, tz, best); a, b = ix - T.g0[0], iz - T.g0[1]; ya, yb = oy + dy * ta, oy + dy * tb; c0 = c1 = 0
                if a >= 0 and b >= 0 and a < T.gn[0] and b < T.gn[1]:
                    c0 = T.gs[a, b]; c1 = c0 + T.gc[a, b]
                if c0 == c1:
                    gap = min(gap, ya, yb)                                                 # over squares nobody saw: how low did it pass
                th, hit, good = np.inf, -1, False
                for j in range(c0, c1):
                    if T.GST[j]:                                                           # a square with a step in it: it stops the ray and judges nothing
                        top = T.GH[j] + .025
                        if (ya > top and yb > top) or (ya < T.GL[j] - .05 and not T.GG[j]):
                            continue
                        x, g = (ta if ya <= top else ta + (ya - top) / (ya - yb) * (tb - ta)), False
                    else:
                        cx, cz = (ix + .5) * SQ, (iz + .5) * SQ; fa = ya - T.GY[j] - T.GX[j] * (ox + dx * ta - cx) - T.GZ[j] * (oz + dz * ta - cz); fb = yb - T.GY[j] - T.GX[j] * (ox + dx * tb - cx) - T.GZ[j] * (oz + dz * tb - cz); g = T.GM[j]
                        if fa >= 0:
                            if fb >= 0:
                                continue
                            x = ta + fa / (fa - fb) * (tb - ta)
                        elif ta > 0 and fa > -.05:                                         # two squares' planes that do not quite meet
                            x = ta
                        elif ta > 0 and T.GG[j]:                                           # the side of a bank or a bed
                            x, g = ta, False
                        else:                                                              # beneath a deck, or beneath the ground: no word
                            continue
                    if x < th:
                        th, hit, good = x, j, g
                if hit >= 0 and th < best:
                    j = hit; s = np.sqrt(1 + T.GX[j] ** 2 + T.GZ[j] ** 2); kind[i] = EARTH if T.GG[j] else DECK; ident[i] = cell[i] = j; ok[i] = good and gap > oy + th * dy + .3; t[i] = lo[i] = hi[i] = th; N[i, 0], N[i, 1], N[i, 2] = -T.GX[j] / s, 1 / s, -T.GZ[j] / s; e[i] = T.GE[j] / s; best = th
                    break
                if tx < tz:
                    ta = tx; tx += gx; ix += sx
                else:
                    ta = tz; tz += gz; iz += sz
                if dy >= 0 and oy + dy * ta > T.gtop:
                    break


@nb.njit(inline="always")
def _box(S, o, c, x, y, z):
    a, b, d = int(np.floor((x - o[0]) / c)), int(np.floor((y - o[1]) / c)), int(np.floor((z - o[2]) / c))
    return S[a, b, d] if a >= 0 and b >= 0 and d >= 0 and a < S.shape[0] and b < S.shape[1] and d < S.shape[2] else np.uint8(0)


@nb.njit(inline="always")
def _ask(A, x, y, z):
    """1 seen empty (by one capture, and no pass of either stopped there), 2 something stands, 0 cannot say."""
    s = _box(A.S1, A.o1, A.cell, x, y, z) | _box(A.S2, A.o2, A.cell, x, y, z)
    return 0 if s & 8 else 2 if s & 2 else 1 if (s & 1) and not (s & 4) else 0


def way_to(o, at, D, t, cos, A, reach=REACH):
    """THE WAY TO EACH THING: 0 seen clear, 1 something stands in it, 2 not said; and the distance (m) of the first standing
    thing on the ray (nan none). A thing is two boxes' worth running, 4-6 in. The last 1 ft (and 8 in off the surface) is the
    surface's own; of the 5 ft before that half must have been seen empty."""
    way, first = np.zeros(at[-1], np.uint8), np.full(at[-1], np.nan); shared(_way, len(at) - 1, o, at, D, t, cos, A, float(reach), way, first); return way, first


@nb.njit(nogil=True, cache=True)
def _way(f0, f1, o, at, D, t, cos, A, reach, way, first):
    for f in range(f0, f1):
        ox, oy, oz = o[f]
        for i in range(at[f], at[f + 1]):
            L = np.sqrt((D[i] ** 2).sum()); ux, uy, uz = D[i] / L; whole = t[i] * L; end = whole - max(.3, .2 / max(cos[i], .05)) if np.isfinite(whole) else reach; last = end - 1.52; s = .8; seen = asked = 0
            while s < end:
                a = _ask(A, ox + s * ux, oy + s * uy, oz + s * uz)
                if a == 2 and _ask(A, ox + (s + .11) * ux, oy + (s + .11) * uy, oz + (s + .11) * uz) == 2 and s + .11 < end:
                    first[i] = s; way[i] = 1; break
                if s >= last:
                    asked += 1; seen += a == 1
                s += .15 if s >= last - .3 else .25
            if way[i] == 0 and 2 * seen < asked:
                way[i] = 2


def aside(P, U, A, reach=5., allow=PLANT_M, whole=True):
    """A point in the air: 1 right (something stands within `allow` of it), 2 wrong (every box that near is seen empty), 0
    cannot say (its own box, or one that near, nobody could tell); how far the nearest box is that is not seen empty (m, to
    3 ft); how far on along its own ray something stands (ahead) and how far back it went by something (behind). whole=False:
    the first answer alone, in a third of the time."""
    k = len(BALL) if whole else int((BALL_R <= allow).sum()); n = len(P); got = np.zeros(n, np.uint8), np.zeros(n), np.full(n, np.nan), np.full(n, np.nan); shared(_aside, n, P, U, A, BALL[:k], BALL_R[:k], reach if whole else 0., allow, *got); return got


@nb.njit(nogil=True, cache=True)
def _aside(i0, i1, P, U, A, off, rad, reach, allow, s, d, ahead, behind):
    for i in range(i0, i1):
        x, y, z = P[i]; own = _ask(A, x, y, z)
        if own != 1:
            s[i] = own // 2; continue
        d[i] = rad[-1]; s[i] = 2
        for j in range(len(rad)):
            q = _ask(A, x + off[j, 0], y + off[j, 1], z + off[j, 2])
            if q != 1 and d[i] == rad[-1]:
                d[i] = rad[j]
            if rad[j] > allow and d[i] < rad[-1]:
                break
            if rad[j] <= allow and q != 1:
                s[i] = 1 if q == 2 else 0
                if q == 2 or reach == 0.:
                    break
        for k in range(1, int(reach / .1)):
            if np.isnan(ahead[i]) and _ask(A, x + .1 * k * U[i, 0], y + .1 * k * U[i, 1], z + .1 * k * U[i, 2]) == 2:
                ahead[i] = .1 * k
            if np.isnan(behind[i]) and .1 * k < U[i, 3] - .5 and _ask(A, x - .1 * k * U[i, 0], y - .1 * k * U[i, 1], z - .1 * k * U[i, 2]) == 2:
                behind[i] = .1 * k


_g = np.stack(np.meshgrid(*[np.arange(-9, 10) * .1] * 3, indexing="ij"), -1).reshape(-1, 3); _r = np.linalg.norm(_g, axis=1); _o = np.argsort(_r, kind="stable"); _o = _o[(_r[_o] > 0) & (_r[_o] < .905)]
BALL, BALL_R = _g[_o], _r[_o]                 # places up to 3 ft round a point, the nearest first


# ---------------------------------------------------------------- a walk, as frames of cells

class Walk:
    """One walk's kept files. .why says what is missing, when it cannot be judged."""

    def __init__(self, work, w, run):
        j = lambda *a: os.path.join(work, *a); self.id = str(w); self.why = None; self.raw = j(f"raw-{w}"); self.grids = j(f"m1-{w}") if os.path.isdir(j(f"m1-{w}")) else self.raw
        for what, p in (("raw walk", self.raw), ("lag file", j(f"lag-{w}.npz")), ("place file", j(f"walk-{w}-{run}.npz"))):
            if not os.path.exists(p):
                self.why = f"no {what} here"; return
        self.z, self.p = TL.load(j(f"lag-{w}.npz")), TP.load(j(f"walk-{w}-{run}.npz")); self.tr = TL.read_track(self.raw); keys, bad = TL.read_keys(self.raw); self.keys = {k["name"]: k for k in keys}; self.pic = {k["name"]: i for i, k in enumerate(keys)}
        self.size = float(self.p["size"]); t = self.p["t"]; b = self.z["b_t"]
        if self.tr is None or not keys:
            self.why = "no track or no pictures in its raw folder"
        elif not .8 < self.size < 1.25 or not (self.p["near_s"] < NEAR_S).any():
            self.why = "its place file is odd: a size past belief, or no moment within 3 s of a photo"
        elif not len(b) or b[-1] < t[0] or b[0] > t[-1] or abs(self.tr.t[-1] - t[-1]) > 2 or np.abs(self.tr.at(t[::50])[1] - self.p["cs"][::50]).max() > .05:
            self.why = "its files are not of one walk: the lag file's or the raw track's times and places are not the place file's"
        self.when = dict(zip(self.p["ph_name"], self.p["ph_t"])); ms = int(TC.REPLAY_OF.get(str(w), str(w))) / 1000 - 5 * 3600; self.hour = (ms % 86400) / 3600       # (its start by the clock, US Eastern in winter)

    def good(self, t):
        """Which moments may judge: within 3 s of a photo, not in doubt, not in a jump. -> mask, sd (m, an axis), sd (rad)"""
        t = np.asarray(t, float); C, _, _, near, sm, sg = TP.moment(self.p, t); T = self.p["t"]; i = np.clip(np.searchsorted(T, t), 1, len(T) - 1); i = np.where(np.abs(t - T[i - 1]) < np.abs(T[i] - t), i - 1, i)
        return np.isfinite(C).all(1) & (near < NEAR_S) & ~self.p["doubt"][i], sm, np.radians(sg)

    def moved(self, t, h=.06):
        """The phone's own turning (rad/s) and going (m/s) at t, in the twin's axes; and the turning in deg/s. (h: the path has five
        poses a second; over a longer while its quick turns are smoothed away and an age reads too long: by 8% at 0.15, 3% at 0.06.)"""
        Ra, Ca = self.tr.at(t - h); Rb, Cb = self.tr.at(t + h); M = TP.moment(self.p, t)[1]; w = TL.unturn(Rb @ np.swapaxes(Ra, -1, -2)) / (2 * h); return np.einsum("nij,nj->ni", M, w), self.size * np.einsum("nij,nj->ni", M, (Cb - Ca) / (2 * h)), np.degrees(np.linalg.norm(w, axis=1))

    def live(self, most=LIVE_MOST):
        """The live points whose batch has its own camera, as frames of cells."""
        z = self.z; at = np.searchsorted(z["b_of"], np.arange(len(z["b_t"]) + 1)); n = np.diff(at); t = z["b_t"] + np.nan_to_num(z["b_tau"]).astype(float); g = np.flatnonzero(z["b_ok"] & (n >= 10)); ok, sm, sr = self.good(t[g]); self.said = [f"batches with a camera of their own {len(g):,} of {len(n):,}, near a photo {int(ok.sum()):,}"]
        b, sm, sr = g[ok], sm[ok], sr[ok]; k = max(1, int(np.ceil(n[b].sum() / most))); b, sm, sr = b[::k], sm[::k], sr[::k]; i = np.concatenate([np.arange(at[q], at[q + 1]) for q in b]) if len(b) else np.zeros(0, int); f = np.repeat(np.arange(len(b)), n[b])
        m = np.isfinite(z["b_z"][i]) & np.isfinite(z["b_uv"][i]).all(1) & (z["b_flags"][i] & 1 == 0); i, f = i[m], f[m]; lab = z["b_label"][i].astype(int) - 1; lab = np.where(lab < 0, 255, lab).astype(np.uint8); N = len(i)
        return dict(src=np.full(len(b), LIVE), t=t[b], gl=z["b_gl"][b], lens=z["b_lens"][b], sm=sm, sr=sr, at=np.r_[0, np.cumsum(np.bincount(f, minlength=len(b)))].astype(np.int64), uv=z["b_uv"][i].astype(float), z=z["b_z"][i].astype(float), conf=z["b_conf"][i] / 255., label=lab, group=BY_PHONE[lab], pic=np.full(len(b), -1), cell=np.zeros(N, np.int64),
                    rconf=np.full(N, np.nan), pair=np.zeros(N, bool), lsure=np.ones(N, bool), seen=np.zeros(N, np.int16), seen_tree=np.zeros(N, np.int16), old=np.zeros(len(b), bool))

    def pictures(self):
        """The pictures' grids, raw and smoothed, each with its own depth frame's camera: every other cell each way."""
        z = self.z; by = {}; F, N = [], dict(asked=0, raw=0, smooth=0, no_time=0, off=0, unread=0, yard=0, handed=0)
        for r in np.flatnonzero(z["ok"] & (z["how"] != 5)):      # (5: a camera by its moment alone, near and not exact)
            by.setdefault(str(z["name"][r]), {})[str(z["kind"][r])] = r
        for name, q in by.items():
            stem = os.path.join(self.grids, name.rsplit(".", 1)[0]); raw = q.get("rdepth", q.get("depth")); rk = "rdepth" if "rdepth" in q else "depth"; pi = self.pic.get(name, -1); k = self.keys.get(name); held = None; lab = lc = yard = None; N["asked"] += 1
            for r, src, kind in ((raw, RAW, rk), (q.get("sdepth"), SMOOTH, "sdepth")):
                if r is None:
                    continue
                b = z["batch"][r]; t = float(z["b_t"][b] + z["b_tau"][b]) if z["how"][r] in (1, 2) and b >= 0 else self.when.get(name, np.nan)
                if not np.isfinite(t) or k is None:
                    N["no_time"] += 1; continue
                ok, sm, sr = self.good([t]); G = TL.read_grid(f"{stem}.{kind}"); own = t + (k.get("dms") or 0) / 1000 if z["how"][r] >= 3 else t       # (put into the picture's frame since, but the phone turned as it did at the depth's own moment)
                if not ok[0]:
                    N["off"] += 1; continue
                if G is None:
                    N["unread"] += 1; continue
                gl, L = z["gl"][r], z["lens"][r]; zz = TL.z_of(gl, L, z["page"][r], G[0]); c = np.arange(TL.NX * TL.NY); c = c[((c % TL.NX) % 2 == pi % 2) & ((c // TL.NX) % 2 == (pi // 2) % 2) & np.isfinite(zz) & (zz > .3)]
                handed = src == RAW and bool(z["filled"][r]); same = held is not None and np.linalg.norm(held[0][:3, 3] - gl[:3, 3]) < 1e-6 and np.abs(held[0] - gl).max() < 1e-6; N["handed"] += handed
                if src == RAW:                                                              # its labels are of its own snapshot
                    u = np.fromfile(stem + ".sem", "u1") if os.path.exists(stem + ".sem") and rk == "rdepth" else np.zeros(0, "u1"); n = TL.NX * TL.NY
                    lab, lc = (u[4:4 + n], u[4 + n:4 + 2 * n] if len(u) >= 4 + 2 * n else np.full(n, 255, "u1")) if len(u) >= 4 + n and int(u[0]) + 256 * int(u[1]) == TL.NX else (None, None)
                l = lab[c] if lab is not None and (src == RAW or same) else np.full(len(c), 255, np.uint8); ls = lc[c] >= 128 if lab is not None and (src == RAW or same) else np.ones(len(c), bool); grp = BY_PHONE[l]
                y = np.fromfile(stem + ".ade", "u1") if os.path.exists(stem + ".ade") else np.zeros(0, "u1")
                if len(y) >= 4 + TL.NX * TL.NY:                                             # the yard labeller read the PICTURE: a point's label is the picture's where it is seen
                    P = gl[:3, 3] + (TL.rays(TL.CELL_UV[c], L) * zz[c, None]) @ gl[:3, :3].T; uv, zp = TL.seen_at(P, k["_R"], k["_C"], k["_L"]); pc = TL.cell_of(uv, zp); grp = np.where(pc >= 0, BY_YARD[y[4:][np.maximum(pc, 0)]], grp); N["yard"] += 1
                rc = np.full(len(c), np.nan)
                if src == SMOOTH and same:
                    rc = np.where(np.isfinite(held[1][c]), held[2][c], np.nan)
                F.append(dict(src=SMOOTH if handed else src, t=t, own=own, gl=gl, lens=L, sm=sm[0], sr=sr[0], pic=pi, old=z["how"][r] == 1, uv=TL.CELL_UV[c], z=zz[c], conf=np.full(len(c), np.nan) if handed or src == SMOOTH else G[1][c], label=l, group=grp, cell=c, rconf=rc, pair=np.full(len(c), same), lsure=ls))
                N["raw" if src == RAW else "smooth"] += 1
                if src == RAW and not handed:
                    held = gl, zz, G[1]
        self.said.append(f"pictures with a grid whose camera is known {N['asked']:,}; used, raw {N['raw']:,}, smoothed {N['smooth']:,} (smoothed handed over for raw {N['handed']:,}); left out: no photo near {N['off']:,}, no time {N['no_time']:,}, file missing or odd {N['unread']:,}; by the yard labeller's labels {N['yard']:,}")
        if not F:
            return None
        cat = lambda n: np.concatenate([f[n] for f in F]); arr = lambda n: np.array([f[n] for f in F]); q = {n: arr(n) for n in ("src", "t", "own", "gl", "lens", "sm", "sr", "pic", "old")}; q.update({n: cat(n) for n in ("uv", "z", "conf", "label", "group", "cell", "rconf", "pair", "lsure")}); n = np.array([len(f["z"]) for f in F]); q["at"] = np.r_[0, np.cumsum(n)].astype(np.int64); q["src"] = q["src"].astype(int)
        # how many of the walk's pictures put something in a cell's foot of space (surfaces.py's own count), and a tree in its 2 ft
        fi = np.repeat(np.arange(len(F)), n); P = self.size * (q["gl"][fi, :3, 3] + np.einsum("nij,nj->ni", q["gl"][fi, :3, :3], TL.rays(q["uv"], q["lens"][fi].T) * q["z"][:, None])); use = todays_value(q["src"][fi], q["conf"], q["rconf"]) & (q["z"] < 12)
        for n_, box, m in (("seen", (.3048,) * 3, use), ("seen_tree", (.61, .49, .61), use & (q["group"] == 2))):
            b = np.floor(P / box).astype(np.int64) + (1 << 19); key = (b[:, 0] << 40) | (b[:, 1] << 20) | b[:, 2]; u = np.unique(np.stack([key[m], q["pic"][fi][m]], 1), axis=0)[:, 0]; k_, c_ = np.unique(u, return_counts=True); i = np.minimum(np.searchsorted(k_, key), max(0, len(k_) - 1)); q[n_] = np.where(k_[i] == key, c_[i], 0).astype(np.int16) if len(k_) else np.zeros(len(key), np.int16)
        return q


def todays_value(src, conf, rconf, least=.3):
    """The one cell of each pair that surfaces.py takes today: the raw depth from confidence 0.3 (CAST_CONF), else the smoothed."""
    return ((src == RAW) & (conf >= least)) | ((src == SMOOTH) & ~(rconf >= least))


# ---------------------------------------------------------------- the cells judged

def judged(tw, W, fr):
    """Frames of cells against the twin. -> a dict of arrays a cell, and the frames' cameras in the twin."""
    M = TP.camera(W.p, fr["gl"], fr["t"]); o, at = np.ascontiguousarray(M[:, :3, 3]), fr["at"]; fi = np.repeat(np.arange(len(at) - 1), np.diff(at)); lens = np.ascontiguousarray(fr["lens"], float); uv = np.ascontiguousarray(fr["uv"], float); bent = tw.k > 0
    D = rays(M, lens, at, uv, tw.k); t, kind, ident, cell, ok, N, lo, hi, e = cast(o, at, D, tw.T); L = np.linalg.norm(D, axis=1)
    if tw.roofs:                                                                            # a roof is the lidar's: it judges raw depth alone, and stands in the way of what is behind it
        for a in range(0, len(D), 400000):
            s = slice(a, a + 400000); R = tw.clean.roof_hits(o[fi[s]], D[s]); j = np.flatnonzero((R["roof"] >= 0) & (R["t"] < t[s])); q = a + j; f = R["roof"][j]; n = tw.clean.T["r"]["normal"][f]; n = n * -np.sign((n * D[q]).sum(1))[:, None]
            t[q] = lo[q] = hi[q] = R["t"][j]; kind[q], ident[q], cell[q], ok[q], N[q], e[q] = ROOF, f, f, R["ok"][j], n, np.hypot(tw.clean.T["r"]["e_shared"], tw.clean.T["r"]["e_rand"])[f] if "e_shared" in tw.clean.T["r"] else .2
    has = kind > 0; t = np.where(has, t, np.inf); dn = np.where(has, (N * D).sum(1), -1.); cos = np.clip(-dn / L, 1e-3, 1); Do = rays(M, lens, at, uv, 0. if bent else BEND); do = (N * Do).sum(1); other = np.where(has & (do < -1e-3), t * dn / np.where(do < -1e-3, do, -1), np.nan)
    # AN EDGE: the rays a cell to each side meet something that is not this surface carried on. What stands there is kept: at an edge either is right
    edge, alt = np.zeros(len(t), bool), np.full(len(t), np.nan); way, first = way_to(o, at, D, t, cos, tw.air); beside = np.zeros(len(t), bool)
    for du, dv in ((1 / 72, 0), (-1 / 72, 0), (0, 1 / 128), (0, -1 / 128)):
        Dk = rays(M, lens, at, uv, tw.k, du, dv); tk, kk, _, _, okk, _, _, _, _ = cast(o, at, Dk, tw.T); dk = (N * Dk).sum(1); on = np.where(dk < -1e-3, t * dn / np.where(dk < -1e-3, dk, -1), np.inf)
        with np.errstate(invalid="ignore"):
            same = ((kk > 0) & (np.abs(tk - on) * L < np.maximum(.08, .04 * t * L))) | (kind == ROOF)
        edge |= has & ~same; a = np.where((kk > 0) & okk, tk * L, np.nan); alt = np.where(np.isnan(alt) | (np.abs(a - t * L) > np.abs(alt - t * L)), a, alt)
        beside |= way_to(o, at, Dk, np.where(np.isfinite(on) & has, on, np.inf), cos, tw.air)[0] == 1       # (a line that just clears a shrub, by a place half an inch off, may not have)
    way = np.where((way != 1) & beside, 1, way).astype(np.uint8); inc = np.degrees(np.arccos(cos)); sin = np.sqrt(1 - cos ** 2); e_ray = np.sqrt(fr["sm"][fi] ** 2 + (fr["sr"][fi] * np.where(has, t * L, 0) * sin) ** 2 + e ** 2) / cos
    why = np.select([~has, ~ok, way == 1, way == 2, inc > LEAN, edge], [1, 2, 3, 4, 5, 7], 0).astype(np.uint8)
    return dict(M=M, D=D, L=L, t=t, kind=kind, id=ident, cell=cell, N=N, lo=lo, hi=hi, inc=inc, cos=cos, way=way, first=first, edge=edge, alt=alt, e=e_ray, why=why, straight=other if bent else t, bend=t if bent else other, fi=fi, dn=dn)


WHY = {1: "no wall, ground or trunk known on their line", 2: "a piece nobody saw, a step, covered ground", 3: "something stands before it", 4: "the way there not said clear", 5: "met too aslant", 7: "beside an edge"}


def rows_of(tw, W, wi, fr, J, box, rng, plants=150_000):
    """The judged cells as rows (COLUMNS), and how many of all cells are judged, by the phone's own knowledge of them."""
    fi, L, size = J["fi"], J["L"], W.size; A = fr["z"] * size * L; S = J["t"] * L; surf = (J["why"] == 0) | ((J["why"] == 7) & np.isfinite(J["t"])); src = fr["src"][fi]; P = J["M"][fi, :3, 3] + J["D"] * (fr["z"] * size)[:, None]
    surf &= (J["kind"] != ROOF) | (src != SMOOTH)
    air = np.isin(J["why"], (1, 3, 4)) & ~(A > S - .3) & (A < 40); near, far = J["lo"] * L, J["hi"] * L; err = A - np.clip(A, near, far); allow = np.maximum(RIGHT_M, RIGHT * S)
    with np.errstate(all="ignore"):
        right = np.abs(err) <= allow; gross = (np.abs(err) > GROSS_M) & (np.abs(err) > GROSS * S); a2 = np.abs(A - J["alt"]); right |= J["edge"] & (a2 <= np.maximum(RIGHT_M, RIGHT * J["alt"])); gross &= ~(J["edge"] & ~((a2 > GROSS_M) & (a2 > GROSS * J["alt"]))); told = J["e"] <= .5 * allow
    # every cell counted, so a bin can say how much of it was judged
    q, d, g = quality(src, fr["conf"]), np.digitize(A, OWN[1:-1]), fr["group"].astype(int); pool = np.where(src == LIVE, 0, 1); val = np.where(src == LIVE, True, todays_value(src, fr["conf"], fr["rconf"])) & TC.open_only(P[:, 0], P[:, 2], box); H = np.zeros((2, 2, NOG, NOQ, NOD), np.int64)
    k = np.flatnonzero(air); cand = len(k); k = np.sort(rng.choice(k, plants, replace=False)) if cand > plants else k; U = np.c_[J["D"][k] / L[k, None], A[k]]; s, dout, ahead, behind = aside(P[k], U, tw.air)
    put = lambda by: (aside(P[k] + by * U[:, :3], np.c_[U[:, :3], np.maximum(A[k] + by, .1)], tw.air, whole=False)[0] == 2).astype(float); moved, moved3 = (np.where(A[k] > m + .8, (put(-m) + put(m)) / 2, put(m)) for m in WRONG_M)
    scored = np.zeros(len(A), bool); scored[k] = g[k] == 2                                 # (a tree's point is asked of the air; a wall's or the ground's only where its line meets one)
    np.add.at(H[0], (pool[val], g[val], q[val], d[val]), 1); m = val & (((J["why"] == 0) & told) | scored); np.add.at(H[1], (pool[m], g[m], q[m], d[m]), 1)
    if cand > plants:                                                                       # (the plants not asked count as the asked did)
        m = val & air; a = np.zeros_like(H[0]); np.add.at(a, (pool[m], g[m], q[m], d[m]), 1); m[:] = False; m[k] = True; m &= val; b = np.zeros_like(H[0]); np.add.at(b, (pool[m], g[m], q[m], d[m]), 1); m = val & scored; c = np.zeros_like(H[0]); np.add.at(c, (pool[m], g[m], q[m], d[m]), 1); H[1] += np.where(b > 0, c * (a / np.maximum(b, 1) - 1), 0).astype(np.int64)
    i = np.r_[np.flatnonzero(surf), k]; ns = int(surf.sum()); full = lambda a, v: np.r_[np.full(ns, v), a]; K = J["kind"][i].copy(); K[ns:] = PLANT; X = P[i][:, [0, 2]].copy()
    for kk, zone in tw.zone.items():                                                        # a whole thing's cells lie where its middle does
        m = K == kk; X[m] = zone[J["id"][i][m]]
    st, zo = TC.units(W.id, fr["t"][fi[i]], X[:, 0], X[:, 1]); fold = TC.fold(X[:, 0], X[:, 1])[1]; hy = np.floor(P[i, 1] / SQ).astype(np.int64) & 255; pb = np.floor(P[i] / SQ).astype(np.int64) + 4096
    patch = np.where(K == PLANT, (pb[:, 0] << 26) | (pb[:, 1] << 13) | pb[:, 2], np.where(K == TRUNK, J["cell"][i].astype(np.int64) << 8 | hy, J["cell"][i].astype(np.int64))) + (K.astype(np.int64) << 48); plant = K == PLANT; do = full(dout, 0.)
    R = dict(walk=np.full(len(i), wi, np.int16), t=fr["t"][fi[i]], src=src[i].astype(np.uint8), kind=K, id=np.where(np.isin(K, (EARTH, DECK)), tw.rows[np.minimum(J["id"][i], len(tw.rows) - 1)], J["id"][i]), patch=patch, true=np.where(plant, np.nan, S[i]), ar=A[i], bent=np.where(plant, np.nan, (J["bend"] / J["straight"])[i]), near_side=np.where(plant, np.nan, near[i]), far_side=np.where(plant, np.nan, far[i]), angle=np.where(plant, np.nan, J["inc"][i]), conf=fr["conf"][i], label=fr["label"][i], group=fr["group"][i], turn=fr["turn"][fi[i]],
             u=fr["uv"][i, 0], v=fr["uv"][i, 1], e_judge=np.where(plant, 0, J["e"][i]), edge=J["edge"][i] & ~plant, alt=J["alt"][i], right=np.where(plant, full(s, 0) == 1, right[i]), gross=np.where(plant, full(s, 0) == 2, gross[i]), told=np.where(plant, full(s, 0) > 0, told[i]), moved=full(moved, 1.), moved3=full(moved3, 1.), dout=do, ahead=full(ahead, np.nan), behind=full(behind, np.nan), first=J["first"][i], stretch=st, zone=zo, fold=fold,
             pic=fr["pic"][fi[i]], cell=fr["cell"][i], rconf=fr["rconf"][i], pair=fr["pair"][i], lsure=fr["lsure"][i], high=tw.over_ground(P[i]), seen=fr["seen"][i], seen_tree=fr["seen_tree"][i])
    keep = np.ones(len(i), bool) if box else fold != TC.LOCK_BOX
    f32 = lambda v: v.astype(np.float32) if v.dtype == np.float64 and v is not R["t"] else v
    return {n: f32(np.asarray(v))[keep] for n, v in R.items()}, H, np.bincount(J["why"], minlength=8), np.bincount(J["kind"][(J["why"] == 0)], minlength=7)


def quality(src, conf):
    """0, 1, 2: QUALITY's three, for a live point or a picture's cell."""
    c = np.nan_to_num(conf, nan=0.4); return np.where(src == SMOOTH, 2, np.where(c >= .5, 0, np.where(src == LIVE, np.where(c >= .2, 1, 2), 1)))


# ---------------------------------------------------------------- the causes told apart

CAUSES = ("the depth picture's age, s", "the same with another moment's turning, s", "the lens' bend, as a share of what the video solves have", "size", "size more for every 10 ft past 10", "walls stand out, m", "ground reads high, m", "trunks stand out, m", "the lens' length, as a share of 2% longer", "rays too wide at the picture's top and foot by these two, degrees")
LOOSE = np.array([.5, .5, 3., .2, .2, .3, .3, .3, 3.])          # how far each may go before it is held: hardly a word


@nb.njit(nogil=True, cache=True)
def _frame(g, j, pc, gp, y, sd, prior, th, A, h):
    """One frame's part of _sums, added into A and h: the causes g (one column each), then each piece's own offset (cell i is of
    piece pc[i] and moves by gp[i])."""
    n, C = g.shape; P = len(th); d = np.zeros(6); w = np.zeros(n); r = np.zeros(n)
    for i in range(n):
        r[i] = y[i] - gp[i] * th[C + pc[i]]
        for a in range(C):
            r[i] -= g[i, a] * th[a]
    X = np.zeros((6, 7))
    for turn_ in range(5):
        X[:] = 0.                                                                          # its own turn and shift against themselves, and against what is left
        for a in range(6):
            X[a, a] = prior[a]
        for i in range(n):
            q = r[i]
            for a in range(6):
                q -= j[i, a] * d[a]
            w[i] = 1 / sd[i] ** 2 / (1 + (q / sd[i] / 2.5) ** 2) ** 2 if turn_ else 1 / sd[i] ** 2
            for a in range(6):
                v = w[i] * j[i, a]; X[a, 6] += v * r[i]
                for b in range(6):
                    X[a, b] += v * j[i, b]
        d = np.linalg.solve(X[:, :6].copy(), X[:, 6].copy())
    B = np.zeros((6, P)); Jy = np.zeros(6)                                                 # and against the causes and the pieces
    for i in range(n):
        k = C + pc[i]; u = w[i] * gp[i]; A[k, k] += u * gp[i]; h[k] += u * y[i]
        for a in range(C):
            v = w[i] * g[i, a]; h[a] += v * y[i]; A[a, k] += v * gp[i]; A[k, a] += v * gp[i]
            for b in range(C):
                A[a, b] += v * g[i, b]
        for a in range(6):
            v = w[i] * j[i, a]; Jy[a] += v * y[i]; B[a, k] += v * gp[i]
            for b in range(C):
                B[a, b] += v * g[i, b]
    on = np.flatnonzero(np.abs(B).sum(0) > 0); S = np.linalg.solve(X[:, :6].copy(), B); z = np.linalg.solve(X[:, :6].copy(), Jy)
    for a in on:
        for c in range(6):
            h[a] -= B[c, a] * z[c]
            for b in on:
                A[a, b] -= B[c, a] * S[c, b]


@nb.njit(nogil=True, cache=True)
def _sums(f0, f1, at, G, J, pc, gp, y, sd, prior, th, unit, A, h):
    """The normal equations for the shared causes and the pieces' offsets, each frame's own turn and shift (held to prior) taken
    out; cells far off what th says weigh little. Added up by the frames' unit (stretch and zone): A (units, P, P), h (units, P)."""
    for f in range(f0, f1):
        a, b = at[f], at[f + 1]; _frame(G[a:b], J[a:b], pc[a:b], gp[a:b], y[a:b], sd[a:b], prior[f], th, A[unit[f]], h[unit[f]])


def for_causes(tw, W, wi, fr, J, box, rng, each=50):
    """The cells that speak for the causes, up to 50 a frame: each with the plane its true ray meets, its ray straight and
    what the bend adds to it, and its frame's own turning and going (and those of a frame a third of the walk away)."""
    fi = J["fi"]; ok = (J["why"] == 0) & np.isin(J["kind"], (WALL, EARTH, TRUNK)) & (fr["src"][fi] != SMOOTH) & (np.nan_to_num(fr["conf"], nan=.3) >= .2) & np.isfinite(J["straight"]) & np.isfinite(J["bend"]); Z = fr["z"] * W.size; X = np.zeros((len(ok), 2))
    for kk, zone in tw.zone.items():
        m = ok & (J["kind"] == kk); X[m] = zone[J["id"][m]]
    with np.errstate(invalid="ignore"):
        ok &= TC.open_only(X[:, 0], X[:, 1], box) & (np.abs(Z - J["straight"]) < np.maximum(2 * GROSS_M, .4 * J["t"]))
    i = np.flatnonzero(ok); i = i[np.lexsort((rng.random(len(i)), fi[i]))]; st = np.searchsorted(fi[i], np.arange(len(fr["t"]) + 1)); i = i[np.arange(len(i)) - st[fi[i]] < each]; i = i[np.bincount(fi[i], minlength=len(fr["t"]))[fi[i]] >= 8]
    if not len(i):
        return None
    f = fi[i]; own, new = np.unique(f, return_inverse=True); at = np.r_[0, np.cumsum(np.bincount(new))]; far = own[(np.arange(len(own)) + max(1, len(own) // 3)) % len(own)]; N = J["N"][i]; d, db, dl = (rays(J["M"], np.ascontiguousarray(fr["lens"] * np.array([f_, f_, 1, 1]), float), fr["at"], np.ascontiguousarray(fr["uv"], float), k)[i] for k, f_ in ((0., 1.), (BEND, 1.), (0., 1 + LONGER))); st, zo = TC.units(W.id, fr["t"][f], X[i, 0], X[i, 1])
    rough = np.select([J["kind"][i] == k for k in tw.rand], [v[np.minimum(J["id"][i], max(0, len(v) - 1))] if len(v) else np.zeros(len(i)) for v in tw.rand.values()], .02)
    zone = np.array([v[np.argmax(c)] for a, b in zip(at[:-1], at[1:]) for v, c in [np.unique(zo[a:b], return_counts=True)]])      # (a frame lies where most of its cells do)
    return dict(at=at, n=N, d=d, db=db - d, dl=dl - d, half=.5 / fr["lens"][own, 1], q=J["straight"][i] * (N * d).sum(1), Z=Z[i], kind=J["kind"][i], piece=np.where(J["kind"][i] == EARTH, (1 << 50) + zo, (J["kind"][i].astype(np.int64) << 40) + J["id"][i]), rough=rough, cells=np.bincount(new)[new], w=fr["w"][own], v=fr["vel"][own], w2=fr["w"][far], v2=fr["vel"][far], prior=np.c_[np.tile(1 / fr["sr"][own, None] ** 2, 3), np.tile(1 / fr["sm"][own, None] ** 2, 3)], stretch=st[at[:-1]], zone=zone, walk=np.full(len(own), wi), src=fr["src"][own], old=fr["old"][own])


def lined(Q, th, mix=0.):
    """mix: how much of a cell's miss is the twin's own roughness (causes()), so much of it is laid to the distance it is a share of.
    What each cause does to each cell, about an age and a bend already guessed (th): the ray is turned and the camera moved
    by that much first, for a tenth of a second at 60 degrees a second is no small turn. -> G, J, y, sd"""
    f = np.repeat(np.arange(len(Q["at"]) - 1), np.diff(Q["at"])); n, w, v = Q["n"], Q["w"][f], Q["v"][f]; d = Q["d"] + th[2] * Q["db"] + th[8] * Q["dl"]; a = np.cross(w, d) * th[0]; d = d + a + np.cross(w, a) * th[0] / 2; dot = lambda x, y: (x * y).sum(1); dn = dot(n, d); long = np.linalg.norm(d, axis=1); flat = -dn < .15 * long; dn = np.where(flat, -.15 * long, dn); t = np.maximum((Q["q"] - dot(n, v) * th[0]) / dn, .2)
    sweep = lambda w, v: (-dot(n, v) - t * dot(n, np.cross(w, d))) / dn; of = lambda k: np.where(Q["kind"] == k, 1 / dn, 0.); G = np.stack([sweep(w, v), sweep(Q["w2"][f], Q["v2"][f]), -t * dot(n, Q["db"]) / dn, (far := t + mix * np.clip(Q["Z"] - t, -.1 * t, .1 * t)), far * (far * long - 10 / FT) * FT / 10, of(WALL), of(EARTH), of(TRUNK), -t * dot(n, Q["dl"]) / dn], 1)
    sd = np.sqrt((.02 * t) ** 2 + (.6 / IN) ** 2 + (.5 / IN / -dn) ** 2) * np.sqrt(np.maximum(1, Q["cells"] / 25.)); return G, np.c_[-t[:, None] * np.cross(d, n) / dn[:, None], -n / dn[:, None]], Q["Z"] - t + G[:, 0] * th[0] + G[:, 2] * th[2] + G[:, 8] * th[8], np.where(flat, 1e3, sd)


def together(Q):
    """Frames of several walks as one."""
    Q = [q for q in Q if q]
    return dict({k: np.concatenate([q[k] for q in Q]) for k in Q[0] if k != "at"}, at=np.r_[0, np.cumsum(np.concatenate([np.diff(q["at"]) for q in Q]))].astype(np.int64)) if Q else None


def causes(Q, pick=None, n=None, fair=True):
    """The one sum over the frames of Q (pick: a mask of frames). -> what `sure` says of CAUSES (at, lo, hi arrays), or None.
    fair: A SIZE FITTED AS A SLOPE ON THE TWIN'S OWN DISTANCE READS SHORT BY THE TWIN'S OWN ROUGHNESS (the reviewer's 10b; ground 1.3
    in rough made a faultless phone 0.6% short, four yards of four), and one fitted on the phone's distance long by the phone's.
    So each cell is laid at a distance between the two by whose noise its miss is, the twin's said error against the whole, and
    half of that is taken: neighbours share much of the said error, which the pieces' and the frames' own offsets then take (all
    of it read 0.4% long where none read 0.6% short). What it moved is said as unsureness (report)."""
    if Q is not None and pick is not None:
        f = np.flatnonzero(pick); k = np.flatnonzero(np.repeat(pick, np.diff(Q["at"]))); Q = dict({m: v[k] if m in ("n", "d", "db", "dl", "q", "Z", "kind", "piece", "rough", "cells") else v[f] for m, v in Q.items() if m != "at"}, at=np.r_[0, np.cumsum(np.diff(Q["at"])[f])].astype(np.int64)) if len(f) else None
    if Q is None or len(Q["at"]) < 21:
        return None
    # A WALL STANDS WHERE THE TWIN HAS IT TO AN INCH, and an inch at 8 ft is a size of 1%: so each face, each trunk and each tile of
    # ground may stand off by its own (held to PIECE_M), and a size is what the SAME piece says from near and from far
    F, C = len(Q["at"]) - 1, len(LOOSE); _, pc, many = np.unique(Q["piece"], return_inverse=True, return_counts=True); order = np.argsort(np.argsort(-many, kind="stable")); pc = np.minimum(order[pc.ravel()], MOST_PIECES).astype(np.int64); n_ = int(pc.max()) + 1; P = np.diag(np.r_[1 / LOOSE ** 2, np.full(n_, 1 / PIECE_M ** 2)]); th = np.zeros(C + n_)
    u, first, unit = np.unique(np.stack([Q["stretch"], Q["zone"]], 1), axis=0, return_index=True, return_inverse=True)[:3]; unit = unit.ravel().astype(np.int64); cut = np.linspace(0, F, 5 if F >= 16 else 2).astype(int)
    mix = 0.; fi = np.repeat(np.arange(F), np.diff(Q["at"]))
    for go in range(10):
        G, J, y, sd = lined(Q, th, mix); gp = (G[:, 5] + G[:, 6] + G[:, 7]).copy(); parts = [(np.zeros((len(u), C + n_, C + n_)), np.zeros((len(u), C + n_))) for _ in cut[1:]]
        with ThreadPoolExecutor(4) as ex:                                                  # (each hand its own sums: frames of one unit may fall to two)
            list(ex.map(lambda k: _sums(cut[k], cut[k + 1], Q["at"], G, J, pc, gp, y, sd, Q["prior"], th, unit, *parts[k]), range(len(parts))))
        A, h = sum(a for a, _ in parts), sum(b for _, b in parts); new = np.linalg.solve(A.sum(0) + P, h.sum(0)); still = np.abs(new - th)[:C].max() < 2e-4; th = new
        if fair and go == 1:                                                               # whose noise the misses are, each frame's own shift out of them
            dn, t = 1 / np.maximum(np.abs(gp), 1e-6), G[:, 3]; e = (y - G @ th[:C] - gp * th[C + pc]) * dn; o = np.lexsort((e, fi)); e = (e - e[o][(Q["at"][:-1] + np.diff(Q["at"]) // 2)][fi]) / dn; own = (Q["rough"] / dn) ** 2; a, b = .002, .4
            for _ in range(20):
                m = np.sqrt(a * b); a, b = (m, b) if np.median(e * e / ((m * t) ** 2 + own)) > .455 else (a, m)
            mix = .5 * own / ((a * t) ** 2 + own)
        elif still:
            break
    A = A.reshape(len(u), -1); half = float(np.median(Q["half"])); wide = lambda x: np.append(x, np.degrees((x[2] * BEND * half ** 3 + x[8] * LONGER * half) / (1 + half * half)))
    return TC.sure(lambda w: wide(np.linalg.solve((w @ A).reshape(P.shape) + P, w @ h)[:C]), Q["stretch"][first], Q["zone"][first], n=n or DRAWS)


# ---------------------------------------------------------------- the lag: cameras slid along the path, and the old grids

def slid(tw, W, fr, box, rng, most=350, each=250):
    """Each frame's camera carried along the phone's own path by TAUS seconds; the phone's depths stay as they are. How ill
    each cell then agrees, 0 to 1 (1: 10% off or worse), at each. Two kinds of cell: of a slanted surface that stays the
    same all the way, and those an EDGE sweeps over (another thing at one end than at the other). -> rows, or None"""
    rate = fr["turn"]; p = W.p; b = p["t"][p["broken"]]; free = np.ones(len(rate), bool) if not len(b) else np.abs(fr["t"][:, None] - b[None]).min(1) > .8; raw = fr["src"] != SMOOTH; out = []
    for still, m in ((False, free & raw & (rate > 12)), (True, free & raw & (rate < 3))):
        f = np.flatnonzero(m); f = np.sort(rng.choice(f, min(len(f), most if not still else most // 3), replace=False))
        if len(f) < 10:
            continue
        k = np.concatenate([(lambda a: np.sort(rng.choice(a, min(len(a), each), replace=False)))(np.arange(fr["at"][q], fr["at"][q + 1])) for q in f]); k = k[np.nan_to_num(fr["conf"][k], nan=.3) >= .2]; fi = np.searchsorted(fr["at"], k, side="right") - 1; new = np.searchsorted(f, fi); at = np.r_[0, np.cumsum(np.bincount(new, minlength=len(f)))].astype(np.int64)
        t, gl, lens, uv, Z = fr["t"][f], fr["gl"][f], np.ascontiguousarray(fr["lens"][f]), np.ascontiguousarray(fr["uv"][k]), fr["z"][k] * W.size; R0, C0 = W.tr.at(t); loss, whose = [], []; ok = np.ones(len(k), bool)
        for tau in TAUS:
            R1, C1 = W.tr.at(t + tau); T = R1 @ np.swapaxes(R0, -1, -2); M = TP.camera(p, TL.four(T @ gl[:, :3, :3], C1 + np.einsum("nij,nj->ni", T, gl[:, :3, 3] - C0)), t); o = np.ascontiguousarray(M[:, :3, 3]); D = rays(M, lens, at, uv, tw.k); tt, kind, ident, _, good, N, _, _, _ = cast(o, at, D, tw.T)
            ok &= good
            if tau == 0:
                L = np.linalg.norm(D, axis=1); cos = np.clip(-(N * D).sum(1) / L, 1e-3, 1); way, _ = way_to(o, at, D, np.where(kind > 0, tt, np.inf), cos, tw.air); ok &= way == 0; lean = np.degrees(np.arccos(cos)); P = o[new] + D * np.where(kind > 0, tt, 0)[:, None]
            with np.errstate(all="ignore"):
                loss.append(np.minimum(np.abs(np.log(Z / tt)) / .10, 1).astype(np.float32))
            whose.append(kind.astype(np.int64) << 32 | np.maximum(ident, 0) * (kind != EARTH) * (kind != DECK))
        loss, whose = np.stack(loss, 1), np.stack(whose, 1); same = (whose == whose[:, :1]).all(1); ok &= TC.open_only(P[:, 0], P[:, 2], box) & (~same | (lean > 30)); st, zo = TC.units(W.id, t[new], P[:, 0], P[:, 2])
        out.append(dict(loss=loss[ok], edge=~same[ok], still=np.full(int(ok.sum()), still), stretch=st[ok], zone=zo[ok], src=fr["src"][f][new][ok]))
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]} if out else None


def best_tau(S, m, n=None):
    """Where along TAUS the cells agree best (s), and how much worse the ends are; as `sure` says."""
    if S is None or m.sum() < 300:
        return None
    i = np.flatnonzero(m); i = i if len(i) <= MOST else np.sort(np.random.default_rng(1).choice(i, MOST, replace=False)); L, st, zo = S["loss"][i], S["stretch"][i], S["zone"][i]

    def stat(w):
        c = w @ L / w.sum(); j = int(np.clip(np.argmin(c), 1, len(c) - 2)); a, b, d = c[j - 1:j + 2]; q = a - 2 * b + d; return np.array([TAUS[j] + (TAUS[1] - TAUS[0]) * (np.clip((a - d) / (2 * q), -1, 1) if q > 1e-9 else 0), max(c[0], c[-1]) - c.min(), c[len(c) // 2] - c.min()])
    return TC.sure(stat, st, zo, TC.even(st, zo), n=n or DRAWS)


def old_grids(tw, W, box, rng):
    """THE LAG OF THE OLD WALKS: each raw grid whose own camera was found, read four ways with the same millimetres: as it was
    written (from the picture's camera), put right, turned the wrong way by as much, and from one lag for all. -> rows, or None"""
    z = W.z; rows = [r for r in np.flatnonzero((z["kind"] == "rdepth") & z["ok"] & (z["how"] == 1)) if str(z["name"][r]) in W.keys and str(z["name"][r]) in W.when]
    if len(rows) < 10:
        return None
    t = np.array([W.when[str(z["name"][r])] for r in rows]); tb = z["b_t"][z["batch"][rows]] + z["b_tau"][z["batch"][rows]].astype(float); (g1, s1, r1), (g2, s2, _) = W.good(t), W.good(tb); k = np.flatnonzero(g1 & g2 & (np.abs(tb - t) < 1.2)); K = [W.keys[str(z["name"][r])] for r in rows]; read, cells = [], []
    for q in k:
        G = TL.read_grid(os.path.join(W.grids, str(z["name"][rows[q]]).rsplit(".", 1)[0] + ".rdepth"))
        if G is not None:
            c = np.arange(TL.NX * TL.NY); c = c[(c % TL.NX % 4 == q % 4) & (c // TL.NX % 4 == q // 2 % 4)]; c = c[(G[0][c] > 0) & (np.nan_to_num(G[1][c], nan=.3) >= .2)]; read.append(q); cells.append((c, G[0][c]))
    if len(read) < 10:
        return None
    k = np.array(read); n = np.array([len(c) for c, _ in cells]); at = np.r_[0, np.cumsum(n)].astype(np.int64); fi = np.repeat(np.arange(len(k)), n); uv = TL.CELL_UV[np.concatenate([c for c, _ in cells])]; dist = np.concatenate([d for _, d in cells])
    pic = np.array([TL.four(K[q]["_R"], K[q]["_C"]) for q in k]); own, Lo, Lp, page = z["gl"][rows][k], z["lens"][rows][k], np.array([K[q]["_L"] for q in k]), z["page"][rows][k]; Rk, Ck = W.tr.at(np.array([K[q]["t"] for q in k])); R0, C0 = W.tr.at(t[k]); rel = np.linalg.inv(pic); back = pic @ np.linalg.inv(rel @ own); pb = 2 * pic[:, :3, 3] - page

    def read_as(gl, L, pg, tt):
        r = np.einsum("nij,nj->ni", gl[fi, :3, :3], TL.rays(uv, L[fi].T)); D = gl[fi, :3, 3] - pg[fi]; a, b, g = (r * r).sum(1), (r * D).sum(1), (D * D).sum(1) - dist ** 2; q = b * b - a * g; Z = np.where(q > 0, (-b + np.sqrt(np.maximum(q, 0))) / a, np.nan)
        M = TP.camera(W.p, gl, tt); o = np.ascontiguousarray(M[:, :3, 3]); D = rays(M, np.ascontiguousarray(L), at, uv, tw.k); tt_, kind, ident, _, good, N, _, _, _ = cast(o, at, D, tw.T); hit = kind > 0; L_ = np.linalg.norm(D, axis=1); T = np.where(hit, tt_, np.nan); cos = np.clip(-(N * D).sum(1) / L_, 1e-3, 1); way, _ = way_to(o, at, D, np.where(hit, tt_, np.inf), cos, tw.air)
        return dict(off=(Z * W.size - T) * L_ * cos, ok=good & (way == 0) & (cos > np.cos(np.radians(LEAN))) & np.isfinite(Z), L=T * L_, D=D, N=N, rel=np.abs(Z * W.size / T - 1), P=o[fi] + D * np.nan_to_num(T)[:, None])
    A, B, C = read_as(pic, Lp, pic[:, :3, 3], t[k]), read_as(own, Lo, page, tb[k]), read_as(back, Lo, pb, t[k]); turn = TL.unturn(pic[:, :3, :3] @ np.swapaxes(own[:, :3, :3], -1, -2)); turn = np.einsum("nij,nj->ni", TP.moment(W.p, tb[k])[1], turn); one = []
    for lag in np.arange(0, .61, .1):
        R1, C1 = W.tr.at(t[k] + lag); T = R1 @ np.swapaxes(R0, -1, -2); q = read_as(TL.four(T @ pic[:, :3, :3], C1 + np.einsum("nij,nj->ni", T, pic[:, :3, 3] - C0)), Lp, Ck, t[k]); one.append(np.where(q["ok"], np.abs(q["off"]), np.nan))
    ok = A["ok"] & B["ok"] & TC.open_only(B["P"][:, 0], B["P"][:, 2], box); st, zo = TC.units(W.id, t[k][fi], B["P"][:, 0], B["P"][:, 2])
    return dict(was=np.abs(A["off"])[ok], now=np.abs(B["off"])[ok], back=np.where(C["ok"], np.abs(C["off"]), np.nan)[ok], one=np.stack(one, 1)[ok], sweep=np.abs(B["L"] / np.linalg.norm(B["D"], axis=1) * (np.cross(turn[fi], B["D"]) * B["N"]).sum(1))[ok], turn=np.degrees(np.linalg.norm(turn, axis=1))[fi][ok], gross_was=((A["rel"] > GROSS) & (A["rel"] * A["L"] > GROSS_M))[ok], gross_now=((B["rel"] > GROSS) & (B["rel"] * B["L"] > GROSS_M))[ok], stretch=st[ok], zone=zo[ok], pictures=np.full(int(ok.sum()), len(k)))


# ---------------------------------------------------------------- numbers, and how sure

class Rows:
    """The judged cells of all walks, and the numbers taken from them: every (stretch, zone) counts alike, and in it every
    square foot of a surface once, whatever its number of cells."""

    def __init__(self, D, draws=DRAWS):
        self.D, self.n, self.draws = D, len(D["t"]), draws; self.core = (D["kind"] != PLANT) & ~D["edge"] & (D["kind"] != ROOF); self.err = D["ar"] - np.clip(D["ar"], D["near_side"], D["far_side"])
        self.ln = np.log(D["ar"] / D["true"]); b = np.log(D["bent"]); self.straight, self.curved = (self.ln + b, self.ln) if D.get("used_bent") else (self.ln, self.ln - b)
        # WHAT A RULE IS READ FROM: a wall's or the ground's cell where right or wrong may be said; a tree label's point in the air,
        # said or not. Grossly wrong is a coarser question, so a less sure judge may answer it (coarse)
        self.plant = D["kind"] == PLANT; tree = D["group"] == 2; self.asked = (self.core & D["told"]) | (self.plant & tree)
        with np.errstate(invalid="ignore"):
            self.coarse = ~self.plant & ~D["edge"] & (D["e_judge"] <= .5 * np.maximum(GROSS_M, GROSS * D["true"]))
        # BY THE PHONE'S OWN DISTANCE a cell weighs one over the cells its square foot of the twin got in that stretch AT WHATEVER
        # distance: weighed bin by bin, the few drawn 4 ft short of a far wall made a near bin of their own and counted as many
        # as all that were right there (made-up walls 94% right read 64%). A point of the air weighs one
        self.own = np.ones(self.n); i = np.flatnonzero(~self.plant)
        if len(i):
            u = np.unique(D["patch"][i], return_inverse=True)[1].ravel().astype(np.int64); k = ((D["stretch"][i].astype(np.int64) - int(D["stretch"].min())) * (int(u.max()) + 1) + u) * 2 + (D["src"][i] == LIVE); v, c = np.unique(k, return_inverse=True, return_counts=True)[1:]; self.own[i] = 1 / c[v.ravel()]
        # A TREE'S POINT IS CALLED RIGHT BY ONE BOX AND WRONG ONLY BY NINE HUNDRED EMPTY ONES, and among bare branches most boxes say
        # nothing: the share said wrong is far too low. The same points put 5 and 15 ft wrong on purpose say how low, bin by bin
        self.good, self.bad = D["right"].astype(float), D["gross"].astype(float); i = np.flatnonzero(self.asked & tree)
        if len(i):
            w = self.own[i]; k = bins({n: D[n][i] for n in ("src", "conf", "ar")}) + NOQ * NOD * (D["src"][i] == LIVE); can = np.bincount(k, w * (D["moved"][i] + D["moved3"][i]) / 2) / np.maximum(np.bincount(k, w), 1e-12); self.bad[i] = self.bad[i] / np.maximum(can[k], .1); self.good[i] = 1 - self.bad[i]

    def pick(self, m):
        i = np.flatnonzero(m); return i if len(i) <= MOST else np.sort(np.random.default_rng(len(i)).choice(i, MOST, replace=False))

    def weigh(self, i):
        s, z = self.D["stretch"][i], self.D["zone"][i]; p = self.D["patch"][i]; _, u = np.unique(p, return_inverse=True); _, v, c = np.unique(s.astype(np.int64) * (u.max() + 1) + u, return_inverse=True, return_counts=True); return TC.even(s, z, 1 / c[v])

    def middle(self, v, m, spread=False, n=None):
        """The middle of v over m (spread: 1.48 times the middle distance off the middle, instead)."""
        i = self.pick(m & np.isfinite(v))
        if len(i) < 30:
            return None
        x = v[i].astype(float)
        if spread:
            x = 1.4826 * np.abs(x - TC.middle(x, self.weigh(i)))
        o = np.argsort(x, kind="stable"); i, x = i[o], x[o]

        def stat(w):
            c = np.cumsum(w); return x[min(len(x) - 1, np.searchsorted(c, .5 * c[-1]))]
        return TC.sure(stat, self.D["stretch"][i], self.D["zone"][i], self.weigh(i), n=n or self.draws)

    def share(self, v, m, n=None, own=False):
        """The share of m where v is so (own: weighed for a bin by the phone's own distance)."""
        i = self.pick(m)
        if len(i) < 30:
            return None
        x = v[i].astype(float); return TC.sure(lambda w: x @ w / w.sum(), self.D["stretch"][i], self.D["zone"][i], self.own[i] if own else self.weigh(i), n=n or self.draws)

    def trees(self, m):
        """Points of the air over m: (share right; how often one put wrong on purpose is called wrong; share wrong; share right at
        the most; at the least). Of all asked, the share called wrong over how often the twin can call one wrong. How far off the
        wrong ones are is not known, and those in the open behind a tree are told better than most: made-up points 65% wrong came
        out 60% of those it said a word on and 86 to 100% made up for. So the most is what it said, the least the most made up."""
        i = self.pick(m)
        if len(i) < 30:
            return None
        x, y, z, t = (self.D[n][i].astype(float) for n in ("gross", "moved", "moved3", "told"))

        def stat(w):
            w = w / w.sum(); a, b, c = x @ w, y @ w, z @ w; of = lambda k: min(1., a / k) if k >= .1 else np.nan; q = of((b + c) / 2); return np.array([1 - q, (b + c) / 2, q, 1 - a / max(t @ w, 1e-9), 1 - of(min(b, c))])
        return TC.sure(stat, self.D["stretch"][i], self.D["zone"][i], self.own[i], n=self.draws)


def tell(s, scale=1., d=1, sign=True, k=0):
    """at (lo to hi), "?" where too few stretches or zones speak to say."""
    if s is None or not np.isfinite(float(np.ravel(s["at"])[k])):
        return "-"
    f = "+" if sign else ""; a, lo, hi = (float(np.ravel(s[q])[k]) * scale for q in ("at", "lo", "hi")); lo, hi = min(lo, hi), max(lo, hi); return f"{a:{f}.{d}f} ({lo:{f}.{d}f} to {hi:{f}.{d}f}){'?' if s['thin'] else ''}"


def low(s, k=0):
    return float(np.ravel(s["lo"])[k]) if s is not None and not s["thin"] else -np.inf


def high(s, k=0):
    return float(np.ravel(s["hi"])[k]) if s is not None and not s["thin"] else np.inf


def lay(say, head, parts, sep="; ", most=870):
    """A line of many parts, broken before it is too long for the log."""
    line = head
    for p in parts:
        if len(line) + len(p) + 2 > most:
            say(line); line = "      "
        line += p + sep
    say(line[:-len(sep)] + ("." if sep == "; " else ""))


def folds(D, box):
    """(tested cells, cells a rule may be fitted on) by turns: another walk AND another part of the lot; one walk alone: another part of the lot."""
    names = D["names"]; base = np.array([TC.REPLAY_OF.get(n, n) for n in names])[D["walk"]]; ws = np.unique(base)
    for w in ws:
        for f in ((TC.LOCK_BOX,) if box else range(3)):
            test = (base == w) & (D["fold"] == f); train = ((base != w) | (len(ws) == 1)) & (D["fold"] != f) & (D["fold"] != TC.LOCK_BOX)
            if test.sum() >= 30 and train.sum() >= 200:
                yield test, train


def mended(ln, near, w, rounds=12):
    """ln(true / the phone's) = a + b (distance - 10 ft), by least absolute misses."""
    X = np.stack([np.ones(len(ln)), near], 1); u = w.copy()
    for _ in range(rounds):
        c = np.linalg.solve((X * u[:, None]).T @ X + 1e-9 * np.eye(2) * u.sum(), (X * u[:, None]).T @ ln); u = w / np.maximum(np.abs(ln - X @ c), .004)
    return c


def table_today(D):
    """The rates of trust-table.json for each picture cell, by surfaces.py's own bins (cloud_study.py _trust_key), nan where it says nothing."""
    T = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trust-table.json")))["rates"], float); T[T < 0] = np.nan; h = D["high"]; g = np.where(np.abs(h) <= .2, 0, np.where((D["group"] == 0) & (h > -.5) & (h <= 4), 1, np.where(D["group"] == 2, 2, 3))); q = (D["ar"] < 6).astype(int) + (D["src"] == RAW)
    k = (((g * 3 + q) * 5 + np.digitize(D["seen"], [2, 3, 5, 10])) * 5 + np.digitize(D["ar"], [2, 4, 6, 8])) * 3 + np.digitize(np.nan_to_num(h), [2.5, 6.]); return np.where(np.isfinite(h), T[k] / 100, np.nan), g, q


def today(D):
    """The picture cells surfaces.py keeps today (12 m; the label at least half sure; a tree past 13 ft only when near and raw,
    or put there by four pictures; the trust table, a tree's bar 0.25, the rest's 0.5, the ground's none)."""
    r, g, q = table_today(D); tree = g == 2; far = tree & (D["ar"] > 4) & (q < 2); drop = (np.nan_to_num(r, nan=1.) < np.where(tree, .25, .5)) & (g != 0) & (q < 2) & ~far; return (D["ar"] <= 12) & D["lsure"] & ~(far & (D["seen_tree"] < 4)) & ~drop


def taken(D, i):
    """Rows i of the cells (the walks' names go along)."""
    return {k: (v[i] if np.ndim(v) and k != "names" else v) for k, v in D.items()}


def bins(D):
    return quality(D["src"], D["conf"]) * NOD + np.digitize(D["ar"], OWN[1:-1])


def rates(b, right, w, unit, n=NOQ * NOD):
    """Each bin's share right, drawn toward its distance's own as if four stretches more said that, and never rising with
    distance: so a rule made of it is a reach for each quality, no more."""
    a, c = np.bincount(b, w * right, n).reshape(NOQ, NOD), np.bincount(b, w, n).reshape(NOQ, NOD); u = np.bincount(np.unique(np.stack([b, unit], 1), axis=0)[:, 0], minlength=n).reshape(NOQ, NOD); whole = a.sum() / max(c.sum(), 1e-12); of = lambda x, y, k, to: (np.where(y > 0, x / np.maximum(y, 1e-12), 0) * k + 4 * to) / (k + 4)
    p = of(a, c, u, of(a.sum(0), c.sum(0), u.sum(0), whole)); c = c + 1e-9
    for q in range(NOQ):                                                                    # neighbours that rise are made one
        run = []
        for v, m in zip(p[q], c[q]):
            run.append([v, m, 1])
            while len(run) > 1 and run[-2][0] < run[-1][0]:
                v2, m2, k2 = run.pop(); v1, m1, k1 = run.pop(); run.append([(v1 * m1 + v2 * m2) / (m1 + m2), m1 + m2, k1 + k2])
        p[q] = np.repeat([r[0] for r in run], [r[2] for r in run])
    return p.ravel()


def reaches(p, bar, can):
    """By quality, in words: which distances to keep, which to let go, and where the twin has no word (can: the bins it may judge)."""
    out = []
    for q in range(NOQ):
        state = ["no word" if not can[q * NOD + d] else "keep" if p[q * NOD + d] >= bar else "let go" for d in range(NOD)]; run = []
        for d, x in enumerate(state):
            run = run[:-1] + [(x, run[-1][1], d + 1)] if run and run[-1][0] == x else run + [(x, d, d + 1)]
        out.append(", ".join(x if (i, j) == (0, NOD) else f"{x} {ft(OWN[i], OWN[j])}" for x, i, j in run))
    return out


def rule_against_today(R, m, keep, can, box, n=None):
    """THE BEST SIMPLE RULE AT THE SAME AMOUNT KEPT: a reach for each quality, the bins taken best first by their share right
    on other walks and other parts of the lot, until as much surface is kept as today (each square foot once a stretch).
    can: the bins (quality x distance) the twin may judge; no other bin has a say or is changed.
    -> dict of S (`sure` of: today's share kept, right, the new's right, their difference, today's grossly wrong, the new's,
    their difference, how much more could be kept at today's share grossly wrong, what of today's it lets go, and how much more is
    then grossly wrong where it was not fitted), or None"""
    D = R.D; i = np.flatnonzero(m & can[bins(D)]); i = i if len(i) <= 3 * MOST else np.sort(np.random.default_rng(5).choice(i, 3 * MOST, replace=False)); D = taken(D, i)
    if len(i) < 300:
        return None
    unit = D["stretch"].astype(np.int64) * 1_000_003 + D["zone"]; w = R.own[i]; b, old, right, gross = bins(D), keep[i], R.good[i], R.bad[i]; new, more, tested = (np.zeros(len(i), bool) for _ in range(3))
    for test, train in folds(D, box):
        p = rates(b[train], right[train], w[train], unit[train]); q = np.flatnonzero(test); o = q[np.lexsort((D["ar"][q], -p[b[q]]))]; c = np.cumsum(w[o]); had = (w[q] * old[q]).sum(); new[o[c <= had + 1e-9]] = True; tested[q] = True
        u = np.flatnonzero(train); u = u[np.lexsort((D["ar"][u], -p[b[u]]))]; j = np.flatnonzero(np.cumsum(w[u] * gross[u]) <= np.cumsum(w[u]) * (w[u] * old[u] * gross[u]).sum() / max(1e-9, (w[u] * old[u]).sum()) + 1e-9)
        if len(j):                                                                          # (how far it may go is read where it was fitted, never where it is tried)
            z = u[j[-1]]; more[q] = (p[b[q]] > p[b[z]] + 1e-12) | ((np.abs(p[b[q]] - p[b[z]]) <= 1e-12) & (D["ar"][q] <= D["ar"][z]))
    k = np.flatnonzero(tested)
    if len(k) < 300:
        return None
    x, y, a, b_, s = right[k], gross[k], old[k].astype(float), new[k].astype(float), more[k].astype(float); of = lambda v, u, w: (v * u) @ w / max(1e-12, u @ w)
    f = lambda w: np.array([a @ w / w.sum(), of(x, a, w), of(x, b_, w), of(x, b_, w) - of(x, a, w), of(y, a, w), of(y, b_, w), of(y, b_, w) - of(y, a, w), min(9.99, s @ w / max(1e-12, a @ w) - 1), of(1 - b_, a, w), of(y, s, w) - of(y, a, w)]); S = TC.sure(f, D["stretch"][k], D["zone"][k], w[k], n=n or R.draws)
    tr = D["fold"] != TC.LOCK_BOX; p = rates(b[tr], right[tr], w[tr], unit[tr]); o = np.lexsort((D["ar"], -p[b])); c = np.cumsum(w[o]); bar = p[b[o[min(len(o) - 1, np.searchsorted(c, (w * old).sum()))]]]
    return dict(S=S, reach=reaches(p, bar, can), bar=bar, n=len(k))


# ---------------------------------------------------------------- which signal says what

def signals(D, cause):
    """What may tell a right cell from a wrong one, as groups of columns. cause: those only the twin knows are in too."""
    d = np.log(np.maximum(D["ar"], .3) * FT / 10); c = np.nan_to_num(D["conf"], nan=0.); sm = (D["src"] == SMOOTH).astype(float); turn = np.minimum(D["turn"] / 30, 3); out = {"its distance": np.stack([d, d * d], 1), "its confidence": np.stack([c, c * c], 1), "raw or smoothed": sm[:, None], "the phone's label": np.stack([D["group"] == g for g in range(3)], 1).astype(float), "how fast the phone turned": np.stack([turn, turn * turn], 1),
         "where in the picture": np.stack([(D["u"] - .5) ** 2, (D["v"] - .5) ** 2, D["v"] - .5], 1), "late in the day": D["late"][:, None].astype(float)}
    if cause:
        a = D["angle"] / 45; out["the angle it is met at (only the twin knows)"] = np.stack([a, a * a], 1); out["wall, ground or trunk (only the twin knows)"] = np.stack([D["kind"] == k for k in (WALL, EARTH, TRUNK)], 1).astype(float)
    return out


def logit(X, y, w, rounds=8):
    X = np.c_[np.ones(len(X)), X]; b = np.zeros(X.shape[1]); w = w / w.sum(); P = 1e-4 * np.eye(len(b)); P[0, 0] = 1e-9
    for _ in range(rounds):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); v = w * np.maximum(p * (1 - p), 1e-4); s = np.linalg.solve((X * v[:, None]).T @ X + P, X.T @ (w * (y - p)) - P @ b); b = b + np.clip(s, -4, 4)
        if np.abs(s).max() < 1e-4:
            break
    return b


def which_signals(R, m, box, cause=True):
    """A small model of "right", fitted and tested as folds() says; each signal then left out. -> (what all are worth over
    none, {signal: what is lost without it}), in held-out log-loss, each a `sure`."""
    D = R.D; i = R.pick(m); sub = taken(D, i); w = R.weigh(i); y = sub["right"].astype(float); S = {k: (v - v.mean(0)) / np.maximum(v.std(0), 1e-6) for k, v in signals(sub, cause).items() if v.std(0).max() > 1e-6}; loss = {k: np.full(len(i), np.nan) for k in ["none", "all", *S]}
    ll = lambda b, X, y: -np.log(np.clip(np.where(y > 0, p := 1 / (1 + np.exp(-np.clip(np.c_[np.ones(len(X)), X] @ b, -30, 30))), 1 - p), 1e-6, 1))
    for test, train in folds(sub, box):
        for k in loss:
            X = np.concatenate([np.zeros((len(i), 0))] + [v for n, v in S.items() if k != "none" and n != k], 1); loss[k][test] = ll(logit(X[train], y[train], w[train]), X[test], y[test])
    t = np.isfinite(loss["all"])
    if t.sum() < 300:
        return None
    s = lambda a, b: TC.sure(lambda u: (a - b)[t] @ u / u.sum(), sub["stretch"][t], sub["zone"][t], w[t], n=R.draws); return s(loss["none"], loss["all"]), {k: s(loss[k], loss["all"]) for k in S}


def same_patch(R, m, v):
    """WITHIN THE SAME SQUARE FOOT, SEEN BY THE SAME WALK: what each signal does to v with the others and the place held. ->
    (names, `sure`)"""
    D = R.D; i = R.pick(m & np.isfinite(v)); cols = {"10 ft farther off": D["true"][i] * FT / 10, "0.5 more confidence": np.nan_to_num(D["conf"][i], nan=.5) / .5, "smoothed, not raw": (D["src"][i] == SMOOTH).astype(float), "30 degrees more aslant": D["angle"][i] / 30, "30 degrees a second more turning": np.minimum(D["turn"][i], 90) / 30}
    _, g, c = np.unique(np.stack([D["walk"][i].astype(np.int64), D["patch"][i]], 1), axis=0, return_inverse=True, return_counts=True); g = g.ravel(); X = np.stack(list(cols.values()), 1).astype(float); y = v[i].astype(float); w = R.weigh(i); sw = np.maximum(np.bincount(g, w), 1e-12); mean = lambda a: (np.bincount(g, w * a) / sw)[g]; X = X - np.stack([mean(a) for a in X.T], 1); y = y - mean(y); k = c[g] >= 2
    if k.sum() < 300:
        return None
    X, y, w, st, zo = X[k], y[k], w[k], D["stretch"][i][k], D["zone"][i][k]; big = np.average(X ** 2, axis=0, weights=w); told = np.flatnonzero(big > 1e-3); X = X[:, told]; names = [list(cols)[j] for j in told]
    if not len(told):
        return None
    return names, TC.sure(lambda u: np.linalg.solve((X * u[:, None]).T @ X + 1e-9 * u.sum() * np.eye(len(told)), (X * u[:, None]).T @ y), st, zo, w, n=R.draws)


def pairs(D):
    """Cells that hold both a raw and a smoothed depth of the same snapshot: their rows, (raw, smoothed)."""
    key = (D["walk"].astype(np.int64) << 44) | (np.maximum(D["pic"], 0).astype(np.int64) << 16) | D["cell"]; a, b = np.flatnonzero(D["src"] == RAW), np.flatnonzero((D["src"] == SMOOTH) & D["pair"])
    _, i, j = np.intersect1d(key[a], key[b], return_indices=True); return a[i], b[j]


def correction(R, m, box, own, by_conf=False):
    """A FACTOR AND A SLOPE ON THE PHONE'S OWN DISTANCE, fitted on training cells, tried on held-out ones: how much smaller the
    middle miss gets, as a share. own: fitted on the same walk's other places; else on other walks' other places. -> (`sure`
    (gain, middle miss before, after, the gain on walls and trunks alone, on the ground alone), the numbers all open cells give).
    BOTH KINDS HAVE TO GAIN: a twin whose ground lies an inch and a half high (the captures' snow) asks for a size 2% less, and
    gets a fifth off the miss by it, with a phone that is faultless."""
    D = R.D; i = R.pick(m); sub = taken(D, i); w = R.weigh(i); ln, x = -R.ln[i].astype(float), (sub["ar"] - 10 / FT).astype(float); after = np.full(len(i), np.nan); c = (np.nan_to_num(sub["conf"], nan=0) >= .5).astype(int) if by_conf else np.zeros(len(i), int)
    for test, train in folds(sub, box):
        if own:
            train = (sub["fold"] != TC.LOCK_BOX) & np.isin(sub["walk"], np.unique(sub["walk"][test])) & (sub["fold"] != sub["fold"][test][0])
        for q in np.unique(c[test]):
            a, b = train & (c == q) & (np.abs(ln) < .15), test & (c == q)                     # (fitted on cells nearly right: one that saw another thing has no size to put right)
            if a.sum() >= 200:
                k = mended(ln[a], x[a], w[a]); after[b] = ln[b] - k[0] - k[1] * x[b]
    t = np.isfinite(after)
    if t.sum() < 300:
        return None
    A, B = np.abs(ln[t]), np.abs(after[t]); oa, ob = np.argsort(A), np.argsort(B); mid = lambda v, o, u: v[o][min(len(v) - 1, np.searchsorted(c_ := np.cumsum(u[o]), .5 * c_[-1]))]
    up = np.isin(sub["kind"][t], (WALL, TRUNK)); less = lambda u: 1 - mid(B, ob, u) / max(mid(A, oa, u), 1e-9) if u.sum() > 0 else np.nan
    f = lambda u: np.array([less(u), mid(A, oa, u), mid(B, ob, u), less(u * up) if up.sum() >= 300 else np.nan, less(u * ~up) if (~up).sum() >= 300 else np.nan]); o = sub["fold"] != TC.LOCK_BOX
    return TC.sure(f, sub["stretch"][t], sub["zone"][t], w[t], n=R.draws), [mended(ln[a], x[a], w[a]) for q in np.unique(c) for a in [o & (c == q) & (np.abs(ln) < .15)] if a.sum() >= 200]


# ---------------------------------------------------------------- the report

SURF = {WALL: "walls", EARTH: "ground", TRUNK: "trunks", DECK: "decks"}


def ft(a, b):
    return f"{a * FT:.0f}-{b * FT:.0f} ft" if b * FT < 900 else f"past {a * FT:.0f} ft"


def pct(s, d=0, sign=False, k=0):
    return tell(s, 100., d, sign, k)


def tables(R, whole, H, P, box, say):
    """The details (whole: the cells rules are fitted on, when R is the lock box alone). -> {(pool, label, quality, distance): (share right, how much of the bin could be judged)}"""
    D, core, told = R.D, R.core, R.core & R.D["told"]; raw = D["src"] != SMOOTH; plant = D["kind"] == PLANT; conf = np.nan_to_num(D["conf"], nan=-1); three = lambda m: f"{pct(R.middle(R.ln, m), 1, True)}, {pct(R.share(D['right'], m & D['told']))}, {pct(R.share(D['gross'], m & R.coarse))}"
    say(f"Every figure: at (from to, 95%); \"?\" = too few stretches or places to say; \"-\" = none. Bias: + the phone reads too FAR. {'THE LOCK BOX ALONE (fold 3).' if box else 'The lock box (fold 3) is in none of them.'}")
    a = np.maximum(RIGHT_M, RIGHT * D["true"][told]); say(f"Right or wrong is asked of {told.sum():,} of {core.sum():,} surface cells (the judge's error under half of what is allowed); a faultless phone would still read {100 * np.mean(erfc(a / np.maximum(D['e_judge'][told], 1e-6) / 2 ** .5)) if told.any() else 0:.1f}% wrong. Grossly wrong is asked of {int((core & R.coarse).sum()):,}. Cells beside an edge {int(D['edge'].sum()):,}; points in the air asked {int(plant.sum()):,}, something said of {int((plant & D['told']).sum()):,}.")
    say("-- BY TRUE DISTANCE, the raw depth (live points and pictures): bias %, scatter % (the judge's own error taken out), right %, grossly wrong %")
    for k, name in {**SURF, ROOF: KIND[ROOF]}.items():
        part = []
        for a, b in zip(TRUE[:-1], TRUE[1:]):
            m = (D["kind"] == k) & ~D["edge"] & raw & (D["true"] >= a) & (D["true"] < b)
            if m.sum() >= 100:
                s, j = R.middle(R.ln, m, True, n=2), R.middle(D["e_judge"] / D["true"], m, n=2); u = m & D["told"]; part.append(f"{ft(a, b)} {pct(R.middle(R.ln, m), 1, True)}, {100 * np.sqrt(max(0, float(s['at']) ** 2 - float(j['at']) ** 2)):.1f}, {pct(R.share(D['right'], u))}, {pct(R.share(D['gross'], m & R.coarse))}")
        lay(say, f"  {name}: ", part or ["none"])
    e = D["edge"] & raw
    if e.sum() >= 100:
        fly = ~D["right"] & np.isfinite(D["alt"]) & ((D["ar"] - D["true"]) * (D["ar"] - D["alt"]) < 0); say(f"  beside an edge ({e.sum():,}): right by either side {pct(R.share(D['right'], e))}%, hanging between the two {pct(R.share(fly, e))}%, grossly wrong {pct(R.share(D['gross'], e))}%.")
    say("-- ONE THING AT A TIME, surfaces 6 to 20 ft off (true), the raw depth unless it says otherwise: bias %, right %, grossly wrong %")
    mid = core & (D["true"] >= 6 / FT) & (D["true"] < 20 / FT); rm = mid & raw; fill = (D["src"] == SMOOTH) & ~(D["rconf"] >= .3); cut = lambda v, e: [(f"{a}-{b}" if b < 999 else f"past {a}", rm & (v >= a) & (v < b)) for a, b in zip(e[:-1], e[1:])]
    for title, sets in (("met at (degrees from square on)", cut(D["angle"], (0, 25, 45, 60, 75))), ("confidence", cut(conf, (0, .1, .2, .3, .5, .7, .9, 1.01))), ("where from", [("live, sure", rm & (D["src"] == LIVE) & (conf >= .2)), ("live, weak", rm & (D["src"] == LIVE) & (conf < .2)), ("pictures' raw", rm & (D["src"] == RAW)), ("smoothed, where raw is under 0.3 or none", mid & fill), ("smoothed, where raw is sure", mid & (D["src"] == SMOOTH) & ~fill)]),
                        ("the label", [(g, rm & (D["group"] == i)) for i, g in enumerate(GROUPS)]), ("the phone turning (deg/s)", cut(D["turn"], (0, 5, 15, 30, 60, 999))), (f"light ({len(np.unique(D['walk'][D['late'] == 0]))} walks against {len(np.unique(D['walk'][D['late'] == 1]))}: a difference may be the walks')", [("begun by 3:30 pm", rm & (D["late"] == 0)), ("after 4:30 pm", rm & (D["late"] == 1))])):
        lay(say, f"  {title}: ", [f"{n} {three(m)}" for n, m in sets if m.sum() >= 30] or ["none"])
    if P is not None:
        both, better = P; lay(say, "  THE SAME CELL RAW AND SMOOTHED, by the raw's confidence, right %: ", [f"{x:.2f}-{min(y, 1):.2f} raw {pct(R.share(D['right'], m))}, the smoothed better by {pct(R.share(better, m), 0, True)}" for x, y in ((0, .05), (.05, .1), (.1, .2), (.2, .3), (.3, .5), (.5, .7), (.7, 1.01)) for m in [both & (conf >= x) & (conf < y)] if m.sum() >= 30])
    say("-- TANGLED CAUSES APART")
    for v, name in ((R.ln, "bias, %"), (np.where(D["told"], 1. - D["right"], np.nan), "wrong, points in the hundred")):
        x = same_patch(R, core, v); lay(say, f"  THE SAME SQUARE FOOT SEEN BY THE SAME WALK, the rest held still; {name}: ", [f"{n} {pct(x[1], 1, True, j)}" for j, n in enumerate(x[0])] if x else ["too few squares seen twice to say"])
    x = which_signals(whole, whole.core & whole.D["told"], box); worth = 100 / max(1e-9, float(x[0]["at"])) if x else 0
    lay(say, "  WHICH SIGNAL TELLS A RIGHT CELL FROM A WRONG ONE (a small model tried on walks and places it was not fitted on; each left out by turns; % of what all of them are worth together): ", (["ALL TOGETHER THEY TELL NOTHING SURELY"] if not low(x[0]) > 0 else [f"{n} {tell(s, worth, 0)}" for n, s in sorted(x[1].items(), key=lambda q: -float(q[1]["at"]))]) if x else ["too little to say"])
    say("-- FOR RULES: BY THE PHONE'S OWN DISTANCE (a cause is never read from this: see the top of the file; each square foot of wall or ground counts once a stretch). Right %, grossly wrong %, how much of how many cells could be judged; \"!\" under 30%, or too few to say: no rule moves on it. A tree label's cells: right = not 2 ft or more into empty air, made up for how often the twin calls a point wrong that was put 5 or 15 ft wrong [and as it stands, of those it said a word on: too high]; what could be judged is that share too")
    far = np.concatenate([OWN[:-1], [np.inf]]); val = {0: D["src"] == LIVE, 1: todays_value(D["src"], D["conf"], D["rconf"])}; q_, table = quality(D["src"], D["conf"]), {}; many = lambda n: f"{n / 1000:.0f}k" if n >= 1000 else str(int(n))
    for pool, pn in ((0, "LIVE POINTS"), (1, "PICTURES' CELLS as surfaces.py takes them")):
        for g, gn in enumerate(GROUPS):
            for q in range(NOQ):
                part = []
                for d in range(NOD):
                    z = val[pool] & (D["group"] == g) & (q_ == q) & (D["ar"] >= far[d]) & (D["ar"] < far[d + 1]); m = z & R.asked; n = H[0, pool, g, q, d]
                    if m.sum() >= 30:
                        s = R.trees(m) if g == 2 else R.share(D["right"], m, own=True); c = min(1., H[1, pool, g, q, d] / max(1, n)) * (float(s["at"][1]) if g == 2 else 1.); b = s["at"][2] if g == 2 else (R.share(D["gross"], z & R.coarse & core, 2, True) or dict(at=np.nan))["at"]
                        s = dict(s, thin=s["thin"] or not np.isfinite(np.ravel(s["at"])[0])); table[pool, g, q, d] = s, c; part.append(f"{ft(OWN[d], OWN[d + 1])} " + (pct(s) + (f" [{100 * s['at'][3]:.0f}]" if g == 2 else "") + f", {100 * float(b):.0f}" if np.isfinite(np.ravel(s["at"])[0]) else "nothing said") + f", {100 * c:.0f}% of {many(n)}{'!' if c < .3 or s['thin'] else ''}")
                if part:
                    lay(say, f"  {pn}, label {gn}, {QUALITY[LIVE if pool == 0 else RAW][q]}: ", part)
    a, b, into = np.nan_to_num(D["ahead"], nan=99), np.nan_to_num(D["behind"], nan=99), (D["ar"] - D["first"]) * FT; say("  TREES: a point drawn too far but still inside a crown is in no empty air, so the share PAST is a low bound; how far it stands past the first thing on its line says more, if it grows with distance.")
    for pn, m0 in (("live points", D["src"] == LIVE), ("pictures' raw", D["src"] == RAW), ("smoothed fill", fill)):
        part = []
        for x, y in ((0, 13.12), (13.12, 26), (26, 66), (66, 1e3)):
            m = plant & m0 & (D["group"] == 2) & (D["ar"] * FT >= x) & (D["ar"] * FT < y); f = m & D["gross"]; T = R.trees(m); short, past = f & (a < b), f & (b <= a) & (b < 99); of = lambda k, v: f"{100 * float(R.share(k, f, 2, True)['at']):.0f}%" + (f" by {tell(R.middle(v * FT, k), 1, 1, False)} ft" if k.sum() >= 30 else "")
            if m.sum() >= 100:
                part.append(f"{ft(x / FT, y / FT)}: " + (f"2 ft or more into empty air {pct(T, 0, False, 2)}% (said of {pct(R.share(D['gross'], m, own=True))}%; put 5 or 15 ft wrong, of {100 * T['at'][1]:.0f}%)" if T["at"][1] >= .1 else f"CANNOT SAY how many are wrong: put 5 or 15 ft wrong they are called so {100 * T['at'][1]:.0f}% of the time") + (f" (of the wrong, drawn SHORT of a thing on the same line {of(short, D['ahead'])}, PAST one {of(past, D['behind'])})" if f.sum() >= 60 else "") + (f", and {tell(R.middle(into, m), 1, 1)} ft past the first thing standing on its line" if (m & np.isfinite(into)).sum() >= 30 else ""))
        lay(say, f"  TREE LABELS in the air (no wall or ground known on their line, or a foot or more before it), {pn}: ", part or ["none"])
    return table


def short(got, what, verdict):
    """A verdict kept for the last lines, and handed on."""
    got.setdefault("short", []).append(f"{what}: " + verdict.replace("SAYS: ", "")); return verdict


def say_size(R, Q, all_, walks, draws, say, got):
    D = R.D; near = R.core & (D["src"] != SMOOTH) & (D["true"] >= 3 / FT) & (D["true"] < 12 / FT); part = []
    for wi, W in enumerate(walks):
        c = got[f"size {W.id}"] = causes(Q, Q["walk"] == wi, n=draws) if Q else None; part.append(f"walk {W.id}: path {W.size:.4f} (sd {100 * float(W.p['size_sd']):.2f}%), depth beyond it {pct(R.middle(R.ln, near & (D['walk'] == wi)), 1, True)}%, told apart {pct(c, 1, True, 3)}%")
    lay(say, "1. SIZE beyond the walk's own, the middle at 3-12 ft, and with age, lens and fixed stand-offs told apart: ", part)
    if all_ is not None:
        room = np.hypot(2 * np.sqrt(np.mean([float(W.p["size_sd"]) ** 2 for W in walks]) / len(walks)), got.get("the twin's roughness", 0.)); z = 100 * all_["at"][3]; lo, hi = z - np.hypot(z - 100 * low(all_, 3), 100 * room), z + np.hypot(100 * high(all_, 3) - z, 100 * room)
        say(f"   ALL WALKS {pct(all_, 1, True, 3)}%, and for every 10 ft past 10 {pct(all_, 1, True, 4)}% more; the paths' own sizes and the twin's roughness leave {100 * room:.1f}% either way beside that. " + short(got, "1 SIZE", (f"SAYS: beyond the path's own size the depth is {abs(z):.1f}% too {'long' if z > 0 else 'short'}: one factor, where the depth is read (Snapshots.kt; after a walk, `scale` in surfaces.py cast_pictures)." if lo > .5 or hi < -.5 else "SAYS: no size of the depth's own over 1%: nothing to change." if lo > -1 and hi < 1 else "CANNOT SAY to 1%.") + (" BUT IT STRETCHES WITH DISTANCE: a slope, tried in 6." if low(all_, 4) > .003 or high(all_, 4) < -.003 else "")))
        say(f"   Fixed stand-offs, whatever the distance (the photos' own error along their view is in the walls' and trunks'): walls {tell(all_, IN, 1, True, 5)} in out toward the phone, trunks {tell(all_, IN, 1, True, 7)}, the ground reads {tell(all_, IN, 1, True, 6)} in high (grass, snow and the twin's own floor are in it).")
    part = []
    for k in (WALL, EARTH, TRUNK):
        for a, b in ((6, 13), (13, 30)):
            m = (D["kind"] == k) & R.core & (D["src"] != SMOOTH) & (D["true"] * FT >= a) & (D["true"] * FT < b); s = got[f"bias {SURF[k]} {a}-{b}"] = R.middle(R.ln, m); part.append(f"{SURF[k]} {a}-{b} ft {pct(s, 1, True)}%, right {pct(R.share(D['right'], m & D['told']))}%")
    lay(say, "2. SHORT (-) OR LONG (+) as it stands, raw depth: ", part)


def say_lag(Q, S, O, all_, draws, say, got):
    if O is None:
        say("3a. THE OLD WALKS' GRIDS: none here with a lag to undo.")
    else:
        n = len(O["was"]); w = TC.even(O["stretch"], O["zone"]); one = int(np.argmin([np.nanmedian(v) for v in O["one"].T])); cap = lambda v: np.minimum(np.nan_to_num(v, nan=.6), .6); V = np.stack([cap(O["was"]), cap(O["now"]), cap(O["back"]), cap(O["one"][:, one])], 1); i = np.arange(n) if n <= MOST else np.sort(np.random.default_rng(2).choice(n, MOST, replace=False)); V, X, w = V[i], O["sweep"][i], w[i]; order = [np.argsort(v) for v in V.T]; small = O["turn"][i] < 1

        def f(u):
            mids = [v[o][min(len(o) - 1, np.searchsorted(c := np.cumsum(u[o]), .5 * c[-1]))] for v, o in zip(V.T, order)]; z = u * (X < .4); mx, my = X @ z / z.sum(), z @ V / z.sum(); b = ((X - mx) * z) @ (V - my) / max(1e-12, ((X - mx) ** 2) @ z); return np.r_[mids, b, 1 - b[1] / b[0] if abs(b[0]) > 1e-6 else np.nan]
        s = got["old grids"] = TC.sure(f, O["stretch"][i], O["zone"][i], w, n=draws); g = lambda k: 100 * TC.share(O[k][i], w)
        say(f"3a. THE OLD WALKS' GRIDS, {n:,} cells whose own camera is known; how far off the surface, across it, the middle, in: as written {tell(s, IN, 1, False, 0)}, put right {tell(s, IN, 1, False, 1)}, turned the wrong way by as much {tell(s, IN, 1, False, 2)}; one lag for all at its best ({one / 10:.1f} s) {tell(s, IN, 1, False, 3)}." + (f" Where it had turned under 1 degree ({int(small.sum()):,} cells): {np.median(V[small, 0]) * IN:.1f} and {np.median(V[small, 1]) * IN:.1f}." if small.sum() >= 100 else ""))
        say(f"   For every 10 in the lag's turn carries the sight line off a surface (up to 16), the cell is {tell(s, 10, 1, False, 4)} in farther off it as written, {tell(s, 10, 1, False, 5)} put right, {tell(s, 10, 1, False, 6)} the wrong way, {tell(s, 10, 1, False, 7)} by one lag for all: IT FALLS BY {pct(s, 0, False, 8)}% (70% asked). Grossly wrong {g('gross_was'):.0f}% to {g('gross_now'):.0f}%. " + short(got, "3a THE OLD GRIDS", "CANNOT SAY." if s["thin"] else "CANNOT SAY: as written they do not surely get worse with the turn." if not low(s, 4) > 0 else "SAYS: use the grids put right (S12 lag, mend-<walk>.tar) wherever an old walk is read again." if low(s, 8) >= .7 else f"SAYS: it falls by {pct(s, 0, False, 8)}%: 70% is NOT SURELY met" + (" (the depth picture's own age, 3b, is still in it)." if all_ is not None and abs(all_["at"][0]) > .02 and (low(all_, 0) > 0 or high(all_, 0) < 0) else ".")))
    if all_ is None:
        say("3b. THE DEPTH PICTURE'S OWN AGE: too few frames to say."); return
    part = []
    for n, m in (("live points", Q["src"] == LIVE), ("old grids put right", (Q["src"] == RAW) & Q["old"]), ("today's grids", (Q["src"] == RAW) & ~Q["old"])):
        c = got[f"age {n}"] = causes(Q, m, n=draws); part += [f"{n} {tell(c, -1000, 0, True, 0)}"] if c is not None else []
    lay(say, "3b. IS THE RAW DEPTH PICTURE ITSELF OLDER THAN THE POSE IT IS GIVEN? Its age, ms (- younger): ", part + [f"all {tell(all_, -1000, 0, True, 0)}; made with another moment's turning, which must be nothing, {tell(all_, -1000, 0, True, 1)}"])
    x = got["slid"] = [best_tau(S, m, draws) for m in ((~S["edge"] & ~S["still"]), (S["edge"] & ~S["still"]), S["still"])] if S is not None else [None] * 3
    part = [f"{n}: best {tell(s, 1000, 0)} ms, there better than at none by {pct(s, 1, False, 2)} in the hundred, than at 300 ms by {pct(s, 1, False, 1)}" if s else f"{n}: too few to say" for n, s in zip(("slanted surfaces", "edges swept over", "hardly turning, slanted surfaces"), x)]; lay(say, "   The cameras slid along the phone's path (- the camera of a moment before): ", part)
    a, lo, hi = -1000 * all_["at"][0], -1000 * high(all_, 0), -1000 * low(all_, 0); s = x[1]; agree = s is None or s["thin"] or (-1000 * high(s) <= hi + 40 and -1000 * low(s) >= lo - 40); odd = low(all_, 1) > 0 or high(all_, 1) < 0; c = 1000 * abs(all_["at"][1])
    say("   " + short(got, "3b THE DEPTH'S AGE", f"SAYS: the depth picture is {a:.0f} ms old, and the pose to give it is that moment's (ArEngine.kt reads the depth picture's own time only to spot repeats). At 30 degrees a second and 2.5 ft a second that is {a * .03:.1f} degrees and {a * .03:.1f} in." if (lo > 15 or hi < -15) and agree and not (odd and c > abs(a) / 3) else "SAYS: no age over 40 ms: the pose it is given is right enough." if lo > -40 and hi < 40 else "CANNOT SAY: " + ("the edges and the surfaces do not agree." if not agree else "another moment's turning gives an age too." if odd else "the scatter hides 40 ms.")))


def say_lens(R, all_, say, got):
    D = R.D; raw = R.core & (D["src"] != SMOOTH); big = raw & (np.abs(np.log(D["bent"])) > .01); s = got["lens"] = R.middle(np.abs(R.straight), big), R.middle(np.abs(R.curved), big); part = []
    for n, a, b in (("top fifth", 0, .2), ("the next", .2, .4), ("middle", .4, .6), ("the next", .6, .8), ("foot fifth", .8, 1.01)):
        m = raw & (D["v"] >= a) & (D["v"] < b) & (D["angle"] > 30); part.append(f"{n} {pct(R.middle(R.straight, m), 1, True)} | {pct(R.middle(R.curved, m), 1, True)}")
    lay(say, "4. THE LENS. Bias % on surfaces over 30 degrees aslant, by the picture's height, rays straight | rays bent: ", part)
    if all_ is not None:
        lo, hi, lo2, hi2, a, b = low(all_, 2), high(all_, 2), low(all_, 8), high(all_, 8), low(all_, 9), high(all_, 9); where = "(Snapshots.kt, scan/lib/track.js depthFromGrid, scan/lib/keyframe.js)"
        say(f"   Where the bend moves a cell by over 1% ({int(big.sum()):,} cells) the middle miss is {pct(s[0], 1)}% straight, {pct(s[1], 1)}% bent (a wrong size, or ground the twin has an inch low or high, looks like a bend here: the next numbers have them taken out).")
        say(f"   With all else told apart the depth asks for {pct(all_, 0, False, 2)}% of the bend and a lens {tell(all_, 100 * LONGER, 1, True, 8)}% longer than the phone says; together its rays are {tell(all_, 1., 2, True, 9)} degrees too wide at the picture's top and foot (the bend alone would be {np.degrees(BEND * .72 ** 3 / (1 + .72 ** 2)):.1f}). " + short(got, "4 THE LENS",
            "SAYS: the app's straight rays are right for the depth to 0.25 degree at the edges: nothing to change." if a > -.25 and b < .25 else
            "CANNOT SAY: the scatter hides 0.25 degree at the picture's edges." if a <= 0 <= b else
            f"SAYS: the depth's rays, drawn as the app draws them, are {'too wide' if a > 0 else 'too narrow'} by {abs(all_['at'][9]):.1f} degrees at the picture's edges: " + ("they want the bend taken out " + where + ("." if D.get("used_bent") else "; run this again with --bent.") if lo > .5 and lo2 < .5 else f"they want a straight lens {100 * LONGER * all_['at'][8]:.1f}% longer " + where + "." if lo2 > .3 and hi < .5 else "a bend or a longer lens, WHICH OF THE TWO IS NOT TOLD " + where + ".")))


def say_past(R, say, got):
    """How far a tree label's live points stand past the first thing the twin has on their line, BY WHERE THAT THING STANDS (by the
    phone's own distance far points are too far of themselves). This needs no air seen empty, so it speaks among bare branches."""
    D = R.D; into = (D["ar"] - D["first"]) * FT; m = R.plant & (D["group"] == 2) & (D["src"] == LIVE) & np.isfinite(into); part = []; far = []
    for x, y in ((0, 13), (13, 26), (26, 40), (40, 66)):
        s = got[f"trees past {x}-{y}"] = R.middle(into, m & (D["first"] * FT >= x) & (D["first"] * FT < y)); part.append(f"{x}-{y} ft {tell(s, 1, 1)} ft"); far += [(x, y, s)] if s is not None and not s["thin"] else []
    lay(say, "5a. TREES: live points with a tree label, how far past the first thing the twin has standing on their line, the middle, by how far off that stands (a twig it did not see makes this too small): ", part)
    bad = [f"{x}-{y} ft by {tell(s, 1, 1)} ft" for x, y, s in far if low(s) > 1]; close = [f"{x}-{y} ft" for x, y, s in far if low(s) > -1 and high(s) < 1]
    say("   " + short(got, "5a TREES", "CANNOT SAY: too few points before a thing the twin saw." if not far else "SAYS: " + (f"DRAWN TOO FAR: {'; '.join(bad)} (plants.py takes them at any distance). " if bad else "nowhere surely over 1 ft too far. ") + (f"Within 1 ft of it: {', '.join(close)}." if close else "")))


def say_trust(R, table, P, box, say, got):
    D = R.D; ok = R.asked; conf = np.nan_to_num(D["conf"], nan=-1); win, more, none = [], [], []
    for pool, inn, old, pn in ((1, todays_value(D["src"], D["conf"], D["rconf"]) & ok, today(D), "pictures' cells"), (0, (D["src"] == LIVE) & ok, conf >= .2, "live points")):
        for g, gn in enumerate(GROUPS):
            can = np.array([table.get((pool, g, b // NOD, b % NOD), (None, 0.)) for b in range(NOQ * NOD)], object); can = np.array([s_ is not None and c >= .3 and not s_["thin"] for s_, c in can]); r = got[f"trust {pn} {gn}"] = rule_against_today(R, inn & (D["group"] == g), old, can, box)
            if r is None or r["S"]["thin"]:
                none.append(f"{pn} {gn}"); continue
            s = r["S"]; say(f"5. TRUST, {pn}, label {gn} ({r['n']:,} judged): today keeps {pct(s)}% of the surface, right {pct(s, 1, False, 1)}%, grossly wrong {pct(s, 1, False, 4)}%. The best reach for each quality, keeping as much, on walks and places it was not fitted on: right {pct(s, 1, True, 3)}, grossly wrong {pct(s, 1, True, 6)} points, for letting go {pct(s, 0, False, 8)}% of what today keeps; let out as far as today's share grossly wrong allowed where it was fitted, it keeps {pct(s, 0, True, 7)}% more, grossly wrong {pct(s, 1, True, 9)} points. The reach: " + "; ".join(f"{n}: {v}" for n, v in zip(QUALITY[LIVE if pool == 0 else RAW], r["reach"])) + ".")
            win += [f"{pn} {gn}"] if low(s, 3) > .03 and high(s, 6) < .01 else []; more += [f"{pn} {gn}"] if low(s, 7) > .10 and high(s, 9) < .01 else []
    if P is not None:                                                                       # where the line between raw and smoothed should lie
        both, better = P; T = np.array([0, .05, .1, .2, .3, .4, .5, .7, 1.01]); i = R.pick(both); w = R.weigh(i); sub = taken(D, i); val = np.stack([np.where(conf[i] >= t, sub["right"], sub["right"] + better[i]) for t in T], 1); new = np.full(len(i), np.nan)
        for test, train in folds(sub, box):
            new[test] = val[test, int(np.argmax(w[train] @ val[train]))]
        t, o = np.isfinite(new), sub["fold"] != TC.LOCK_BOX
        if t.sum() >= 300:
            top = T[int(np.argmax(w[o] @ val[o]))]; s = TC.sure(lambda u: np.array([(new - val[:, 4])[t] @ u / u.sum(), val[t, 4] @ u / u.sum()]), sub["stretch"][t], sub["zone"][t], w[t], n=R.draws); got["CAST_CONF"] = float(top), s
            say(f"   RAW OR SMOOTHED (CAST_CONF, surfaces.py, now 0.3), surfaces with both: right {pct(s, 1, False, 1)}% today; the best line, {'always the smoothed' if top > 1 else 'always the raw' if top == 0 else f'raw from {top:.2f}'}, on held-out cells {pct(s, 1, True)} points. " + short(got, "5 CAST_CONF", f"SAYS: {'always the smoothed' if top > 1 else 'always the raw' if top == 0 else f'raw from {top:.2f}'} is worth a trial on the product." if low(s) > .01 else "SAYS: leave it at 0.3."))
    bins_ = [(ft(OWN[d], OWN[d + 1]) + (" sure" if q == 0 else " 0.2-0.5"), table[0, 2, q, d]) for d in range(NOD) for q in (0, 1) if (0, 2, q, d) in table]; ask = [(n, s) for n, (s, c) in bins_ if c >= .3 and not s["thin"]]; bad, fine = [n for n, s in ask if high(s, 3) < .6], [n for n, s in ask if low(s, 4) > .8]; got["plants under 60%"], got["plants over 80%"], got["plants judged"] = bad, fine, [n for n, _ in ask]
    say("   " + short(got, "5 TRUST", "SAYS: " + (f"a better reach than today's for {', '.join(win)} (surfaces.py REACH 39 ft, CAST_CONF 0.3, TREE_NEAR_M 13 ft; trust-table.json; live, 0.2); " if win else "no reach by quality beats today's by 3 points with sureness; ") + (f"10% more could be kept at today's share grossly wrong for {', '.join(more)}; " if more else "") + (f"OF LIVE TREE POINTS THE TWIN CAN SAY NOTHING at any distance (its air is too often unsaid); " if not ask else f"live tree points, {len(ask)} of {len(bins_)} bins could be judged: surely under 60% right, which plants.py takes at any distance: {', '.join(bad) or 'none'}; surely over 80%: {', '.join(fine) or 'none'}; ") + (f"CANNOT SAY for {', '.join(none)}" if none else "every label could be asked") + "."))
    got["win"], got["more"] = win, more


def say_correction(R, box, say, got):
    D = R.D; m = R.core & (D["kind"] != DECK); raw, fill = m & (D["src"] != SMOOTH), m & (D["src"] == SMOOTH) & ~(D["rconf"] >= .3)
    good, gain = [], {}
    for n, m, kw in (("one for all walks", raw, dict(own=False)), ("each walk its own", raw, dict(own=True)), ("one for all, sure and unsure depth apart", raw, dict(own=False, by_conf=True)), ("the smoothed fill, one for all", fill, dict(own=False))):
        c = got[f"correction {n}"] = correction(R, m, box, **kw)
        if c is None:
            say(f"6. A CORRECTION, {n}: too little to try it."); continue
        s, ab = c; gain[n] = 100 * float(s["at"][0]); f = " and ".join(f"x (1 {100 * k[0]:+.1f}% {100 * k[1] / FT * 10:+.1f}% for every 10 ft past 10)" for k in ab) if not kw["own"] else "x a factor and a slope of the walk's own"
        say(f"6. A CORRECTION, {n}: distance {f}; the middle miss on held-out cells {pct(s, 1, False, 1)}% to {pct(s, 1, False, 2)}%, smaller by {pct(s)}% (on walls and trunks alone {pct(s, 0, False, 3)}, on the ground alone {pct(s, 0, False, 4)}). " + ("PROPOSED for a trial on the product." if (both := low(s) >= .2 and float(s["at"][3]) > 0 and float(s["at"][4]) > 0) else "CANNOT SAY." if s["thin"] else "NOT PROPOSED: it does not help the walls and the ground both, so it may be the twin's own height or face." if low(s) >= .2 else "NOT PROPOSED: a fifth is not surely gained.")); more = gain[n] - gain.get("one for all walks", -99); good += [f"{n}: {f}"] if both and (len(gain) == 1 or "fill" in n or more >= 5) else []
    a, b = gain.get("one for all walks"), gain.get("each walk its own")
    if a is not None and b is not None:
        say(f"   Each walk its own takes off {b:.0f}%, one for all {a:.0f}%: " + ("one does as well." if b < a + 5 else "EACH WALK WANTS ITS OWN."))
    short(got, "6 A CORRECTION", "SAYS: " + ("worth a trial on the product: " + "; ".join(good) + "." if good else "none surely takes a fifth off the miss."))


def both_ways(R):
    """(which cells hold a raw and a smoothed depth, the smoothed right less the raw right there), or None."""
    D = R.D; a, b = pairs(D); k = R.core[a] & D["told"][a]; a, b = a[k], b[k]
    if len(a) < 300:
        return None
    m, d = np.zeros(R.n, bool), np.zeros(R.n); m[a] = True; d[a] = D["right"][b].astype(float) - D["right"][a]; return m, d


def report(D, Q, S, O, H, walks, box, say, draws=DRAWS):
    """Everything printed: the details first, WHAT IT SAYS last. -> the last part's numbers, for the file. With the lock box
    open what is told is of its cells alone, and the others only fit the rules tried on them."""
    R, got = Rows(D, draws), {}; here = Rows(taken(D, np.flatnonzero(D["fold"] == TC.LOCK_BOX)), draws) if box else R; table = tables(here, R, H, both_ways(here), box, say); all_ = got["causes"] = causes(Q, n=draws); raw_ = causes(Q, n=2, fair=False); got["the twin's roughness"] = float(all_["at"][3] - raw_["at"][3]) if all_ is not None else 0.
    say("=" * 60); say("WHAT IT SAYS (the DEPTH ledger: it explains; a live rule is accepted on the PRODUCT ledger only)"); odd = [W for W in walks if W.odd > .3]
    if odd:
        say(f"0. DOUBT, before all else: {', '.join(W.id for W in odd)}: {', '.join(f'{100 * W.odd:.0f}%' for W in odd)} of the near and sure cells are off by over a foot. That is the placing, not the depth: run this again without {'it' if len(odd) == 1 else 'them'} and believe nothing pooled below.")
    say_size(here, Q, all_, walks, draws, say, got); say_lag(Q, S, O, all_, draws, say, got); say_lens(here, all_, say, got); say_past(here, say, got); say_trust(R, table, both_ways(R), box, say, got); say_correction(R, box, say, got)
    say("=" * 60); say("IN SHORT" + (f" (DOUBT about {', '.join(W.id for W in odd)}: see 0)" if odd else ""))
    for q in got.get("short", ["nothing could be said"]):
        say("  " + q)
    return got


# ---------------------------------------------------------------- the run

def thinned(R, most):
    """Rows thinned to about `most`; a picture's cell keeps its raw and its smoothed depth together."""
    n = len(R["t"])
    if n <= most:
        return R
    k = np.where(R["pic"] >= 0, R["pic"].astype(np.uint64) * 9216 + R["cell"].astype(np.uint64), np.arange(n).astype(np.uint64)); keep = (k * np.uint64(2654435761) % np.uint64(1 << 32)).astype(float) / (1 << 32) < most / n; return {a: v[keep] for a, v in R.items()}


def run(work, out, walks, place, clean, box="", bent=False, dusk=None, say=print, draws=DRAWS, live=LIVE_MOST, plants=150_000):
    def said(s):
        for a in range(0, max(1, len(s)), 885):
            say(s[a:a + 885])
    t0 = time.time(); j = lambda n: os.path.join(work, n); airs = [j(f"{clean}-air-{c}.npz") for c in ("locked", "second")]
    for p in (j(f"{clean}-clean.npz"), j(f"{clean}-clean.json")):
        if not os.path.exists(p):
            raise SystemExit(f"no {os.path.basename(p)} in the folder: nothing to hold the phone's depth against")
    miss = [os.path.basename(p) for p in airs if not os.path.exists(p)]
    if len(miss) == 2:
        raise SystemExit("neither capture's air is here: a shrub before a wall could not be told from a fault")
    said(f"THE PHONE'S DEPTH AGAINST THE TWIN ({clean}), {len(walks)} walks{', rays drawn with the lens bent' if bent else ''}." + (f" MISSING: {miss[0]}: only one capture says where the air is empty." if miss else "")); tw = Twin(j(f"{clean}-clean.npz"), [p for p in airs if os.path.exists(p)], box, said, bent)
    if not tw.airs:
        raise SystemExit("no air grid passed its own proof: a shrub before a wall could not be told from a fault")
    rows, Q, S, O, Ws, H = [], [], [], [], [], np.zeros((2, 2, NOG, NOQ, NOD), np.int64); lost = []
    for w in walks:
        W = Walk(work, w, place)
        if W.why:
            said(f"walk {w}: LEFT OUT: {W.why}."); lost.append(w); continue
        wi, rng, t1, why, kinds, n = len(Ws), np.random.default_rng(len(Ws)), time.time(), np.zeros(8, int), np.zeros(7, int), 0; had = []
        for fr, most in ((W.live(live), 300_000), (W.pictures(), 400_000)):
            if fr is None or not len(fr["z"]):
                had.append(False); continue
            fr["w"], fr["vel"], fr["turn"] = W.moved(fr.get("own", fr["t"])); J = judged(tw, W, fr); r, h, a, b = rows_of(tw, W, wi, fr, J, box, rng, plants); rows.append(thinned(r, most)); H += h; why += a; kinds += b; n += len(fr["z"]); Q.append(for_causes(tw, W, wi, fr, J, box, rng)); del J; S.append(slid(tw, W, fr, box, rng)); had.append(True)
        O.append(old_grids(tw, W, box, rng)); Ws.append(W)
        W.late = 1 if ({str(w), TC.REPLAY_OF.get(str(w))} & set(dusk) if dusk is not None else W.hour >= 16.5) else 0 if (dusk is not None or W.hour < 15.5) else -1
        said(f"walk {w} ({'late' if W.late == 1 else 'day' if W.late == 0 else 'between day and dusk'}): " + "; ".join(W.said) + ("" if all(had) else f"; NO {'LIVE POINTS' if not had[0] else 'PICTURE GRIDS'} THAT CAN BE JUDGED") + ".")
        said(f"  {n:,} cells asked: on " + ", ".join(f"{KIND[k]} {kinds[k]:,}" for k in (WALL, EARTH, DECK, TRUNK, ROOF)) + "; not judged as a surface: " + ", ".join(f"{t} {100 * why[k] / max(1, n):.0f}%" for k, t in WHY.items()) + f". {time.time() - t1:.0f} s.")
        r = [q for q in rows if q["walk"][:1] == wi]; near = [q["gross"][(q["kind"] < ROOF) & ~q["edge"] & (q["src"] != SMOOTH) & (q["conf"] >= .3) & (q["true"] < 4)] for q in r]; near = np.concatenate(near) if near else np.zeros(0); W.odd = float(near.mean()) if len(near) >= 100 else 0.; W.z = W.tr = W.keys = None
        if W.odd > .3:
            said(f"  DOUBT: {100 * W.odd:.0f}% of its near and sure cells are off by over a foot: no depth is that wrong. Its place file and this twin do not go together, or its photos are placed wrong.")
    if not Ws or not rows or not sum(len(r["t"]) for r in rows):
        said("NOTHING COULD BE JUDGED: no walk with a cell near a photo that meets the twin."); return None
    D = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}; D["names"] = np.array([W.id for W in Ws]); D["late"] = np.array([W.late for W in Ws])[D["walk"]]; Q = together(Q); S = [s for s in S if s]; O = [o for o in O if o]; S = {k: np.concatenate([s[k] for s in S]) for k in S[0]} if S else None; O = {k: np.concatenate([o[k] for o in O]) for k in O[0]} if O else None
    if bent:
        D["used_bent"] = np.array(True)
    said(f"walks judged: {len(Ws)} of {len(walks)}" + (f"; LEFT OUT: {', '.join(lost)}" if lost else "") + f"; cells kept to count with {len(D['t']):,}."); got = report(dict(D), Q, S, O, H, Ws, box, said, draws)
    np.savez_compressed(out, **D, coverage=H, said=np.array(json.dumps(dict(got={k: plainly(v) for k, v in got.items()}, box=box, bent=bent, clean=clean, place=place)))); said(f"kept: {os.path.getsize(out) / 1e6:.0f} MB, private; {time.time() - t0:.0f} s in all."); return D, got


def plainly(v):
    if isinstance(v, dict):
        return {k: plainly(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plainly(x) for x in v]
    return v.tolist() if isinstance(v, (np.ndarray, np.generic)) else v


# ---------------------------------------------------------------- the selftest: a made-up yard, with the faults and without

@nb.njit(cache=True)
def _see(o, D, low, wn, wa, wl, wh, foot, ax, tr, cc, cr, s0, s1):
    t, k = np.full(len(D), np.inf), np.zeros(len(D), np.int64)
    for i in range(len(D)):
        x, y, z = o[i]; a, b, c = D[i]; f = b - .05 * a + .03 * c; best = (.05 * x - .03 * z - y) / f if f < 0 else np.inf; kind = 2 if f < 0 else 0
        for j in range(len(wl)):
            dn = a * wn[j, 0] + c * wn[j, 2]
            if dn < 0:
                th = ((low[j, 0] - x) * wn[j, 0] + (low[j, 2] - z) * wn[j, 2]) / dn; u = (x + th * a - low[j, 0]) * wa[j, 0] + (z + th * c - low[j, 2]) * wa[j, 2]; v = y + th * b - low[j, 1]
                if .05 < th < best and 0 <= u < wl[j] and 0 <= v < wh[j]:
                    best, kind = th, 1
        for j in range(len(tr) + len(cr)):
            tree = j < len(tr); q = j if tree else j - len(tr); w0, w1, w2 = (x - foot[q, 0], y - foot[q, 1], z - foot[q, 2]) if tree else (x - cc[q, 0], y - cc[q, 1], z - cc[q, 2]); r = tr[q] if tree else cr[q]; e, g, h = a, b, c
            if tree:                                                                       # across the trunk's own line only
                m = w0 * ax[q, 0] + w1 * ax[q, 1] + w2 * ax[q, 2]; w0, w1, w2 = w0 - m * ax[q, 0], w1 - m * ax[q, 1], w2 - m * ax[q, 2]; m = a * ax[q, 0] + b * ax[q, 1] + c * ax[q, 2]; e, g, h = a - m * ax[q, 0], b - m * ax[q, 1], c - m * ax[q, 2]
            A, B, C = e * e + g * g + h * h, w0 * e + w1 * g + w2 * h, w0 * w0 + w1 * w1 + w2 * w2 - r * r
            if B * B > A * C and C > 0:
                th = (-B - np.sqrt(B * B - A * C)) / A
                if .05 < th < best and (not tree or 0 < y + th * b - foot[q, 1] < 4.6):
                    best, kind = th, 4 if tree else 6
        lo, hi = -np.inf, np.inf
        for q in range(3):
            if D[i, q] != 0:
                p, s = (s0[q] - o[i, q]) / D[i, q], (s1[q] - o[i, q]) / D[i, q]; lo, hi = max(lo, min(p, s)), min(hi, max(p, s))
        if .05 < lo < hi and lo < best:
            best, kind = lo, 6
        t[i], k[i] = best, kind
    return t, k


class Yard:
    """A house, a fence, trunks with crowns and a shrub before a wall that the clean twin knows nothing of; drawn here by sums of its own."""

    def __init__(self):
        S = SQ; w = lambda x, z, az, n, h=9: dict(low=np.array([x, -1.2, z], float), n=np.array([np.sin(np.radians(az)), 0, np.cos(np.radians(az))]), nu=n, nv=h + 4)
        self.walls = [w(-16 * S, 11 * S, 0, 32), w(16 * S, 11 * S, 90, 22), w(16 * S, -11 * S, 180, 32), w(-16 * S, -11 * S, 270, 22), w(-12., 14.5, 160, 26, 6), w(16., 8., 262, 24, 6)]
        for q in self.walls:
            q["a"] = np.cross([0, 1., 0], q["n"]); q["c"] = q["low"] + q["a"] * q["nu"] * S / 2 + [0, q["nv"] * S / 2, 0]
        r = np.random.default_rng(8); a = np.arange(14) * 2 * np.pi / 14 + .2; self.trunks = [dict(foot=np.array([x, self.ground(x, z), z]), d=np.array([np.tan(l), 1., .02]), r=q) for x, z, l, q in zip(11.8 * np.cos(a), 10.2 * np.sin(a), r.uniform(-.08, .08, 14), r.uniform(.12, .24, 14))]
        self.crowns = [(t["foot"] + 4.6 * t["d"], 1.3) for t in self.trunks]; self.shrub = np.array([-1.5, -.2, -5.0]), np.array([1.2, 1.4, -4.2])

    @staticmethod
    def ground(x, z):
        return .05 * np.asarray(x) - .03 * np.asarray(z)

    def see(self, o, D):
        """Each ray's first thing: t, and 1 wall, 2 ground, 4 trunk, 6 crown or shrub, 0 sky."""
        a = lambda k: np.array([q[k] for q in self.walls], float); t = lambda k: np.array([q[k] for q in self.trunks], float); return _see(np.ascontiguousarray(o, float), D, a("low"), a("n"), a("a"), a("nu") * SQ, a("nv") * SQ, t("foot"), t("d") / np.linalg.norm(t("d"), axis=1)[:, None], t("r"), np.array([c for c, _ in self.crowns]), np.array([r for _, r in self.crowns]), *self.shrub)

    def files(self, work):
        from tune_clean import BIT, fold_of, write_clean
        zf = lambda x, z: dict(zip(("zone", "fold"), fold_of(x, z))); one = np.ones; n = len(self.walls); c = np.array([q["c"] for q in self.walls]); f = dict(centre=c, normal=np.array([q["n"] for q in self.walls]), along=np.array([q["a"] for q in self.walls]), up=np.tile([0, 1., 0], (n, 1)), half_l=np.array([q["nu"] * SQ / 2 for q in self.walls]), half_h=np.array([q["nv"] * SQ / 2 for q in self.walls]), nu=np.array([q["nu"] for q in self.walls]), nv=np.array([q["nv"] for q in self.walls]), mark=np.zeros(n, int), e_rand=.005 * one(n), e_shared=.01 * one(n), judges=np.full(n, BIT["wall_place"], np.uint32), **zf(c[:, 0], c[:, 2]))
        m = f["nu"] * f["nv"]; k = dict(face=np.repeat(np.arange(n), m), state=np.where(np.arange(m.sum()) % 41 == 0, 0, FACE).astype(np.uint8), **{q: np.zeros(m.sum(), np.float32) for q in ("r", "lo", "hi")}); x, z = (q.ravel() for q in np.meshgrid((np.arange(-60, 60) + .5) * SQ, (np.arange(-56, 56) + .5) * SQ, indexing="ij")); u = ~((np.abs(x) < 16 * SQ) & (np.abs(z) < 11 * SQ)); x, z = x[u], z[u]; y = self.ground(x, z); q = len(x)
        g = dict(ix=np.floor(x / SQ).astype(int), iz=np.floor(z / SQ).astype(int), y=y, gx=np.where(np.arange(q) % 9 == 0, np.nan, .05), gz=np.full(q, -.03), lo=y, hi=y, step=np.zeros(q, bool), kind=np.zeros(q, np.uint8), flags=np.zeros(q, np.uint8), e_rand=.008 * one(q), e_shared=.01 * one(q), judges=np.full(q, BIT["ground_height"] | BIT["level_height"], np.uint32), **zf(x, z))
        d = np.array([q["d"] / np.linalg.norm(q["d"]) for q in self.trunks]); ft_ = np.array([q["foot"] for q in self.trunks]); q = len(d); t = dict(foot=ft_, dir=d, r=np.array([q["r"] for q in self.trunks]), h0=.4 * one(q), h1=3. * one(q), e_along=.012 * one(q), e_rand=.01 * one(q), e_shared=.01 * one(q), judges=np.full(q, BIT["trunk_place"], np.uint32), **zf(ft_[:, 0], ft_[:, 2])); write_clean(os.path.join(work, "c1-clean.npz"), dict(f=f, c=k, g=g, t=t), {})
        org = np.array([-20., -2.4, -19.]); dim = (400, 100, 380); X, Y, Z = (org[a] + (np.arange(dim[a]) + .5) * .1 for a in range(3)); G = self.ground(X[:, None], Z[None])[:, None, :]; up = Y[None, :, None] - G; T = np.where(up > 0, 3, 0).astype(np.uint8); hit = np.where(np.abs(up) < .06, 3, 0).astype(np.uint8); ins = (np.abs(X) < 16 * SQ)[:, None, None] & (Y < 9 * SQ)[None, :, None] & (np.abs(Z) < 11 * SQ)[None, None, :]; T[ins] = 0; stop = [np.zeros((0, 3))]
        for q in self.walls:
            a, b = (v.ravel() for v in np.meshgrid(np.arange(.02, q["nu"] * SQ, .05), np.arange(.02, q["nv"] * SQ, .05))); stop.append(q["low"] + a[:, None] * q["a"] + b[:, None] * np.array([0, 1., 0]))
        a, b = (v.ravel() for v in np.meshgrid(np.arange(0, 4.6, .05), np.arange(0, 6.2, .3))); stop += [q["foot"] + a[:, None] * q["d"] + q["r"] * np.stack([np.cos(b), 0 * b, np.sin(b)], 1) for q in self.trunks]; ball = np.stack(np.meshgrid(*[np.arange(-1.3, 1.31, .05)] * 3), -1).reshape(-1, 3); ball = ball[np.linalg.norm(ball, axis=1) < 1.33]; stop += [c + ball for c, _ in self.crowns]; stop.append(np.stack(np.meshgrid(*[np.arange(a, b + .01, .05) for a, b in zip(*self.shrub)]), -1).reshape(-1, 3))
        i = np.floor((np.concatenate(stop) - org) / .1).astype(int); i = i[((i >= 0) & (i < dim)).all(1)]; hit[tuple(i.T)] = 3; T[tuple(i.T)] = 0
        for c in ("locked", "second"):
            np.savez(os.path.join(work, f"c1-air-{c}.npz"), origin=org, cell=.1, dims=np.array(dim), through=T, hit=hit, unsaid=np.zeros(dim, np.uint8), said=np.array(json.dumps(dict(need=2, met=True, false_empty_flat_pct=.1, frames_told=9, frames_left_out=0))))


def _walked(work, Y, w, seed, old, size=1.012, dur=135., **fault):
    """One walk of the yard, its files written as the phone, tune_lag.py and tune_place.py write them. fault: long (its size), curve
    (more a 10 ft), age (s), bend (the depth picture is of a bent lens), longer (of a lens that much longer), vague (what a low confidence scatters more), deep (m a
    crown's points past 16 ft are drawn too far), fill (what the smoothed depth is off by), high (m the ground reads high)."""
    from scipy.spatial.transform import Rotation
    g = lambda n: fault.get(n, 0.); rng = np.random.default_rng(seed); phi = rng.uniform(0, 6, 6); A0 = TL.turn(np.array([.02, 0, -.01])) @ TP.ry(np.array(.8 + seed)); S0 = np.array([3., 1.4, -7.])

    def pose(t):
        t = np.asarray(t, float); a = 2 * np.pi * t / 95 * (1 if seed % 2 else -1) + phi[0]; r = 1 + .13 * np.sin(2 * np.pi * t / 41 + phi[1]); C = np.stack([9.2 * r * np.cos(a), 0 * a, 7.6 * r * np.sin(a)], -1); C[..., 1] = Y.ground(C[..., 0], C[..., 2]) + 1.45 + .08 * np.sin(t / 3 + phi[2])
        yaw = np.arctan2(C[..., 0], C[..., 2]) + 1.5 * np.sin(2 * np.pi * t / 37 + phi[5]) + np.radians(30) * np.sin(2 * np.pi * t / 4.7 + phi[3]) + np.radians(9) * np.sin(2 * np.pi * t / 1.7); pit = np.radians(-13 + 15 * np.sin(2 * np.pi * t / 7.3 + phi[4])); return C, TP.ry(yaw) @ TL.turn(np.stack([pit, 0 * pit, 0 * pit], -1))
    home = lambda C, R: ((C - S0) @ A0 / size, A0.T @ R)                                  # the twin -> the walk's own session
    os.makedirs(f"{work}/raw-{w}", exist_ok=True); tt = np.arange(0, dur + 2, .2); C, R = pose(tt); cs, Rs = home(C, R); np.c_[tt, 0 * tt, cs, Rotation.from_matrix(Rs).as_quat(), 0 * tt].astype("<f4").tofile(f"{work}/raw-{w}/track-0000.bin")
    k = np.hanning(25); wob = np.stack([np.convolve(rng.normal(0, 1, len(tt)), k / np.sqrt((k ** 2).sum()), "same") for _ in range(6)], 1); near = np.where((tt > 100) & (tt < 110), 9., 1.); far = np.where(near > 3, .5, 0.)     # (a spell far from any photo: half a metre off, and to be left alone)
    lens = np.array([1.503, .693, .503, .504]); b_t = np.arange(1.3, dur, .4); pics = np.arange(2., dur - 2, 1.5) + .013; dep = pics + (.3 if old else 0.); b_t = np.sort(np.r_[b_t, dep]) if old else b_t; lat = np.stack([v.ravel() for v in np.meshgrid((np.arange(16) + .5) / 16, (np.arange(28) + .5) / 28)], 1)
    at = {n: [] for n in ("name", "kind", "ok", "gl", "lens", "page", "how", "batch", "filled")}; keys = []; P = {n: [] for n in ("of", "xyz", "z", "conf", "label", "uv")}

    def shot(t, uv):
        """What the depth picture given with the pose of time t holds at uv: session depth, confidence, label."""
        Ct, Rt = pose(np.array([t - g("age")])); D = rays(TL.four(Rt, Ct), lens[None] * [1 + g("longer"), 1 + g("longer"), 1, 1], np.array([0, len(uv)]), uv, BEND if g("bend") else 0.); z, kind = Y.see(np.repeat(Ct, len(uv), 0), D); L = z * np.linalg.norm(D, axis=1)
        if g("high"):
            z = np.where(kind == 2, z - g("high") / np.maximum(1e-3, -D[:, 1] + .05 * D[:, 0] - .03 * D[:, 2]), z)
        conf = rng.uniform(.02, 1, len(uv)); true = z.copy(); z = np.where(kind > 0, z, 0.); L = np.where(kind > 0, L, 0.); z = z * (1 + g("long") + g("curve") * (L * FT / 10 - 1)) * np.exp(rng.normal(0, .004) + rng.normal(0, 1, len(uv)) * (.015 + g("vague") * (conf < .4))); z = np.where((kind == 6) & (L > 5) & (D[:, 1] > .1), z * (1 + g("deep") / np.maximum(L, 1)), z); return z / size, conf, np.array([1, 2, 6, 0, 3, 0, 3])[kind], np.where(np.isfinite(true), true, 0) / size
    for i, t in enumerate(b_t):
        uv = lat[rng.random(len(lat)) < .8]; z, c, l, _ = shot(t, uv); k = (z > .3) & (z < 28); uv, z, c, l = uv[k], z[k], c[k], l[k]; Cs, Rq = (q[0] for q in home(*pose(np.array([t])))); P["of"].append(np.full(len(z), i)); P["xyz"].append(np.round(Cs + (TL.rays(uv, lens) * z[:, None]) @ Rq.T, 3)); P["z"].append(z); P["conf"].append(c); P["label"].append(l + 1); P["uv"].append(uv)
    ct, Rt = home(*pose(b_t)); ph_t = []
    for i, (t, td) in enumerate(zip(pics, dep)):
        nm = f"key-{i:04d}.jpg"; (cp,), (Rp,) = home(*pose(np.array([t]))); (cd,), (Rd,) = home(*pose(np.array([td]))); tk = t + .42; page = TL.Track(tt, np.round(cs, 3), Rs).at(tk)[1][0] if old else cp; V = np.eye(4); V[:3, :3] = Rp.T; V[:3, 3] = -Rp.T @ cp; keys.append(dict(name=nm, t=tk, proj=list(TL.proj_of(lens).T.ravel()), view=list(V.T.ravel()), **({} if old else dict(re=1)))); on = (np.arange(9216) % 72 % 2 == i % 2) & (np.arange(9216) // 72 % 2 == i // 2 % 2); z, c, z0 = np.zeros((3, 9216)); l = np.zeros(9216, int); z[on], c[on], l[on], z0[on] = shot(td, TL.CELL_UV[on]); r = TL.rays(TL.CELL_UV, lens) @ Rd.T; dist = lambda z: np.where(z > .3, np.linalg.norm(cd + r * z[:, None] - page, axis=1), 0); stem = f"{work}/raw-{w}/{nm[:-4]}"; ph_t.append(t)
        mm = lambda z: np.clip(np.round(1000 * dist(z)), 0, 65000); np.r_[72, 128, mm(z), np.round(255 * c)].astype("<u2").tofile(stem + ".rdepth"); np.r_[72, 128, mm(z0 * (1 + g("fill")) * np.exp(rng.normal(0, .02, len(z))))].astype("<u2").tofile(stem + ".sdepth"); np.r_[72, 0, 128, 0, l, np.full(len(l), 250)].astype("u1").tofile(stem + ".sem")
        for kind in ("rdepth", "sdepth"):
            for n, v in dict(name=nm, kind=kind, ok=True, gl=TL.four(Rd, cd), lens=lens, page=page, how=1 if old else 3, batch=int(np.argmin(np.abs(b_t - td))) if old else -1, filled=False).items():
                at[n].append(v)
    json.dump(keys, open(f"{work}/raw-{w}/keys-0000.json", "w")); q = {n: np.concatenate(v) for n, v in P.items()}; o = np.ones(len(b_t))
    np.savez(f"{work}/lag-{w}.npz", **{n: np.array(v) for n, v in at.items()}, b_t=b_t + .12, b_tau=-.12 * o, b_gl=TL.four(Rt, ct), b_lens=np.tile(lens, (len(b_t), 1)), b_ok=o > 0, b_of=q["of"], b_xyz=q["xyz"], b_z=q["z"], b_conf=np.round(255 * q["conf"]).astype("u1"), b_label=q["label"].astype("u1"), b_flags=np.where(q["conf"] < .2, 4, 0).astype("u1"), b_uv=q["uv"])
    np.savez(f"{work}/walk-{w}-p1.npz", t=tt, C=C + .012 * wob[:, :3] + far[:, None], R=TL.turn(np.radians(.08) * wob[:, 3:]) @ np.broadcast_to(A0, (len(tt), 3, 3)), cs=cs, size=size, size_sd=.002, sd_m=.013 + 0 * tt, sd_deg=.14 + 0 * tt, near_s=near, doubt=np.zeros(len(tt), bool), broken=np.zeros(len(tt), bool), ph_name=np.array([k["name"] for k in keys]), ph_t=np.array(ph_t))


def selftest():
    import tempfile
    global MOST; MOST = 8_000                                                                # (the numbers are rougher so, and the test a third shorter)
    t0 = time.time(); r = np.random.default_rng(2)
    with tempfile.TemporaryDirectory() as d:
        Y = Yard(); Y.files(d); tw = Twin(f"{d}/c1-clean.npz", [f"{d}/c1-air-locked.npz"], say=lambda s: None)
        # THE RAYS, held against the clean twin's own reader and against the yard's own sums
        o = np.stack([r.uniform(-14, 14, 400), r.uniform(1, 2, 400), r.uniform(-13, 13, 400)], 1); o = o[~((np.abs(o[:, 0]) < 5.5) & (np.abs(o[:, 2]) < 4))]; at = np.arange(len(o) + 1) * 40; oo = np.repeat(o, 40, 0); D = r.normal(size=(len(oo), 3)) * [1, .3, 1]; t, kind, _, cell, ok, N, _, _, _ = cast(o, at, D, tw.T, 60.); h = tw.clean.wall_hits(oo, D); m = kind == WALL; assert (h["ok"][m] == ok[m]).all() and np.allclose(h["t"][m], t[m]) and (h["cell"][m] == cell[m]).all() and m.sum() > 1000
        m = (kind == EARTH) & ok; e = tw.clean.ground_at(oo[m] + D[m] * t[m, None])["err"]; assert m.sum() > 500 and np.nanmax(np.abs(e)) < .012 and np.nanpercentile(np.abs(e), 85) < .001; t2, k2 = Y.see(oo, D); m = ok & (k2 != 6); assert np.mean(np.abs(t2[m] / t[m] - 1) < .003) > .995
        D = rays(TL.four(np.eye(3)[None], np.zeros((1, 3))), np.array([[1.5, .7, .5, .5]]), np.array([0, len(TL.CELL_UV)]), TL.CELL_UV, BEND); assert np.allclose(D[:, :2] * (1 + BEND * (D[:, :2] ** 2).sum(1))[:, None], TL.rays(TL.CELL_UV, np.array([1.5, .7, .5, .5]))[:, :2], atol=1e-6)
        # A POINT IN THE AIR: 5 ft past a crown along the ray, 5 ft before it, in it, and under the ground (nobody can say)
        c, rad = Y.crowns[3]; u = c / np.linalg.norm(c * [1, 0, 1]) * [1, 0, 1]; past, short = c + u * (rad + 1.5), c - u * (rad + 1.5); s, d_, ahead, behind = aside(np.array([past, short, c, c - [0, 9, 0]]), np.tile([*u, 9.], (4, 1)), tw.air); assert list(s) == [2, 2, 1, 0] and abs(behind[0] - 1.5) < .15 and np.isnan(ahead[0]) and abs(ahead[1] - 1.5) < .15 and .6 < d_[0], (s, d_, ahead, behind)
        ids, got, talk = ("1796247961444", "1796846156385", "1796674435810"), {}, {}
        for case, fault in (("faults", dict(long=.03, curve=.012, age=.10, bend=1, vague=.12, deep=1.6, fill=-.10, high=.03)), ("none", {})):
            mine = ids[:2]
            for i, w in enumerate(mine):
                _walked(d, Y, w, i, i == 0, dur=(170., 110.)[i], **fault)
            said = talk[case] = []; D, g = run(d, f"{d}/out.npz", (*mine, "123"), "p1", "c1", say=said.append, draws=40, plants=30_000, live=100_000); got[case] = g
            if "--talk" in sys.argv:
                print("\n".join(said))
            assert max(map(len, said)) <= 890 and any("123: LEFT OUT: no raw walk" in q for q in said) and not (D["fold"] == TC.LOCK_BOX).any() and set(COLUMNS.split()) == set(np.load(f"{d}/out.npz").files) - {"names", "late", "coverage", "said"}
            c, at = g["causes"], g["causes"]["at"]; print(f"  {case}: age {-1000 * at[0]:.0f} ms (another moment's {-1000 * at[1]:.0f}), bend {100 * at[2]:.0f}%, size {100 * at[3]:+.1f}% and {100 * at[4]:+.1f}% a 10 ft, ground {at[6] * IN:+.1f} in high; {time.time() - t0:.0f} s"); has = lambda q: sum(q in x for x in said[:next(i for i, x in enumerate(said) if x.startswith("IN SHORT"))]); last = " ".join(said[-9:-1]); hold = lambda k, v, room: low(c, k) - room <= v <= high(c, k) + room
            f = case == "faults"; assert hold(0, -.10 * f, .006) and hold(1, 0, .006) and hold(2, 1. * f, .08) and hold(3, .03 * f, .004) and hold(4, .012 * f, .002) and hold(6, .03 * f, .008) and hold(8, 0, .15), (c["at"], c["lo"], c["hi"])
            assert abs(1000 * g["slid"][0]["at"][0] + 100 * f) < 20 and abs(1000 * g["slid"][1]["at"][0] + 100 * f) < 25 and all(abs(100 * float(g[f"size {w}"]["at"][3]) - 3 * f) < 1.5 for w in mine)
            assert has("SAYS: the depth picture is") == f and has("SAYS: no age over 40 ms") == (not f) and has("they want the bend taken out") == f and has("straight rays are right for the depth") == (not f) and has("DRAWN TOO FAR") == f and (f or not has(". PROPOSED for a trial")) and has("THE SAME CELL RAW AND SMOOTHED") == has("RAW OR SMOOTHED (CAST_CONF") == 1 and not has("DOUBT") and ("they want the bend" in last) == f and "IN SHORT" in said[-10], "\n".join(said[-24:])
            air = D["kind"] == PLANT; far = air & (D["group"] == 2) & (D["ar"] > 8) & (D["ar"] < 20) & (D["src"] == LIVE) & D["told"]; wall = (D["kind"] == WALL) & ~D["edge"]; assert (D["gross"][far].mean() > .25) == f and D["gross"][wall & (D["src"] == LIVE)].mean() < (.45 if f else .02), (D["gross"][far].mean(), D["gross"][wall].mean())
            assert f or D["gross"][wall & (D["conf"] > .5)].mean() < .01
            into = np.nanmedian((D["ar"] - D["first"])[far & (D["conf"] > .5)]) * FT; assert (4.5 < into < 9) if f else abs(into) < .8, into      # (5.2 ft planted past the crown's near side, and the size)
        old = got["none"]["old grids"]; assert old["at"][8] > .7 and low(old, 8) > .3 and IN * old["at"][1] < 1.5 < 2.5 < IN * old["at"][0] < IN * old["at"][2] and 5 < 10 * old["at"][4] < 15, old
        assert {"pictures' cells tree", "live points tree"} & set(got["faults"]["win"] + got["faults"]["more"]) and not got["none"]["win"] and got["faults"]["plants under 60%"] and not got["none"]["plants under 60%"]
        # A TWIN WHOSE GROUND LIES 2 IN HIGH asks for a smaller size, and gets no correction by it
        k = np.flatnonzero(D["kind"] != PLANT); H_ = taken(D, k); b = np.where(H_["kind"] == EARTH, .05 / np.cos(np.radians(H_["angle"])), 0); H_.update({n: (H_[n] - b).astype(np.float32) for n in ("true", "near_side", "far_side")}); g_, l_ = {}, []; say_correction(Rows(H_, 40), "", l_.append, g_); c = g_["correction one for all walks"][0]; assert c["at"][4] > .2 > 0 > c["at"][3] and "none surely" in g_["short"][0], l_
        H_ = taken(D, k); H_["ar"] = np.where(H_["src"] == SMOOTH, H_["ar"] * .9, H_["ar"]); g_ = {}; say_correction(Rows(H_, 40), "", l_.append, g_); assert "the smoothed fill" in g_["short"][0] and "one for all walks:" not in g_["short"][0], l_       # (a fill drawn a tenth short is, and it alone)
        # A LENS 2% LONGER is told from a bent one; and of the same live points one in sixteen put short of its wall reads as that many, no more
        _walked(d, Y, ids[2], 2, False, longer=.02, dur=90.); W = Walk(d, ids[2], "p1"); fr = W.live(150_000); fr["w"], fr["vel"], fr["turn"] = W.moved(fr["t"]); J = judged(tw, W, fr); q = np.random.default_rng(1); c = causes(for_causes(tw, W, 0, fr, J, "", q), n=60); l_ = []; say_lens(Rows(taken(D, k), 10), c, l_.append, {}); assert abs(c["at"][8] - 1) < .3 and abs(c["at"][2]) < .35 and any("want a straight lens" in x for x in l_), (c, l_)
        fr["z"] = np.where((J["kind"][:] == WALL) & (q.random(len(fr["z"])) < 1 / 16), fr["z"] * .6, fr["z"]); r_, h_, _, _ = rows_of(tw, W, 0, fr, J, "", q, 20_000); r_ = {**r_, "names": np.array(ids[2:]), "late": np.zeros(len(r_["t"]))}; t_ = tables(Rows(r_, 10), Rows(r_, 10), h_, None, "", lambda s: None); b = [float(s["at"]) for (p_, g_, q_, _), (s, c) in t_.items() if g_ == 0 and c > .4 and not s["thin"]]; assert len(b) and abs(np.median(b) - 15 / 16) < .06, b
        # THE SHRUB BEFORE THE NORTH WALL, which the clean twin does not hold: its cells are charged to no wall, the wall beside it is judged
        W = Walk(d, ids[1], "p1"); fr = W.live(100_000); J = judged(tw, W, fr); _, k = Y.see(J["M"][J["fi"], :3, 3], J["D"]); north = (J["kind"] == WALL) & (J["id"] == 2); shrub = north & (k == 6) & (J["why"] != 2); assert shrub.sum() > 100 and (J["why"][shrub] == 3).mean() > .94 and (J["why"][north & (k == 1)] == 3).mean() < .02 and (J["why"][north & (k == 1)] == 0).mean() > .85, (np.bincount(J["why"][shrub]), np.bincount(J["why"][north & (k == 1)]))
        # the lock box opened: fold 3 and nothing else, by rules of the others
        fr["w"], fr["vel"], fr["turn"] = W.moved(fr.get("own", fr["t"])); tb = Twin(f"{d}/c1-clean.npz", [f"{d}/c1-air-locked.npz"], "lock box", lambda s: None); r, _, _, _ = rows_of(tb, W, 0, fr, judged(tb, W, fr), "lock box", np.random.default_rng(0)); q = {**r, "names": np.array(ids[1:2])}; assert (r["fold"] == 3).any() and all((q["fold"][a] == 3).all() and (q["fold"][b] != 3).all() for a, b in folds(q, "lock box"))
        # a folder without its air, or with another walk's files, does not go on
        for w, why in (("5", "no raw walk"), (ids[2], "not of one walk")):
            if w == ids[2]:
                os.replace(f"{d}/lag-{ids[0]}.npz", f"{d}/lag-{w}.npz"); p = dict(np.load(f"{d}/walk-{w}-p1.npz")); np.savez(f"{d}/walk-{w}-p1.npz", **{**p, "cs": p["cs"] + 1})
            assert why in (Walk(d, w, "p1").why or ""), Walk(d, w, "p1").why
        os.remove(f"{d}/c1-air-locked.npz"); os.remove(f"{d}/c1-air-second.npz")
        try:
            run(d, f"{d}/x.npz", ids, "p1", "c1", say=lambda s: None); raise AssertionError("it went on without any air")
        except SystemExit as e:
            assert "air" in str(e)
    print(f"tune_depth: ok ({time.time() - t0:.0f} s)")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    a = argparse.ArgumentParser(); a.add_argument("work"); a.add_argument("out"); a.add_argument("--walks", required=True); a.add_argument("--run", required=True); a.add_argument("--clean", required=True); a.add_argument("--lockbox", action="store_true"); a.add_argument("--bent", action="store_true"); a.add_argument("--dusk"); a = a.parse_args()
    if run(a.work, a.out, [w for w in a.walks.split(",") if w], a.run, a.clean, "lock box" if a.lockbox else "", a.bent, a.dusk.split(",") if a.dusk is not None else None) is None:
        sys.exit(1)


if __name__ == "__main__":
    main()
