"""
WHERE EACH AR PHOTO WAS TAKEN, IN THE TWIN (core session, 2026-12-23; docs/TWIN-TUNING.md A1).

The twin is to check the AR, so an AR walk must be put on it by something that is not the thing being checked. A shape
fit would hide the very error looked for. The walks kept a photo about once a second; the twin's two captures hold
thousands of frames whose cameras the video solve placed. So each photo is matched to the captures' frames and its own
camera solved by itself: no depth, point or pose of the AR's is in it.

    modal run scan/tools/tune_locate_modal.py --stills <dir with one folder a walk> --out out/locate.json [--limit N]

  <dir>/<walk>/stills.json   [{"name", "w", "h", "fx", "fy", "cx", "cy"}]   (px of the photo as kept, upright)
  <dir>/<walk>/<name>        the photos

HOW:
  1. the captures' frames (every REF_STEP-th; the locked walk's from tag LOCKED, the second capture's from tag SECOND,
     only those THE SOLVER placed, never one carried by the app's motion) turned upright, ALIKED features on each;
  2. which frames look like a photo: a DINOv2 picture vector (first pass), then, once neighbours of the photo have a
     camera, the frames that stand and look near it (second pass, by the app's own step from photo to photo: only to
     choose which frames to compare with, never to place it);
  3. LightGlue matches; a matched point of a frame has a direction (its lens' bend taken out) and a depth (the frame's
     own depth picture, not on an edge), so a place in the twin's frame; the photo's camera by RANSAC on those;
  4. the camera kept is a JOINT answer: a match's miss ACROSS its epipolar line (the line its frame's ray draws in the
     photo, no depth in it) counts by the pixel; its miss ALONG the line only by what a frame's depth is good to (3.5%).
     So near things seen by frames standing to the side fix the place, and a depth picture's error hardly enters. After
     the first answer every match near its line is let back in, whatever its depth said (the review of 2026-12-23: the
     first form threw out just those with the most to say).
  5. HOW SURE: the photo's own DISTINCT points are counted (not rows: one point matched in ten frames is one), and the
     camera is solved again on frames drawn at random with replacement; the spread of those answers is its error.
  6. each photo is also solved from every separate PASS alone (one capture, frames within 30 s of one another): answers
     with no frame in common are the check on the whole step.
WHICH FRAMES: every frame of the locked walk (those of 1:00-3:00 marked weak: the video's path and the app's part there
and which is wrong is not known); of the second capture those outside 5:45-14:50, where the solver wandered by feet
(docs/SCAN-PLAN.md 212), and each of the rest TESTED: solved here against the locked walk's frames alone, as if it were
a photo, and marked kept / off / not told.
THE LENS: the photos come from the camera's 640-wide stream; its length and bend are the ones the video solve found for
that stream (tag STILL_LENS), as a pair; what one more length and bend would do for each walk is tried and printed.

Counts, pixels and inches only are printed; the cameras themselves go in the file (private bucket).
"""
import json
import os
import time

import modal

app = modal.App("lawn-scan-tune-locate")
vol = modal.Volume.from_name("lawn-scan-video", create_if_missing=True)
weights = modal.Volume.from_name("lawn-scan-video-weights", create_if_missing=True)
ROOT = "/v"
LOCKED, SECOND = "1797627607573-mended2", "1797887116146-reg"
STILL_LENS = "1796674435810-colmap"          # a walk of the 640-wide stream, solved whole: its lens
WANDER = (345.0, 890.0)                      # s of the second capture where its solve wandered (SCAN-PLAN 212)
WEAK = (60.0, 180.0)                         # s of the locked walk where the two paths part and which is wrong is not known
DEPTH_SHARE = 0.035                          # what a frame's own depth picture is good to
REF_STEP = 2
SIZE = (540, 960)          # w, h of every upright picture the features are taken on
NKP = 1536
img = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "libgl1", "libglib2.0-0")
    .pip_install("torch==2.6.0", "torchvision==0.21.0", "numpy<2.3", "pillow", "scipy", "timm==1.0.15", "poselib==2.0.4", "opencv-python-headless", "huggingface_hub==0.29.3")
    .run_commands("pip install git+https://github.com/cvg/LightGlue.git@5a650c444718caffc2669dc0094cde908f42dd73")
    .env({"HF_HOME": "/w/hf", "TORCH_HOME": "/w/torch"})
)


# ---------------------------------------------------------------- the sums (pure numpy: tested on made-up cameras)

def bend_out(xy, k, rounds=6):
    """Normalised image points with a simple radial bend (x_d = x (1 + k r^2)) -> without it."""
    import numpy as np
    u = xy.copy()
    for _ in range(rounds):
        r2 = (u ** 2).sum(1, keepdims=True)
        u = xy / (1 + k * r2)
    return u


def exp_so3(w):
    import numpy as np
    t = float(np.linalg.norm(w))
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    if t < 1e-9:
        return np.eye(3) + K
    return np.eye(3) + np.sin(t) / t * K + (1 - np.cos(t)) / t ** 2 * K @ K


def _split(R, c, rq, X, D, Cc, f):
    """Each match's miss under a camera (R c2w, c), in the photo's pixels: across its epipolar line, along it (nan where
    the match has no depth), and how many pixels along the line one share of the frame's depth is worth."""
    import numpy as np
    l = np.cross(Cc - c, D) @ R
    den = np.hypot(l[:, 0], l[:, 1]) + 1e-12
    across = f * (l * rq).sum(1) / den
    Y = (X - c) @ R
    z = np.where(Y[:, 2] > 0.05, Y[:, 2], np.nan)
    u = np.stack([-l[:, 1], l[:, 0]], 1) / den[:, None]                       # along the line
    q = Y[:, :2] / z[:, None]
    along = f * ((q - rq[:, :2]) * u).sum(1)
    V = (X - Cc) @ R                                                          # moved by a share of its depth
    dq = (V[:, :2] - q * V[:, 2:3]) / z[:, None]
    return across, along, f * np.abs((dq * u).sum(1)), z


def refine_joint(R0, c0, rq, X, D, Cc, f, sa, w0, rounds=15):
    """The photo's camera from its matches: across the line by `sa` pixels (one each: more where many frames share a
    photo point), along it by sa and what the depth is good to. Huber's weights, Gauss-Newton. w0: a weight a match
    (0 leaves it out; a resampling's counts). -> (R, c, across px, along in its own sigmas)"""
    import numpy as np

    def res(R, c):
        ac, al, per, _ = _split(R, c, rq, X, D, Cc, f)
        sg = np.hypot(sa, DEPTH_SHARE * per)
        return np.concatenate([ac / sa, np.where(np.isfinite(al), al / sg, 0.0)]), ac
    W = np.concatenate([w0, w0])
    hub = lambda r: (W * np.where(np.abs(r) <= 1.5, 0.5 * r * r, 1.5 * (np.abs(r) - 0.75))).sum()
    R, c = R0.copy(), c0.copy()
    r, ac = res(R, c)
    lam = 1e-6
    for _ in range(rounds):
        J = np.zeros((len(r), 6))
        for k in range(3):
            d = np.zeros(3); d[k] = 1e-5
            J[:, k] = (res(R @ exp_so3(d), c)[0] - r) / 1e-5
            d = np.zeros(3); d[k] = 1e-4
            J[:, 3 + k] = (res(R, c + d)[0] - r) / 1e-4
        w = W * np.where(np.abs(r) <= 1.5, 1.0, 1.5 / np.maximum(np.abs(r), 1e-9))
        H = (J * w[:, None]).T @ J; g = (J * w[:, None]).T @ r
        try:
            step = -np.linalg.solve(H + lam * np.diag(np.diag(H)) + 1e-12 * np.eye(6), g)
        except np.linalg.LinAlgError:
            break
        R2, c2 = R @ exp_so3(step[:3]), c + step[3:]
        r2, ac2 = res(R2, c2)
        if hub(r2) > hub(r):
            lam *= 30
            if lam > 1e3:
                break
            continue
        lam = max(lam / 10, 1e-9)
        R, c, r, ac = R2, c2, r2, ac2
        if np.linalg.norm(step[:3]) < 2e-6 and np.linalg.norm(step[3:]) < 2e-5:
            break
    n = len(ac)
    return R, c, ac, r[n:]


def turned_upright(c2w):
    """How many quarter turns (np.rot90's k) bring a frame upright, from which way is up in its camera (OpenCV axes:
    x right, y down). The phone is carried upright, its sensor on its side."""
    import numpy as np
    up = c2w[:3, :3].T @ np.array([0.0, 1.0, 0.0])        # the world's up in the camera
    # up is image direction (up_x, up_y): -y is already upright
    a = np.degrees(np.arctan2(up[0], -up[1]))              # 0: up; +90: up points right in the picture
    return int(np.round(a / 90.0)) % 4                     # rot90(k) turns the picture anticlockwise: right -> up


def map_back(xy_up, k, w, h, SW, SH):
    """Pixels in the upright picture (SW x SH, made from a w x h frame by np.rot90(k) and a resize) -> pixels in the
    frame."""
    import numpy as np
    W, H = (h, w) if k % 2 else (w, h)
    x = xy_up[:, 0] * W / SW
    y = xy_up[:, 1] * H / SH
    if k == 0:
        return np.stack([x, y], 1)
    if k == 1:                                             # anticlockwise: out[i, j] = in[j, w-1-i]
        return np.stack([w - y, x], 1)
    if k == 2:
        return np.stack([w - x, h - y], 1)
    return np.stack([y, h - x], 1)                         # k == 3: out[i, j] = in[h-1-j, i]


def pair_holds(q, m, r, px=2.0, least=15):
    """ONE PHOTO AGAINST ONE FRAME, BY THEMSELVES: do their matches lie on one two-view geometry (any turn, any shift)? Only
    those that do have a say after: in a wood every frame gives a few dozen chance matches, and pooled they drown the
    true ones (trial 2 of 2026-12-23: 20 to 29 of 40 photos without a camera, 10 to 20 refused for frames "against").
    -> the matches that hold, or none of them when fewer than `least` or under a quarter do."""
    import numpy as np
    import poselib
    if len(m) < least:
        return m[:0]
    f = 0.5 * (q["fx"] + q["fy"])
    a = rays_of(q, m[:, 0])[:, :2] * f
    b = r["n"][m[:, 1]] * f
    cam = {"model": "SIMPLE_PINHOLE", "width": 2000, "height": 2000, "params": [f, 0.0, 0.0]}
    try:
        _, info = poselib.estimate_relative_pose(a, b, cam, cam, {"max_epipolar_error": px, "max_iterations": 1200, "min_iterations": 60, "seed": 0}, {"loss_type": "CAUCHY"})
    except Exception:
        return m[:0]
    ok = np.array(info["inliers"], bool)
    return m[ok] if ok.sum() >= least and ok.mean() >= 0.25 else m[:0]


def gather(q, matches, refs):
    """A photo's matches as rows: its keypoint, the frame's direction and place (nan with none), the frame, its number."""
    import numpy as np
    kp, X, D, Cc, which = [], [], [], [], []
    for i, m in matches:
        if len(m):
            r = refs[i]
            kp.append(m[:, 0]); X.append(r["X"][m[:, 1]]); D.append(r["dirs"][m[:, 1]]); Cc.append(np.repeat(r["c"][None], len(m), 0)); which.append(np.full(len(m), i))
    if not kp:
        return None
    return tuple(np.concatenate(v) for v in (kp, X, D, Cc, which))


def rays_of(q, kp, fs=1.0, k=None):
    """The photo's keypoints as directions in its own camera (x, y, 1), its lens' bend taken out."""
    import numpy as np
    p2 = q["xy"][kp]
    n = bend_out(np.stack([(p2[:, 0] - q["cx"]) / (q["fx"] * fs), (p2[:, 1] - q["cy"]) / (q["fy"] * fs)], 1), q["k"] if k is None else k)
    return np.concatenate([n, np.ones((len(n), 1))], 1)


def solve_photo(q, matches, refs, n_min=30, seed=0, start=None, boots=12, px=1.3):
    """One photo's camera. q: dict(fx, fy, cx, cy, k, w, h, xy (N,2) its keypoints in its own pixels). matches: [(frame,
    (m,2) int [photo keypoint, frame keypoint])]. refs[i]: dict(c, dirs (K,3) world directions with depth 1 along the
    frame's axis, X (K,3) world points or nan). start: (R, c) to begin from instead of RANSAC. -> dict or None."""
    import numpy as np
    G = gather(q, matches, refs)
    if G is None:
        return None
    kp, X, D, Cc, which = G
    f = 0.5 * (q["fx"] + q["fy"])
    rq = rays_of(q, kp)
    pix = rq[:, :2] * f
    ok3 = np.isfinite(X).all(1)
    if start is None:
        import poselib
        if ok3.sum() < n_min:
            return None
        pose, info = poselib.estimate_absolute_pose(pix[ok3], X[ok3], {"model": "SIMPLE_PINHOLE", "width": 2000, "height": 2000, "params": [f, 0.0, 0.0]},
                                                    {"max_reproj_error": 6.0, "max_iterations": 20000, "min_iterations": 200, "seed": seed}, {"loss_type": "HUBER", "loss_scale": 1.5})
        inl = np.array(info["inliers"], bool)
        if inl.sum() < n_min:
            return None
        Rw2c = np.array(pose.R)
        R, c = Rw2c.T, -Rw2c.T @ np.array(pose.t)
    else:
        R, c = start
    R1, c1 = R, c
    # every match near its line is let back in, whatever its depth said; three rounds
    use = None
    for rnd in range(3):
        ac, al, per, z = _split(R, c, rq, X, D, Cc, f)
        ok = np.isfinite(z) | ~ok3
        nxt = ok & (np.abs(ac) < (5.0 if rnd == 0 else 3 * 1.4 * px)) & (~np.isfinite(al) | (np.abs(al) < 4 * np.hypot(px, DEPTH_SHARE * per)))
        # a match in front of the photo's camera only: the frame's point must lie before it
        if nxt.sum() < n_min:
            return None
        if use is not None and (nxt == use).all():
            break
        use = nxt
        _, inv, cnt = np.unique(kp[use], return_inverse=True, return_counts=True)
        sa = px * np.sqrt(cnt[inv])                  # ten frames that share one photo point share its error
        R, c, a_, l_ = refine_joint(R, c, rq[use], X[use], D[use], Cc[use], f, sa, np.ones(int(use.sum())))
    kpu, wu = kp[use], which[use]
    points = len(np.unique(kpu))
    fr, nf = np.unique(wu, return_counts=True)
    frames = int((nf >= 6).sum())
    # FRAMES THAT SAY OTHERWISE: of the frames with 15 matches or more, those of which a far smaller share stands than of the
    # best quarter (under two thirds of it). Where half a photo's frames were placed elsewhere by the solve, the answer
    # sits on one half and its own error looks small: this tells
    allf, alln = np.unique(which, return_counts=True)
    kept_of = dict(zip(fr.tolist(), nf.tolist()))
    share = np.array([kept_of.get(i, 0) / n_ for i, n_ in zip(allf.tolist(), alln.tolist()) if n_ >= 15])
    against = round(float((share < 0.65 * np.percentile(share, 75)).mean()), 3) if len(share) >= 3 else 0.0
    # HOW SURE: the frames drawn again and again
    sd_m, sd_deg = [None] * 3, [None] * 3
    if boots and len(fr) >= 3:
        rng = np.random.default_rng(1); cs, Rs = [], []
        idx = np.searchsorted(fr, wu)
        for _ in range(boots):
            w0 = np.bincount(rng.integers(0, len(fr), len(fr)), minlength=len(fr)).astype(float)[idx]
            if (w0 > 0).sum() < 12:
                continue
            Rb, cb, _, _ = refine_joint(R, c, rq[use], X[use], D[use], Cc[use], f, sa, w0, rounds=5)
            cs.append(cb); Rs.append(R.T @ Rb)
        if len(cs) >= 6:
            sd_m = [round(float(v), 5) for v in np.std(np.array(cs), 0) * 1.05]
            wv = np.array([[r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]] for r in Rs]) / 2
            sd_deg = [round(float(v), 4) for v in np.degrees(np.std(wv, 0)) * 1.05]
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = c
    p = pix[use]
    zu = _split(R, c, rq[use], X[use], D[use], Cc[use], f)[3]
    cen = np.array([refs[i]["c"] for i in fr]); fwd = R[:, 2]
    side = cen - c; side = side - np.outer(side @ fwd, fwd)
    return {"c2w": [round(float(v), 6) for v in M.ravel()], "matches": int(len(kp)), "in": int(use.sum()), "points": int(points), "frames": frames, "against": against,
            "across_px": round(float(np.median(np.abs(a_))), 3), "first_m": round(float(np.linalg.norm(c - c1)), 4),
            "sd_m": sd_m, "sd_deg": sd_deg, "side_m": round(float(np.median(np.linalg.norm(side, axis=1))), 3),
            "area": round(float((np.percentile(p[:, 0], 95) - np.percentile(p[:, 0], 5)) * (np.percentile(p[:, 1], 95) - np.percentile(p[:, 1], 5)) / (q["w"] * q["h"])), 3),
            "z_mid": round(float(np.nanmedian(zu)), 2) if np.isfinite(zu).any() else None, "refs": [int(i) for i in fr[np.argsort(-nf)][:12]]}


def good(a, points=40, frames=3):
    """Is an answer worth keeping? 40 of the photo's own points, 3 frames, no more than a third of its frames saying
    otherwise, and an error of its own under 4 in, 0.6 deg."""
    return bool(a and a["points"] >= points and a["frames"] >= frames and a["against"] <= 0.35 and a["sd_m"][0] is not None and max(a["sd_m"]) < 0.10 and max(a["sd_deg"]) < 0.6)


# ---------------------------------------------------------------- the runs

def _read_cams(model_dir):
    """As video_dense_modal.read_cams (COLMAP's binary model): {name: (R w2c, centre, camera id)}, {id: (model, w, h, params)}."""
    import struct
    import numpy as np
    b = open(os.path.join(model_dir, "images.bin"), "rb").read()
    m = struct.unpack_from("<Q", b, 0)[0]
    o = 8
    cams = {}
    for _ in range(m):
        q = struct.unpack_from("<I4d3dI", b, o); o += 64
        e = b.index(b"\0", o); name = b[o:e].decode(); o = e + 1
        c = struct.unpack_from("<Q", b, o)[0]; o += 8 + 24 * c
        w, x, y, z = q[1:5]
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        cams[name] = (R, -R.T @ np.array(q[5:8]), int(q[8]))
    b = open(os.path.join(model_dir, "cameras.bin"), "rb").read()
    n = struct.unpack_from("<Q", b, 0)[0]
    o = 8
    NP = {0: 3, 1: 4, 2: 4, 3: 5, 4: 8, 5: 8, 6: 12, 7: 5, 8: 4, 9: 5, 10: 12}
    lens = {}
    for _ in range(n):
        cid, mid, w_, h_ = struct.unpack_from("<iiQQ", b, o); o += 24
        k = NP.get(mid, 4)
        lens[cid] = (mid, int(w_), int(h_), struct.unpack_from(f"<{k}d", b, o)); o += 8 * k
    return cams, lens


def _similarity(A, B):
    import numpy as np
    ma, mb = A.mean(0), B.mean(0)
    X, Y = A - ma, B - mb
    U, S, Vt = np.linalg.svd(Y.T @ X / len(A))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = float(np.trace(np.diag(S) @ D) / (X ** 2).sum() * len(A))
    return s, R, mb - s * R @ ma


def _references():
    """The captures' frames with a camera of the solver's own, in the twin's frame: [{path, name, set, c2w, K, k, w, h, t,
    store (tag, row) | None}]. The twin's frame and metres come from the locked walk's kept depth store (its c2w)."""
    import re
    import numpy as np
    out, lens_said = [], []
    base = f"{ROOT}/{LOCKED}"
    cams, lens = _read_cams(open(f"{base}/best.txt").read().strip())
    names = sorted(cams)
    sd = f"{base}/out/store"
    C = np.load(f"{sd}/c2w.npy")
    if len(C) != len(names):
        raise RuntimeError(f"the locked walk's store holds {len(C)} frames, its solve {len(names)}: not one to one")
    A = np.array([cams[n][1] for n in names])
    s, R, T = _similarity(A, C[:, :3, 3].astype(np.float64))
    off = np.linalg.norm(s * (A @ R.T) + T - C[:, :3, 3], axis=1)
    if np.median(off) > 0.005:
        raise RuntimeError(f"the store's frames are not the solve's in order (they lie {np.median(off):.3f} m apart in the middle)")
    lens_said.append(f"the locked walk's {len(names):,} cameras land on its kept depth pictures' within {np.median(off) * 39.37:.2f} in in the middle, {off.max() * 39.37:.2f} at most")
    fps = float(open(f"{base}/fps.txt").read()) if os.path.exists(f"{base}/fps.txt") else 4.0
    num = lambda n: int(re.search(r"(\d+)\.jpg$", n).group(1))
    for i, n in enumerate(names):
        mid, w, h, p = lens[cams[n][2]]
        out.append(dict(path=f"{base}/frames/{n}", name=n, set=0, c2w=C[i].astype(np.float64), f=p[0], cx=p[1], cy=p[2], k=p[3] if mid in (2, 3) else 0.0, w=w, h=h, t=num(n) / fps, store=(LOCKED, i)))
    b2 = f"{ROOT}/{SECOND}"
    cam2, len2 = _read_cams(open(f"{b2}/best.txt").read().strip())
    both = [n for n in cam2 if not n.startswith("new/") and os.path.basename(n) in cams]
    W = {n: C[i] for i, n in enumerate(names)}
    A = np.array([cam2[n][1] for n in both]); B = np.array([W[os.path.basename(n)][:3, 3] for n in both], np.float64)
    s, R, T = _similarity(A, B)
    off = np.linalg.norm(s * (A @ R.T) + T - B, axis=1)
    st = off < 0.10
    s, R, T = _similarity(A[st], B[st])
    lens_said.append(f"the {len(both):,} old frames in the second capture's placing land within {np.median(off) * 39.37:.2f} in")
    new = sorted(n for n in cam2 if n.startswith("new/"))
    row = {}
    ab = f"{b2}/out/store/about.json"
    if os.path.exists(ab):
        row = {n: i for i, n in enumerate(json.load(open(ab)).get("names") or [])}
    for n in new:
        Rw, c, cid = cam2[n]
        M = np.eye(4); M[:3, :3] = R @ Rw.T; M[:3, 3] = s * (R @ c) + T
        mid, w, h, p = len2[cid]
        out.append(dict(path=f"{b2}/frames/{n}", name=n, set=1, c2w=M, f=p[0], cx=p[1], cy=p[2], k=p[3] if mid in (2, 3) else 0.0, w=w, h=h, t=1e5 + num(n) / 4.0, store=(SECOND, row[n]) if n in row else None))
    lens_said.append(f"lens: the locked walk's {out[0]['f']:.1f} px of {out[0]['w']}, bend {out[0]['k']:+.4f}; the second's {out[-1]['f']:.1f} of {out[-1]['w']}, bend {out[-1]['k']:+.4f}")
    return out, lens_said


class Eyes:
    """Features, matches and picture vectors, on the GPU."""

    def __init__(self):
        import torch
        import timm
        from lightglue import ALIKED, LightGlue
        self.torch = torch
        self.ext = ALIKED(max_num_keypoints=NKP, detection_threshold=-1).eval().cuda()
        self.lg = LightGlue(features="aliked", width_confidence=-1, depth_confidence=0.95, mp=True).eval().cuda()
        self.dino = timm.create_model("vit_small_patch14_reg4_dinov2.lvd142m", pretrained=True, num_classes=0, img_size=(448, 252)).eval().cuda().half()

    def features(self, pics):
        """pics (B, 3, H, W) float 0..1 on the CPU -> keypoints (B, N, 2) px, descriptors (B, N, D) half."""
        t = self.torch
        with t.inference_mode():
            x = pics.cuda(non_blocking=True)
            K, D = [], []
            for i in range(len(x)):
                f = self.ext.extract(x[i], resize=None)
                k, d = f["keypoints"][0], f["descriptors"][0]
                if len(k) < NKP:                              # a picture with fewer: made up to the number with its own first (they match nothing new)
                    r = NKP - len(k)
                    k = t.cat([k, k[:1].expand(r, 2)]) if len(k) else t.zeros(NKP, 2, device=x.device)
                    d = t.cat([d, d[:1].expand(r, d.shape[1])]) if len(d) else t.zeros(NKP, 128, device=x.device)
                K.append(k[:NKP]); D.append(d[:NKP])
            return t.stack(K).float().cpu(), t.stack(D).half().cpu()

    def vectors(self, pics):
        t = self.torch
        with t.inference_mode():
            x = t.nn.functional.interpolate(pics.cuda(non_blocking=True), size=(448, 252), mode="bilinear", antialias=True)
            m = t.tensor([0.485, 0.456, 0.406], device=x.device)[None, :, None, None]; s = t.tensor([0.229, 0.224, 0.225], device=x.device)[None, :, None, None]
            f = self.dino.forward_features(((x - m) / s).half())[:, self.dino.num_prefix_tokens:].float()
            g = f.clamp(min=1e-6).pow(3).mean(1).pow(1 / 3)       # GeM over the patches
            c = f.mean(1)
            v = t.nn.functional.normalize(t.cat([t.nn.functional.normalize(g, dim=1), t.nn.functional.normalize(c, dim=1)], 1), dim=1)
            return v.cpu()

    def match(self, kq, dq, kr, dr, sizes):
        """One photo against B frames -> [(m,2) int]. kq (N,2), dq (N,D); kr (B,N,2), dr (B,N,D)."""
        t = self.torch
        with t.inference_mode():
            B = len(kr)
            sz = t.tensor(sizes, dtype=t.float32).cuda()[None].expand(B, 2)
            o = self.lg({"image0": {"keypoints": kq.cuda()[None].expand(B, -1, -1), "descriptors": dq.cuda().float()[None].expand(B, -1, -1), "image_size": sz},
                         "image1": {"keypoints": kr.cuda(), "descriptors": dr.cuda().float(), "image_size": sz}})
        m0 = o["matches0"].cpu().numpy()
        import numpy as np
        out = []
        for b in range(B):
            i = np.flatnonzero(m0[b] >= 0)
            out.append(np.stack([i, m0[b][i]], 1))
        return out


def _picture(path, k=0):
    """A picture for the features: turned upright, 960 high with its shape kept, set at the left of a SIZE sheet (what is
    over is black). -> (picture, (w, h) as kept, pixels of the sheet to one of its own)."""
    import numpy as np
    import torch
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if k:
        im = Image.fromarray(np.rot90(np.asarray(im), k).copy())
    z = min(SIZE[1] / im.size[1], SIZE[0] / im.size[0])
    nw, nh = int(round(im.size[0] * z)), int(round(im.size[1] * z))
    if (nw, nh) == SIZE:
        im = im.resize(SIZE, Image.LANCZOS)
    else:
        sheet = Image.new("RGB", SIZE); sheet.paste(im.resize((nw, nh), Image.LANCZOS), (0, 0)); im = sheet
    return torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1).float() / 255.0, (w, h), z


@app.function(image=img, gpu="L4", volumes={ROOT: vol, "/w": weights}, timeout=4 * 60 * 60, cpu=8.0, memory=49152)
def locate(run: str, walks: list, k1: int = 14, k2: int = 28, limit: int = 0, again: bool = False) -> dict:
    """The stills of `walks` under tune/<run>/stills/<walk>/ -> where each was taken."""
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    import torch
    t0 = time.time()
    say = lambda s_: print(f"    [{time.time() - t0:6.0f} s] {s_}", flush=True)
    P_ = lambda a, q_: float(np.percentile(a, q_)) if len(a) else float("nan")
    mat = lambda a: np.array(a["c2w"], np.float64).reshape(4, 4)
    apart = lambda A, B: (float(np.linalg.norm(A[:3, 3] - B[:3, 3]) * 39.37), float(np.degrees(np.arccos(np.clip((np.trace(A[:3, :3].T @ B[:3, :3]) - 1) / 2, -1, 1)))))
    vol.reload()
    refs, notes = _references()
    for n in notes:
        say(n)
    # the 640-wide stream's own lens, as its solve found it
    still = None
    try:
        _, l6 = _read_cams(open(f"{ROOT}/{STILL_LENS}/best.txt").read().strip())
        m6, w6, h6, p6 = next(iter(l6.values()))
        still = dict(f=p6[0] / max(w6, h6), k=p6[3] if m6 in (2, 3) else 0.0)
        say(f"the 640-wide stream's lens by its own solve: {p6[0]:.1f} px of {w6} x {h6}, bend {still['k']:+.4f}; the captures' in the same units: {refs[0]['f'] / refs[0]['w'] * 640:.1f} and {refs[-1]['f'] / refs[-1]['w'] * 640:.1f}")
    except Exception as e:
        say(f"(the 640-wide stream's lens could not be read: {type(e).__name__}: {str(e)[:120]}; the captures' bend and the phone's own length are used)")
    refs = [r for s_ in (0, 1) for r in [q for q in refs if q["set"] == s_][::REF_STEP]]
    n_all = len(refs)
    for r in refs:
        t_ = r["t"] - (1e5 if r["set"] else 0)
        r["skip"] = bool(r["set"] == 1 and WANDER[0] <= t_ <= WANDER[1])
        r["weak"] = bool(r["set"] == 0 and WEAK[0] <= t_ <= WEAK[1])
    pool = ThreadPoolExecutor(8)
    E = Eyes(); weights.commit()
    say(f"the models are loaded; {n_all:,} frames: {sum(r['set'] == 0 for r in refs):,} of the locked walk ({sum(r['weak'] for r in refs):,} weak), {sum(r['set'] == 1 for r in refs):,} of the second capture, {sum(r['skip'] for r in refs):,} of them left out for the solver's wandering")
    rk = [turned_upright(r["c2w"]) for r in refs]
    keep = f"{ROOT}/tune/refs2-{REF_STEP}-{NKP}"
    if os.path.exists(f"{keep}/done.json") and not again:
        KR = torch.from_numpy(np.load(f"{keep}/kp.npy")); DR = torch.from_numpy(np.load(f"{keep}/desc.npy")); VR = torch.from_numpy(np.load(f"{keep}/vec.npy"))
        if len(KR) != len(refs):
            raise RuntimeError("the kept features are of another set of frames")
        say("their features read back")
    else:
        KR, DR, VR = [], [], []
        for b in range(0, len(refs), 32):
            P = torch.stack([p[0] for p in pool.map(lambda i: _picture(refs[i]["path"], rk[i]), range(b, min(len(refs), b + 32)))])
            k, d = E.features(P); KR.append(k); DR.append(d); VR.append(E.vectors(P))
            if (b // 32) % 40 == 0:
                say(f"features on {b + len(P):,} frames")
        KR, DR, VR = torch.cat(KR), torch.cat(DR), torch.cat(VR)
        os.makedirs(keep, exist_ok=True)
        np.save(f"{keep}/kp.npy", KR.numpy()); np.save(f"{keep}/desc.npy", DR.numpy()); np.save(f"{keep}/vec.npy", VR.numpy())
        json.dump({"n": len(refs)}, open(f"{keep}/done.json", "w")); vol.commit()
    say(f"which way up: quarter turns {np.bincount(np.array(rk), minlength=4).tolist()}")
    depth = {}
    for tag in (LOCKED, SECOND):
        p = f"{ROOT}/{tag}/out/store/depth_mm.npy"
        if os.path.exists(p):
            depth[tag] = np.load(p, mmap_mode="r")
    R3 = [None] * len(refs)

    def world(i):
        """A frame's keypoints as directions in the twin (depth 1 along its axis) and as places by its own depth picture
        (nan on an edge or with none)."""
        if R3[i] is not None:
            return R3[i]
        r = refs[i]
        px = map_back(KR[i].numpy().astype(np.float64), rk[i], r["w"], r["h"], *SIZE)
        n = bend_out(np.stack([(px[:, 0] - r["cx"]) / r["f"], (px[:, 1] - r["cy"]) / r["f"]], 1), r["k"])
        d = np.concatenate([n, np.ones((len(n), 1))], 1) @ r["c2w"][:3, :3].T
        X = np.full((len(px), 3), np.nan)
        if r["store"] and r["store"][0] in depth:
            D = np.asarray(depth[r["store"][0]][r["store"][1]], np.float64) / 1000.0
            H, W = D.shape
            u = np.clip((px[:, 0] / r["w"] * W).astype(int), 1, W - 2); v = np.clip((px[:, 1] / r["h"] * H).astype(int), 1, H - 2)
            nb = np.stack([D[v + a, u + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
            z = nb[4]
            flat = (nb > 0).all(0) & ((nb.max(0) - nb.min(0)) < 0.08 * np.maximum(z, 1e-3)) & (z > 0.3) & (z < 20)
            X = np.where(flat[:, None], r["c2w"][:3, 3] + d * np.median(nb, 0)[:, None], np.nan)
        R3[i] = dict(c=r["c2w"][:3, 3], dirs=d, X=X, n=n)
        return R3[i]
    sets = np.array([r["set"] for r in refs]); rt = np.array([r["t"] for r in refs])
    RC = np.array([r["c2w"][:3, 3] for r in refs]); RF = np.array([r["c2w"][:3, 2] for r in refs])
    # a PASS: one capture's frames with no gap over 30 s in what a photo was matched to
    usable = np.array([not r["skip"] for r in refs])
    VRg = VR.cuda().half()

    def pick(score, k, gap=1.0, spread=0.0, only=None):
        """The k best by score, half from each capture (or all from `only`), not two within `gap` s of one another nor (of one
        pass) within `spread` m."""
        out = []
        for s_ in ((0, 1) if only is None else (only,)):
            took = []
            for i in np.argsort(-np.where((sets == s_) & usable, score, -np.inf)):
                if not np.isfinite(score[i]) or sets[i] != s_ or not usable[i] or len(took) >= (k // 2 if only is None else k):
                    break
                if all(abs(rt[i] - rt[j]) >= gap and (abs(rt[i] - rt[j]) > 30 or spread == 0 or np.linalg.norm(RC[i] - RC[j]) >= spread) for j in took):
                    took.append(int(i))
            out += took
        return out

    def matched(kq, dq, idx):
        ms = []
        for b in range(0, len(idx), 14):
            part = idx[b:b + 14]
            ms += list(zip(part, E.match(kq, dq, KR[part], DR[part], SIZE)))
        ms = [(j, m) for j, m in ms if len(m) >= 8]
        for j, _ in ms:
            world(j)
        return ms

    # THE SECOND CAPTURE'S FRAMES TESTED against the locked walk's alone, each as if it were a photo
    vet = np.full(len(refs), -2 if limit else -1)           # -1 not told, 0 off, 1 kept, -2 not asked
    vf = f"{keep}/vet.json"
    if os.path.exists(vf) and not again:
        vet = np.array(json.load(open(vf))["vet"]); off_ = None
    else:
        idx2 = [i for i in range(len(refs)) if sets[i] == 1 and usable[i]]
        if limit:
            idx2 = idx2[:: max(1, len(idx2) // (3 * limit))]
        fut = {}
        for q_, i in enumerate(idx2):
            sim_ = (VRg @ VR[i].cuda().half()).float().cpu().numpy()
            near = np.linalg.norm(RC - RC[i], axis=1) < 10
            j = pick(np.where(near & (RF @ RF[i] > 0.5), sim_, -np.inf), 12, gap=1.0, spread=0.3, only=0)
            if len(j) < 3:
                continue
            r = refs[i]
            ms = matched(KR[i], DR[i], j)
            up = np.array([[SIZE[0] / r["h"], 0], [0, SIZE[1] / r["w"]]])
            # the frame as an upright photo: its keypoints on the sheet, its lens turned with it (the sheet is the picture whole)
            qd = dict(fx=r["f"] * up[0, 0], fy=r["f"] * up[1, 1], cx=SIZE[0] / 2 + (r["cy"] - r["h"] / 2) * up[0, 0] * (1 if rk[i] == 1 else -1), cy=SIZE[1] / 2 + (r["cx"] - r["w"] / 2) * up[1, 1] * (-1 if rk[i] == 1 else 1), k=r["k"], w=SIZE[0], h=SIZE[1], xy=KR[i].numpy().astype(np.float64))
            if rk[i] not in (1, 3):
                continue
            fut[i] = pool.submit(lambda qd_, ms_: solve_photo(qd_, [(j_, pair_holds(qd_, m_, R3[j_])) for j_, m_ in ms_], {a: R3[a] for a, _ in ms_}), qd, ms)
            if q_ % 400 == 0:
                say(f"the second capture's frames tested: {q_:,} of {len(idx2):,}")
        dm, dd, tm, su = [], [], [], []
        for i, f_ in fut.items():
            a = f_.result()
            if not good(a):
                continue
            k_ = rk[i]
            Rz = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]) if k_ == 1 else np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]])
            M = mat(a); M[:3, :3] = M[:3, :3] @ Rz.T          # back from the upright picture's axes to the sensor's
            m_, d_ = apart(M, refs[i]["c2w"])
            vet[i] = int(m_ < 3.0 + 2 * max(a["sd_m"]) * 39.37 and d_ < 0.6)
            dm.append(m_); dd.append(d_); tm.append(rt[i] - 1e5); su.append(max(a["sd_m"]) * 39.37)
        tm = np.array(tm)
        say(f"THE SECOND CAPTURE'S CAMERAS AGAINST THE LOCKED WALK'S FRAMES ALONE: {len(idx2):,} asked, {len(dm):,} told: {P_(dm, 50):.1f} / {P_(dm, 80):.1f} / {P_(dm, 95):.1f} in and {P_(dd, 50):.2f} / {P_(dd, 80):.2f} / {P_(dd, 95):.2f} degrees off (50/80/95%; each answer's own error {P_(su, 50):.1f} in); kept {int((vet == 1).sum()):,}, off {int((vet == 0).sum()):,}")
        say("  by two minutes of it: " + "; ".join(f"{int(m0 // 60)}:00 {int(((tm >= m0) & (tm < m0 + 120)).sum())} told, {P_(np.array(dm)[(tm >= m0) & (tm < m0 + 120)], 50):.1f} in" for m0 in range(0, 1500, 120) if ((tm >= m0) & (tm < m0 + 120)).any()))
        if not limit:
            json.dump({"vet": vet.tolist()}, open(vf, "w")); vol.commit()
    usable &= vet != 0
    result = {"refs": [[r["name"], int(r["set"]), round(float(r["t"] - (1e5 if r["set"] else 0)), 2), int(vet[i]), bool(r["weak"])] for i, r in enumerate(refs)], "walks": {}, "lens": {}}
    W = {}

    def answers(q, ms):
        """From every frame, then from each pass alone."""
        rr = {j: R3[j] for j, _ in ms}
        ms = [(j, pair_holds(q, m, R3[j])) for j, m in ms]
        ms = [(j, m) for j, m in ms if len(m)]
        a = solve_photo(q, ms, rr)
        out = {"all": a, "passes": [], "tied": len(ms)}
        if not a:
            return out
        js = sorted((j for j, _ in ms), key=lambda j: rt[j])
        groups, cur = [], []
        for j in js:
            if cur and rt[j] - rt[cur[-1]] > 30:
                groups.append(cur); cur = []
            cur.append(j)
        groups.append(cur)
        for g in groups:
            if len(g) >= 3 and len(groups) > 1:
                gs = set(g)
                b = solve_photo(q, [(j, m) for j, m in ms if j in gs], rr, boots=8)       # from nothing: an answer of its own
                if good(b):
                    out["passes"].append(dict(set=int(sets[g[0]]), t=round(float(rt[g[0]] % 1e5), 1), weak=bool(any(refs[j]["weak"] for j in g)), told=bool(any(vet[j] == 1 or sets[j] == 0 for j in g)), c2w=b["c2w"], sd_m=b["sd_m"], sd_deg=b["sd_deg"], points=b["points"], frames=b["frames"]))
        return out

    # 1. EVERY WALK'S PHOTOS, FIRST BY LIKENESS (not when an earlier go has said where the map stands: nothing is gained)
    seeded = os.path.exists(f"{ROOT}/tune/map-seed.json")
    for walk in walks:
        d = f"{ROOT}/tune/{run}/stills/{walk}"
        S = json.load(open(f"{d}/stills.json"))
        if limit:
            S = S[:: max(1, len(S) // limit)][:limit]
        KQ, DQ, VQ, qs, ph, br = [], [], [], [], [], []
        for b in range(0, len(S), 32):
            got = list(pool.map(lambda s_: _picture(f"{d}/{s_['name']}"), S[b:b + 32]))
            P = torch.stack([g[0] for g in got]); br += P.mean((1, 2, 3)).tolist()
            k, ds = E.features(P); KQ.append(k); DQ.append(ds); VQ.append(E.vectors(P))
            for s_, (_, (w, h), z), kk in zip(S[b:b + 32], got, k):
                # THE LENS: the phone's own length, with the bend the captures' solves found (trial 3 of 2026-12-23: on every one
                # of six walks 0.98 of the solve's length fitted best, which IS the phone's own, and the bend as it was)
                f_ = 0.5 * (s_["fx"] + s_["fy"])
                ph.append((still["f"] * h if still else f_) / f_)
                xy = kk.numpy().astype(np.float64) / z
                xy[(xy[:, 0] > w) | (xy[:, 1] > h)] = np.nan
                qs.append(dict(fx=f_, fy=f_, cx=s_["cx"], cy=s_["cy"], k=0.5 * (refs[0]["k"] + refs[-1]["k"]), w=w, h=h, xy=np.nan_to_num(xy, nan=-1e4)))
        KQ, DQ, VQ = torch.cat(KQ), torch.cat(DQ), torch.cat(VQ)
        sim = (VQ.cuda().half() @ VRg.T).float().cpu().numpy()
        tried, fut = [None] * len(S), {}
        for i in range(len(S)):
            tried[i] = matched(KQ[i], DQ[i], pick(sim[i], k1, gap=1.0, spread=0.3)) if not seeded else []
            fut[i] = pool.submit(answers, qs[i], tried[i])
        A = [fut[i].result() for i in range(len(S))]
        W[walk] = dict(S=S, KQ=KQ, DQ=DQ, qs=qs, sim=sim, tried=tried, A=A, app=[np.array(s_["app"], np.float64).reshape(4, 4) for s_ in S], map=[np.array(s_["map"], np.float64).reshape(4, 4) if s_.get("map") else None for s_ in S])
        best = [max((len(m) for _, m in t), default=0) for t in tried]
        say(f"walk {walk}: {len(S):,} photos (brightness {P_(br, 50):.2f}); the solve's length for this stream over the phone's own {P_(ph, 50):.4f}; by likeness {sum(good(a['all']) for a in A):,} with a camera; the most matches with one frame {P_(best, 50):.0f} / {P_(best, 80):.0f} / {P_(best, 95):.0f} (50/80/95%)")

    # 2. ROUGHLY WHERE THE MAP STANDS IN THE TWIN: the walks share one map (their update placed them on it), so each photo
    #    with a camera says a turn about the upright and a shift; most of the sure ones agree on one. Used to choose
    #    which frames to compare a photo with, and to throw out an answer 8 ft or 12 degrees from everything else.
    def yaw_shift(T):
        """A turn about the upright and a shift from a whole one (map to twin)."""
        th = np.arctan2(T[0, 2] - T[2, 0], T[0, 0] + T[2, 2])
        c_, s_ = np.cos(th), np.sin(th)
        return th, np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])

    def consensus():
        V = []
        for walk in walks:
            w_ = W[walk]
            for i, a in enumerate(w_["A"]):
                if good(a["all"]) and w_["map"][i] is not None:
                    M = mat(a["all"]); T = M @ np.linalg.inv(w_["map"][i])
                    th, Ry = yaw_shift(T)
                    V.append((walk, i, th, Ry, M[:3, 3], w_["map"][i][:3, 3]))
        if len(V) < 3:
            return None, 0, len(V)
        best = (0, None)
        for a in range(len(V)):
            Ry, t = V[a][3], V[a][4] - V[a][3] @ V[a][5]
            n = [b for b in range(len(V)) if np.linalg.norm((Ry @ V[b][5] + t - V[b][4])[[0, 2]]) < 2.5 and abs((np.degrees(V[b][2] - V[a][2]) + 180) % 360 - 180) < 10]
            if len(n) > best[0]:
                best = (len(n), n)
        n = best[1]
        A_ = np.array([V[b][5] for b in n]); B_ = np.array([V[b][4] for b in n])
        th = np.angle(np.mean(np.exp(1j * np.array([V[b][2] for b in n]))))
        if len(n) >= 5:                                        # many: the turn from where they stand, better than from how they look
            a_, b_ = (A_ - A_.mean(0))[:, [0, 2]], (B_ - B_.mean(0))[:, [0, 2]]
            if np.linalg.norm(a_.std(0)) > 4:
                th = np.arctan2((a_[:, 1] * b_[:, 0] - a_[:, 0] * b_[:, 1]).sum(), (a_ * b_).sum())
        c_, s_ = np.cos(th), np.sin(th)
        Ry = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])
        T = np.eye(4); T[:3, :3] = Ry; T[:3, 3] = np.median(B_ - A_ @ Ry.T, 0)
        res = np.linalg.norm((A_ @ Ry.T + T[:3, 3] - B_)[:, [0, 2]], axis=1)
        return T, len(n), len(V), res, sorted({V[b][0] for b in n})

    seed_f = f"{ROOT}/tune/map-seed.json"          # where the map stood in an earlier go (only to choose frames)

    def one_round(name, reach, wide, k):
        C_ = consensus()
        if C_[0] is None and os.path.exists(seed_f):
            z_ = json.load(open(seed_f)); C_ = (np.array(z_["T"]).reshape(4, 4), 0, 0, np.zeros(1), [])
            say(f"{name}: where the map stands is taken from an earlier go ({z_['n']:,} photos agreed)")
        T = C_[0]
        if T is None:
            say(f"{name}: too few sure photos on the map ({C_[2]}) to say where it stands"); return False
        say(f"{name}: {C_[1]:,} of {C_[2]:,} sure photos, of {len(C_[4])} walks, agree on where the map stands in the twin: {P_(C_[3], 50) * 3.281:.1f} ft off it in the middle, {P_(C_[3], 80) * 3.281:.1f} on 80%")
        for walk in walks:
            w_ = W[walk]; S, A = w_["S"], w_["A"]
            sure = {}
            for i, a in enumerate(A):
                if good(a["all"]):
                    M = mat(a["all"])
                    if w_["map"][i] is not None:
                        G = T @ w_["map"][i]
                        if np.linalg.norm((G - M)[[0, 2], 3]) > 2.5 or apart(G, M)[1] > 14:
                            A[i] = {"all": None, "passes": [], "thrown": True}; continue
                    sure[i] = M
            fut, nearest = {}, []
            for i in range(len(S)):
                if i in sure and A[i]["all"]["points"] > 300:
                    continue
                near = sorted((j for j in sure if abs(S[j]["t"] - S[i]["t"]) <= 40 and j != i), key=lambda j: abs(S[j]["t"] - S[i]["t"]))[:5]
                if near:                                       # by the app's own step from neighbours that have a camera
                    G = np.array([sure[j] @ np.linalg.inv(w_["app"][j]) @ w_["app"][i] for j in near])
                    c = np.median(G[:, :3, 3], 0); fwd = G[:, :3, 2].mean(0)
                elif w_["map"][i] is not None:
                    G = T @ w_["map"][i]; c = G[:3, 3]; fwd = G[:3, 2]
                else:
                    continue
                fwd = fwd / (np.linalg.norm(fwd) + 1e-9)
                dist = np.linalg.norm((RC - c)[:, [0, 2]], axis=1); ang = np.degrees(np.arccos(np.clip(RF @ fwd, -1, 1)))
                sc = np.where((dist < reach) & (ang < wide), -(dist / 1.5 + ang / 12.0) + 3.0 * w_["sim"][i], -np.inf)
                had = {a for a, _ in w_["tried"][i]}
                idx = [j for j in pick(sc, k, gap=0.9, spread=0.5) if j not in had]
                if np.isfinite(sc).any():
                    nearest.append((dist[np.argmax(sc)], ang[np.argmax(sc)]))
                if not idx:
                    continue
                w_["tried"][i] = w_["tried"][i] + matched(w_["KQ"][i], w_["DQ"][i], idx)
                fut[i] = pool.submit(answers, w_["qs"][i], w_["tried"][i])
            n0 = len(sure)
            for i, f_ in fut.items():
                b, a = f_.result(), A[i]
                if good(b["all"]) and (not good(a["all"]) or b["all"]["points"] >= a["all"]["points"]):
                    A[i] = b
                elif not good(a["all"]) and b["all"]:
                    A[i] = dict(b, unsure=True)
            best = [max((len(m) for _, m in t), default=0) for t in w_["tried"]]
            nn = np.array(nearest) if nearest else np.zeros((0, 2))
            say(f"  walk {walk}: {n0:,} -> {sum(good(a['all']) for a in A):,} of {len(S):,} with a camera; the best-placed frame stood {P_(nn[:, 0], 50) * 3.281:.1f} ft and {P_(nn[:, 1], 50):.0f} degrees off in the middle ({len(S) - len(nn):,} had none within reach); the most matches with one frame {P_(best, 50):.0f} / {P_(best, 80):.0f} / {P_(best, 95):.0f}")
            result["walks"][walk] = [dict(name=S[i]["name"], **{k_: v for k_, v in A[i].items() if k_ != "unsure"}) for i in range(len(S))]
            os.makedirs(f"{ROOT}/tune/{run}", exist_ok=True)
            json.dump(result, open(f"{ROOT}/tune/{run}/locate.json", "w"))
        vol.commit()
        return True
    ok_ = one_round("second pass", 6.0, 45, k2) and one_round("third pass", 4.0, 35, k2)
    C_ = consensus()
    if C_[0] is not None and C_[1] >= 8:
        json.dump({"T": C_[0].ravel().tolist(), "n": C_[1]}, open(seed_f, "w")); vol.commit()

    # 3. WHAT CAME OF IT
    for walk in walks:
        w_ = W[walk]; S, A, qs, tried = w_["S"], w_["A"], w_["qs"], w_["tried"]
        ok2 = [i for i in range(len(S)) if good(A[i]["all"])]
        al = [A[i]["all"] for i in ok2]
        why = {"no camera at all": 0, "under 40 points": 0, "under 3 frames": 0, "frames that say otherwise": 0, "its own error": 0}
        for i in range(len(S)):
            a = A[i]["all"]
            if good(a):
                continue
            key = "no camera at all" if not a else "under 40 points" if a["points"] < 40 else "under 3 frames" if a["frames"] < 3 else "frames that say otherwise" if a["against"] > 0.35 else "its own error"
            why[key] += 1
        tie = [a_.get("tied", 0) for a_ in A]
        say(f"walk {walk}: {len(ok2):,} of {len(S):,} WITH A CAMERA (not: {', '.join(f'{k_} {v}' for k_, v in why.items() if v)}); frames that hold with a photo by themselves {P_(tie, 20):.0f} / {P_(tie, 50):.0f} / {P_(tie, 80):.0f} (a fifth under, middle, a fifth over), none for {sum(t == 0 for t in tie):,}; the photo's own points held {P_([a['points'] for a in al], 50):.0f} in the middle (a tenth under {P_([a['points'] for a in al], 10):.0f}), in {P_([a['frames'] for a in al], 50):.0f} frames; across their lines {P_([a['across_px'] for a in al], 50):.2f} px; the frames stand {P_([a['side_m'] for a in al], 50) * 3.281:.1f} ft to the side; its own error {P_([max(a['sd_m']) for a in al], 50) * 39.37:.1f} / {P_([max(a['sd_m']) for a in al], 80) * 39.37:.1f} in, {P_([max(a['sd_deg']) for a in al], 50):.2f} / {P_([max(a['sd_deg']) for a in al], 80):.2f} degrees (50/80%)")
        tm = np.array([S[i]["t"] for i in ok2]); end = S[-1]["t"] if S else 1
        if len(tm):
            gap = np.diff(np.concatenate([[S[0]["t"]], np.sort(tm), [end]]))
            say(f"  by tenths of the walk: {[int(((tm >= end * q_ / 10) & (tm < end * (q_ + 1) / 10 + 1e-6)).sum()) for q_ in range(10)]}; the longest time without one {gap.max():.0f} s, half the walk lies in gaps under {P_(np.repeat(gap, np.maximum(1, gap.astype(int))), 50):.0f} s")
            # neighbours: the app's own step between two photos up to 5 s apart against the step between their cameras
            sd, sr = [], []
            for a_, b_ in zip(ok2[:-1], ok2[1:]):
                if S[b_]["t"] - S[a_]["t"] <= 5:
                    X = np.linalg.inv(w_["app"][a_]) @ w_["app"][b_]; Y = np.linalg.inv(mat(A[a_]["all"])) @ mat(A[b_]["all"])
                    m_, g_ = apart(X, Y); sd.append(m_); sr.append(g_)
            if sd:
                say(f"  THE STEP TO THE NEXT PHOTO against the app's own ({len(sd):,} steps of 5 s or less): {P_(sd, 50):.1f} / {P_(sd, 80):.1f} / {P_(sd, 95):.1f} in, {P_(sr, 50):.2f} / {P_(sr, 80):.2f} / {P_(sr, 95):.2f} degrees apart (two photos' errors and the app's in it)")
        for nm, want in (("two passes of one capture", lambda p, q_: p["set"] == q_["set"]), ("one pass of each capture", lambda p, q_: p["set"] != q_["set"])):
            dc, dr, ex = [], [], []
            for i in ok2:
                ps = [p for p in A[i]["passes"] if not p["weak"]]
                for x in range(len(ps)):
                    for y in range(x + 1, len(ps)):
                        if want(ps[x], ps[y]):
                            m_, d_ = apart(mat(ps[x]), mat(ps[y])); dc.append(m_); dr.append(d_); ex.append(39.37 * np.hypot(np.linalg.norm(ps[x]["sd_m"]), np.linalg.norm(ps[y]["sd_m"])))
            if dc:
                say(f"  THE SAME PHOTO BY {nm.upper()} ({len(dc):,} pairs): {P_(dc, 50):.1f} / {P_(dc, 80):.1f} / {P_(dc, 95):.1f} in apart, {P_(dr, 50):.2f} / {P_(dr, 80):.2f} / {P_(dr, 95):.2f} degrees (50/80/95%); their own errors say {P_(ex, 50):.1f} in in the middle")
        try:
            some = [i for i in ok2 if A[i]["all"]["points"] >= 80]
            some = some[:: max(1, len(some) // 60)][:60]
            held = {i: [(j, pair_holds(qs[i], m, R3[j])) for j, m in tried[i]] for i in some}
            tab = []
            for fs in (0.97, 0.98, 0.985, 0.99, 0.995, 1.0, 1.005, 1.01, 1.02) if len(some) >= 5 else ():
                for dk in (-0.05, -0.025, 0.0, 0.025, 0.05):
                    tot, n_ = 0.0, 0
                    for i in some:
                        G = gather(qs[i], held[i], R3)
                        kp, X, D, Cc, wh = G
                        rq = rays_of(qs[i], kp, fs, qs[i]["k"] + dk)
                        M = mat(A[i]["all"]); f_ = qs[i]["fx"] * fs
                        ac = np.abs(_split(M[:3, :3], M[:3, 3], rq, X, D, Cc, f_)[0]) < 8
                        if ac.sum() < 40:
                            continue
                        _, _, a2, _ = refine_joint(M[:3, :3], M[:3, 3], rq[ac], X[ac], D[ac], Cc[ac], f_, np.full(int(ac.sum()), 1.3), np.ones(int(ac.sum())), rounds=6)
                        tot += float(np.minimum(np.abs(a2), 6.0).mean()); n_ += 1
                    tab.append((tot / max(1, n_), fs, dk))
            if tab:
                tab.sort(); result["lens"][walk] = tab
                say(f"  THE LENS TRIED on {len(some)} photos: best {tab[0][1]:.3f} of the phone's length with {tab[0][2]:+.3f} on the bend ({tab[0][0]:.3f} px across the lines in the mean), then {tab[1][1]:.3f} {tab[1][2]:+.3f} ({tab[1][0]:.3f}); as used {next(t for t in tab if t[1] == 1.0 and t[2] == 0.0)[0]:.3f}; with no bend {next(t for t in tab if t[1] == 1.0 and t[2] == -0.05)[0]:.3f}")
        except Exception as e:
            say(f"  (the lens was not tried: {type(e).__name__}: {str(e)[:120]})")
        result["walks"][walk] = [dict(name=S[i]["name"], **{k_: v for k_, v in A[i].items() if k_ != "unsure"}) for i in range(len(S))]
    json.dump(result, open(f"{ROOT}/tune/{run}/locate.json", "w")); vol.commit()
    result["seconds"] = round(time.time() - t0)
    return result


@app.local_entrypoint()
def main(stills: str, out: str, run: str = "locate1", limit: int = 0, k1: int = 14, k2: int = 28, again: int = 0):
    walks = sorted(w for w in os.listdir(stills) if os.path.exists(os.path.join(stills, w, "stills.json")))
    with vol.batch_upload(force=True) as b:
        for w in walks:
            b.put_directory(os.path.join(stills, w), f"/tune/{run}/stills/{w}")
    print(f"  the photos of {len(walks)} walks sent", flush=True)
    r = locate.remote(run, walks, k1, k2, limit, bool(again))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    json.dump(r, open(out, "w"))
    print(f"  WHERE THE PHOTOS WERE TAKEN: {sum(len(v) for v in r['walks'].values()):,} photos of {len(walks)} walks, {r['seconds']} s on the machine", flush=True)
