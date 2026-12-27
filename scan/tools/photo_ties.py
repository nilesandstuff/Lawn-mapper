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
                 NEVER AFTER twin-onref.mjs HAS MOVED IT (a folder with ground-own.bin is refused)
  photos dir     key-*.jpg
  grids dir      key-*.rdepth and .sdepth IN THE PICTURE'S OWN FRAME, and the keys-*.json that say so: a walk since 2026-12-13 as it is, an
                 older one as tune_lag.py mended it (keys' "left" names what could not be). A grid whose key does not say re = 1 is not
                 read: an old one lies 4 degrees off its picture in the middle and 20 on one in twenty. - : none; such a walk is tied by the others' depth

HOW, a pair of photos at a time:
  1. SIFT marks on both; a mark is matched when it is each other's nearest and clearly nearer than the next (0.8), in either photo.
  2. A mark with a depth is a point in its own walk's frame. Down is down in both, so what lies between the two frames is one turn
     about the upright and a shift: two marks with a depth in EITHER photo and their places in the other give it (two_points; a
     quarter of the marks have a depth, so asking it of both photos, as at first, threw most pairs away). Hundreds of such
     guesses are tried, each asked how many marks fall where the OTHER photo has them, both ways, within `px`.
  3. The best is made better by least squares on the photo's own pixels (a depth's error hardly enters where the two stood close),
     its unsureness read from the same sums, widened by how far the marks truly scatter, as if only one in `same` were its own, and by what all
     the marks of a photo share (its depth 2% out, its down 0.2 degree).
  4. KEPT when enough marks agree, from enough of the picture, and far more than wrong matches would by luck.
  5. AND THEN LEFT OUT, each reason counted in the log: too far from the map or turned against it, a walk too far from itself, too unsure, the two
     photos' own depths against it, other ties of the same two walks near by against it (jury), and a part of a walk that one small thing alone ties.

WHAT IT WAS ATTACKED WITH (2026-12-23, made-up yards and walks, no real data). Never one over on a picket or board fence, siding, brick or tiles, each like the
next: no tie in 1,300 pairs, and where each had its own grain 230 ties in 1,500 pairs, none out by one (what is alike has no clear nearest). WRONG AND
SURE OF THEMSELVES: a thing full of marks that was MOVED between two walks, two like things side by side, and what windows mirror where the depth has the
glass (off by 9 to 60 in, said sure to 1.5). No single pair of photos can tell; the jury does where other ties stand near, the depths for a
quarter of the mirrors, and `thing` where the moved one is all there is. A LOT WHERE ALL THAT CAN BE MATCHED WAS MOVED ALIKE is tied wrong and nothing here says so. A photo whose own pose is 0.3 s late is 13 in out and says 1.2.

THE FILE (numpy; private like every file of a walk): one row a tie, a and b two moments:
  wa, wb (rows of `walks`), ta, tb (s, the walks' own clocks), Pa (n,3) a point in a's session frame as [x, -z, y] (the middle of the marks
  that agreed), Pb (n,3) the same point in b's, turn (n,) rad: plan directions of a turned by it are b's (so on a map a's turn less
  b's turn is `turn`), sd (n,3): across the ground, height, m an axis, and turn, rad; marks (n,), apart (n,) m between the cameras; miss px, share, today (m the
  map has the two apart), twist (rad, the same of the turn); wide (n,) m of ground the marks span; fit, cells: the share of the depths' cells that agree, of how
  many; voices (n,): spells of other ties of the same two walks that say the same (0: nobody near to ask). And
  of the whole: wild, per cent the jury found wrong of the `asked` it could ask about.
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
    each=6,                     # photos of each other walk a photo is compared with (6 and 3: the setting judged by the twin, 6.19)
    own=3,                      # and of its own walk
    most=80000,                 # pairs compared in all: with more, `each` and `own` are cut down until they fit (ten walks of 270 to 860 photos made 59,000)
    apart=60.0,                 # s: its own walk's only when so long before or after
    ratio=0.8,                  # a mark's nearest against its next
    px=6.0,                     # px of a 640 px tall picture: a mark agrees within this
    least=16,                   # marks that agree, at least
    share=0.25,                 # and of all that matched, at least this share
    spread=5,                   # and in so many of the picture's 24 parts (4 x 6)
    same=3.0,                   # marks near one another err together: as if one in so many had its own error
    floor=1.0,                  # in: no tie is surer than this across the ground (nor than 0.3 of it in height, 0.25 degree in turn)
    loose=4.0,                  # in: a tie less sure than this across the ground is not kept (marks that all lie far off hold the turn and not the place)
    fit=0.3,                    # and one whose two photos' own depths, laid on one another by it, agree on less than this share of their cells
    far=2.5,                    # m: a tie that puts the walks farther than this from where the map has them today is not kept
    twist=15.0,                 # degrees: nor one that turns them by more than this against the map
    strayed=2.0,                # m: nor one that puts a walk so far from ITSELF, the tracking never lost between (the path of a whole walk bends by inches, a bad one by feet)
    tell=18.0,                  # in: THE JURY: another tie of the same two walks may speak for or against a tie when the phone's own wander between the two is under this
    alone=5.0,                  # per cent: when the jury found more than this wrong of those it could ask about (or could ask about fewer than 20), a tie nobody
                                # speaks for is not kept either
    mess=50.0,                  # per cent: and with more than this found wrong none of them is: the photos' own places must be out, not a match here and there
    thing=4.5,                  # m: a part of a walk tied to the others by nothing wider than this in all may have been tied by one thing that was moved
    tries=600, jobs=4, seed=0,
    again=0,                    # 1: A WALK THE MAP HAS SEVERAL YARDS OUT (2026-12-25, docs/LIDAR-GATES.md row 20): `far` threw out the very ties that say so. A tie past
                                # it, and under twice it, that fails nothing else is asked again before the jury and kept when two spells speak for it for each one against,
                                # and two at the least. Once a night: so moved, the walk lies within `far` for the next
    wide=0,                     # 1: A START BY THE PHONE'S OWN TRAIL ALONE, up to 30 ft and 8 degrees between two walks (2026-12-25, trail_start.py; the bench alone, with near, far
                                # and each let out). The photos nearest on such a map are not the likeliest, so they are taken by lot from all within `near`; and the ties are too thin
                                # to have neighbours to ask, so one nobody speaks for stays: trail_start.py puts each WALK's ties to the vote as a whole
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
    """The photo's own depth at marks uv (px): RANGE along the mark's ray, m; nan where the four cells about it part (an edge) or have
    none. The raw depth where it is sure of itself, else the smoothed. -> ranges, and the raw grid's sure cells (NY, NX) m, 0 none"""
    out = np.full(len(uv), np.nan); x, y = uv[:, 0] / w * NX - .5, uv[:, 1] / h * NY - .5; i, j = np.clip(np.floor(x).astype(int), 0, NX - 2), np.clip(np.floor(y).astype(int), 0, NY - 2)
    n = NX * NY; raw = np.zeros((NY, NX), np.float32)
    for kind in ("rdepth", "sdepth"):
        if kind in left or not os.path.exists(f"{stem}.{kind}"):
            continue
        a = np.fromfile(f"{stem}.{kind}", "<u2")
        if len(a) < 2 + n or a[0] != NX or a[1] != NY:
            continue
        d = a[2:2 + n].reshape(NY, NX) / 1000.; ok = d > .2
        if kind == "rdepth":
            ok &= a[2 + n:2 + 2 * n].reshape(NY, NX) >= .3 * 255 if len(a) >= 2 + 2 * n else True; raw = np.where(ok, d, 0).astype(np.float32)
        q = np.stack([d[j, i], d[j, i + 1], d[j + 1, i], d[j + 1, i + 1]], 1); g = np.stack([ok[j, i], ok[j, i + 1], ok[j + 1, i], ok[j + 1, i + 1]], 1).all(1)
        g &= q.max(1) < 1.12 * q.min(1); fx, fy = np.clip(x - i, 0, 1), np.clip(y - j, 0, 1)
        v = (q[:, 0] * (1 - fx) + q[:, 1] * fx) * (1 - fy) + (q[:, 2] * (1 - fx) + q[:, 3] * fx) * fy; k = np.isnan(out) & g; out[k] = v[k]
    return out, raw


def look(a):
    """One photo's marks. -> uv (n,2) px, what they look like (n,128), a byte each (ten walks' photos must fit in 16 GB), their range (n,), the depth's sure cells"""
    import cv2
    cv2.setNumThreads(1); path, stem, left, w, h, K = a; g = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if g is None or abs(math.log(g.shape[1] / g.shape[0] * h / w)) > .05:          # (not a picture, or not of the shape its key says: turned, or cut)
        return None
    g = cv2.createCLAHE(2.0, (6, 8)).apply(g); k, d = cv2.SIFT_create(nfeatures=int(K["marks"]), contrastThreshold=.015, edgeThreshold=12).detectAndCompute(g, None)
    if d is None or len(k) < 30:
        return None
    uv = np.array([p.pt for p in k]) * [w / g.shape[1], h / g.shape[0]]; _, u = np.unique(np.round(uv, 1), axis=0, return_index=True); uv, d = uv[u], d[u]
    z, raw = depth_at(stem, left, uv, w, h) if stem else (np.full(len(uv), np.nan), None); return uv.astype(np.float32), np.clip(np.round(d), 0, 255).astype(np.uint8), z.astype(np.float32), raw


def root(d):
    """What a mark looks like, f4 of length 1 (each figure's square root: a strong edge counts for less)"""
    d = d.astype(np.float32); return np.sqrt(d / np.maximum(d.sum(1, keepdims=True), 1e-6))


def read_walk(raw, photos, grids, K):
    """The photos of a walk worth comparing. -> dict(id, t, C (n,3) plan, R (n,3,3) camera (x right, y down, z ahead) to plan, lens, jobs, E: where the
    map has each: place (n,3), way it looks (n,3))"""
    if os.path.exists(os.path.join(raw, "ground-own.bin")):
        raise ValueError("moved on to the map already (twin-onref.mjs moveTwin): the walk as the phone sent it is wanted")
    ks, _ = keys_of(raw); at = on_map(raw); left, own = {}, False
    if grids != "-":                                        # which grids are in the picture's own frame: its key says so (re 1; tune_lag.py's "left" what is not)
        for f in sorted(os.listdir(grids)):
            if f.startswith("keys-") and f.endswith(".json"):
                for k in json.load(open(os.path.join(grids, f))) or []:
                    own |= k.get("re") == 1; left[k.get("name")] = {"rdepth", "sdepth"} if k.get("re") == 0 else set(k.get("left") or [])
        grids = grids if own else "-"                       # AN OLD WALK'S GRIDS, NEVER MENDED, lie degrees off their pictures: not read
    ks = [k for k in ks if os.path.exists(os.path.join(photos, k["name"])) and os.path.getsize(os.path.join(photos, k["name"])) > 1000]; ks.sort(key=lambda k: k["t"])
    out, last = [], None
    for k in ks:
        c, f = k["cv"][:3, 3], k["cv"][:3, 2]
        if last is not None and np.linalg.norm(c - last[0]) < K["step"] and f @ last[1] > math.cos(math.radians(8)):
            continue
        last = (c, f); out.append(k)
    tr, broken, _, _ = TP.read_path(raw); i = np.flatnonzero(broken); W = dict(id=os.path.basename(os.path.normpath(raw)).replace("raw-", ""), n=len(ks), grids=grids != "-", bounds=(tr.t[i - 1] + tr.t[i]) / 2)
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
    """pairs_of, with fewer photos each when there would be too many. -> rows, how many others each was given"""
    each, own = K["each"], K["own"]
    while True:
        got = pairs_of(W, dict(K, each=each, own=own))
        if len(got) <= K["most"] or each <= 1:
            return got[:int(K["most"])] if len(got) <= K["most"] else [got[i] for i in np.linspace(0, len(got) - 1, int(K["most"])).astype(int)], each
        f = K["most"] / len(got); each, own = max(1, min(each - 1, int(each * f))), max(1, int(own * f)) if own else 0


def pairs_of(W, K):
    """Which photos to compare: near on today's map, looking the same way. -> rows (wa, ia, wb, ib)"""
    from scipy.spatial import cKDTree
    out = set(); A = [np.c_[x["place"][:, :2] + 3 * x["way"][:, :2]] if len(x["t"]) else np.zeros((0, 2)) for x in W]
    for a, x in enumerate(W):
        for b, y in enumerate(W):
            ok = np.flatnonzero(np.isfinite(A[b]).all(1)) if len(A[b]) else []
            if not len(ok) or not len(A[a]):
                continue
            T = cKDTree(A[b][ok]); most = int(K["own"] if a == b else K["each"])
            if most < 1:
                continue
            for i in np.flatnonzero(np.isfinite(A[a]).all(1)):
                j = ok[T.query_ball_point(A[a][i], K["near"])]
                if a == b:
                    j = j[np.abs(y["t"][j] - x["t"][i]) > K["apart"]]
                c = y["way"][j] @ x["way"][i]; j, c = j[c > math.cos(math.radians(K["facing"]))], c[c > math.cos(math.radians(K["facing"]))]
                if len(j):
                    d = np.linalg.norm(y["place"][j, :2] - x["place"][i, :2], axis=1) / 1.5 + np.degrees(np.arccos(np.clip(c, -1, 1))) / 20
                    if K["wide"] and a != b:
                        d = np.random.default_rng([int(K["seed"]), a, i, b]).permutation(len(j))
                    took = []
                    for k in j[np.argsort(d)]:                 # (two seconds apart at least: neighbours say the same)
                        if all(abs(y["t"][k] - y["t"][q]) > 2 for q in took):
                            took.append(k); out.add((a, i, b, int(k)) if (a, i) < (b, int(k)) else (b, int(k), a, i))
                        if len(took) >= most:
                            break
    return sorted(out)


# ---------------------------------------------------------------- two photos

def alike(da, db, ratio):
    """Marks that are each other's nearest, and clearly, asked BOTH ways (a picket seen alone in one photo has a dozen like it in the other). -> rows of a, rows of b"""
    s = da @ db.T; j = s.argmax(1); r = np.arange(len(s)); best = s[r, j]; r = r[best >= s.max(0)[j]]; j, best = j[r], best[r]; m = np.arange(len(r)); x, y = s[r], s[:, j]
    x[m, j] = -1; y[r, m] = -1; two = np.maximum(x.max(1), y.max(0)); k = np.maximum(1 - best, 1e-9) < ratio ** 2 * np.maximum(1 - two, 1e-9); return r[k], j[k]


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
    the picture's longer side px). -> dict(q, d, sd (3), marks, share, miss px, mid (3) in a's frame) or None"""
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
    # (and the sums taken where each mark truly lies as far as both photos say, not where its own depth put it: a trunk is 8 in deep and its marks' depths
    # 4 in out, and summed as they came they turned the walk by 4 degrees about it)
    away = [np.zeros(int(ga.sum())), np.zeros(int(gb.sum()))]
    for it in range(12):
        J, r, w, g, U, own = [], [], [], [], [], []
        for P, ok, C, R, L, u_, t, way, C0, h in ((Pa, ga, Cb, Rb, Lb, ub, tol[0], 1, Ca, away[0]), (Pb, gb, Ca, Ra, La, ua, tol[1], -1, Cb, away[1])):
            m = np.flatnonzero(ok); P = P.copy(); P[m] = C0 + (P[m] - C0) * (1 + .035 * h)[:, None]; X = carry(P[m], q, d) if way > 0 else np.c_[spin(P[m, :2] - d[:2], -q), P[m, 2] - d[2]]; o = carry((Ca if way > 0 else Cb)[None], q, d) if way > 0 else np.c_[spin(Cb[None, :2] - d[:2], -q), Cb[None, 2] - d[2]]
            Q = (X - C) @ R; z = np.maximum(Q[:, 2], .1); p = np.stack([Q[:, 0] / z * L[0] + L[2], Q[:, 1] / z * L[1] + L[3]], 1); e = (p - u_[m]) / t
            D = np.zeros((len(m), 2, 3)); D[:, 0, 0], D[:, 0, 2], D[:, 1, 1], D[:, 1, 2] = L[0] / z, -L[0] * Q[:, 0] / z ** 2, L[1] / z, -L[1] * Q[:, 1] / z ** 2; D = D @ R.T / t        # px by a move of X
            if way > 0:
                dq = np.stack([-(X[:, 1] - d[1]), X[:, 0] - d[0], 0 * z], 1); G = np.concatenate([(D @ dq[:, :, None]), D], 2)
            else:
                dq = np.stack([X[:, 1], -X[:, 0], 0 * z], 1); c, s = math.cos(q), math.sin(q); G = np.concatenate([D @ dq[:, :, None], -D @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])], 2)
            a = (D @ ((X - o) * .035)[:, :, None])[:, :, 0]; e = e - a * h[:, None]                                               # px by 3.5% of its depth
            V = np.eye(2)[None] * (1.5 / K["px"]) ** 2 + a[:, :, None] * a[:, None, :]; I = np.linalg.inv(V); c2 = (e[:, None] @ I @ e[:, :, None])[:, 0, 0]; near = np.linalg.norm(e, axis=1) < 3
            # what all the marks of a photo share, which no number of them averages away: its depth out by 2%, and the two cameras' sense of down 0.2 degree apart
            Z = np.zeros((len(m), 2, 4)); Z[:, :, 0 if way > 0 else 1] = a * (.02 / .035); v_ = X - (carry(Ca[None], q, d) if way > 0 else Ca)
            for k, ax in enumerate((np.array([1., 0, 0]), np.array([0, 1., 0]))):
                Z[:, :, 2 + k] = (D @ (np.cross(ax, v_) * math.radians(.2) * way)[:, :, None])[:, :, 0]
            U.append(Z); own.append((a, I)); J.append(G); r.append(e); w.append(I * (near / (1 + c2 / 6) ** 2)[:, None, None]); g.append((m, c2, near))
        J, r, w = np.concatenate(J), np.concatenate(r), np.concatenate(w); H = np.einsum("nai,nab,nbj->ij", J, w, J) + 1e-6 * np.eye(4); x = -np.linalg.solve(H, np.einsum("nai,nab,nb->i", J, w, r))
        q += float(x[0]); d = d + x[1:]; n_ = len(own[0][0])
        away = [np.clip(-np.einsum("na,nab,nb->n", a, I, e + G @ x), -3, 3) for (a, I), G, e in ((own[0], J[:n_], r[:n_]), (own[1], J[n_:], r[n_:]))]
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
    b_ = np.linalg.solve(H, np.einsum("nai,nab,nbk->ik", J, w, np.concatenate(U))); b_ = np.linalg.solve(T, b_); V = V + b_ @ b_.T
    sd = np.sqrt(np.maximum(np.r_[(V[1, 1] + V[2, 2]) / 2, V[3, 3], V[0, 0]], 0)); f = K["floor"] / IN; sd = np.hypot(sd, [f, .3 * f, math.radians(.25)]); p_ = P[good, :2] - np.median(P[good, :2], 0); p_ = p_ @ np.linalg.svd(p_, full_matrices=False)[2][0]; wide = float(np.subtract(*np.percentile(p_, (90, 10))))
    return dict(wide=wide, q=q, d=d, sd=sd, marks=N, share=N / n, mid=mid, miss=float(np.median(miss(q, d)[0][good]) * K["px"]))


def shapes_agree(x, y, A, B, q, d, wa, wb):
    """What the two photos' depths say of the answer, no mark asked: each cell of one put where the other should see it, against the range the other has
    there. -> the share within 6% and 2 in, of how many"""
    n = ok = 0
    if x[3] is None or y[3] is None:
        return 0., 0
    for g, h, (C, R, L, _), (C2, R2, L2, _), (w, t), (w2, t2), way in ((x[3], y[3], A, B, wa, wb, 1), (y[3], x[3], B, A, wb, wa, -1)):
        j, i = np.nonzero(g); j, i = j[::2], i[::2]; P = C + (rays(np.c_[(i + .5) / NX * w, (j + .5) / NY * t], L) @ R.T) * g[j, i][:, None]; X = carry(P, q, d) if way > 0 else np.c_[spin(P[:, :2] - d[:2], -q), P[:, 2] - d[2]]
        p = pixels(X, C2, R2, L2) * [NX / w2, NY / t2]; k = np.isfinite(p).all(1) & (p > 0).all(1) & (p[:, 0] < NX) & (p[:, 1] < NY); p = p[k].astype(int); z = h[p[:, 1], p[:, 0]]; far = np.linalg.norm(X[k] - C2, axis=1); m = z > 0; n += int(m.sum()); ok += int((np.abs(z[m] - far[m]) < .06 * far[m] + .05).sum())
    return ok / max(1, n), n


def carry_many(P, q):
    return np.c_[spin(P[:, :2], q), P[:, 2]]


NOW = {}


def one(job):
    a, i, b, j = job; W, L, K = NOW["W"], NOW["L"], NOW["K"]; x, y = L[a][i], L[b][j]
    if x is None or y is None:
        return None
    r, s = NOW["match"](x, y) if "match" in NOW else alike(root(x[1]), root(y[1]), K["ratio"])      # (match: another matcher on trial, match_trial.py alone)
    if len(r) < K["least"]:
        return (len(r), None)
    cam = lambda w, k: (W[w]["C"][k], W[w]["R"][k], W[w]["lens"][k], W[w]["wh"][k].max())  # noqa: E731
    try:
        T = between(x[0][r].astype(float), y[0][s].astype(float), x[2][r].astype(float), y[2][s].astype(float), cam(a, i), cam(b, j), K, np.random.default_rng([int(K["seed"]), a, i, b, j]))
        if T:
            T["fit"], T["cells"] = shapes_agree(x, y, cam(a, i), cam(b, j), T["q"], T["d"], W[a]["wh"][i], W[b]["wh"][j])
    except np.linalg.LinAlgError:
        T = None
    except Exception:                                       # (said in the log: one pair does not lose the rest)
        T = "failed"
    return (len(r), T)


def shared(f, jobs, n, chunk=8):
    if n <= 1:
        return [f(j) for j in jobs]
    import multiprocessing as mp
    with mp.get_context("fork").Pool(n) as pool:
        return pool.map(f, jobs, chunksize=chunk)


def table(W, todo, got):
    """The pairs compared (rows wa, ia, wb, ib) and what one() said of each -> the columns of the file, a row a tie"""
    T = []
    for (a, i, b, j), g in zip(todo, got):
        if not g or not isinstance(g[1], dict):
            continue
        t, x, y = g[1], W[a], W[b]; Pb = carry(t["mid"][None], t["q"], t["d"])[0]
        on = lambda w, k, P: np.r_[spin((P - w["C"][k])[:2] * w["size"][k], w["turn"][k]) + w["place"][k, :2]]  # noqa: E731
        T.append(dict(wa=a, wb=b, ta=x["t"][i], tb=y["t"][j], Pa=t["mid"], Pb=Pb, turn=t["q"], sd=t["sd"], marks=t["marks"], share=t["share"], miss=t["miss"], wide=t["wide"], fit=t["fit"], cells=t["cells"], today=np.linalg.norm(on(x, i, t["mid"]) - on(y, j, Pb)),
                      twist=abs((x["turn"][i] - y["turn"][j] - t["q"] + np.pi) % (2 * np.pi) - np.pi), apart=np.linalg.norm(carry(x["C"][i][None], t["q"], t["d"])[0] - y["C"][j])))
    Z = {k: np.array([t[k] for t in T], dt).reshape(len(T), *sh) for k, dt, sh in (("wa", int, ()), ("wb", int, ()), ("ta", float, ()), ("tb", float, ()), ("Pa", float, (3,)), ("Pb", float, (3,)), ("turn", float, ()), ("sd", float, (3,)), ("marks", int, ()), ("miss", float, ()), ("today", float, ()), ("apart", float, ()), ("share", float, ()), ("wide", float, ()), ("fit", float, ()), ("cells", int, ()), ("twist", float, ()))}
    return Z


def jury(Z, part, K, against=None):
    """DO THE OTHERS SAY THE SAME? Each tie against those of the same two parts of walks near it in time at both ends, so near that the phone cannot have
    wandered far between: how many spells of 6 s speak for it, how many against, one spell one voice. The one most spoken against goes first, and the rest are
    asked again, until none has more against it than for it. -> keep (n,), how many speak for each, whether there was any to ask; against, an (n,)
    of noughts when given, is filled with how many speak against"""
    n = len(Z["wa"]); keep, voices, any_ = np.ones(n, bool), np.zeros(n, int), np.zeros(n, bool); key = part[0] * 100003 + part[1]; w = lambda a: (a + np.pi) % (2 * np.pi) - np.pi  # noqa: E731
    for k in np.unique(key):
        g = np.flatnonzero(key == k); m = len(g)
        if m < 2:
            continue
        A, B, q, sd, ta, tb = (Z[x][g] for x in ("Pa", "Pb", "turn", "sd", "ta", "tb")); yes, no = np.zeros((m, m), bool), np.zeros((m, m), bool)
        for a in range(0, m, 400):
            i = np.arange(a, min(m, a + 400)); D = A[None] - A[i, None]; dq = w(q[None] - q[i, None]); T = np.abs(ta[i, None] - ta) + np.abs(tb[i, None] - tb); two = lambda c: sd[i, None, c] ** 2 + sd[None, :, c] ** 2  # noqa: E731
            e = np.linalg.norm(spin(D[..., :2], q[i, None] + dq / 2) + B[i, None, :2] - B[None, :, :2], axis=-1); h = np.abs(D[..., 2] + B[i, None, 2] - B[None, :, 2]); L2 = (D[..., :2] ** 2).sum(-1) / 4
            t = 2.5 * np.sqrt(two(0) + L2 * two(2) + T * ((.65 / IN) ** 2 + (3 * math.radians(.14)) ** 2) + (1 / IN) ** 2); th, tq = 2.5 * np.sqrt(two(1) + T * (.3 / IN) ** 2 + (1 / IN) ** 2), 2.5 * np.sqrt(two(2) + T * math.radians(.14) ** 2 + math.radians(.5) ** 2); can = t < K["tell"] / IN
            yes[i] = can & (e < t) & (h < th) & (np.abs(dq) < tq); no[i] = can & ((e > 1.5 * t) | (h > 1.5 * th) | (np.abs(dq) > 1.5 * tq))
        np.fill_diagonal(yes, False); np.fill_diagonal(no, False); any_[g] = (yes | no).any(1); sp = np.unique(np.stack([np.floor(ta / 6), np.floor(tb / 6)], 1), axis=0, return_inverse=True)[1].ravel(); o = np.argsort(sp, kind="stable"); at = np.flatnonzero(np.diff(np.r_[-1, sp[o]]))
        Y, N = (np.add.reduceat(x[:, o].astype(np.int32), at, axis=1) for x in (yes, no)); inn = np.ones(m, bool)          # (m, spells): voices left in each
        for _ in range(m):
            v, c = (Y > 0).sum(1), (N > 0).sum(1); s = np.where(inn & (c > v), c - v + c / 1e3, 0); b = int(s.argmax())
            if s[b] <= 0:
                break
            inn[b] = False; Y[:, sp[b]] -= yes[:, b]; N[:, sp[b]] -= no[:, b]
        keep[g[~inn]] = False; voices[g] = v
        if against is not None:
            against[g] = c
    return keep, voices, any_


def one_thing(Z, part, K):
    """Parts of walks whose every tie to the other walks lies about one thing no wider than `thing`: a parked car or a bin moved since would tie them just so,
    and nothing else is there to say it had. -> ties to leave out (n,), how many parts"""
    out = np.zeros(len(Z["wa"]), bool); two, n = Z["wa"] != Z["wb"], 0
    for p in np.unique(np.concatenate(part)) if len(out) else ():
        a, b = two & (part[0] == p), two & (part[1] == p); P = np.concatenate([Z["Pa"][a], Z["Pb"][b]])[:, :2]
        if len(P):
            P = P - np.median(P, 0); u = P @ np.linalg.svd(P, full_matrices=False)[2][0]
            if np.subtract(*np.percentile(u, (95, 5))) + np.median(np.concatenate([Z["wide"][a], Z["wide"][b]])) < K["thing"]:
                out |= a | b; n += 1
    return out, n


def run(out, walks, K, say=say):
    t0 = time.time(); W = []; J = int(K["jobs"])
    say("THE WALKS TIED BY THEIR OWN PHOTOS. Set to: " + ", ".join(f"{k} {v:g}" for k, v in K.items() if k not in ("again", "wide") or v) + ".")
    for w in walks:                                         # one walk that cannot be read does not lose the others
        try:
            x = read_walk(*w, K)
        except Exception as e:
            x = str(e) if isinstance(e, ValueError) and "moved on" in str(e) else type(e).__name__
        name = os.path.basename(os.path.normpath(w[0])).replace("raw-", "")
        if isinstance(x, str) or name in [y["id"] for y in W]:
            say(f"  walk {name}: LEFT OUT: {x if isinstance(x, str) else 'given twice'}."); continue
        W.append(x)
    todo, each = pairs(W, K); need = [set() for _ in W]
    for a, i, b, j in todo:
        need[a].add(int(i)); need[b].add(int(j))
    L = []
    for x, n in zip(W, need):                               # (a photo with none to be compared with is not read)
        n = sorted(n); g = shared(look, [x["jobs"][i] for i in n], J); got = [None] * len(x["t"]); L.append(got)
        for i, v in zip(n, g):
            got[i] = v
        n = [len(v[0]) for v in g if v]; z = [np.isfinite(v[2]).mean() for v in g if v]; lack = "" if x["grids"] or not len(x["t"]) else " (NONE READ: no key says they are in the picture's own frame)"
        say(f"  walk {x['id']}: {x['n']} photos{'' if not len(x['t']) else ' of ' + ' x '.join(str(int(v)) for v in x['wh'][0])}, {len(x['t'])} apart from one another, {len(g)} compared; {int(np.median(n)) if n else 0} marks in the middle one, {100 * (np.mean(z) if z else 0):.0f}% of them with a depth{lack}; {int(np.isfinite(x['place'][:, 0]).sum()) if len(x['t']) else 0} on the map.")
    t2 = time.time(); NOW.update(W=W, L=L, K=K); got = shared(one, todo, J, 32); bad = sum(g is not None and g[1] == "failed" for g in got)
    Z = table(W, todo, got)
    # WHAT IS NOT KEPT, one reason after another
    first = np.cumsum([0] + [len(x["bounds"]) + 1 for x in W]); part = [np.array([first[w] + np.searchsorted(W[w]["bounds"], t) for w, t in zip(Z["w" + e], Z["t" + e])], int) for e in "ab"]; same = part[0] == part[1]; lost = []; all_ = len(Z["wa"]); seen = Z["fit"][Z["cells"] >= 60]
    itself = np.hypot(*(Z["Pa"] - Z["Pb"])[:, :2].T); back = np.abs((Z["turn"] + np.pi) % (2 * np.pi) - np.pi); mend = lambda m: ({k: v[m] for k, v in Z.items()}, [p[m] for p in part])  # noqa: E731
    for why, m in ((f"put the walks over {K['far'] * FT:.0f} ft from where the map has them", ~(Z["today"] < K["far"])), (f"turn them over {K['twist']:.0f} degrees against it", ~(np.degrees(Z["twist"]) < K["twist"])),
                   (f"put a walk over {K['strayed'] * FT:.0f} ft from itself", same & ((itself > K["strayed"]) | (np.degrees(back) > K["twist"]))), (f"are not sure to {K['loose']:.0f} in", ~(Z["sd"][:, 0] * IN < K["loose"])), ("the two photos' depths speak against", (Z["cells"] >= 60) & (Z["fit"] < K["fit"]))):
        lost.append((why, m))
    ok = np.ones(all_, bool); told = []
    for why, m in lost:
        told.append(f"{int((ok & m).sum())} {why}"); ok &= ~m
    much = lost[0][1] & (Z["today"] < 2 * K["far"]) & ~np.any([m for _, m in lost[1:]], 0) if K["again"] else np.zeros(all_, bool); far, fpart = mend(much)
    Z, part = mend(ok); ok, voices, any_ = jury(Z, part, K); wild = 100 * (~ok).sum() / max(1, any_.sum()); told.append(f"{int((~ok).sum())} more of the same two walks' ties near by speak against than for ({wild:.1f}% of the {int(any_.sum())} that had any to ask)"); Z["voices"] = voices
    if not K["wide"] and (wild > K["alone"] or any_.sum() < 20):                # where many were found wrong, or none could be, one that nobody speaks for is not to be trusted
        told.append(f"{int((ok & (voices == 0)).sum())} nobody speaks for, " + ("where that many were wrong" if any_.sum() >= 20 else "and too few could be asked to know how many are wrong")); ok &= voices > 0
    if wild > K["mess"] and any_.sum() >= 20 and not K["wide"]:
        told.append(f"{int(ok.sum())} THE REST OF THEM, FOR THAT MANY WERE WRONG"); ok[:] = False
    Z, part = mend(ok)
    if K["again"] and much.any() and not (wild > K["mess"] and any_.sum() >= 20):
        far["voices"] = np.zeros(int(much.sum()), int); k = len(ok := np.ones(len(Z["wa"]), bool)); Z = {x: np.concatenate([Z[x], far[x]]) for x in Z}; part = [np.concatenate(p) for p in zip(part, fpart)]
        no = np.zeros(len(Z["wa"]), int); up, v, _ = jury(Z, part, K, no); Z["voices"][k:] = v[k:]; back = up & (v >= 2) & (v >= 2 * no); told.append(f"but {int(back[k:].sum())} of the {len(far['wa'])} over {K['far'] * FT:.0f} ft and under {2 * K['far'] * FT:.0f} TAKEN BACK, two to one for them")
        Z, part = mend(np.r_[ok, back[k:]])
    m, n = one_thing(Z, part, K)
    told.append(f"{int(m.sum())} hold a part of a walk ({n} such) by one thing no wider than {K['thing'] * FT:.0f} ft"); Z, part = mend(~m); two = Z["wa"] != Z["wb"]
    say(f"PAIRS: {len(todo):,} compared, {each:g} of each other walk a photo ({t2 - t0:.0f} s to read, {time.time() - t2:.0f} s to compare){f', {bad} FAILED' if bad else ''}; {all_:,} agree ({100 * all_ / max(1, len(todo)):.1f}%). LEFT OUT of them, in turn: " + "; ".join(told) + f". KEPT {len(two):,}.")
    tmp = f"{out}.part.npz"; np.savez_compressed(tmp, walks=np.array([x["id"] for x in W], str), wild=wild, asked=int(any_.sum()), **Z); os.replace(tmp, out)
    if len(two):
        say(f"TIES: {two.sum():,} between walks, {(~two).sum():,} of a walk to itself; marks agreeing 50 / 80 / 95%: {cuts(Z['marks'], d=0)}, off by {cuts(Z['miss'])} px; the cameras {cuts(Z['apart'], k=FT)} ft apart; each said sure to {cuts(Z['sd'][:, 0], k=IN)} in across, {cuts(Z['sd'][:, 1], k=IN)} in height, {cuts(Z['sd'][:, 2], k=180 / np.pi, d=2)} deg. The two photos' depths agree on {cuts(seen, (5, 20, 50), 100, 0)}% of their cells (the worst 5, 20 and 50% of all {len(seen):,} that could be asked). Another tie speaks for {100 * np.mean(Z['voices'] > 0):.0f}%.")
        for a, x in enumerate(W):
            m = (Z["wa"] == a) | (Z["wb"] == a); t = np.concatenate([Z["ta"][m & (Z["wa"] == a)], Z["tb"][m & (Z["wb"] == a)]]); s = np.unique(np.floor(t / 10)); al = max(1, int((x["t"][-1] - x["t"][0]) / 10)) if len(x["t"]) else 1
            say(f"  walk {x['id']}: {m.sum():,} ties, to " + ", ".join(f"{W[b]['id'] if b != a else 'itself'} {(((Z['wa'] == a) & (Z['wb'] == b)) | ((Z['wa'] == b) & (Z['wb'] == a))).sum()}" for b in range(len(W))) + f"; {100 * min(1, len(s) / al):.0f}% of its ten seconds hold one.")
        say(f"WHERE THE MAP HAS THE TIED PLACES TODAY: the two walks stand {cuts(Z['today'][two], k=IN)} in apart there (50 / 80 / 95%), turned {cuts(np.degrees(Z['twist'][two]))} deg.")
        e, y, h = agree(Z)
        say(f"DO TIES SAY THE SAME? One against another between the same two spells of 6 s ({len(e):,} such): {cuts(e, k=IN)} in, {cuts(h, k=IN)} in height, {cuts(np.degrees(y))} deg (two ties' errors together, and the phone's few steps between).")
    if not two.any():
        say("NO TIES BETWEEN WALKS: " + ("the map has one walk." if len(W) < 2 else "nothing of theirs is laid on one another by this.") + ("" if len(two) else " NO TIES."))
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
        t = np.radians(rng.normal(0, .15, 2)); Ra = np.array([[1, 0, t[1]], [0, 1, -t[0]], [-t[1], t[0], 1]]) @ Ra                                     # a's down a little off
        za, zb = (np.linalg.norm(p - c, axis=1) * (1 + rng.normal(0, .015)) * (1 + rng.normal(0, .03, 90)) for p, c in ((P, Ca), (X, Cb))); za[rng.uniform(size=90) < .3] = np.nan; zb[rng.uniform(size=90) < .3] = np.nan
        T = between(ua, ub, za, zb, (Ca, Ra, lens, 640.), (Cb, Rb, lens, 640.), K, rng)
        if T:
            e = carry(T["mid"][None], T["q"], T["d"])[0] - carry(T["mid"][None], q, d)[0]; E.append([np.hypot(*e[:2]) / math.sqrt(2), abs(e[2]), abs((T["q"] - q + np.pi) % (2 * np.pi) - np.pi)]); S.append(T["sd"])
    E, S = np.array(E), np.array(S); z = np.median(E / S, 0)
    assert len(E) > 100 and np.median(E[:, 0]) * IN < 1.2 and np.percentile(E[:, 0], 95) * IN < 4 and (z < 1.1).all() and (z > .1).all(), (len(E), np.median(E, 0) * IN, np.percentile(E, 95, 0) * IN, z)
    # wrong matches alone never make a tie
    none = 0
    for go in range(800):
        A = cam([0, 0, 1.5], .3, 0); u = rng.uniform([0, 0], [480, 640], (80, 2)); v = rng.uniform([0, 0], [480, 640], (80, 2)); none += between(u, v, rng.uniform(1, 7, 80), rng.uniform(1, 7, 80), (*A, lens, 640.), (*A, lens, 640.), K, rng) is not None
    assert none == 0, none
    say(f"  1. the sums: {len(E)} of 120 pairs tied, off {cuts(E[:, 0], k=IN)} in an axis, {cuts(E[:, 1], k=IN)} in height, {cuts(np.degrees(E[:, 2]), d=2)} deg; error over what was said {z[0]:.2f} / {z[1]:.2f} / {z[2]:.2f}; 0 of 800 made of wrong matches")
    # A TRUNK ALONE, 1 ft through: its marks' depths are as far out as it is deep. The turn about it, and does the tie know how little it knows
    E = []
    for go in range(60):
        th, d = rng.uniform(2.2, 4.1, 60), rng.uniform(-9, 9, 3) * [1, 1, .1]; q = rng.uniform(-3, 3); P = np.c_[3 + .16 * np.cos(th), .16 * np.sin(th), rng.uniform(.2, 2.6, 60)]; Ca, Ra = cam([0, 0, 1.5], 0, -.1); c0 = np.r_[rng.normal(0, .4, 2), 1.5]; c0, R0 = cam(c0, math.atan2(-c0[1], 3 - c0[0]), -.1)
        Cb = carry(c0[None], q, d)[0]; Rb = np.stack([np.r_[spin(R0[:2, k], q), R0[2, k]] for k in range(3)], 1); X = carry(P, q, d); ua, ub = pixels(P, Ca, Ra, lens) + rng.normal(0, .8, (60, 2)), pixels(X, Cb, Rb, lens) + rng.normal(0, .8, (60, 2))
        T = between(ua, ub, np.linalg.norm(P - Ca, axis=1) * (1 + rng.normal(0, .02, 60)), np.linalg.norm(X - Cb, axis=1) * (1 + rng.normal(0, .02, 60)), (Ca, Ra, lens, 640.), (Cb, Rb, lens, 640.), dict(K, spread=1), rng)
        if T:
            E.append([abs((T["q"] - q + np.pi) % (2 * np.pi) - np.pi), T["sd"][2]])
    E = np.array(E); assert len(E) > 40 and np.degrees(np.median(E[:, 0])) < 3.8 and .2 < np.median(E[:, 0] / E[:, 1]) < 1.1, (len(E), np.degrees(np.median(E, 0)), np.median(E[:, 0] / E[:, 1]))
    # MARKS LIKE ONE ANOTHER: one picket seen in a, ten like it in b, and the other way round: no match either way; one of its own: a match
    v = np.abs(rng.normal(size=(40, 128))).astype(np.float32); pick, lone = (v[:1] + .1 * np.abs(rng.normal(size=(m, 128))).astype(np.float32) for m in (10, 1)); n = lambda m: m / np.linalg.norm(m, axis=1, keepdims=True)  # noqa: E731
    for A, B in ((np.r_[v[1:20], lone], np.r_[v[1:15], pick]), (np.r_[v[1:15], pick], np.r_[v[1:20], lone])):
        r, j = alike(n(A), n(B), .8); assert len(r) == 14 and np.abs(n(A)[r] - n(B)[j]).max() < 1e-6, (r, j)
    # THE JURY: four walks in the open, a tenth of the ties wild, and a thing moved 32 in that alone ties the fourth walk
    Z = {k: [] for k in ("wa", "wb", "ta", "tb", "Pa", "Pb", "turn", "sd", "wide", "bad")}; F = [(rng.uniform(-3, 3), np.r_[rng.uniform(-9, 9, 2), 0.]) for _ in range(4)]
    for go in range(260):
        car = go >= 240; a, b = (rng.integers(3), 3) if car else np.sort(rng.choice(3, 2, replace=False)); t = 600 if car else rng.uniform(0, 900); X = np.r_[2 + rng.uniform(-1, 1), rng.uniform(-1, 1), 1.] if car else np.r_[10 * math.cos(t / 60), 10 * math.sin(t / 60), 1.] + rng.normal(0, 1, 3) * [1, 1, .3]
        bad = 2 if car else int(rng.uniform() < .1); e = np.r_[.8, 0, 0] if car else np.r_[rng.uniform(-1.5, 1.5, 2), 0] if bad else rng.normal(0, 1, 3) * [.03, .03, .01]
        for k, x in zip(Z, (a, b, t + rng.uniform(-5, 5), t + rng.uniform(-5, 5), carry(X[None], *F[a])[0], carry((X + e)[None], *F[b])[0], F[b][0] - F[a][0], np.array([.03, .01, .01]), 1.5, bad)):
            Z[k].append(x)
    Z = {k: np.array(v) for k, v in Z.items()}; ok, v, asked = jury(Z, [Z["wa"], Z["wb"]], K); m, n = one_thing(Z, [Z["wa"], Z["wb"]], K); b = Z["bad"]
    assert ok[b == 0].mean() > .97 and (ok & (v > 0))[b == 1].mean() < .15 and m[b == 2].all() and n == 1 and not m[b != 2].any(), (ok[b == 0].mean(), ok[b == 1].mean(), m[b == 2].mean(), n)
    say(f"  a trunk alone: its turn off {np.degrees(np.median(E[:, 0])):.1f} deg and said sure to {np.degrees(np.median(E[:, 1])):.1f}; pickets: none matched; the jury keeps {100 * ok[b == 0].mean():.0f}% of the right and {100 * (ok & (v > 0))[b == 1].mean():.0f}% of the wild, and what one moved thing alone ties is left out ({time.time() - t0:.0f} s)")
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
            raw = f"{D}/raw-{w + 1}"; os.makedirs(raw); keys, tr = [], []
            for i in range(24):
                a = 2 * math.pi * i / 24 + .1 * w; C, R = cam([2.2 * math.cos(a) + .3 * w, 2.2 * math.sin(a), 1.5 + .1 * w], a, -.12); im, r = shot(C, R); cv2.imwrite(f"{raw}/key-{i:04d}.jpg", im)
                g = r[2:640:5, 3:480:6][:NY, :NX] if False else cv2.resize(r.astype(np.float32), (NX, NY), interpolation=cv2.INTER_NEAREST); np.r_[np.array([NX, NY]), np.round(g.ravel() * 1000), np.full(NX * NY, 255)].astype("<u2").tofile(f"{raw}/key-{i:04d}.rdepth")
                Cs, Rs = carry(C[None], q, d)[0], np.stack([np.r_[spin(R[:2, k], q), R[2, k]] for k in range(3)], 1); c2w = np.eye(4); c2w[:3, :3] = AX.T @ Rs @ np.diag([1, -1, -1.]); c2w[:3, 3] = AX.T @ Cs; t = 1 + 1.0 * i
                Pr = np.zeros((4, 4)); Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2 * lens[0] / 480 / K["longer"], 2 * lens[1] / 640 / K["longer"], -1, -.1, -1
                keys.append(dict(name=f"key-{i:04d}.jpg", t=t, re=1, odo=.6 * i, w=480, h=640, view=np.linalg.inv(c2w).T.ravel().tolist(), proj=Pr.T.ravel().tolist())); tr += [[t + .2 * k, .6 * i + .12 * k, *(AX.T @ Cs), 0, 0, 0, 1, 0] for k in range(5)]
            keys.append(dict(name="key-0099.jpg", t=30., odo=9., w=480, h=640, view=None, proj=None)); json.dump(keys, open(f"{raw}/keys-0000.json", "w")); np.array(tr, "<f4").tofile(f"{raw}/track-0000.bin"); m = spin(d[None, :2], -q)[0]
            json.dump(dict(windows=[dict(c=float(c), M=dict(theta=-q + .02 * w, tx=float(-m[0]) + .3 * w, ty=float(-m[1]) - .2 * w, s=1.)) for c in np.arange(0, 20, 5.)]), open(f"{raw}/onref.json", "w")); walks.append((raw, raw, raw)); true.append((q, d))
        said = []; Z = run(f"{D}/ties.npz", walks, dict(K, jobs=2), say=said.append); two = (Z["wa"] == 0) & (Z["wb"] == 1); assert two.sum() >= 12, said
        X = carry(Z["Pa"][two], true[1][0], true[1][1]); e = np.linalg.norm((X - Z["Pb"][two])[:, :2], axis=1) * IN; assert np.median(e) < 1.5 and np.abs(np.degrees(Z["turn"][two] - true[1][0])).max() < 2, (e, np.degrees(Z["turn"][two] - true[1][0]))
        say(f"  2. two walks of a painted room, frames 63 deg and 12 ft apart: {two.sum()} ties, off {cuts(e)} in ({time.time() - t0:.0f} s)")
        # THE MAP HAS THE SECOND WALK 11 ft OUT (again): every tie lost as it was; upheld by one another, taken back
        q = json.load(open(f"{walks[1][0]}/onref.json")); out_ = json.loads(json.dumps(q)); [x["M"].update(tx=x["M"]["tx"] + 2.9) for x in out_["windows"]]; json.dump(out_, open(f"{walks[1][0]}/onref.json", "w")); wide = dict(K, jobs=2, near=8.); keep_ = dict(NOW)
        n0, n1 = (int((lambda z: ((z["wa"] == 0) & (z["wb"] == 1)).sum())(run(f"{D}/far.npz", walks, dict(wide, again=v), say=said.append))) for v in (0, 1)); F = np.load(f"{D}/far.npz"); m = (F["wa"] == 0) & (F["wb"] == 1)
        e = np.linalg.norm((carry(F["Pa"][m], true[1][0], true[1][1]) - F["Pb"][m])[:, :2], axis=1) * IN; json.dump(q, open(f"{walks[1][0]}/onref.json", "w")); NOW.update(keep_)
        assert n0 <= 2 and n1 >= 12 and np.median(e) < 1.5, (n0, n1, e, said[-8:]); say(f"  2b. the second walk 11 ft out on the map: {n0} ties between them as it was, {n1} with --again 1, off {cuts(e)} in")
        # A START BY THE TRAIL ALONE (wide): the second walk 21 ft out and turned 6 degrees. Nothing at the usual reach, nor with `again`; the wide one finds it, its knob is said, and
        # the ties alone, laid as one, say where the walk is; its photos taken by lot, the same ones every time
        out_ = json.loads(json.dumps(q)); [x["M"].update(theta=x["M"]["theta"] + .105, tx=x["M"]["tx"] + 5.2, ty=x["M"]["ty"] - 3.7) for x in out_["windows"]]; json.dump(out_, open(f"{walks[1][0]}/onref.json", "w")); k = len(said); far_ = dict(K, jobs=2, near=10., far=10., facing=40., each=40, wide=1)
        n = [int((lambda z: ((z["wa"] == 0) & (z["wb"] == 1)).sum())(run(f"{D}/w.npz", walks, x, say=said.append))) for x in (dict(K, jobs=2), dict(K, jobs=2, again=1), far_)]; F = np.load(f"{D}/w.npz"); m = (F["wa"] == 0) & (F["wb"] == 1)
        json.dump(q, open(f"{walks[1][0]}/onref.json", "w")); e = np.linalg.norm((carry(F["Pa"][m], true[1][0], true[1][1]) - F["Pb"][m])[:, :2], axis=1) * IN; W = NOW["W"]; A, B_ = (pairs(W, dict(far_, each=5))[0] for _ in "ab"); C_ = pairs(W, dict(far_, each=5, wide=0))[0]; NOW.update(keep_)
        assert max(n[:2]) <= 2 and n[2] >= 12 and np.median(e) < 1.5 and A == B_ and A != C_ and "wide 1" in said[-1 - next(i for i, s in enumerate(said[::-1]) if s.startswith("THE WALKS TIED"))] and "wide" not in said[k], (n, e, said[-8:])
        say(f"  2c. the second walk 21 ft out by its trail: {n[0]} ties between them at the usual reach, {n[1]} with again, {n[2]} with --wide 1, off {cuts(e)} in")
        # the two photos' own depths: they agree on the answer, and speak against it put 3 ft wrong; and too many pairs are cut down to what was asked
        W, L = NOW["W"], NOW["L"]; k = int(np.flatnonzero(two)[0]); i, j = (int(np.flatnonzero(W[w]["t"] == Z[t][k])[0]) for w, t in ((0, "ta"), (1, "tb"))); A, B_ = ((W[w]["C"][m], W[w]["R"][m], W[w]["lens"][m], 640.) for w, m in ((0, i), (1, j)))
        d = Z["Pb"][k] - np.r_[spin(Z["Pa"][k][:2], Z["turn"][k]), Z["Pa"][k][2]]; a = W[1]["R"][j][:2, 2]; f = [shapes_agree(L[0][i], L[1][j], A, B_, Z["turn"][k], d + np.r_[c * a, 0], W[0]["wh"][i], W[1]["wh"][j]) for c in (0, .9)]
        assert f[0][0] > .9 and f[0][1] > 500 and f[1][0] < K["fit"] and Z["fit"].min() > .8, (f, Z["fit"].min())
        got, e = pairs(W, dict(K, most=30)); p, o = (pairs(W, dict(K, apart=5, own=o))[0] for o in (3, 0)); assert 0 < len(got) <= 30 and len(o) < len(p) and all(x[0] != x[2] for x in o)
        # 3. WHAT A NIGHT MAY BRING: a walk given twice, one moved on to the map already, one whose grids say nothing of their frame, one with no onref.json, one with
        # no photos, one with a key file cut short; and one walk by itself. It says so, ties what it can and does not fall over
        import shutil
        fast = dict(K, jobs=2, step=1.2, near=2.); a, b = walks[0][0], walks[1][0]

        def odd(n, f):
            d = f"{D}/raw-{n}"; shutil.copytree(b, d); f(d); return d, d, d
        def rekey(d, f):                                   # noqa: E306
            k = json.load(open(f"{d}/keys-0000.json")); [f(x) for x in k]; json.dump(k, open(f"{d}/keys-0000.json", "w"))
        many = [walks[0], walks[1], walks[1], odd(3, lambda d: open(f"{d}/ground-own.bin", "wb").write(b"1")), odd(4, lambda d: rekey(d, lambda x: x.pop("re", 0))), odd(5, lambda d: os.remove(f"{d}/onref.json")), (a.replace("raw-1", "raw-6"), f"{D}/none", "-"), odd(7, lambda d: open(f"{d}/keys-0000.json", "w").write("[{"))]; os.makedirs(many[6][0])
        k = len(said); Z = run(f"{D}/odd.npz", many, fast, say=said.append); log = " ".join(said[k:]); F = np.load(f"{D}/odd.npz"); ids = [str(x) for x in F["walks"]]
        assert ids[:2] == ["1", "2"] and "given twice" in log and "moved on to the map already" in log and "NONE READ" in log and "4" in ids and "3" not in ids and "7" not in ids and len(F["wa"]) == len(Z["wa"]) and not np.isin(Z["wa"], [ids.index("5")]).any() and len(Z["wa"]) > 40, said[k:]
        Z = run(f"{D}/one.npz", walks[:1], fast, say=said.append); assert not (Z["wa"] != Z["wb"]).any() and "the map has one walk" in said[-2], said[-3:]
        Z = run(f"{D}/no.npz", [], fast, say=said.append); assert len(Z["wa"]) == 0 and np.load(f"{D}/no.npz")["Pa"].shape == (0, 3)
        assert all(len(s) < 890 and ".jpg" not in s and "key-" not in s for s in said), max(map(len, said))
        say("  3. walks given twice, moved, unsaid, unplaced, empty and cut short: said so, and the rest tied")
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
    if len(rest) != 1 or not walks or any(x.startswith("--") for x in rest):
        print(__doc__); print("knobs: " + ", ".join(f"--{k} {v}" for k, v in KNOBS.items())); return 1
    run(rest[0], walks, K); return 0


if __name__ == "__main__":
    sys.exit(main())
