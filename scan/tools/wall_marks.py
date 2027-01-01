"""
CAN A WALK'S OWN PHOTOS SAY HOW FAR ITS WALLS STAND, BETTER THAN THE PHONE'S FILLED DEPTH? A PRINT, NOT A STEP OF ANY MAP (core session, 2027-01-01; docs/TWIN-TUNING.md 6.116; bench task `edges`, the word marks=yes).

    python -I scan/tools/wall_marks.py run <out.json> <made map's folder> --walk <raw walk dir> <photos dir> <grids dir> [--twin <clean.npz> <twin-map.json>] [--jobs n]
    python -I scan/tools/wall_marks.py run <out.json> ... --twin <..> <..> --could      STEP 0 OF 6.118, free, no model: how many filled wall cells a learned depth from windows of 4 photos could be asked of, and what that could buy
    python -I scan/tools/wall_marks.py run <out.json> ... --twin <..> <..> --learnt <folder of learnt_depth.py> [--step0 <wall-could-..json>]      THE TRIAL OF 6.118 (6) JUDGED: K1, K2, K3, then the twin: K4, K6, K5, and the word. Counts alone are kept
    python -I scan/tools/wall_marks.py --could-pool <wall-could-..json> [...]      several walks' step 0 together, by their wall dots
    python -I scan/tools/wall_marks.py --selftest [learnt]      (learnt: the judge of 6.118 (6) alone, on files no net wrote)
    python -I scan/tools/wall_marks.py --big [photos]          how long and how much memory, on made-up photos of a walk's number

WHAT IT ASKS. Marks that a walk's kept photos share are placed by crossing their sight lines from the phone's own cameras (mended a little). Each photo's FILLED depth is then stretched, place by place, to fit
the marks (the hold), and the same filled cells are asked before and after: do two looks at one piece of wall agree better, do marks that were left out agree better, does the clean twin. Nothing is made, nothing is
kept but numbers, raw depth is never touched. The phone's depth has no part in where a mark stands: that is what makes the two a check on each other. The lidar sets heights on one zero (edges.held) and drops, names
or moves nothing; the map's walls give a FACING to measure along and which cells look at them, never a place. The twin judges and is read last. No number of KNOBS or BARS moves after the run.
Feet inside, metres on the files. Photos and keys stay in the run; the log holds counts, sizes and distances alone.
"""
import json
import math
import multiprocessing as mp
import os
import resource
import sys
import time

for v_ in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v_, "1")
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FT, NX, NY = 3.28084, 72, 128

KNOBS = dict(                                       # docs/TWIN-TUNING.md 6.116 (2): a to e of the plan; what the plan left open is said there
    tall=640, bend=.05,                             # a. px: the photo at the camera's own size; the lens' bend beside the phone's own length
    marks=2500, ratio=.8, each=6, within=20., base=(1., 10.), facing=55.,          # marks a photo, alike both ways, the 6 best others within 20 s, cameras so many ft and under so many degrees apart
    sight=14., pair=2.,                             # px: a pair of marks lies this near the line the phone's cameras give it, then this near the line the pair itself fits
    window=20., step=10.,                           # b. s: cameras are mended together over so long, a new window every so often; each photo takes its answer from the window whose middle is nearest
    wander=(2.6 / 12, .24, .5 / 12, .06, 20.),      # what the phone's path was measured to be off: slow, ft and degrees; each photo's own, ft and degrees; s over which the slow part turns
    views=3, fit=2., doubt=(.04, .5), reach=30.,    # c. a told mark: photos, px in all of them, its doubt along the line (a share, and ft), ft away at most
    parts=(7, 12), flat=.05, off=.35, like=.25, need=3,      # d. the hold: parts across and down; one surface; mark against the depth round it; the cells it speaks for; marks a part wants
    astray=.1,                                      # N1: a mark told with the wrong cameras counts as chance when it stands this share of its distance from where the right ones put it
    sure=.3, least=.4,                              # the map's own word for a raw cell that counts (surfaces.py: sureness, and over .4 m); a hole with filled depth in it is a FILLED cell
    aside=8., tile=12., look=10., apart=10., cells=30, own=5,       # e. ft off the wall's line a cell may lie and still be this wall's; a look: one spell of so many s at so many ft of wall, its cells (or marks) at least; s between two looks
    wall_cells=100, near=10., twin=5.)              # held cells that make a wall count; ft: near raw cells (V1, N4); ft off the clean wall within which a cell, as it was or as it is held, is that wall's
BARS = dict(                                        # goes on, kills; then the least there must be
    K1=(.35, .20, 8, 6), K2=(.65, .85), K3=(.60, .80), K4=(.75, .90), pairs=(30, 6), spots=1000, cells=(2000, 8), photos=300, raw=(3., 30), N1=.1, N2=1 / 3, N3=2 / 3, N4=.9, own=.85, draws=(100, 95))
GO, BETWEEN, KILLS, NONE = "GOES ON", "BETWEEN", "KILLS", "NOT TOLD"
VARIANTS = ("held", "untouched", "other", "one", "near", "each")      # the hold; the same from cameras as the phone has them; N2; N3; N4; one stretch a photo
SAID = dict(untouched="cameras as the phone has them", other="N2 another photo's stretch", one="N3 one stretch for the walk", near="N4 the photo's own near raw cells", each="one stretch a photo")
CLASSES = {1: "building", 6: "deck", 5: "ground", 3: "fence", 2: "plants"}
_G = {}


def say(s):
    print(s if len(s) < 890 else s[:885] + " ...", flush=True)


pct = lambda v, q: float(np.percentile(v, q)) if len(v) else math.nan  # noqa: E731
r1 = lambda x, d=1: "-" if x is None or not np.isfinite(x) else f"{x:.{d}f}"  # noqa: E731
pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"  # noqa: E731


# ---------------------------------------------------------------- the camera

def straight(u, v, k):
    """Bent places (over the lens' length) -> as a straight lens has them"""
    a, b = u, v
    for _ in range(6 if k else 0):
        q = 1 + k * (a * a + b * b); a, b = u / q, v / q
    return a, b


def rays(uv, L):
    """px -> where the camera looks there, its own axes (right, down, ahead), length 1. L: (.., 5) length x, y, middle x, y, bend"""
    a, b = straight((uv[..., 0] - L[..., 2]) / L[..., 0], (uv[..., 1] - L[..., 3]) / L[..., 1], KNOBS["bend"] if L.shape[-1] > 4 else 0.); d = np.stack([a, b, np.ones_like(a)], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)


def project(c, L):
    """Places in the camera's axes -> px, by the bent lens"""
    z = np.where(c[..., 2] > .05, c[..., 2], .05); x, y = c[..., 0] / z, c[..., 1] / z; q = 1 + L[..., 4] * (x * x + y * y); return np.stack([L[..., 2] + L[..., 0] * x * q, L[..., 3] + L[..., 1] * y * q], -1)


def turn(v):
    """(n, 3) radians -> (n, 3, 3)"""
    a = np.linalg.norm(v, axis=-1)[:, None, None]; u = v / np.maximum(a[:, 0], 1e-12); O = np.zeros(len(u)); X = np.stack([O, -u[:, 2], u[:, 1], u[:, 2], O, -u[:, 0], -u[:, 1], u[:, 0], O], 1).reshape(-1, 3, 3); return np.eye(3) + np.sin(a) * X + (1 - np.cos(a)) * X @ X


# ---------------------------------------------------------------- a. marks, and which are the same

def marks_of(path):
    """One photo -> its marks (px of the 640 px picture), what each looks like (a byte a figure)"""
    import cv2
    cv2.setNumThreads(1); g = cv2.imread(path, cv2.IMREAD_GRAYSCALE) if isinstance(path, str) else path
    if g is None:
        return None
    T = KNOBS["tall"]; g = cv2.resize(g, (int(round(g.shape[1] * T / g.shape[0])), T), interpolation=cv2.INTER_AREA) if g.shape[0] != T else g; g_ = cv2.createCLAHE(2.0, (6, 8)).apply(g)
    k, d = cv2.SIFT_create(nfeatures=KNOBS["marks"], contrastThreshold=.015, edgeThreshold=12).detectAndCompute(g_, None)
    if d is None or len(k) < 8:
        return np.zeros((0, 2)), np.zeros((0, 128), np.uint8), g.shape[1]
    uv = np.array([p.pt for p in k], float) + .5; _, u = np.unique(np.round(uv, 1), axis=0, return_index=True); return uv[u], np.clip(np.round(d[u]), 0, 255).astype(np.uint8), g.shape[1]


def partners(S):
    """Which photos are set beside which: for each the 6 best within 20 s, best being how much of the picture (at 15 ft) the two share, times how far apart they stand, up to 4 ft -> [(i, j)], i before j"""
    K = KNOBS; out = set(); gx, gy = np.meshgrid(np.linspace(.1, .9, 5), np.linspace(.1, .9, 7)); n = len(S["t"])
    for i in range(n):
        j = np.flatnonzero((np.abs(S["t"] - S["t"][i]) <= K["within"]) & (S["part"] == S["part"][i]) & S["seen"]) if S["seen"][i] else []
        if len(j):
            b = np.linalg.norm(S["C"][j] - S["C"][i], axis=1); c = S["R"][j, 2] @ S["R"][i, 2]; k = (b >= K["base"][0]) & (b <= K["base"][1]) & (c > math.cos(math.radians(K["facing"]))); j, b = j[k], b[k]
        if not len(j):
            continue
        W = S["wide"][i]; X = S["C"][i] + 15 * rays(np.stack([gx.ravel() * W, gy.ravel() * K["tall"]], 1), np.broadcast_to(S["L"][i], (35, 5))) @ S["R"][i]; c = np.einsum("nij,nkj->nki", S["R"][j], X[None] - S["C"][j][:, None]); p = project(c, S["L"][j][:, None])
        share = ((c[..., 2] > 1) & (p[..., 0] > 0) & (p[..., 0] < W) & (p[..., 1] > 0) & (p[..., 1] < K["tall"])).mean(1); v = share * np.minimum(1, b / 4); o = np.lexsort((j, -v))[:K["each"]]; out |= {(min(i, int(j[q])), max(i, int(j[q]))) for q in o if share[q] > .2}
    return sorted(out)


def root(d):
    d = d.astype(np.float32); return np.sqrt(d / np.maximum(d.sum(1, keepdims=True), 1e-6))


def same(ij):
    """Two photos' marks that are one mark -> rows of each"""
    import cv2
    import photo_ties as PT
    cv2.setNumThreads(1); S = _G["S"]; i, j = ij; none = (np.zeros(0, np.int32),) * 2; A, B = S["uv"][i], S["uv"][j]
    if len(A) < 8 or len(B) < 8:
        return none
    a, b = PT.alike(root(S["what"][i]), root(S["what"][j]), KNOBS["ratio"])
    if len(a) < 8:
        return none
    # by the phone's own word of where the two stood, loosely; then by the line the two pictures fit themselves
    d = rays(A[a], np.broadcast_to(S["L"][i], (len(a), 5))) @ S["R"][i]; p, q = (project((S["C"][i] + d * far - S["C"][j]) @ S["R"][j].T, np.broadcast_to(S["L"][j], (len(a), 5))) for far in (2., 200.)); e = q - p; n = np.linalg.norm(e, axis=1) + 1e-9; w = B[b] - p
    g = (np.abs(e[:, 0] * w[:, 1] - e[:, 1] * w[:, 0]) / n < KNOBS["sight"]) & ((w * e).sum(1) / n > -20) & ((w * e).sum(1) / n < n + 20); a, b = a[g], b[g]
    if len(a) < 8:
        return none
    try:
        _, m = cv2.findFundamentalMat(A[a], B[b], cv2.USAC_MAGSAC, KNOBS["pair"], .999, 2000)
    except cv2.error:
        m = None
    return none if m is None else (a[m.ravel() > 0].astype(np.int32), b[m.ravel() > 0].astype(np.int32))


# ---------------------------------------------------------------- b. cameras mended, c. marks told

def chains(k, rows):
    """The same mark through the photos k of one window -> which photo (row of k), which chain, which mark; one that lands twice in a photo is no mark"""
    S = _G["S"]; at = {p: n for n, p in enumerate(k)}; off = np.cumsum([0] + [len(S["uv"][p]) for p in k]); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = [(a + off[at[i]], b + off[at[j]]) for (i, j), (a, b) in rows if i in at and j in at and len(a)]
    if not e:
        return (np.zeros(0, int),) * 3
    a, b = (np.concatenate(v) for v in zip(*e)); _, c = connected_components(coo_matrix((np.ones(len(a), bool), (a, b)), (off[-1],) * 2), directed=False); m = np.unique(np.r_[a, b]); c = c[m]; ph = np.searchsorted(off, m, "right") - 1
    _, c, n = np.unique(c, return_inverse=True, return_counts=True); key = c * len(k) + ph; u, first, many = np.unique(key, return_index=True, return_counts=True); bad = np.zeros(len(n), bool); bad[c[first[many > 1]]] = True; g = ~bad[c]
    _, c2 = np.unique(c[g], return_inverse=True); o = np.lexsort((ph[g], c2)); return ph[g][o], c2[o], (m[g] - off[ph[g]])[o]


def mend(C0, R0, L, t, ci, pi, uv, move=True, turns=12):
    """Cameras (ft, rows right, down, ahead) and marks fitted together to what the photos show, the cameras held to the phone's path by what it was measured to be off. move False: the cameras as they are -> C, R, X, worst px of each mark, its doubt (its cov, cameras as they came out)"""
    N, M, sig = len(t), int(pi.max()) + 1, .7; C, R, da = C0.copy(), R0.copy(), np.zeros((N, 3)); sp, sa, op, oa, tau = KNOBS["wander"]; E = np.exp(-np.abs(t[:, None] - t[None]) / tau); Wp, Wa = (np.linalg.inv(s * s * E + o * o * np.eye(N)) for s, o in ((sp, op), (math.radians(sa), math.radians(oa)))); lens = L[ci]; own = rays(uv, lens)
    d = np.einsum("ni,nij->nj", own, R[ci]); A = np.eye(3) - d[:, :, None] * d[:, None]; H3, b3 = np.zeros((M, 3, 3)), np.zeros((M, 3)); np.add.at(H3, pi, A); np.add.at(b3, pi, np.einsum("nij,nj->ni", A, C[ci])); X = np.linalg.solve(H3 + 1e-9 * np.eye(3), b3[..., None])[..., 0]; W6 = np.zeros((6 * N, 6 * N)); k = 6 * np.arange(N)
    for a in range(3):
        W6[np.ix_(k + a, k + a)], W6[np.ix_(k + a + 3, k + a + 3)] = Wa, Wp
    Hp = None
    for n_ in range(turns):
        v = X[pi] - C[ci]; c = np.einsum("nij,nj->ni", R[ci], v); z = np.maximum(c[:, 2], .3); x, y = c[:, 0] / z, c[:, 1] / z; k_ = lens[:, 4]; q = 1 + k_ * (x * x + y * y); e = np.stack([lens[:, 2] + lens[:, 0] * x * q, lens[:, 3] + lens[:, 1] * y * q], 1) - uv
        J2 = np.stack([np.stack([q + 2 * k_ * x * x, 2 * k_ * x * y], 1) * lens[:, :1], np.stack([2 * k_ * x * y, q + 2 * k_ * y * y], 1) * lens[:, 1:2]], 1); J3 = np.zeros((len(uv), 2, 3)); J3[:, 0, 0] = J3[:, 1, 1] = 1 / z; J3[:, 0, 2], J3[:, 1, 2] = -x / z, -y / z; JX = J2 @ J3 @ R[ci]
        w = (c[:, 2] > .5) / (1 + ((e * e).sum(1) / sig ** 2) / 9) ** 2 / sig ** 2; wJ = JX * w[:, None, None]; Hp, gp = np.zeros((M, 3, 3)), np.zeros((M, 3)); np.add.at(Hp, pi, wJ.transpose(0, 2, 1) @ JX); np.add.at(gp, pi, np.einsum("nki,nk->ni", wJ, e)); Hp += 1.1e-3 * np.eye(3); iH = np.linalg.inv(Hp); dx = np.zeros((N, 6))
        if move:
            s = np.zeros((len(uv), 3, 3)); s[:, 0, 1], s[:, 0, 2], s[:, 1, 0], s[:, 1, 2], s[:, 2, 0], s[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]; J = np.concatenate([JX @ s, -JX], 2); wj = J * w[:, None, None]; H, g = np.zeros((N, 6, 6)), np.zeros((N, 6)); np.add.at(H, ci, wj.transpose(0, 2, 1) @ J); np.add.at(g, ci, np.einsum("nki,nk->ni", wj, e))
            B = np.zeros((N, M, 6, 3)); B[ci, pi] = wj.transpose(0, 2, 1) @ JX; BH = (B @ iH[None]).transpose(0, 2, 1, 3).reshape(6 * N, 3 * M); B_ = B.transpose(0, 2, 1, 3).reshape(6 * N, 3 * M); P = -BH @ B_.T
            for i in range(N):
                P[6 * i:6 * i + 6, 6 * i:6 * i + 6] += H[i]
            dx = -np.linalg.solve(P + W6 + 1e-9 * np.eye(6 * N), g.ravel() + W6 @ np.concatenate([da, C - C0], 1).ravel() - BH @ gp.ravel()); dX = -np.einsum("mij,mj->mi", iH, gp + (B_.T @ dx).reshape(M, 3)); dx = dx.reshape(N, 6); da += dx[:, :3]; C = C + dx[:, 3:]; R = R0 @ turn(da).transpose(0, 2, 1)
        else:
            dX = -np.einsum("mij,mj->mi", iH, gp)
        X = X + dX * np.minimum(1, 3 / np.maximum(np.linalg.norm(dX, axis=1), 1e-9))[:, None]
        if n_ > 3 and np.abs(dx).max() < 1e-5 and np.percentile(np.abs(dX), 99) < 1e-3:
            break
    c = np.einsum("nij,nj->ni", R[ci], X[pi] - C[ci]); e = np.linalg.norm(project(c, lens) - uv, axis=1) + 99 * (c[:, 2] < .5); worst = np.zeros(M); np.maximum.at(worst, pi, e); return C, R, X, worst, np.linalg.inv(Hp)


def told(C, X, worst, cov, ci, pi, first):
    """Which marks are told: three photos or more, within 2 px in all, surely enough along the line from the first that has it, within 30 ft"""
    K = KNOBS; v = X - C[ci[first]]; d = np.linalg.norm(v, axis=1); u = v / np.maximum(d, 1e-9)[:, None]; sd = np.sqrt(np.maximum(np.einsum("ni,nij,nj->n", u, cov, u), 0)); return (np.bincount(pi) >= K["views"]) & (worst <= K["fit"]) & (sd <= np.minimum(K["doubt"][1], K["doubt"][0] * d)) & (d < K["reach"])


def window(a):
    """One window of a walk -> [(photo, its told marks' px, how far each is by the mended camera, which mark, its half, how far by untouched cameras (nan: not told by them), the camera's place and turning)] for the photos that take their answer here; how many marks were told, and with each photo given the camera of the photo two on"""
    k, mine, rows, salt = a; S = _G["S"]; ci, pi, mk = chains(k, rows); own = [i for i, p in enumerate(k) if p in mine]
    if len(pi) < 24:
        return [], (0,) * 5
    C, R, L, t = S["C"][k], S["R"][k], S["L"][k], S["t"][k]; uv = np.array([S["uv"][k[c]][m] for c, m in zip(ci, mk)]); first = np.flatnonzero(np.r_[True, np.diff(pi) > 0]); G = mend(C, R, L, t, ci, pi, uv); T = told(G[0], *G[2:], ci, pi, first)
    U = mend(C, R, L, t, ci, pi, uv, move=False); TU = told(U[0], *U[2:], ci, pi, first); two = S["two"][k]; Z = mend(S["C"][two], S["R"][two], L, t, ci, pi, uv); TZ = told(Z[0], *Z[2:], ci, pi, first); half = np.random.default_rng(salt).random(len(first)) < .5; out = []
    # a mark told with the wrong cameras: where does it stand? On a steady walk the cameras two photos on stand to each other nearly as the right ones do, the photos turn them the rest of the way, and the mark comes out where the right cameras have it: no chance in that. Elsewhere is chance
    f1 = ci[first]; dz, dg = (np.linalg.norm(Q[2] - Q[0][f1], axis=1) for Q in (Z, G)); TW = TZ & (np.abs(dz / np.maximum(dg, .01) - 1) > KNOBS["astray"])
    seen = np.zeros(len(first), bool); seen[pi[np.isin(ci, own)]] = True      # (each mark is counted in the window its photos belong to)
    for i in own:
        q = np.flatnonzero((ci == i) & (T[pi] | TU[pi])); m = pi[q]; out.append((k[i], uv[q], np.where(T[m], np.linalg.norm(G[2][m] - G[0][i], axis=1), np.nan), salt * 100000 + m, half[m], np.where(TU[m], np.linalg.norm(U[2][m] - C[i], axis=1), np.nan), G[0][i], G[1][i]))
    return out, (int((T & seen).sum()), int((TZ & seen).sum()), int((TU & seen).sum()), int(((np.bincount(pi) >= KNOBS["views"]) & seen).sum()), int((TW & seen).sum()))


def windows(S):
    """-> [(photos of the window, those that take their answer from it)]"""
    K = KNOBS; out = []
    for s in np.unique(S["part"][S["seen"]]):
        k = np.flatnonzero((S["part"] == s) & S["seen"]); t = S["t"][k]; mid = np.arange(t[0] + min(K["window"], np.ptp(t)) / 2, max(t[-1] - K["window"] / 2, t[0] + min(K["window"], np.ptp(t)) / 2) + K["step"], K["step"]); w = np.abs(t[:, None] - mid[None]).argmin(1)
        out += [(k[np.abs(t - m) <= K["window"] / 2 + 1e-6], k[w == i]) for i, m in enumerate(mid) if (w == i).any()]
    return [(k, set(m.tolist())) for k, m in out if len(k) >= K["views"]]


def place_marks(S, X, clock, say=say):
    """S: the walk's photos (files or pictures) with their cameras -> each photo's told marks, and the counts. X: the pool, made after _G"""
    # (a px or two of width is rounding, in the phone or here; over 2% is a picture turned or cut)
    n = len(S["t"]); got = X.map(marks_of, S["files"], chunksize=8); S["uv"], S["what"] = [g[0] * [w / g[2], 1.] if g else np.zeros((0, 2)) for g, w in zip(got, S["wide"])], [g[1] if g else None for g in got]; S["seen"] = np.array([g is not None and abs(g[2] / w - 1) <= .02 and len(g[0]) >= 8 for g, w in zip(got, S["wide"])]); S["two"] = S["two"] if "two" in S else np.r_[np.arange(2, n), np.arange(max(0, n - 4), n - 2)] if n > 4 else np.arange(n); return partners(S)


def crossed(S, jobs, clock, say=say):
    """a, b and c of a whole walk -> (by photo: its told marks), counts"""
    X = mp.get_context("fork").Pool(jobs); P = place_marks(S, X, clock, say); X.close(); X.join(); _G["S"] = S
    say(f"{clock()} MARKS: {cuts([len(u) for u in S['uv']], d=0)} a photo (20 / 50 / 80%); {len(P):,} pairs of photos set beside each other; {int((~S['seen']).sum())} photos not to be read, or of another shape than their key says.")
    with mp.get_context("fork").Pool(jobs) as X:
        M = X.map(same, P, chunksize=16); W = windows(S); rows = list(zip(P, M)); J = []
        for i, (k, mine) in enumerate(W):
            s = set(k.tolist()); J.append((k, mine, [r for r in rows if r[0][0] in s and r[0][1] in s], i + 1))
        out = X.map(window, J, chunksize=1)
    by, N = {}, np.sum([o[1] for o in out], 0) if out else np.zeros(5, int)
    for o, _ in out:
        for p, uv, far, who, half, raw, C, R in o:
            by[p] = dict(uv=uv, far=far, who=who, half=half, asis=raw, C=C, R=R)
    K = tracks(S, rows)
    for p, m in by.items():
        m["track"] = K[p][(S["uv"][p][None] == m["uv"][:, None]).all(2).argmax(1)] if len(m["uv"]) else np.zeros(0, int)
    b = np.linalg.norm(S["C"][S["two"]] - S["C"], axis=1); return by, dict(pairs=len(P), linked=int(sum(len(m[0]) for m in M)), windows=len(W), told=int(N[0]), null=int(N[1]), untouched=int(N[2]), three=int(N[3]), null_astray=int(N[4]), two_on=pct(b, 50), by=[(int(w[0][0]), *o[1]) for w, o in zip(W, out)])


def tracks(S, rows):
    """Which REAL mark each mark of each photo is: every pair of the whole walk linked in one, so that a mark seen on both sides of a border of two 20 s windows is one mark and not two -> by photo, a number a mark"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    off = np.cumsum([0] + [len(u) for u in S["uv"]]); e = [(a + off[i], b + off[j]) for (i, j), (a, b) in rows if len(a)]; a, b = (np.concatenate(v) for v in zip(*e)) if e else (np.zeros(0, int),) * 2; c = connected_components(coo_matrix((np.ones(len(a), bool), (a, b)), (off[-1],) * 2), directed=False)[1] if off[-1] else np.zeros(0, int); return [c[off[i]:off[i + 1]] for i in range(len(S["uv"]))]


def whole(by, seed=118):
    """docs/TWIN-TUNING.md 6.118 (12), its last line: a mark's half belongs to the WHOLE real mark, across the windows of the mending; window() draws it anew in each. By 6.118's net and its judge ALONE (6.116 and step 0 keep theirs): both call this on crossed()'s answer, so the two have the same halves -> how many real marks each half has. `by` is changed; marks that carry no track (yards of numbers) keep their halves"""
    t = np.unique(np.concatenate([m["track"] for m in by.values() if "track" in m] or [np.zeros(0, int)])); h = np.random.default_rng(seed).random(len(t)) < .5
    for m in by.values():
        if "track" in m:
            m["half"] = h[np.searchsorted(t, m["track"])]
    return int(h.sum()), int((~h).sum())


cuts = lambda v, q=(20, 50, 80), d=1: " / ".join(f"{x:.{d}f}" for x in np.percentile(np.asarray(v, float), q)) if len(v) else "-"  # noqa: E731


# ---------------------------------------------------------------- d. the hold

def _stretch(px, py, lz, lr, lD, PX, PY, like, need):
    """Marks (their place over the picture 0 to 1, log of the filled distance under each, log of mark over filled) and a grid of log filled distance (nan none) -> the stretch (log) of each cell, nan where its part is not held.
    A part's word for a cell: the middle of the marks in it and beside it whose own filled distance is within `like` of the cell's (asked in steps of 2% of distance), three or more. The cell takes its part's word, run over into the next parts' where they have one."""
    h, w = lD.shape; out = np.full((h, w), np.nan); n = len(px); B = 260; val = np.full((PX * PY, B), np.nan); done = np.zeros((PX * PY, B), np.bool_); buf = np.empty(n); ix = np.minimum(PX - 1, (px * PX).astype(np.int64)); iy = np.minimum(PY - 1, (py * PY).astype(np.int64)); o = np.argsort(iy * PX + ix); key = (iy * PX + ix)[o]; lz = lz[o]; lr = lr[o]; at = np.searchsorted(key, np.arange(PX * PY + 1)); lo, hi = math.log(1 - like), math.log(1 + like)

    def word(p, b):
        if not done[p, b]:
            done[p, b] = True; c = (b + .5) * .02 - .6; k = 0; x, y = p % PX, p // PX
            for yy in range(max(0, y - 1), min(PY, y + 2)):
                for xx in range(max(0, x - 1), min(PX, x + 2)):
                    for i in range(at[yy * PX + xx], at[yy * PX + xx + 1]):
                        if lo <= c - lz[i] <= hi:
                            buf[k] = lr[i]; k += 1
            if k >= need:
                val[p, b] = np.median(buf[:k])
        return val[p, b]
    for j in range(h):
        gy = (j + .5) / h * PY; py0 = int(gy); y0 = int(math.floor(gy - .5)); fy = gy - .5 - y0
        for i in range(w):
            d = lD[j, i]
            if d != d:
                continue
            b = int((d + .6) / .02)
            if b < 0 or b >= B:
                continue
            gx = (i + .5) / w * PX; v = word(py0 * PX + int(gx), b)
            if v != v:
                continue
            x0 = int(math.floor(gx - .5)); fx = gx - .5 - x0; s = 0.; q = 0.
            for yy, wy in ((y0, 1 - fy), (y0 + 1, fy)):
                for xx, wx in ((x0, 1 - fx), (x0 + 1, fx)):
                    if 0 <= yy < PY and 0 <= xx < PX:
                        v = word(yy * PX + xx, b)
                        if v == v:
                            s += wy * wx * v; q += wy * wx
            out[j, i] = s / q if q > 1e-9 else np.nan
    return out


def kernels():
    if "stretch" not in _G:
        import numba
        _G["stretch"] = numba.njit(cache=False)(_stretch); _G["stretch"](np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), np.zeros((2, 2)), 7, 12, .25, 3)
    return _G["stretch"]


def speaks(p, uv, far, K=KNOBS):
    """Marks at px of a photo -> which may speak (one surface round it, within 35% of it), which stand on one surface at all, the log of the filled distance under each, its cell"""
    i, j = np.clip((uv[:, 0] / p["wide"] * NX).astype(int), 0, NX - 1), np.clip((uv[:, 1] / K["tall"] * NY).astype(int), 0, NY - 1); S = np.pad(p["sm"], 1); d = p["sm"][j, i]; near = np.stack([S[j + 1 + a, i + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); one = (d > 0) & (np.abs(near - d) <= K["flat"] * d).all(0)
    with np.errstate(all="ignore"):
        lz, lr = np.log(d), np.log(far / d)
    return one & (np.abs(np.exp(lr) - 1) <= K["off"]), one, lz, lr, i, j


def hold(p, uv, lz, lr, K=KNOBS):
    """-> the stretch of every cell that has filled depth, nan where not held"""
    if len(lr) < K["need"]:
        return np.full((NY, NX), np.nan)
    with np.errstate(all="ignore"):
        lD = np.log(p["sm"])
    lD[~np.isfinite(lD)] = np.nan; return kernels()(uv[:, 0] / p["wide"], uv[:, 1] / K["tall"], lz, lr, lD, *K["parts"], K["like"], K["need"])


def wholly(f, lr, least):
    """A stretch for every cell: where the place has no word of its own the middle over the whole photo, where that has enough"""
    return np.where(np.isfinite(f), f, np.median(lr) if len(lr) >= least else np.nan)


# ---------------------------------------------------------------- e. the cells that look at a wall

def grid_rays(p):
    """Each cell's sight line as the MAP has it (the phone's own straight lens), on the map's axes, and what of it runs along each"""
    x, y = np.meshgrid((np.arange(NX) + .5) / NX * p["wh"][0], (np.arange(NY) + .5) / NY * p["wh"][1]); return rays(np.stack([x, y], -1), np.asarray(p["lens"], float)[:4])


def meet(C, d, walls):
    """Sight lines (n, 3) from C against the walls, whichever side they are seen from -> the first wall met (-1 none), which foot along it, which side, how far off its line the eye stands, and how much of a foot along the sight goes toward it"""
    n = len(d); best = np.full(n, np.inf); who, x, side, a, b = np.full(n, -1), np.zeros(n), np.zeros(n, int), np.zeros(n), np.zeros(n)
    for w, W in enumerate(walls):
        off = float((C[:2] - W["q0"]) @ W["n"]); s = 1 if off > 0 else -1; toward = -s * (d[:, :2] @ W["n"])
        with np.errstate(all="ignore"):
            r = abs(off) / toward
        k = np.flatnonzero((toward > .09) & (r < best) & (r > .5)); q = C[None] + r[k, None] * d[k]; u = (q[:, :2] - W["q0"]) @ W["a"]; k2 = (u >= 0) & (u <= W["L"]); k, q, u = k[k2], q[k2], u[k2]; f = np.clip(np.searchsorted(W["x"], u), 0, len(W["x"]) - 1); f = np.where((f > 0) & (np.abs(W["x"][np.maximum(f - 1, 0)] - u) < np.abs(W["x"][f] - u)), f - 1, f)
        ok = (np.abs(W["x"][f] - u) <= .75) & (q[:, 2] > W["low"][f] - .5) & (q[:, 2] < W["top"][f] + .5); k, u = k[ok], u[ok]; best[k], who[k], x[k], side[k], a[k], b[k] = r[k], w, u, s, abs(off), toward[k]
    return who, x, side, a, b


LIES = {"as they are": (1, 1, 0, 0), "turned left for right": (-1, 1, 0, 0), "upside down": (1, -1, 0, 0), "three cells left": (1, 1, -3, 0), "three right": (1, 1, 3, 0), "three up": (1, 1, 0, -3), "three down": (1, 1, 0, 3)}


def away(G, i, j, far, sx, sy, dx, dy):
    """How far marks stand behind a grid laid on the picture one of LIES (log; nan: no depth there)"""
    i, j = (i if sx > 0 else NX - 1 - i) + dx, (j if sy > 0 else NY - 1 - j) + dy; ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY); g = np.where(ok, G[np.clip(j, 0, NY - 1), np.clip(i, 0, NX - 1)], 0.)
    with np.errstate(all="ignore"):
        return np.where((g > 0) & (far < 2 * KNOBS["near"]), np.log(far / g), np.nan)


def photo(i):
    """Everything asked of one photo -> its rows"""
    P, walls, one, K = _G["P"], _G["walls"], _G["one"], KNOBS; p = P[i]; m = p["marks"]; D = p["sm"]; out = {}; f = {}; near = D < K["reach"]; filled = p["hole"] & near & (D > 0); k = np.isfinite(m["far"]); ok, flat, lz, lr, ci, cj = speaks(p, m["uv"], m["far"]); ok &= k
    f["held"] = hold(p, m["uv"][ok], lz[ok], lr[ok]); u, _, uz, ur, *_ = speaks(p, m["uv"], m["asis"]); u &= np.isfinite(m["asis"]); f["untouched"] = hold(p, m["uv"][u], uz[u], ur[u]); f["each"] = np.full((NY, NX), np.median(lr[ok]) if ok.sum() >= K["need"] else np.nan); f["one"] = np.full((NY, NX), one)
    o = p["other"]; f["other"] = np.full((NY, NX), np.nan)
    if o is not None:
        q = P[o]; n = q["marks"]; v, _, vz, vr, *_ = speaks(q, n["uv"], n["far"]); v &= np.isfinite(n["far"]); f["other"] = wholly(hold(q, n["uv"][v], vz[v], vr[v]), vr[v], K["need"])
    # N4: the photo's own raw cells under 10 ft in the marks' place, by the same guards
    y, x = np.nonzero((p["raw"] > 0) & (p["raw"] < K["near"]) & (D > 0)); ruv = np.stack([(x + .5) / NX * p["wide"], (y + .5) / NY * K["tall"]], 1); v, _, vz, vr, *_ = speaks(p, ruv, p["raw"][y, x]); f["near"] = wholly(hold(p, ruv[v], vz[v], vr[v]), vr[v], K["cells"])
    # V1: raw cells under 10 ft that lie under told marks (and under 20, told beside)
    r = p["raw"][cj, ci]; v = k & flat & (r > 0) & (r < 2 * K["near"]); out["v1"] = np.stack([m["far"][v] - r[v], r[v]], 1)
    # do the grids lie on the picture the right way round? V1's signed middle cannot say: a grid turned left for right errs to both sides alike
    out["lie"] = np.stack([[away(G, ci[k], cj[k], m["far"][k], *w) for w in LIES.values()] for G in (D, p["raw"])]).transpose(2, 0, 1)
    # K3: hold by half the marks, ask the other half, both ways; by what the cell is named
    ask = ok & filled[cj, ci]; H = [hold(p, m["uv"][ok & (m["half"] == h)], lz[ok & (m["half"] == h)], lr[ok & (m["half"] == h)]) for h in (True, False)]; fh = np.where(m["half"], H[1][cj, ci], H[0][cj, ci]); out["k3"] = np.stack([D[cj, ci][ask], m["far"][ask], fh[ask], p["lab"][cj, ci][ask], m["who"][ask], f["each"][0, 0] + 0 * fh[ask]], 1)
    out["class"] = np.array([[((p["lab"] == c) & filled).sum(), ((p["lab"] == c) & filled & np.isfinite(f["held"])).sum()] for c in CLASSES]); built = p["lab"] == 1; far = k & (D[cj, ci] > 0) & built[cj, ci]; out["behind"] = np.array([int((far & (lr > math.log(1 + K["off"]))).sum()), int(far.sum())])
    out["lr"] = lr[ok & filled[cj, ci] & built[cj, ci]]
    if not p["laid"]:
        return out
    R, s, C = p["Rm"], p["size"], p["Cm"]; d = p["rays"] = grid_rays(p) @ R.T; Cn, Rn = C + R @ (p["R"] @ (m["C"] - p["C"])) * s, R @ (p["R"] @ m["R"].T)      # (the mended camera, carried to the map by this photo's own placing)
    for name, g, Z in (("cells", filled & built, D), ("raw", (p["raw"] > 0) & (p["raw"] < K["reach"]) & built, p["raw"])):
        y, x = np.nonzero(g); dd = d[y, x]; w, u, side, a, b = meet(C, dd, walls); z = Z[y, x]; q = (w >= 0) & (np.abs(a - b * s * z) <= K["aside"]); y, x, dd = y[q], x[q], dd[q]; W = w[q]; V = [f[v][y, x] if name == "cells" else np.full(q.sum(), np.nan) for v in VARIANTS]
        an, bn = np.zeros(len(W)), np.zeros(len(W))
        if name == "cells" and len(W):
            dn = (p["rays"][y, x] @ R) @ Rn.T; N = np.array([v["n"] for v in walls])[W]; Q = np.array([v["q0"] for v in walls])[W]; an, bn = ((Cn[:2] - Q) * N).sum(1) * side[q], -(dn[:, :2] * N).sum(1) * side[q]
        out[name] = (np.stack([np.full(len(W), i), W, u[q], side[q], a[q], b[q] * s, z[q], an, bn * s, *V], 1).astype(np.float32), np.stack([x, y], 1).astype(np.int16))
    v = far & flat & filled[cj, ci]; w, u, side, a, b = meet(C, d[cj[v], ci[v]], walls); q = (w >= 0) & (np.abs(a - b * s * D[cj, ci][v]) <= K["aside"]); out["own"] = np.stack([np.full(q.sum(), i), w[q], u[q], side[q], a[q], b[q] * s, D[cj, ci][v][q], m["far"][v][q], m["who"][v][q]], 1); return out


# ---------------------------------------------------------------- what the numbers say

COLS = ("photo", "wall", "x", "side", "a", "b", "z", "an", "bn", *VARIANTS)


def middles(T, wall, x, side, t, off, K=KNOBS):
    """Rows of cells with a list of offsets (ft) -> every look at a piece of wall: its number (the piece's times a million, and the spell's), its cells, its middle time, and by each offset list where its middle stands (in, to one side or the other)"""
    n = np.maximum(1, np.round(T["L"][wall] / K["tile"])); tile = np.minimum(n - 1, np.floor(x / T["L"][wall] * n)).astype(int); spell = np.floor(t / K["look"]).astype(int); key = ((np.asarray(wall, np.int64) * 2 + (side > 0)) * 64 + tile) * 1000000 + spell; u, i, c = np.unique(key, return_inverse=True, return_counts=True); tm = np.bincount(i, t) / c; M = []
    for o in off:
        s = np.lexsort((o, i)); e = np.cumsum(c) - c; M.append(12 * .5 * (o[s][e + (c - 1) // 2] + o[s][e + c // 2]))
    return u, c, tm, M


def paired(u, c, tm, least, K=KNOBS):
    """Looks of `least` cells or more at the same piece of wall, 10 s apart or more, two and two -> which looks"""
    A, B = [], []; g = np.flatnonzero(c >= least); grp = u[g] // 1000000
    for q in np.unique(grp):
        a = g[grp == q]; r, s = np.triu_indices(len(a), 1); k = np.abs(tm[a[r]] - tm[a[s]]) >= K["apart"]; A.append(a[r[k]]); B.append(a[s[k]])
    return (np.concatenate(A), np.concatenate(B)) if A else (np.zeros(0, int),) * 2


def looks(T, wall, x, side, t, off, least, K=KNOBS):
    """Rows of cells with a list of offsets (ft) -> pairs of looks at one piece of wall 10 s apart or more: for each offset list how far apart the two looks' middles stand (in), and each pair's wall"""
    u, c, tm, M = middles(T, wall, x, side, t, off, K); a, b = paired(u, c, tm, least, K); return np.stack([np.abs(m[a] - m[b]) for m in M]), u[a] // 128000000


def word_of(x, bar, enough, yet=True):
    return NONE if not enough or not np.isfinite(x) else KILLS if x > bar[1] else GO if x <= bar[0] and yet else BETWEEN


ratio = lambda a, b: float(a / b) if b > 0 else math.nan  # noqa: E731


def gathered(R, P, walls):
    """The photos' rows in one"""
    T = dict(L=np.array([w["L"] for w in walls]) if walls else np.zeros(0), t=np.array([p["t"] for p in P])); O = {}
    for name in ("cells", "raw"):
        g = [r[name] for r in R if name in r]; A = np.concatenate([x[0] for x in g]) if g else np.zeros((0, len(COLS)), np.float32); O[name] = {c: A[:, i] for i, c in enumerate(COLS)} | dict(at=np.concatenate([x[1] for x in g]) if g else np.zeros((0, 2), np.int16)); O[name]["wall"] = O[name]["wall"].astype(int); O[name]["photo"] = O[name]["photo"].astype(int)
    O["own"] = np.concatenate([r["own"] for r in R if "own" in r] or [np.zeros((0, 9))]); O["k3"] = np.concatenate([r["k3"] for r in R] or [np.zeros((0, 6))]); O["v1"] = np.concatenate([r["v1"] for r in R] or [np.zeros((0, 2))]); O["lie"] = np.concatenate([r["lie"] for r in R] or [np.zeros((0, 2, len(LIES)))]); O["class"] = np.sum([r["class"] for r in R], 0); O["behind"] = np.sum([r["behind"] for r in R], 0); return T, O


def gains(T, Q, k, least, K=KNOBS):
    """K2's answer on the cells k by each variant that has a word there: {name: (before, after, pairs, walls, after by the hold on the same cells)}, mean in"""
    out = {}; was = Q["a"] - Q["b"] * Q["z"]; at = lambda f: Q["a"] - Q["b"] * Q["z"] * np.exp(f)  # noqa: E731
    for v in (*VARIANTS, "mended"):
        f = Q["held"] if v == "mended" else Q[v]; j = k & np.isfinite(f); now = Q["an"] - Q["bn"] * Q["z"] * np.exp(f) if v == "mended" else at(f); D, w = looks(T, Q["wall"][j], Q["x"][j], Q["side"][j], T["t"][Q["photo"][j]], [was[j], now[j], at(Q["held"])[j]], least); m = D.mean(1) if D.shape[1] else np.full(3, math.nan); out[v] = dict(was=float(m[0]), now=float(m[1]), held=float(m[2]), pairs=int(D.shape[1]), walls=len(np.unique(w)), D=D, who=w)
    return out


def drawn(per, seed=0):
    """per: [(before, after)] a wall, the 80 in 100 of walls drawn with replacement -> the share after / before of each of 100 draws"""
    r = np.random.default_rng(seed); n = len(per); return np.array([ratio(pct(np.concatenate([per[i][1] for i in q]), 80), pct(np.concatenate([per[i][0] for i in q]), 80)) for q in r.integers(0, n, (BARS["draws"][0], n))]) if n else np.zeros(0)


def share_of(x, true):
    """How much of the true gain another way makes: both against the same cells as they were"""
    return ratio(1 - x, 1 - true) if np.isfinite(x) and true < 1 else math.nan


def lying(O):
    """Marks nearer than 20 ft against the filled and the raw grid. Of those for which the grid laid on the picture a wrong way would say a distance over 10% another: how many, and what share stands nearer to the grid as it is -> [{way: (marks, share)}], and whether a grid sides with being turned over. (By the middles alone a wall seen head on fits either way)"""
    out = []
    for g in (0, 1):
        L = O["lie"][:, g]; d = {}
        for q, name in enumerate(LIES):
            k = np.abs(L[:, 0] - L[:, q]) > .1; d[name] = (int(k.sum()), 100 * ratio((np.abs(L[k, 0]) < np.abs(L[k, q])).sum(), k.sum()))
        d.pop("as they are"); out.append(d)
    return out, any(d[w][0] >= 300 and d[w][1] < 45 for d in out for w in ("turned left for right", "upside down"))


def by_itself(T, O, P, count, say=say):
    """V1, V2, K1 to K3 and the nulls that need no twin. -> dict"""
    B, K, Q = BARS, KNOBS, O["cells"]; A = {}; v, v2 = (O["v1"][q] for q in (O["v1"][:, 1] < K["near"], O["v1"][:, 1] >= K["near"])); A["V1"] = dict(off=12 * pct(np.abs(v[:, 0]), 50), lean=12 * pct(v[:, 0], 50), share=100 * pct(v[:, 0] / v[:, 1], 50) if len(v) else math.nan, n=len(v)); A["V2"] = sum(p["laid"] for p in P); A["lie"], wrong = lying(O); A["void"] = [s for s, bad in (("the middle difference is over 3 in", abs(A["V1"]["lean"]) > B["raw"][0]), ("too few raw cells under marks (that can be few marks as well as a broken tool: see K1)", len(v) < B["raw"][1]), ("too few photos with sound grids", A["V2"] < B["photos"]), ("the marks side with a depth grid turned over", wrong)) if bad]
    say(f"IS THE TOOL IN ORDER. V1: raw depth under 10 ft beneath told marks, {len(v):,} spots: the marks stand {r1(A['V1']['lean'])} in farther in the middle (must: 3.0 or less either way, {B['raw'][1]} spots), {r1(A['V1']['share'])}% of the distance (a lens 2% off is under 3 in at 10 ft: the inches cannot see it, this share can; in no rule); each by itself is {r1(A['V1']['off'])} in off; over raw depth 10 to 20 ft off, {len(v2):,} spots, {r1(100 * pct(v2[:, 0] / v2[:, 1], 50) if len(v2) else math.nan)}%. V2: {A['V2']} photos laid, with sound grids (must: {B['photos']}).{' VOID: ' + '; '.join(A['void']) + '.' if A['void'] else ' IN ORDER.'}")
    say("DO THE GRIDS LIE RIGHT ON THE PICTURES (V1's middle cannot see one turned over). Of the marks under 20 ft for which a grid laid wrong would say a distance over 10% another, the share that stands with the grid as it is (a tool in order: well over half; VOID: under 45% against either grid turned over, of 300 marks or more): " + "; ".join(f"{n} against it " + ", ".join(f"{w} {r1(x[1], 0)}% of {x[0]:,}" for w, x in d.items()) for n, d in zip(("FILLED", "RAW"), A["lie"])) + ".")
    z = count["null_astray"]; A["N1_all"], A["N1"] = ratio(count["null"], count["told"]), ratio(z, count["told"]); h = lambda x: f"{100 * x:.1f}%" if np.isfinite(x) else "-"  # noqa: E731
    say(f"THE MARKS: {count['three']:,} seen in three photos or more, {count['told']:,} of them told ({count['untouched']:,} with the cameras as the phone has them). N1, each photo given the camera of the photo two on ({r1(count['two_on'])} ft away in the middle): {z:,} told that stand over {100 * K['astray']:.0f}% of their distance from where the right cameras put them, {h(A['N1'])} (must: 10% or less); told in all {count['null']:,}, {h(A['N1_all'])} (on a steady walk the cameras two on are nearly right ones to each other, and the photos mend the rest: a mark that comes out at its right place is no chance).")
    held = np.isfinite(Q["held"]); n = np.bincount(Q["wall"][held], minlength=len(T["L"])); m = np.bincount(Q["wall"], minlength=len(T["L"])); w = int((n >= K["wall_cells"]).sum()); x = ratio(held.sum(), len(held)); A["K1"] = dict(share=x, walls=w, cells=len(held), word=NONE if not len(held) else KILLS if x < B["K1"][1] or w < B["K1"][3] else GO if x >= B["K1"][0] and w >= B["K1"][2] else BETWEEN)
    say(f"K1, REACH: {int(held.sum()):,} of {len(held):,} filled wall cells are held, {pc(held.sum(), len(held))}, on {w} walls with {K['wall_cells']} held cells or more (of {int((m > 0).sum())} looked at; {int((n >= np.maximum(1, B['K1'][0] * m)).sum() if len(m) else 0)} held over 35% of their own). Goes on: 35% on 8 walls; kills: under 20%, or under 6 walls. {A['K1']['word']}.")
    G = A["gains"] = gains(T, Q, held, K["cells"]); g = G["held"]; x = ratio(g["now"], g["was"]); enough = g["pairs"] >= B["pairs"][0] and g["walls"] >= B["pairs"][1]; A["K2"] = dict(ratio=x, was=g["was"], now=g["now"], pairs=g["pairs"], walls=g["walls"], word=word_of(x, B["K2"], enough)); per = [(g["D"][0][g["who"] == w], g["D"][1][g["who"] == w]) for w in np.unique(g["who"])]; r = np.random.default_rng(1); z = [ratio(np.concatenate([per[i][1] for i in q]).mean(), np.concatenate([per[i][0] for i in q]).mean()) for q in r.integers(0, len(per), (100, len(per)))] if per else []
    say(f"K2, THE WALK ALONE: {g['pairs']} pairs of looks 10 s apart or more at one 12 ft of wall, on {g['walls']} walls: {r1(g['was'])} in apart as it is, {r1(g['now'])} held: {r1(x, 2)} of it ({cuts(z, (5, 95), 2)} over 100 draws of the walls). Goes on: 0.65 or less; kills: over 0.85; wants 30 pairs on 6 walls. {A['K2']['word']}.")
    f = gains(T, Q, held, K["cells"], dict(K, apart=40.))["held"]; D, w = g["D"], g["who"]; mine = [D[1][w == i].mean() / max(D[0][w == i].mean(), 1e-9) for i in np.unique(w)]; A["K2_far"] = {q: f[q] for q in ("was", "now", "pairs", "walls")}
    say(f"K2 TAKEN APART, in no rule: looks 40 s apart or more, which share no photo and no mark: {f['pairs']} pairs on {f['walls']} walls, {r1(f['was'])} -> {r1(f['now'])} in, {r1(ratio(f['now'], f['was']), 2)} of it (looks nearer in time may hang on the same marks and agree though these are wrong; looks farther apart have the walk's own wander in them, which no hold mends). Wall by wall, each counted once: the middle wall {r1(pct(mine, 50), 2)} of it, better on {sum(x < 1 for x in mine)} of {len(mine)}.")
    k = O["k3"]; b = (k[:, 3] == 1) & np.isfinite(k[:, 2]); e0, e1 = (12 * np.abs(k[:, 0] * np.exp(f) - k[:, 1]) for f in (0., k[:, 2])); x = ratio(pct(e1[b], 80), pct(e0[b], 80)); spots = len(np.unique(k[b, 4])); A["K3"] = dict(ratio=x, was=pct(e0[b], 80), now=pct(e1[b], 80), marks=spots, word=word_of(x, B["K3"], spots >= B["spots"]))
    say(f"K3, MARKS LEFT OUT: {spots:,} marks asked at {int(b.sum()):,} spots, the hold made by the other half: off at 50 / 80%: {cuts(e0[b], (50, 80))} in as it is, {cuts(e1[b], (50, 80))} held: {r1(x, 2)} at 80. Goes on: 0.60 or less; kills: over 0.80; wants 1,000 marks. {A['K3']['word']}. (Marks of one photo share its camera's fault: this flatters.)")
    o = O["own"]; c = [o[:, 4] - o[:, 5] * o[:, i] for i in (6, 7)] if len(o) else [np.zeros(0)] * 2; D, w = looks(T, o[:, 1].astype(int), o[:, 2], o[:, 3], T["t"][o[:, 0].astype(int)], c, K["own"]) if len(o) else (np.zeros((2, 0)), np.zeros(0)); m = D.mean(1) if D.shape[1] else (math.nan,) * 2; A["own"] = dict(ratio=ratio(m[1], m[0]), was=float(m[0]), now=float(m[1]), pairs=D.shape[1], walls=len(np.unique(w)))
    say(f"THE MARKS AT THEIR OWN SPOTS: two looks' marks {r1(m[1])} in apart, the filled depth at the same spots {r1(m[0])}: {r1(A['own']['ratio'], 2)} ({D.shape[1]} pairs, {A['own']['walls']} walls). Over 0.85, with K2 or K3 killed, the photos cannot place a wall.")
    A["N_K2"] = {v: share_of(ratio(G[v]["now"], G[v]["was"]), ratio(G[v]["held"], G[v]["was"])) for v in VARIANTS[1:]}; say("THE NULLS BY THE WALK ALONE (K2's pairs, each on the held cells it has a word for; was -> it | the hold): " + "; ".join(f"{SAID[v]} {r1(G[v]['was'])} -> {r1(G[v]['now'])} | {r1(G[v]['held'])}, {G[v]['pairs']} pairs" for v in VARIANTS[1:]) + f"; the cells set down from the mended cameras {r1(G['mended']['was'])} -> {r1(G['mended']['now'])}. Of the hold's gain they make " + ", ".join(f"{SAID[v].split()[0] if v != 'each' else 'one a photo'} {r1(100 * A['N_K2'][v], 0)}%" for v in ("other", "one", "near", "each")) + "."); return A


def beside(T, O, count, feet, say=say):
    """Told, in no rule"""
    K, Q, R = KNOBS, O["cells"], O["raw"]; s = []; tell = lambda q, k, f=None: looks(T, q["wall"][k], q["x"][k], q["side"][k], T["t"][q["photo"][k]], [(q["a"] - q["b"] * q["z"])[k]] + ([] if f is None else [(q["a"] - q["b"] * q["z"] * np.exp(f))[k]]), K["cells"])[0]  # noqa: E731
    for lo, hi in ((0, 10), (10, 20), (20, 30)):
        g, e = (v["a"] / np.maximum(v["b"], 1e-6) for v in (Q, R)); k = (g >= lo) & (g < hi); h = k & np.isfinite(Q["held"]); D = tell(Q, h, Q["held"]); r = (e >= lo) & (e < hi); E, F = tell(R, r), tell(Q, k); m = lambda v: r1(v.mean()) if v.size else "-"; s.append(f"{lo} to {hi} ft: {pc(h.sum(), k.sum())} of {int(k.sum()):,} held, looks {m(D[0])} -> {m(D[1])} in apart; all its raw cells' looks {m(E[0])}, all its filled {m(F[0])}")  # noqa: E731
    say("TOLD, IN NO RULE. By how far the wall's line is along the sight: " + "; ".join(s) + "."); k = O["k3"]; s = []
    for i, (c, name) in enumerate(CLASSES.items()):
        b = (k[:, 3] == c) & np.isfinite(k[:, 2]); e = [12 * pct(np.abs(k[b, 0] * np.exp(f) - k[b, 1]), 80) for f in (0., k[b, 2])]; n = O["class"][i]; s.append(f"{name} {pc(n[1], n[0])} of {int(n[0]):,}, {r1(e[0])} -> {r1(e[1])}")
    say("By what the cell is named, filled cells held and the marks left out at 80, in: " + "; ".join(s) + f". A fence's repeats can be matched one over all along and still agree: its figures count for nothing. Told marks over 35% behind the filled depth in a building's cells (a window's mirror, or a wall set too near): {pc(*O['behind'])} of {int(O['behind'][1]):,}. Feet of wall with three told marks within 2 ft of its line: {feet}.")


def feet_of(T, O):
    o = O["own"]; k = np.abs(o[:, 4] - o[:, 5] * o[:, 7]) < 2 if len(o) else np.zeros(0, bool); q = np.unique(np.c_[o[k, 1], o[k, 3], np.floor(o[k, 2]), o[k, 8]], axis=0); return int((np.unique(q[:, :3], axis=0, return_counts=True)[1] >= 3).sum()) if len(q) else 0


def by_the_twin(P, O, twin, A, say=say):
    """K4, read last: the same cells off the clean wall their sight line meets"""
    from tune_clean import Clean
    B, K, Q = BARS, KNOBS, O["cells"]; J = json.load(open(twin[1])); M = np.array(J["M"], float).reshape(4, 4); I = np.linalg.inv(M); size = float(np.cbrt(np.linalg.det(M[:3, :3]))); assert J.get("ok") is not False and .5 < size < 2, "the twin's placing says of itself that it is not to be trusted"; T = Clean(twin[0])
    dirs, eye = np.zeros((len(Q["photo"]), 3)), np.zeros((len(Q["photo"]), 3))
    for i in np.unique(Q["photo"]):
        k = Q["photo"] == i; d = grid_rays(P[i]) @ P[i]["Rm"].T; dirs[k] = d[Q["at"][k, 1], Q["at"][k, 0]] * P[i]["size"]; eye[k] = P[i]["Cm"]
    d, o = dirs / FT @ I[:3, :3].T, eye / FT @ I[:3, :3].T + I[:3, 3]; H = T.wall_hits(o, d); ok = H["ok"]
    off = lambda z: 12 * FT * size * T.wall_error(H["face"][ok], H["cell"][ok], o[ok] + d[ok] * z[ok][:, None])  # noqa: E731
    z = Q["z"].astype(float); E = {"was": off(z)} | {v: np.abs(off(z * np.exp(np.nan_to_num(Q[v].astype(float))))) for v in VARIANTS}; lean = E["was"]; E["was"] = np.abs(lean); f = H["face"][ok]; h = np.isfinite(Q["held"][ok]) & ((E["was"] <= 12 * K["twin"]) | (E["held"] <= 12 * K["twin"])); w = np.unique(f[h]); per = [(E["was"][h & (f == i)], E["held"][h & (f == i)]) for i in w]; r = ratio(pct(E["held"][h], 80), pct(E["was"][h], 80)); near = pct(E["held"][h], 50) <= pct(E["was"][h], 50); draws = drawn(per); under = int((draws < 1).sum()); yet = near and under >= B["draws"][1]
    A["K4"] = dict(ratio=r, cells=int(h.sum()), walls=len(w), was=[pct(E["was"][h], q) for q in (50, 80)], now=[pct(E["held"][h], q) for q in (50, 80)], draws=under, word=word_of(r, B["K4"], h.sum() >= B["cells"][0] and len(w) >= B["cells"][1], yet))
    say(f"K4, THE TWIN, read last: {int(h.sum()):,} held cells on {len(w)} clean walls, off it at 50 / 80%: {cuts(E['was'][h], (50, 80))} in as they are, {cuts(E['held'][h], (50, 80))} held: {r1(r, 2)} at 80; under 1 in {under} of 100 draws of the walls. Goes on: 0.75 or less, no farther at 50, under 1 in 95; kills: over 0.90; wants 2,000 cells on 8 walls. {A['K4']['word']}. (The walk's own place on the map is in both alike: that draws the share toward 1, so a pass is worth more and a kill less.)")
    u = [lean[h], off(z * np.exp(np.nan_to_num(Q["held"].astype(float))))[h]]; fh = f[h]; u = [np.concatenate([np.abs(x[fh == i] - np.median(x[fh == i])) for i in w] or [np.zeros(0)]) for x in u]; A["K4"]["middles_out"] = [pct(x, 80) for x in u]
    say(f"K4 WITH EACH WALL'S OWN MIDDLE TAKEN OUT OF BOTH, in no rule (so the walk's place, and any one error of a whole wall, is not in it: how thick the walls are): at 80 {r1(pct(u[0], 80))} -> {r1(pct(u[1], 80))} in, {r1(ratio(pct(u[1], 80), pct(u[0], 80)), 2)} of it.")
    s = []; A["N_K4"] = {}; tk = Q["photo"][ok]
    for v in VARIANTS[1:]:
        j = h & np.isfinite(Q[v][ok]); a = [pct(E[e][j], 80) for e in ("was", v, "held")]; A["N_K4"][v] = share_of(ratio(a[1], a[0]), ratio(a[2], a[0])); s.append(f"{SAID[v]} {r1(a[0])} -> {r1(a[1])} | {r1(a[2])} on {int(j.sum()):,}, {r1(100 * A['N_K4'][v], 0)}% of the gain")
    say("THE NULLS BY THE TWIN, at 80, each on the held cells it has a word for (was -> it | the hold): " + "; ".join(s) + "."); near_ = lambda q, k: cuts(q[k], (50, 80)); s = []  # noqa: E731
    any_ = h | (E["was"] <= 12 * K["twin"])
    for lo, hi in ((0, 10), (10, 20), (20, 30)):
        g = H["t"][ok]; b = (g >= lo) & (g < hi); s.append(f"{lo} to {hi} ft: held cells {near_(E['was'], h & b)} -> {near_(E['held'], h & b)}, cells not held {near_(E['was'], b & ~h & (E['was'] <= 12 * K['twin']))}")
    say("Beside it, in no rule, off the clean wall at 50 / 80%, in: " + "; ".join(s) + f". Which way, as they are: {r1(pct(lean[h], 50))} (+ before the wall). {len(np.unique(tk[h]))} photos in it. ALL the filled wall cells together, those held as held and the rest as they are: {near_(E['was'], any_)} -> {near_(np.where(h, E['held'], E['was']), any_)}."); return A


def verdict(A):
    """docs/TWIN-TUNING.md 6.116 (5), the plan's own table -> what follows, in its words"""
    B = BARS; w = {k: A.get(k, {}).get("word", NONE) for k in ("K1", "K2", "K3", "K4")}; over = lambda v, bar: [q for q in (A["N_K2"].get(v, math.nan), A.get("N_K4", {}).get(v, math.nan)) if np.isfinite(q) and q >= bar]  # noqa: E731
    if A["void"]:
        return "VOID", "mend the tool, same marks, once"
    if not A["N1"] <= B["N1"]:
        return "AS VOID", "N1 leaves over a tenth: the told rule lets chance through; mend the tool, same marks, once"
    if KILLS in (w["K2"], w["K3"]):
        return ("CLOSED TOGETHER", "the photos cannot place a wall with these cameras: this way, the sheet and the learnt model are closed for walks like these") if not A["own"]["ratio"] <= B["own"] else ("STEP 3, ONCE", "the marks are good at their own spots, the held depth is not: the filled depth's shape inside a photo is bad")
    if w["K1"] == KILLS:
        return "CLOSED FOR REACH", "this way and the sheet; step 3 may be asked once, for it does not hang on marks on the wall"
    if w["K4"] == KILLS:
        return "NOTHING IS BUILT", "the photos agree with each other and not with the twin: the lens and the trim are looked at first" if w["K2"] == w["K3"] == GO else "the twin says no, and the photos do not clearly agree with each other either"
    if NONE in w.values():
        return "CLOSED FOR REACH", f"{', '.join(k for k, v in w.items() if v == NONE)} not told: too little of it; step 3 may be asked once"
    if over("other", B["N2"]) or over("one", B["N3"]):
        return "CLOSED", "a null wins too much: the gain is not the marks'" + ("; one number for the whole walk does as much" if over("one", B["N3"]) else "")
    if len(over("near", B["N4"])) == 2:
        return "STEP 2, WITHOUT PHOTOS", "the photo's own near raw cells do as well"
    b = [k for k, v in w.items() if v == BETWEEN]
    return ("STEP 2", "all four go on, the nulls hold") if not b else ("THE SECOND WALK, ONCE", f"{b[0]} between, none kills: the walk kept unread, same marks") if len(b) == 1 else ("CLOSED", f"{' and '.join(b)} between: more than the one the table allows")


def answers(P, walls, jobs=4):
    """P: photos with their told marks, grids, names and places; walls: the map's, in ft -> every photo's rows in one, and the one stretch for the whole walk (log)"""
    K = KNOBS; kernels(); r = np.random.default_rng(7); t = np.array([p["t"] for p in P]); rich = np.array([np.isfinite(p["marks"]["far"]).sum() >= 10 for p in P]); part = np.array([p["part"] for p in P])
    for i, p in enumerate(P):
        o = np.flatnonzero(rich & (np.abs(t - t[i]) <= K["within"]) & (part == part[i]) & (np.arange(len(P)) != i)); p["other"] = int(r.choice(o)) if len(o) else None
    L = np.concatenate([(lambda g: g[3][g[0] & np.isfinite(p["marks"]["far"]) & p["hole"][g[5], g[4]] & (p["lab"][g[5], g[4]] == 1)])(speaks(p, p["marks"]["uv"], p["marks"]["far"])) for p in P]); one = float(np.median(L)) if len(L) else math.nan; _G.update(P=P, walls=walls, one=one)
    if jobs > 1:
        with mp.get_context("fork").Pool(jobs) as X:
            R = X.map(photo, range(len(P)), chunksize=8)
    else:
        R = [photo(i) for i in range(len(P))]
    return *gathered(R, P, walls), one


def judge(P, walls, count, twin=None, jobs=4, clock=lambda: "", say=say):
    """-> the answers, and the word"""
    T, O, one = answers(P, walls, jobs); A = by_itself(T, O, P, count, say); A["one"] = math.exp(one) if np.isfinite(one) else None; A["feet"] = feet_of(T, O); beside(T, O, count, A["feet"], say); say(f"One stretch for the whole walk would be {r1(A['one'], 3) if A['one'] else '-'}. {clock()} ALL OF THIS WAS SAID BEFORE THE TWIN WAS OPENED.")
    if twin:
        by_the_twin(P, O, twin, A, say)
    else:
        A["K4"] = dict(word=NONE); A["N_K4"] = {}; say("K4: no twin was given. NOT TOLD.")
    A["verdict"], why = verdict(A); say(f"THE WORD (docs/TWIN-TUNING.md 6.116 (5)): K1 {A['K1']['word']}, K2 {A['K2']['word']}, K3 {A['K3']['word']}, K4 {A['K4']['word']} -> {A['verdict']}: {why}."); [g.pop("D") is None or g.pop("who") for g in A["gains"].values()]; return A


# ---------------------------------------------------------------- step 0 of docs/TWIN-TUNING.md 6.118: what a learned depth from several photos COULD reach, and what that could buy. No model is run, nothing is made

COULD = dict(                                       # 6.118 (3), (4): none of it moves after the run
    window=4, every=2, marks=10, photos=2,          # b. photos a window, a new one every so many; a window has a scale with so many told marks of its half, in so many photos
    part=.7, likely=.02, best=.01, errors=(0., .02, .04, .06, .08), draws=20,      # c. the likely case: so much of what could be asked, drawn by whole photos, and its error, a share of its distance; drawings
    haze=(6., 36., 60.), cube=.0762,                # in off the clean wall, its middle taken out: haze, and beside it what stands farther; m: one dot a cube, as the map keeps them
    reach=.5, buy=.8, six=.9,                       # under this much reach, or over this much of today's haze: closed; the six walks together
    newest="1798666624082", kept="1798409126535", again=dict(cells=488208, walls=43, K1=24))      # wm4's numbers of the newest walk, which must come out again; the walk kept unread, not even counted
OLDER = ("1796846156385", "1796674435810", "1796506957481", "1796332044737", "1796247961444")      # the five older walks of 6.119 (6)
BANDS = ((0, 10), (10, 20), (20, 30))


def windows4(S):
    """The trial's windows: 4 photos after one another, a new one begun every second photo, none over a place where tracking was lost (an odd last photo of a stretch is in none) -> [photos], numbered as they lie. NOT windows(), which are the 20 s the cameras are mended in"""
    out = []
    for s in np.unique(S["part"][S["seen"]]):
        k = np.flatnonzero((S["part"] == s) & S["seen"]); k = k[np.argsort(S["t"][k], kind="stable")]; out += [k[i:i + COULD["window"]] for i in range(0, len(k) - COULD["window"] + 1, COULD["every"])]
    return out


def scaled(W, by):
    """-> which half of the marks each window takes (two windows the one, the next two the other), whether it has marks of it enough for a scale, and how many would if one mark seen in several of its photos counted once"""
    half = np.arange(len(W)) // 2 % 2; ok, once = np.zeros(len(W), bool), 0
    for w, k in enumerate(W):
        m = [by[p]["who"][np.isfinite(by[p]["far"]) & (by[p]["half"] == (half[w] == 0))] for p in k.tolist() if p in by]; m = [v for v in m if len(v)]; ok[w] = sum(map(len, m)) >= COULD["marks"] and len(m) >= COULD["photos"]; once += bool(ok[w]) and len(np.unique(np.concatenate(m))) >= COULD["marks"]
    return half, ok, once


def witnessed(i):
    """One photo: which of its filled wall cells could be asked -> (their rows, could be asked, the same where the witness stands on the cell's side of the wall and under 30 ft off, 0 no window of it has a scale / 1 no window that could bear it out has one / 2 both have). By the phone's own cameras, as the trial would: so a witness is looked for in the same stretch of tracking alone"""
    P, S, Q, W, half, ok, walls = (_G[k] for k in ("P", "S", "Q", "W4", "half4", "ok4", "walls")); p, me = P[i], P[i]["row"]; r = np.flatnonzero(Q["photo"] == i); ask, same_ = np.zeros(len(r), bool), np.zeros(len(r), bool); mine = [w for w in range(len(W)) if ok[w] and me in W[w]]; J = set()
    for w in mine:
        J |= {int(q) for u in range(len(W)) if ok[u] and half[u] != half[w] and S["part"][W[u][0]] == S["part"][me] and not set(W[u].tolist()) & set(W[w].tolist()) for q in W[u]}
    if not len(r) or not J:
        return r, ask, same_, int(bool(mine))
    J = np.array(sorted(J, key=lambda q: (abs(S["t"][q] - S["t"][me]), q))); d = grid_rays(p)[Q["at"][r, 1], Q["at"][r, 0]] @ p["R"]; X = p["C"] + d * (Q["a"][r] / Q["b"][r]).astype(float)[:, None]; Cj = p["Cm"] + (S["C"][J] - p["C"]) @ p["R"].T @ p["Rm"].T * p["size"]; n, q0 = (np.array([w[k] for w in walls])[Q["wall"][r]] for k in ("n", "q0"))
    for b in range(0, len(J), 24):
        k = np.flatnonzero(~same_)
        if not len(k):
            break
        j = J[b:b + 24]; v = X[k][None] - S["C"][j][:, None]; c = np.einsum("nij,nkj->nki", S["R"][j], v); uv = project(c, S["L"][j][:, None]); g = (c[..., 2] > 1) & (uv[..., 0] > 0) & (uv[..., 0] < S["wide"][j][:, None]) & (uv[..., 1] > 0) & (uv[..., 1] < KNOBS["tall"]); ask[k] |= g.any(0)
        g &= (np.linalg.norm(v, axis=2) < KNOBS["reach"]) & (((Cj[b:b + 24, None, :2] - q0[k][None]) * n[k][None]).sum(2) * Q["side"][r[k]][None] > 0); same_[k] |= g.any(0)
    return r, ask, same_, 2


def could(P, by, S, walls, Q, jobs=1, say=say):
    """STEP 0 b: which filled wall cells COULD BE ASKED, by geometry and marks alone -> (a yes for every row of Q, the numbers)"""
    W = windows4(S); half, ok, once = scaled(W, by); _G.update(P=P, S=S, Q=Q, W4=W, half4=half, ok4=ok, walls=walls)
    if jobs > 1:
        with mp.get_context("fork").Pool(jobs) as X:
            R = X.map(witnessed, range(len(P)), chunksize=8)
    else:
        R = [witnessed(i) for i in range(len(P))]
    n = len(Q["photo"]); yes, near, why = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, int)
    for r, a, b, w in R:
        yes[r], near[r], why[r] = a, b, w
    g = Q["a"] / np.maximum(Q["b"], 1e-6); lone = len(S["t"]) - len(set(np.concatenate(W).tolist())) if W else len(S["t"]); A = dict(cells=n, could=int(yes.sum()), share=ratio(yes.sum(), n), same_side=ratio(near.sum(), n), windows=len(W), scaled=int(ok.sum()), scaled_once=int(once), in_no_window=int(lone), no_scale=int((why == 0).sum()), no_witness=int((why == 1).sum()))
    A["bands"] = {f"{lo} to {hi}": [int(((g >= lo) & (g < hi)).sum()), int((yes & (g >= lo) & (g < hi)).sum())] for lo, hi in BANDS}; m = np.bincount(Q["wall"], minlength=len(walls)); h = np.bincount(Q["wall"][yes], minlength=len(walls)); A["walls"] = {int(w): [int(m[w]), int(h[w])] for w in np.flatnonzero(m)}
    u, i = np.unique(np.c_[Q["wall"], Q["side"], np.floor(Q["x"])], axis=0, return_inverse=True) if n else (np.zeros((0, 3)), np.zeros(0, int)); i = np.asarray(i).ravel(); a, b = np.bincount(i, minlength=len(u)), np.bincount(i[yes], minlength=len(u)); A["feet"] = dict(looked=len(u), any=int((b > 0).sum()), half=int((2 * b >= a).sum()), by_wall={int(w): [int((u[:, 0] == w).sum()), int(((2 * b >= a) & (u[:, 0] == w)).sum())] for w in np.unique(u[:, 0])})
    say(f"STEP 0 b, THE WINDOWS: {len(W)} of {COULD['window']} photos begun every second one, {A['scaled']} with a scale ({COULD['marks']} told marks of their half, a mark counted in each photo that has it, in {COULD['photos']} photos or more; {once} if each mark is counted once); {lone} photos in no window.")
    say(f"STEP 0 b, REACH: {A['could']:,} of {n:,} filled wall cells could be asked, {pc(A['could'], n)}. By how far the wall's line is along the sight: " + "; ".join(f"{k} ft {pc(v[1], v[0])} of {v[0]:,}" for k, v in A["bands"].items()) + f". Why not: no window of the photo has a scale {pc(A['no_scale'], n)}, none that could bear it out has one {pc(A['no_witness'], n)}, no photo of such a one has the place in it {pc(n - A['could'] - A['no_scale'] - A['no_witness'], n)}. In no rule: {pc(near.sum(), n)} with a witness that stands on the same side of that wall, under 30 ft from it (the rule's words ask only that the place lies in the photo, be it through the house)." + (" THE TWO FALL ON EITHER SIDE OF 50%." if n and yes.sum() >= COULD["reach"] * n > near.sum() else ""))
    say(f"STEP 0 b, BY FEET OF WALL (a foot seen from both sides is two): {len(u)} looked at, {A['feet']['half']} ({pc(A['feet']['half'], len(u))}) with half or more of their filled cells within reach, {A['feet']['any']} ({pc(A['feet']['any'], len(u))}) with any; on {int((h >= KNOBS['wall_cells']).sum())} walls 100 cells or more within reach, of {len(A['walls'])} looked at."); return yes, A


def haze(e, g, n, mid=None):
    """THE HAZE COUNT (6.118 (2)), by its one home, tune_dots.haze_count: a wall cell's dot is asked as the map's are. e: in off the clean wall, a dot each; g: its wall, of n. Each wall's own middle is taken out (over its dots within 36 in) unless the middles are given -> by wall: dots within 60 in, 6 to 36 in off, 36 to 60 in off; the middles; what is left of e"""
    from tune_dots import haze_count
    O = haze_count(e, g, None if mid is None else dict(enumerate(mid.tolist()))); w = O["walls"]; B, m = np.zeros((3, n), int), np.zeros(n); B[:, w] = O["on"] + O["haze"] + O["far"], O["haze"], O["far"]; m[w] = list(O["middles"].values()); return B, m, O["left"]


def part_of(k, photo, r):
    """Seven in ten of these cells, drawn by whole photos -> which"""
    ph = np.unique(photo[k]); ph = ph[r.permutation(len(ph))]; c = np.cumsum(np.bincount(photo[k], minlength=int(photo.max(initial=0)) + 1)[ph]); return k & np.isin(photo, ph[: int(np.abs(c - COULD["part"] * c[-1]).argmin()) + 1] if len(ph) else ph)


def one_a_cube(G, z, order):
    """Cells set down at z (along their sight lines) and thinned as the map thins its dots, one a 3 in cube, the first of `order` in it -> which are kept, and how far off its clean wall every cell stands, in"""
    s = G["s0"] + z * G["dn"]; e = (s - np.clip(s, G["lo"], G["hi"])) * G["inch"]; v = np.floor((G["eye"] + G["dirs"] * z[:, None]) / COULD["cube"]).astype(np.int64) + (1 << 20); return order[np.unique(((v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2])[order], return_index=True)[1]], e


def drawing(j):
    """One drawing by lot -> {case: dots, haze, farther, feet of wall with a dot within 6 in}, and by wall today's haze and the likely case's. The same lot, photos and errors in every case, so that two cases differ by what sets them apart alone"""
    G = _G["buy"]; r = np.random.default_rng(1000 + j); n = len(G["z"]); nf = G["walls"]; lot = r.permutation(n); eps = r.normal(size=n); some = part_of(G["yes"], G["photo"], r)
    who = np.unique(G["photo"].astype(np.int64) * nf + G["face"], return_inverse=True)[1].ravel(); byphoto = r.normal(size=int(who.max(initial=0)) + 1)[who]; i = np.flatnonzero(some); a, b = (i[np.lexsort((r.random(len(i)), G["face"][i]))] for _ in (0, 1)); dealt = G["z"].copy(); dealt[a] = (G["s0"][b] + G["z"][b] * G["dn"][b] - G["s0"][a]) / G["dn"][a]
    at = lambda k, sd, e=eps, more=0.: np.where(k, G["t"] * np.maximum(1 + sd * e, .05) + more, G["z"]); L = COULD["likely"]; out = {}; tops = None  # noqa: E731

    def count(name, z, order=lot, mid=None):
        k, e = one_a_cube(G, z, order)
        for nm, m in ((name, None), (f"{name}_fixed" if name != "likely" else "fixed", mid)):
            if nm == name or m is not None:
                B, m, x = haze(e[k], G["face"][k], nf, m); out[nm] = [*B.sum(1).tolist(), len(np.unique(G["cell"][k][np.abs(x) <= COULD["haze"][0]]))]
                if nm == name:
                    first = B, m
        return first
    B0, tops = count("today", G["z"]); count("null", G["z"], r.permutation(n)); count("dealt", dealt); B1 = count("likely", at(some, L), mid=tops)[0]; count("best", at(G["yes"], COULD["best"]), mid=tops)
    for s in COULD["errors"]:
        if s != L:
            count(f"e{100 * s:.0f}", at(some, s), mid=tops)
    out["e2"], out["e2_fixed"] = out["likely"], out["fixed"]; count("own", at(some, L, more=tops[G["face"]] / G["inch"] / G["dn"])); count("photo", at(some, L, byphoto)); count("others", at(some | part_of(G["all"] & ~G["yes"], G["photo"], r), L)); return out, np.stack([B0[1], B1[1]]), np.abs(tops), int(some.sum())


def before_the_twin(P, Q, twin):
    """Cells (photo, at, z) by K4's way: the clean wall each one's sight line meets, and what it takes to say how far off it the cell stands at any distance -> that, of those that meet a wall that may judge, and which they are"""
    from tune_clean import Clean
    J = json.load(open(twin[1])); M = np.array(J["M"], float).reshape(4, 4); I = np.linalg.inv(M); size = float(np.cbrt(np.linalg.det(M[:3, :3]))); assert J.get("ok") is not False and .5 < size < 2, "the twin's placing says of itself that it is not to be trusted"; T = Clean(twin[0]); n = len(Q["photo"]); dirs, eye = np.zeros((n, 3)), np.zeros((n, 3))
    for i in np.unique(Q["photo"]):
        k = np.flatnonzero(Q["photo"] == i); d = grid_rays(P[i]) @ P[i]["Rm"].T; dirs[k] = d[Q["at"][k, 1], Q["at"][k, 0]] * P[i]["size"] / FT; eye[k] = P[i]["Cm"] / FT
    d, o = dirs @ I[:3, :3].T, eye @ I[:3, :3].T + I[:3, 3]; H = T.wall_hits(o, d); ok = np.flatnonzero(H["ok"]); f = H["face"][ok]; T.need("wall", f, "wall_place"); F, C = T.T["f"], T.T["c"]; N = F["normal"][f]
    return dict(photo=Q["photo"][ok].astype(int), face=f, cell=H["cell"][ok], t=H["t"][ok], z=Q["z"][ok].astype(float), s0=((o[ok] - F["centre"][f]) * N).sum(1), dn=(d[ok] * N).sum(1), lo=C["lo"][H["cell"][ok]], hi=C["hi"][H["cell"][ok]], eye=eye[ok], dirs=dirs[ok], inch=12 * FT * size, walls=len(F["nu"])), ok


def what_if(P, O, yes, twin, jobs=1, say=say):
    """STEP 0 c: the walk's own wall cells, raw and filled, each off the clean wall its sight line meets (K4's way), one dot a 3 in cube by lot. What would the haze count be if the cells that could be asked stood on the wall? -> the numbers"""
    Q = {k: np.concatenate([O["cells"][k], O["raw"][k]]) for k in ("photo", "z", "at", "a", "b")}; n = len(Q["photo"]); ask = np.r_[yes, np.zeros(n - len(yes), bool)]; G, ok = before_the_twin(P, Q, twin); f = G["face"]; G["yes"] = ask[ok]; _G["buy"] = G
    # A CELL IS SET ON THE CLEAN WALL ONLY WHERE THAT IS THE WALL IT LOOKS AT: where its sight line meets its own wall of the map over 5 ft (K4's) off the clean one, the twin lacks that wall and what was met stands behind it (or before). True depth would stand on its own wall and in no haze count, so such a cell is left as it is; the walls of the map say here which cells are moved, and drop none
    G["all"] = G["yes"]; G["yes"] = G["all"] & (np.abs(G["s0"] + (Q["a"][ok] / np.maximum(Q["b"][ok], 1e-6)).astype(float) * G["dn"]) * G["inch"] <= 12 * KNOBS["twin"]); other = int((G["all"] & ~G["yes"]).sum())
    if not len(ok):      # (none that could be asked is another thing: such a walk keeps its haze whole, and it counts so among the six)
        say("STEP 0 c: no wall cell looks at a clean wall. NOT TOLD."); return dict(cells=0, moved=0, other=0, ratio={})
    if jobs > 1:
        with mp.get_context("fork").Pool(jobs) as X:
            R = X.map(drawing, range(COULD["draws"]), chunksize=1)
    else:
        R = [drawing(j) for j in range(COULD["draws"])]
    V = {k: np.array([r[0][k] for r in R], float) for k in R[0][0]}; t = V["today"]
    with np.errstate(all="ignore"):
        rel = {k: v / t for k, v in V.items()}
    q = lambda k, c=1: float(np.median(rel[k][:, c])); s = lambda k, c=1: f"{r1(q(k, c), 2)}"; u = (G["s0"] + G["z"] * G["dn"]) * G["inch"]; A = dict(cells=len(ok), moved=int(G["yes"].sum()), other=other, raw=int((ok >= len(yes)).sum()), strayed=int((G["yes"] & (np.abs(u) > COULD["haze"][2])).sum()), walls=len(np.unique(f)), ratio={k: dict(haze=q(k), spread=float(np.std(rel[k][:, 1])), farther=q(k, 2), dots=q(k, 0), cover=q(k, 3)) for k in V if k != "today"}, today=dict(zip(("dots", "haze", "farther", "cover"), np.median(t, 0).tolist())), draws={k: V[k][:, :3].astype(int).tolist() for k in ("today", "likely", "fixed")}); B = np.median([r[1] for r in R], 0); A["by_wall"] = {int(w): B[:, w].tolist() for w in np.flatnonzero(B.sum(0))}; A["middles"] = [pct(np.median([r[2] for r in R], 0)[np.unique(f)], v) for v in (50, 80)]      # noqa: E731
    say(f"STEP 0 c, TODAY: {len(ok):,} wall cells ({A['raw']:,} raw) look at {A['walls']} clean walls; one a 3 in cube, {COULD['draws']} drawings: {A['today']['dots']:,.0f} dots within 60 in of their wall, its middle taken out, {A['today']['haze']:,.0f} of them 6 to 36 in off (THE HAZE COUNT), {A['today']['farther']:,.0f} at 36 to 60; the walls' middles themselves {r1(A['middles'][0])} / {r1(A['middles'][1])} in off at 50 / 80%. {A['moved']:,} of the cells could be asked and are set on the wall ({A['strayed']:,} of them stand over 5 ft off it today). {other:,} more that could be asked look at a wall of their own over 5 ft off the clean one met behind it or before it: left as they are.")
    say(f"STEP 0 c, THE LIKELY CASE ({100 * COULD['part']:.0f} in 100 of them, by whole photos, on the wall with an error of 2% of their distance): {s('likely')} of today's haze count ({r1(float(rel['likely'][:, 1].min()), 2)} to {r1(float(rel['likely'][:, 1].max()), 2)} over the drawings); 36 to 60 in off {s('likely', 2)}; all dots {s('likely', 0)}; feet of wall with a dot within 6 in {s('likely', 3)}. THE BEST CASE (all of them, 1%): {s('best')}; 36 to 60 {s('best', 2)}.")
    e = [f"e{100 * x:.0f}" for x in COULD["errors"]]; say("STEP 0 c, BY THE ERROR (the likely case's own cells): " + ", ".join(f"{k[1:]}% {s(k)}" for k in e) + f". THE NULLS: today against today by another lot {s('null')} (the drawings differ by {100 * A['ratio']['null']['spread']:.1f}%); today's own errors dealt out anew among the same wall's cells {s('dealt')} (over 1.00: what errors drawn cell by cell cost by themselves; real ones hang together, and fill fewer cubes).")
    say("STEP 0 c, BY THE ERROR, WITH TODAY'S MIDDLES HELD: " + ", ".join(f"{k[1:]}% {s(k + '_fixed')}" for k in e) + ". (Read in place of the line above, and for the likely case too, only if that one's order is upside down and this one's is not: settled before any run, 6.118 (4).)")
    say(f"STEP 0 c, TOLD BESIDE, in no rule. Each map's own middle is taken out of it, as the count is written; with TODAY's middle held for both: likely {s('fixed')}, best {s('best_fixed')}. The cells set on the wall where THIS WALK has it, not on the clean one: {s('own')}. One error a photo and wall, not one a cell: {s('photo')}. With the {other:,} cells of other walls set on the clean one all the same (wrong, and told for that): {s('others')}." + (" THESE FALL ON EITHER SIDE OF 0.80 WITH THE LIKELY CASE: the word below hangs on how it is laid out, not on the depth." if len({q(k) > COULD["buy"] for k in ("likely", "fixed", "own", "photo")}) > 1 else ""))
    A["order"], A["order_fixed"] = [], []
    for o, h, a, b in ((o, h, a, b) for o, h in (("order", ""), ("order_fixed", "_fixed")) for i, a in enumerate(e) for b in e[i + 1:]):
        x, y = V[a + h][:, 1], V[b + h][:, 1]; A[o] += [f"{a[1:]}% counts more haze than {b[1:]}%"] if np.median(x) - np.median(y) > max(x.std(), y.std()) else []
    _G.pop("buy"); return A


def word0(A):
    """6.118 (4)'s table for one walk -> (the word, why, whether the rule asks it of this walk alone)"""
    K = COULD; new = A["walk"] == K["newest"]; w = A["again"]; B = A["buy"]; up = B.get("order", []); A["read"] = "fixed" if up and not B.get("order_fixed", up) else "likely"      # (a wall of few true dots and much haze to one side has its middle IN the haze: then today's middles are held for both, and the order is asked of that)
    x, y = A["reach"]["share"], B["ratio"].get(A["read"], {}).get("haze", math.nan); A["void"] = [f"the count is no judge: {v}" for v in (up if A["read"] == "likely" else [])] + ([f"wm4's numbers do not come out again ({', '.join(f'{k} {w[k]:,} for {v:,}' for k, v in K['again'].items() if w[k] != v)})"] if new and w != K["again"] else [])
    A["words"] = dict(reach=NONE if not np.isfinite(x) else "CLOSED" if x < K["reach"] else GO, haze=NONE if not np.isfinite(y) else "CLOSED" if y > K["buy"] else GO); v = A["words"].values(); A["word"] = "VOID" if A["void"] else "CLOSED" if "CLOSED" in v else NONE if NONE in v else GO; return A["word"], new


def step0(P, by, S, walls, twin, walk, jobs=1, clock=lambda: "", say=say):
    """docs/TWIN-TUNING.md 6.118 (4) b and c for one walk -> the numbers and the word. Nothing here hangs on how many photos have sound grids (6.116's V2): it is said, no more"""
    T, O, _ = answers(P, walls, jobs); Q = O["cells"]; k1 = ratio(np.isfinite(Q["held"]).sum(), len(Q["held"])); A = dict(walk=walk, photos=len(S["t"]), laid=int(sum(p["laid"] for p in P)), again=dict(cells=len(Q["held"]), walls=len(walls), K1=int(round(100 * k1)) if np.isfinite(k1) else -1)); v = O["v1"][O["v1"][:, 1] < KNOBS["near"], 0]
    say(f"{clock()} STEP 0 OF 6.118, NO MODEL: IT CAN ONLY STOP. {len(Q['held']):,} filled wall cells, {len(walls)} walls, the hold of 6.116 reaches {pc(np.isfinite(Q['held']).sum(), len(Q['held']))}" + (" (must be 488,208, 43 and 24%)" if walk == COULD["newest"] else "") + f"; {A['laid']} photos laid with sound grids, in no rule here; raw depth under 10 ft beneath told marks {r1(12 * pct(v, 50))} in off them in the middle, {len(v):,} spots.")
    yes, A["reach"] = could(P, by, S, walls, Q, jobs, say); say(f"{clock()} THE TWIN IS OPENED ONLY NOW: the reach above was said without it."); A["buy"] = what_if(P, O, yes, twin, jobs, say); word, new = word0(A); w = A["words"]; by_ = "" if new else " (told: the rule asks this of the newest walk alone, of the older ones all together)"; y = A["buy"]["ratio"].get(A["read"], {}).get("haze", math.nan); held = "" if A["read"] == "likely" else f" READ WITH TODAY'S MIDDLES HELD: with each map's own, {'; '.join(A['buy']['order'])}."
    say(f"STEP 0 WORD, REACH: {w['reach']}. {100 * A['reach']['share']:.1f}% could be asked; under 50% closes.{by_}"); say(f"STEP 0 WORD, HAZE: {w['haze']}. The likely case leaves {r1(y, 3)} of today's count; over 0.80 closes.{by_}{held}")
    say(f"STEP 0 WORD, WALK {walk}: {word}. " + ("; ".join(A["void"]) + ": no word on the walls." if A["void"] else "" if word == NONE else "The older walks are asked next, all together (--could-pool)." if new and word == GO else "Step 3's right to try ends here; a later try needs a new walk and a new section." if new else "It counts in the six together, not by itself.")); return A


def pool0(files, say=say):
    """Several walks' step 0 put together BY THEIR WALL DOTS: all their haze dots in one count, the likely case's over today's, drawing by drawing -> the word of 6.118 (4)'s table"""
    K = COULD; A = [json.load(open(f)) for f in files]; ids = [a["walk"] for a in A]; assert len(set(ids)) == len(ids), "a walk named twice"; assert K["kept"] not in ids, "the walk kept unread is among them"; told_ = [a for a in A if a["buy"].get("draws")]; new = next((a for a in A if a["walk"] == K["newest"]), None)
    for a in sorted(A, key=lambda a: -int(a["walk"])):
        y = a["buy"]["ratio"].get("likely", {}); t = a["buy"].get("today", {}); say(f"  walk {a['walk']}: {100 * (a['reach']['share'] or 0):.0f}% of {a['reach']['cells']:,} filled wall cells could be asked; likely case {r1(y.get('haze'), 2)}, best {r1(a['buy']['ratio'].get('best', {}).get('haze'), 2)} of {t.get('haze', 0):,.0f} haze dots among {t.get('dots', 0):,.0f} ({r1(y.get('farther'), 2)} at 36 to 60 in). {a['word']}" + (f": {'; '.join(a['void'])}" if a["void"] else "") + ".")
    way = new.get("read", "likely") if new else "likely"; a, b = (np.array([w["buy"]["draws"][k] for w in told_], float).reshape(len(told_), -1, 3) for k in ("today", way)); O = dict(walks=ids); x = O["together"] = float(np.median(b[..., 1].sum(0) / np.maximum(a[..., 1].sum(0), 1))) if told_ else math.nan; w = a[..., 0].mean(1) if told_ else np.zeros(0); O["weighed"] = float((w * np.median(b[..., 1] / np.maximum(a[..., 1], 1), 1)).sum() / w.sum()) if told_ else math.nan; O["farther"] = float(np.median(b[..., 2].sum(0) / np.maximum(a[..., 2].sum(0), 1))) if told_ else math.nan
    by = {}
    for v in told_:
        for f, c in v["buy"]["by_wall"].items():
            by[f] = by.get(f, 0) + np.array(c)
    B = np.array(list(by.values())) if by else np.zeros((0, 2)); d = np.random.default_rng(1).multinomial(len(B), np.full(len(B), 1 / len(B)), 400) @ B if len(B) else np.zeros((0, 2)); void = [v["walk"] for v in A if v["void"]]; short = len(A) < 6 or len(told_) < len(A) or new is None
    O["word"] = "VOID" if void else "CLOSED" if new and new["word"] == "CLOSED" else NONE if short or not np.isfinite(x) else "NO MAP, THE PRINT ONCE" if x > K["six"] else "THE TRIAL, ONCE"
    say(f"THE WALKS TOGETHER, {len(told_)} of six, by their wall dots{'' if way == 'likely' else ' (with the middles of today held, as the newest walk is read)'}: the likely case leaves {r1(x, 3)} of today's haze count ({cuts(d[:, 1] / np.maximum(d[:, 0], 1), (5, 95), 2)} over 400 draws of the {len(B)} clean walls), 36 to 60 in off {r1(O['farther'], 2)}. Beside it, each walk's own answer weighed by how many wall dots it has: {r1(O['weighed'], 3)}" + (" (THE TWO FALL ON EITHER SIDE OF 0.90)" if (x > K["six"]) != (O["weighed"] > K["six"]) else "") + ".")
    say(f"STEP 0 WORD, THE SIX TOGETHER: {O['word']}. " + {"VOID": f"a check failed on {', '.join(void)}", "CLOSED": "the newest walk closes it", NONE: "six walks are asked, the newest among them, each with an answer", "NO MAP, THE PRINT ONCE": "over 0.90: no map of the lot is made, the print of (5) is run once for what it says of new walks"}.get(O["word"], "0.90 or less, and both hold on the newest walk: the trial of (5) to (8)") + "."); return O


# ---------------------------------------------------------------- the judge of docs/TWIN-TUNING.md 6.118 (5) and (6): one walk, once. The net has run before this (learnt_depth.py); here its files are only read

LEARNT = dict(                                      # 6.118 (5), (6): none of it moves after the run
    K1=(.35, 8), K2=(.85, 30, 6), K3=(.60, 1000), K4=(.90, 2000, 8), K6=(.80, 1.05, 95), K5=1.2,      # share, walls; of it, pairs, walls; of it, marks; of it, cells, walls; the haze, 36 to 60 in, draws under 1; times the best rival's fall
    apart=40., lost=.05, gate=.05,                  # K2, s; VOID: windows not written; rule 3 is no gate if it took out less
    beside=2,                                       # told only: a cell stands by a mark that many cells off at most
    sum="e01067dc1659613083d9145a9a2547ccdbe6ccbbf83c4fe7b3e8a4e2bdae78b5", code="3d835ec")
WAYS = dict(learnt="mdepth", sheet="msheet", one="mone", stretch="mstretch")      # what each photo's file of it ends in
RIVALS = dict(sheet="an upright sheet a window", one="one distance a window", stretch="one stretch a photo of the phone's depth")
HOLDS, FAILS = "HOLDS", "FAILS"
UNWRITTEN = ("another shape", "failed")      # learnt_depth.WHY's: such a window is silent for no reason the rule knows
LEFT = ("window", "photo", "track", "i", "j", "far", "net", "sheet", "one", "stretch")      # learnt-left.npz's columns
OWN, HELD = "each map's own middles taken out", "today's middles held for both"


def read_learnt(folder, names, S, P):
    """What learnt_depth.py wrote for the walk (its head says the files): each photo's grids, mm along the ray, 0 none; learnt.json, its windows and what each rule left; learnt-left.npz, every told mark a window was not given and what that window by itself has at its cell. names: each photo's file name without its end, by row
    -> dict(J, W: windows4's, half, scale by window (nan: silent, or not written), alone: the one the net's own guess of the cameras asks (told only), M: by way the grids of P in ft (None: no file of it), `near` among them: the net's where photos close in time alone bear it out (told only), files: how many, left: the rows of the npz with the real mark's number in its third, or None; rest: by row the net's depth before the rule of trust, void)"""
    J = json.load(open(os.path.join(folder, "learnt.json"))); W = windows4(S); half = np.arange(len(W)) // 2 % 2; w = {int(v["window"]): v for v in J.get("windows") or []}; scale, alone = np.full((2, len(W)), np.nan); gone, other = 0, 0; ft = lambda g: g[0] / 1000 * FT  # noqa: E731
    for n, k in enumerate(W):
        v = w.get(n)
        if v is None or v.get("scale") is None and v.get("why") in (None, "", *UNWRITTEN):
            gone += 1; continue
        other += [int(q) for q in v["photos"]] != k.tolist() or int(v["half"]) != half[n]; scale[n], alone[n] = (math.nan if v.get(k_) is None else v[k_] for k_ in ("scale", "alone"))
    M, many, rest, at = {}, {}, {}, [[] for _ in names]
    for v, end in (*WAYS.items(), ("near", "mnear")):
        g = [grid(os.path.join(folder, f"{names[p['row']]}.{end}")) for p in P]; many[v] = sum(a is not None for a in g); M[v] = np.stack([ft(a) if a is not None else np.zeros((NY, NX), np.float32) for a in g]).astype(np.float32) if many[v] else None
    for n, k in enumerate(W):
        [at[q].append(n) for q in k.tolist()]
    for r, name in enumerate(names):
        g = grid(os.path.join(folder, f"{name}.mall")); rest[r] = ft(g) if g else None
    z = os.path.join(folder, "learnt-left.npz"); left = None
    if os.path.exists(z):
        with np.load(z) as q:
            assert q["columns"].tolist() == list(LEFT), "the marks a window was not given come in columns this does not know"; left = q["rows"].astype(float); left[:, 2] = q["track"]
    t = J.get("stop"); s, c = str(J.get("sum") or ""), str(J.get("commit") or ""); void = [v for v, bad in (("a dry run, no net was asked" if J.get("dry") else "the sum of the weights is not the rule's", s != LEARNT["sum"]), ("the net's code is not of the commit the rule names", not c.startswith(LEARNT["code"])), (f"{gone:,} of {len(W):,} windows not written, over 5%", gone > LEARNT["lost"] * len(W) and not t), (f"{other:,} windows are of other photos or another half than the rule's", other > 0), ("its photos are not this walk's here", J.get("photos") != list(names)), ("no file of the net's depth is there", not many["learnt"] and not t), ("its marks not given are not there", left is None and not t)) if bad]
    return dict(J=J, W=W, half=half, scale=scale, alone=alone, gone=gone, at=at, M=M, files=many, left=left, rest=rest, void=void)


def with_learnt(folder, W, S, P, by):
    """The same with the halves made whole first, as the net's side had them, and the photos whose filled depth could not be shown to be right: (row, marks, width, the grid in ft)"""
    halves = whole(by); names = [os.path.basename(j[0]).rsplit(".", 1)[0] for j in W["jobs"]]; X = read_learnt(folder, names, S, P); X["halves"] = halves; asked = {p["row"] for p in P}; X["wrong"] = []
    for i, (_, stem, left, *_) in enumerate(W["jobs"]):
        g = grid(f"{stem}.sdepth") if stem and "sdepth" in left and i not in asked and i in by else None
        if g:
            X["wrong"].append((i, by[i], int(S["wide"][i]), g[0] / 1000 * FT))
    return X


def halves_alike(by, X):
    """Are the marks the net's side calls not given to a window of the other half HERE too, and were no more given than there are? -> how many are not, how many windows say more"""
    h = {}
    for m in by.values():
        h.update(zip(np.asarray(m.get("track", m["who"])).tolist(), m["half"].tolist()))
    L = X["left"] if X["left"] is not None else np.zeros((0, len(LEFT))); bad = sum(h.get(int(t)) != (X["half"][int(n)] == 1) for n, t in zip(L[:, 0], L[:, 2])); many = 0      # (a window of half 0 is given the marks whose half is True: scaled())
    for v in X["J"].get("windows") or []:
        n = int(v["window"]); many += 0 <= n < len(X["W"]) and int(v["marks"]) != sum(int((np.isfinite(by[q]["far"]) & (by[q]["half"] == (X["half"][n] == 0))).sum()) for q in X["W"][n].tolist() if q in by)
    return bad, many


def pairs40(T, Q, k, m=None, K=KNOBS):
    """K2: the cells k as they are, and set at m ft (a figure a cell) -> looks() 40 s apart or more"""
    o = [(Q["a"] - Q["b"] * Q["z"])[k]] + ([] if m is None else [(Q["a"] - Q["b"] * m)[k]]); return looks(T, Q["wall"][k], Q["x"][k], Q["side"][k], T["t"][Q["photo"][k]], o, K["cells"], dict(K, apart=LEARNT["apart"]))


def not_given(P, X):
    """K3's rows, window by window: the told marks a window was not given, where its own trusted depth takes a filled cell of a building's place -> filled ft, the mark's, the net's, the rivals', which real mark, the window, whether 6.116's K3 would ask it, told only (one surface round it by the FILLED depth, within 35% of it). A way's figure is nan where it is not trusted"""
    L, K = X["left"], KNOBS; out = []
    for p in P:
        r = L[L[:, 1] == p["row"]] if L is not None else []
        if len(r):
            i, j = r[:, 3].astype(int), r[:, 4].astype(int); ok = speaks(p, np.stack([(i + .5) / NX * p["wide"], (j + .5) / NY * K["tall"]], 1), r[:, 5])[0]; z = p["sm"][j, i]; q = p["hole"][j, i] & (z > 0) & (z < K["reach"]) & (p["lab"][j, i] == 1); out.append(np.c_[z, r[:, 5:], r[:, 2], r[:, 0], ok][q])
    return np.concatenate(out) if out else np.zeros((0, 9))


def outside(p, a, walls, K=KNOBS):
    """Trusted filled cells of a building that are no wall's as they are (their filled depth stands over 8 ft off the line they look at), but are once the net has them -> photo, at, z, a, b, m, like the wall cells' columns"""
    z = p["sm"]; y, x = np.nonzero(p["hole"] & (z > 0) & (z < K["reach"]) & (p["lab"] == 1) & (a > 0)) if p["laid"] else (np.zeros(0, int),) * 2
    if not len(y):
        return None
    w, _, _, u, b = meet(p["Cm"], (grid_rays(p) @ p["Rm"].T)[y, x], walls); b = b * p["size"]; q = (w >= 0) & (np.abs(u - b * z[y, x]) > K["aside"]) & (np.abs(u - b * a[y, x]) <= K["aside"]); return np.full(q.sum(), p["i"]), np.stack([x, y], 1)[q].astype(np.int16), z[y, x][q], u[q], b[q], a[y, x][q]


def drawing6(j):
    """One drawing by lot (step 0's own lot of the same cells, so today's count is step 0's) -> {way: [dots, haze, farther, feet of wall with a dot within 6 in]}, its own middles taken out and, as `<way>_fixed`, today's held; and the haze by wall"""
    G = _G["six"]; r = np.random.default_rng(1000 + j); n, x, nf = G["base"], len(G["z"]), G["walls"]; lot = r.permutation(n); eps = r.normal(size=n); eps = np.r_[eps, np.zeros(x - n)]; out, by = {}, {}

    def count(name, z, order=lot, mid=None):
        k, e = one_a_cube(G, z, order)
        for nm, m in ((name, None), (f"{name}_fixed", mid)):
            if nm == name or m is not None:
                B, m, u = haze(e[k], G["face"][k], nf, m); out[nm] = [*B.sum(1).tolist(), len(np.unique(G["cell"][k][np.abs(u) <= COULD["haze"][0]]))]; by[nm] = B[1]
                mine = m if nm == name else mine
        return mine
    tops = count("today", G["z"]); [count(v, G[v], mid=tops) for v in WAYS if v in G]; out["today_fixed"], by["today_fixed"] = out["today"], by["today"]
    if "learnt" in G:
        t = G["took"]; own = G["same"] & t; count("sameside", np.where(G["same"], G["learnt"], G["z"]), mid=tops)
        for s in COULD["errors"]:
            count(f"e{100 * s:.0f}", np.where(own, G["t"] * np.maximum(1 + s * eps, .05), G["learnt"]), mid=tops)
        if x > n:
            more = r.permutation(x); count("more_was", G["z"], more); count("more", G["learnt"], more)
    return out, by


def to(x, bar, d=2, u=""):
    """A figure to stand beside its bar: where rounding sets it on the bar and it is not there, one figure more, and on which side it is"""
    return r1(x, d) + u if x is None or r1(x, d) != r1(bar, d) or x == bar else f"{r1(x, d + 1)}{u} ({'over' if x > bar else 'under'} the bar)"


def of(x, bar, enough=True):
    return NONE if not enough or not np.isfinite(x) else HOLDS if x <= bar else FAILS


part_ = lambda a, b: 1. if a == b == 0 else math.inf if not b else float(a / b)  # noqa: E731      (of none, none is as much; some is more)


def by_walk6(T, O, P, X, say=say):
    """K1, K2 and K3, and what is told beside them, before the twin is opened -> dict"""
    B, K, Q = LEARNT, KNOBS, O["cells"]; A = {}; nw = len(T["L"]); m = Q["learnt"]; t = m > 0; n, a = np.bincount(Q["wall"][t], minlength=nw), np.bincount(Q["wall"], minlength=nw); w = int((n >= K["wall_cells"]).sum()); x = ratio(t.sum(), len(t)); A["K1"] = dict(share=x, cells=len(t), trusted=int(t.sum()), walls=w, word=NONE if not len(t) else HOLDS if x >= B["K1"][0] and w >= B["K1"][1] else FAILS)
    say(f"K1, REACH: {int(t.sum()):,} of {len(t):,} filled wall cells trusted, {to(100 * x, 100 * B['K1'][0], 1, '%')}, on {w} walls with {K['wall_cells']} or more (of {int((a > 0).sum())} looked at). Must be 35% or more, on 8 walls. {A['K1']['word']}.")
    D, g = pairs40(T, Q, t, m); e = D.mean(1) if D.shape[1] else (math.nan,) * 2; x = ratio(e[1], e[0]); nw_ = len(np.unique(g)); A["K2"] = dict(ratio=x, was=float(e[0]), now=float(e[1]), pairs=D.shape[1], walls=nw_, word=of(x, B["K2"][0], D.shape[1] >= B["K2"][1] and nw_ >= B["K2"][2])); per = [(D[0][g == i], D[1][g == i]) for i in np.unique(g)]; r = np.random.default_rng(1); z = [ratio(np.concatenate([per[i][1] for i in q]).mean(), np.concatenate([per[i][0] for i in q]).mean()) for q in r.integers(0, len(per), (100, len(per)))] if per else []
    say(f"K2, THE WALK ALONE: {D.shape[1]} pairs of looks {B['apart']:.0f} s apart or more at one 12 ft of wall, on {nw_} walls, the same trusted cells: {r1(e[0])} in apart as it is, {r1(e[1])} by the net: {to(x, B['K2'][0])} of it ({cuts(z, (5, 95), 2)} over 100 draws of the walls). Must be 0.85 or less, of 30 pairs on 6 walls. {A['K2']['word']}.")
    R = not_given(P, X); off = lambda R, i: 12 * np.abs(R[:, i] - R[:, 1]); k = R[np.isfinite(R[:, 2])]; held = k[k[:, 8] > 0]; spots = len(np.unique(k[:, 6])); x = ratio(pct(off(k, 2), 80), pct(off(k, 0), 80)); A["K3"] = dict(ratio=x, was=pct(off(k, 0), 80), now=pct(off(k, 2), 80), marks=spots, spots=len(k), windows=len(np.unique(k[:, 7])), word=of(x, B["K3"][0], spots >= B["K3"][1]))      # noqa: E731
    say(f"K3, THE MARKS A WINDOW WAS NOT GIVEN, window by window, on its own trusted cells: {spots:,} real marks at {len(k):,} spots of {A['K3']['windows']} windows, off at 50 / 80%: {cuts(off(k, 0), (50, 80))} in as it is, {cuts(off(k, 2), (50, 80))} by the net: {to(x, B['K3'][0])} at 80. Must be 0.60 or less, of 1,000 marks. {A['K3']['word']}. (Both halves hang on the same cameras: this flatters.)")
    # told, in no rule
    far = Q["a"] / np.maximum(Q["b"], 1e-6); s = []; A["bands"] = {}
    for lo, hi in BANDS:
        b = (far >= lo) & (far < hi); E, _ = pairs40(T, Q, t & b, m); q = k[(k[:, 1] >= lo) & (k[:, 1] < hi)]; v = A["bands"][f"{lo} to {hi}"] = [int(b.sum()), int((b & t).sum()), E.shape[1], *(E.mean(1).tolist() if E.shape[1] else [math.nan] * 2), len(q), pct(off(q, 0), 80), pct(off(q, 2), 80)]; s.append(f"{lo} to {hi} ft: {pc(v[1], v[0])} of {v[0]:,} trusted; looks {r1(v[3])} -> {r1(v[4])} in apart ({v[2]} pairs); marks at 80 {r1(v[6])} -> {r1(v[7])} ({v[5]:,})")
    say("TOLD, IN NO RULE. By how far off: " + "; ".join(s) + "."); C = O["raw"]; c = np.isin(C["wall"], np.unique(g)); E, h = pairs40(T, C, c); one = [d[1].mean() / max(d[0].mean(), 1e-9) for d in per]; A["K3_held"] = [ratio(pct(off(held, 2), 80), pct(off(held, 0), 80)), len(np.unique(held[:, 6]))]; A["raw_K2"] = dict(apart=float(E.mean()) if E.size else math.nan, pairs=E.shape[1]); A["K2_walls"] = [pct(one, 50), int(sum(v < 1 for v in one)), len(one)]
    say(f"AS GOOD AS SURE DEPTH DOES: raw cells' looks 40 s apart on those same walls stand {r1(A['raw_K2']['apart'])} in apart ({E.shape[1]} pairs on {len(np.unique(h))} walls). K2, each wall counted once: the middle wall {r1(A['K2_walls'][0], 2)} of it, better on {A['K2_walls'][1]} of {len(one)}. K3 by 6.116's guard, which 6.118 does not ask for (no mark over 35% off the filled depth, none at a step of it): {cuts(off(held, 0), (50, 80))} -> {cuts(off(held, 2), (50, 80))} in, {r1(A['K3_held'][0], 2)} at 80, {A['K3_held'][1]:,} real marks at {len(held):,} spots.")
    g = R; A["rivals_K3"] = {v: [int(np.isfinite(g[:, c]).sum()), ratio(pct(off(g[np.isfinite(g[:, c])], c), 80), pct(off(g[np.isfinite(g[:, c])], 0), 80))] for c, v in enumerate(WAYS, 2)}; say("K3 OF THE RIVALS, each on its own trusted cells, in no rule: " + "; ".join(f"{RIVALS[v]} {r1(A['rivals_K3'][v][1], 2)} at {A['rivals_K3'][v][0]:,} spots" for v in RIVALS) + ".")
    b = Q["near"] > 0; E, h = pairs40(T, Q, b, Q["near"]); e = E.mean(1) if E.shape[1] else (math.nan,) * 2; A["K2_near"] = dict(ratio=ratio(e[1], e[0]), was=float(e[0]), now=float(e[1]), pairs=E.shape[1], cells=int(b.sum())); s = X["J"].get("witness") or {}
    say(f"K2 WHERE THE OTHER LOOK HAD NO SAY, in no rule. A cell may be trusted because the very look K2 sets beside it agrees, so K2's cells are picked in part by what it measures. Those that photos within 20 s of them bear out by themselves, {A['K2_near']['cells']:,} cells: {r1(e[0])} -> {r1(e[1])} in apart, {r1(A['K2_near']['ratio'], 2)} of it ({E.shape[1]} pairs on {len(np.unique(h))} walls). A trusted cell is borne out by {' / '.join(r1(v, 0) for v in s.get('many') or [math.nan] * 3)} photos (20 / 50 / 80%), by one alone {r1(100 * s.get('one', math.nan), 0)}%.")
    u = X["scale"][np.isfinite(X["scale"])]; q = X["scale"][k[:, 7].astype(int)]; c = X["alone"][k[:, 7].astype(int)]; bare = (12 * np.abs(k[:, 2] / q * c - k[:, 1]))[np.isfinite(q * c)]; c = (X["scale"] / X["alone"])[np.isfinite(X["scale"] * X["alone"])]; J = X["J"].get("windows") or []; why = {}
    for v in J:
        if v["scale"] is None:
            why[v["why"]] = why.get(v["why"], 0) + 1
    A["windows"] = dict(all=len(X["W"]), scaled=len(u), gone=X["gone"], silent=why, scale=[pct(u, v) for v in (5, 20, 50, 80, 95)], alone=[pct(c, v) for v in (5, 50, 95)], marks=pct([v["marks"] for v in J if v["scale"] is not None], 50), seconds=X["J"].get("seconds"), files=X["files"]); A["bare"] = pct(bare, 80)
    say(f"THE WINDOWS: {len(X['W'])} by the rule, {len(u)} with a scale, {X['gone']} not written" + "".join(f"; {v}: {n}" for v, n in sorted(why.items())) + f". Marks a scale hangs on {r1(A['windows']['marks'], 0)} in the middle; {r1(A['windows']['seconds'])} s a window. THE SCALE FROM THE CAMERAS ALONE, by how far apart the net itself would have them stand: the marks ask {cuts(c, (5, 50, 95), 2)} of it (5 / 50 / 95%); with the cameras' own in their place K3's spots stand {cuts(bare, (50, 80))} in off at 50 / 80%.")
    N = (X["J"].get("rules") or {}).get("net") or {}; A["rule3"] = ratio(N["near"] - N["borne"], N["near"]) if N else math.nan; say((f"RULE BY RULE, as the net's side counted: {N['named']:,} cells named a building, {N['scale']:,} with a scale, {N['alike']:,} one surface, {N['near']:,} nearer than 30 ft, {N['borne']:,} borne out by a witness" if N else "RULE BY RULE: the net's side told nothing") + f". Rule 3, the witness, took out {r1(100 * A['rule3'])}% of what came to it" + (": UNDER 5%, IT IS NO GATE and is not called one." if A["rule3"] < B["gate"] else "."))
    e = []
    for p in P:
        g = X["rest"].get(p["row"]); w = [n for n in X["at"][p["row"]] if np.isfinite(X["scale"][n])]
        e.append(loose(p["marks"], p["wide"], g, p["sm"], w, X["half"]))
    b = np.concatenate([loose(by_, wide, X["rest"].get(r_), g, [n for n in X["at"][r_] if np.isfinite(X["scale"][n])], X["half"]) for r_, by_, wide, g in X.get("wrong", [])] or [np.zeros((0, 2))]); e = np.concatenate(e or [np.zeros((0, 2))]); f = lambda v: f"{cuts(100 * v[:, 0], (50, 80))} -> {cuts(100 * v[:, 1], (50, 80))}% of the distance, {len(v):,} marks"; A["wrong"] = [len(b), *(pct(b[:, i], 80) for i in (0, 1)), len(e), *(pct(e[:, i], 80) for i in (0, 1))]      # noqa: E731
    say(f"WHERE THE PHONE'S FILLED DEPTH COULD NOT BE SHOWN TO BE RIGHT (6.117; {len(X.get('wrong', []))} photos, none of them in any count above or below): off the marks their windows were not given, at 50 / 80%, the filled depth -> the net's before any rule of trust, whatever it is of: {f(b)}; the same on the photos asked: {f(e)}."); return A


def loose(m, wide, g, z, w, half):
    """A photo's marks of the half none of its windows was given, whatever they are on -> how far the filled grid z and the net's untrusted g stand off them, shares"""
    if g is None or z is None or not w or len({int(half[n]) for n in w}) != 1 or not len(m["uv"]):
        return np.zeros((0, 2))
    i, j = np.clip((m["uv"][:, 0] / wide * NX).astype(int), 0, NX - 1), np.clip((m["uv"][:, 1] / KNOBS["tall"] * NY).astype(int), 0, NY - 1); q = np.isfinite(m["far"]) & (m["half"] == (half[w[0]] == 1)) & (g[j, i] > 0) & (z[j, i] > 0); return np.stack([np.abs(v[j, i][q] / m["far"][q] - 1) for v in (z, g)], 1)


def drawings6(G, jobs=1):
    _G["six"] = G
    if jobs > 1:
        with mp.get_context("fork").Pool(jobs) as X:
            R = X.map(drawing6, range(COULD["draws"]), chunksize=1)
    else:
        R = [drawing6(j) for j in range(COULD["draws"])]
    _G.pop("six"); return R


def on_the_twin(P, O, X, walls, twin):
    """A walk's wall cells, filled, raw and those the net alone brings to a wall, each against the clean wall its sight line meets, as they are and as each way has them -> (before_the_twin's and the ways' ft, which cells, the cells' columns, how many are filled ones, the ways written, ft along the sight -> in off the clean wall, that as they are)"""
    K, Q = KNOBS, O["cells"]; n0, n1 = len(Q["photo"]), len(O["raw"]["photo"]); extra = [v for v in (outside(p, X["M"]["learnt"][p["i"]], walls) for p in P) if v is not None and len(v[0])]; C = [np.concatenate([Q[k], O["raw"][k], *(v[i] for v in extra)]) for i, k in enumerate(("photo", "at", "z", "a", "b"))]; G, ok = before_the_twin(P, dict(zip(("photo", "at", "z", "a", "b"), C)), twin); ways = [v for v in WAYS if X["M"][v] is not None]
    if not len(ok):
        return G, ok, C, n0, ways, None, None
    for v in ways:
        new = np.concatenate([Q[v], np.zeros(n1), *(e[5] if v == "learnt" else np.zeros(len(e[0])) for e in extra)])[ok].astype(float); G[v] = np.where(new > 0, new, G["z"])
        if v == "learnt":
            G["took"] = new > 0
    G["base"] = int((ok < n0 + n1).sum()); off = lambda z: (lambda s: (s - np.clip(s, G["lo"], G["hi"])) * G["inch"])(G["s0"] + z * G["dn"]); G["same"] = np.abs(G["s0"] + (C[3][ok] / np.maximum(C[4][ok], 1e-6)).astype(float) * G["dn"]) * G["inch"] <= 12 * K["twin"]; return G, ok, C, n0, ways, off, off(G["z"])      # noqa: E731


def of_that_wall(new, n0, n, ok, was, now):
    """K4's cells: filled ones a way has (new: its ft, 0 none, by filled cell), that stand within 5 ft of the clean wall as they were or as it has them"""
    return np.r_[new > 0, np.zeros(n - n0, bool)][ok] & ((np.abs(was) <= 12 * KNOBS["twin"]) | (np.abs(now) <= 12 * KNOBS["twin"]))


def by_twin6(P, O, X, walls, twin, A, read="likely", jobs=1, say=say):
    """K4, K6 and K5, the twin opened only here"""
    B, K, Q = LEARNT, KNOBS, O["cells"]; G, ok, C, n0, ways, off, was = on_the_twin(P, O, X, walls, twin)
    if not len(ok):
        say("K4, K6, K5: no wall cell looks at a clean wall. NOT TOLD."); A.update({k: dict(word=NONE) for k in ("K4", "K6", "K5")}); return A
    base, took = np.arange(len(ok)) < G["base"], G.get("took")

    def four(v):
        now = off(G[v]); h = of_that_wall(Q[v], n0, len(C[0]), ok, was, now); f = np.unique(G["face"][h]); a, b = np.abs(was[h]), np.abs(now[h]); x = ratio(pct(b, 80), pct(a, 80)); return h, now, dict(ratio=x, cells=int(h.sum()), walls=len(f), was=[pct(a, q) for q in (50, 80)], now=[pct(b, q) for q in (50, 80)], word=NONE if not (h.sum() >= B["K4"][1] and len(f) >= B["K4"][2]) else HOLDS if x <= B["K4"][0] and pct(b, 50) <= pct(a, 50) else FAILS)
    h, now, A["K4"] = four("learnt"); e0, e1, fh = np.abs(was[h]), np.abs(now[h]), G["face"][h]; per = [(e0[fh == i], e1[fh == i]) for i in np.unique(fh)]; d = drawn(per); one = [ratio(pct(b, 80), pct(a, 80)) for a, b in per]
    say(f"K4, THE TWIN, the same trusted cells: {int(h.sum()):,} on {len(per)} clean walls, off it at 50 / 80%: {cuts(e0, (50, 80))} in as they are, {cuts(e1, (50, 80))} by the net: {to(A['K4']['ratio'], B['K4'][0])} at 80 ({cuts(d, (5, 95), 2)} over 100 draws of the walls){', FARTHER AT 50' if A['K4']['now'][0] > A['K4']['was'][0] else ''}. Must be 0.90 or less, no farther at 50, of 2,000 cells on 8 walls. {A['K4']['word']}.")
    R = drawings6(G, jobs); V = {k: np.array([r[0][k] for r in R], float) for k in R[0][0]}; W = {k: np.mean([r[1][k] for r in R], 0) for k in R[0][1]}; share = lambda k, c=1, o="today": float(np.median([part_(a, b) for a, b in zip(V[k][:, c], V[o][:, c])])); end, alt = ("_fixed", "") if read == "fixed" else ("", "_fixed")      # noqa: E731
    from tune_dots import haze_ratio
    def six(v):  # noqa: E306
        a = dict(walls=np.arange(G["walls"]), haze=W["today"]); q = haze_ratio(a, dict(a, haze=W[v]), times=BARS["draws"][0], seed=0); return dict(haze=share(v), farther=share(v, 2), dots=share(v, 0), cover=share(v, 3), low=q["low"], high=q["high"], under=int(round(100 * q["under"])) if np.isfinite(q["under"]) else 0, spread=float(np.std([part_(a_, b_) for a_, b_ in zip(V[v][:, 1], V["today"][:, 1])])), walls=q["walls"])
    S6 = {v: six(v + end) for v in ways}; y = A["K6"] = S6["learnt"]; t = np.median(V["today"], 0); A["today"] = dict(zip(("dots", "haze", "farther", "cover"), t.tolist())); y["read"] = read; y["word"] = NONE if not t[1] else HOLDS if y["haze"] <= B["K6"][0] and y["farther"] <= B["K6"][1] and y["under"] >= B["K6"][2] else FAILS
    say(f"K6, THE HAZE COUNT, all {G['base']:,} wall cells that look at {len(np.unique(G['face'][base]))} clean walls, {int((took & base).sum()):,} of them as the net has them, one a 3 in cube, {COULD['draws']} drawings, {OWN if not end else HELD + ', as step 0 settled'}: {t[1]:,.0f} dots 6 to 36 in off today, {to(y['haze'], B['K6'][0])} of it by the net ({r1(y['low'], 2)} to {r1(y['high'], 2)}, under 1 in {y['under']} of 100 draws of the walls); 36 to 60 in off {to(y['farther'], B['K6'][1])} of {t[2]:,.0f}. Must be 0.80 or less, 1.05 or less, 95. {y['word']}.")
    fall = {v: 1 - S6[v]["haze"] for v in ways}; r_ = {v: f for v, f in fall.items() if v != "learnt"}; best = max(r_, key=r_.get) if r_ else None; x = math.nan if best is None else math.inf if r_[best] <= 0 < fall["learnt"] else fall["learnt"] / r_[best] if r_[best] > 0 else 0.; short = [RIVALS[v] for v in RIVALS if v not in ways]; A["K5"] = dict(times=min(x, 99.) if np.isfinite(x) or x > 0 else x, best=best, falls=fall, word=NONE if short or not t[1] else HOLDS if fall["learnt"] > 0 and x >= B["K5"] else FAILS); pick = np.random.default_rng(0).multinomial(G["walls"], np.full(G["walls"], 1 / G["walls"]), BARS["draws"][0]); f = {v: 1 - pick @ W[v + end] / np.maximum(pick @ W["today"], 1e-9) for v in ways}; A["K5"]["in100"] = int((f["learnt"] >= B["K5"] * np.maximum(f[best], 0)).sum()) if best else -1
    reach = {v: ratio((Q[v] > 0).sum(), n0) for v in ways}; say(f"K5, THE RIVALS, each by its own reach under the same rule of trust: the haze falls by {r1(100 * fall['learnt'])}% with the net; " + "; ".join(f"{RIVALS[v]} {r1(100 * fall[v])}% ({r1(100 * reach[v], 0)}% of the cells)" for v in r_) + (f"; no file of: {', '.join(short)}" if short else "") + (f". The net's fall is {'over 99' if x > 99 else to(x, B['K5'], 1)} times the best rival's" if best else "") + (f" (1.2 times or more in {A['K5']['in100']} of 100 draws of the walls)" if best else "") + f". Must be 1.2 times. {A['K5']['word']}.")
    A["beyond"] = {}; s = []
    for v in ways:
        q = base & np.r_[Q[v] > 0, np.zeros(len(C[0]) - n0, bool)][ok]; A["beyond"][v] = b = [int(q.sum()), *(int((np.abs(u[q]) > COULD["haze"][-1]).sum()) for u in (was, off(G[v])))]; s.append(f"{RIVALS.get(v, 'the net')} {b[1]:,} -> {b[2]:,} of {b[0]:,}")
    say(f"PAST WHAT K6 COUNTS, in no rule: trusted cells over {COULD['haze'][-1]:.0f} in off the clean wall, as they are -> as set; such a dot is neither haze nor farther, so a way that throws more of them out there looks the better in K6 and K5: " + "; ".join(s) + ".")
    # told, in no rule
    o = {v: four(v)[2] for v in ways if v != "learnt"}; A["rivals"] = {v: dict(S6[v], reach=reach[v], K4=o[v]["ratio"]) for v in o}; own = [float(b / a) for a, b in zip(W["today"], W["learnt" + end]) if a >= 50]; A["each"] = dict(K4=pct(one, 50), K4_better=int(sum(v < 1 for v in one)), K6=pct(own, 50), K6_better=int(sum(v < 1 for v in own)), walls=[len(one), len(own)])
    say("TOLD, IN NO RULE. The rivals off the twin at 80, each on its own trusted cells: " + "; ".join(f"{RIVALS[v]} {r1(o[v]['was'][1])} -> {r1(o[v]['now'][1])} in, {r1(o[v]['ratio'], 2)}" for v in o) + f". EACH WALL COUNTED ONCE: the middle wall's cells at 80 {r1(A['each']['K4'], 2)}, nearer on {A['each']['K4_better']} of {len(one)}; its haze {r1(A['each']['K6'], 2)}, less on {A['each']['K6_better']} of {len(own)} (walls with 50 dots of it or more).")
    s = []; A["K4_bands"] = {}
    for lo, hi in BANDS:
        b = h & (G["t"] >= lo) & (G["t"] < hi); v = A["K4_bands"][f"{lo} to {hi}"] = [int(b.sum()), *(pct(np.abs(u[b]), q) for u in (was, now) for q in (50, 80))]; s.append(f"{lo} to {hi} ft {r1(v[1])} / {r1(v[2])} -> {r1(v[3])} / {r1(v[4])} in, {v[0]:,} cells")
    near = np.zeros(len(ok), bool); g = {}
    for i in np.unique(G["photo"]):
        m = P[i]["marks"]; q = np.isfinite(m["far"]); c = np.zeros((NY, NX), bool)
        for a, b in zip(np.clip((m["uv"][q, 0] / P[i]["wide"] * NX).astype(int), 0, NX - 1), np.clip((m["uv"][q, 1] / K["tall"] * NY).astype(int), 0, NY - 1)):
            c[max(0, b - B["beside"]):b + B["beside"] + 1, max(0, a - B["beside"]):a + B["beside"] + 1] = True
        k = G["photo"] == i; near[k] = c[C[1][ok][k, 1], C[1][ok][k, 0]]
    for nm, b in (("by", h & near), ("away", h & ~near)):
        g[nm] = [int(b.sum()), pct(np.abs(was[b]), 80), pct(np.abs(now[b]), 80)]
    A["marks_beside"] = g; u = [np.concatenate([np.abs(v[h][fh == i] - np.median(v[h][fh == i])) for i in np.unique(fh)] or [np.zeros(0)]) for v in (was, now)]
    say("K4 BY HOW FAR OFF: " + "; ".join(s) + f". IS IT RIGHT ONLY ON THE MARKS: trusted cells {B['beside']} cells or nearer to a told mark, at 80, {r1(g['by'][1])} -> {r1(g['by'][2])} in ({g['by'][0]:,}); all others {r1(g['away'][1])} -> {r1(g['away'][2])} ({g['away'][0]:,}), {r1(min(ratio(g['away'][2], g['by'][2]), 99.))} times as far off between the marks as on them (the six bars ask that the walls gain, not that this is 1). Each wall's own middle taken out of both: {r1(pct(u[0], 80))} -> {r1(pct(u[1], 80))} in at 80. Which way, by the net: {r1(pct(now[h], 50))} in the middle (+ before the wall), as they are {r1(pct(was[h], 50))}.")
    o = share("learnt" + alt); far = share("learnt" + alt, 2); A["other_middles"] = [o, far]; A["sameside"] = share("sameside" + end); A["other_wall"] = int((took & base & ~G["same"]).sum()); A["outside"] = [len(ok) - G["base"], share("more", 1, "more_was") if "more" in V else math.nan]; e = [f"e{100 * x_:.0f}" for x_ in COULD["errors"]]; A["planted"] = {k: share(k + end) for k in e}
    say(f"K6 BESIDE ITSELF, in no rule: all dots {r1(y['dots'], 2)}, feet of wall with a dot within 6 in {r1(y['cover'], 2)} (THE COVER); with {HELD if not end else OWN} {r1(o, 2)}, 36 to 60 in {r1(far, 2)}" + (" (ON THE OTHER SIDE OF 0.80: it hangs on whose middle is taken out)" if (o > B["K6"][0]) != (y["haze"] > B["K6"][0]) else "") + f"; with the {A['other_wall']:,} trusted cells left as they are whose own wall stands over 5 ft off the clean one {r1(A['sameside'], 2)}; with {A['outside'][0]:,} more trusted cells counted that only the net brings to a wall (today over 8 ft off its line, so in no count above) {r1(A['outside'][1], 2)}.")
    say("K6 HELD TO PLANTED ERRORS: the net's own cells set on the clean wall with an error of 0 / 2 / 4 / 6 / 8% of their distance would leave " + " / ".join(r1(A["planted"][k], 2) for k in e) + f" of today's count; the net leaves {r1(y['haze'], 2)}."); return A


def verdict6(A):
    """6.118 (6)'s own table -> what follows, in its words"""
    w = {k: A.get(k, {}).get("word", NONE) for k in ("K1", "K2", "K3", "K4", "K6", "K5")}; bad = [k for k, v in w.items() if v != HOLDS]
    if A["void"]:
        return "VOID", "mended, and run once more by the same bars"
    if A.get("stopped"):
        return "CLOSED", "stopped early: after 80 windows, by the rule's own mark. Nothing else is read, and the twin stays shut"
    if not bad:
        return "THE MAP", "all six hold: 6.118 (7)"
    if bad == ["K5"] and w["K5"] == FAILS:
        return "THE NET IS NOT NEEDED", f"K5 alone fails: nothing is made from it. What did as well, {RIVALS[A['K5']['best']]}, may be designed in a section of its own"
    return "CLOSED", ", ".join(f"{k} {'is not told' if w[k] == NONE else 'fails'}" for k in bad) + ": what helped and by how much gets its row in docs/SMALL-GAINS.md today"


def in_order(P, by, S, walls, count, X, walk, jobs=1, say=say):
    """Is the tool in order, and are the net's own files: V1 to V3, the windows, the weights, the halves -> (the cells, each way's ft in them, what was said). No K is printed"""
    for i, p in enumerate(P):
        p["i"] = i
    T, O, _ = answers(P, walls, jobs); Q = O["cells"]; x, y = Q["at"].T.astype(int)
    for v in (*WAYS, "near"):
        Q[v] = X["M"][v][Q["photo"], y, x] if X["M"][v] is not None and len(x) else np.zeros(len(x), np.float32)
    bad, many = halves_alike(by, X); X["void"] += [f"{bad:,} marks called not given were given here, {many:,} windows were given another number of marks: the two sides' halves are not the same"] if bad or many else []
    L = []; old = by_itself(T, O, P, count, L.append); A = dict(walk=walk, photos=len(S["t"]), laid=old["V2"], V1=old["V1"], lie=old["lie"], N1=old["N1"], void=old["void"] + X["void"], stopped=X["J"].get("stop") or None, halves=X.get("halves")); [say(v) for v in L[:2]]
    say(f"THE NET'S OWN FILES: {X['files']['learnt']} of {len(P)} photos with its depth, rivals {', '.join(str(X['files'][v]) for v in RIVALS)}; weights of {'the sum the rule names' if str(X['J'].get('sum')) == LEARNT['sum'] else 'ANOTHER SUM'}, windows not written {X['gone']} of {len(X['W'])}" + (f"; the real marks told, by halves, {X['halves'][0]:,} and {X['halves'][1]:,}" if X.get("halves") else "") + f"; N1 (in no rule here) {r1(100 * old['N1'])}%." + (" VOID: " + "; ".join(X["void"]) + "." if X["void"] else " IN ORDER.")); return T, O, A


def judge6(P, by, S, walls, count, X, twin, walk, was0=None, jobs=1, clock=lambda: "", say=say):
    """docs/TWIN-TUNING.md 6.118 (6) for one walk whose net depth is there. X: read_learnt's. was0: step 0's kept answer of this walk, which settled whose middles are read -> the answers and the word"""
    T, O, A = in_order(P, by, S, walls, count, X, walk, jobs, say)
    if A["stopped"]:
        say("STOPPED EARLY by the net's side: no K is read."); A["verdict"], why = verdict6(A); say(f"THE WORD (docs/TWIN-TUNING.md 6.118 (6)): {A['verdict']}: {why}."); return A
    say(f"{clock()} THE SIX BARS, K1, K2 and K3 before the twin is opened." + (" THE RUN IS VOID: what follows is told and not used, and the twin stays shut." if A["void"] else "")); A.update(by_walk6(T, O, P, X, say)); read = (was0 or {}).get("read", "likely")
    if A["void"] or not twin:
        A.update({k: dict(word=NONE) for k in ("K4", "K6", "K5")}); say("K4, K6, K5: " + ("not read, the run is void." if A["void"] else "no twin was given. NOT TOLD."))
    else:
        say(f"{clock()} ALL OF THIS WAS SAID BEFORE THE TWIN WAS OPENED. It is a cousin of this net: K4 and K6 are no proof without K2 and K3."); by_twin6(P, O, X, walls, twin, A, read, jobs, say)
        if was0:
            t, u = A.get("today", {}).get("haze"), was0["buy"].get("today", {}).get("haze"); say(f"(Step 0 counted {u or 0:,.0f} haze dots on this walk, this run {t or 0:,.0f}{'' if t == u else ': ITS CELLS ARE NOT THE SAME ONES'}.)")
    A["verdict"], why = verdict6(A); say("THE WORD (docs/TWIN-TUNING.md 6.118 (6)): " + ", ".join(f"{k} {A[k]['word']}" for k in ("K1", "K2", "K3", "K4", "K6", "K5")) + f" -> {A['verdict']}: {why}."); return A


# ---------------------------------------------------------------- a real walk

def grid(path, n=1):
    """(nx, ny, then n layers) -> [(NY, NX)], or None"""
    if not os.path.exists(path):
        return None
    a = np.fromfile(path, "<u2"); m = NX * NY; return [a[2 + i * m:2 + (i + 1) * m].reshape(NY, NX).astype(np.float32) for i in range(n)] if len(a) >= 2 + n * m and a[0] == NX and a[1] == NY else None


def load(raw, photos, grids, up):
    """The walk's photos with both grids in the picture's own frame -> S (every photo, for the marks), P (those with sound grids), what is to be said"""
    import eave_edges as EE
    import eaves as EV
    import photo_ties as PT
    K = KNOBS; W = PT.read_walk(raw, photos, grids, dict(PT.KNOBS, step=0., longer=1., jobs=1)); n = len(W["t"])
    if not n:
        raise SystemExit("none of its photos is here")
    kinds = next((json.load(open(f)) for f in (os.path.join(d, "yard-kinds.json") for d in (photos, raw)) if os.path.exists(f)), None); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds; laid = EV.laid_at(raw, W["t"]); wide = np.round(W["wh"][:, 0] * K["tall"] / W["wh"][:, 1]).astype(int); f = np.stack([wide / W["wh"][:, 0], K["tall"] / W["wh"][:, 1]], 1)
    S = dict(t=W["t"], C=W["C"] * FT, R=W["R"].transpose(0, 2, 1), L=np.c_[W["lens"][:, 0] * f[:, 0], W["lens"][:, 1] * f[:, 1], W["lens"][:, 2] * f[:, 0], W["lens"][:, 3] * f[:, 1], np.full(n, K["bend"])], wide=wide, part=np.searchsorted(np.sort(W["bounds"]), W["t"]), files=[j[0] for j in W["jobs"]]); P = []; lost = dict(grids=0, smooth=0, names=0, laid=0)
    for i, (path, stem, left, w, h, _) in enumerate(W["jobs"]):
        a, b = (grid(f"{stem}.rdepth", 2), grid(f"{stem}.sdepth")) if stem and not {"rdepth", "sdepth"} & set(left) else (None, None)
        if a is None or b is None:
            lost["grids"] += 1; continue
        if (a[0] > 0).any() and (a[1][a[0] > 0] == 255).all():
            lost["smooth"] += 1; continue                    # (the filled depth held for the raw: no raw in it)
        s = path.rsplit(".", 1)[0]; L = EV.names_in(s, kinds, EE.group_of(kinds), None) if kinds else None
        if L is None:
            lost["names"] += 1; continue
        sure = np.ones((NY, NX), bool)                       # the phone's own word that the cell is no sky and no blur, as the map asks it of a filled cell
        if "sem" not in left and os.path.exists(f"{stem}.sem"):
            q = np.fromfile(f"{stem}.sem", np.uint8); m = NX * NY
            if len(q) >= 4 + m and q[0] == NX and q[2] == NY:
                sure = q[4:4 + m].reshape(NY, NX) < 12; sure &= q[4 + m:4 + 2 * m].reshape(NY, NX) >= 128 if len(q) >= 4 + 2 * m else True
        L = L[((np.arange(NY) + .5) / NY * L.shape[0]).astype(int)][:, ((np.arange(NX) + .5) / NX * L.shape[1]).astype(int)]; r, c = a[0] / 1000, a[1] / 255; good = (r > K["least"]) & (c >= K["sure"]); d = b[0] / 1000; ok = bool(laid[i]) and bool(np.isfinite(W["place"][i]).all()); lost["laid"] += not ok; z = W["turn"][i] if ok else 0.; Z = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1.]])
        P.append(dict(row=i, t=float(W["t"][i]), part=int(S["part"][i]), C=S["C"][i], R=S["R"][i], wide=int(wide[i]), lens=W["lens"][i], wh=(w, h), sm=np.where(d > K["least"], d * FT, 0).astype(np.float32), raw=np.where(good, r * FT, 0).astype(np.float32), hole=~good & (d > K["least"]) & sure, lab=L, laid=ok, size=float(W["size"][i]) if ok else 1., Cm=(W["place"][i] + [0, 0, up]) * FT if ok else None, Rm=Z @ W["R"][i] if ok else None))
    ways = os.path.join(grids, "ways.json"); W["ways"] = json.load(open(ways)) if os.path.exists(ways) else {}; S["W"] = W; return S, P, f"{n} photos; {lost['grids']} without both depth grids in their own frame, {lost['smooth']} that hold the filled depth for the raw, {lost['names']} without the yard labeller's names: left out; {lost['laid']} of the {len(P)} others not laid (asked for their marks alone)"


def marked(P, by):
    """Each photo given its marks (none: an empty set of them)"""
    none = dict(uv=np.zeros((0, 2)), far=np.zeros(0), who=np.zeros(0), half=np.zeros(0, bool), asis=np.zeros(0))
    for p in P:
        p["marks"] = by.get(p["row"]) or dict(none, C=p["C"], R=p["R"])


def built(F):
    """What edges.held holds -> the walls named a building, ft"""
    import edges as ED
    walls = []
    for w in range(int(F["wall"].max()) + 1 if len(F["wall"]) else 0):
        V, f, B = ED.frame_of(F, w)
        if (F["word"][f] == 1).mean() > .5:
            walls.append(dict(q0=np.array(B["q0"]) * FT, a=np.array(B["a"]), n=np.array(B["n"]), L=float(V.L), x=V.x, low=V.low + B["base"] * FT, top=V.top + B["base"] * FT))
    return walls


def left_out(W, by, say):
    """docs/TWIN-TUNING.md 6.117: the photos whose grids tune_lag.py could not show to lie in the picture's own frame ("left"), held to the marks the photos share, beside those it could. A print: nothing is mended by it"""
    G = {}; K = KNOBS; n = {}; B = {}
    for i, (path, stem, left, w, h, _) in enumerate(W["jobs"]):
        if not stem:
            n["no grid kept"] = n.get("no grid kept", 0) + 1; continue
        g = ("its raw depth" if "rdepth" in left else "") + (" and " if {"rdepth", "sdepth"} <= set(left) else "") + ("its filled depth" if "sdepth" in left else "") + " not shown" if {"rdepth", "sdepth"} & set(left) else "shown"; n[g] = n.get(g, 0) + 1; m = by.get(i)
        if not m or not np.isfinite(m["far"]).any():
            continue
        k = np.isfinite(m["far"]) & (m["far"] < 2 * K["near"]); wide = round(w * K["tall"] / h); ci, cj = np.clip((m["uv"][k, 0] / wide * NX).astype(int), 0, NX - 1), np.clip((m["uv"][k, 1] / K["tall"] * NY).astype(int), 0, NY - 1)
        ways = W.get("ways", {}).get(os.path.basename(stem) + ".jpg", {})
        for what, a, e in (("raw", grid(f"{stem}.rdepth", 2), "rdepth"), ("filled", grid(f"{stem}.sdepth"), "sdepth")):
            if ways.get(e):
                for c, b in (("", a), (", laid by its likeliest moment", grid(f"{stem}.{e}.try", 2 if e == "rdepth" else 1))):
                    if b is not None:
                        b = np.where(b[1] / 255 >= K["sure"], b[0], 0) if e == "rdepth" else b[0]; far = m["far"][k]; v = away(b / 1000 * FT, ci, cj, far, *LIES["as they are"]); B.setdefault((what, ways[e] + c), []).append(v[np.isfinite(v)])
            if a is None:
                n[f"{g}, no {what} grid"] = n.get(f"{g}, no {what} grid", 0) + 1; continue
            z = a[0] / 1000 * FT
            if what == "raw":
                z = np.where(a[1] / 255 >= K["sure"], z, 0)
            G.setdefault((what, g), []).append(np.stack([away(z, ci, cj, m["far"][k], *v) for v in LIES.values()], 1))
    say("THE PHOTOS WHOSE DEPTH COULD NOT BE SHOWN TO BE OF THE PICTURE'S OWN MOMENT, held to the marks (6.117): photos " + ", ".join(f"{q}: {c}" for q, c in sorted(n.items())) + "."); O = {}
    for (what, g), v in sorted(B.items()):
        v = np.abs(np.concatenate(v)); say(f"    {what}, {g}: {len(B[what, g])} photos, {len(v):,} marks" + (f", off at 50 / 80% {100 * np.median(v):.1f} / {100 * np.percentile(v, 80):.1f}%, within 5% {100 * (v < .05).mean():.0f}%" if len(v) else "") + ".")
    for (what, g), v in sorted(G.items()):
        v = np.concatenate(v); a = v[:, 0]; a = a[np.isfinite(a)]; c = np.isfinite(v).all(1); best = np.abs(v[c])
        if len(a):
            O[what, g] = len(a), float(np.percentile(np.abs(a), 80)), float((np.abs(a) < .05).mean()); say(f"  {what}, photos {g}: {len(a):,} marks under 20 ft, the grid off them at 50 / 80%: {100 * np.median(np.abs(a)):.1f} / {100 * O[what, g][1]:.1f}% of the distance, leaning {100 * np.median(a):+.1f}%; within 5%: {100 * O[what, g][2]:.0f}%; where all seven ways of laying it can be asked ({int(c.sum()):,}), off at 80: " + ", ".join(f"{q} {100 * np.percentile(best[:, j], 80):.1f}" for j, q in enumerate(LIES)) + ".") if c.any() else None
    for what in ("raw", "filled"):
        s = O.get((what, "shown"))
        for (w_, g), o in sorted(O.items()):
            if w_ == what and g != "shown" and s:
                word = "NOT TOLD" if min(s[0], o[0]) < 300 else "AS SOUND" if o[1] <= 1.25 * s[1] and o[2] >= .8 * s[2] else "OF ANOTHER MOMENT" if o[1] >= 1.5 * s[1] else "BETWEEN"; say(f"  THE WORD, {what}, {g}: {word} (at 80 {o[1] / s[1]:.2f} of the shown ones', within 5% {o[2] / max(s[2], 1e-9):.2f} of theirs; as sound: 1.25 and 0.80; of another moment: 1.5; 300 marks each).")
    return O


def run(out, made, walk, twin=None, jobs=0, say=say, step0_=False, learnt=None, was0=None):
    import eaves as EV
    import edges as ED
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; jobs = jobs or os.cpu_count() or 1; raw, photos, grids = walk; walk_ = os.path.basename(os.path.normpath(raw)).replace("raw-", ""); EV.STANDS.add(walk_)  # noqa: E731
    if step0_ and (walk_ == COULD["kept"] or not twin):
        say("that walk is kept unread, not even counted (docs/TWIN-TUNING.md 6.118 (4) d): REFUSED" if twin else "step 0 is told against the clean twin: none was named"); raise SystemExit(1)
    if learnt and walk_ == COULD["kept"]:
        say("that walk is kept unread: 6.118 (8) asks it once, all frozen, and not by this: REFUSED"); raise SystemExit(1)
    if was0:
        was0 = json.load(open(was0))
        if str(was0.get("walk")) != walk_ or was0.get("word") != GO:
            say(f"step 0's kept answer is of another walk, or did not go on ({was0.get('word')}): REFUSED"); raise SystemExit(1)
    say("DOES A LEARNED DEPTH FROM SEVERAL PHOTOS SET THIS WALK'S WALLS BETTER THAN THE PHONE'S FILLED DEPTH? (docs/TWIN-TUNING.md 6.118 (6).) One walk, once; the net has run, nothing is made; the lidar drops and moves nothing; the twin is opened last." if learnt else "WHAT COULD A LEARNED DEPTH FROM SEVERAL PHOTOS REACH ON ITS WALLS, AND WHAT WOULD IT BUY? (docs/TWIN-TUNING.md 6.118 (4).) One walk, no model, nothing made; the twin is opened last and goes into no map." if step0_ else "CAN A WALK'S OWN PHOTOS HOLD ITS FILLED DEPTH TO ITS WALLS? (docs/TWIN-TUNING.md 6.116.) One walk, nothing made; the lidar sets heights on one zero and drops or moves nothing; the twin is opened last.")
    got = ED.held(made, [(raw, photos)], dict(EV.KNOBS, jobs=jobs), lambda s: say("   " + s), t0)
    if got is None:
        raise SystemExit("no wall is held: nothing to ask")
    _, up, F, _ = got; walls = built(F)
    S, P, s = load(raw, photos, grids, up.get(raw) or 0.); say(f"{clock()} {len(walls)} walls named a building, {sum(len(w['x']) for w in walls)} ft of them. {s}.")
    _G["S"] = {k: v for k, v in S.items() if k != "W"}; by, count = crossed(S, jobs, clock, say)
    W = S.pop("W")
    if learnt:
        X = with_learnt(learnt, W, S, P, by)
    elif not step0_:
        left_out(W, by, say)
    marked(P, by); S["what"] = None; say(f"{clock()} {count['linked']:,} marks found in two photos, {count['windows']} windows of cameras mended. Told marks a photo: {cuts([np.isfinite(p['marks']['far']).sum() for p in P], d=0)} (20 / 50 / 80%).")
    if not P:
        raise SystemExit("no photo with sound grids")
    A = step0(P, by, S, walls, twin, walk_, jobs, clock, say) if step0_ else judge6(P, by, S, walls, count, X, twin, walk_, was0, jobs, clock, say) if learnt else judge(P, walls, count, twin, jobs, clock, say); m = max(resource.getrusage(w).ru_maxrss for w in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)) / 1e6; say(f"{clock()} done; the largest of its processes held {m:.1f} GB.")
    if step0_ or learnt:
        json.dump(plain(dict(v=1, knobs=LEARNT if learnt else COULD, **A)), open(out, "w"), sort_keys=True); return A
    json.dump(plain(dict(v=1, count={k: v for k, v in count.items() if k != "by"}, photos=len(P), walls=len(walls), knobs=KNOBS, bars=BARS, **A)), open(out, "w"), sort_keys=True); return A


def plain(o):
    return {k: plain(v) for k, v in o.items()} if isinstance(o, dict) else [plain(v) for v in o] if isinstance(o, (list, tuple, np.ndarray)) else None if isinstance(o, (float, np.floating)) and not np.isfinite(o) else round(float(o), 4) if isinstance(o, (float, np.floating)) else int(o) if isinstance(o, np.integer) else bool(o) if isinstance(o, np.bool_) else o


def main(a):
    import argparse
    if a[:1] in (["--selftest"], ["--big"]):
        import wall_marks_yard as WY
        if a[1:2] == ["learnt"]:
            t = time.time(); kernels(); WY.learnt(print, min(4, os.cpu_count() or 1)); return print(f"wall_marks selftest learnt OK ({time.time() - t:.0f} s)")
        return WY.selftest() if a[0] == "--selftest" else WY.big(int(a[1]) if len(a) > 1 else 800)
    if a[:1] == ["--could-pool"]:
        import eave_show
        return eave_show.quietly(lambda: pool0(a[1:], say), say)
    p = argparse.ArgumentParser(prog="wall_marks.py", description="see the head of this file"); r = p.add_subparsers(dest="do", required=True).add_parser("run"); r.add_argument("out"); r.add_argument("made"); r.add_argument("--walk", nargs=3, required=True); r.add_argument("--twin", nargs=2); r.add_argument("--jobs", type=int, default=0); r.add_argument("--could", action="store_true"); r.add_argument("--learnt"); r.add_argument("--step0"); o = p.parse_args(a)
    import eave_show
    return eave_show.quietly(lambda: run(o.out, o.made, o.walk, o.twin, o.jobs, say, o.could, o.learnt, o.step0), say)      # (a failure says its class and its lines)


if __name__ == "__main__":
    main(sys.argv[1:])
