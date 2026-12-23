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
  4. and THE SAME WITH NO DEPTH IN IT: the photo's camera moved to where its matches lie best on their epipolar lines
     against the frames' known cameras (many frames at different places fix it wholly). This is the camera kept; how far
     the first stood from it is said.
  5. each photo solved three times: from every frame, from the locked walk's alone (snow), from the second capture's
     alone (no snow). Two answers with no frame in common are the check on the whole step.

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
REF_STEP = 2
SIZE = (540, 960)          # w, h of every upright picture the features are taken on
NKP = 1536
img = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "libgl1", "libglib2.0-0")
    .pip_install("torch==2.6.0", "torchvision==0.21.0", "numpy<2.3", "pillow", "scipy", "timm==1.0.15", "poselib==2.0.4", "opencv-python-headless", "huggingface_hub")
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


def refine_epipolar(R0, c0, rays_q, rays_r, Rr, cr, f, robust=1.0, rounds=20):
    """The photo's camera from directions alone. rays_q (n,3): the photo's matches as directions in its own camera
    (z forward, unit z); rays_r (n,3): the frames' matches as directions IN THE WORLD (any length); Rr is not needed; cr
    (n,3): the frames' centres. Residual: how far, in the photo's own pixels (f), a match lies off the epipolar line its
    frame's ray draws. Gauss-Newton on turn and place, Huber's weights. -> (R c2w, c, residuals px, cov 6x6)"""
    import numpy as np
    R, c = R0.copy(), c0.copy()

    def res(R, c):
        # the ray c_r + s d_r seen from the photo: its epipolar plane's normal n = (c_r - c) x d_r (world); the photo's
        # direction q (world R q) should lie in it. In the photo's camera: line l = R^T n; the distance of the match's
        # image point (x, y, 1) from the line l, in pixels
        n = np.cross(cr - c, rays_r)
        l = n @ R                                 # rows R^T n
        den = np.hypot(l[:, 0], l[:, 1]) + 1e-12
        return f * (l * rays_q).sum(1) / den
    r = res(R, c)
    cov = np.full((6, 6), np.nan)
    for _ in range(rounds):
        J = np.zeros((len(r), 6))
        for k in range(3):
            d = np.zeros(3); d[k] = 1e-5
            J[:, k] = (res(R @ exp_so3(d), c) - r) / 1e-5
            d = np.zeros(3); d[k] = 1e-4
            J[:, 3 + k] = (res(R, c + d) - r) / 1e-4
        a = np.abs(r)
        w = np.where(a <= robust, 1.0, robust / np.maximum(a, 1e-9))
        H = (J * w[:, None]).T @ J
        g = (J * w[:, None]).T @ r
        try:
            step = -np.linalg.solve(H + 1e-9 * np.eye(6) * np.trace(H), g)
        except np.linalg.LinAlgError:
            break
        R2, c2 = R @ exp_so3(step[:3]), c + step[3:]
        r2 = res(R2, c2)
        hub = lambda v: np.where(np.abs(v) <= robust, 0.5 * v ** 2, robust * (np.abs(v) - 0.5 * robust)).sum()
        if hub(r2) > hub(r) * (1 + 1e-9):
            break
        done = np.linalg.norm(step[:3]) < 1e-6 and np.linalg.norm(step[3:]) < 1e-5
        R, c, r = R2, c2, r2
        try:
            s2 = float((w * r ** 2).sum() / max(1, len(r) - 6))
            cov = np.linalg.inv(H) * s2
        except np.linalg.LinAlgError:
            pass
        if done:
            break
    return R, c, r, cov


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


def solve_photo(q, matches, refs, n_min=30, seed=0):
    """One photo's camera. q: dict(fx, fy, cx, cy, k, xy (N,2) its keypoints in its own pixels). matches: [(ref index,
    (m,2) int [photo keypoint, ref keypoint])]. refs[i]: dict(c, dirs (K,3) world directions, X (K,3) world points or nan).
    -> dict or None."""
    import numpy as np
    import poselib
    p2, X, D, Cc, which = [], [], [], [], []
    for i, m in matches:
        if not len(m):
            continue
        r = refs[i]
        p2.append(q["xy"][m[:, 0]]); X.append(r["X"][m[:, 1]]); D.append(r["dirs"][m[:, 1]]); Cc.append(np.repeat(r["c"][None], len(m), 0)); which.append(np.full(len(m), i))
    if not p2:
        return None
    p2, X, D, Cc, which = map(np.concatenate, (p2, X, D, Cc, which))
    f = 0.5 * (q["fx"] + q["fy"])
    n = bend_out(np.stack([(p2[:, 0] - q["cx"]) / q["fx"], (p2[:, 1] - q["cy"]) / q["fy"]], 1), q["k"])
    ok3 = np.isfinite(X).all(1)
    if ok3.sum() < n_min:
        return None
    pix = n * f
    pose, info = poselib.estimate_absolute_pose(pix[ok3], X[ok3], {"model": "SIMPLE_PINHOLE", "width": 2000, "height": 2000, "params": [f, 0.0, 0.0]},
                                                {"max_reproj_error": 6.0, "max_iterations": 5000, "min_iterations": 200, "seed": seed}, {"loss_type": "HUBER", "loss_scale": 1.5})
    inl = np.array(info["inliers"], bool)
    if inl.sum() < n_min:
        return None
    Rw2c = np.array(pose.R); t = np.array(pose.t)
    R1, c1 = Rw2c.T, -Rw2c.T @ t
    # with no depth in it: the matches that lie on their epipolar lines under the first answer, those with a depth and those without
    rq = np.concatenate([n, np.ones((len(n), 1))], 1)

    def off(R, c):
        l = np.cross(Cc - c, D) @ R
        return f * (l * rq).sum(1) / (np.hypot(l[:, 0], l[:, 1]) + 1e-12)
    use = np.zeros(len(n), bool); use[np.flatnonzero(ok3)[inl]] = True
    use |= (~ok3) & (np.abs(off(R1, c1)) < 4.0) & np.isin(which, np.unique(which[use]))
    R, c, r, cov = R1, c1, off(R1, c1)[use], None
    for _ in range(2):
        R, c, r, cov = refine_epipolar(R1, c1, rq[use], D[use], None, Cc[use], f)
        o = np.abs(off(R, c))
        nxt = use & (o < max(3.0, 4 * np.median(np.abs(r)) * 1.4826))
        if nxt.sum() < n_min or (nxt == use).all():
            break
        use = nxt
    # how far the matched points (with their depth) miss the photo under the kept camera
    Y = (X[use & ok3] - c) @ R
    z = Y[:, 2]
    miss = np.hypot(Y[:, 0] / z * f - pix[use & ok3][:, 0], Y[:, 1] / z * f - pix[use & ok3][:, 1])
    # how far apart the frames that hold it stand, seen from the photo's nearest matched things: what fixes the place
    ur, nr = np.unique(which[use], return_counts=True)
    cen = np.array([refs[i]["c"] for i in ur])
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = c
    sd = np.sqrt(np.clip(np.diag(cov), 0, None)) if cov is not None else np.full(6, np.nan)
    p = pix[use]
    area = float((np.percentile(p[:, 0], 95) - np.percentile(p[:, 0], 5)) * (np.percentile(p[:, 1], 95) - np.percentile(p[:, 1], 5)) / (q["w"] * q["h"] * (f / (0.5 * (q["fx"] + q["fy"]))) ** 2))
    return {"c2w": [round(float(v), 6) for v in M.ravel()], "matches": int(len(n)), "in": int(use.sum()), "frames": int((nr >= 8).sum()),
            "epi_px": round(float(np.median(np.abs(r))), 3), "miss_px": round(float(np.median(miss)), 2) if len(miss) else None,
            "from_depth_m": round(float(np.linalg.norm(c - c1)), 4), "from_depth_deg": round(float(np.degrees(np.arccos(np.clip((np.trace(R1.T @ R) - 1) / 2, -1, 1)))), 3),
            "sd_m": [round(float(v), 5) for v in sd[3:]], "sd_deg": [round(float(np.degrees(v)), 4) for v in sd[:3]],
            "spread_m": round(float(np.linalg.norm(cen.std(0))), 3), "area": round(area, 3), "z_mid": round(float(np.median(z)), 2) if len(z) else None,
            "refs": [int(i) for i in ur[np.argsort(-nr)][:12]]}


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
    import numpy as np
    import torch
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if k:
        im = Image.fromarray(np.rot90(np.asarray(im), k).copy())
    im = im.resize(SIZE, Image.LANCZOS)
    return torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1).float() / 255.0, (w, h)


@app.function(image=img, gpu="L4", volumes={ROOT: vol, "/w": weights}, timeout=4 * 60 * 60, cpu=8.0, memory=49152)
def locate(run: str, walks: list, k1: int = 14, k2: int = 28, limit: int = 0, again: bool = False) -> dict:
    """The stills of `walks` under tune/<run>/stills/<walk>/ -> where each was taken."""
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    import torch
    t0 = time.time()
    say = lambda s: print(f"    [{time.time() - t0:6.0f} s] {s}", flush=True)
    vol.reload()
    refs, notes = _references()
    for n in notes:
        say(n)
    refs = [r for s_ in (0, 1) for r in [q for q in refs if q["set"] == s_][::REF_STEP]]
    pool = ThreadPoolExecutor(8)
    E = Eyes(); weights.commit()
    say(f"the models are loaded; {len(refs):,} frames to match against ({sum(r['set'] == 0 for r in refs):,} of the locked walk, {sum(r['set'] == 1 for r in refs):,} of the second capture)")
    rk = [turned_upright(r["c2w"]) for r in refs]
    keep = f"{ROOT}/tune/refs-{REF_STEP}-{NKP}"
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
    # each frame's keypoints as directions in the world, and as places by its own depth picture
    depth = {}
    for tag in (LOCKED, SECOND):
        p = f"{ROOT}/{tag}/out/store/depth_mm.npy"
        if os.path.exists(p):
            depth[tag] = np.load(p, mmap_mode="r")
    R3 = [None] * len(refs)

    def world(i):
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
            z = np.median(np.where(nb > 0, nb, np.nan), 0) if len(px) else np.zeros(0)
            with np.errstate(invalid="ignore"):
                flat = (nb > 0).all(0) & ((nb.max(0) - nb.min(0)) < 0.08 * nb[4])       # not on an edge
            X = np.where((flat & (z > 0.3) & (z < 20))[:, None], r["c2w"][:3, 3] + d * z[:, None], np.nan)
        R3[i] = dict(c=r["c2w"][:3, 3], dirs=d, X=X)
        return R3[i]
    sets = np.array([r["set"] for r in refs]); rt = np.array([r["t"] for r in refs])
    RC = np.array([r["c2w"][:3, 3] for r in refs]); RF = np.array([r["c2w"][:3, 2] for r in refs])
    VRg = VR.cuda().half()

    def pick(score, k, gap=1.0):
        """The k best by score, half from each capture, not two within `gap` seconds of one another."""
        out = []
        for s_ in (0, 1):
            took = []
            for i in np.argsort(-np.where(sets == s_, score, -np.inf)):
                if not np.isfinite(score[i]) or sets[i] != s_ or len(took) >= k // 2:
                    break
                if all(abs(rt[i] - rt[j]) >= gap for j in took):
                    took.append(int(i))
            out += took
        return out
    lensk = float(np.median([r["k"] for r in refs if r["set"] == 1]))
    result = {"refs": [[r["name"], int(r["set"])] for r in refs], "walks": {}}
    for walk in walks:
        d = f"{ROOT}/tune/{run}/stills/{walk}"
        S = json.load(open(f"{d}/stills.json"))
        if limit:
            S = S[:: max(1, len(S) // limit)][:limit]
        PQ = []
        KQ, DQ, VQ = [], [], []
        for b in range(0, len(S), 32):
            got = list(pool.map(lambda s_: _picture(f"{d}/{s_['name']}"), S[b:b + 32]))
            P = torch.stack([g[0] for g in got])
            k, ds = E.features(P); KQ.append(k); DQ.append(ds); VQ.append(E.vectors(P)); PQ += [g[1] for g in got]
        KQ, DQ, VQ = torch.cat(KQ), torch.cat(DQ), torch.cat(VQ)
        sim = (VQ.cuda().half() @ VRg.T).float().cpu().numpy()
        qs = []
        for i, s_ in enumerate(S):
            w, h = PQ[i]
            xy = KQ[i].numpy().astype(np.float64) * [w / SIZE[0], h / SIZE[1]]
            qs.append(dict(fx=s_["fx"], fy=s_["fy"], cx=s_["cx"], cy=s_["cy"], k=lensk, w=w, h=h, xy=xy))

        def try_(i, idx):
            ms = []
            for b in range(0, len(idx), 14):
                part = idx[b:b + 14]
                ms += list(zip(part, E.match(KQ[i], DQ[i], KR[part], DR[part], SIZE)))
            return [(j, m) for j, m in ms if len(m) >= 8]

        def answers(i, ms):
            q = qs[i]
            rr = {j: world(j) for j, _ in ms}
            a = solve_photo(q, ms, rr)
            out = {"all": a}
            for s_, nm in ((0, "locked"), (1, "second")):
                out[nm] = solve_photo(q, [(j, m) for j, m in ms if sets[j] == s_], rr)
            return out
        A = [None] * len(S)
        fut = {}
        for i in range(len(S)):
            ms = try_(i, pick(sim[i], k1))
            for j, _ in ms:
                world(j)
            fut[i] = pool.submit(answers, i, ms)
        for i, f_ in fut.items():
            A[i] = f_.result()
        ok1 = [i for i in range(len(S)) if A[i]["all"] and A[i]["all"]["in"] >= 60 and A[i]["all"]["frames"] >= 3]
        say(f"walk {walk}: {len(S):,} photos; first pass, by likeness: {len(ok1):,} with a camera (60 matches or more in 3 frames or more)")
        # SECOND PASS: frames that stand and look near where the photo should be. `app` is the app's own camera for each
        # photo (its session's frame): the step from a neighbour with a camera says about where, to choose frames only
        app_ = [np.array(s_["app"], np.float64).reshape(4, 4) if s_.get("app") else None for s_ in S]
        good = {i: np.array(A[i]["all"]["c2w"]).reshape(4, 4) for i in ok1}
        again_n = 0
        fut = {}
        for i in range(len(S)):
            near = sorted((j for j in ok1 if app_[j] is not None and abs(j - i) <= 40 and j != i), key=lambda j: abs(j - i))[:5]
            if app_[i] is None or not near:
                continue
            G = []
            for j in near:
                T = good[j] @ np.linalg.inv(app_[j]) @ app_[i]
                G.append(T)
            c = np.median([g[:3, 3] for g in G], 0); fwd = np.mean([g[:3, 2] for g in G], 0); fwd /= np.linalg.norm(fwd) + 1e-9
            dist = np.linalg.norm(RC - c, axis=1); ang = np.degrees(np.arccos(np.clip(RF @ fwd, -1, 1)))
            sc = np.where((dist < 8) & (ang < 50), -(dist / 2.0 + ang / 15.0) + 4.0 * sim[i], -np.inf)
            idx = pick(sc, k2, gap=0.9)
            if len(idx) < 4:
                continue
            ms = try_(i, idx)
            for j, _ in ms:
                world(j)
            fut[i] = pool.submit(answers, i, ms)
        for i, f_ in fut.items():
            b = f_.result()
            a = A[i]
            if b["all"] and (not a["all"] or b["all"]["in"] > a["all"]["in"]):
                A[i] = b; again_n += 1
        ok2 = [i for i in range(len(S)) if A[i]["all"] and A[i]["all"]["in"] >= 60 and A[i]["all"]["frames"] >= 3]
        pair = [i for i in ok2 if A[i]["locked"] and A[i]["second"] and min(A[i]["locked"]["in"], A[i]["second"]["in"]) >= 60]
        P_ = lambda a, q: float(np.percentile(a, q)) if len(a) else float("nan")
        say(f"walk {walk}: after the second pass {len(ok2):,} of {len(S):,} with a camera ({again_n:,} bettered); matches held {P_([A[i]['all']['in'] for i in ok2], 50):.0f} in the middle, in {P_([A[i]['all']['frames'] for i in ok2], 50):.0f} frames; off their epipolar lines {P_([A[i]['all']['epi_px'] for i in ok2], 50):.2f} px; the camera with depth in it stands {P_([A[i]['all']['from_depth_m'] for i in ok2], 50) * 39.37:.1f} in from the one without")
        if pair:
            dc = [np.linalg.norm(np.array(A[i]["locked"]["c2w"]).reshape(4, 4)[:3, 3] - np.array(A[i]["second"]["c2w"]).reshape(4, 4)[:3, 3]) * 39.37 for i in pair]
            dr = [np.degrees(np.arccos(np.clip((np.trace(np.array(A[i]["locked"]["c2w"]).reshape(4, 4)[:3, :3].T @ np.array(A[i]["second"]["c2w"]).reshape(4, 4)[:3, :3]) - 1) / 2, -1, 1))) for i in pair]
            say(f"walk {walk}: THE SAME PHOTO FROM THE SNOWY WALK ALONE AND FROM THE OTHER ALONE ({len(pair):,}): {P_(dc, 50):.1f} / {P_(dc, 80):.1f} / {P_(dc, 95):.1f} in apart, {P_(dr, 50):.2f} / {P_(dr, 80):.2f} / {P_(dr, 95):.2f} degrees (50/80/95%)")
        result["walks"][walk] = [dict(name=S[i]["name"], **A[i]) for i in range(len(S))]
        os.makedirs(f"{ROOT}/tune/{run}", exist_ok=True)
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
