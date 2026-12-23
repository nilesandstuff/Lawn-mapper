"""
THE WALKS TIED BY THEIR OWN PHOTOS (core session, 2026-12-23; docs/TWIN-TUNING.md 6.19).

walk_graph.py lays all the walks of a map on one another by the shapes two sights share. On the real, wooded lot there are too
few: 1,400 to 2,700 upright patches a walk, most of them branches. But every walk keeps a photo about once a second, and two photos
of one place, taken on two walks, hold hundreds of the same marks: bark, stones, boards. Here each photo is matched to the
photos of the other walks (and of its own walk at another time) that stood near it looking the same way, and where enough
marks agree the two walks' frames are laid on one another THERE, by a turn about the upright, a shift and a height.

NOTHING BUT THE WALKS IN IT: their photos, their own depth, the phone's own sense of down. No twin, no lidar, no model, no paid
machine: OpenCV's SIFT on a free runner's processor.

    python -I scan/tools/photo_ties.py <out ties.npz> --walk <raw walk dir> <photos dir> <grids dir | -> [--walk ...] [--<knob> <v> ...]
    python -I scan/tools/photo_ties.py --selftest

  raw walk dir   the walk as the phone sent it, with onref.json (where the map has it today: ONLY to choose which photos to compare)
  photos dir     key-*.jpg
  grids dir      key-*.rdepth and .sdepth IN THE PICTURE'S OWN FRAME: a walk since 2026-12-13 as it is, an older one as tune_lag.py
                 mended it (keys' "left" names what could not be, which is not read)

HOW, a pair of photos at a time:
  1. SIFT marks on both; a mark is matched when it is each other's nearest and clearly nearer than the next (0.8).
  2. A mark with a depth is a point in its own walk's frame. Down is down in both, so what lies between the two frames is one turn
     about the upright and a shift: two marks with a depth in EITHER photo and their places in the other give it (two_points; a
     quarter of the marks have a depth, so asking it of both photos, as at first, threw most pairs away). Hundreds of such
     guesses are tried, each asked how many marks fall where the OTHER photo has them, both ways, within `px`.
  3. The best is made better by least squares on the photo's own pixels (a depth's error hardly enters where the two stood close),
     its unsureness read from the same sums, widened by how far the marks truly scatter and as if only one in `same` were its own.
  4. KEPT when enough marks agree, from enough of the picture, and far more than wrong matches would by luck.

THE FILE (numpy; private like every file of a walk): one row a tie, a and b two moments:
  wa, wb (rows of `walks`), ta, tb (s, the walks' own clocks), Pa (n,3) a point in a's session frame as [x, -z, y] (the middle of the marks
  that agreed), Pb (n,3) the same point in b's, turn (n,) rad: plan directions of a turned by it are b's (so on a map a's turn less
  b's turn is `turn`), sd (n,3): across the ground, height, m an axis, and turn, rad; marks (n,), apart (n,) m between the cameras.
The log: counts, inches, degrees and shares only; no photo is named.
"""
import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import tune_place as TP  # noqa: E402
from tune_prep import keys_of, on_map  # noqa: E402

IN, FT = 39.3701, 3.28084
NX, NY = 72, 128
KNOBS = dict(
    longer=1.02,                # the lens' length against what the phone says (docs/TWIN-TUNING.md 6.11: a straight lens 2% longer fits best)
    step=0.25,                  # m: a photo is left out when the phone had moved less than this and turned under 8 degrees since the last kept
    marks=2500,                 # SIFT marks a photo
    near=4.5,                   # m: two photos are compared when what lies 3 m before them is nearer than this
    facing=55.0,                # degrees between the ways they look, at most
    each=4,                     # photos of each other walk a photo is compared with
    own=2,                      # and of its own walk
    apart=60.0,                 # s: its own walk's only when so long before or after
    ratio=0.8,                  # a mark's nearest against its next
    px=6.0,                     # px of a 640 px tall picture: a mark agrees within this
    least=16,                   # marks that agree, at least
    share=0.25,                 # and of all that matched, at least this share
    spread=5,                   # and in so many of the picture's 24 parts (4 x 6)
    same=3.0,                   # marks near one another err together: as if one in so many had its own error
    floor=1.0,                  # in: no tie is surer than this across the ground (nor than 0.3 of it in height, 0.25 degree in turn)
    far=2.5,                    # m: a tie that puts the walks farther than this from where the map has them today is not kept
    tries=600, jobs=4, seed=0,
)


def say(s):
    print(s[:889], flush=True)


def cuts(v, q=(50, 80, 95), k=1., d=1):
    v = np.abs(np.asarray(v, float)); v = v[np.isfinite(v)]; return " / ".join(f"{x * k:.{d}f}" for x in np.percentile(v, q)) if len(v) else "none"


def spin(p, a):
    c, s = np.cos(a), np.sin(a); return np.stack([c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1]], -1)


def plan(p):
    """Session [x, y up, z] -> [x, -z, y]"""
    p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


AX = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])               # session -> plan axes


# ---------------------------------------------------------------- a photo

def depth_at(stem, left, uv, w, h):
    """The photo's own depth at marks uv (px): RANGE along the mark's ray, m, and how sure a share of it is; nan where the four cells
    about it part (an edge) or have none. The raw depth where it is sure of itself, else the smoothed."""
    out = np.full(len(uv), np.nan); x, y = uv[:, 0] / w * NX - .5, uv[:, 1] / h * NY - .5; i, j = np.clip(np.floor(x).astype(int), 0, NX - 2), np.clip(np.floor(y).astype(int), 0, NY - 2)
    n = NX * NY
    for kind in ("rdepth", "sdepth"):
        if kind in left or not os.path.exists(f"{stem}.{kind}"):
            continue
        a = np.fromfile(f"{stem}.{kind}", "<u2")
        if len(a) < 2 + n or a[0] != NX or a[1] != NY:
            continue
        d = a[2:2 + n].reshape(NY, NX) / 1000.; ok = d > .2
        if kind == "rdepth" and len(a) >= 2 + 2 * n:
            ok &= a[2 + n:2 + 2 * n].reshape(NY, NX) >= .3 * 255
        q = np.stack([d[j, i], d[j, i + 1], d[j + 1, i], d[j + 1, i + 1]], 1); g = np.stack([ok[j, i], ok[j, i + 1], ok[j + 1, i], ok[j + 1, i + 1]], 1).all(1)
        g &= q.max(1) < 1.12 * q.min(1); fx, fy = np.clip(x - i, 0, 1), np.clip(y - j, 0, 1)
        v = (q[:, 0] * (1 - fx) + q[:, 1] * fx) * (1 - fy) + (q[:, 2] * (1 - fx) + q[:, 3] * fx) * fy; k = np.isnan(out) & g; out[k] = v[k]
    return out


def look(a):
    """One photo's marks. -> uv (n,2) px, what they look like (n,128) f4 of length 1, their range (n,)"""
    import cv2
    cv2.setNumThreads(1); path, stem, left, w, h, K = a; g = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if g is None:
        return None
    g = cv2.createCLAHE(2.0, (6, 8)).apply(g); k, d = cv2.SIFT_create(nfeatures=int(K["marks"]), contrastThreshold=.015, edgeThreshold=12).detectAndCompute(g, None)
    if d is None or len(k) < 30:
        return None
    uv = np.array([p.pt for p in k]) * [w / g.shape[1], h / g.shape[0]] + 0; _, u = np.unique(np.round(uv, 1), axis=0, return_index=True); uv, d = uv[u], d[u].astype(np.float32)
    d = np.sqrt(d / np.maximum(d.sum(1, keepdims=True), 1e-6)); return uv.astype(np.float32), d, (depth_at(stem, left, uv, w, h) if stem else np.full(len(uv), np.nan)).astype(np.float32)


def read_walk(raw, photos, grids, K):
    """The photos of a walk worth comparing. -> dict(id, t, C (n,3) plan, R (n,3,3) camera (x right, y down, z ahead) to plan, lens, jobs, E: where the
    map has each: place (n,3), way it looks (n,3))"""
    ks, _ = keys_of(raw); at = on_map(raw); left = {}
    if grids != "-":
        for f in sorted(os.listdir(grids)):
            if f.startswith("keys-") and f.endswith(".json"):
                for k in json.load(open(os.path.join(grids, f))) or []:
                    left[k.get("name")] = set(k.get("left") or [])
    ks = [k for k in ks if os.path.exists(os.path.join(photos, k["name"])) and os.path.getsize(os.path.join(photos, k["name"])) > 1000]; ks.sort(key=lambda k: k["t"])
    out, last = [], None
    for k in ks:
        c, f = k["cv"][:3, 3], k["cv"][:3, 2]
        if last is not None and np.linalg.norm(c - last[0]) < K["step"] and f @ last[1] > math.cos(math.radians(8)):
            continue
        last = (c, f); out.append(k)
    tr, broken, _, _ = TP.read_path(raw); i = np.flatnonzero(broken); W = dict(id=os.path.basename(os.path.normpath(raw)).replace("raw-", ""), n=len(ks), bounds=(tr.t[i - 1] + tr.t[i]) / 2)
    if not out:
        return W | dict(t=np.zeros(0))
    cv = np.array([k["cv"] for k in out]); R = cv[:, :3, :3]; R = np.array([u @ v for u, _, v in map(np.linalg.svd, R)]); W["R"], W["C"], W["t"] = AX @ R, plan(cv[:, :3, 3]), np.array([k["t"] for k in out], float)
    W["lens"] = np.array([[k["lens"][0] * K["longer"], k["lens"][1] * K["longer"], k["lens"][2], k["lens"][3]] for k in out]); W["wh"] = np.array([[k["w"], k["h"]] for k in out], float)
    stem = lambda k: os.path.join(grids, k["name"].rsplit(".", 1)[0]) if grids != "-" else None  # noqa: E731
    W["jobs"] = [(os.path.join(photos, k["name"]), stem(k), left.get(k["name"], set()), k["w"], k["h"], K) for k in out]
    M = [at(k["odo"]) if at and np.isfinite(k.get("odo", np.nan)) else None for k in out]
    P = np.full((len(out), 3), np.nan); F = P.copy(); W["turn"] = np.full(len(out), np.nan); W["size"] = np.ones(len(out))
    for i, m in enumerate(M):
        if m is not None:
            s = np.linalg.norm(m[:3, 0]); P[i] = plan(m[:3, :3] @ cv[i, :3, 3] + m[:3, 3]); F[i] = plan(m[:3, :3] @ R[i][:, 2] / s); W["turn"][i], W["size"][i] = math.atan2(-m[2, 0], m[0, 0]), s
    W["place"], W["way"] = P, F; return W


def pairs(W, K):
    """Which photos to compare: near on today's map, looking the same way. -> rows (wa, ia, wb, ib)"""
    from scipy.spatial import cKDTree
    out = set(); A = [np.c_[x["place"][:, :2] + 3 * x["way"][:, :2]] if len(x["t"]) else np.zeros((0, 2)) for x in W]
    for a, x in enumerate(W):
        for b, y in enumerate(W):
            ok = np.flatnonzero(np.isfinite(A[b]).all(1)) if len(A[b]) else []
            if not len(ok) or not len(A[a]):
                continue
            T = cKDTree(A[b][ok]); most = int(K["own"] if a == b else K["each"])
            for i in np.flatnonzero(np.isfinite(A[a]).all(1)):
                j = ok[T.query_ball_point(A[a][i], K["near"])]
                if a == b:
                    j = j[np.abs(y["t"][j] - x["t"][i]) > K["apart"]]
                c = y["way"][j] @ x["way"][i]; j, c = j[c > math.cos(math.radians(K["facing"]))], c[c > math.cos(math.radians(K["facing"]))]
                if len(j):
                    d = np.linalg.norm(y["place"][j, :2] - x["place"][i, :2], axis=1) / 1.5 + np.degrees(np.arccos(np.clip(c, -1, 1))) / 20
                    took = []
                    for k in j[np.argsort(d)]:                 # (two seconds apart at least: neighbours say the same)
                        if all(abs(y["t"][k] - y["t"][q]) > 2 for q in took):
                            took.append(k); out.add((a, i, b, int(k)) if (a, i) < (b, int(k)) else (b, int(k), a, i))
                        if len(took) >= most:
                            break
    return sorted(out)


# ---------------------------------------------------------------- two photos

def alike(da, db, ratio):
    """Marks that are each other's nearest, and clearly. -> rows of a, rows of b"""
    s = da @ db.T; j = s.argmax(1); r = np.arange(len(s)); best = s[r, j]; back = s.argmax(0)[j] == r
    s[r, j] = -1; two = s.max(1); d1, d2 = np.sqrt(np.maximum(2 - 2 * best, 1e-9)), np.sqrt(np.maximum(2 - 2 * two, 1e-9)); k = back & (d1 < ratio * d2); return r[k], j[k]


def rays(uv, lens):
    d = np.stack([(uv[..., 0] - lens[2]) / lens[0], (uv[..., 1] - lens[3]) / lens[1], np.ones(uv.shape[:-1])], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)


def pixels(P, C, R, lens):
    """Points in a walk's plan frame as px of its photo; nan behind it"""
    q = (P - C) @ R; z = np.where(q[..., 2] > .1, q[..., 2], np.nan); return np.stack([q[..., 0] / z * lens[0] + lens[2], q[..., 1] / z * lens[1] + lens[3]], -1)


def carry(P, q, d):
    """Plan frame of a -> of b"""
    return np.c_[spin(P[:, :2], q), P[:, 2]] + d


def two_points(X, D, C):
    """What takes two known points to two sight lines when down is known: X (h,2,3) points of one frame, D (h,2,3) the lines they are seen along
    from C (3) in the other. -> turn (2h,), shift (2h,3): two answers each, nan where there is none"""
    a, b, c = D[..., 0], D[..., 1], D[..., 2]; x, y, z = X[..., 0], X[..., 1], X[..., 2]; o = 0 * a          # (line x (turned point + shift from C) = 0; unknown: cos, sin, the shift, 1)
    M = np.stack([np.stack([-c * y, -c * x, o, -c, b, b * z], -1), np.stack([c * x, -c * y, c, o, -a, -a * z], -1), np.stack([a * y - b * x, a * x + b * y, -b, a, o, o], -1)], 2).reshape(len(X), 6, 6)
    V = np.linalg.svd(M)[2][:, 4:]; p, q = V[:, 0], V[:, 1]                                                                     # every answer is u p + v q, its last 1, cos^2 + sin^2 = 1
    # last: u p5 + v q5 = 1. With e = the direction whose last is 0 and g one whose last is 1: g + k e
    n = p[:, 5] ** 2 + q[:, 5] ** 2
    with np.errstate(all="ignore"):
        g = (p * p[:, 5:6] + q * q[:, 5:6]) / n[:, None]; e = p * q[:, 5:6] - q * p[:, 5:6]; A = (e[:, :2] ** 2).sum(1); B = (g[:, :2] * e[:, :2]).sum(1); G = (g[:, :2] ** 2).sum(1) - 1; h = np.sqrt(B * B - A * G)
        S = np.concatenate([g + ((-B + w * h) / A)[:, None] * e for w in (1, -1)])
    return np.arctan2(S[:, 1], S[:, 0]), S[:, 2:5] + C


def between(ua, ub, za, zb, A, B, K, rng):
    """What lies between two walks' frames where these two photos were taken: ua, ub the matched marks (px), za, zb their ranges, A, B = (C, R, lens,
    height px). -> dict(q, d, sd (3), marks, share, miss px, mid (3) in a's frame) or None"""
    (Ca, Ra, La, Ha), (Cb, Rb, Lb, Hb) = A, B; Pa, Pb = Ca + (rays(ua, La) @ Ra.T) * za[:, None], Cb + (rays(ub, Lb) @ Rb.T) * zb[:, None]; ga, gb = np.isfinite(za), np.isfinite(zb); n = len(ua)
    if min(int(ga.sum()) + int(gb.sum()), n) < K["least"] * .6:
        return None
    tol = np.array([K["px"] * Hb / 640, K["px"] * Ha / 640])

    def miss(q, d):
        """px each mark misses by, the kinder of the two ways round (H, n)"""
        q, d = np.atleast_1d(q), np.atleast_2d(d); e = np.full((len(q), n), np.inf); c, s = np.cos(q)[:, None], np.sin(q)[:, None]
        X = np.stack([c * Pa[:, 0] - s * Pa[:, 1] + d[:, :1], s * Pa[:, 0] + c * Pa[:, 1] + d[:, 1:2], Pa[:, 2] + d[:, 2:3]], -1); f = np.linalg.norm(pixels(X, Cb, Rb, Lb) - ub, axis=-1) / tol[0]; e = np.fmin(e, f)
        Y = Pb[None] - d[:, None]; Y = np.stack([c * Y[..., 0] + s * Y[..., 1], -s * Y[..., 0] + c * Y[..., 1], Y[..., 2]], -1); f = np.linalg.norm(pixels(Y, Ca, Ra, La) - ua, axis=-1) / tol[1]; return np.fmin(e, f)
    Q, S, h = [], [], int(K["tries"]) // 2; Da, Db = rays(ua, La) @ Ra.T, rays(ub, Lb) @ Rb.T
    for P, ok, D, C, way in ((Pa, ga, Db, Cb, 1), (Pb, gb, Da, Ca, -1)):
        m = np.flatnonzero(ok)
        if len(m) < 4:
            continue
        i, j = (rng.choice(m, h) for _ in range(2)); f = np.linalg.norm(P[i, :2] - P[j, :2], axis=1) > .25; i, j = i[f], j[f]
        if not len(i):
            continue
        q, d = two_points(np.stack([P[i], P[j]], 1), np.stack([D[i], D[j]], 1), C); f = np.isfinite(q) & np.isfinite(d).all(1); q, d = q[f], d[f]
        if way < 0:                                         # b's points on a's lines: the other way round
            q, d = -q, -carry_many(d, -q)
        Q.append(q); S.append(d)
    if not Q or not sum(map(len, Q)):
        return None
    q, d = np.concatenate(Q), np.concatenate(S); e = miss(q, d); s = np.maximum(0, 1 - e ** 2).sum(1); b = int(s.argmax())
    if (e[b] < 1).sum() < .7 * K["least"]:
        return None
    q, d = float(q[b]), d[b]
    # made better on the pixels: a mark's depth is its own, so it is asked across both photos with what its depth could be off (3.5%) let go of
    for it in range(12):
        J, r, w, g = [], [], [], []
        for P, ok, C, R, L, u_, t, way in ((Pa, ga, Cb, Rb, Lb, ub, tol[0], 1), (Pb, gb, Ca, Ra, La, ua, tol[1], -1)):
            m = np.flatnonzero(ok); X = carry(P[m], q, d) if way > 0 else np.c_[spin(P[m, :2] - d[:2], -q), P[m, 2] - d[2]]; o = carry((Ca if way > 0 else Cb)[None], q, d) if way > 0 else np.c_[spin(Cb[None, :2] - d[:2], -q), Cb[None, 2] - d[2]]
            Q = (X - C) @ R; z = np.maximum(Q[:, 2], .1); p = np.stack([Q[:, 0] / z * L[0] + L[2], Q[:, 1] / z * L[1] + L[3]], 1); e = (p - u_[m]) / t
            D = np.zeros((len(m), 2, 3)); D[:, 0, 0], D[:, 0, 2], D[:, 1, 1], D[:, 1, 2] = L[0] / z, -L[0] * Q[:, 0] / z ** 2, L[1] / z, -L[1] * Q[:, 1] / z ** 2; D = D @ R.T / t        # px by a move of X
            if way > 0:
                dq = np.stack([-(X[:, 1] - d[1]), X[:, 0] - d[0], 0 * z], 1); G = np.concatenate([(D @ dq[:, :, None]), D], 2)
            else:
                dq = np.stack([X[:, 1], -X[:, 0], 0 * z], 1); c, s = math.cos(q), math.sin(q); G = np.concatenate([D @ dq[:, :, None], -D @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])], 2)
            a = (D @ ((X - o) * .035)[:, :, None])[:, :, 0]                                               # px by 3.5% of its depth
            V = np.eye(2)[None] * (1.5 / K["px"]) ** 2 + a[:, :, None] * a[:, None, :]; I = np.linalg.inv(V); c2 = (e[:, None] @ I @ e[:, :, None])[:, 0, 0]; near = np.linalg.norm(e, axis=1) < 3
            J.append(G); r.append(e); w.append(I * (near / (1 + c2 / 6) ** 2)[:, None, None]); g.append((m, c2, near))
        J, r, w = np.concatenate(J), np.concatenate(r), np.concatenate(w); H = np.einsum("nai,nab,nbj->ij", J, w, J) + 1e-6 * np.eye(4); x = -np.linalg.solve(H, np.einsum("nai,nab,nb->i", J, w, r))
        q += float(x[0]); d = d + x[1:]
        if abs(x[0]) < 1e-5 and np.abs(x[1:]).max() < 1e-4:
            break
    good = np.zeros(n, bool); chi = np.full(n, np.nan)
    for m, c2, near in g:
        good[m] |= (c2 < 9) & near; chi[m] = np.fmin(chi[m], c2)
    good &= miss(q, d)[0] < 1.6; N = int(good.sum())
    if N < K["least"] or N < K["share"] * n:
        return None
    h = np.unique((np.clip(ua[good, 0] / (2 * La[2]) * 4, 0, 3.99).astype(int) * 6 + np.clip(ua[good, 1] / (2 * La[3]) * 6, 0, 5.99).astype(int)))
    if len(h) < K["spread"]:
        return None
    have = good & ga; P = Pa.copy(); lack = good & ~ga; back = np.c_[spin(Pb[:, :2] - d[:2], -q), Pb[:, 2] - d[2]]; P[lack] = back[lack]; w_ = 1 / np.maximum(np.where(have, za, zb), 1.)[good] ** 2; mid = (P[good] * w_[:, None]).sum(0) / w_.sum()
    # unsureness at the middle of the marks, where turn and shift part
    T = np.eye(4); T[1:3, 0] = -np.array([-(spin(mid[:2], q))[1], spin(mid[:2], q)[0]]); V = np.linalg.inv(T.T @ H @ T) * max(1., float(np.nanmean(np.minimum(chi[good], 9))) / 2) * K["same"]      # T: (turn, move of the middle) -> (turn, d)
    sd = np.sqrt(np.maximum(np.r_[(V[1, 1] + V[2, 2]) / 2, V[3, 3], V[0, 0]], 0)); f = K["floor"] / IN; sd = np.hypot(sd, [f, .3 * f, math.radians(.25)]); return dict(q=q, d=d, sd=sd, marks=N, share=N / n, mid=mid, miss=float(np.median(miss(q, d)[0][good]) * K["px"]))


def carry_many(P, q):
    return np.c_[spin(P[:, :2], q), P[:, 2]]


NOW = {}


def one(job):
    a, i, b, j = job; W, L, K = NOW["W"], NOW["L"], NOW["K"]; x, y = L[a][i], L[b][j]
    if x is None or y is None:
        return None
    r, s = alike(x[1], y[1], K["ratio"])
    if len(r) < K["least"]:
        return (len(r), None)
    cam = lambda w, k: (W[w]["C"][k], W[w]["R"][k], W[w]["lens"][k], W[w]["wh"][k, 1])  # noqa: E731
    try:
        T = between(x[0][r].astype(float), y[0][s].astype(float), x[2][r].astype(float), y[2][s].astype(float), cam(a, i), cam(b, j), K, np.random.default_rng([int(K["seed"]), a, i, b, j]))
    except np.linalg.LinAlgError:
        T = None
    return (len(r), T)


def shared(f, jobs, n, chunk=8):
    if n <= 1:
        return [f(j) for j in jobs]
    import multiprocessing as mp
    with mp.get_context("fork").Pool(n) as pool:
        return pool.map(f, jobs, chunksize=chunk)


def run(out, walks, K, say=say):
    t0 = time.time(); W = [read_walk(*w, K) for w in walks]; J = int(K["jobs"])
    say("THE WALKS TIED BY THEIR OWN PHOTOS. Set to: " + ", ".join(f"{k} {v:g}" for k, v in K.items()) + ".")
    L = []
    for x in W:
        got = shared(look, x["jobs"], J) if len(x["t"]) else []; L.append(got); n = [len(g[0]) for g in got if g]; z = [np.isfinite(g[2]).mean() for g in got if g]
        say(f"  walk {x['id']}: {x['n']} photos{'' if not len(x['t']) else ' of ' + ' x '.join(str(int(v)) for v in x['wh'][0])}, {len(got)} compared; {int(np.median(n)) if n else 0} marks in the middle one, {100 * (np.mean(z) if z else 0):.0f}% of them with a depth; {int(np.isfinite(x['place'][:, 0]).sum()) if len(x['t']) else 0} on the map.")
    todo = pairs(W, K); t1 = time.time(); NOW.update(W=W, L=L, K=K); got = shared(one, todo, J, 32); T = []; n = 0
    for (a, i, b, j), g in zip(todo, got):
        n += bool(g)
        if not g or not g[1]:
            continue
        t, x, y = g[1], W[a], W[b]; Pb = carry(t["mid"][None], t["q"], t["d"])[0]
        on = lambda w, k, P: np.r_[spin((P - w["C"][k])[:2] * w["size"][k], w["turn"][k]) + w["place"][k, :2]]  # noqa: E731
        T.append(dict(wa=a, wb=b, ta=x["t"][i], tb=y["t"][j], Pa=t["mid"], Pb=Pb, turn=t["q"], sd=t["sd"], marks=t["marks"], share=t["share"], miss=t["miss"], today=np.linalg.norm(on(x, i, t["mid"]) - on(y, j, Pb)),
                      apart=np.linalg.norm(carry(x["C"][i][None], t["q"], t["d"])[0] - y["C"][j])))
    far = [t for t in T if not t["today"] < K["far"]]; T = [t for t in T if t["today"] < K["far"]]
    say(f"PAIRS: {len(todo):,} compared ({t1 - t0:.0f} s to read, {time.time() - t1:.0f} s to compare); {len(T) + len(far):,} agree ({100 * (len(T) + len(far)) / max(1, len(todo)):.0f}%), {len(far)} of them put the walks over {K['far'] * FT:.0f} ft from where the map has them: left out.")
    Z = {k: np.array([t[k] for t in T], dt).reshape(len(T), *sh) for k, dt, sh in (("wa", int, ()), ("wb", int, ()), ("ta", float, ()), ("tb", float, ()), ("Pa", float, (3,)), ("Pb", float, (3,)), ("turn", float, ()), ("sd", float, (3,)), ("marks", int, ()), ("miss", float, ()), ("today", float, ()), ("apart", float, ()))}
    np.savez_compressed(out, walks=np.array([x["id"] for x in W]), **Z)
    if len(T):
        two = Z["wa"] != Z["wb"]
        say(f"TIES: {two.sum():,} between walks, {(~two).sum():,} of a walk to itself; marks agreeing 50 / 80 / 95%: {cuts(Z['marks'], d=0)}, off by {cuts(Z['miss'])} px; the cameras {cuts(Z['apart'], k=FT)} ft apart; each said sure to {cuts(Z['sd'][:, 0], k=IN)} in across, {cuts(Z['sd'][:, 1], k=IN)} in height, {cuts(Z['sd'][:, 2], k=180 / np.pi, d=2)} deg.")
        for a, x in enumerate(W):
            m = (Z["wa"] == a) | (Z["wb"] == a); t = np.concatenate([Z["ta"][m & (Z["wa"] == a)], Z["tb"][m & (Z["wb"] == a)]]); s = np.unique(np.floor(t / 10)); al = max(1, int((x["t"][-1] - x["t"][0]) / 10)) if len(x["t"]) else 1
            say(f"  walk {x['id']}: {m.sum():,} ties, to " + ", ".join(f"{W[b]['id'] if b != a else 'itself'} {(((Z['wa'] == a) & (Z['wb'] == b)) | ((Z['wa'] == b) & (Z['wb'] == a))).sum()}" for b in range(len(W))) + f"; {100 * min(1, len(s) / al):.0f}% of its ten seconds hold one.")
        say(f"WHERE THE MAP HAS THE TIED PLACES TODAY: the two walks stand {cuts(Z['today'][two], k=IN)} in apart there (50 / 80 / 95%).")
        e, y, h = agree(Z)
        say(f"DO TIES SAY THE SAME? One against another between the same two spells of 6 s ({len(e):,} such): {cuts(e, k=IN)} in, {cuts(h, k=IN)} in height, {cuts(np.degrees(y))} deg (two ties' errors together, and the phone's few steps between).")
    else:
        say("NO TIES.")
    say(f"{time.time() - t0:.0f} s."); return Z


def agree(Z):
    """Ties between the same two spells: how far one puts the other's point. -> m across, rad, m in height"""
    k = np.stack([Z["wa"], Z["wb"], np.floor(Z["ta"] / 6), np.floor(Z["tb"] / 6)], 1); _, g = np.unique(k, axis=0, return_inverse=True); g = g.ravel(); o = np.argsort(g, kind="stable"); m = np.flatnonzero(np.diff(g[o]) == 0); a, b = o[m], o[m + 1]
    X = spin(Z["Pa"][b][:, :2] - Z["Pa"][a][:, :2], Z["turn"][a]) + Z["Pb"][a][:, :2] - Z["Pb"][b][:, :2]
    return np.linalg.norm(X, axis=1), (Z["turn"][a] - Z["turn"][b] + np.pi) % (2 * np.pi) - np.pi, Z["Pa"][b][:, 2] - Z["Pa"][a][:, 2] + Z["Pb"][a][:, 2] - Z["Pb"][b][:, 2]


# ---------------------------------------------------------------- the self-test

def selftest():
    import tempfile
    rng = np.random.default_rng(2); K = dict(KNOBS); t0 = time.time(); lens = np.array([450., 450, 240, 320])

    def cam(c, yaw, pitch):
        """Plan frame: looks along yaw, pitched up"""
        f = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)]); r = np.array([math.sin(yaw), -math.cos(yaw), 0]); return np.asarray(c, float), np.stack([r, np.cross(f, r), f], 1)
    # 1. THE SUMS: marks in the open, the depth 3% out and noisy, half the matches wrong. The answer, and whether it knows how sure it is
    E, S = [], []
    for go in range(120):
        q, d = rng.uniform(-3, 3), rng.uniform(-9, 9, 3) * [1, 1, .1]; Ca, Ra = cam([0, 0, 1.5], .3, -.1); P = Ca + (rays(rng.uniform([20, 20], [460, 620], (90, 2)), lens) @ Ra.T) * rng.uniform(1.5, 7, (90, 1))
        m = P.mean(0); c0, R0 = cam([*rng.normal(0, .8, 2), 1.5 + rng.normal(0, .2)], .3 + rng.normal(0, .25), -.1 + rng.normal(0, .15))          # b's camera, in a's frame
        Cb = carry(c0[None], q, d)[0]; Rb = np.stack([np.r_[spin(R0[:2, k], q), R0[2, k]] for k in range(3)], 1); X = carry(P, q, d)
        ua, ub = pixels(P, Ca, Ra, lens) + rng.normal(0, .8, (90, 2)), pixels(X, Cb, Rb, lens) + rng.normal(0, .8, (90, 2)); bad = np.isnan(ub).any(1) | (rng.uniform(size=90) < .45); ub[bad] = rng.uniform([0, 0], [480, 640], (bad.sum(), 2))
        za, zb = (np.linalg.norm(p - c, axis=1) * (1 + rng.normal(0, .015)) * (1 + rng.normal(0, .03, 90)) for p, c in ((P, Ca), (X, Cb))); za[rng.uniform(size=90) < .3] = np.nan; zb[rng.uniform(size=90) < .3] = np.nan
        T = between(ua, ub, za, zb, (Ca, Ra, lens, 640.), (Cb, Rb, lens, 640.), K, rng)
        if T:
            e = carry(T["mid"][None], T["q"], T["d"])[0] - carry(T["mid"][None], q, d)[0]; E.append([np.hypot(*e[:2]) / math.sqrt(2), abs(e[2]), abs((T["q"] - q + np.pi) % (2 * np.pi) - np.pi)]); S.append(T["sd"])
    E, S = np.array(E), np.array(S); z = np.median(E / S, 0)
    assert len(E) > 100 and np.median(E[:, 0]) * IN < 1.2 and np.percentile(E[:, 0], 95) * IN < 4 and (z < 1.1).all() and (z > .15).all(), (len(E), np.median(E, 0) * IN, np.percentile(E, 95, 0) * IN, z)
    # wrong matches alone never make a tie
    none = 0
    for go in range(1500):
        A = cam([0, 0, 1.5], .3, 0); u = rng.uniform([0, 0], [480, 640], (80, 2)); v = rng.uniform([0, 0], [480, 640], (80, 2)); none += between(u, v, rng.uniform(1, 7, 80), rng.uniform(1, 7, 80), (*A, lens, 640.), (*A, lens, 640.), K, rng) is not None
    assert none == 0, none
    say(f"  1. the sums: {len(E)} of 120 pairs tied, off {cuts(E[:, 0], k=IN)} in an axis, {cuts(E[:, 1], k=IN)} in height, {cuts(np.degrees(E[:, 2]), d=2)} deg; error over what was said {z[0]:.2f} / {z[1]:.2f} / {z[2]:.2f}; 0 of 1,500 made of wrong matches")
    # 2. WHOLE WALKS: a room of painted walls and floor, photographed on two walks whose frames lie anyhow
    import cv2
    cv2.setNumThreads(1)                                    # (its own threads do not live through a fork)
    with tempfile.TemporaryDirectory() as D:
        tex = [cv2.GaussianBlur(rng.integers(0, 255, (1600, 1600), np.uint8), (0, 0), s) for s in (2.5, 2.5, 2.5, 2.5, 2.5)]; tex = [cv2.normalize(a, None, 0, 255, cv2.NORM_MINMAX) for a in tex]; B = 5.
        uu = np.stack(np.meshgrid(np.arange(480) + .5, np.arange(640) + .5), -1).astype(float)

        def shot(C, R):
            D_ = rays(uu, lens) @ R.T; r = np.full(uu.shape[:2], np.inf); im = np.zeros(uu.shape[:2], np.uint8)
            for k, (ax, at) in enumerate(((0, B), (0, -B), (1, B), (1, -B), (2, 0.))):
                with np.errstate(all="ignore"):
                    t = (at - C[ax]) / D_[..., ax]
                X = C + D_ * t[..., None]; o = [a for a in range(3) if a != ax]; ok = (t > 0) & (t < r); p = np.clip((X[..., o] + [B, B if ax == 2 else 0]) / (2 * B) * 1599, 0, 1599)
                v = cv2.remap(tex[k], p[..., 0].astype(np.float32), p[..., 1].astype(np.float32), cv2.INTER_LINEAR); im[ok] = v[ok]; r = np.where(ok, t, r)
            return im, r
        walks, true = [], []
        for w, (q, d) in enumerate(((0., np.zeros(3)), (1.1, np.array([3., -2, .4])))):
            raw = f"{D}/raw-{w + 1}"; os.makedirs(raw); keys, tr = [], []; a0 = math.radians(5)
            for i in range(24):
                a = 2 * math.pi * i / 24 + .1 * w; C, R = cam([2.2 * math.cos(a) + .3 * w, 2.2 * math.sin(a), 1.5 + .1 * w], a, -.12); im, r = shot(C, R); cv2.imwrite(f"{raw}/key-{i:04d}.jpg", im)
                g = r[2:640:5, 3:480:6][:NY, :NX] if False else cv2.resize(r.astype(np.float32), (NX, NY), interpolation=cv2.INTER_NEAREST); np.r_[np.array([NX, NY]), np.round(g.ravel() * 1000), np.full(NX * NY, 255)].astype("<u2").tofile(f"{raw}/key-{i:04d}.rdepth")
                Cs, Rs = carry(C[None], q, d)[0], np.stack([np.r_[spin(R[:2, k], q), R[2, k]] for k in range(3)], 1); c2w = np.eye(4); c2w[:3, :3] = AX.T @ Rs @ np.diag([1, -1, -1.]); c2w[:3, 3] = AX.T @ Cs; t = 1 + 1.0 * i
                Pr = np.zeros((4, 4)); Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2 * lens[0] / 480 / K["longer"], 2 * lens[1] / 640 / K["longer"], -1, -.1, -1
                keys.append(dict(name=f"key-{i:04d}.jpg", t=t, odo=.6 * i, w=480, h=640, view=np.linalg.inv(c2w).T.ravel().tolist(), proj=Pr.T.ravel().tolist())); tr += [[t + .2 * k, .6 * i + .12 * k, *(AX.T @ Cs), 0, 0, 0, 1, 0] for k in range(5)]
            json.dump(keys, open(f"{raw}/keys-0000.json", "w")); np.array(tr, "<f4").tofile(f"{raw}/track-0000.bin"); m = spin(d[None, :2], -q)[0]
            json.dump(dict(windows=[dict(c=float(c), M=dict(theta=-q + .02 * w, tx=float(-m[0]) + .3 * w, ty=float(-m[1]) - .2 * w, s=1.)) for c in np.arange(0, 20, 5.)]), open(f"{raw}/onref.json", "w")); walks.append((raw, raw, raw)); true.append((q, d))
        said = []; Z = run(f"{D}/ties.npz", walks, dict(K, jobs=2), say=said.append); two = (Z["wa"] == 0) & (Z["wb"] == 1); assert two.sum() >= 12, said
        X = carry(Z["Pa"][two], true[1][0], true[1][1]); e = np.linalg.norm((X - Z["Pb"][two])[:, :2], axis=1) * IN; assert np.median(e) < 1.5 and np.abs(np.degrees(Z["turn"][two] - true[1][0])).max() < 2, (e, np.degrees(Z["turn"][two] - true[1][0]))
        assert all(len(s) < 890 and ".jpg" not in s and "key-" not in s for s in said)
        say(f"  2. two walks of a painted room, frames 63 deg and 12 ft apart: {two.sum()} ties, off {cuts(e)} in")
    say(f"photo_ties: ok ({time.time() - t0:.0f} s)")


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    K, walks, rest, i = dict(KNOBS), [], [], 0
    while i < len(a):
        if a[i] == "--walk" and i + 3 < len(a) + 0:
            walks.append(tuple(a[i + 1:i + 4])); i += 4; continue
        if a[i].startswith("--") and a[i][2:] in K and i + 1 < len(a):
            K[a[i][2:]] = float(a[i + 1]); i += 2; continue
        rest.append(a[i]); i += 1
    if len(rest) != 1 or not walks:
        print(__doc__); print("knobs: " + ", ".join(f"--{k} {v}" for k, v in KNOBS.items())); return 1
    run(rest[0], walks, K); return 0


if __name__ == "__main__":
    sys.exit(main())
