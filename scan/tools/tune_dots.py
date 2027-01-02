"""
THE 3D VIEW'S DOTS AGAINST THE CLEAN TWIN (core session, 2026-12-25; docs/TWIN-TUNING.md 6.71, its rule 3). The second lot only: there is no twin of the first.

    python -I scan/tools/tune_dots.py clean.npz twin-map.json <name>=<mapcloud.bin> [<name>=<mapcloud.bin> ...]
    python -I scan/tools/tune_dots.py --hang clean.npz twin-map.json <the locked capture's air.npz> <the second's> <name>=<mapcloud.bin> [..]      THE STRAYS AWAY FROM WALLS (6.103; at the end of this file)
    python -I scan/tools/tune_dots.py --surface clean.npz twin-map.json <the locked capture's air.npz> <the second's> mapcloud.bin surface.npz      ONE SURFACE OF THE WALKS (6.105; the rules T0 to T6, at the end of this file)
    python -I scan/tools/tune_dots.py --selftest

A dot the map took for ground is held to the nearest level of its own square foot of the twin; a dot it took for built to the wall of the twin it stands before, behind or in
(within 3 ft), where the twin saw that very foot of wall. The view's heights and the twin's need not start from the same zero, and a wall may be laid some inches off: so one
middle is taken out a 12 ft tile of ground, and one a wall, over ALL the file's dots there, and what is left is how thick and how rough the thing is drawn. How far the walls'
middles stand off is said beside it. Files are told apart dot by dot by the share of the other looks that agree (asked.py), where they have it. Judges, never an input.
THE HEIGHTS (6.126): the file counts them from the lot's middle ground, the twin's tie from another zero far below, and the twin leans by a hair. So the difference is taken off along the MAP'S own upright, in held(), laid(), haze_of() and wall_dots_why.py's one(). Until 2027-01-02 it went
along the twin's, and every dot of the second lot was judged 16.7 in aside. DOTS_HEIGHTS=old (S12: heights=old, or heights=both for the two beside each other) gives that way back, to read old numbers beside new and for nothing else.
Last of all THE HAZE COUNT (6.118 (2)): how many wall dots stand 6 to 36 in off, each map beside the first named, by wall, with the dots 36 to 60 in off and the walls' cover. haze_count() is its home: wall_marks.py asks the same of cells.
"""
import gzip
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FT, IN, TILE, NEAR = .3048, .0254, 12 * .3048, 3 * .3048
OLD_HEIGHTS = {"": False, "old": True}[os.environ.get("DOTS_HEIGHTS", "")]      # (6.126; any other word stops here)


def read(path):
    b = gzip.decompress(open(path, "rb").read()); n = int.from_bytes(b[4:8], "little"); h = json.loads(b[8:8 + n]); at = [8 + n + -(8 + n) % 4]

    def part(count, kind="u1"):
        a = np.frombuffer(b, kind, count, at[0]); at[0] += a.nbytes + -a.nbytes % 4; return a
    N, g = h["n"], h["grid"]; pos = part(3 * N, "<i2").reshape(-1, 3) / 100.; col = part(4 * N).reshape(-1, 4); used = part(N); part(g["w"] * g["h"]); part(g["w"] * g["h"]); over, seen = part(N), part(N)
    sh = part(N).astype(float) if h.get("asked") else np.full(N, 255.); line = part(N) if h.get("line") else None      # (own-line, 6.115: 0 faint, 1 half way, 2 full, 3 as the share has it)
    return dict(P=pos + [*h["middle"], 0.], kind=col[:, 3], used=used, share=np.where(sh > 200, np.nan, sh / 200), over=over, seen=seen, walks=[(str(w.get("id", "")), int(w["n"])) for w in h.get("walks", [])], under=h.get("under", ""), heights=h.get("heights", ""), vox=h.get("vox"), mid=h["middle"], line=line)


def middles(k, x):
    """The middle of x over each k, laid back on the rows"""
    u, i = np.unique(k, return_inverse=True); o = np.lexsort((x, i)); n = np.bincount(i); s = np.cumsum(n) - n; return x[o][s + n // 2][i], i, n


def upright(B, old=None):
    """Where a dot goes in the twin's frame for each metre of the twin's height it is raised by: along the map's own upright (B: map to twin), which is not quite the twin's (6.126). old: along the twin's own, as until 2027-01-02; None: as DOTS_HEIGHTS says"""
    return np.array([0., 1., 0.]) if (OLD_HEIGHTS if old is None else old) else B[:3, 2] / B[1, 2]


def level_of(T, X, up, steps=True, start=0.):
    """THE ZERO OF THE HEIGHTS of ground dots X in the twin's frame, sought in four rounds (the nearest level is only the right one once it is known; each round along `up`, for ground that falls is read elsewhere under a dot still aside) -> (the dots less it, it, m).
    steps: whether the twin's step squares have a say, as in every number so far. They should have none: inside such a square's reach a dot is called 0 off wherever it lies, so the zero comes to rest at the side it came from (docs/TWIN-TUNING.md 6.128). start: where it is sought from, m"""
    y = X + start * up if start else X
    for _ in range(4):
        g = T.ground_at(y); ok = g["ok"] if steps else g["ok"] & ~T.T["g"]["step"][np.maximum(g["id"], 0)]; far = float(np.median(g["err"][ok])) if ok.any() else 0.; y = y - far * up
    return y, float(np.median((X - y)[:, 1])) if len(X) else 0.


def held(T, M, D, old=None):
    """-> {"ground": (rows, inches off), "walls": (rows, inches off its wall's middle, inches the walls' middles stand off), "at": what was taken out to say so}"""
    from tune_clean import FACE, PHANTOM, SQ, on_face
    B = np.linalg.inv(M); X = D["P"] @ B[:3, :3].T + B[:3, 3]; up = upright(B, old); out = {}
    r = np.flatnonzero(D["used"] == 1); y, zero = level_of(T, X[r], up)
    g = T.ground_at(y); ok = np.flatnonzero(g["ok"] & (np.abs(g["err"]) < 1.)); t = np.floor(y[ok][:, [0, 2]] / TILE).astype(int); e = g["err"][ok]
    m, i, n = middles(t[:, 0] * 100003 + t[:, 1], e) if len(ok) else (e, np.zeros(0, int), np.zeros(0, int)); out["ground"] = (r[ok], np.abs(e - m) / IN); at = dict(zero=zero, up=up, ground_off=(e - m) / IN, tile=i, tile_n=n, tile_key=np.unique(t[:, 0] * 100003 + t[:, 1]), tile_mid=np.array([m[j] for j in np.unique(i, return_index=True)[1]]) if len(ok) else e, tile_sq=np.floor(y[ok][:, 0] / SQ).astype(np.int64) * 1000003 + np.floor(y[ok][:, 2] / SQ).astype(np.int64))
    F, C, may = T.T["f"], T.T["c"], T.may("wall", "wall_place"); r = np.flatnonzero((D["used"] == 2) | (D["used"] == 3)); Y = X[r] - zero * up; best, who, foot = np.full(len(r), NEAR), np.full(len(r), -1), np.zeros(len(r), np.int64)
    for f in np.flatnonzero(may & (F["mark"] != PHANTOM)):
        k = np.flatnonzero(np.linalg.norm(Y - F["centre"][f], axis=1) < np.hypot(F["half_l"][f], F["half_h"][f]) + NEAR); u, v, d = on_face(F, f, Y[k]); a, b = np.floor(u / SQ).astype(int), np.floor(v / SQ).astype(int)
        q = (a >= 0) & (a < F["nu"][f]) & (b >= 0) & (b < F["nv"][f]); c = T._cells[f] + a * F["nv"][f] + b; q[q] = C["state"][c[q]] == FACE; d = np.where(q, d - np.clip(d, C["lo"][np.where(q, c, 0)], C["hi"][np.where(q, c, 0)]), np.inf)
        w = np.abs(d) < np.abs(best[k]); best[k[w]] = d[w]; who[k[w]] = f; foot[k[w]] = c[w]
    ok = np.flatnonzero(who >= 0); m, i, n = middles(who[ok], best[ok]) if len(ok) else (best[ok], np.zeros(0, int), np.zeros(0)); at |= dict(wall=who[ok], wall_mid=m, wall_sq=foot[ok], wall_off=(best[ok] - m) / IN); mm = np.array([abs(m[i == j][0]) / IN for j in np.flatnonzero(n >= 50)])
    out["walls"] = (r[ok], np.abs(best[ok] - m) / IN, mm); out["at"] = at; return out


def told(name, D, H, say=print):
    p = lambda v: " / ".join(f"{x:.1f}" for x in np.percentile(v, (50, 80, 95))) if len(v) >= 50 else "too few"; res = {}
    for z in ("ground", "walls"):
        r, e = H[z][:2]; s = D["share"][r]; sets = [("every dot", np.ones(len(r), bool))]
        if np.isfinite(s).any():
            sets += [("half or more agree", s >= .5), ("a quarter to a half", (s >= .25) & (s < .5)), ("under a quarter", s < .25), ("nobody else looked", np.isnan(s))]
        res[z] = {nm: (int(k.sum()), np.percentile(e[k], (50, 80, 95)).tolist() if k.sum() >= 50 else None) for nm, k in sets}
        say(f"  {name}: {z}, off the twin's, 50 / 80 / 95 of 100, in: " + "; ".join(f"{nm} {p(e[k])} ({k.sum():,})" for nm, k in sets) + (f"; the walls' own middles off it {p(H[z][2]) if len(H[z][2]) >= 50 else ' / '.join(f'{x:.1f}' for x in np.percentile(H[z][2], (50, 80)))} ({len(H[z][2])} walls)." if z == "walls" and len(H[z][2]) else "."))
    return res


# ---- THE STRAYS AWAY FROM WALLS, A COUNT (--hang; docs/TWIN-TUNING.md 6.103: every number here is fixed there, and none is a word) ----
# A dot HANGS where both captures' air is seen empty in every 4 in box within the ball about it, and no sure matched photo point of either stands there. The twin judges; nothing is taken out, and no lidar is read.

SORTS = ("ground", "built", "trees", "low plants", "the rest")
LOOSE = (1, 3, 4)                            # what H1, H2 and H3 ask: built, low plants, the rest (a twig may be missed by the twin's own depth)
HIGH_OVER, LOW_OVER, TOP_OVER = 8, 4, 24     # tenths of a metre over the ground, as the file has it: 2.5 ft, 1.25 ft, 8 ft
BALLS = dict(HIGH=2 * FT, LOW=1 * FT)
READERS = (0., .1)                           # how much of a ball may be boxes nobody can tell: none; and only if that finds under 30% of what is put in the air (H0), one in ten
SHARES = (("under 10%", 0, .1), ("10-25%", .1, .25), ("25-50%", .25, .5), ("50-75%", .5, .75), ("over 75%", .75, 9))


def sort_of(D):
    """0 ground, 1 built, 2 trees, 3 low plants, 4 the rest: as asked.py's print has them"""
    k, u = D["kind"], D["used"]; return np.where((k == 6) | (k == 12), 2, np.where(k == 2, 3, np.where(u == 1, 0, np.where((u == 2) | (u == 3), 1, 4))))


def airs(paths, say):
    """Both captures' air as tune_depth.py reads it, and in it, as a thing that stands, every box with a sure matched point"""
    import tune_depth as TD
    A = []
    for p in paths:
        a = TD.air_of(p, say)
        if a is None:
            continue
        with np.load(p) as z:
            if "stands" in z.files:
                n = z["stands"]
                for i in range(len(n)):
                    a[0][i] |= np.where(n[i] > 0, 2, 0).astype(np.uint8)
                del n
            else:
                say("  it holds no matched points: a thin thing its depth missed counts as air.")
        A.append(a)
    if not A:
        raise SystemExit("no air of the twin may be read: nothing can be said of a stray")
    A += [(np.zeros((1, 1, 1), np.uint8), np.full(3, 1e9), A[0][2])] * (2 - len(A)); return TD.Grids(A[0][0], A[0][1], A[1][0], A[1][1], A[0][2])


def stand(X, A, r, miss=0.):
    """Each place: 1 something stands within r, 2 every box that near is seen empty (it hangs), 0 cannot say. (tune_depth.aside says the same 2; its 1 is not to be had where the dot's own box is not known: here a thing beside it is enough.)
    miss: that share of the boxes may be ones nobody can tell, and it hangs all the same if nothing stands in the rest (READERS)"""
    import tune_depth as TD
    global _STAND
    if _STAND is None:
        import numba as nb
        ask = TD._ask

        @nb.njit(nogil=True, cache=False)
        def _STAND(i0, i1, X, A, off, may, out):
            for i in range(i0, i1):
                say_, none = 2, 0
                for j in range(len(off)):
                    q = ask(A, X[i, 0] + off[j, 0], X[i, 1] + off[j, 1], X[i, 2] + off[j, 2])
                    if q == 2:
                        say_ = 1; break
                    if q == 0:
                        none += 1
                out[i] = 0 if say_ == 2 and none > may else say_
    off = np.r_[np.zeros((1, 3)), TD.BALL[TD.BALL_R <= r + 1e-9]]; out = np.zeros(len(X), np.uint8); X = np.ascontiguousarray(X, np.float64)
    if len(X):
        TD.shared(_STAND, len(X), X, A, off, int(miss * len(off) + 1e-9), out)
    return out


_STAND = None


def closed(X, r=0.):
    """Whether a place, or its ball of r, reaches into the lock box (fold 3)"""
    from tune_clean import fold_of
    out = np.zeros(len(X), bool)
    if not len(X):
        return out
    a = np.floor((X[:, [0, 2]].min(0) - r) / 8).astype(int) - 1; b = np.floor((X[:, [0, 2]].max(0) + r) / 8).astype(int) + 2; g = np.stack(np.meshgrid(*(np.arange(*v) for v in zip(a, b)), indexing="ij"), -1); F = (fold_of(g[..., 0].ravel() * 8 + 4., g[..., 1].ravel() * 8 + 4.)[1] == 3).reshape(g.shape[:2])
    for dx, dz in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r), (.7 * r, .7 * r), (-.7 * r, .7 * r), (.7 * r, -.7 * r), (-.7 * r, -.7 * r)) if r else ((0, 0),):
        t = np.floor((X[:, [0, 2]] + [dx, dz]) / 8).astype(int) - a; out |= F[t[:, 0], t[:, 1]]
    return out


def laid(D, M, at):
    """Every dot in the twin's own frame: its height by the middle of its 12 ft tile's ground, or by the file's zero where that has under 50 dots"""
    B = np.linalg.inv(M); X = D["P"] @ B[:3, :3].T + B[:3, 3] - at["zero"] * at["up"]; t = np.floor(X[:, [0, 2]] / TILE).astype(int); k = t[:, 0] * 100003 + t[:, 1]
    if len(at["tile_key"]):
        j = np.minimum(np.searchsorted(at["tile_key"], k), len(at["tile_key"]) - 1); X[:, 1] -= np.where((at["tile_key"][j] == k) & (at["tile_n"][j] >= 50), at["tile_mid"][j], 0.)
    return X


SEEN = (.1, .3)      # in: how near the mended way must come to the file raised first, in every number; how near the old way's miss must come to the height times the lean


def mend_seen(name, T, M, D, say=print, most=300000):
    """IS THE MEND RIGHT ON THIS VERY FILE (6.126 (6) 3)? The same dots (one in so many of a big file) judged three ways: as mended; with the FILE raised to the tie's zero in the map's own frame first, and only then turned, by the old code, which then has nothing left to take off; and the old way.
    The first two must say the same and the third must stand aside by the height times the lean. Where the walks were laid does not come into it: it is one file against itself. It says nothing of whether the tie is right. Else it stops: no number is to be read"""
    k = np.arange(0, len(D["P"]), max(1, len(D["P"]) // most)); E = dict(P=D["P"][k], used=D["used"][k]); B = np.linalg.inv(M); new, old = held(T, M, E, False), held(T, M, E, True); R = dict(E); H, raised = old, 0.
    for _ in range(3):
        up = -H["at"]["zero"] / B[1, 2]; raised += up; R["P"] = R["P"] + [0, 0, up]; H = held(T, M, R, True)
    at80 = lambda h: [float(np.percentile(h[z][1], 80)) if len(h[z][1]) else np.nan for z in ("ground", "walls")]; u = np.isin(E["used"], (1, 2, 3)); lay = lambda d, h: laid(dict(P=d["P"][u]), M, h["at"]) / IN  # noqa: E731
    a, b, c = lay(E, new), lay(R, H), lay(E, old); aside = lambda v: float(np.median(np.hypot(*(v - b)[:, [0, 2]].T))) if u.any() else 0.; flat = lambda v: np.hypot(*(v - b)[:, [0, 2]].T).max(initial=0); n = M[:3, 1] / np.linalg.norm(M[:3, 1]); wide = abs(raised) * float(np.hypot(n[0], n[1]) / abs(n[2])) * float(np.cbrt(abs(np.linalg.det(B[:3, :3])))) / IN  # noqa: E731
    x, y, z = at80(new), at80(H), at80(old); like = [p == q or abs(p - q) <= SEEN[0] or (np.isnan(p) and np.isnan(q)) for p, q in zip(x, y)]; high = abs(float(np.median((a - b)[:, 1]))) if u.any() else 0.; two = lambda v: " and ".join("not told" if np.isnan(q) else f"{q:.2f}" for q in v)  # noqa: E731
    ok = all(like) and flat(a) <= SEEN[0] and high <= SEEN[0] and abs(aside(c) - wide) <= SEEN[1]
    say(f"  {name}: THE HEIGHTS (docs/TWIN-TUNING.md 6.126): {u.sum():,} of its dots, the file raised {raised / FT:,.0f} ft first against the same taken off after: as mended {flat(a):.2f} in aside at most and {high:.2f} in height; the old way {aside(c):.1f} in aside, where the twin's lean makes {wide:.1f}. Ground and walls at 80, in: raised first {two(y)}, mended {two(x)}, the old way {two(z)}. "
        + ("THE MEND IS SEEN" + (", though here there is hardly a lean to see it by" if wide < 1 else "") if ok else "THE MEND IS NOT SEEN") + ". Counted here: " + ("THE OLD WAY." if OLD_HEIGHTS else "as mended."))
    if not ok:
        raise SystemExit("THE HEIGHTS ARE NOT TAKEN OFF WHERE THEY BELONG: nothing of this run is read, what stands above too")
    return flat(a), aside(c), wide


def off_things(X, T, r):
    """Whether a place is over r from every clean wall, deck and square of ground, and over 3 ft from every clean trunk (which are not asked of at all)"""
    from scipy.spatial import cKDTree
    from tune_clean import PHANTOM, SQ, place_of
    F, G, S = T.T["f"], T.T["g"], []; h = np.array([1, 3, 5]) / 6
    for f in np.flatnonzero(F["mark"] != PHANTOM):
        u, v = ((np.arange(n)[:, None] + h).ravel() * SQ for n in (F["nu"][f], F["nv"][f])); u, v = (a.ravel() for a in np.meshgrid(u, v)); S.append(place_of(F, f, u, v))
    for dx in (.25, .75):
        S.extend(np.c_[(G["ix"] + dx) * SQ, G["y"], (G["iz"] + dz) * SQ] for dz in (.25, .75))
    S = np.concatenate(S); S = S[np.isfinite(S).all(1)]; far = ~np.isfinite(cKDTree(S).query(X, distance_upper_bound=r, workers=-1)[0]); t = T.T.get("t")
    for i in range(len(t["r"]) if t else 0):
        up = (X[:, 1] - t["foot"][i][1]) / max(.2, t["dir"][i][1]); ax = t["foot"][i][None, [0, 2]] + up[:, None] * t["dir"][i][None, [0, 2]]; far &= np.hypot(*(X[:, [0, 2]] - ax).T) > 3 * FT + t["r"][i]
    return far


def quiet(P, sort, used, share):
    """THE QUIET DOTS of 6.103 (4): the map's own ground and built ones that nobody else looked at, with 3 or more dots of their own sort within 2 ft that half or more of the other looks bear out. Only which they are: nothing is dropped"""
    from scipy.spatial import cKDTree
    out = np.zeros(len(P), bool)
    for z in (0, 1):
        k = (sort == z) & (used >= 1) & (used <= 3); g = np.flatnonzero(k & (np.nan_to_num(share) >= .5)); i = np.flatnonzero(k & np.isnan(share))
        if len(g) >= 3 and len(i):
            out[i] = np.isfinite(cKDTree(P[g]).query(P[i], k=3, distance_upper_bound=2 * FT, workers=-1)[0][:, 2])
    return out


def nearer(e, g, a, b, times=400, seed=1):
    """How far off the dots of b are against those of a, at 50, 80 and 95 in 100, and how the ratio at 80 falls when the pieces g (walls, tiles) are drawn anew `times` times -> (a's three, b's three, the bad end of that ratio's 90% range, pieces with 50 of b's dots)"""
    n = int(g.max(initial=-1)) + 1; W = 1500; x = np.minimum((e * 20).astype(int), W - 1); pick = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), times); R = []      # (a twentieth of an inch a bin)
    for k in (a, b):
        c = np.cumsum(pick @ np.bincount(g[k] * W + x[k], minlength=n * W).reshape(n, W), 1); R.append((c < .8 * c[:, -1:]).sum(1) + .5)
    return np.percentile(e[a], (50, 80, 95)), np.percentile(e[b], (50, 80, 95)), float(np.percentile(R[1] / R[0], 95)), int((np.bincount(g[b], minlength=n) >= 50).sum())


def word(ok, enough):
    return "NOT TOLD" if not enough else "HOLDS" if ok else "FAILS"


def but_one(k, place):
    """All rows but those in the one 26 ft square that holds most of k: no word may hang on one thing (a car moved, a hedge cut)"""
    n = np.bincount(place[k]); return place != int(n.argmax()) if n.any() else np.ones(len(place), bool)


def hang(name, D, T, M, A, say=print):
    """The count and the words of 6.103 (2) and (4) on one map -> {word: what it says}, and the numbers"""
    from tune_clean import FACE, PHANTOM, SQ, place_of
    rng = np.random.default_rng(1); H = held(T, M, D); at = H["at"]; X = laid(D, M, at); sort, sh, seen, over = sort_of(D), D["share"], D["seen"], D["over"]; who = np.repeat(np.arange(len(D["walks"])), [n for _, n in D["walks"]]); W = len(D["walks"]); O = {}
    assert len(who) == len(X), "the file's walks do not add up to its dots"; pc = lambda a, b: f"{100 * a / b:.1f}%" if b else "none"  # noqa: E731
    use = D["used"] != 4; sure = (np.nan_to_num(sh) >= .9) & (seen >= 10); place = np.unique(np.floor(X[:, [0, 2]] / 8) @ [1e5, 1.], return_inverse=True)[1].ravel(); draw = rng.random(len(X)); told_off = ""
    for miss in READERS:      # (which reader is used hangs on what was put in the air by hand, never on what hangs)
        shut = {}; band = {"HIGH": use & (over >= HIGH_OVER), "LOW": use & (over >= LOW_OVER) & (over < HIGH_OVER)}; st = np.full(len(X), 9, np.uint8)      # 9: not asked
        for b, r in BALLS.items():
            i = np.flatnonzero(band[b]); c = closed(X[i], r); shut[b] = int(c.sum()); band[b][i[c]] = False; i = i[~c]; st[i] = stand(X[i], A, r, miss)
        # H0: the dots every other look bears out: how often are they called hanging, and how often once put where nothing is
        out_ = np.zeros(W, bool); false, told, kept_out, H0_said = {}, {}, 0., []
        for b, r in BALLS.items():
            k = band[b] & sure & ((st == 1) | (st == 2)); n = np.bincount(who[k], minlength=W); h = np.bincount(who[k & (st == 2)], minlength=W); f = h / np.maximum(n, 1)
            if b == "HIGH":
                out_ = (n >= 300) & (f > .02); sure_n = int(n.sum()); kept_out = float(n[out_].sum() / max(1, sure_n))
            q = k & ~out_[who]; false[b] = (int((st[q] == 2).sum()), int(q.sum())); i = np.flatnonzero(band[b] & sure & ~out_[who]); i = np.sort(i[np.argsort(draw[i])[:60000]]); got = []
            for v in ((0, 5, 0), (5, 0, 0), (-5, 0, 0), (0, 0, 5), (0, 0, -5)):
                Y = X[i] + np.array(v) * FT; Y = Y[~closed(Y, r)]; s = stand(Y, A, r, miss); got.append((int((s == 2).sum()), len(Y)))
            told[b] = sum(a for a, _ in got) / max(1, sum(n_ for _, n_ in got))
            H0_said.append(f"  {name}, {b}, FALSE CALLS: dots that 90% or more of the others bear out and 10 pictures or more saw, called hanging: {pc(*false[b])} of {false[b][1]:,} judged; by walk " + ", ".join(f"{j + 1}: {100 * f[j]:.1f}% of {n[j]:,}" for j in range(W) if n[j]) + f"; by kind " + ", ".join(f"{nm} {pc(int((q & (sort == z) & (st == 2)).sum()), int((q & (sort == z)).sum()))}" for z, nm in enumerate(SORTS) if (q & (sort == z)).any()) + f". TOLD: the same dots put 5 ft up {pc(*got[0])} called hanging, 5 ft to four sides {', '.join(pc(*v) for v in got[1:])}: {100 * told[b]:.0f}% in all.")
        if told["HIGH"] >= .3:
            break
        told_off += f"with {'every box' if not miss else 'nine boxes in ten'} asked to be seen empty TOLD is {100 * told['HIGH']:.0f}% HIGH; "
    say(f"  {name}: {len(X):,} dots of {W} walks; {int((~use).sum()):,} laid along a photo's line, no depth of their own, left out; " + "; ".join(f"{b} ({'2.5 ft up or more, a ball of 2 ft' if b == 'HIGH' else '1.25 to 2.5 ft up, a ball of 1 ft'}) {int(band[b].sum()):,} asked, {shut[b]:,} more in or at the lock box's tiles not asked" for b in BALLS) + f". THE READER: {told_off}{'every box' if not miss else 'nine boxes in ten'} of the ball seen empty, and nothing standing in it.")
    row = lambda k: (lambda n: f"{pc(n[2], n[1] + n[2])} of {n[1] + n[2]:,} (cannot say {n[0]:,})")(np.bincount(st[k], minlength=3)[:3])  # noqa: E731
    for b in BALLS:
        B = band[b]; L = B & np.isin(sort, LOOSE); many = [("1", 1, 1), ("2", 2, 2), ("3-4", 3, 4), ("5-9", 5, 9), ("10+", 10, 255)]
        say(f"  {name}, {b}, HANGING, of those the twin can judge: by kind: " + "; ".join(f"{nm} {row(B & (sort == z))}" for z, nm in enumerate(SORTS)) + f"; BUILT, LOW PLANTS AND THE REST TOGETHER {row(L)}.")
        say(f"  {name}, {b}, those three by the share of the other looks that agree: " + "; ".join(f"{nm} {row(L & (sh >= lo) & (sh < hi))}" for nm, lo, hi in SHARES) + f"; nobody else looked {row(L & np.isnan(sh))}.")
        say(f"  {name}, {b}, those three by the pictures that saw their foot: " + "; ".join(f"{nm} {row(L & (seen >= lo) & (seen <= hi))}" for nm, lo, hi in many) + ".")
        say(f"  {name}, {b}, those three by walk (its number in the file): " + "; ".join(f"{q + 1}: {row(L & (who == q))}" for q in range(W)) + ".")
    [say(v) for v in H0_said]; O["H0"] = "VOID" if sure_n >= 5000 and (kept_out > 1 / 3 or false["HIGH"][0] > .02 * false["HIGH"][1]) else "NOT TOLD" if false["HIGH"][1] < 5000 or told["HIGH"] < .3 else "HOLDS"; low_ok = false["LOW"][1] >= 5000 and false["LOW"][0] <= .02 * false["LOW"][1] and told["LOW"] >= .3
    say(f"  {name}: walks left out of what follows, over 2% called falsely by themselves: {', '.join(str(j + 1) for j in np.flatnonzero(out_)) or 'none'}, {100 * kept_out:.0f}% of such dots (a third at most). RULE H0 (false calls 2% at most of 5,000, else VOID; told 30% or more, HIGH, else NOT TOLD): {O['H0']}. LOW by the same numbers: {'fit to count' if low_ok else 'NOT fit to count, so M is asked of HIGH alone'}.")
    L = band["HIGH"] & np.isin(sort, LOOSE) & ~out_[who]; hung = L & (st == 2); f_ = false["HIGH"][0] / max(1, false["HIGH"][1]); fine = O["H0"] == "HOLDS"

    def strays(k):      # (how many hang, of how many judged; and the share made up for both faults of the count: less what is called falsely, divided by TOLD)
        a, b = int((k & (st == 2)).sum()), int((k & (st == 1)).sum()); h = max(0., a - f_ * (a + b)) / max(told["HIGH"], .01); return a, a + b, h / max(1., h + b), h / max(1., h + b) >= .03 and a >= 2 * f_ * (a + b)
    nh, judged, part, many_ = strays(L); rest = strays(L & but_one(hung, place)); O["H1"] = "NOT TOLD" if not fine or judged < 20000 else "FEW" if not many_ else "MANY" if rest[3] else "ONE PLACE"
    looked = hung & np.isfinite(sh); half_ = lambda k: (int((k & (sh < .1)).sum()), int(k.sum())); (low, asked_), (l1, a1) = half_(looked), half_(looked & but_one(looked, place)); O["H2"] = word(low >= .5 * asked_ and l1 >= .5 * a1, fine and asked_ >= 2000 and a1 >= 1000)
    say(f"  {name}: H1 (built, low plants and the rest, HIGH): {nh:,} hanging of {judged:,} judged, {pc(nh, judged)}; less the false calls and divided by TOLD {100 * part:.1f}%, and {100 * rest[2]:.1f}% without the one 26 ft square that holds most (3 in 100 of 20,000, both, and twice the false calls): {O['H1']}. H2 (half of the hanging ones that were asked, 2,000 or more, have a share under 10%, and without their one square too, 1,000 or more): {low:,} of {asked_:,}, {pc(low, asked_)}, {pc(l1, a1)} without: {O['H2']}; {nh - asked_:,} hanging ones nobody else looked at.")
    # H3: a real thing the others looked through: off everything the clean twin names, yet something the twin saw stands within 4 in
    i = np.flatnonzero(band["HIGH"] & ~out_[who] & (sh < .1) & (sort != 0)); real = i[(stand(X[i], A, 4 * IN + .001) == 1) & off_things(X[i], T, 2 * FT)]; a3, t3 = int(np.isin(sort[real], LOOSE).sum()), int((sort[real] == 2).sum()); O["H3"] = word(a3 <= .1 * (a3 + low), fine and a3 + low >= 1000)
    say(f"  {name}: H3, LOOKED THROUGH THOUGH REAL (share under 10%, over 2 ft from every clean wall, deck and ground, 3 ft from the trunks, and within 4 in of what the twin saw stand): {a3:,} of built, low plants and the rest, against {low:,} hanging: {pc(a3, a3 + low)} (10% at most of 1,000 or more): {O['H3']}. Trees beside it, in no rule: {t3:,}.")
    # M: what of the map's own squares and cubes hangs whole
    N = {}; e, n = np.floor(D["P"][:, 0] / FT).astype(np.int64) + (1 << 20), np.floor(D["P"][:, 1] / FT).astype(np.int64) + (1 << 20); up = np.floor(over * .1 / FT).astype(np.int64); there = use & (over >= LOW_OVER) & (over <= TOP_OVER) & ~out_[who]; v_low = told["LOW"] if low_ok else told["HIGH"]
    for nm, k, key in (("squares", there & (D["used"] == 2), (e << 21) | n), ("squares of what the map left out too", there & ((D["used"] == 2) | (D["used"] == 3)), (e << 21) | n), ("cubes", there & ((sort == 2) | (sort == 3)), (e << 26) | (n << 5) | up)):
        _, c1, c = np.unique(key[k], return_index=True, return_inverse=True); c = c.ravel(); m = len(c1); s = st[k]; cnt, bad, hi, past = np.bincount(c, minlength=m), np.bincount(c, s != 2, m), np.bincount(c, over[k] >= HIGH_OVER, m) > 0, np.bincount(c, sh[k] < .1, m); w = (cnt >= 3) & (bad == 0)
        w &= hi | low_ok; u = w & (2 * past >= cnt); v = 1 / np.maximum(np.where(hi, told["HIGH"], v_low), .01); far_ = but_one(np.flatnonzero(u), place[k][c1]) if u.any() else u; N[nm] = (int(w.sum()), int(u.sum()), float(v[u].sum()), float(v[u & far_].sum()), int((cnt >= 3).sum()))
    O["M"] = word(N["squares"][3] >= 100 or N["cubes"][3] >= 300, fine); O["M"] = {"HOLDS": "REACHED", "FAILS": "NOT REACHED"}.get(O["M"], O["M"])
    say(f"  {name}: M, THE MAP'S PART, 1.25 to 8 ft up, 3 dots or more and every one hanging; of them, half their dots or more with a share under 10% (a weight can change no other); those divided by TOLD; and without the one 26 ft square that holds most: " + "; ".join(f"{'its own built ' if nm == 'squares' else '1 ft '}{nm} {a:,} of {tot:,}, {u:,}, {c:,.0f}, {d:,.0f}" for nm, (a, u, c, d, tot) in N.items()) + f" (the last number: 100 of its own built squares or 300 cubes of plant): {O['M']}. (The lock box's tiles are not in it.)")
    # Q1 to Q3: the quiet dots, not yet built
    q = quiet(D["P"], sort, D["used"], sh); none = np.isnan(sh); half = np.nan_to_num(sh) >= .5; bold, new = half | none, half | (none & ~q); word_ = {}; newest = who == max(range(W), key=lambda j: D["walks"][j][0], default=-1)
    say(f"  {name}: QUIET (nobody else looked, 3 borne out of its own sort within 2 ft): {pc(int((q & (sort == 0)).sum()), int((none & (sort == 0)).sum()))} of the ground's {int((none & (sort == 0)).sum()):,} dots nobody else looked at, {pc(int((q & (sort == 1)).sum()), int((none & (sort == 1)).sum()))} of the built's {int((none & (sort == 1)).sum()):,}.")
    p = lambda v: " / ".join(f"{x:.1f}" for x in v)  # noqa: E731
    for z, g, least, by in (("walls", at["wall"], 10, .85), ("ground", at["tile"], 30, .90)):
        rows, e_ = H[z][:2]; g = np.unique(g, return_inverse=True)[1].ravel() if len(g) else np.zeros(0, int); a, b = bold[rows], new[rows]
        for nm, k in ((z, np.ones(len(rows), bool)), (f"{z}, the newest walk's dots alone, in no rule", newest[rows])):
            if (b & k).sum() < 50:
                word_[z] = word_.get(z, "NOT TOLD"); say(f"  {name}: Q1, {nm}: too few."); continue
            u, v, bad_end, pieces = nearer(e_, g, a & k, b & k); w = word(v[1] <= by * u[1] and v[0] <= u[0] and v[2] <= u[2] and bad_end < 1, (b & k).sum() >= 5000 and pieces >= least)
            if nm == z:
                word_[z] = w
            say(f"  {name}: Q1, {nm}: off the twin's at 50 / 80 / 95 in 100, today's bold dots {p(u)} in ({int((a & k).sum()):,}), with the quiet ones turned down {p(v)} ({int((b & k).sum()):,} on {pieces} {'walls' if z == 'walls' else 'tiles'} with 50 or more); at 80 {100 * (1 - v[1] / max(u[1], 1e-9)):.0f}% nearer (asked {100 - 100 * by:.0f}), and at the bad end of 400 drawings {100 * (1 - bad_end):.0f}%." + (f" {w}" if nm == z else ""))
    both = lambda v: "FAILS" if "FAILS" in v else "NOT TOLD" if "NOT TOLD" in v else "HOLDS"  # noqa: E731
    O["Q1"] = both(list(word_.values())); O["Q2"], bits = gone_bare(T, X, sort, bold, new, at, FACE, PHANTOM, SQ, place_of); say(f"  {name}: Q2, the twin's square feet with a bold dot of their own sort within 1 ft that keep one: " + "; ".join(bits) + f" (97% of 200 or more, each): {O['Q2']}.")
    w3, t3 = [], []; less = lambda s, i, g: (int(((s == 1) & g[i]).sum()), int(((s > 0) & g[i]).sum()))  # noqa: E731
    for z, nm in ((0, "ground"), (1, "built")):
        k = (sort == z) & (D["used"] >= 1) & (D["used"] <= 3); f = []
        for m in (k & q, k & half):
            i = np.flatnonzero(m); i = i[~closed(X[i], 4 * IN)]; f.append((stand(X[i], A, 4 * IN + .001), i))
        every = np.ones(len(X), bool); empty_ = np.zeros(len(X), bool); empty_[f[0][1][f[0][0] == 2]] = True; away = but_one(empty_, place); (a, b), (c, d), (a1, b1), (c1, d1) = (less(*v, g) for g in (every, away) for v in f); a2, b2 = less(*f[0], seen >= 10)
        w3.append(word(c / max(1, d) - a / max(1, b) >= .15 and c1 / max(1, d1) - a1 / max(1, b1) >= .15, b >= 5000 and d >= 5000)); t3.append(f"{nm}: quiet {pc(a, b)} of {b:,} judged, half or more agree {pc(c, d)} of {d:,} (without the one 26 ft square with most quiet ones in empty air {pc(a1, b1)} and {pc(c1, d1)}; the quiet ones 10 pictures or more saw, in no rule, {pc(a2, b2)} of {b2:,})")
    O["Q3"] = both(w3); say(f"  {name}: Q3, within 4 in of what the twin saw stand: " + "; ".join(t3) + f" (15 points in 100 fewer, 5,000 judged, each): {O['Q3']}.")
    go = O["H0"] in ("HOLDS",) and (O["H1"] == "MANY" and O["H2"] == "HOLDS") or O["H0"] != "VOID" and all(O[v] == "HOLDS" for v in ("Q1", "Q2", "Q3"))
    say(f"  {name}: THE WORDS: " + ", ".join(f"{k} {v}" for k, v in O.items()) + f". The next run (6.103 (6) 2) {'GOES' if go else 'DOES NOT GO'}."); return O, dict(false=false, told=told, left_out=np.flatnonzero(out_).tolist(), hung=nh, judged=judged, real=a3, cells=N, state=st, quiet=q, go=go, miss=miss)


def gone_bare(T, X, sort, bold, new, at, FACE, PHANTOM, SQ, place_of):
    """Q2: the twin's own square feet of wall and of ground: which have a bold dot within a foot today, and which still have one with the quiet ones turned down. A wall is asked where the walks have it (their middle for it)"""
    words, bits = bare_words(T, X, sort, bold, new, at, FACE, PHANTOM, SQ, place_of); return ("FAILS" if "FAILS" in words else "NOT TOLD" if "NOT TOLD" in words else "HOLDS"), bits


def bare_words(T, X, sort, bold, new, at, FACE, PHANTOM, SQ, place_of):
    """gone_bare's two words by themselves, the walls' first"""
    from scipy.spatial import cKDTree
    F, C, G = T.T["f"], T.T["c"], T.T["g"]; w = np.flatnonzero(C["state"] == FACE); f = np.asarray(C["face"])[w].astype(int); c = w - T._cells[f]; ok = T.may("wall", "wall_place")[f] & (F["mark"][f] != PHANTOM); f, c = f[ok], c[ok]; shift = np.zeros(len(F["nu"])); shift[at["wall"]] = at["wall_mid"]
    P = np.concatenate([place_of(F, i, (c[f == i] // F["nv"][i] + .5) * SQ, (c[f == i] % F["nv"][i] + .5) * SQ, shift[i]) for i in np.unique(f)]) if len(f) else np.zeros((0, 3)); g = T.may("ground", "ground_height"); Q = np.c_[(G["ix"][g] + .5) * SQ, G["y"][g], (G["iz"][g] + .5) * SQ]; words, bits = [], []
    for nm, z, S in (("wall", 1, P), ("ground", 0, Q)):
        S = S[np.isfinite(S).all(1)]; n = [np.isfinite(cKDTree(X[(sort == z) & b]).query(S, distance_upper_bound=FT, workers=-1)[0]) if len(S) and ((sort == z) & b).any() else np.zeros(len(S), bool) for b in (bold, new)]; a, b = int(n[0].sum()), int((n[0] & n[1]).sum())      # (those of today's that still have one: a square won elsewhere makes up for none lost)
        words.append(word(b >= .97 * a, a >= 200)); bits.append(f"{nm} {100 * b / max(1, a):.1f}% of {a:,}")
    return words, bits


def main_hang(a):
    from tune_clean import Clean
    print("THE STRAYS AWAY FROM WALLS, A COUNT (docs/TWIN-TUNING.md 6.103; the twin judges, nothing is taken out):"); T, J = Clean(a[0]), json.load(open(a[1])); A = airs(a[2:4], print); M = np.array(J["M"], float).reshape(4, 4)
    maps = []
    for v in a[4:]:
        nm, f = v.split("=", 1); D = read(f); mend_seen(nm, T, M, D); maps.append((nm, D, held(T, M, D), None))
        if np.isnan(D["share"]).all():
            print(f"  {nm}: its dots were never asked of the other looks (made without asked-share): no word."); continue
        hang(nm, D, T, M, A)
    if len(maps) > 1:
        beside(maps, T, M, st := stands_of(a[2:4])); __import__("own_heights_judge").thin_both(maps, T, M, st)      # (6.109: the thin things lost AND won, and B5)


# ---- ONE SURFACE OF THE WALKS (--surface; docs/TWIN-TUNING.md 6.105 (3): every number here is fixed there, before any run) ----
# TODAY: the bold dots as they are drawn. HALF: those that half or more of the other looks bear out. PATCHES: one_surface.py's strong patches and the dots it leaves as they are. SEEDS: the same from where each patch began (the null): does PLACING gain, or only CHOOSING?

KINDS = (("walls", 1, 12., .75, 3000, 10, 200), ("ground", 0, 8., .80, 3000, 30, 200))      # name, sort, "far off" in, the most of TODAY at 80, the least things, pieces and squares
WHAT = dict(patches=("P", "dots"), seeds=("seed", "dots_null"))


def stands_of(paths):
    """The middles of the 4 in boxes in which either capture has a sure matched point"""
    X = []
    for p in paths:
        with np.load(p) as z:
            if "stands" in z.files:
                n = z["stands"]; X.append((np.argwhere(n > 0) + .5) * float(z["cell"]) + z["origin"].astype(float)); del n
    X = np.concatenate(X) if X else np.zeros((0, 3)); return X[np.unique(np.floor(X / (4 * IN)).astype(np.int64), axis=0, return_index=True)[1]] if len(X) else X


def thin_things(T, stands):
    """Of the boxes of stands_of those that are a thin thing: outside the lock box, 1.25 ft up or more, off what the clean twin names"""
    from scipy.spatial import cKDTree
    from tune_clean import SQ
    thin = stands[~closed(stands) & ~T.silent(stands)] if len(stands) else stands; G = T.T["g"]; g = np.c_[(G["ix"] + .5) * SQ, (G["iz"] + .5) * SQ]
    if len(thin):
        up = thin[:, 1] - G["y"][cKDTree(g).query(thin[:, [0, 2]], workers=-1)[1]]; thin = thin[up >= 1.25 * FT]
    return thin[off_things(thin, T, FT)] if len(thin) else thin


def beside(maps, T, M, stands=None, say=print, least=300):
    """TWO MAPS OR MORE OF ONE LOT, each beside the first (M1 and M2 of docs/TWIN-TUNING.md 6.108): what of the twin has a bold dot in the first map and still has one. maps: [(name, D, held's H, told's numbers or None)]; stands: stands_of (hang=yes), for the thin things alone -> {name: {word: what it says}}"""
    from scipy.spatial import cKDTree
    from tune_clean import FACE, PHANTOM, SQ, place_of
    bold = lambda D: np.isnan(D["share"]) | (np.nan_to_num(D["share"]) >= .5); L = [(nm, laid(D, M, H["at"]), sort_of(D), bold(D), H["at"], R) for nm, D, H, R in maps]; n0, X0, s0, b0, at0, R0 = L[0]; O = {}; thin = None  # noqa: E741
    if stands is not None:
        thin = thin_things(T, stands); near_ = lambda X, b, P: np.isfinite(cKDTree(X[b]).query(P, distance_upper_bound=6 * IN, workers=-1)[0]) if len(P) and b.any() else np.zeros(len(P), bool); thin = thin[near_(X0, b0, thin)]  # noqa: E731
    for nm, X, s, b, _, R in L[1:]:
        W = O[nm] = {}
        if thin is not None:
            k = near_(X, b, thin); W["M2 thin"] = word(k.sum() >= .97 * len(k), len(k) >= least); say(f"  {nm} beside {n0}: thin things of the twin (4 in boxes with a sure matched point, 1.25 ft up or more, off its walls, decks, ground and trunks) with a bold dot within 6 in there, {len(k):,}, and still here {int(k.sum()):,} (97% of {least}): M2's second half {W['M2 thin']}."); continue
        (w, g), bits = bare_words(T, np.concatenate([X0, X]), np.r_[s0, s], np.r_[b0, b & False], np.r_[b0 & False, b], at0, FACE, PHANTOM, SQ, place_of); a, c = ([r[z]["every dot"][1] for z in ("ground", "walls")] for r in (R0, R))
        if a[0] and c[0]:
            v = word(c[0][1] <= .9 * a[0][1] and c[0][0] <= a[0][0] and c[0][2] <= a[0][2], True); W["M1"] = v if g == "HOLDS" else "FAILS" if "FAILS" in (v, g) else "NOT TOLD"
        else:
            W["M1"] = "NOT TOLD"
        W["M2 at 80"] = word(c[1][1] <= a[1][1] + .3, True) if a[1] and c[1] else "NOT TOLD"
        say(f"  {nm} beside {n0}: every dot at 80 in 100, in: ground {a[0][1] - c[0][1] if a[0] and c[0] else np.nan:+.2f} nearer, walls {a[1][1] - c[1][1] if a[1] and c[1] else np.nan:+.2f} nearer; the twin's square feet with a bold dot of their own sort within 1 ft there, that keep one here: " + "; ".join(bits) + f". 6.108: M1 (ground at 80 0.90 of it or less, no farther at 50 and 95, 97% of 200 squares kept) {W['M1']}; M2's first half (walls at 80 0.3 in farther at most) {W['M2 at 80']}. The gain must be over twice the null's, which is a line of its own here.")
    return O


def surface(name, D, S, T, M, A, stands, say=print):
    """T0 to T6 of one map, for the patches and for the null -> {arm: {word: what it says}}"""
    from scipy.spatial import cKDTree
    from tune_clean import FACE, PHANTOM, SQ, place_of
    n = len(D["P"]); said = json.loads(str(S["said"])); assert said["n"] == n == len(S["dots"]) == len(S["dots_null"]) == len(S["up"]), "surface.npz is not this mapcloud.bin's"; m = len(S["P"]); sh = D["share"]; half = np.nan_to_num(sh) >= .5; bold = half | np.isnan(sh); who = np.repeat(np.arange(len(D["walks"])), [k for _, k in D["walks"]]); newest = max(range(len(D["walks"])), key=lambda j: D["walks"][j][0], default=-1)
    all_ = dict(P=np.r_[D["P"], S["P"].astype(float), S["seed"].astype(float)], used=np.r_[D["used"], S["used"], S["used"]]); sort = np.where(all_["used"] == 1, 0, np.where((all_["used"] == 2) | (all_["used"] == 3), 1, 9)); near = np.r_[np.full(n, np.nan), S["near"], S["near"]]; mine = np.r_[who == newest, np.tile((S["who"] >> max(newest, 0)) & 1 > 0, 2)]
    sets = dict(today=np.r_[bold, np.zeros(2 * m, bool)], half=np.r_[half, np.zeros(2 * m, bool)], patches=np.r_[bold & (S["dots"] == 0), np.ones(m, bool), np.zeros(m, bool)], seeds=np.r_[bold & (S["dots_null"] == 0), np.zeros(m, bool), np.ones(m, bool)]); H = {}
    for a, k in sets.items():        # (each set by its own middles: T3 asks how far off those stand)
        i = np.flatnonzero(k); h = held(T, M, dict(P=all_["P"][i], used=all_["used"][i])); H[a] = dict(ground=(i[h["ground"][0]], h["ground"][1], h["at"]["tile_sq"], h["at"]["tile_key"][h["at"]["tile"]] if len(h["ground"][0]) else h["at"]["tile"]), walls=(i[h["walls"][0]], h["walls"][1], h["at"]["wall_sq"], h["at"]["wall"]), at=h["at"])
    i = np.flatnonzero(bold & (D["used"] == 1)); h = held(T, M, dict(P=D["P"][i] + np.c_[np.zeros((len(i), 2)), S["up"][i] / 1000.], used=D["used"][i])); H["level"] = dict(ground=(i[h["ground"][0]], h["ground"][1], h["at"]["tile_sq"], h["at"]["tile_key"][h["at"]["tile"]] if len(h["ground"][0]) else h["at"]["tile"]))      # (today's bold ground with its heights made as the patches' are, nothing fused and nothing chosen)
    at = H["today"]["at"]; X = laid(all_, M, at); O = {a: {} for a in WHAT}; p3 = lambda v: " / ".join(f"{x:.1f}" for x in v)  # noqa: E731
    say(f"  {name}: {n:,} dots, {int(bold.sum()):,} bold; {m:,} strong patches (ground {int((S['used'] == 1).sum()):,}, built {int((S['used'] > 1).sum()):,}); bold dots of ground and built merged {int((S['dots'] == 1).sum()):,}, turned down {int((S['dots'] == 2).sum()):,}; for the null {int((S['dots_null'] == 1).sum()):,} and {int((S['dots_null'] == 2).sum()):,}." + (f" Walks out of their place, by number: {', '.join(str(i + 1) for i, v in enumerate(said['aside']) if v)}." if any(said["aside"]) else ""))
    spoke = {}
    for a in WHAT:                   # where it SPEAKS: a square foot of the twin's own with four strong patches or more
        for z, *_ in KINDS:
            r, _, sq, _ = H[a][z]; u, c = np.unique(sq[r >= n], return_counts=True); spoke[a, z] = u[c >= 4]

    def against(z, a, b, k):         # b's things against a's on the squares k (None: all of them) -> nearer()'s answer, how many of each lie far off, how many things of b
        far = next(q[2] for q in KINDS if q[0] == z); two = [H[v][z] for v in (a, b)]; on = [np.ones(len(v[0]), bool) if k is None else np.isin(v[2], k) for v in two]; e, g = np.concatenate([v[1] for v in two]), np.unique(np.concatenate([v[3] for v in two]), return_inverse=True)[1].ravel(); x, y = (np.r_[on[0], np.zeros(len(on[1]), bool)], np.r_[np.zeros(len(on[0]), bool), on[1]])
        return (*nearer(e, g, x, y), int((e[x] > far).sum()), int((e[y] > far).sum()), int(x.sum()), int(y.sum())) if x.sum() >= 50 and y.sum() >= 50 else None
    for a, (_, by) in WHAT.items():
        for z, so, far, most, least, pieces, squares in KINDS:
            has = np.unique(H["today"][z][2]); s = np.intersect1d(spoke[a, z], has); O[a]["T0 " + z] = word(len(s) >= .4 * len(has), len(has) >= squares); say(f"  {name}, {a.upper()}: T0, {z}: it speaks on {len(s):,} of the twin's {len(has):,} square feet that have a bold dot today, {100 * len(s) / max(1, len(has)):.0f}% (40% of {squares}): {O[a]['T0 ' + z]}.")
            t, h = against(z, "today", a, spoke[a, z]), against(z, "half", a, spoke[a, z]); nm = "T1 " if so else "T2 "
            if t is None or h is None:
                O[a][nm + z] = "NOT TOLD"; say(f"  {name}, {a.upper()}: {nm}{z}: too few.")
            else:
                (u, v, end, got, fu, fv, nu, nv), (q, _, end2, *_) = t, h; O[a][nm + z] = word(v[1] <= most * u[1] and v[1] <= .9 * q[1] and v[0] <= min(u[0], q[0]) and 2 * fv <= fu and end < 1 and end2 < 1, nv >= least and got >= pieces)
                say(f"  {name}, {a.upper()}: {nm}{z}, WHERE IT SPEAKS, off the twin's at 50 / 80 / 95 in 100, in: today's bold {p3(u)} ({nu:,}), half or more {p3(q)}, {a} {p3(v)} ({nv:,}, {got} {'walls' if so else 'tiles'} with 50 or more); at 80 {v[1] / max(u[1], 1e-9):.2f} of today's (asked {most:.2f}) and {v[1] / max(q[1], 1e-9):.2f} of half's (0.90), at the bad end of 400 drawings {end:.2f} and {end2:.2f} (under 1); over {far:.0f} in off {fu:,} to {fv:,} (half at most): {O[a][nm + z]}.")
            t, h = (against(z, "today", "level", spoke[a, z]), against(z, "level", a, spoke[a, z])) if not so else (None, None)
            if t and h:
                O[a]["heights"] = (t[1][1] / max(t[0][1], 1e-9), h[1][1] / max(h[0][1], 1e-9)); say(f"  {name}, {a.upper()}, in no rule: ground, WHAT THE HEIGHTS ALONE GAIN where it speaks: today's bold dots with their heights made as the patches' are, nothing fused or chosen, {p3(t[1])}; at 80 {O[a]['heights'][0]:.2f} of today's, and {a} {O[a]['heights'][1]:.2f} of that.")
            t = against(z, "today", a, None)
            if t:
                say(f"  {name}, {a.upper()}, in no rule: {z}, over ALL squares: today's bold {p3(t[0])} ({t[6]:,}), {a} {p3(t[1])} ({t[7]:,}); over {far:.0f} in off {t[4]:,} to {t[5]:,}.")
        # T3: the middles that were taken out
        A0, A1 = at, H[a]["at"]; mids = {}
        for z in ("walls", "ground"):
            q = []
            for w in (A0, A1):
                key, mid, num = (w["tile_key"], w["tile_mid"], w["tile_n"]) if z == "ground" else (lambda u, i, c: (u, w["wall_mid"][i], c))(*np.unique(w["wall"], return_index=True, return_counts=True)); q.append({int(k_): abs(float(m_)) / IN for k_, m_, c_ in zip(key, mid, num) if c_ >= 50})
            k = sorted(q[0].keys() & q[1].keys()); mids[z] = (len(k), *[np.percentile([v[i] for i in k], (50, 80)) if k else np.zeros(2) for v in q])
        zero = abs(A1["zero"] - A0["zero"]) / IN
        for z, more, few in (("walls", .5, 10), ("ground", .2, 30)):
            c, u, v = mids[z]; O[a]["T3 " + z] = word((v <= u + more).all() and zero <= .3, c >= few)
        say(f"  {name}, {a.upper()}: T3, the middles taken out, how far off the twin at 50 / 80, today and {a}, in: " + "; ".join(f"{'walls' if z == 'walls' else '12 ft tiles of ground'} {p3(mids[z][1])} and {p3(mids[z][2])} ({mids[z][0]})" for z in mids) + f"; the file's zero moves {zero:.2f} in (0.5 in farther at most on 10 walls, 0.2 on 30 tiles, the zero 0.3): walls {O[a]['T3 walls']}, ground {O[a]['T3 ground']}.")
        # T5: cover; T6: thin things
        words, bits = bare_words(T, X, sort, sets["today"], sets[a], at, FACE, PHANTOM, SQ, place_of); O[a]["T5 walls"], O[a]["T5 ground"] = words; say(f"  {name}, {a.upper()}: T5, the twin's square feet with a bold thing of their own sort within 1 ft, and how many of those still have one: " + "; ".join(bits) + f" (97% of 200, each): walls {words[0]}, ground {words[1]}.")
        if a == "patches":
            thin = thin_things(T, stands); was = np.isfinite(cKDTree(X[sets["today"]]).query(thin, distance_upper_bound=6 * IN, workers=-1)[0]) if len(thin) else np.zeros(0, bool)
        now = np.isfinite(cKDTree(X[sets[a]]).query(thin[was], distance_upper_bound=6 * IN, workers=-1)[0]) if was.any() else np.zeros(0, bool); O[a]["T6"] = word(now.sum() >= .97 * len(now), len(now) >= 300); say(f"  {name}, {a.upper()}: T6, thin things: 4 in boxes with a sure matched point of the twin, 1.25 ft up or more, over 1 ft from clean walls, decks and ground and 3 ft from clean trunks: {len(thin):,}, a bold dot within 6 in of {len(now):,} today, {100 * now.mean() if len(now) else 0:.1f}% of those still (97% of 300): {O[a]['T6']}.")
    for z, so, far, _, least, pieces, _ in KINDS:
        t = against(z, "seeds", "patches", np.intersect1d(spoke["patches", z], spoke["seeds", z])); O["patches"]["T4 " + z] = "NOT TOLD" if t is None else word(t[1][1] <= .9 * t[0][1] and t[2] < 1, t[7] >= least and t[3] >= pieces)
        say(f"  {name}: T4, {z}, PLACING, where both speak: " + ("too few" if t is None else f"the null {p3(t[0])}, the patches {p3(t[1])} ({t[7]:,}, {t[3]} {'walls' if so else 'tiles'}); at 80 {t[1][1] / max(t[0][1], 1e-9):.2f} of the null's (0.90), at the bad end {t[2]:.2f} (under 1)") + f": {O['patches']['T4 ' + z]}.")
        r, e, sq, _ = H["patches"][z]; k = np.isin(sq, spoke["patches", z]); p = lambda q: p3(np.percentile(e[q], (50, 80, 95))) + f" ({int(q.sum()):,})" if q.sum() >= 50 else "too few"  # noqa: E731
        r0, e0, s0, _ = H["today"][z]; q0 = np.isin(s0, spoke["patches", z]) & mine[r0]; say(f"  {name}, in no rule: {z}, where it speaks: patches with a nearest look under 13 ft {p(k & (near[r] < 13 * FT))}, over {p(k & (near[r] >= 13 * FT))}; dots left as they are {p(k & (r < n))}; the NEWEST walk alone: its bold dots today {p3(np.percentile(e0[q0], (50, 80, 95))) if q0.sum() >= 50 else 'too few'} ({int(q0.sum()):,}), the patches it had a voice in and its dots left {p(k & mine[r])}.")
    air = []
    for a in ("today", "patches", "seeds"):
        i = np.flatnonzero(sets[a] & (sort < 9)); i = i[~closed(X[i], 4 * IN)]; s = stand(X[i], A, 4 * IN + .001); air.append(f"{a} {int((s == 2).sum()):,} of {int((s > 0).sum()):,} it can judge")
    say(f"  {name}, in no rule: bold ground and built with nothing but air the twin saw empty within 4 in (it is nearly silent there): " + "; ".join(air) + "."); lo = said.get("left_out", {}); O["patches"]["T8 walls"], O["patches"]["T8 ground"] = lo.get("built", "NOT TOLD"), lo.get("ground", "NOT TOLD")
    O["heights"] = {a: O[a].pop("heights", None) for a in WHAT}; both = lambda a, t: [O[a][v] for v in O[a] if v[:2] in t]  # noqa: E731
    for a in WHAT:
        say(f"  {name}, {a.upper()}: THE WORDS: " + ", ".join(f"{k} {v}" for k, v in sorted(O[a].items())) + "." + ("" if a == "patches" else " (T4 and T8 ask the patches alone.)"))
    held_ = lambda a, t: all(v == "HOLDS" for v in both(a, t)); base = ("T0", "T1", "T2", "T3", "T5", "T6"); alone = [z for z, *_ in KINDS if all(O["patches"][k] == "HOLDS" for k in O["patches"] if k == "T6" or k.endswith(z))]      # (every rule by kind, T0 too: a kind seldom spoken for is not drawn, and does not stop the other)
    O["next"] = "PATCHES" if held_("patches", base + ("T4", "T8")) else "NULL" if (not held_("patches", ("T4",)) or not held_("patches", ("T8",))) and held_("seeds", base) else f"{alone[0].upper()} ALONE" if len(alone) == 1 else "NOTHING"
    say(f"  {name}: WHAT FOLLOWS ON THIS LOT (6.105 (5)): " + {"PATCHES": "every rule holds: the page is built with the patches", "NULL": "choosing gains and placing does not: the page is built with the seeds, and the next work is the depth", "NOTHING": "no page is built"}.get(O["next"], f"every rule holds for {O['next'].split()[0].lower()} alone: only that kind may go on") + "."); return O


def main_surface(a):
    from tune_clean import Clean
    print("ONE SURFACE OF THE WALKS AGAINST THE CLEAN TWIN (docs/TWIN-TUNING.md 6.105; the twin judges, no lidar is read):"); T, J = Clean(a[0]), json.load(open(a[1])); M = np.array(J["M"], float).reshape(4, 4); D = read(a[4]); S = dict(np.load(a[5]))
    if np.isnan(D["share"]).all():
        raise SystemExit("its dots were never asked of the other looks: no word")
    nm, A = os.path.basename(os.path.dirname(os.path.abspath(a[4]))).removeprefix("maps-"), airs(a[2:4], print); B = stands_of(a[2:4]); mend_seen(nm, T, M, D); surface(nm, D, S, T, M, A, B); walls_why(lambda: [(nm, D, held(T, M, D), None)], T, M, A, S)      # (6.114, with the air, and with each dot's own look where the map keeps it)
    import own_line as OL
    print("HOW A DOT STANDS ON ITS OWN LINE OF SIGHT (docs/TWIN-TUNING.md 6.115; the twin judges, nothing is made, no lidar is read):"); OL.judged(lambda: OL.judge(nm, D, S, T, M, A, B))


def line_of(e_):
    """Where a fault arose, a number alone: its own words may quote a value, and the log is public"""
    t = e_.__traceback__
    while t is not None and t.tb_next is not None:
        t = t.tb_next
    return t.tb_lineno if t is not None else 0


def walls_why(maps, T, M, A=None, S=None):
    """6.114: why the wall dots stand off the twin's walls. All that is printed before it is out first, and stands whatever happens to it"""
    sys.stdout.flush()
    try:
        W = __import__("wall_dots_why"); W.why(maps(), T, M, A, None if S is None else W.looks_of(S))
    except Exception as e_:  # noqa: BLE001
        print(f"  6.114: not done ({type(e_).__name__}, line {line_of(e_)}). NOT TOLD")


# ---- THE HAZE COUNT (docs/TWIN-TUNING.md 6.118 (2): every number here is fixed there, and none is a word) ----
# The file keeps one dot a 3 in cube, so better depth falls into fewer cubes and the haze then carries the 80. What is counted instead: how many wall dots stand 6 to 36 in off the clean wall; beside it always the dots
# 36 to 60 in off, so that nothing is won by throwing a dot out of reach, and the wall's cover. Judges, never an input; no lidar is read.

HAZE = (6., 36., 60.)        # in off the wall: nearer is the wall, then the haze, then what is told beside it
BARS, BARS_FAR = (.8, .9), (1.05,)      # 6.118 (6) and (7): of the haze, and of what stands 36 to 60 in off. No word is given here: they only say when the two ways of taking the middle out part over one
ASK = HAZE[2] + NEAR / IN    # in, 96: how far off a wall its dots are fetched. A middle is taken of dots within 36 in, so it is under 36 itself, and no dot that ends within 60 in of it can lie past 96

_middles = middles           # (the word is also what haze_count is given)


def haze_count(off, wall, middles=None):
    """THE HAZE COUNT over plain arrays. Any caller that wants the map's own number thins its cells to one a 3 in cube first: this does not.

    off      inches off the clean wall, signed, a wall's relief taken off: a number a dot. nan or inf: a dot with no wall, left out
    wall     the wall's number, a whole number a dot
    middles  None: each wall's own middle, the median of its dots within 36 in, as held() takes it. Or {wall: inches}, as `middles` comes back from here: the same walls held where another drawing had them; a wall not in it has its own

    GIVE IT DOTS TO 96 IN OFF (ASK), not to 36 or 60. Who belongs to a wall is settled by the distance as it is, before any middle is known; the middle is taken of those within 36 in; only then is it taken out, and the
    bands are asked of what is left. So a wall laid 5 in off keeps its haze on both sides, and taking the middle out moves dots from band to band but never out of reach.
    A MIDDLE CAN RUN OFF, WHERE MUCH OF THE HAZE LIES TO ONE SIDE: more than half of a wall's dots can then be haze, its median stands in it, 6 to 16 in from the wall on made-up ones, and the wall itself is counted.
    Made up: with haze to both sides a larger error never counted less. To one side, 0 in of error counted more than 2 in from 15 in 100 looks of haze on (up to 1.6 times); from half the looks on, 2 in could count some 5%
    more than 4 in as well. So where ONE drawing is changed (a what-if), count it with the middles of the drawing as it is too, and say which was used: held so, a larger error counted less in one setting alone (7 in 10
    looks haze to one side, 8 looks a column), by 0.3%.

    -> dict(walls: their numbers, each once; middles: {wall: inches}; on, haze, far: how many dots a wall 6 in off at most, over 6 to 36, over 36 to 60; rest: the rows of `off` that had a wall, and left: what is left of them, signed)"""
    off, wall = np.asarray(off, float).ravel(), np.asarray(wall).ravel(); rest = np.flatnonzero(np.isfinite(off)); w, i = np.unique(wall[rest], return_inverse=True); i, d = i.ravel(), off[rest]; m = np.zeros(len(w)); k = np.abs(d) < NEAR / IN      # (a wall with no dot within 36 in has no middle: nothing is taken out)
    if k.any():
        m[i[k]] = _middles(i[k], d[k])[0]
    if middles is not None:
        m = np.array([middles.get(a, b) for a, b in zip(w.tolist(), m.tolist())], float).reshape(len(w))
    left = d - m[i]; e = np.abs(left); n = [np.bincount(i[q], minlength=len(w)) for q in (e <= HAZE[0], (e > HAZE[0]) & (e <= HAZE[1]), (e > HAZE[1]) & (e <= HAZE[2]))]
    return dict(walls=w, middles=dict(zip(w.tolist(), m.tolist())), on=n[0], haze=n[1], far=n[2], rest=rest, left=left)


def haze_ratio(a, b, what="haze", times=400, seed=1):
    """How many of b's dots for one of a's (two answers of haze_count; what: haze, far or on), and how that falls when the walls of the two are drawn anew `times` times as nearer() draws them, the same walls for both
    -> dict(ratio, low, high: 5 and 95 in 100 of the draws; under: the share of the draws under 1; walls: how many have such a dot in either, and only those are drawn; of: a's dots). nan where a has none"""
    w = np.union1d(a["walls"], b["walls"]); n = len(w); u, v = np.zeros(n), np.zeros(n); u[np.searchsorted(w, a["walls"])] = a[what]; v[np.searchsorted(w, b["walls"])] = b[what]; k = u + v > 0; u, v, n = u[k], v[k], int(k.sum()); out = dict(ratio=np.nan, low=np.nan, high=np.nan, under=np.nan, walls=n, of=int(u.sum()))
    if u.sum():
        pick = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), times); x, y = pick @ u, pick @ v; q = y[x > 0] / x[x > 0]; out |= dict(ratio=float(v.sum() / u.sum()), low=float(np.percentile(q, 5)), high=float(np.percentile(q, 95)), under=float((q < 1).mean()))
    return out


def haze_of(T, M, D, H):
    """One map's wall dots asked of 96 in off and counted -> haze_count's answer; with cells: the square foot of the twin each of its dots stands before; cover: those of them with a dot 6 in off at most, each once; same: whether the dots within 36 in are the very ones held() had"""
    import wall_dots_why as W
    from tune_clean import SQ
    B = np.linalg.inv(M); r = np.flatnonzero((D["used"] == 2) | (D["used"] == 3)); R = W.near_walls(T, D["P"][r] @ B[:3, :3].T + B[:3, 3] - H["at"]["zero"] * H["at"]["up"], ASK * IN); O = haze_count(R["d"], R["who"]); k = O["rest"]; f = R["who"][k]
    c = T._cells[f] + np.floor(R["u"][k] / SQ).astype(int) * T.T["f"]["nv"][f] + np.floor(R["v"][k] / SQ).astype(int); old = np.abs(R["d"][k]) < NEAR / IN; e = H["walls"][1]
    return O | dict(raw=R["d"][k], who=f, cells=c, cover=np.unique(c[np.abs(O["left"]) <= HAZE[0]]), same=int(old.sum()) == len(e) and (not len(e) or float(np.abs(np.sort(np.abs(O["left"][old])) - np.sort(e)).max()) < .05))


def haze(maps, T, M, say=print, top=30):
    """Each map's haze count beside the first map named, by wall, and the walls' cover. maps: [(name, read()'s dots, held()'s, ..)] -> {name: haze_of's answer, with ratio, far_ratio (haze_ratio's), kept (the side count: nothing taken out) and kept_own}"""
    import wall_dots_why as W
    from tune_clean import FACE
    C = T.T["c"]; ws = W.walls_of(T); seen = np.concatenate([np.arange(T._cells[f], T._cells[f + 1]) for f in ws] or [np.zeros(0, int)]); seen = seen[C["state"][seen] == FACE]; face = np.asarray(C["face"])[seen].astype(int); feet = np.bincount(face, minlength=len(T.T["f"]["nu"])); O = {}; n0 = maps[0][0] if maps else ""
    say(f"THE HAZE COUNT (docs/TWIN-TUNING.md 6.118 (2); the twin judges, no map reads it): wall dots over 6 to 36 in off the clean wall, each wall's own middle taken out; beside it those over 36 to 60 in off, and the cover. Dots fetched to {ASK:.0f} in off, so that no middle can carry one in or out of reach. A share is of {n0}'s; 400 draws of the walls.")
    t = lambda r: "not told" if not r["of"] else f"{r['ratio']:.3f} (90% of the draws {r['low']:.3f} to {r['high']:.3f}; under 1 in {100 * r['under']:.1f}%)" + ("" if r["of"] >= 50 and r["walls"] >= 10 else ", TOO FEW to lean on (50 dots, 10 walls)")  # noqa: E731
    for i, (nm, D, H, *_) in enumerate(maps):
        o = O[f"{nm} ({i + 1})" if nm in O else nm] = haze_of(T, M, D, H); a = O[n0]; o["ratio"], o["far_ratio"] = haze_ratio(a, o), haze_ratio(a, o, "far"); sums = {q: int(o[q].sum()) for q in ("on", "haze", "far")}
        v = f"  {nm}: THE HAZE COUNT {sums['haze']:,} dots over 6 to 36 in off, on {int((o['haze'] > 0).sum())} walls; over 36 to 60 in off {sums['far']:,}; 6 in off at most {sums['on']:,}" + ("" if o["same"] else ". VOID: the dots within 36 in are NOT the ones the lines above had")
        if i:
            b = dict(zip(a["walls"].tolist(), a["haze"].tolist())); own = [n / b[w] for w, n in zip(o["walls"].tolist(), o["haze"].tolist()) if b.get(w, 0) >= 50]; x = haze_count(o["raw"], o["who"], a["middles"]); moved = [abs(m - a["middles"][w]) for w, m in o["middles"].items() if w in a["middles"]]; y = haze_ratio(a, x)["ratio"], haze_ratio(a, x, "far")["ratio"]; split = any((p > c) != (q > c) for p, q, cs in ((o["ratio"]["ratio"], y[0], BARS), (o["far_ratio"]["ratio"], y[1], BARS_FAR)) if p == p and q == q for c in cs)
            v += f". OF {n0}'s: the haze {t(o['ratio'])}; the 36 to 60 {t(o['far_ratio'])}. In no rule: each wall counted once, the middle of {len(own)} walls' own shares {np.median(own) if own else np.nan:.2f}; with {n0}'s middles taken out of both {y[0]:.3f} and {y[1]:.3f} (walls whose middle stands over 3 in from there: {sum(m > 3 for m in moved)} of {len(moved)})" + (". THE TWO WAYS FALL ON EITHER SIDE OF A BAR (.80, .90 or 1.05): a word by it would hang on where the walls are taken to stand, not on the haze alone" if split else "")
        say(v.replace("nan", "not told") + ".")
    each = np.zeros((len(O), len(feet), 3), int); had = {nm: (np.isin(seen, o["cells"][np.abs(o["raw"]) <= HAZE[0]]), np.isin(seen, o["cover"])) for nm, o in O.items()}; first = had.get(n0)
    for j, o in enumerate(O.values()):
        each[j, o["walls"].astype(int), 0], each[j, o["walls"].astype(int), 1] = o["haze"], o["far"]; each[j, :, 2] = np.bincount(np.asarray(C["face"])[o["cover"]].astype(int), minlength=len(feet))
    order = np.flatnonzero(each[:, :, :2].sum((0, 2)) + each[:, :, 2].sum(0) > 0); order = order[np.argsort(-each[0, order, 0], kind="stable")] if len(O) else order; pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "none"  # noqa: E731
    for j, (nm, o) in enumerate(O.items()):
        e = each[j]; rest = order[top:]
        say(f"  {nm}, BY WALL, the one with most haze in {n0} first: haze / 36 to 60, and its square feet with a dot 6 in off at most: " + "; ".join(f"{e[f, 0]}/{e[f, 1]} {pc(e[f, 2], feet[f])}" for f in order[:top]) + (f"; the other {len(rest)} together {e[rest, 0].sum()}/{e[rest, 1].sum()} {pc(e[rest, 2].sum(), feet[rest].sum())}" if len(rest) else "") + ".")
    for j, (nm, o) in enumerate(O.items()):
        raw, h = had[nm]; q = np.flatnonzero(feet > 0); sh = 100 * each[j, q, 2] / feet[q]; v = f"  {nm}, COVER: of the twin's {len(seen):,} seen square feet on {len(q)} walls {pc(h.sum(), len(h))} have a wall dot before or behind them 6 in off at most, the wall's own middle taken out ({pc(raw.sum(), len(raw))} with nothing taken out)"
        v += f"; a wall, 25 / 50 / 75 of 100 walls: " + " / ".join(f"{x:.0f}%" for x in np.percentile(sh, (25, 50, 75))) if len(q) else ""
        if j and first is not None:      # (THE SIDE COUNT OF (7) IS THE ONE WITH NOTHING TAKEN OUT: its words name no middle, and with the middle out a wall drawn whole in the wrong place would keep all its squares)
            for key, was, now, words in (("kept", first[0], raw, f". KEPT, 6.118 (7)'s side count, the dots as they stand, nothing taken out: of {n0}'s"), ("kept_own", first[1], h, ". In no rule, each map's own middles taken out: of")):
                g, l_ = (np.bincount(face[k], minlength=len(feet)) for k in (was, was & now)); big = g >= 20; o[key] = float((was & now).sum() / max(1, was.sum()))
                v += f"{words} {int(was.sum()):,} {100 * o[key]:.2f}% keep one; walls with 20 or more that keep under 97%: {int((l_[big] < .97 * g[big]).sum())} of {int(big.sum())}; won {int((now & ~was).sum()):,}"
        say(v + ".")
    return O


def haze_told(maps, T, M):
    """6.118 (2), after all that is printed today, which stands whatever happens to it"""
    sys.stdout.flush()
    try:
        haze(maps, T, M)
    except Exception as e_:  # noqa: BLE001
        print(f"  6.118, the haze count: not done ({type(e_).__name__}, line {line_of(e_)}). NOT TOLD")


def main():
    from tune_clean import Clean
    T, J = Clean(sys.argv[1]), json.load(open(sys.argv[2])); M = np.array(J["M"], float).reshape(4, 4); print("THE 3D VIEW'S DOTS AGAINST THE CLEAN TWIN (one middle taken out a 12 ft tile of ground and a wall):")
    maps = []
    for a in sys.argv[3:]:
        nm, f = a.split("=", 1); D = read(f); mend_seen(nm, T, M, D); H = held(T, M, D); maps.append((nm, D, H, told(nm, D, H)))
    if len(maps) > 1:
        beside(maps, T, M)
    __import__("own_heights_judge").by_the_twin(maps, T, M)      # (6.109: the ground a square foot at a time, what is lost AND won, and the words of B where the eight draws stand beside it)
    walls_why(lambda: maps, T, M)
    for nm, D, *_ in maps:
        if D["line"] is not None:      # (6.115: a map made with own-line)
            import own_line as OL
            OL.judged(lambda: OL.by_the_file(nm, D, T, M))  # noqa: B023
    haze_told(maps, T, M)      # (6.118 (2): last, after every line there was)


def selftest():
    """A wall and a floor drawn 1 in and 6 in thick, the thick half said to be ill borne out; heights from another zero, the wall laid 5 in off"""
    import tempfile
    import tune_clean as TC
    r = np.random.default_rng(1); n = 4000; SQ = TC.SQ
    with tempfile.TemporaryDirectory() as d:
        J = dict(ix=np.repeat(np.arange(-20, 20), 40), iz=np.tile(np.arange(-20, 20), 40)); k = len(J["ix"]); z = np.zeros(k)
        F = dict(centre=np.array([[0., 10 * SQ, 3.]]), along=np.array([[1., 0, 0]]), up=np.array([[0, 1., 0]]), normal=np.array([[0, 0, -1.]]), half_l=np.array([10 * SQ]), half_h=np.array([5 * SQ]), nu=np.array([20]), nv=np.array([10]), mark=np.zeros(1, "u1"), judges=np.array([TC.BIT["wall_place"]], np.uint32), fold=np.zeros(1, "u1"))
        C = dict(face=np.zeros(200, int), state=np.full(200, TC.FACE, "u1"), lo=np.zeros(200), hi=np.zeros(200))
        TC.write_clean(f"{d}/clean.npz", dict(g=dict(J, y=z, gx=z, gz=z, lo=z, hi=z, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=np.zeros(k, "u1")), f=F, c=C), dict(v=1)); T = TC.Clean(f"{d}/clean.npz")
        bad = np.arange(n) % 2 == 1; s = np.where(bad, 6, 1) * IN; e = r.normal(0, 1, n) * s; G = np.c_[r.uniform(-5, 5, n), e, r.uniform(-5, 2, n)]; W = np.c_[r.uniform(-2.9, 2.9, n), r.uniform(1.7, 4.3, n), 3 + e + 5 * IN]; a = .5; M = np.eye(4); M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]; M[:3, 3] = 4, 7, 50
        P = np.r_[G, W] @ M[:3, :3].T + M[:3, 3] + [0, 0, .7]; D = dict(P=P, used=np.repeat([1, 2], n), share=np.tile(np.where(bad, .1, .9), 2), kind=np.zeros(2 * n)); H = held(T, M, D); R = told("made up", D, H)
        for z in ("ground", "walls"):
            assert R[z]["every dot"][0] > .95 * n and .5 < R[z]["half or more agree"][1][0] < .9 and 3 < R[z]["under a quarter"][1][0] < 5, (z, R[z])
        assert abs(H["walls"][2][0] - 5) < .5, H["walls"][2]
        # two maps, each beside the first: one with its ground twice as near and its walls as they were; one that lost a fifth of the lawn; one no better
        def other(near, keep=np.ones(2 * n, bool)):
            m = np.r_[np.c_[G[:, 0], e * near, G[:, 2]], W] @ M[:3, :3].T + M[:3, 3] + [0, 0, .7]; E = dict(P=m[keep], used=D["used"][keep], share=D["share"][keep], kind=D["kind"][keep]); h = held(T, M, E); return E, h, told("another", E, h, lambda *_: None)
        log = []; O = beside([("first", D, H, R), ("nearer", *other(.5)), ("bare", *other(.5, np.r_[G[:, 0] < 2, np.ones(n, bool)])), ("same", *other(1.))], T, M, say=log.append); assert [O[q]["M1"] for q in ("nearer", "bare", "same")] == ["HOLDS", "FAILS", "FAILS"] and {v["M2 at 80"] for v in O.values()} == {"HOLDS"} and max(map(len, log)) < 890, (O, log); print(log[0])
    selftest_lean(); selftest_haze(lambda *_: None); selftest_hang(); selftest_surface(); __import__("own_heights_judge").selftest(lambda *_: None); __import__("wall_dots_why").selftest(lambda *_: None); __import__("own_line_yard").selftest(lambda *_: None); print("tune_dots selftest: ok")


def selftest_lean(say=print):
    """A twin that leans 0.12 degrees and a file whose heights count from a point 201 m over the tie's zero (6.126): every dot must come back to where it was planted, aside and in height, by held(), laid(), haze_of() and wall_dots_why.py's one(), on ground that falls one foot in ten along the lean. The old way
    must miss by the height times the lean, and only on the wall that faces it. Any one of the four places put back as it was fails this"""
    import tempfile
    import warnings
    import tune_clean as TC
    import wall_dots_why as WD
    r = np.random.default_rng(6); SQ, n, lean, up = TC.SQ, 20000, np.radians(.12), 201.; a, s, c = .5, np.sin(lean), np.cos(lean); M = np.eye(4); M[:3, :3] = np.array([[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]) @ [[c, -s, 0], [s, c, 0], [0, 0, 1]]; M[:3, 3] = 4, 7, 190
    with tempfile.TemporaryDirectory() as d:
        g = np.arange(-50, 50); J = dict(ix=np.repeat(g, 100), iz=np.tile(g, 100)); k = len(J["ix"]); z = np.zeros(k); y = .1 * (J["ix"] + .5) * SQ; nn = np.array([[0., 0, -1], [-1., 0, 0]]); at = np.array([[0., 8 * SQ, 20 * SQ], [20 * SQ, 9 * SQ, 0]])      # (a wall the lean runs along, and one it runs into)
        F = dict(centre=at, along=np.stack([TC.frame_of(v)[1] for v in nn]), up=np.tile([0., 1, 0], (2, 1)), normal=nn, half_l=np.full(2, 10 * SQ), half_h=np.full(2, 5 * SQ), nu=np.full(2, 20), nv=np.full(2, 10), mark=np.zeros(2, "u1"), judges=np.full(2, TC.BIT["wall_place"], np.uint32), fold=np.zeros(2, "u1")); C = dict(face=np.repeat([0, 1], 200), state=np.full(400, TC.FACE, "u1"), lo=np.zeros(400), hi=np.zeros(400))
        TC.write_clean(f"{d}/clean.npz", dict(g=dict(J, y=y, gx=z + .1, gz=z, lo=y, hi=y, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=np.zeros(k, "u1")), f=F, c=C), dict(v=1)); T = T_ = TC.Clean(f"{d}/clean.npz")
        q = r.uniform(-14, 14, (n, 2)); w = np.repeat([0, 1], n // 2); X = np.r_[np.c_[q[:, 0], .1 * q[:, 0] + r.normal(0, .3, n) * IN, q[:, 1]], at[w] + F["along"][w] * r.uniform(-2.8, 2.8, (n, 1)) + [0, 1, 0] * r.uniform(-1.4, 1.4, (n, 1)) + nn[w] * r.normal(0, .3, (n, 1)) * IN]
        D = dict(P=X @ M[:3, :3].T + M[:3, 3] - [0, 0, up], used=np.repeat([1, 2], n), share=np.full(2 * n, .9), kind=np.repeat([1, 8], n), over=np.full(2 * n, 10), seen=np.full(2 * n, 12), walks=[("1", 2 * n)], line=None); got = {}
        for old in (False, True):
            H = held(T, M, D, old); at_ = H["at"]; e = (laid(D, M, at_) - X) / IN; O = haze_of(T, M, D, H); m = {int(f): float(at_["wall_mid"][at_["wall"] == f][0] / IN) for f in (0, 1)}; log = []
            with warnings.catch_warnings(), np.errstate(all="ignore"):      # (one walk, two walls: most of its lines have nothing to tell)
                warnings.simplefilter("ignore"); WD.one("lean", D, H, T, M, None, None, log.append)
            off = re.search(r"the dots' middle off the twin ([-+][\d.]+) in", "".join(log)); assert O["same"] and off, log
            got[old] = (abs(m[0]), abs(m[1]), float(np.hypot(e[:, 0], e[:, 2]).max()), float(abs(np.median(e[:, 1]))), abs(O["middles"][0]), abs(O["middles"][1]), abs(float(off[1])))
    wide = up * np.tan(lean) / IN; assert max(got[False]) < .1, ("the heights are NOT taken off where they belong", got[False]); v = got[True]; assert max(v[0], v[4]) < .1 and max(abs(x - wide) for x in (v[1], v[2], v[5])) < .3 and v[3] > 1 and v[6] > 2, ("the old way is not the old way", wide, v)
    log = []; near, far, must = mend_seen("lean", T_, M, D, log.append); assert near < .05 and abs(far - wide) < .3 and abs(must - wide) < .05 and "THE MEND IS SEEN." in log[0] and len(log[0]) < 890, log; flat = np.array(M); flat[:3, :3] = flat[:3, :3] @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
    assert mend_seen("no lean", T_, flat, dict(D, P=X @ flat[:3, :3].T + flat[:3, 3] - [0, 0, up]), log.append)[1] < .01 and "hardly a lean" in log[1], log
    true = globals()["upright"]; globals()["upright"] = lambda B, old=None: np.array([0., 1., 0.])      # (the whole fault put back: it must be told on the file itself, and stop)
    try:
        mend_seen("put back", T_, M, D, log.append); raise AssertionError("the fault put back is not seen on the file")
    except SystemExit:
        assert "NOT SEEN" in log[2], log
    finally:
        globals()["upright"] = true
    if OLD_HEIGHTS:
        assert held(T, M, D)["at"]["up"][0] == 0, "DOTS_HEIGHTS=old is not heard"
    else:
        assert held(T, M, D)["at"]["up"][0] > 0, "the old way is on by itself"
    say(f"  a twin that leans 0.12 degrees and heights from {up:.0f} m off: off by {max(got[False]):.2f} in at most; the old way {v[2]:.1f} in aside and {v[3]:.1f} in height, a wall it faces {v[1]:.1f}, the one beside it {v[0]:.1f}")


def selftest_haze(say=print):
    """6.118 (2): a depth that is farther off must never count LESS haze, at 0, 2, 4, 6 and 8 in, thinned as the file is; by plain arrays, and through a clean twin of 14 walls with the print itself"""
    import tempfile
    from tune_clean import Clean
    SD = (0, 2, 4, 6, 8); lot = lambda c: {k: c[k].sum() for k in ("on", "haze", "far")}  # noqa: E731
    # the bands, and that a middle carries no dot over the reach: a wall laid 5 in off with 21 dots on it, and one at 11, 11.5, 41, 41.5, 65, 65.5, -1, -2, -31, -32, -55 and -56 in; a wall of no dots near it; dots of no wall
    x = np.r_[np.full(21, 5.), 11, 11.5, 41, 41.5, 65, 65.5, -1, -2, -31, -32, -55, -56, 50, 70, np.nan, np.inf]; w = np.r_[np.full(33, 7), 3, 3, 7, -1]; c = haze_count(x, w)
    assert c["walls"].tolist() == [3, 7] and c["middles"] == {3: 0., 7: 5.} and (c["on"].tolist(), c["haze"].tolist(), c["far"].tolist()) == ([0, 23], [0, 4], [1, 4]), c      # (edges belong to the nearer band: 6 is the wall's, 36 the haze's, 60 is told)
    assert lot(haze_count(x, w, c["middles"])) == lot(c) and haze_count(x, w, {7: 0.})["haze"].tolist() == [0, 4] and haze_count(x, w, {7: 0.})["middles"] == {3: 0., 7: 0.} and haze_count(x[:0], w[:0])["walls"].size == 0 and np.isnan(haze_ratio(haze_count(x[:0], w[:0]), c)["ratio"])
    u = haze_ratio(c, c); assert (u["ratio"], u["low"], u["high"], u["under"], u["walls"], haze_ratio(c, c, "far")["walls"]) == (1, 1, 1, 0, 1, 2), u      # (wall 3 has no haze: it is not one of the walls of that count)
    for looks, part, side, lay in ((8, .35, 0, 0), (25, .35, 0, 5), (8, .7, 0, 5), (8, .35, 1, 0), (25, .35, 1, 5), (25, .15, 1, 0), (25, .7, 1, 0), (25, .5, 1, 5)):      # (looks a 3 in column, the haze's part of them, strewn to both sides or to one alone, the wall laid so far off)
        N, K = np.zeros((10, 5)), np.zeros((10, 5))
        for q in range(10):
            r = np.random.default_rng(q); nw, col = 12, 400; n = nw * col * looks; c_ = r.integers(0, nw * col, n); h = r.random(n) < part; far = r.uniform(0 if side else -90, 60 if side else 90, n); g = r.normal(size=n); cut = r.uniform(0, 3, nw * col); mid = None      # (the same lots for every error: only the depth changes)
            for j in range(4, -1, -1):
                o = np.where(h, far, SD[j] * g) + lay; i = np.unique(c_ * 1000 + np.floor((o + cut[c_] + 300) / 3).astype(int), return_index=True)[1]; a = haze_count(o[i], c_[i] // col); mid = mid or a["middles"]; N[q, j], K[q, j] = a["haze"].sum(), haze_count(o[i], c_[i] // col, mid)["haze"].sum()
        say(f"  made up, {looks} looks a column, {100 * part:.0f}% haze {'to one side' if side else 'to both sides'}, laid {lay} in off: the haze count at errors of 0 / 2 / 4 / 6 / 8 in, own middles " + " / ".join(f"{v:,.0f}" for v in N.mean(0)) + "; with the middles of 8 in taken out of all " + " / ".join(f"{v:,.0f}" for v in K.mean(0)) + ".")
        assert (np.diff(K.mean(0)) > 0).all() and (np.diff(K, axis=1) >= 0).all() and (side or (np.diff(N, axis=1) >= 0).all()), ("a larger error counted less", looks, part, side, lay, N, K)
        assert part > .4 and side or (np.diff(N[:, 1:], axis=1) >= 0).all(), (looks, part, side, N)      # (from 2 in up its own middles do as well, but not with half or more of the looks haze to one side, where they run off into it, nor there at 0 in: haze_count's own words)
    with tempfile.TemporaryDirectory() as d:
        _hang_yard(d, many=400, wire=40); T, M = Clean(f"{d}/clean.npz"), np.array(json.load(open(f"{d}/map.json"))["M"], float).reshape(4, 4); F = T.T["f"]; r = np.random.default_rng(3); n, m = 120000, 30000; lawn = np.c_[r.uniform(-19, 19, m), r.normal(0, .02, m), r.uniform(-19, 19, m)]
        j = r.integers(0, len(F["nu"]), n); u, v, g, h, far = r.uniform(-1, 1, n) * F["half_l"][j], r.uniform(.05, .95, n) * 2 * F["half_h"][j], r.normal(size=n), r.random(n) < .4, r.uniform(-90, 90, n)

        def made(sd, lay=5., throw=0., bare=0.):      # (throw: that share of the haze put 20 in farther out; bare: that share of every wall, from one end, with no dot)
            e = np.where(h, far, sd * g); e = np.where(h & (np.abs(far) < 36) & (np.abs(far) > 16) & (r.random(n) < throw), e + 20 * np.sign(e), e) + lay; P = np.c_[F["centre"][j][:, 0] + u, v, F["centre"][j][:, 2] + e * IN]; P = P[u > (2 * bare - 1) * F["half_l"][j]]; P = P[np.unique(np.floor(P / .0762).astype(np.int64), axis=0, return_index=True)[1]]
            X = np.r_[lawn, P] @ M[:3, :3].T + M[:3, 3] + [0, 0, .7]; D = dict(P=X, used=np.repeat([1, 2], [m, len(P)]), share=np.full(len(X), np.nan), kind=np.zeros(len(X))); return D, held(T, M, D)
        log = []; O = haze([(f"{s_} in", *made(s_)) for s_ in (4, 0, 2, 6, 8)] + [("thrown", *made(4, throw=.5)), ("bare", *made(4, bare=.3)), ("again", *made(4)), ("aside", *made(2, lay=17.))], T, M, say=log.append); t = {k: (int(v["haze"].sum()), int(v["far"].sum())) for k, v in O.items()}; [say(v) for v in log]
        assert all(v["same"] for v in O.values()) and max(map(len, log)) < 890 and len(log) == 1 + 3 * len(O), (max(map(len, log)), len(log))
        assert all(t[f"{a} in"][0] < t[f"{b} in"][0] for a, b in zip(SD, SD[1:])) and O["again"]["ratio"]["ratio"] == 1 == O["again"]["far_ratio"]["high"], ("a larger error counted less through the twin", t)
        assert O["thrown"]["ratio"]["high"] < .9 and O["thrown"]["far_ratio"]["low"] > 1.05 and O["bare"]["ratio"]["ratio"] < .8 and .6 < O["bare"]["kept"] < .8 and O["8 in"]["kept_own"] > .97 and O["aside"]["kept"] < .97 < O["aside"]["kept_own"], ("dots thrown out of reach and walls laid bare are told beside the count", t, [(k, v.get("kept"), v.get("kept_own")) for k, v in O.items()])
        quiet_ = haze([("alone", *made(4))], T, M, say=log.append); assert quiet_["alone"]["haze"].sum() == t["4 in"][0]


def _write_dots(path, P, kind, used, share, over, seen, walks):
    """A mapcloud.bin as surfaces.py writes it, of made-up dots"""
    mid = np.median(P, 0)[:2]; h = json.dumps(dict(v=3, n=len(P), middle=mid.tolist(), grid=dict(w=1, h=1), asked=True, walks=walks)).encode(); pad = lambda b: b + b"\0" * (-len(b) % 4)  # noqa: E731
    body = pad(b"MCL1" + np.uint32(len(h)).tobytes() + h) + pad(np.round((P - [*mid, 0]) * 100).astype("<i2").tobytes()) + pad(np.c_[np.zeros((len(P), 3)), kind].astype("u1").tobytes()) + pad(used.astype("u1").tobytes()) + pad(b"\0") + pad(b"\0") + pad(over.astype("u1").tobytes()) + pad(seen.astype("u1").tobytes()) + pad(np.where(np.isnan(share), 255, np.round(np.nan_to_num(share) * 200)).astype("u1").tobytes())
    with gzip.open(path, "wb", 1) as f:
        f.write(body)


def _hang_yard(d, strays=.06, aside=(0, 0, 0, 0, 1, 4), many=9000, seed=1, thick=.18, wire=2250, specks=0., one=False, alone=False):
    """Lawn 130 ft each way, 14 walls, posts of 4 in, a rail and a wire that only matched points show, a room nobody saw; dots of six walks, one laid 1 ft aside and one 4 ft. specks: so many of the boxes nobody could tell; one: every stray in one 26 ft square; alone: no stray was looked at by anybody else. -> what each dot is, and the files"""
    import tune_clean as TC
    r = np.random.default_rng(seed); SQ = TC.SQ; g = np.arange(-65, 65); J = dict(ix=np.repeat(g, 130), iz=np.tile(g, 130)); k = len(J["ix"]); z = np.zeros(k); nw = 14; cx, cz = np.tile(np.linspace(-15, 15, 7), 2), np.repeat([-9., 9.], 7); o = np.ones(nw)
    fold = TC.fold_of((J["ix"] + .5) * SQ, (J["iz"] + .5) * SQ)[1]; F = dict(centre=np.c_[cx, 5 * SQ * o, cz], along=np.c_[o, 0 * o, 0 * o], up=np.c_[0 * o, o, 0 * o], normal=np.c_[0 * o, 0 * o, -o], half_l=6 * SQ * o, half_h=5 * SQ * o, nu=np.full(nw, 12), nv=np.full(nw, 10), mark=np.zeros(nw, "u1"), judges=np.full(nw, TC.BIT["wall_place"], np.uint32), fold=TC.fold_of(cx, cz)[1])
    C = dict(face=np.repeat(np.arange(nw), 120), state=np.full(nw * 120, TC.FACE, "u1"), lo=np.zeros(nw * 120), hi=np.zeros(nw * 120))
    TC.write_clean(f"{d}/clean.npz", dict(g=dict(J, y=z, gx=z, gz=z, lo=z, hi=z, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=fold), f=F, c=C), dict(v=1))
    org, dims = np.array([-20., -.5, -20.]), (400, 45, 400); box = lambda a: np.floor((np.asarray(a) - org) / .1).astype(int)  # noqa: E731
    th, hit, uns, sta = np.full(dims, 4, "u1"), np.zeros(dims, "u1"), np.zeros(dims, "u1"), np.zeros(dims, "u1"); hit[:, :6] = 4; th[:, :6] = 0
    for x, zz in zip(cx, cz):
        a, b = box((x - 6 * SQ, 0, zz)), box((x + 6 * SQ, 10 * SQ, zz + .1)); s = np.s_[a[0]:b[0] + 1, :b[1] + 1, a[2]:b[2] + 1]; hit[s] = 4; th[s] = 0
    room = np.s_[box((-3, 0, -2))[0]:box((3, 0, 2))[0], :, box((0, 0, -2))[2]:box((0, 0, 2))[2]]; th[room] = hit[room] = 0
    if specks:
        k_ = r.random(dims) < specks; th[k_] = hit[k_] = 0
    post = r.uniform((-18, 0), (18, 0), (10, 2)) + [0, 4.]; u = r.uniform; m = many; put = {}; at = post[r.integers(0, 10, m)]; j = r.integers(0, nw, 4 * m)
    for q in range(300):
        i = box((*post[q % 10][:1], .1 + 1.4 * q / 300, post[q % 10][1])); sta[tuple(i)] = 1
    for q in np.arange(-18, 18, .1):
        sta[tuple(box((q, 1.8, -15.)))] = 1      # the wire
    put["lawn"] = np.c_[u(-19, 19, 4 * m), r.normal(0, .03, 4 * m), u(-19, 19, 4 * m)]; put["wall"] = np.c_[cx[j] + u(-6, 6, 4 * m) * SQ, u(.2, 9.8 * SQ, 4 * m), cz[j] + r.normal(0, .02, 4 * m)]; k_ = r.integers(0, nw, 3 * m); put["thick"] = np.c_[cx[k_] + u(-6, 6, 3 * m) * SQ, u(.2, 9.8 * SQ, 3 * m), cz[k_] + r.normal(0, thick, 3 * m)]
    put["thick lawn"] = np.c_[u(-19, 19, 3 * m), r.normal(0, thick, 3 * m), u(-19, 19, 3 * m)]; put["post"] = np.c_[at[:, 0] + r.normal(0, .03, m), u(.8, 1.5, m), at[:, 1] + r.normal(0, .03, m)]; put["wire"] = np.c_[u(-18, 18, wire), np.full(wire, 1.8), r.normal(-15, .03, wire)]
    b = r.integers(0, nw, m // 4); put["before a wall"] = np.c_[cx[b] + u(-5, 5, m // 4) * SQ, u(1, 2.6, m // 4), cz[b] - .15]; n = int(strays * 60000); a_ = next(8 * i for i in (-1, 0, 1, -2) if TC.fold_of([8 * i + 4], [-12])[1][0] != 3); put["stray"] = np.c_[u(a_, a_ + 8, n) if one else u(-19, 19, n), u(1, 2.2, n), u(-13, -11, n)]; put["stray alone"] = put["stray"][: n // 3] + [0, 0, 1e-3]; put["low stray"] = np.c_[u(-19, 19, n), u(.42, .7, n), u(11, 14, n)]; put["lone"] = np.array([[-2.5, 2., 0.]])
    what = np.repeat(list(put), [len(v) for v in put.values()]); X = np.concatenate(list(put.values())); N = len(X); o = r.permutation(N); what, X = what[o], X[o]; w = np.sort(r.integers(0, len(aside), N)); real = np.isin(what, ["wall", "post", "thick"]); over = np.clip(np.round(X[:, 1] * 10), 0, 255); X = X + np.c_[0 * X[:, 0], 0 * X[:, 0], -np.array(aside, float)[w] * FT * real]
    share = np.select([np.isin(what, ["lawn", "wall"]), np.isin(what, ["thick", "thick lawn", "stray alone", "lone"] + ["stray"] * alone), what == "post"], [np.full(N, .95), np.full(N, np.nan), r.choice([.05, .95], N, p=[.05, .95])], .03); used = np.where(np.isin(what, ["lawn", "thick lawn"]), 1, np.where(np.isin(what, ["post", "wire", "low stray"]), 0, 2)); kind = np.where(used == 1, 1, np.where(what == "low stray", 2, 8))
    a = .5; M = np.eye(4); M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]; M[:3, 3] = 4, 7, 50; json.dump(dict(M=M.ravel().tolist()), open(f"{d}/map.json", "w")); _write_dots(f"{d}/made.bin", X @ M[:3, :3].T + M[:3, 3] + [0, 0, .4], kind, used, share, over, np.full(N, 12), [dict(id=str(5 - i), n=int((w == i).sum())) for i in range(len(aside))])
    for c in ("locked", "second"):
        np.savez(f"{d}/{c}.npz", through=th, hit=hit, unsaid=uns, stands=sta if c == "second" else 0 * sta, origin=org, cell=np.float64(.1), said=np.array(json.dumps(dict(need=2, met=True, false_empty_flat_pct=.1, frames_told=9))))
    return what, w, M


def _surface_yard(M, seed=2, off=(.1, .06), patch=(.03, .02), seeded=(.08, .05), shift=0., old=False, bare=0., thin=True, many=1., alike=False, left=("HOLDS", "HOLDS"), saw=0.):
    """_hang_yard's lawn, walls, posts and wire, with today's dots and the patches put on them. off, patch, seeded: how thick the dots, the patches and the seeds lie on the walls and on the lawn; shift: the patches of the walls moved bodily; old: only the good dots taken out; bare: that share of the walls left with nothing; thin: the posts' and the wire's dots are kept; saw: so far the ground's dots stand off for their heights alone"""
    r = np.random.default_rng(seed); FT_ = FT; cx, cz = np.tile(np.linspace(-15, 15, 7), 2), np.repeat([-9., 9.], 7); u = r.uniform; nw = int(14 * 120 * 5 * many); ng = int(120 * 120 * 4 * many)

    def lay(n, m, wall, lawn, by=0., less=0.):
        j = r.integers(0, 14, n); a = np.c_[cx[j] + u(-6 + 12 * less, 6, n) * FT_, u(.2, 9.8 * FT_, n), cz[j] + r.normal(by, wall, n)]; return np.r_[a, np.c_[u(-18, 18, m), r.normal(0, lawn, m), u(-18, 18, m)]], np.r_[np.full(n, 2), np.ones(m, int)]
    X, used = lay(nw, ng, *off); q, su = lay(int(1.5 * nw), int(1.5 * ng), *patch, shift, bare); z = q.copy(); w = su == 2; z[w, 2] += r.normal(0, seeded[0], w.sum()) - shift; z[~w, 1] += r.normal(0, seeded[1], (~w).sum())
    if alike:
        z = q.copy()
    post = np.c_[np.tile(np.arange(-18, 18, .1), 3), np.full(1080, 1.8), np.full(1080, -15.)] + r.normal(0, .02, (1080, 3)); X, used = np.r_[X, post], np.r_[used, np.zeros(1080, int)]; n = len(X); share = np.full(n, .9); share[::9] = np.nan; good = np.where(used == 2, np.abs(X[:, 2] - np.where(X[:, 2] > 0, 9, -9)), np.abs(X[:, 1])) < .06
    up = np.where(used == 1, r.uniform(-saw, saw, n) if saw else 0., 0.); X[:, 1] -= up
    dots = np.where(used > 0, 1, 0 if thin else 1).astype(np.uint8); dots[(used > 0) & ~good] = 0 if old else 2; W = lambda a: a @ M[:3, :3].T + M[:3, 3]  # noqa: E731
    D = dict(P=W(X), kind=np.where(used == 1, 1, 8), used=used, share=share, over=np.zeros(n), seen=np.full(n, 12), walks=[("2", n // 2), ("1", n - n // 2)]); m = len(q)
    return D, dict(P=W(q).astype(np.float32), seed=W(z).astype(np.float32), used=su, near=u(1, 7, m), who=r.integers(1, 4, m).astype(np.uint32), dots=dots, dots_null=dots, up=np.round(up * 1000).astype(np.int16), said=np.array(json.dumps(dict(n=n, aside=[False, False], left_out=dict(built=left[0], ground=left[1])))))


def selftest_surface(say=print):
    """The rules of 6.105 on made-up dots and patches: each can hold, each can fail, and too little says nothing"""
    import tempfile
    from tune_clean import Clean
    with tempfile.TemporaryDirectory() as d:
        what, _, M = _hang_yard(d, many=300); D = read(f"{d}/made.bin"); T = Clean(f"{d}/clean.npz"); A = airs([f"{d}/locked.npz", f"{d}/second.npz"], lambda *_: None); B = stands_of([f"{d}/locked.npz", f"{d}/second.npz"]); log, kept = [], []
        ks = ~np.isin(what, ["post", "wire"]); E = {**D, **{q: D[q][ks] for q in ("P", "kind", "used", "share", "over", "seen")}}; O = beside([(nm, v, held(T, M, v), None) for nm, v in (("first", D), ("the same", D), ("no wire and no posts", E))], T, M, B, say, 50); assert [O[q]["M2 thin"] for q in ("the same", "no wire and no posts")] == ["HOLDS", "FAILS"], O

        def go(nm, **k):
            log.clear(); O = surface(nm, *_surface_yard(M, **k), T, M, A, B, log.append); assert all(len(v) < 890 for v in log), max(map(len, log)); assert all(float(x) <= 100 for v in log if ": T5, " in v for x in re.findall(r"(?:wall|ground) ([0-9.]+)% of", v)), "a square won makes up for none lost"; kept[:] = [O["heights"]["patches"]]; return O["patches"], O["seeds"], O["next"]
        P, N, w = go("made up"); [say(v) for v in log]; assert set(P.values()) == {"HOLDS"} and w == "PATCHES" and N["T1 walls"] == "FAILS", (P, N, w)
        P, N, w = go("the seeds as good", alike=True); assert P["T4 walls"] == P["T4 ground"] == "FAILS" and set(N.values()) == {"HOLDS"} and w == "NULL", (P, N, w)
        P, N, w = go("the good dots alone taken out", old=True); assert P["T1 walls"] == P["T2 ground"] == "FAILS" and w == "NOTHING", (P, w)
        P, N, w = go("the walls no better", patch=(.1, .02), left=("FAILS", "HOLDS")); assert P["T1 walls"] == "FAILS" and P["T2 ground"] == "HOLDS" and w == "GROUND ALONE", (P, w)
        P, N, w = go("the walls moved", shift=.05); assert P["T3 walls"] == "FAILS" and P["T1 walls"] == "HOLDS" and w != "PATCHES", (P, w)
        P, N, w = go("a third of the walls bare, and the wire gone", bare=.4, thin=False); assert P["T5 walls"] == "FAILS" and P["T5 ground"] == "HOLDS" and P["T6"] == "FAILS" and w == "NOTHING", (P, w)
        P, N, w = go("the walls seldom spoken for", bare=.7); assert P["T0 walls"] == "FAILS" and all(v == "HOLDS" for k, v in P.items() if k == "T6" or k.endswith("ground")) and w == "GROUND ALONE", (P, w)
        P, N, w = go("the ground off by its heights alone", off=(.1, .02), patch=(.03, .02), saw=.12); assert P["T2 ground"] == "HOLDS" and kept[0][0] < .4 and kept[0][1] > .9, ("the heights' own part of a gain is told", P, kept)
        P, N, w = go("too little", many=.02); assert P["T0 walls"] == P["T1 walls"] == P["T3 ground"] == P["T4 ground"] == "NOT TOLD" and w == "NOTHING", (P, w)


def selftest_hang(say=print):
    """The count of 6.103 on a made-up yard"""
    import tempfile
    from tune_clean import Clean
    import tune_depth as TD
    with tempfile.TemporaryDirectory() as d:
        what, w, M = _hang_yard(d); T = Clean(f"{d}/clean.npz"); A = airs([f"{d}/locked.npz", f"{d}/second.npz"], lambda *_: None); D = read(f"{d}/made.bin"); log = []; O, N = hang("made up", D, T, M, A, log.append); [say(v) for v in log]
        assert all(len(v) < 890 for v in log) and N["left_out"] == [5], ("the walk 4 ft aside, and it alone, is named", N["left_out"]); st, part = N["state"], lambda *k: np.isin(what, k) & (N["state"] < 3); h = lambda k: float((st[k] == 2).mean())  # noqa: E731
        assert h(part("stray", "stray alone")) > .95 and h(part("low stray")) > .8, (h(part("stray", "stray alone")), h(part("low stray"))); assert h(part("before a wall")) == 0 and h(part("post") & (w < 4)) == h(part("wire")) == 0, "a post and a wire that matched points show never hang"; assert h(part("wall", "post", "thick") & (w == 4) & (D["over"] >= HIGH_OVER)) <= .02 < h(part("wall") & (w == 4) & (D["over"] < HIGH_OVER)), "a walk 1 ft aside: the ball of 2 ft bears it, the low one of 1 ft does not"
        assert not N["quiet"][what == "lone"].any() and N["quiet"][what == "thick"].mean() > .9 and not N["quiet"][~np.isin(what, ["thick", "thick lawn"])].any(); assert O["H0"] == "HOLDS" and O["H1"] == "MANY" and O["H2"] == "HOLDS" and O["H3"] == "FAILS" and O["M"] == "REACHED" and "NOT fit to count" in " ".join(log), ("a wire that is there and looked through is what H3 finds", O)
        X = laid(D, M, held(T, M, D)["at"]); i = np.flatnonzero((st < 3) & (D["over"] >= HIGH_OVER))[::5]; g = TD.aside(X[i], np.zeros((len(i), 4)), A, whole=False)[0]; assert np.array_equal(g == 2, st[i] == 2), "hanging is what tune_depth.py calls wrong"
        c = closed(X, 0.); import tune_clean as TC; assert np.array_equal(c, TC.fold_of(X[:, 0], X[:, 2])[1] == 3)
        go = lambda nm, **k: (_hang_yard(d, **k), hang(nm, read(f"{d}/made.bin"), Clean(f"{d}/clean.npz"), M, A, lambda *_: None))[1]  # noqa: E731
        O, N = go("no wire, six walks in place, what nobody else saw drawn thick", aside=(0,) * 6, wire=0, thick=.24); assert O == dict(H0="HOLDS", H1="MANY", H2="HOLDS", H3="HOLDS", M="REACHED", Q1="HOLDS", Q2="HOLDS", Q3="HOLDS") and N["go"], O
        O, N = go("two walks, few strays, what nobody else saw as good as the rest", strays=.004, aside=(0, 0), thick=.02); assert O["H1"] == "FEW" and O["H2"] == "NOT TOLD" and O["Q1"] == O["Q3"] == "FAILS" and O["Q2"] == "HOLDS" and not N["go"], O
        what, w, _ = _hang_yard(d, aside=(0,) * 6, wire=0, thick=.24, specks=.03); log = []; O, N = hang("specks", read(f"{d}/made.bin"), Clean(f"{d}/clean.npz"), M, airs([f"{d}/locked.npz", f"{d}/second.npz"], lambda *_: None), log.append); st = N["state"]; k = lambda *v: np.isin(what, v) & (st < 3)  # noqa: E731
        assert N["miss"] == .1 and "TOLD is 0% HIGH" in log[0] and O["H0"] == "HOLDS" and O["H1"] == "MANY" and (st[k("stray", "stray alone")] == 2).mean() > .9 and not (st[k("post", "wire", "wall", "before a wall")] == 2).any(), ("a box in 30 that nobody could tell: the second reader finds the strays, and calls no post", O, N["miss"], log[0])
        O, N = go("every stray in one place", aside=(0,) * 6, wire=0, one=True); assert O["H1"] == "ONE PLACE" and O["H2"] == "NOT TOLD" and O["M"] == "NOT REACHED" and N["cells"]["squares"][2] >= 100, (O, N["cells"])
        O, N = go("strays that nobody else looked at", aside=(0,) * 6, wire=0, alone=True); assert O["H1"] == "MANY" and O["H2"] == "NOT TOLD" and O["M"] == "NOT REACHED" and N["cells"]["squares"][0] >= 100, ("squares hang whole, and no weight could change one", O, N["cells"])
        O, N = go("too little of it", many=1500); assert O["H0"] == O["H1"] == O["M"] == O["Q3"] == "NOT TOLD" and not N["go"], O
        O, N = go("all of it 4 ft aside", aside=(4, 4, 4)); assert O["H0"] == "VOID" and len(N["left_out"]) == 3 and O["H1"] == O["H2"] == O["M"] == "NOT TOLD", O


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main_hang(sys.argv[2:]) if sys.argv[1:2] == ["--hang"] else main_surface(sys.argv[2:]) if sys.argv[1:2] == ["--surface"] else main()
