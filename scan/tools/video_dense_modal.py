"""
DENSE DEPTH FOR A SOLVED VIDEO, BY A LEARNED MANY-VIEW MODEL (core session, 2026-12-17; docs/SCAN-PLAN.md 195).
The owner, 2026-12-16: licences "don't matter for this"; use "whatever seems like it should work best, or try them
all". A REFERENCE ONLY: nothing made here goes into the app.

    modal run scan/tools/video_dense_modal.py --tag <walk>-<name> --poses out/poses.json --model mapanything --out dense

The frames are already on the volume (video_ref_modal.py match, lawn-scan-video/<tag>/frames). poses.json
(video_ref.py align) gives every solved frame's camera IN THE WALK'S OWN FRAME AND METRES, so a model that is told the
cameras gives depth in that frame with nothing more to fit:

  mapanything   MapAnything (github.com/facebookresearch/map-anything): pictures + their cameras + "the poses are
                metric" in; depth along z out.
  da3           Depth Anything 3 (github.com/ByteDance-Seed/Depth-Anything-3), the nested giant model: pictures +
                cameras in; depth rescaled to the cameras' scale out.

HOW A WALK OF THOUSANDS OF FRAMES IS PUT THROUGH: every `stride`-th solved frame, in order of time, `chunk` at a go,
each go beginning half a go after the last; a frame's depth is taken from the go it sits nearest the middle of. The
cameras are GIVEN, so nothing is stitched. Each depth cell becomes a point (the model's depth, the given camera),
nearer than `far` metres and above the model's own low-confidence cut; WHICH are kept is fuse() below (other frames
must agree, and must not see through it). The first rule, "two frames in the same 4 cm cube", is gone: it was not
true that the goes agree with each other by construction (see HELD, below).

EACH FRAME'S DEPTH IS HELD TO THE SOLVE'S OWN POINTS (2026-12-17, after the owner's look at the first two: "multiple
distinct layers of wall, layered about a foot thick"). A model's depth for a go carries ONE size worked out for that go
(Depth Anything 3: from laying its own guessed cameras on the given ones, which says little when the camera turned on
the spot), so a whole go can sit a few percent near or far, its frames agreeing with each other, and pass the
two-frames rule as a second wall. The matched points of the solve are in every frame at a known depth (their place and
the frame's camera were solved together), so each frame's depth is multiplied by ONE number: the middle of (the
matched point's depth / the model's depth where that point shows), from 25 points or more; a frame with fewer takes
its go's. What is printed: the numbers themselves (1.00 is "the model had the size right") and how far the model's
depth stood from the matched points before and after.

SKY (the owner, the same look: Depth Anything 3 "had a lot of sky points placed in planes in the distance"). Its
nested model writes the sky in at the go's far depth WITH HIGH CONFIDENCE (model/da3.py _handle_sky_regions); those
cells are taken out here: the model's own sky answer where it gives one, and every cell whose depth is, to the last
digit, a depth that a hundred other far cells of the go have (the sky is written in as ONE number, the depth 99% of
the go's other cells are nearer than; a real surface does not repeat a depth exactly).
MapAnything's own mask already leaves them out.
AND THE SKY BESIDE THAT (the owner's second look, 2026-12-17: "da3 is better, but still has a lot of sky points"):
sky_beside() below, by colour and distance from the sure sky of the same picture.

Out: dense.ply (x y z float, red green blue uchar; the walk's frame, metres) and dense.json (counts and seconds).
The log carries counts and seconds only.
"""
import json
import os
import time

import modal

GPU = os.environ.get("MODAL_GPU", "L4")
app = modal.App("lawn-scan-video-dense")
vol = modal.Volume.from_name("lawn-scan-video", create_if_missing=True)
weights = modal.Volume.from_name("lawn-scan-video-weights", create_if_missing=True)
ROOT = "/v"
base = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "libgl1", "libglib2.0-0")
    .pip_install("torch==2.6.0", "torchvision==0.21.0", "numpy<2.3", "pillow", "huggingface_hub")
    .env({"HF_HOME": "/w/hf", "TORCH_HOME": "/w/torch"})
)
img_ma = base.run_commands("git clone --depth 1 https://github.com/facebookresearch/map-anything /opt/ma && pip install -e /opt/ma")
img_da = base.run_commands(
    "git clone --depth 1 https://github.com/ByteDance-Seed/Depth-Anything-3 /opt/da3",
    "cd /opt/da3 && (test -f requirements.txt && pip install -r requirements.txt || true) && pip install -e .",
    # what its own list leaves out (2026-12-17: "No module named 'addict'")
    "pip install addict omegaconf einops safetensors opencv-python-headless imageio trimesh plyfile moviepy evo e3nn || true",
)


def plan(names, stride, chunk):
    """-> the frames used (by time), and the goes: (begin, end, the frames whose depth is taken from this go)."""
    use = names[::max(1, stride)]
    hop = max(1, chunk // 2)
    goes = []
    b = 0
    while True:
        e = min(len(use), b + chunk)
        goes.append([b, e])
        if e >= len(use):
            break
        b += hop
    mids = [(g[0] + g[1] - 1) / 2 for g in goes]
    own = [min(range(len(goes)), key=lambda q: (abs(i - mids[q]) if goes[q][0] <= i < goes[q][1] else 1e9)) for i in range(len(use))]
    return use, [(g[0], g[1], [i for i in range(g[0], g[1]) if own[i] == q]) for q, g in enumerate(goes)]


class Cloud:
    """Points gathered into 4 cm cubes: how many FRAMES put a point in each, and the mean place and colour."""

    def __init__(self, cell=0.04):
        import numpy as np
        self.np, self.cell = np, cell
        self.key = np.zeros(0, np.int64); self.n = np.zeros(0, np.int32); self.sum = np.zeros((0, 6), np.float64)
        self.pending = []

    def add_frame(self, xyz, rgb):
        np = self.np
        if not len(xyz):
            return
        q = np.floor(xyz / self.cell).astype(np.int64) + 100000
        k = (q[:, 0] * 400000 + q[:, 1]) * 400000 + q[:, 2]
        u, inv = np.unique(k, return_inverse=True)
        s = np.zeros((len(u), 6)); c = np.zeros(len(u))
        np.add.at(s, inv, np.concatenate([xyz, rgb.astype(np.float64)], 1)); np.add.at(c, inv, 1)
        self.pending.append((u, s / c[:, None]))
        if len(self.pending) >= 24:
            self.fold()

    def fold(self):
        np = self.np
        if not self.pending:
            return
        k = np.concatenate([self.key] + [p[0] for p in self.pending])
        s = np.concatenate([self.sum] + [p[1] for p in self.pending])
        n = np.concatenate([self.n] + [np.ones(len(p[0]), np.int32) for p in self.pending])
        w = np.concatenate([self.n.astype(np.float64)] + [np.ones(len(p[0])) for p in self.pending])
        u, inv = np.unique(k, return_inverse=True)
        S = np.zeros((len(u), 6)); N = np.zeros(len(u), np.int64)
        np.add.at(S, inv, s * w[:, None]); np.add.at(N, inv, n)
        self.key, self.n, self.sum = u, N.astype(np.int32), S / np.maximum(N, 1)[:, None]
        self.pending = []

    def write(self, path, min_frames=2):
        np = self.np
        self.fold()
        m = self.n >= min_frames
        o = np.zeros(int(m.sum()), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1")])
        for i, nm in enumerate(("x", "y", "z")):
            o[nm] = self.sum[m, i]
        for i, nm in enumerate(("red", "green", "blue")):
            o[nm] = np.clip(self.sum[m, 3 + i], 0, 255)
        with open(path, "wb") as f:
            f.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n" % len(o)).encode())
            f.write(o.tobytes())
        return int(len(self.n)), int(m.sum())


def lift(depth, K, c2w, rgb, conf, cut, far, step=2):
    """A depth picture's cells as points of the walk's frame: (n,3), colours (n,3). K is for THIS picture's size."""
    import numpy as np
    H, W = depth.shape
    v, u = np.mgrid[0:H:step, 0:W:step]
    d = depth[::step, ::step]
    ok = np.isfinite(d) & (d > 0.25) & (d < far)
    if conf is not None:
        ok &= conf[::step, ::step] >= cut
    u, v, d = u[ok].astype(np.float64), v[ok].astype(np.float64), d[ok].astype(np.float64)
    cam = np.stack([(u - K[0, 2]) / K[0, 0] * d, (v - K[1, 2]) / K[1, 1] * d, d], 1)
    return cam @ c2w[:3, :3].T + c2w[:3, 3], rgb[::step, ::step][ok]


def read_sparse(d, unit):
    """COLMAP's binary model in `d` -> {frame name: (x, y, depth in metres)} for the matched points worth holding to
    (seen in 3 frames or more, within 1.5 px). x, y are in the frame's own pixels; depth is along the camera's axis,
    in the walk's metres (`unit` metres to one of the solve's units)."""
    import struct
    import numpy as np
    b = open(os.path.join(d, "points3D.bin"), "rb").read()
    n = struct.unpack_from("<Q", b, 0)[0]
    pid = np.zeros(n, np.int64); xyz = np.zeros((n, 3)); good = np.zeros(n, bool)
    o = 8
    for i in range(n):
        q = struct.unpack_from("<Q3d3BdQ", b, o)
        pid[i] = q[0]; xyz[i] = q[1:4]; good[i] = q[7] <= 1.5 and q[8] >= 3
        o += 51 + 8 * q[8]
    k = np.argsort(pid); pid, xyz, good = pid[k], xyz[k], good[k]
    b = open(os.path.join(d, "images.bin"), "rb").read()
    m = struct.unpack_from("<Q", b, 0)[0]
    o = 8
    out = {}
    two = np.dtype([("x", "<f8"), ("y", "<f8"), ("id", "<i8")])
    for _ in range(m):
        q = struct.unpack_from("<I4d3dI", b, o); o += 64
        e = b.index(b"\0", o); name = b[o:e].decode(); o = e + 1
        name = name if name.startswith("new/") else os.path.basename(name)      # another walk's frames (frames/new/) keep their folder: their numbers are the first walk's too
        c = struct.unpack_from("<Q", b, o)[0]; o += 8
        p = np.frombuffer(b, two, count=c, offset=o); o += 24 * c
        p = p[p["id"] >= 0]
        j = np.searchsorted(pid, p["id"]); j[j >= len(pid)] = 0
        ok = (pid[j] == p["id"]) & good[j]
        w, x, y, z = q[1:5]
        r2 = np.array([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)])      # the camera's axis, in the solve's frame
        dz = (xyz[j[ok]] @ r2 + q[7]) * unit
        out[name] = (p["x"][ok], p["y"][ok], dz)
    return out


def held(depth, Kp, K, obs, valid, least=25):
    """The matched points of one frame against the model's depth for it -> (the model's depth there, the points'
    depth), for the points that show in the model's picture on a cell it gave a depth."""
    import numpy as np
    if obs is None or not len(obs[0]):
        return np.zeros(0), np.zeros(0)
    H, W = depth.shape
    u = np.rint((obs[0] - K[0, 2]) / K[0, 0] * Kp[0, 0] + Kp[0, 2]).astype(np.int64)
    v = np.rint((obs[1] - K[1, 2]) / K[1, 1] * Kp[1, 1] + Kp[1, 2]).astype(np.int64)
    ok = (u >= 0) & (u < W) & (v >= 0) & (v < H) & (obs[2] > 0.25)
    u, v, z = u[ok], v[ok], obs[2][ok]
    d = depth[v, u]
    ok = valid[v, u] & np.isfinite(d) & (d > 0.25)
    return d[ok].astype(np.float64), z[ok]


def same_depth(dep, least=100):
    """Cells whose depth is exactly a depth that `least` or more cells of the go share, among the far half: a value
    written in, not worked out."""
    import numpy as np
    v, c = np.unique(dep[np.isfinite(dep)], return_counts=True)
    if not len(v):
        return np.zeros(dep.shape, bool)
    mid = float(np.median(dep[np.isfinite(dep)]))
    rep = v[(c >= least) & (v > mid)]
    return np.isin(dep, rep) if len(rep) else np.zeros(dep.shape, bool)


def sky_beside(dep, rgb, sure, win=40, tol=30, share=0.6, least=0.02):
    """MORE SKY, BESIDE THE SKY THAT IS SURE (2026-12-17, the owner's second look: Depth Anything 3 "still has a lot
    of sky points"). The model writes the sky in only where it is sure of it; the sky at the edge of that, and seen
    between bare twigs, is left with a depth of its own, far off, and makes a plane. A cell is taken as sky when ALL
    of: (1) 2% or more of the cells within `win` cells of it are sure sky; (2) its colour is within `tol` (of 255, each
    of red, green, blue) of the mean colour of that sure sky near it; (3) its depth is `share` or more of the depth
    the sure sky was written in at (it stands far off). So a white gutter against a white sky stays (it is near), and
    a dark twig against the sky stays (its colour). One picture: dep (H,W), rgb (H,W,3), sure (H,W) bool. -> (H,W) bool."""
    import numpy as np
    if sure.sum() < 50:
        return np.zeros(dep.shape, bool)
    far = float(np.median(dep[sure]))

    def box(a):
        c = np.pad(np.cumsum(np.cumsum(a, 0), 1), ((1, 0), (1, 0)))
        H, W = a.shape
        y0 = np.clip(np.arange(H) - win, 0, H); y1 = np.clip(np.arange(H) + win + 1, 0, H)
        x0 = np.clip(np.arange(W) - win, 0, W); x1 = np.clip(np.arange(W) + win + 1, 0, W)
        return c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    out = np.zeros(dep.shape, bool)
    know = sure.copy()
    for _ in range(2):
        m = know.astype(np.float64)
        n = box(m)
        area = box(np.ones(dep.shape))
        near = n >= least * area
        diff = np.zeros(dep.shape)
        for k in range(3):
            mean = box(rgb[..., k].astype(np.float64) * m) / np.maximum(n, 1)
            diff = np.maximum(diff, np.abs(rgb[..., k].astype(np.float64) - mean))
        add = ~know & near & (diff <= tol) & (dep >= share * far)
        if not add.any():
            break
        out |= add; know |= add
    return out


class Holding:
    """One go's frames held to the matched points, and the tally for the whole walk."""

    def __init__(self, tag, unit, K):
        self.K = K
        self.sizes, self.before, self.after, self.none = [], [], [], 0
        best = f"{ROOT}/{tag}/sparse/0"
        try:
            best = open(f"{ROOT}/{tag}/best.txt").read().strip() or best
        except Exception:
            pass
        try:
            t = time.time()
            self.obs = read_sparse(best, unit)
            print(f"    the solve's matched points, frame by frame: {len(self.obs):,} frames, {sum(len(v[0]) for v in self.obs.values()):,} sightings worth holding to ({time.time() - t:.0f} s)", flush=True)
        except Exception as ex:
            self.obs = None
            print(f"    (the solve's matched points could not be read, so no frame is held to them: {type(ex).__name__}: {str(ex)[:200]})", flush=True)

    def go(self, items):
        """items: [(name, depth, Kp, valid)] of one go -> each frame's number (1.0 where nothing could be said)."""
        import numpy as np
        if self.obs is None:
            return [1.0] * len(items)
        pairs = [held(d, Kp, self.K, self.obs.get(nm), ok) for nm, d, Kp, ok in items]
        every = np.concatenate([z / d for d, z in pairs]) if pairs else np.zeros(0)
        whole = float(np.median(every)) if len(every) >= 25 else 1.0
        out = []
        for d, z in pairs:
            if len(d) >= 25:
                s = float(np.median(z / d))
            else:
                s = whole; self.none += 1
            out.append(s); self.sizes.append(s)
            if len(d):
                k = slice(None, None, max(1, len(d) // 200))
                self.before.append(np.abs(d[k] - z[k])); self.after.append(np.abs(s * d[k] - z[k]))
        return out

    def say(self):
        import numpy as np
        if self.obs is None or not self.sizes:
            return {}
        s = np.array(self.sizes); b = np.concatenate(self.before) if self.before else np.zeros(1); a = np.concatenate(self.after) if self.after else np.zeros(1)
        q = lambda x, p: float(np.percentile(x, p))
        r = {"size_p5_p50_p95": [round(q(s, 5), 3), round(q(s, 50), 3), round(q(s, 95), 3)], "frames_on_their_gos_number": self.none,
             "from_matched_before_in": [round(q(b, 50) * 39.37, 1), round(q(b, 80) * 39.37, 1), round(q(b, 95) * 39.37, 1)],
             "from_matched_after_in": [round(q(a, 50) * 39.37, 1), round(q(a, 80) * 39.37, 1), round(q(a, 95) * 39.37, 1)]}
        print(f"    EACH FRAME'S DEPTH HELD TO THE SOLVE'S MATCHED POINTS: the number a frame's depth was multiplied by: {r['size_p5_p50_p95'][1]:.3f} in the middle, {r['size_p5_p50_p95'][0]:.3f} to {r['size_p5_p50_p95'][2]:.3f} for nine frames in ten ({self.none:,} of {len(s):,} frames had too few points and took their go's). "
              f"The model's depth from the matched points' (in; middle, 80%, 95%): before {r['from_matched_before_in']}, after {r['from_matched_after_in']}.", flush=True)
        return r


def well_inside(mask, r=3):
    """The cells of a mask with every cell within `r` of them in it too (the mask with its edge taken off)."""
    import numpy as np
    c = np.pad(np.cumsum(np.cumsum(mask.astype(np.int32), 0), 1), ((1, 0), (1, 0)))
    H, W = mask.shape
    y0 = np.clip(np.arange(H) - r, 0, H); y1 = np.clip(np.arange(H) + r + 1, 0, H)
    x0 = np.clip(np.arange(W) - r, 0, W); x1 = np.clip(np.arange(W) + r + 1, 0, W)
    n = c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    return mask & (n == (y1 - y0)[:, None] * (x1 - x0)[None, :])

def fuse(F, far, cloud, step=2, near=3.0, turn=50.0, most=8, need=2, tol=(0.03, 0.015), farther=((8.0, 1), (14.0, 1)), masks=None):
    """WHICH CELLS ARE KEPT (2026-12-17; before it, "two frames in the same 4 cm cube", which a go's frames passed
    together when the whole go sat too near or too far: the walls in layers). As a many-view stereo fuses its depth
    pictures: a cell's point is carried into up to `most` OTHER frames that stand within `near` metres looking within
    `turn` degrees of the same way and are 3 frames or more away in time (so, mostly, from another go; a pass made
    minutes later counts too). In each, that frame's own depth at the place the point lands either AGREES (within
    1.2 in or 1.5% of the distance, whichever is more), or is FARTHER (that frame sees through the point: it stands in
    what that frame says is empty air), or is nearer (something is in the way: no say). KEPT: agreed with by `need`
    frames or more, and by more frames than see through it.
    SKY SEES THROUGH TOO (2026-12-17, the owner's second look: Depth Anything 3 "still has a lot of sky points"; and
    the owner's standing idea, CLAUDE.md: "whether or not tree or sky is visible from a position"). A frame that shows
    SURE SKY where the point lands says nothing stands along that line: it counts as seeing through, twice over (a
    depth can be a little wrong; sky is not a little wrong). Only sky well inside the sky counts (3 cells from its
    edge), so a roof's own edge is not voted off by a camera a cell out. The sky's false points stand far behind the
    thing they hang off, so from another place they slide out over the open sky.
    A FLAT SHEET HUNG IN A CANOPY (2026-12-19, the owner's look at the first whole capture: "one obvious plane of
    'sky' points... the plane does overlap with a real tree canopy... the tree obviously doesn't contain that shape";
    an overcast day, so no sure sky to see through it). Two things let it through: the frames that agreed were of
    the SAME GO (one answer of the model, agreeing with itself by construction), and far off two frames are a thin
    witness. So: one of the agreeing frames at least must be of ANOTHER GO (where goes are told), and a point beyond
    8 m needs 3 agreeing frames, beyond 14 m 4 (`farther`).
    F: [(depth (H,W) float32, 0 where the model gave no sure answer; K for that picture; camera-to-world; colours;
    where the model says which cells are sure sky, that (H,W) bool, else None; and which go it came of)].
    -> counts."""
    import numpy as np
    n = len(F)
    C = np.array([f[2][:3, 3] for f in F]); A = np.array([f[2][:3, 2] for f in F])
    cosT = np.cos(np.radians(turn))
    tally = {"cells": 0, "kept": 0, "too_few_agree": 0, "seen_through": 0, "no_other_frame": 0, "by_sky": 0, "own_go_only": 0, "far_and_too_few": 0}
    skies = [well_inside(f[4]) if len(f) > 4 and f[4] is not None else None for f in F]
    go = np.array([f[5] if len(f) > 5 and f[5] is not None else -1 - k for k, f in enumerate(F)])
    said = time.time()
    for i in range(n):
        d, K, c2w, rgb = F[i][:4]
        dd = d[::step, ::step]
        v, u = np.nonzero((dd > 0.25) & (dd < far))
        if masks is not None:               # which cells of this frame were kept (for tsdf_fuse's `kepts`)
            masks.append(np.zeros(d.shape, bool))
        if not len(u):
            continue
        z = dd[v, u].astype(np.float64)
        u = u * step; v = v * step
        X = np.stack([(u - K[0, 2]) / K[0, 0] * z, (v - K[1, 2]) / K[1, 1] * z, z], 1) @ c2w[:3, :3].T + c2w[:3, 3]
        cand = np.flatnonzero((np.linalg.norm(C - C[i], axis=1) < near) & (A @ A[i] > cosT) & (np.abs(np.arange(n) - i) >= 3))
        tally["cells"] += len(z)
        if len(cand) < need:
            tally["no_other_frame"] += len(z)
            continue
        cand = cand[np.argsort(np.abs(cand - i), kind="stable")]
        if len(cand) > most:
            cand = cand[np.unique(np.linspace(0, len(cand) - 1, most).round().astype(int))]
        sup = np.zeros(len(z), np.int16); vio = np.zeros(len(z), np.int16); sky = np.zeros(len(z), np.int16); oth = np.zeros(len(z), np.int16)
        want = np.full(len(z), need, np.int16)
        for dist, more in farther:
            want += (z > dist) * more
        for j in cand:
            d2, K2, c2 = F[j][:3]
            Y = (X - c2[:3, 3]) @ c2[:3, :3]
            zz = Y[:, 2]
            ok = zz > 0.25
            uu = np.full(len(z), -1, np.int64); vv = np.full(len(z), -1, np.int64)
            uu[ok] = np.rint(Y[ok, 0] / zz[ok] * K2[0, 0] + K2[0, 2]); vv[ok] = np.rint(Y[ok, 1] / zz[ok] * K2[1, 1] + K2[1, 2])
            ok &= (uu >= 0) & (uu < d2.shape[1]) & (vv >= 0) & (vv < d2.shape[0])
            o = np.zeros(len(z)); o[ok] = d2[vv[ok], uu[ok]]
            has = o > 0.25
            t = np.maximum(tol[0], tol[1] * zz)
            agree = has & (np.abs(o - zz) <= t)
            sup += agree
            if go[j] != go[i]:
                oth += agree
            vio += has & (o > zz + 2 * t)
            if skies[j] is not None:
                hit = np.zeros(len(z), bool); hit[ok] = skies[j][vv[ok], uu[ok]]
                sky += hit
        few = (sup < want) | (oth < 1)
        tally["far_and_too_few"] += int(((sup >= need) & (sup < want)).sum())
        tally["own_go_only"] += int(((sup >= want) & (oth < 1)).sum())
        through = ~few & (sup <= vio + 2 * sky)
        tally["by_sky"] += int((through & (sup > vio)).sum())
        keep = ~few & ~through
        tally["too_few_agree"] += int(few.sum()); tally["seen_through"] += int(through.sum()); tally["kept"] += int(keep.sum())
        cloud.add_frame(X[keep], rgb[v[keep], u[keep]])
        if masks is not None:
            for a_ in range(step):          # the cell stands for its step x step pixels
                for b_ in range(step):
                    masks[-1][np.minimum(v[keep] + a_, d.shape[0] - 1), np.minimum(u[keep] + b_, d.shape[1] - 1)] = True
        if time.time() - said > 60:
            said = time.time()
            print(f"    fusing: {i + 1:,} of {n:,} frames", flush=True)
    c = max(1, tally["cells"])
    print(f"    WHICH CELLS WERE KEPT (agreed with by {need} other frames or more, and by more than see through it): {tally['kept']:,} of {tally['cells']:,} cells with a depth within {far:.0f} m ({100 * tally['kept'] / c:.0f}%); "
          f"too few other frames agreed {100 * tally['too_few_agree'] / c:.0f}%; more frames saw through it than agreed {100 * tally['seen_through'] / c:.0f}% (of those, only because a frame showed open sky there: {tally['by_sky']:,} cells, {100 * tally['by_sky'] / c:.1f}%); no other frame stood near {100 * tally['no_other_frame'] / c:.0f}%. Among the too few: agreed with only by frames of its own go {100 * tally['own_go_only'] / c:.1f}%; far off (3 wanted beyond 8 m, 4 beyond 14) and short of that {100 * tally['far_and_too_few'] / c:.1f}%.", flush=True)
    return tally


def held_locally(depth, Kp, K, obs, cells=(7, 12), most=0.10, edge=0.05, lean=0.75):
    """A FRAME'S DEPTH HELD TO THE VIDEO'S MATCHED POINTS PLACE BY PLACE (2026-12-20). Holding (below) gives a frame ONE
    number; a depth model is also a little long in one part of a picture and short in another, and that is what two
    frames then disagree by. Here the picture is cut into `cells`; in each, the MIDDLE of log(matched point's depth /
    the model's depth there) over the matched points that fall in it; the cells are smoothed with their neighbours and
    lean to no change where they hold few points (`lean`); the field is spread back over the picture and the depth
    multiplied by it. Where the video matched nothing (snow, a blank wall) the depth is left as it was.
    A MATCHED POINT ON SOMETHING IN FRONT SAYS NOTHING OF WHAT IS BEHIND IT (the owner's look, 2026-12-20: a piece of
    wall hung off the wall, by a tree that stands before it). The first make of this took every matched point within
    30% and cut each off at 12%: a trunk a yard before a wall, landing on cells the model gave the wall's depth,
    pulled that wall a foot and more toward the camera. So: a point speaks only where the model's depth is of ONE
    surface (the cells round it within `edge` of each other) and already within `most` of the point's; and a cell
    takes the middle of its points, not their mean, so a few on another thing do not move it.
    Nothing of the app's is asked. -> (the depth corrected, how many matched points spoke)."""
    import numpy as np
    if obs is None or not len(obs[0]):
        return depth, 0
    H, W = depth.shape
    u = np.rint((obs[0] - K[0, 2]) / K[0, 0] * Kp[0, 0] + Kp[0, 2]).astype(np.int64)
    v = np.rint((obs[1] - K[1, 2]) / K[1, 1] * Kp[1, 1] + Kp[1, 2]).astype(np.int64)
    ok = (u >= 1) & (u < W - 1) & (v >= 1) & (v < H - 1) & (obs[2] > 0.25)
    u, v, z = u[ok], v[ok], obs[2][ok]
    if len(u) < 8:
        return depth, 0
    nb = np.stack([depth[v + a, u + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    d = nb[4]
    ok = (nb.min(0) > 0.25) & (nb.max(0) - nb.min(0) < edge * d)
    if ok.sum() < 8:
        return depth, 0
    lr = np.log(z[ok] / d[ok])
    m = np.abs(lr) < most
    if m.sum() < 8:
        return depth, 0
    lr = lr[m]
    gh, gw = cells
    G = gh * gw
    ci = np.minimum(v[ok][m] * gh // H, gh - 1) * gw + np.minimum(u[ok][m] * gw // W, gw - 1)
    o = np.lexsort((lr, ci)); cs, ls = ci[o], lr[o]
    a0 = np.searchsorted(cs, np.arange(G)); a1 = np.searchsorted(cs, np.arange(G), side="right")
    Nc = (a1 - a0).astype(np.float64)
    med = np.where(Nc > 0, ls[np.minimum(a0 + (a1 - a0) // 2, len(ls) - 1)], 0.0)
    S = (med * Nc).reshape(gh, gw); Nc = Nc.reshape(gh, gw)

    def blur(A):
        B = np.pad(A, 1)
        return (4 * B[1:-1, 1:-1] + 2 * (B[:-2, 1:-1] + B[2:, 1:-1] + B[1:-1, :-2] + B[1:-1, 2:]) + B[:-2, :-2] + B[:-2, 2:] + B[2:, :-2] + B[2:, 2:]) / 16.0
    Fg = blur(S) / (blur(Nc) + lean)
    # spread back over the picture: between the cells' middles, straight lines
    yy = np.clip((np.arange(H) + 0.5) * gh / H - 0.5, 0, gh - 1); xx = np.clip((np.arange(W) + 0.5) * gw / W - 0.5, 0, gw - 1)
    y0 = np.minimum(yy.astype(int), gh - 2) if gh > 1 else np.zeros(H, int); x0 = np.minimum(xx.astype(int), gw - 2) if gw > 1 else np.zeros(W, int)
    fy = (yy - y0)[:, None]; fx = (xx - x0)[None, :]
    y1 = np.minimum(y0 + 1, gh - 1); x1 = np.minimum(x0 + 1, gw - 1)
    Ff = (Fg[y0][:, x0] * (1 - fy) + Fg[y1][:, x0] * fy) * (1 - fx) + (Fg[y0][:, x1] * (1 - fy) + Fg[y1][:, x1] * fy) * fx
    return (depth * np.exp(Ff)).astype(np.float32), int(m.sum())


def tsdf_fuse(depth, Ks, c2ws, imgs, skies=None, kepts=None, far=20.0, voxel=0.04, front=0.08, back=0.08, grow=(0.02, 0.02), wmin=1.0, free=0.3, least=3, device=None, say=print, outright=False, times=None, apart=30.0, marks=None, flags=None):
    """THE DEPTH PICTURES FUSED AS ONE FIELD (2026-12-20, the owner's "Yea try it": a wall drawn 8-10 in thick where two
    frames of one pass, 2.5 s apart, already put 28% of their shared cells over 6 in apart. fuse() keeps the cells
    enough frames agree on and means them in boxes: two families of frames, each agreeing within itself, stay two
    layers). The usual cure, a truncated signed-distance field:
      - space is cut into `voxel` m boxes, kept only in blocks of 8 x 8 x 8 near where `least` frames or more put
        something;
      - (THE DISTANCE IS FROM THE SURFACE, NOT ALONG THE LINE OF SIGHT, 2026-12-20: the owner's "weird contour lines" on
        ground "viewed somewhat distantly from only 1 direction". Ground 33 ft off is seen at a slant of one in
        seven: a box an inch over it is 8 in short of it along the line of sight, and one an inch under is 8 in
        past it. Counted along the sight, the boxes over the ground said open air and those under it nothing, and
        no pair of neighbours crossed zero but where the grid chanced to lie on the ground: arcs. So the distance
        along the sight is multiplied by how squarely the frame looks at the surface there, read off the depth's
        own slope, never under `SLANT` (a fifth at first: the cut-off then reached five times as far along the
        sight behind a slanted surface, and the whole walk's faces over 6 in thick went from 9% to 20% as its
        ground came back; 0.35 still holds ground 66 ft off).)
      - every frame says of every box it sees how far IN FRONT of that frame's surface the box lies (+) or how far
        behind (-), cut off at `front` m before and `back` m behind, or `grow` of the frame's distance to it where
        that is more (a depth is off by a share of the distance). Behind a surface a frame knows nothing, and a
        small `back` keeps the two faces of a thin thing apart: a fence seen from both sides comes out about
        2 x `back` thick, which is why `back` is not made as wide as the widest disagreement;
      - a box well in front of a frame's surface is open air to that frame (+1, at `free` of the weight: the depth
        is often a few inches long, and full weight would eat true walls); SURE SKY says open air all the way;
      - each box keeps the weighted mean of what the frames said (a frame's weight 1 / its distance, nearer frames
        knowing better), and THE SURFACE IS WHERE THE MEAN CROSSES ZERO between two neighbouring boxes that each hold
        `wmin` of weight: one sheet where two layers were, a phantom layer other frames see through gone.
    AS FAR BEFORE AS BEHIND (2026-12-20; it was 4.7 in before and 3.1 behind): against the video's own matched points
    the first whole-walk field stood 0.8 in DEEP in the middle and more than 2 in deep at 18% of them (fuse(): 0.2 in
    and 4%). A frame whose depth is a little long still spoke at the true surface and one a little short did not,
    past 3.1 in; so the mean leaned deep. With one cut-off both ways the short and the long speak alike.
    `kepts` (a mask a frame, from fuse()): only those cells may put a surface; every cell still says open air.
    HOW GOOD A LOOK EACH POINT GOT (`times`: the second each frame was taken at, in order; 2026-12-21, the owner, of
    what lets a new walk write over a locked one: "a mix of viewing angles on one pass (as in, walk past, then look
    backwards again at it...), 2 passes, and a certain frame count. So basically several weak signals, one or 2
    really strong signals, or some blend of the two"). Each box then also keeps, of the frames that called it
    surface: how many; how many PASSES (a frame more than `apart` s after the last one that did begins a new pass);
    and the mean of the directions it was seen from, whose shortness is the SPREAD of the angles (two looks 60 deg
    apart: 60). tsdf_fuse.last then also holds "frames", "passes", "spread" (deg) a point. `marks` (a mask a frame,
    or None): the share of those frames that drew the point from a MARKED cell is kept too ("marked", 0 to 1).
    depth (N,H,W) m, 0 = no answer; Ks (N,3,3); c2ws (N,4,4); imgs (N,H,W,3) u8; skies (N,H,W) bool or None.
    -> (points (M,3) f32, colours (M,3) u8, counts)."""
    import numpy as np
    import torch
    dev = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    N, H, W = depth.shape
    B, OFF = 8, 1 << 20
    bs = B * voxel
    rad = bs * 3 ** 0.5 / 2
    SLANT = 0.35
    tens = lambda a, t=torch.float32: torch.as_tensor(np.asarray(a), dtype=t, device=dev)
    vv, uu = torch.meshgrid(torch.arange(H, device=dev, dtype=torch.float32), torch.arange(W, device=dev, dtype=torch.float32), indexing="ij")
    pack = lambda b: ((b[:, 0] + OFF) << 42) | ((b[:, 1] + OFF) << 21) | (b[:, 2] + OFF)

    def frame(i):
        d = tens(depth[i])
        d = torch.where((d > 0.25) & (d < far), d, torch.zeros_like(d))
        K, M = tens(Ks[i]), tens(c2ws[i])
        sk = tens(skies[i], torch.bool) if skies is not None and skies[i] is not None else None
        band = d if kepts is None else torch.where(tens(kepts[i], torch.bool), d, torch.zeros_like(d))
        # HOW SQUARELY THE FRAME LOOKS AT EACH CELL'S SURFACE (1 straight on, near 0 edge-on), from the depth's own
        # slope: the distance along the line of sight times this is the distance from the surface itself
        X = torch.stack([(uu - K[0, 2]) / K[0, 0] * d, (vv - K[1, 2]) / K[1, 1] * d, d], -1)
        cosm = torch.ones_like(d)
        du = X[1:-1, 2:] - X[1:-1, :-2]; dv = X[2:, 1:-1] - X[:-2, 1:-1]
        nrm = torch.linalg.cross(du, dv)
        mid = X[1:-1, 1:-1]
        cc = (nrm * mid).sum(-1).abs() / (nrm.norm(dim=-1) * mid.norm(dim=-1)).clamp(min=1e-9)
        whole = (d[1:-1, 2:] > 0) & (d[1:-1, :-2] > 0) & (d[2:, 1:-1] > 0) & (d[:-2, 1:-1] > 0) & (d[1:-1, 1:-1] > 0)
        cosm[1:-1, 1:-1] = torch.where(whole, cc.clamp(SLANT, 1.0), torch.ones_like(cc))
        return d, band, sk, K, M[:3, :3], M[:3, 3], cosm

    # 1. the blocks: where `least` frames or more put something (the band round each frame's surface)
    t0 = time.time()
    keys = torch.zeros(0, dtype=torch.int64, device=dev); cnt = torch.zeros(0, dtype=torch.int32, device=dev)
    pend = []

    def fold():
        nonlocal keys, cnt, pend
        if not pend:
            return
        k = torch.cat([keys] + pend); c = torch.cat([cnt, torch.ones(sum(len(p) for p in pend), dtype=torch.int32, device=dev)])
        keys, inv = torch.unique(k, return_inverse=True)
        cnt = torch.zeros(len(keys), dtype=torch.int32, device=dev).index_add_(0, inv, c)
        pend = []
    for i in range(N):
        d, band, sk, K, R, c, cosm = frame(i)
        m = band[::2, ::2] > 0
        if not m.any():
            continue
        z = band[::2, ::2][m]; x = (uu[::2, ::2][m] - K[0, 2]) / K[0, 0]; y = (vv[::2, ::2][m] - K[1, 2]) / K[1, 1]
        ks = []
        cs_ = cosm[::2, ::2][m]
        for k_ in (-2, -1, 0, 1, 2):                 # along the sight, as far as the cut-off reaches at this slant
            zz = z + (k_ / 2.0) * torch.clamp((grow[0] if k_ < 0 else grow[1]) * z, min=front if k_ < 0 else back) / cs_
            P = torch.stack([x * zz, y * zz, zz], 1) @ R.T + c
            ks.append(pack(torch.floor(P / bs).to(torch.int64)))
        pend.append(torch.unique(torch.cat(ks)))
        if len(pend) >= 64:
            fold()
    fold()
    keys = keys[cnt >= least]
    Nb = len(keys)
    out = {"blocks": int(Nb), "boxes": int(Nb) * B ** 3, "voxel_in": round(voxel * 39.37, 2)}
    say(f"    the field: {Nb:,} blocks of {B}x{B}x{B} boxes of {voxel * 39.37:.1f} in ({Nb * B ** 3 / 1e6:.0f} million boxes) where {least} frames or more put something; {time.time() - t0:.0f} s")
    if Nb == 0:
        return np.zeros((0, 3), np.float32), np.zeros((0, 3), np.uint8), out
    bo = torch.stack([(keys >> 42) - OFF, ((keys >> 21) & ((1 << 21) - 1)) - OFF, (keys & ((1 << 21) - 1)) - OFF], 1)        # (Nb,3) block index
    cen = (bo.to(torch.float32) + 0.5) * bs
    g = torch.arange(B, device=dev)
    offs = torch.stack(torch.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)                                      # (512,3), index (x*8+y)*8+z
    T = torch.zeros((Nb, B ** 3), dtype=torch.float16, device=dev); Wt = torch.zeros((Nb, B ** 3), dtype=torch.float16, device=dev)
    Cw = torch.zeros((Nb, B ** 3), dtype=torch.float16, device=dev); RGB = torch.zeros((Nb, B ** 3, 3), dtype=torch.uint8, device=dev)
    chunk = 12000 if dev.type == "cuda" else 3000
    WMAX = 400.0
    looks = times is not None
    if looks:
        Nf = torch.zeros((Nb, B ** 3), dtype=torch.int16, device=dev); Np = torch.zeros((Nb, B ** 3), dtype=torch.uint8, device=dev)
        Lt = torch.zeros((Nb, B ** 3), dtype=torch.int16, device=dev); Dm = torch.zeros((Nb, B ** 3, 3), dtype=torch.float16, device=dev)
        tsec = [int(round(float(x))) for x in np.asarray(times, np.float64) - float(np.min(times))]
        Nm = torch.zeros((Nb, B ** 3), dtype=torch.int16, device=dev) if marks is not None else None
        Ng = torch.zeros((Nb, B ** 3), dtype=torch.int16, device=dev) if flags is not None else None      # (`flags`: a yes or no a FRAME; the share of the frames that drew a point that are flagged is kept, "flagged")

    # 2. every frame says its piece
    said = time.time(); upd_band = upd_free = 0
    for i in range(N):
        d, band, sk, K, R, c, cosm = frame(i)
        if not (d > 0).any() and sk is None:
            continue
        cosf = cosm.reshape(-1)
        fre = d.clone()
        if sk is not None:
            fre[sk] = 1e6                                   # sure sky: open air all the way
        Yc = (cen - c) @ R
        zc = Yc[:, 2]
        ok = (zc > 0.25 - rad) & (zc < far + rad)
        zs = zc.clamp(min=0.05)
        uc = Yc[:, 0] / zs * K[0, 0] + K[0, 2]; vc = Yc[:, 1] / zs * K[1, 1] + K[1, 2]
        mar = rad / zs * K[0, 0]
        ok &= (uc > -mar) & (uc < W - 1 + mar) & (vc > -mar) & (vc < H - 1 + mar)
        dc = fre[vc.clamp(0, H - 1).round().long(), uc.clamp(0, W - 1).round().long()]
        ok &= ~((dc > 0) & (zc - rad > dc + torch.clamp(grow[1] * dc.clamp(max=far), min=back) / SLANT))          # wholly behind what the frame sees at its middle, at any slant: hidden
        idx_all = torch.nonzero(ok).squeeze(1)
        rgbf = tens(imgs[i]).reshape(-1, 3)
        bandf, fref = band.reshape(-1), fre.reshape(-1)
        mkf = tens(marks[i], torch.bool).reshape(-1) if looks and marks is not None and marks[i] is not None else None
        for a in range(0, len(idx_all), chunk):
            idx = idx_all[a:a + chunk]
            P = ((bo[idx].unsqueeze(1) * B + offs.unsqueeze(0)).to(torch.float32) + 0.5) * voxel                         # (M,512,3)
            Y = (P - c) @ R
            z = Y[..., 2]
            zz = z.clamp(min=0.05)
            uf = Y[..., 0] / zz * K[0, 0] + K[0, 2]; vf = Y[..., 1] / zz * K[1, 1] + K[1, 2]
            pu = uf.round().long(); pv = vf.round().long()
            ins = (z > 0.25) & (pu >= 0) & (pu < W) & (pv >= 0) & (pv < H)
            pix = (pv.clamp(0, H - 1) * W + pu.clamp(0, W - 1))
            db, df = bandf[pix], fref[pix]
            # BETWEEN THE CELLS, NOT THE NEAREST CELL (2026-12-20, the owner's "weird contour lines" on ground seen from
            # far off one way). Far ground is seen edge-on: one row of a picture covers 8 in of it at 33 ft and 30 in
            # at 66. Every box in that strip was given the one depth of the row's middle, so the near end of each strip
            # read as open air and the far end as behind: the ground cut into arcs, one a row. The depth is now read
            # between the four cells round where the box lands, where all four hold a depth of one surface (within 8%).
            u0 = uf.floor().clamp(0, W - 2).long(); v0 = vf.floor().clamp(0, H - 2).long()
            fa = (uf - u0).clamp(0, 1); fb = (vf - v0).clamp(0, 1)
            i00 = v0 * W + u0
            d00, d01, d10, d11 = bandf[i00], bandf[i00 + 1], bandf[i00 + W], bandf[i00 + W + 1]
            mn4 = torch.minimum(torch.minimum(d00, d01), torch.minimum(d10, d11)); mx4 = torch.maximum(torch.maximum(d00, d01), torch.maximum(d10, d11))
            smooth = ins & (mn4 > 0) & (mx4 - mn4 < 0.08 * mn4)
            db = torch.where(smooth, (d00 * (1 - fa) + d01 * fa) * (1 - fb) + (d10 * (1 - fa) + d11 * fa) * fb, db)
            df = torch.where(smooth, db, df)
            del d00, d01, d10, d11, mn4, mx4, i00
            cs = cosf[pix]
            sdf = (db - z) * cs
            frv, bkv = torch.clamp(grow[0] * db, min=front), torch.clamp(grow[1] * db, min=back)
            isb = ins & (db > 0) & (sdf >= -bkv) & (sdf <= frv)
            isf = ins & ~isb & (df > 0) & ((df - z) * torch.where(df < 1e5, cs, torch.ones_like(cs)) > torch.clamp(grow[0] * df.clamp(max=far), min=front))
            if not (isb.any() or isf.any()):
                continue
            w = 1.0 / z.clamp(min=1.5)
            # OPEN AIR SAID OUTRIGHT WHERE THE FRAME SEES WELL PAST (2026-12-21, the owner: a piece of wall hung feet
            # from where it belongs, there with the local holding and without it, and a sheet over a deck). A piece
            # drawn in the wrong place by one stretch of frames stands where other passes look straight through,
            # feet past it; at `free` (0.3) of the weight it took five such frames to outvote three that drew it.
            # So a frame that sees more than five cut-offs past a box says open air at full weight; one that sees
            # only a little past (its depth may just be a little long) still at `free`.
            past = (df - z) * torch.where(df < 1e5, cs, torch.ones_like(cs)) > 5 * torch.clamp(grow[0] * df.clamp(max=far), min=front)
            # NOT KEPT (the owner, 2026-12-21, of the view made with it, tsdf8: it "does indeed mostly remove the phantom
            # wall, but it takes too much from the trees"; tsdf7, without it, is the version). `outright` off.
            wn = torch.where(isb, w, torch.where(isf, torch.where(past & outright, w, w * free), torch.zeros_like(w)))
            tn = torch.where(isb, (sdf / frv).clamp(-1, 1), torch.ones_like(w))
            to, wo = T[idx].float(), Wt[idx].float()
            ws = wo + wn
            T[idx] = torch.where(wn > 0, (to * wo + tn * wn) / ws.clamp(min=1e-6), to).to(torch.float16)
            Wt[idx] = ws.clamp(max=WMAX).to(torch.float16)
            if isb.any():
                co = Cw[idx].float(); cn = torch.where(isb, w, torch.zeros_like(w)); cs = co + cn
                col = rgbf[pix]
                RGB[idx] = torch.where((cn > 0).unsqueeze(-1), (RGB[idx].float() * co.unsqueeze(-1) + col * cn.unsqueeze(-1)) / cs.clamp(min=1e-6).unsqueeze(-1), RGB[idx].float()).round().clamp(0, 255).to(torch.uint8)
                Cw[idx] = cs.clamp(max=WMAX).to(torch.float16)
                if looks:
                    no = Nf[idx]
                    lt = Lt[idx]
                    fresh = isb & ((no == 0) | ((tsec[i] - lt.to(torch.int32)) > apart))
                    Np[idx] = (Np[idx].to(torch.int16) + fresh.to(torch.int16)).clamp(max=255).to(torch.uint8)
                    Lt[idx] = torch.where(isb, torch.full_like(lt, min(tsec[i], 32000)), lt)
                    dv_ = c.view(1, 1, 3) - P
                    dv_ = dv_ / dv_.norm(dim=-1, keepdim=True).clamp(min=1e-6)
                    nf_ = no.float().unsqueeze(-1)
                    Dm[idx] = torch.where(isb.unsqueeze(-1), (Dm[idx].float() * nf_ + dv_) / (nf_ + 1), Dm[idx].float()).to(torch.float16)
                    Nf[idx] = (no.to(torch.int32) + isb.to(torch.int32)).clamp(max=32000).to(torch.int16)
                    if mkf is not None:
                        Nm[idx] = (Nm[idx].to(torch.int32) + (isb & mkf[pix]).to(torch.int32)).clamp(max=32000).to(torch.int16)
                    if Ng is not None and bool(flags[i]):
                        Ng[idx] = (Ng[idx].to(torch.int32) + isb.to(torch.int32)).clamp(max=32000).to(torch.int16)
                    del dv_, nf_, no, lt, fresh
            upd_band += int(isb.sum()); upd_free += int(isf.sum())
        if time.time() - said > 60:
            said = time.time()
            say(f"    the field: {i + 1:,} of {N:,} frames, {(time.time() - t0) / 60:.0f} min")
    out.update(said_surface=upd_band, said_open_air=upd_free)

    # 3. the surface: where the mean crosses zero between two neighbouring boxes that both hold enough weight
    pts, cols, seens, opens = [], [], [], []
    lk = {"frames": [], "passes": [], "spread": []}
    if looks and marks is not None:
        lk["marked"] = []
    if looks and flags is not None:
        lk["flagged"] = []
    held = int((Wt >= wmin).sum())
    for a in range(0, Nb, chunk):
        sl = slice(a, min(Nb, a + chunk))
        M = sl.stop - sl.start
        T8 = T[sl].float().view(M, B, B, B); W8 = Wt[sl].float().view(M, B, B, B); C8 = Cw[sl].float().view(M, B, B, B); R8 = RGB[sl].view(M, B, B, B, 3)
        base = (bo[sl] * B).view(M, 1, 1, 1, 3) + offs.view(1, B, B, B, 3)
        for ax, step_key in ((0, 1 << 42), (1, 1 << 21), (2, 1)):
            nk = keys[sl] + step_key
            j = torch.searchsorted(keys, nk).clamp(max=Nb - 1)
            has = keys[j] == nk
            def nb(A, fill):
                # the neighbour one box on along `ax`: inside the block, or the next block's first layer
                first = A[j].view(M, B, B, B, *A.shape[2:]).select(ax + 1, 0)
                first = torch.where(has.view(M, *([1] * (first.dim() - 1))), first, torch.full_like(first, fill))
                return torch.cat([A[sl].view(M, B, B, B, *A.shape[2:]).narrow(ax + 1, 1, B - 1), first.unsqueeze(ax + 1)], ax + 1)
            Tn, Wn, Cn, Rn = nb(T, 0).float(), nb(Wt, 0).float(), nb(Cw, 0).float(), nb(RGB, 0)
            cr = (W8 >= wmin) & (Wn >= wmin) & (T8 * Tn < 0)
            if not cr.any():
                continue
            fr_ = (T8[cr] / (T8[cr] - Tn[cr])).clamp(0, 1)
            p = (base[cr].to(torch.float32) + 0.5) * voxel
            p[:, ax] += fr_ * voxel
            mine = C8[cr] >= Cn[cr]
            pts.append(p.cpu()); cols.append(torch.where(mine.unsqueeze(-1), R8[cr], Rn[cr]).cpu())
            # HOW WELL EACH POINT IS SEEN (2026-12-20, the owner: points floating off a wall that a rule on how far a
            # point's neighbours are takes out no better than it takes out true ones): of the two boxes it lies
            # between, the one more frames called surface. `seen`: the weight of the frames that said "a surface is
            # near here" (a frame 10 ft off counts a third). `open`: of all the frames that spoke of that box, the
            # share (by weight) that said "open air": a point hung in front of a wall is one most frames saw past.
            cs_, ws_ = torch.where(mine, C8[cr], Cn[cr]), torch.where(mine, W8[cr], Wn[cr])
            fw = (ws_ - cs_).clamp(min=0) / free
            seens.append(cs_.cpu()); opens.append((fw / (cs_ + fw).clamp(min=1e-6)).cpu())
            if looks:
                N8 = Nf[sl].view(M, B, B, B); P8 = Np[sl].view(M, B, B, B); D8 = Dm[sl].view(M, B, B, B, 3)
                Nn_, Pn_, Dn_ = nb(Nf, 0), nb(Np, 0), nb(Dm, 0)
                lk["frames"].append(torch.where(mine, N8[cr], Nn_[cr]).cpu()); lk["passes"].append(torch.where(mine, P8[cr], Pn_[cr]).cpu())
                dm_ = torch.where(mine.unsqueeze(-1), D8[cr], Dn_[cr]).float().norm(dim=-1).clamp(0, 1)
                lk["spread"].append((2 * torch.rad2deg(torch.acos(dm_))).cpu())
                if "marked" in lk:
                    nm_ = torch.where(mine, Nm[sl].view(M, B, B, B)[cr], nb(Nm, 0)[cr]).float()
                    lk["marked"].append((nm_ / lk["frames"][-1].to(nm_.device).float().clamp(min=1)).cpu())
                if "flagged" in lk:
                    ng_ = torch.where(mine, Ng[sl].view(M, B, B, B)[cr], nb(Ng, 0)[cr]).float()
                    lk["flagged"].append((ng_ / lk["frames"][-1].to(ng_.device).float().clamp(min=1)).cpu())
    if not pts:
        return np.zeros((0, 3), np.float32), np.zeros((0, 3), np.uint8), dict(out, points=0, boxes_with_weight=held)
    P = torch.cat(pts).numpy(); Cc = torch.cat(cols).numpy()
    out.update(points=int(len(P)), boxes_with_weight=held, seconds=round(time.time() - t0))
    tsdf_fuse.last = {"seen": torch.cat(seens).numpy().astype(np.float32), "open": torch.cat(opens).numpy().astype(np.float32)}
    if looks:
        tsdf_fuse.last.update({k: torch.cat(v).numpy().astype(np.float32) for k, v in lk.items()})
    return P.astype(np.float32), Cc.astype(np.uint8), out


class Across:
    """FRAME AGAINST FRAME: does one frame's depth, carried into another frame a little later, land on that frame's
    depth? A wall in two layers is exactly two frames that do not. Each frame keeps a quarter-size depth picture as the
    model gave it and the number it was multiplied by, so the same question is asked before and after the holding."""

    def __init__(self, step=4):
        self.step, self.f = step, []

    def add(self, depth, Kp, c2w, ok, size):
        import numpy as np
        s = self.step
        K = Kp.copy(); K[0] /= s; K[1] /= s
        self.f.append((np.where(ok, depth, 0)[::s, ::s].astype(np.float32), K, c2w, float(size)))

    def say(self, gaps=(3, 10), far=12.0):
        import numpy as np
        out = {}
        for held in (False, True):
            diff = []
            for g in gaps:
                for i in range(0, len(self.f) - g):
                    d, K, c2w, sz = self.f[i]; d2, K2, c2, sz2 = self.f[i + g]
                    if not held:
                        sz = sz2 = 1.0
                    H, W = d.shape
                    v, u = np.nonzero((d > 0.25) & (d * sz < far))
                    if len(u) < 50:
                        continue
                    z = d[v, u].astype(np.float64) * sz
                    X = np.stack([(u - K[0, 2]) / K[0, 0] * z, (v - K[1, 2]) / K[1, 1] * z, z], 1) @ c2w[:3, :3].T + c2w[:3, 3]
                    Y = (X - c2[:3, 3]) @ c2[:3, :3]
                    ok = Y[:, 2] > 0.25
                    uu = np.rint(Y[ok, 0] / Y[ok, 2] * K2[0, 0] + K2[0, 2]).astype(np.int64); vv = np.rint(Y[ok, 1] / Y[ok, 2] * K2[1, 1] + K2[1, 2]).astype(np.int64)
                    zz = Y[ok, 2]
                    m = (uu >= 0) & (uu < d2.shape[1]) & (vv >= 0) & (vv < d2.shape[0])
                    o = d2[vv[m], uu[m]].astype(np.float64) * sz2
                    k = o > 0.25
                    if k.sum() < 50:
                        continue
                    diff.append(np.abs(o[k] - zz[m][k])[:: max(1, int(k.sum()) // 300)])
            if diff:
                a = np.concatenate(diff) * 39.37
                out["held" if held else "as_given"] = [round(float(np.percentile(a, q)), 1) for q in (50, 80, 95)] + [round(100 * float((a > 6).mean()))]
        if out:
            f = lambda r: f"{r[0]} in in the middle, {r[1]} on 80%, {r[2]} on 95%; more than 6 in apart {r[3]}%"
            print("    FRAME AGAINST FRAME (one frame's depth carried into a frame 3 and 10 frames on; a wall in two layers is two frames that do not agree): "
                  + "; ".join(f"{'as the model gave it' if k == 'as_given' else 'held to the matched points'}: {f(r)}" for k, r in out.items()) + ".", flush=True)
        return out


def _common(tag, poses):
    import numpy as np
    P = json.loads(poses)
    cam = P["camera"]
    K = np.array([[cam["fx"], 0, cam["cx"]], [0, cam["fy"], cam["cy"]], [0, 0, 1.0]])
    fr = f"{ROOT}/{tag}/frames"
    have = set(os.listdir(fr)) if os.path.isdir(fr) else set()
    frames = [f for f in P["frames"] if f["name"] in have or ("/" in f["name"] and os.path.exists(os.path.join(fr, f["name"])))]
    c2w = {f["name"]: np.array(f["c2w"], np.float64).reshape(4, 4) for f in frames}
    return K, cam, fr, [f["name"] for f in frames], c2w, float(P.get("unitM") or 1.0)


@app.function(image=img_ma, gpu=GPU, volumes={ROOT: vol, "/w": weights}, timeout=4 * 60 * 60, cpu=4.0, memory=32768)
def mapanything(tag: str, poses: str, stride: int = 2, chunk: int = 32, far: float = 20.0, limit: int = 0, which: str = "facebook/map-anything") -> dict:
    import inspect
    import numpy as np
    import torch
    from PIL import Image
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    t0 = time.time()
    K, cam, fr, names, c2w, unit = _common(tag, poses)
    use, goes = plan(names, stride, chunk)
    if limit:
        goes = goes[:limit]
    print(f"    {len(names):,} solved frames on the volume; {len(use):,} used, in {len(goes)} goes of up to {chunk}", flush=True)
    from mapanything.models import MapAnything
    from mapanything.utils.image import preprocess_inputs
    model = MapAnything.from_pretrained(which).to("cuda").eval()
    weights.commit()
    print(f"    the model is loaded: {time.time() - t0:.0f} s", flush=True)
    cloud, done, said = Cloud(), 0, time.time()
    hold = Holding(tag, unit, K)
    across = Across()
    store = []
    out = {"model": which, "frames": 0, "goes": len(goes)}
    for b, e, own in goes:
        views = []
        for nm in use[b:e]:
            im = np.asarray(Image.open(os.path.join(fr, nm)).convert("RGB"))
            views.append({"img": torch.from_numpy(im.copy()), "intrinsics": torch.from_numpy(K).float(), "camera_poses": torch.from_numpy(c2w[nm]).float(), "is_metric_scale": torch.tensor([True])})
        try:
            pv = preprocess_inputs(views)
            with torch.no_grad():
                pred = model.infer(pv, memory_efficient_inference=True, use_amp=True, amp_dtype="bf16", apply_mask=True, mask_edges=True)
        except Exception as ex:
            src = ""
            try:
                src = inspect.signature(preprocess_inputs).__str__() + " | " + (inspect.getdoc(preprocess_inputs) or "")[:1500]
            except Exception:
                pass
            raise RuntimeError(f"MapAnything would not take the views: {type(ex).__name__}: {str(ex)[:600]} || preprocess_inputs{src}")
        if done == 0:
            p0 = pred[0]
            print("    what a view comes back with: " + ", ".join(f"{k} {tuple(v.shape) if hasattr(v, 'shape') else type(v).__name__}" for k, v in p0.items()), flush=True)
        got = []
        for i in own:
            p = pred[i - b]
            d = p["depth_z"][0, ..., 0].float().cpu().numpy()
            Kp = p["intrinsics"][0].float().cpu().numpy().astype(np.float64)
            cf = p["conf"][0].float().cpu().numpy() if "conf" in p else None
            mk = p["mask"][0, ..., 0].cpu().numpy().astype(bool) if "mask" in p else np.ones_like(d, bool)
            rgb = (p["img_no_norm"][0].float().cpu().numpy() * (255.0 if float(p["img_no_norm"].max()) <= 1.5 else 1.0)).clip(0, 255).astype(np.uint8)
            d = np.where(mk, d, 0)
            cut = float(np.percentile(cf[mk], 15)) if cf is not None and mk.any() else 0.0
            got.append((i, d, Kp, cf, cut, rgb, mk & ((cf >= cut) if cf is not None else True)))
        for (i, d, Kp, cf, cut, rgb, ok), sz in zip(got, hold.go([(use[g[0]], g[1], g[2], g[6]) for g in got])):
            across.add(d, Kp, c2w[use[i]], ok, sz)
            store.append((np.where(ok, d * sz, 0).astype(np.float32), Kp, c2w[use[i]], rgb))
            done += 1
        if time.time() - said > 60:
            said = time.time()
            print(f"    {done:,} of {len(use):,} frames, {(time.time() - t0) / 60:.0f} min", flush=True)
    os.makedirs(f"{ROOT}/{tag}/out", exist_ok=True)
    del model
    out["fused"] = fuse(store, far, cloud)
    cubes, kept = cloud.write(f"{ROOT}/{tag}/out/dense-mapanything.ply", min_frames=1)
    out.update(frames=done, cubes=cubes, seconds=round(time.time() - t0), held=hold.say(), frame_against_frame=across.say())
    vol.commit()
    return out


@app.function(image=img_da, gpu=GPU, volumes={ROOT: vol, "/w": weights}, timeout=5 * 60 * 60, cpu=4.0, memory=65536)
def da3(tag: str, poses: str, stride: int = 2, chunk: int = 20, far: float = 20.0, limit: int = 0, which: str = "depth-anything/DA3NESTED-GIANT-LARGE-1.1", res: int = 504) -> dict:
    import inspect
    import numpy as np
    import torch
    from PIL import Image
    t0 = time.time()
    K, cam, fr, names, c2w, unit = _common(tag, poses)
    use, goes = plan(names, stride, chunk)
    if limit:
        goes = goes[:limit]
    print(f"    {len(names):,} solved frames on the volume; {len(use):,} used, in {len(goes)} goes of up to {chunk}; the pictures given at {res} across", flush=True)
    from depth_anything_3.api import DepthAnything3
    model = DepthAnything3.from_pretrained(which).to(device=torch.device("cuda"))
    weights.commit()
    print(f"    the model is loaded: {time.time() - t0:.0f} s", flush=True)
    cloud, done, said = Cloud(), 0, time.time()
    hold = Holding(tag, unit, K)
    across = Across()
    store = []
    skyc = [0, 0, 0]
    out = {"model": which, "frames": 0, "goes": len(goes)}
    for b, e, own in goes:
        ns = use[b:e]
        ext = np.stack([np.linalg.inv(c2w[n]) for n in ns]).astype(np.float32)      # world to camera, as it asks
        ixt = np.stack([K for _ in ns]).astype(np.float32)
        try:
            with torch.no_grad():
                pred = model.inference(image=[os.path.join(fr, n) for n in ns], extrinsics=ext, intrinsics=ixt, align_to_input_ext_scale=True, infer_gs=False,
                                       ref_view_strategy="middle", process_res=res, process_res_method="upper_bound_resize")
        except Exception as ex:
            src = ""
            try:
                src = str(inspect.signature(model.inference))[:1200]
            except Exception:
                pass
            raise RuntimeError(f"Depth Anything 3 would not take the views: {type(ex).__name__}: {str(ex)[:600]} || inference{src}")
        dep = np.asarray(pred.depth); cf = np.asarray(pred.conf) if getattr(pred, "conf", None) is not None else None
        Kp = np.asarray(pred.intrinsics, np.float64); imgs = np.asarray(pred.processed_images)
        if done == 0:
            print(f"    what comes back: depth {dep.shape}, conf {None if cf is None else cf.shape}, intrinsics {Kp.shape}, pictures {imgs.shape}; depth in the middle {float(np.median(dep[dep > 0])):.2f}", flush=True)
        # THE SKY: written in at the go's far depth with high confidence; out it goes
        sk = getattr(pred, "sky", None)
        sk = np.asarray(sk) if sk is not None and np.shape(sk) == dep.shape else None
        if sk is not None and sk.dtype != bool and sk.size and float(sk.max()) <= 1.0 and float(sk.min()) >= 0.0 and len(np.unique(sk[::7, ::7, ::7])) > 2:
            sky = sk >= 0.3                                  # how sure it is of sky, 0 to 1: its own cut
            unsure = (sk >= 0.08) & ~sky
        else:
            sky = (sk > 0) if sk is not None else np.zeros(dep.shape, bool)
            unsure = np.zeros(dep.shape, bool)
        sky |= same_depth(dep)
        sure = sky.copy()
        if done == 0:
            print(f"    the model's own sky answer: {'none' if sk is None else str(sk.dtype) + ', ' + ('how sure, 0 to 1' if unsure.any() or (sk.dtype != bool and len(np.unique(sk[::7, ::7, ::7])) > 2) else 'yes or no')}", flush=True)
        # more sky beside the sure sky (by colour and distance), and where the model half thought so and it is far
        for j in range(len(dep)):
            if sky[j].sum() >= 50:
                fd = float(np.median(dep[j][sky[j]]))
                more = sky_beside(dep[j], imgs[j], sky[j]) | (unsure[j] & (dep[j] >= 0.6 * fd))
                skyc[2] += int((more & ~sky[j]).sum())
                sky[j] |= more
        got = []
        for i in own:
            j = i - b
            c = cf[j] if cf is not None else None
            clear = ~sky[j]
            cut = float(np.percentile(c[clear], 30)) if c is not None and clear.any() else 0.0
            skyc[0] += int(sky[j].sum()); skyc[1] += sky[j].size
            got.append((i, np.where(clear, dep[j], 0), Kp[j], c, cut, imgs[j], clear & ((c >= cut) if c is not None else True), sure[j].copy()))
        for (i, d, kp, c, cut, im, ok, sj), sz in zip(got, hold.go([(use[g[0]], g[1], g[2], g[6]) for g in got])):
            across.add(d, kp, c2w[use[i]], ok, sz)
            store.append((np.where(ok, d * sz, 0).astype(np.float32), kp, c2w[use[i]], np.ascontiguousarray(im), sj, b))
            done += 1
        if time.time() - said > 60:
            said = time.time()
            print(f"    {done:,} of {len(use):,} frames, {(time.time() - t0) / 60:.0f} min", flush=True)
    os.makedirs(f"{ROOT}/{tag}/out", exist_ok=True)
    print(f"    SKY TAKEN OUT: {100 * skyc[0] / max(1, skyc[1]):.0f}% of the cells of the frames used. (Beside the sure sky, by colour and distance, over every frame of every go: {skyc[2]:,} cells more than the model's own.)", flush=True)
    del model
    masks = []
    out["fused"] = fuse(store, far, cloud, step=2 if res <= 600 else 3, masks=masks)
    cubes, kept = cloud.write(f"{ROOT}/{tag}/out/dense-da3.ply", min_frames=1)
    # THE DEPTH PICTURES THEMSELVES, KEPT (2026-12-20): every frame's depth as held, its camera, its picture, its sure
    # sky and which cells fuse() kept, so another way of fusing them (refuse(): tsdf_fuse) costs minutes and not the
    # depth model's half hour. On the private volume, beside the frames they were drawn from.
    try:
        if len({f[0].shape for f in store}) == 1 and len(masks) == len(store):
            sd = f"{ROOT}/{tag}/out/store"
            __import__("shutil").rmtree(sd, ignore_errors=True)
            os.makedirs(sd)
            np.save(f"{sd}/depth_mm.npy", np.stack([np.clip(np.round(f[0] * 1000), 0, 65535).astype(np.uint16) for f in store]))
            np.save(f"{sd}/K.npy", np.stack([f[1] for f in store])); np.save(f"{sd}/c2w.npy", np.stack([f[2] for f in store]))
            np.save(f"{sd}/img.npy", np.stack([f[3] for f in store]))
            np.save(f"{sd}/sky.npy", np.packbits(np.stack([f[4] if f[4] is not None else np.zeros(f[0].shape, bool) for f in store]), axis=-1))
            np.save(f"{sd}/kept.npy", np.packbits(np.stack(masks), axis=-1))
            np.save(f"{sd}/go.npy", np.array([f[5] for f in store]))
            json.dump({"names": [str(x) for x in use][:len(store)] if len(use) == len(store) else [], "K": np.asarray(K).tolist(), "unit": float(unit)}, open(f"{sd}/about.json", "w"))
            out["store_gb"] = round(sum(os.path.getsize(os.path.join(sd, x)) for x in os.listdir(sd)) / 1e9, 2)
            print(f"    the depth pictures kept for another fusing: {len(store):,} frames, {out['store_gb']} GB", flush=True)
    except Exception as ex:
        print(f"    (the depth pictures were not kept: {type(ex).__name__}: {str(ex)[:200]})", flush=True)
    out.update(frames=done, cubes=cubes, seconds=round(time.time() - t0), held=hold.say(), frame_against_frame=across.say(), sky_pct=round(100 * skyc[0] / max(1, skyc[1])))
    vol.commit()
    return out


def read_cams(model_dir):
    """COLMAP's binary model -> ({frame name: (R world-to-camera (3,3), centre (3,), camera id)}, {camera id: (model id,
    width, height, params)})."""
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


def similarity(A, B):
    """The turn, shift and size that lay points A (n,3) on B (n,3) best: B ~ s R A + T. -> (s, R, T)."""
    import numpy as np
    ma, mb = A.mean(0), B.mean(0)
    X, Y = A - ma, B - mb
    U, S, Vt = np.linalg.svd(Y.T @ X / len(A))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = float(np.trace(np.diag(S) @ D) / (X ** 2).sum() * len(A))
    return s, R, mb - s * R @ ma


@app.function(image=base, volumes={ROOT: vol}, timeout=900, memory=8192)
def new_poses(tag: str, poses_base: str) -> str:
    """ANOTHER WALK'S FRAMES, PLACED INTO A SOLVE THAT STAYED (video_ref_modal.register_*: under `tag`, frames/new/ and
    a model holding the old cameras as they were and the new), given cameras in the WALK'S OWN FRAME as the first
    walk's were: the old frames stand in both (the model's units; and the walk's metres, `poses_base`, what the
    depth of the first walk was drawn with), so the one turn, shift and size between the two are read off them and
    applied to the new. -> the same kind of file as poses.json, for the new frames and their own lens."""
    import numpy as np
    vol.reload()
    best = open(f"{ROOT}/{tag}/best.txt").read().strip()
    cams, lens = read_cams(best)
    P = json.loads(poses_base)
    W = {f["name"]: np.array(f["c2w"], np.float64).reshape(4, 4) for f in P["frames"]}
    both = [n for n in cams if not n.startswith("new/") and os.path.basename(n) in W]
    if len(both) < 50:
        raise RuntimeError("too few of the old frames are in both to lay the new on the walk's frame")
    A = np.array([cams[n][1] for n in both]); B = np.array([W[os.path.basename(n)][:3, 3] for n in both])
    s, R, T = similarity(A, B)
    off = np.linalg.norm(s * (A @ R.T) + T - B, axis=1)
    # AN OLD CAMERA THAT DID NOT STAY (2026-12-22: the second capture's placing ended with an old camera 18 steps
    # from where the locked solve had it, though they were held still; the mapper can drop a frame and place it
    # again). The turn, shift and size are read off the old cameras that DID stay: those within 4 in of their own
    # place on the first reading, if they are most of them.
    stay = off < 0.10
    moved = int((~stay).sum())
    if moved and stay.sum() >= max(50, 0.8 * len(both)):
        s, R, T = similarity(A[stay], B[stay])
        off = np.linalg.norm(s * (A @ R.T) + T - B, axis=1)
    new = sorted(n for n in cams if n.startswith("new/"))
    if not new:
        raise RuntimeError("no new frame was placed")
    cid = cams[new[0]][2]
    mid, w_, h_, pr = lens[cid]
    if mid not in (0, 2, 3):
        raise RuntimeError(f"the new frames' lens is of a kind not handled here ({mid})")
    cam = {"w": w_, "h": h_, "fx": pr[0], "fy": pr[0], "cx": pr[1], "cy": pr[2], "model": {0: "SIMPLE_PINHOLE", 2: "SIMPLE_RADIAL", 3: "RADIAL"}[mid]}
    fr = []
    for n in new:
        Rw2c, C, _ = cams[n]
        M = np.eye(4); M[:3, :3] = R @ Rw2c.T; M[:3, 3] = s * (R @ C) + T
        fr.append({"name": n, "c2w": [round(float(v), 6) for v in M.ravel()]})
    # THE FRAMES THE SOLVER GAVE NO CAMERA (2026-12-22: the second capture's are two holes, 93 s and 13 s, in the part
    # of the lot the locked walk did not see; the owner, of what the app's motion carried elsewhere: "the carried
    # layer is good. That covers areas that were not in the first walk, so it's an important thing to include").
    # With the app's own poses kept beside the placing, each such frame is given a camera here from the app's motion
    # between the solver's frames either side of it (within a minute), so that a depth is drawn for it; the filling
    # then carries it again from the frames the twin agrees with, and marks what it draws.
    n_carried = 0
    try:
        apf = f"{ROOT}/{tag}/app-poses.json"
        if os.path.exists(apf):
            import re
            A_ = json.load(open(apf))["frames"]
            fpsn = float(open(f"{ROOT}/{tag}/fps-new.txt").read()) if os.path.exists(f"{ROOT}/{tag}/fps-new.txt") else 4.0
            files = {"new/" + x for x in os.listdir(f"{ROOT}/{tag}/frames/new") if x.endswith(".jpg")}
            placed = {f_["name"]: np.array(f_["c2w"], np.float64).reshape(4, 4) for f_ in fr}
            names_all = sorted(set(placed) | {n_ for n_ in files if n_ in A_})
            num = lambda n_: int(re.search(r"(\d+)\.jpg$", n_).group(1))
            tt = np.array([num(n_) / fpsn for n_ in names_all])
            o_ = np.argsort(tt); names_all = [names_all[i_] for i_ in o_]; tt = tt[o_]
            Mall = np.array([placed.get(n_, np.eye(4)) for n_ in names_all])
            anc = np.array([n_ in placed for n_ in names_all]); aok = np.array([n_ in A_ for n_ in names_all])
            Aall = np.array([A_[n_] if n_ in A_ else [0.0] * 12 for n_ in names_all], np.float64)
            Mc, did, gap = bridge_by_app(Mall, anc, Aall[:, :3], Aall[:, 3:].reshape(-1, 3, 3), aok, tt, reach=60.0)
            for i_ in np.flatnonzero(did):
                fr.append({"name": names_all[i_], "c2w": [round(float(v), 6) for v in Mc[i_].ravel()]})
            fr.sort(key=lambda f_: num(f_["name"]))
            n_carried = int(did.sum())
            print(f"    THE FRAMES THE SOLVER GAVE NO CAMERA, given one by the app's motion between the solver's frames either side: {n_carried:,} of {int((~anc).sum()):,} (the rest stand over a minute from any, or the app has no pose for them); from the nearest of those frames {np.median(gap[did]) if n_carried else 0:.0f} s in the middle, {gap[did].max() if n_carried else 0:.0f} at most.", flush=True)
    except Exception as e:
        print(f"    (the frames the solver gave no camera were not carried: {type(e).__name__}: {str(e)[:160]})", flush=True)
    print(f"    THE NEW FRAMES IN THE WALK'S FRAME: {len(new):,} of them; the old frames in both, {len(both):,}, land on their own cameras within {np.median(off) * 39.37:.2f} in in the middle, {off.max() * 39.37:.2f} at most (they were held still: this is only the sum's rounding, but for {moved:,} that stand over 4 in from their own place and were left out of the reading; over 1 in: {int((off > 0.0254).sum()):,}); one unit of the solve is {s:.4f} m; the new frames' lens {cam['fx']:.1f} px of {w_} across.", flush=True)
    return json.dumps({"camera": cam, "frames": fr, "unitM": s})


def bridge_by_app(c2w, anchor, appP, appR, appok, t, reach=60.0):
    """FRAMES CARRIED ACROSS THE SOLVER'S BAD STRETCHES BY THE APP'S OWN MOTION (the owner, 2026-12-22: "we've previously
    found the arcore path to be excellent, especially in terms of recovering after fast turns... But arcore has it's
    own weaknesses... especially regarding drift. So, if colmap has any issues, we should find way to use the best
    info from arcore"; and of the earlier trial: "it was arcore's path within COLMAP's reality, which is bound to be
    out of sync"). The fair way round: the ANCHORS are frames the video solver placed that there is reason to believe
    (`anchor`); every other frame with an app pose (`appok`) and an anchor within `reach` seconds takes its camera
    from the app's motion since/until the anchors either side of it: from one anchor k, the frame stands at
    C_k + G_k (P - P_k) and is turned G_k A, with G_k = R_k A_k^T the turn from the app's session to the solve at k
    (so the app's slow drift is taken out at each anchor and only its motion over the gap is used); from two, the
    two answers blended by how near each anchor is in time. `c2w` (N,4,4) the solver's cameras; appP (N,3), appR
    (N,3,3) the app's camera place and camera-to-session turn in the VIDEO'S camera axes; t (N,) seconds, rising.
    -> (cameras with the carried ones swapped in, which were carried, seconds to the nearest anchor used)."""
    import numpy as np
    c2w = np.asarray(c2w, np.float64)
    N = len(c2w)
    out = c2w.copy(); did = np.zeros(N, bool); gap = np.full(N, np.inf)
    ia = np.flatnonzero(np.asarray(anchor, bool) & np.asarray(appok, bool))
    if len(ia) < 2:
        return out, did, gap
    ta = np.asarray(t, np.float64)[ia]
    for i in np.flatnonzero(~np.asarray(anchor, bool) & np.asarray(appok, bool)):
        j = int(np.searchsorted(ta, t[i]))
        cand = [ia[k] for k in (j - 1, j) if 0 <= k < len(ia) and abs(t[ia[k]] - t[i]) <= reach]
        if not cand:
            continue
        X = np.zeros(3); Rm = np.zeros((3, 3)); ws = np.array([1.0 / max(abs(t[k] - t[i]), 1e-3) for k in cand]); ws /= ws.sum()
        for w_, k in zip(ws, cand):
            G = c2w[k, :3, :3] @ appR[k].T
            X += w_ * (c2w[k, :3, 3] + G @ (appP[i] - appP[k])); Rm += w_ * (G @ appR[i])
        U, _, Vt = np.linalg.svd(Rm)
        out[i, :3, :3] = U @ np.diag([1.0, 1.0, float(np.sign(np.linalg.det(U @ Vt)))]) @ Vt
        out[i, :3, 3] = X
        did[i] = True; gap[i] = min(abs(t[k] - t[i]) for k in cand)
    return out, did, gap


def known_in(L, seenL, K, R, c, H, W, far=22.0, q=4, well=2.0, dot=0.03):
    """THE LOCKED TWIN AS ONE FRAME SEES IT (2026-12-21, the owner: "evaluate what was seen well, then when the next
    walk comes in we look at it's path to see when we might have seen those spots"). The locked points (L (M,3), each
    with how well it was seen, seenL) are drawn from the frame's camera into a picture a `q`-th the size (so that
    points 1.2 in apart leave no pinholes down to a yard off), the nearest winning each cell, a point hidden behind
    a nearer surface not counted. -> (the distance to the locked surface in each small cell, 0 where none; whether
    it was SEEN WELL there: a weight of `well` or more), both (H//q, W//q)."""
    import torch
    import torch.nn.functional as Fn
    h, w = H // q, W // q
    Y = (L - c) @ R
    z = Y[:, 2]
    zs = z.clamp(min=0.05)
    u = (Y[:, 0] / zs * K[0, 0] + K[0, 2]) / q; v = (Y[:, 1] / zs * K[1, 1] + K[1, 2]) / q
    ok = (z > 0.25) & (z < far) & (u >= 0) & (u < w) & (v >= 0) & (v < h)
    pix = (v[ok].long().clamp(0, h - 1) * w + u[ok].long().clamp(0, w - 1))
    zo, so = z[ok], seenL[ok]
    big = torch.full((h * w,), 1e9, device=L.device)
    zb = big.scatter_reduce(0, pix, zo, reduce="amin", include_self=True)
    # WHAT SHOWS IN A CELL (2026-12-22, a second time: the mean of what shows round a cell still read ground near the
    # horizon 5% near, because "what shows" was the points within 5% of the NEAREST of the nine cells, and on ground
    # seen from 5 ft up the nine cells of a spot 13 ft off run 40% in distance: only their near edge showed. A twin
    # read 5% near there is ground read 3 in HIGH, and every frame was judged against it and held to it):
    #   - WHAT HIDES WHAT is each point drawn AS BIG AS IT IS (a 1.2 in box: at 3 ft it covers three cells each way,
    #     at 10 ft one), the nearest winning each cell it covers; so a near surface has no pinholes for the far one to
    #     show through, and no cell need ask its neighbours what is near;
    #   - a cell's points show when they are within 15% and 2 in of what won the cell (15%: one cell of ground near
    #     the horizon runs 13% in distance from its near edge to its far one);
    #   - the distance is the cell's OWN points' (each counted by the picture it covers, one over its distance
    #     squared: a cell of ground holds more points at its far edge than at its near one), not its neighbours';
    #   - a cell that holds no point of its own takes the mean of the cells round it that do.
    cu = u[ok].long().clamp(0, w - 1); cvv = v[ok].long().clamp(0, h - 1)
    foot = dot * K[0, 0] / (zo * q)                      # how many cells a point's own box covers
    for reach_, lim in ((1, 0.6), (2, 1.6)):
        sub = torch.nonzero(foot > lim).squeeze(1)
        if len(sub):
            for dy in range(-reach_, reach_ + 1):
                for dx in range(-reach_, reach_ + 1):
                    if max(abs(dy), abs(dx)) != reach_:
                        continue
                    yy_, xx_ = cvv[sub] + dy, cu[sub] + dx
                    inb = (yy_ >= 0) & (yy_ < h) & (xx_ >= 0) & (xx_ < w)
                    zb = zb.scatter_reduce(0, (yy_[inb] * w + xx_[inb]), zo[sub][inb], reduce="amin", include_self=True)
    vis = zo <= zb[pix] * 1.15 + 0.05
    wv = 1.0 / (zo[vis] * zo[vis])
    Zs = torch.zeros(h * w, device=L.device).scatter_add(0, pix[vis], zo[vis] * wv)
    Cn = torch.zeros(h * w, device=L.device).scatter_add(0, pix[vis], wv)
    S = torch.zeros(h * w, device=L.device).scatter_reduce(0, pix[vis], so[vis], reduce="amax", include_self=True)
    own = torch.where(Cn > 0, Zs / Cn.clamp(min=1e-12), torch.zeros_like(Zs)).view(1, 1, h, w)
    has = (Cn > 0).float().view(1, 1, h, w)
    fillv = Fn.avg_pool2d(own, 3, 1, 1) / Fn.avg_pool2d(has, 3, 1, 1).clamp(min=1e-6)
    D = torch.where(has > 0, own, torch.where(Fn.avg_pool2d(has, 3, 1, 1) > 0, fillv, torch.zeros_like(own))).view(h, w)
    S = Fn.max_pool2d(S.view(1, 1, h, w), 3, 1, 1).view(h, w)
    return D, (D > 0) & (S >= well)


def known_in_was(L, seenL, K, R, c, H, W, far=22.0, q=4, well=2.0, dot=0.03):
    """(AS IT WAS UP TO fill10, kept to tell changes apart: fill()'s `twin_was`.) THE LOCKED TWIN AS ONE FRAME SEES IT (2026-12-21, the owner: "evaluate what was seen well, then when the next
    walk comes in we look at it's path to see when we might have seen those spots"). The locked points (L (M,3), each
    with how well it was seen, seenL) are drawn from the frame's camera into a picture a `q`-th the size (so that
    points 1.2 in apart leave no pinholes down to a yard off), the nearest winning each cell, a point hidden behind
    a nearer surface not counted. -> (the distance to the locked surface in each small cell, 0 where none; whether
    it was SEEN WELL there: a weight of `well` or more), both (H//q, W//q)."""
    import torch
    import torch.nn.functional as Fn
    h, w = H // q, W // q
    Y = (L - c) @ R
    z = Y[:, 2]
    zs = z.clamp(min=0.05)
    u = (Y[:, 0] / zs * K[0, 0] + K[0, 2]) / q; v = (Y[:, 1] / zs * K[1, 1] + K[1, 2]) / q
    ok = (z > 0.25) & (z < far) & (u >= 0) & (u < w) & (v >= 0) & (v < h)
    pix = (v[ok].long().clamp(0, h - 1) * w + u[ok].long().clamp(0, w - 1))
    zo, so = z[ok], seenL[ok]
    big = torch.full((h * w,), 1e9, device=L.device)
    zb = big.scatter_reduce(0, pix, zo, reduce="amin", include_self=True)
    near = -Fn.max_pool2d(-zb.view(1, 1, h, w), 3, 1, 1).view(-1)             # the nearest thing in the cells round it
    vis = zo <= near[pix] * 1.05 + 0.05
    # THE DISTANCE IS THE MIDDLE OF WHAT SHOWS ROUND THE CELL, NOT THE NEAREST OF IT (2026-12-22). It was the nearest
    # point of the cell and the eight round it, which on a surface seen at a slant is the near edge of twelve pixels
    # of it: a made-up ground seen from 5 ft up read 3% short in the middle and 7% for one cell in twenty, a wall at
    # 40 degrees 4%. The second capture's 4,712 frames stood at 0.969 of the twin for that reason alone (its solved
    # points, with no depth model in it, read 0.970), and 1,812 good frames were left out as "the wrong size"; and
    # every frame that was used had its depth pulled that much nearer on the ground and on slanted walls when it
    # was held to the twin. Now: the mean distance of the points that show (those within 5% and 2 in of the nearest
    # round them, as before, so a post before a wall is still the post) over the cell and the eight round it.
    Zs = torch.zeros(h * w, device=L.device).scatter_add(0, pix[vis], zo[vis])
    Cn = torch.zeros(h * w, device=L.device).scatter_add(0, pix[vis], torch.ones_like(zo[vis]))
    S = torch.zeros(h * w, device=L.device).scatter_reduce(0, pix[vis], so[vis], reduce="amax", include_self=True)
    Zb = Fn.avg_pool2d(Zs.view(1, 1, h, w), 3, 1, 1).view(h, w); Cb = Fn.avg_pool2d(Cn.view(1, 1, h, w), 3, 1, 1).view(h, w)
    S = Fn.max_pool2d(S.view(1, 1, h, w), 3, 1, 1).view(h, w)
    D = torch.where(Cb > 0, Zb / Cb.clamp(min=1e-6), torch.zeros_like(Zb))
    return D, (D > 0) & (S >= well)


def fill_frames(depth, Ks, c2ws, L, seenL, far=20.0, q=4, well=2.0, least=150, off=0.05, size=0.04, share=0.002, device=None, say=print, times=None, close=(0.15, 0.06), clear=(0.25, 0.06), apart=30.0, obs=None, K0=None, trust=None, vouched=None, size_vouched=0.15, refine=False, most=0.30):
    """WHICH OF ANOTHER WALK'S FRAMES MAY ADD TO A LOCKED TWIN, AND WHERE IN EACH (docs/SCAN-PLAN.md 212).
      - the locked twin is drawn into each frame (known_in): the cells where it was seen well, and its distance there;
      - A FRAME MUST AGREE WITH THE TWIN WHERE THE TWIN IS KNOWN: over the cells seen well that the frame gives a depth
        for (`least` of them at the least, or the frame cannot be told right from wrong and is left out), the
        frame's depth is set to the twin's by one number, and the middle of what is left (|log of the two|) must be
        under `off`. AND THE ONE NUMBER ITSELF MUST BE WITHIN `size` OF 1: the frame's depth was already set to the
        video's matched points, so a frame that needs its depth made a tenth longer to meet the twin is a frame
        standing a tenth of the way off (a made-up frame half a metre from a wall 4 m off met it exactly at 1.125).
        A frame put in the wrong place, or a depth gone wrong, does not pass.
        (`share` 0.2%, 2026-12-21, the owner's look at the second filling: "a lot of good fill was lost". A small gap
        is 1% of each of the many frames that pass it; leaving those frames out left the gap with too few to stand.
        What a frame may add is held to its cells not seen well in any case.)
        (`share` 2%, before that: at 5%, once "nearer" had to mean standing clear, 286 of 342 agreeing frames showed
        "nothing new" and only 56 were fused; a gap needs every frame that sees a little of it to stand at all.)
        (`off` 5%, 2026-12-21: at 3% the first real walk tried lost 308 of 504 frames, and 3.2% was simply the middle
        of what is left for a frame of it: the depth model's own scatter. A frame a foot off a wall 13 ft away
        leaves 7.5%.)
      - its depth is then held to the twin place by place (held_locally, the twin's cells for matched points);
      - it MAY PUT A SURFACE only in the cells NOT seen well, or where it sees something plainly nearer than the
        twin's surface; and it is given to the fusing only if those are `share` of its cells with a depth or more.
      - BEFORE A SURFACE SEEN WELL, BUT NOT STANDING CLEAR OF IT (2026-12-21, the owner's look at the third filling:
        "Most of the new fill on the deck is gone"; a deck's boards stand a foot or two before things seen well
        behind them, and so does a second copy of a wall): where the frame sees something nearer than the twin's
        surface by `close` (6 in, or 6% of the distance) and less than the 2 ft, the cell may put a surface too,
        MARKED: what comes of marked cells is asked for a very good look afterwards (video_ref.fill_bars), which a
        thing that is there gets from a second pass or a look back, and a copy drawn by one stretch of frames a
        little out of place does not.
      - AND EVERY AGREEING FRAME VOTES ON THE LOCKED POINTS IT LOOKS AT (`times` given): it CONFIRMS a point its own
        depth lands on (within 2 in or 3%), and SEES THROUGH a point when everything in the 5 x 5 cells round where
        the point falls is farther than it by `clear` (10 in, or 6%). Frames and passes (`apart` s) of each are kept
        a locked point: what a new walk needs to write over a locked one (the owner: "ONLY if the new walk got a
        very good look").
    depth (N,H,W) m, 0 = none. L (M,3) the locked points, seenL (M,) their weights.
    fill_frames.more: {"marks": a mask a frame or None, "votes": {"through", "through_passes", "confirm",
    "confirm_passes"} (M,) each, or None with no `times`}.
    -> (held depth [(H,W) or None per frame], may-add masks [(H,W) bool or None], a row a frame: (cells seen well with a
    depth, the one number, what is left, share not seen well, 0 left out as untold / 1 as disagreeing / 2 nothing new
    / 3 used))."""
    import numpy as np
    import torch
    dev = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    N, H, W = depth.shape
    Lt = torch.as_tensor(np.asarray(L), dtype=torch.float32, device=dev); St = torch.as_tensor(np.asarray(seenL), dtype=torch.float32, device=dev)
    held, masks, rows, marks = [], [], [], []
    h, w = H // q, W // q
    votes = None
    if times is not None:
        import torch.nn.functional as Fn
        zl = lambda t: torch.zeros(len(Lt), dtype=t, device=dev)
        TN, TP, TL, CN, CP, CL = zl(torch.int16), zl(torch.uint8), zl(torch.int16), zl(torch.int16), zl(torch.uint8), zl(torch.int16)
        tsec = [int(round(float(x))) for x in np.asarray(times, np.float64) - float(np.min(times))]
    ys = (np.arange(h) * q + q // 2); xs = (np.arange(w) * q + q // 2)
    mt_, md_ = np.full(N, np.nan), np.full(N, np.nan)
    gd_, gs_, gp_, gt_, gn_ = np.full(N, np.nan), np.full(N, np.nan), np.full(N, np.nan), np.full(N, np.nan), np.zeros(N, np.int32)
    moved = np.zeros((N, 3)); c2w_out = np.array([np.array(c2ws[i_], np.float64) for i_ in range(N)])
    for i in range(N):
        d = np.asarray(depth[i], np.float32)
        K = np.asarray(Ks[i], np.float64); M = np.array(c2ws[i], np.float64)
        D, wellm = known_in(Lt, St, torch.as_tensor(K, dtype=torch.float32, device=dev), torch.as_tensor(M[:3, :3], dtype=torch.float32, device=dev), torch.as_tensor(M[:3, 3], dtype=torch.float32, device=dev), H, W, far + 2, q, well)
        D = D.cpu().numpy(); wellm = wellm.cpu().numpy()
        ds = d[ys][:, xs]                                                   # the frame's depth at the small cells' middles
        both = wellm & (ds > 0.25) & (ds < far)
        if obs is not None and K0 is not None and obs[i] is not None and len(obs[i][0]) >= 10:
            # (a check with no depth model in it: the solve's own matched points of this frame, where the twin was
            # seen well: the twin's distance over the point's, and the frame's depth over the point's)
            ox_ = (np.asarray(obs[i][0]) - K0[0, 2]) / K0[0, 0] * K[0, 0] + K[0, 2]; oy_ = (np.asarray(obs[i][1]) - K0[1, 2]) / K0[1, 1] * K[1, 1] + K[1, 2]
            oz_ = np.asarray(obs[i][2])
            cu_, cv_ = np.floor(ox_ / q).astype(int), np.floor(oy_ / q).astype(int)
            ok_ = (cu_ >= 0) & (cu_ < w) & (cv_ >= 0) & (cv_ < h) & (oz_ > 0.25) & (oz_ < far)
            ok_[ok_] &= wellm[cv_[ok_], cu_[ok_]]
            if ok_.sum() >= 10:
                fu_, fv_ = np.clip(np.rint(ox_[ok_]).astype(int), 0, W - 1), np.clip(np.rint(oy_[ok_]).astype(int), 0, H - 1)
                dd_ = d[fv_, fu_]
                mt_[i] = float(np.median(np.log(D[cv_[ok_], cu_[ok_]] / oz_[ok_])))
                if (dd_ > 0.25).sum() >= 10:
                    md_[i] = float(np.median(np.log(dd_[dd_ > 0.25] / oz_[ok_][dd_ > 0.25])))
            # WHY THE GROUND COMES OUT IN LAYERS: THE CAMERA'S PLACE, OR THE DEPTH? (the owner, 2026-12-22: "Are the new
            # ground points sitting at different heights than the previous ground because the new walk disagrees about
            # the position of the phone at the time that it saw that ground? Or is it legitimately just that the new
            # walk estimated the depth wrong at those spots?") Three heights a frame, all on ground (cells whose own
            # slope lies down), y up:
            #   the DEPTH alone: the frame's depth against the solver's own matched point at the same pixel (the same
            #     camera, the same ray: where the camera stands is not in it), and how that runs across the frame;
            #   the PLACE alone: the solver's own matched points against the locked ground there (no depth model);
            #   BOTH: the frame's depth against the locked ground.
            def lies_(Z):
                X = (xs[None, :] - K[0, 2]) / K[0, 0] * Z; Y = (ys[:, None] - K[1, 2]) / K[1, 1] * Z
                Pw = np.stack([X, Y, Z], -1) @ M[:3, :3].T
                du_ = Pw[1:-1, 2:, :] - Pw[1:-1, :-2, :]; dv_ = Pw[2:, 1:-1, :] - Pw[:-2, 1:-1, :]
                nr_ = np.cross(du_, dv_); nn_ = np.linalg.norm(nr_, axis=-1)
                okc = (Z[1:-1, 1:-1] > 0) & (Z[1:-1, 2:] > 0) & (Z[1:-1, :-2] > 0) & (Z[2:, 1:-1] > 0) & (Z[:-2, 1:-1] > 0) & (nn_ > 1e-9)
                o_ = np.zeros(Z.shape, bool); o_[1:-1, 1:-1] = okc & (np.abs(nr_[..., 1]) > 0.9 * nn_)
                return o_
            try:
                g_own = lies_(np.where((ds > 0.25) & (ds < far), ds, 0.0).astype(np.float64))
                g_tw = lies_(np.asarray(D, np.float64)) & wellm
                inb = (cu_ >= 0) & (cu_ < w) & (cv_ >= 0) & (cv_ < h) & (oz_ > 0.25) & (oz_ < far)
                ry_ = M[1, 0] * (ox_ - K[0, 2]) / K[0, 0] + M[1, 1] * (oy_ - K[1, 2]) / K[1, 1] + M[1, 2]
                so_ = inb.copy(); so_[inb] &= g_own[cv_[inb], cu_[inb]]
                if so_.sum() >= 5:
                    dp_ = d[np.clip(np.rint(oy_[so_]).astype(int), 0, H - 1), np.clip(np.rint(ox_[so_]).astype(int), 0, W - 1)]
                    v_ = dp_ > 0.25
                    if v_.sum() >= 5:
                        hd_ = (dp_[v_] - oz_[so_][v_]) * ry_[so_][v_]
                        gd_[i] = float(np.median(hd_)); gn_[i] = int(v_.sum())
                        if v_.sum() >= 10:
                            gs_[i] = float(np.percentile(hd_, 90) - np.percentile(hd_, 10))
                st_ = inb.copy(); st_[inb] &= g_tw[cv_[inb], cu_[inb]]
                if st_.sum() >= 5:
                    gp_[i] = float(np.median((oz_[st_] - D[cv_[st_], cu_[st_]]) * ry_[st_]))
                ct_ = g_tw & (ds > 0.25) & (ds < far)
                if ct_.sum() >= 30:
                    vv2, uu2 = np.nonzero(ct_)
                    ryc = M[1, 0] * (xs[uu2] - K[0, 2]) / K[0, 0] + M[1, 1] * (ys[vv2] - K[1, 2]) / K[1, 1] + M[1, 2]
                    gt_[i] = float(np.median((ds[ct_] - D[ct_]) * ryc))
            except Exception:
                pass
        # THE CAMERA'S PLACE MENDED AS A PLACE (`refine`; 2026-12-22, the owner: "Are the new ground points sitting at
        # different heights than the previous ground because the new walk disagrees about the position of the phone
        # at the time that it saw that ground?... worth chasing if that's the case". Measured: the solver's own
        # ground points stand 1.2 in off the locked ground in the middle frame, 3.3 for one in five, a foot for one
        # in twenty; and the one number that set a frame to the twin took a camera 3 in high for a depth 5% short.)
        # Where the twin is seen well, each cell holds a point of the twin and, on the same ray, the frame's own;
        # the camera is SHIFTED (never turned, and by `most` m at the most) so that the frame's points lie on the
        # twin's surface: each cell asks only for a move along the twin's own slope's upright there (ground asks up
        # or down, a wall across), so a frame that sees only ground is moved only in height. Three times over, the twin
        # drawn again from the new place. The frame's depth is not touched by it.
        if refine and int(both.sum()) >= least:
            try:
                rw_ = np.stack([np.broadcast_to((xs[None, :] - K[0, 2]) / K[0, 0], (h, w)), np.broadcast_to((ys[:, None] - K[1, 2]) / K[1, 1], (h, w)), np.ones((h, w))], -1) @ M[:3, :3].T
                for _ in range(3):
                    Zt = np.asarray(D, np.float64)
                    Pt = rw_ * Zt[..., None]
                    nr_ = np.cross(Pt[1:-1, 2:] - Pt[1:-1, :-2], Pt[2:, 1:-1] - Pt[:-2, 1:-1]); nn_ = np.linalg.norm(nr_, axis=-1)
                    zc = Zt[1:-1, 1:-1]
                    one_ = (zc > 0) & (nn_ > 1e-9) & both[1:-1, 1:-1]
                    for zn in (Zt[1:-1, 2:], Zt[1:-1, :-2], Zt[2:, 1:-1], Zt[:-2, 1:-1]):
                        one_ &= (zn > 0) & (np.abs(zn - zc) < 0.1 * np.maximum(zc, 1e-6))
                    dc = ds[1:-1, 1:-1].astype(np.float64)
                    one_ &= np.abs(dc - zc) < 0.15 * np.maximum(zc, 1e-6)
                    if one_.sum() < least:
                        break
                    nS = nr_[one_] / nn_[one_][:, None]
                    rS = (dc[one_] - zc[one_]) * np.einsum("ij,ij->i", nS, rw_[1:-1, 1:-1][one_])
                    wS = np.ones(len(rS)); dl = np.zeros(3)
                    for _k in range(4):                      # far-off cells count for less (5 cm: a hand)
                        A_ = (nS * wS[:, None]).T @ nS
                        ev_, Ev_ = np.linalg.eigh(A_)
                        go_ = ev_ > 0.05 * max(float(ev_.max()), 1e-12)          # (a way the frame's cells say next to nothing of is left unmoved: ground alone moves a camera up or down, never along)
                        bb_ = Ev_.T @ ((nS * wS[:, None]).T @ rS)
                        dl = -Ev_ @ np.where(go_, bb_ / np.maximum(ev_, 1e-12), 0.0)
                        res = np.abs(rS + nS @ dl)
                        wS = 1.0 / np.maximum(1.0, res / 0.05)
                    nrm_ = float(np.linalg.norm(dl))
                    if nrm_ > most:
                        dl *= most / nrm_
                    M[:3, 3] += dl; moved[i] += dl
                    D, wellm = known_in(Lt, St, torch.as_tensor(K, dtype=torch.float32, device=dev), torch.as_tensor(M[:3, :3], dtype=torch.float32, device=dev), torch.as_tensor(M[:3, 3], dtype=torch.float32, device=dev), H, W, far + 2, q, well)
                    D = D.cpu().numpy(); wellm = wellm.cpu().numpy()
                    both = wellm & (ds > 0.25) & (ds < far)
            except Exception:
                pass
        c2w_out[i] = M
        nb = int(both.sum())
        # A FRAME THAT SEES TOO LITTLE OF WHAT WAS SEEN WELL cannot be told right from wrong by the twin, and was
        # always left out; but it is the frame that looks at what the locked walk did NOT see, which is what another
        # walk is for. `trust` (a yes or no a frame, from fill: a second witness of where its camera stood, the app's
        # motion between frames the twin agrees with) lets such a frame in: its depth as it is (nothing to hold it
        # to), its cells let in by the same rule as any frame's. A frame the twin CAN judge is judged, trusted or not.
        # (`vouched`, a yes or no a frame, from fill: the camera has a second witness, the app's motion between frames
        # the twin agrees with. THE ONE NUMBER may then stand up to `size_vouched` from 1: with the camera's place
        # vouched for, a frame that needs its depth made 8% longer to meet the twin is a frame whose DEPTH is 8% short
        # (each frame's depth is sized by its own matched points: 0.956 to 1.133 for nine frames in ten), not one
        # standing off; and the one number sets it right. What is left after it is asked as of any frame.)
        told_ = nb >= least
        if not told_ and not (trust is not None and bool(trust[i])):
            held.append(None); masks.append(None); marks.append(None); rows.append((nb, 1.0, 0.0, 0.0, 0)); continue
        lr = np.log(D[both] / ds[both]) if told_ else np.zeros(0)
        one = float(np.median(lr)) if told_ else 0.0
        # ... AND BY A LEAN (2026-12-21, the owner's look: a piece of wall 15-20 ft up filled "angled towards the sky
        # by something like 10-15 degrees", right in shape and wrong in lean). Where the twin is known over enough of
        # the picture, the frame's depth is set to it by one number AND a slope across and a slope up the picture
        # (never over 15% from edge to edge), and that carries on into the part of the picture the twin does not
        # reach: a depth that runs long toward the top of the picture is seen doing so where the twin is known.
        vv_, uu_ = np.nonzero(both)
        xa = xs[uu_] / W - 0.5; ya = ys[vv_] / H - 0.5
        lean_ = np.zeros(2)
        if told_ and nb >= 400 and xa.std() > 0.12 and ya.std() > 0.12:
            keep_ = np.abs(lr - one) < 0.1
            if keep_.sum() >= 300:
                A_ = np.stack([np.ones(int(keep_.sum())), xa[keep_], ya[keep_]], 1)
                co = np.linalg.lstsq(A_, lr[keep_], rcond=None)[0]
                one, lean_ = float(co[0]), np.clip(co[1:], -0.15, 0.15)
        lr = lr - (one + lean_[0] * xa + lean_[1] * ya) if told_ else lr
        left = float(np.median(np.abs(lr))) if told_ else 0.0
        if left > off or abs(one) > (size_vouched if vouched is not None and bool(vouched[i]) else size):
            held.append(None); masks.append(None); marks.append(None); rows.append((nb, float(np.exp(one)), left, 0.0, 1)); continue
        field_ = np.exp(one + lean_[0] * ((np.arange(W) + 0.5) / W - 0.5)[None, :] + lean_[1] * ((np.arange(H) + 0.5) / H - 0.5)[:, None]).astype(np.float32)
        d1 = d * field_
        if times is not None and told_:     # this frame agrees with the twin: its votes on the locked points it looks at
            Kt = torch.as_tensor(K, dtype=torch.float32, device=dev); Rt = torch.as_tensor(M[:3, :3], dtype=torch.float32, device=dev); ct = torch.as_tensor(M[:3, 3], dtype=torch.float32, device=dev)
            Y = (Lt - ct) @ Rt
            z = Y[:, 2]; zs = z.clamp(min=0.05)
            pu = (Y[:, 0] / zs * Kt[0, 0] + Kt[0, 2]).round().long(); pv = (Y[:, 1] / zs * Kt[1, 1] + Kt[1, 2]).round().long()
            ii = torch.nonzero((z > 0.25) & (z < far) & (pu >= 0) & (pu < W) & (pv >= 0) & (pv < H)).squeeze(1)
            d1t = torch.as_tensor(d1, dtype=torch.float32, device=dev)
            d1t = torch.where((d1t > 0.25) & (d1t < far), d1t, torch.zeros_like(d1t))
            dmin = -Fn.max_pool2d(-d1t.view(1, 1, H, W), 5, 1, 2).view(H, W)          # the nearest of the 5 x 5 cells (none where one has no depth)
            zz = z[ii]; dn = d1t[pv[ii], pu[ii]]; dm = dmin[pv[ii], pu[ii]]
            for cn_, pa_, la_, m_ in ((TN, TP, TL, dm > zz + torch.clamp(clear[1] * zz, min=clear[0])), (CN, CP, CL, (dn > 0) & ((dn - zz).abs() < torch.clamp(0.03 * zz, min=0.05)))):
                j = ii[m_]
                fresh = (cn_[j] == 0) | ((tsec[i] - la_[j].to(torch.int32)) > apart)
                pa_[j] = (pa_[j].to(torch.int16) + fresh.to(torch.int16)).clamp(max=255).to(torch.uint8)
                la_[j] = min(tsec[i], 32000)
                cn_[j] = (cn_[j].to(torch.int32) + 1).clamp(max=32000).to(torch.int16)
            del Y, z, zs, pu, pv, ii, d1t, dmin
        vv, uu = np.nonzero(both)
        d2 = held_locally(d1, K, K, (xs[uu].astype(np.float64), ys[vv].astype(np.float64), D[both].astype(np.float64)))[0] if told_ else d1
        # ... or where the frame sees something plainly NEARER than the twin's surface there (a thing the first walk
        # did not have, or missed). Never where it sees FARTHER: the twin says a surface stands there.
        # (2026-12-21, the owner's look at the first filling: "2 building sections that got added as phantom walls over
        # existing well-seen walls", and two patches of ground over well-seen ground. "6% nearer" let them in: a wall
        # 13 ft off drawn 10 in before itself by frames a little out of place, and ground seen at a slant, where an
        # inch higher is a foot nearer along the sight. So NEARER now means standing clear: 2 ft before the twin's
        # surface along the sight, or 15% of the distance where that is more. A second copy of a surface seen well
        # does not stand that clear of it; a limb before a wall does.)
        d1s = d1[ys][:, xs]
        front_ = wellm & (ds > 0.25) & (d1s < D - np.maximum(0.6, 0.15 * D))
        near_ = wellm & (ds > 0.25) & ~front_ & (d1s < D - np.maximum(close[0], close[1] * D))
        may = np.repeat(np.repeat(~wellm | front_ | near_, q, 0), q, 1)
        mfull = np.zeros((H, W), bool); mfull[:may.shape[0], :may.shape[1]] = may
        mfull &= (d2 > 0.25) & (d2 < far)
        mk_ = np.repeat(np.repeat(near_, q, 0), q, 1)
        mkfull = np.zeros((H, W), bool); mkfull[:mk_.shape[0], :mk_.shape[1]] = mk_
        mkfull &= mfull
        sh_ = float(mfull.sum() / max(1, ((d2 > 0.25) & (d2 < far)).sum()))
        if sh_ < share:
            held.append(None); masks.append(None); marks.append(None); rows.append((nb, float(np.exp(one)), left, sh_, 2)); continue
        held.append(d2); masks.append(mfull); marks.append(mkfull); rows.append((nb, float(np.exp(one)), left, sh_, 3))
    if times is not None:
        votes = {"through": TN.cpu().numpy(), "through_passes": TP.cpu().numpy(), "confirm": CN.cpu().numpy(), "confirm_passes": CP.cpu().numpy()}
    fill_frames.more = {"marks": marks, "votes": votes, "twin_over_matched": mt_, "depth_over_matched": md_, "ground": {"depth": gd_, "across": gs_, "place": gp_, "both": gt_, "points": gn_}, "c2w": c2w_out, "moved": moved}
    return held, masks, rows


@app.function(image=base, gpu=GPU, volumes={ROOT: vol}, timeout=2 * 60 * 60, cpu=4.0, memory=49152)
def fill(tag: str, base_tag: str, locked: str = "tsdf7", erased_cm: bytes = b"", far: float = 20.0, voxel: float = 0.03, band: float = 0.05, mend_places: bool = False, hold: bool = True, twin_was: bool = False) -> dict:
    """ANOTHER WALK FUSED ONLY WHERE THE LOCKED TWIN WAS NOT SEEN WELL (docs/SCAN-PLAN.md 212). `tag`: the new walk's
    frames placed into the solve that stayed, their depth pictures kept (da3() run on them with new_poses()).
    `base_tag`/`locked`: the first walk's kept drawing (out/dense-<locked>.ply, each point with how well it was seen),
    less what the owner rubbed out (`erased_cm`: the points, cm in the walk's frame, Int32 triples). The frames that
    pass (fill_frames) are fused as one field in which only their cells NOT seen well may put a surface, at HALF the
    usual weight to stand (the bars are set afterwards by what stands there: video_ref). The locked drawing is
    only read. -> counts; the new points in out/dense-fill.ply under `tag`."""
    # (`band`, the field's cut-off either side of a surface: 0.05. Tried at 0.08, the locked twin's own, on 2026-12-22
    # (fill12): the ground's layering did not move (1.8 in and 48% of stacks over 2 in, as at 0.05), so it is back.)
    # `mend_places` (fill_frames' refine: each camera SHIFTED onto the twin where the twin is seen well): OFF. TRIED
    # AND TAKEN OUT, 2026-12-22 (fill11 to fill13): 4,443 cameras were shifted, 3.4 in in the middle and 718 by the
    # whole foot allowed; the ground's layering did not move; and THE OWNER: "there's 2 poles that were seen from
    # atleast 3 sides, but they're placed up to a foot away from the poles from the locked walk... Those are the same
    # poles that were used in tape measurements", then: "The poles are correct in fill9" (the last view before the
    # shift). To one frame a camera standing nearer a wall and a depth that is short there are the same thing, and
    # the shift took the depth's faults for the camera's and moved good cameras. The code stays, switched off.
    import numpy as np
    t0 = time.time()
    vol.reload()
    sd = f"{ROOT}/{tag}/out/store"
    if not os.path.exists(f"{sd}/depth_mm.npy"):
        raise RuntimeError("the new walk's depth pictures are not kept: draw them first")
    # the locked points
    pth = f"{ROOT}/{base_tag}/out/dense-{locked}.ply"
    with open(pth, "rb") as f:
        head = b""
        while not head.endswith(b"end_header\n"):
            head += f.read(1)
        n = int(head.decode().split("element vertex")[1].split()[0])
        has_seen = b"property uchar seen" in head
        dt = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("r", "u1"), ("g", "u1"), ("b", "u1")] + ([("seen", "u1"), ("open", "u1")] if has_seen else []))
        a = np.frombuffer(f.read(n * dt.itemsize), dt, n)
    L = np.stack([a["x"], a["y"], a["z"]], 1).astype(np.float32)
    seenL = (a["seen"].astype(np.float32) / 10.0) if has_seen else np.full(n, 5.0, np.float32)
    out = {"locked_points": int(n)}
    if erased_cm:
        # (no tree of points in this image: boxes of 0.6 in, a rubbed-out point's own box and the 26 round it)
        E = np.frombuffer(erased_cm, "<i4").reshape(-1, 3) / 100.0
        key = lambda q_: ((q_[:, 0] + (1 << 20)) << 42) | ((q_[:, 1] + (1 << 20)) << 21) | (q_[:, 2] + (1 << 20))
        kL = key(np.floor(L / 0.015).astype(np.int64)); qE = np.floor(E / 0.015).astype(np.int64)
        ks = np.unique(np.concatenate([key(qE + np.array([a_, b_, c_])) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for c_ in (-1, 0, 1)]))
        gone = np.isin(kL, ks)
        L, seenL = L[~gone], seenL[~gone]
        out["rubbed_out"] = int(gone.sum())
    dmm = np.load(f"{sd}/depth_mm.npy", mmap_mode="r")
    N, H, W = dmm.shape
    Ks, Ms, img = np.load(f"{sd}/K.npy"), np.load(f"{sd}/c2w.npy"), np.load(f"{sd}/img.npy", mmap_mode="r")
    sky = np.unpackbits(np.load(f"{sd}/sky.npy"), axis=-1)[..., :W].astype(bool)

    class Raw:
        shape = (N, H, W)

        # EACH NEW FRAME'S DEPTH HELD TO THE SOLVER'S OWN POINTS PLACE BY PLACE (held_locally), as the locked walk's
        # was when its twin was fused and the new walk's was not (2026-12-22; the owner: "why those ground points
        # aren't at the right height? So we aren't just treating symptoms"). Measured the same day, on ground, a
        # frame at a time: the frame's depth as a whole stands 0.2 in off the solver's own points in the middle
        # frame (0.7 on four in five), but WITHIN one frame it runs 3.8 in from one part of its ground to another
        # (6.9 on four in five, 14 on nineteen in twenty), which one number a frame cannot take out.
        obs = None; K0 = None; held = 0

        def __getitem__(self, i):
            d = np.asarray(dmm[i], np.float32) / 1000.0
            if Raw.obs is not None and Raw.obs[i] is not None:
                d, n_ = held_locally(d, np.asarray(Ks[i], np.float64), Raw.K0, Raw.obs[i])
            return d
    # the second each frame was taken at (its number in its name over the frames a second), for the passes
    import re
    try:
        nms = json.load(open(f"{sd}/about.json")).get("names") or []
        fpsn = float(open(f"{ROOT}/{tag}/fps-new.txt").read()) if os.path.exists(f"{ROOT}/{tag}/fps-new.txt") else 4.0
        tms = np.array([int(re.search(r"(\d+)\.jpg$", x).group(1)) / fpsn for x in nms]) if len(nms) == N else np.arange(N) / 4.0
    except Exception:
        tms = np.arange(N) / 4.0
    obs_, K0_ = None, None
    try:
        ab_ = json.load(open(f"{sd}/about.json"))
        sp_ = read_sparse(open(f"{ROOT}/{tag}/best.txt").read().strip(), float(ab_["unit"]))
        if len(nms) == N:
            obs_ = [sp_.get(x) for x in nms]; K0_ = np.array(ab_["K"], np.float64)
    except Exception as e:
        print(f"    (the solve's matched points could not be read for the check: {type(e).__name__}: {str(e)[:120]})", flush=True)
    # (to tell the day's changes apart at the owner's landmarks: `hold` off = the new frames' depth by one number only,
    # as up to fill9; `twin_was` = the twin drawn into a frame as it was up to fill10)
    if twin_was:
        globals()["known_in"] = known_in_was
        print("    (A TRIAL: the twin drawn into a frame as it was up to fill10.)", flush=True)
    if not hold:
        print("    (A TRIAL: the new frames' depth held to the solver's points by ONE number a frame only, as up to fill9.)", flush=True)
    if obs_ is not None and hold:
        Raw.obs, Raw.K0 = obs_, K0_
        print(f"    EACH NEW FRAME'S DEPTH IS HELD TO THE SOLVER'S OWN MATCHED POINTS PLACE BY PLACE (as the locked walk's was): {sum(1 for o_ in obs_ if o_ is not None and len(o_[0]) >= 8):,} of {N:,} frames have points to hold to; the rest keep their one number.", flush=True)
    held, masks, rows = fill_frames(Raw(), Ks, Ms, L, seenL, far=far, times=tms, obs=obs_, K0=K0_, refine=mend_places)
    more = fill_frames.more
    Ms_solver = np.asarray(Ms, np.float64).copy()
    Ms = more["c2w"]                       # the cameras with their places mended against the twin (fill_frames' refine)
    try:
        mv3 = more["moved"]; mvn = np.linalg.norm(mv3, axis=1) * 39.37; had = mvn > 0
        if had.sum() >= 20:
            print(f"    THE CAMERAS' PLACES MENDED AGAINST THE LOCKED TWIN (a shift, no turn; where the twin is seen well; the depth not touched): {int(had.sum()):,} frames shifted, by {np.median(mvn[had]):.1f} in in the middle, {np.percentile(mvn[had], 80):.1f} on four in five, {np.percentile(mvn[had], 95):.1f} on nineteen in twenty; "
                  f"in height alone {np.median(np.abs(mv3[had, 1])) * 39.37:.1f} / {np.percentile(np.abs(mv3[had, 1]), 80) * 39.37:.1f} / {np.percentile(np.abs(mv3[had, 1]), 95) * 39.37:.1f}, upward in {100 * (mv3[had, 1] > 0).mean():.0f}% (the middle {np.median(mv3[had, 1]) * 39.37:+.1f}); at the most allowed (a foot): {int((mvn > 11.7).sum()):,}.", flush=True)
    except Exception as e:
        print(f"    (the cameras' shifts could not be said: {type(e).__name__})", flush=True)
    mt_, md_ = more["twin_over_matched"], more["depth_over_matched"]
    if np.isfinite(mt_).sum() >= 20:
        g_ = np.isfinite(mt_); e_ = np.exp(mt_[g_]); f_ = np.exp(md_[np.isfinite(md_)])
        tt2 = tms - tms.min()
        bits2 = []
        for t_ in np.arange(0, tt2.max() + 1, 120.0):
            m_ = g_ & (tt2 >= t_) & (tt2 < t_ + 120)
            if m_.sum() >= 5:
                bits2.append(f"{int(t_ // 60)}:00 {int(m_.sum())} {np.exp(np.median(mt_[m_])):.3f}")
        print(f"    THE NEW SOLVE'S OWN MATCHED POINTS AGAINST THE LOCKED TWIN (no depth model in it: where the twin was seen well, the twin's distance from the new camera over the matched point's; 1 = the new walk's solved points lie on the twin): "
              f"{int(g_.sum()):,} frames with 10 such points or more; one in twenty under / a quarter / the middle / three quarters / one in twenty over: " + " / ".join(f"{np.percentile(e_, p_):.3f}" for p_ in (5, 25, 50, 75, 95))
              + (f". The frame's kept depth over the matched point's, the same way: " + " / ".join(f"{np.percentile(f_, p_):.3f}" for p_ in (5, 25, 50, 75, 95)) if len(f_) >= 20 else "")
              + ". Two minutes at a time (from; frames; the middle): " + "; ".join(bits2) + ".", flush=True)
    R_ = np.array(rows)
    why = R_[:, 4].astype(int)
    use = np.flatnonzero(why == 3)
    told = why > 0
    print(f"    THE NEW FRAMES AGAINST THE LOCKED TWIN ({N:,} frames with a depth; the twin {len(L):,} points{', ' + format(out.get('rubbed_out', 0), ',') + ' rubbed out' if erased_cm else ''}): "
          f"{int((why == 0).sum()):,} see too little of what was seen well to be told right from wrong (left out); of the {int(told.sum()):,} others, set to the twin by one number ({np.median(R_[told, 1]) if told.any() else 1:.3f} in the middle), "
          f"what is left between the frame's depth and the twin's is {100 * np.median(R_[told, 2]) if told.any() else 0:.1f}% in the middle ({100 * np.percentile(R_[told, 2], 90) if told.any() else 0:.1f}% on nine in ten); "
          f"{int((why == 1).sum()):,} DISAGREE with the twin (the one number over 4% from 1, or over 5% left: left out); {int((why == 2).sum()):,} agree and show nothing new (under 0.2% of their cells may add: not fused); {len(use):,} agree and show something new: fused. "
          f"Of those, the share of a frame's cells not seen well: {100 * np.median(R_[use, 3]) if len(use) else 0:.0f}% in the middle.", flush=True)
    out.update(frames=int(N), untold=int((why == 0).sum()), disagree=int((why == 1).sum()), nothing_new=int((why == 2).sum()), fused=int(len(use)))
    # WHERE AND HOW THE FRAMES DISAGREE (2026-12-22: of the second capture's 4,712 frames that could be told, 2,759
    # disagreed, and the one number stood at 0.969 in the middle where another day's 504 frames stood at 1.003):
    # the one number's spread, which of the two bars a frame fell at, and the same two minutes of the walk at a time.
    if told.sum() >= 20:
        on_, lf_ = R_[told, 1], R_[told, 2]
        big_, lft_ = np.abs(np.log(on_)) > 0.04, lf_ > 0.05
        say_ = (f"    HOW THE NEW FRAMES DISAGREE: the one number, one frame in twenty under / a quarter / the middle / three quarters / one in twenty over: "
                + " / ".join(f"{np.percentile(on_, p_):.3f}" for p_ in (5, 25, 50, 75, 95)) + f"; under 0.96: {100 * (on_ < 0.96).mean():.0f}%, over 1.04: {100 * (on_ > 1.04).mean():.0f}%. "
                f"Left out by the one number alone {int((big_ & ~lft_).sum()):,}, by what is left alone {int((~big_ & lft_).sum()):,}, by both {int((big_ & lft_).sum()):,}. Two minutes of the new walk at a time (from; frames told; the one number in the middle; the share that agree): ")
        tt_ = tms - tms.min()
        bits = []
        for t_ in np.arange(0, tt_.max() + 1, 120.0):
            m_ = told & (tt_ >= t_) & (tt_ < t_ + 120)
            if m_.sum() >= 5:
                bits.append(f"{int(t_ // 60)}:00 {int(m_.sum())} {np.median(R_[m_, 1]):.3f} {100 * (why[m_] >= 2).mean():.0f}%")
        print(say_ + "; ".join(bits) + ".", flush=True)
    # WHY THE GROUND COMES OUT IN LAYERS (the three heights a frame from fill_frames' first pass: the solver's cameras)
    try:
        G_ = more["ground"]
        IN_ = 39.37
        q3 = lambda a_: " / ".join(f"{np.percentile(np.abs(a_), p_) * IN_:.1f}" for p_ in (50, 80, 95))
        fd_, fp_, fb_ = np.isfinite(G_["depth"]), np.isfinite(G_["place"]), np.isfinite(G_["both"])
        fs_ = np.isfinite(G_["across"])
        if fd_.sum() >= 20:
            line = (f"    WHY THE GROUND COMES OUT IN LAYERS, a frame at a time, as heights on ground (in; the middle frame / four in five / nineteen in twenty). "
                    f"THE DEPTH ALONE (the frame's depth against the solver's own matched point at the same pixel; where the camera stands is not in it): {int(fd_.sum()):,} frames with 5 such points or more ({int(np.median(G_['points'][fd_]))} in the middle); a frame's ground stands off the solver's points by {q3(G_['depth'][fd_])}, "
                    f"higher than them in {100 * (G_['depth'][fd_] > 0).mean():.0f}% of frames (the middle {np.median(G_['depth'][fd_]) * IN_:+.1f})")
            if fs_.sum() >= 20:
                line += f"; and WITHIN one frame, from one part of its ground to another (a tenth to nine tenths of its points): {q3(G_['across'][fs_])}"
            line += ". "
            if fp_.sum() >= 20:
                line += (f"THE CAMERA'S PLACE ALONE (the solver's own matched points on ground against the locked ground there; no depth model in it): {int(fp_.sum()):,} frames; off by {q3(G_['place'][fp_])}, higher in {100 * (G_['place'][fp_] > 0).mean():.0f}% (the middle {np.median(G_['place'][fp_]) * IN_:+.1f}). ")
            if fb_.sum() >= 20:
                line += f"BOTH (the frame's depth against the locked ground, before it is set to the twin): {int(fb_.sum()):,} frames; off by {q3(G_['both'][fb_])}. "
            tt3 = tms - tms.min(); bits3 = []
            for t_ in np.arange(0, tt3.max() + 1, 120.0):
                m_ = (tt3 >= t_) & (tt3 < t_ + 120)
                a_, b_ = m_ & fd_, m_ & fp_
                if a_.sum() >= 5:
                    bits3.append(f"{int(t_ // 60)}:00 {np.median(np.abs(G_['depth'][a_])) * IN_:.1f}" + (f" {np.median(np.abs(G_['place'][b_])) * IN_:.1f}" if b_.sum() >= 5 else " -"))
            print(line + "Two minutes at a time (from; the depth alone; the place alone): " + "; ".join(bits3) + ".", flush=True)
    except Exception as e:
        print(f"    (why the ground comes out in layers could not be said: {type(e).__name__}: {str(e)[:160]})", flush=True)
    # FRAMES CARRIED BY THE APP'S OWN MOTION where the video solver went wrong (bridge_by_app; the owner, 2026-12-22).
    # The anchors: the frames the solver placed that AGREE WITH THE LOCKED TWIN (the twin is the judge, and it is
    # not this walk's). Every other frame with a depth and an anchor within a minute takes its camera from the app's
    # motion between the anchors, and is then put to the same question as any frame: does its depth agree with the
    # twin? Only those that do are fused, and what they draw is told apart (a point's "bridged" share).
    carried = np.zeros(N, bool)
    bp_ = f"{ROOT}/{tag}/app-poses.json"
    if os.path.exists(bp_) and len(nms) == N and (why >= 2).sum() >= 20:
        try:
            ap_ = json.load(open(bp_))["frames"]
            appok = np.array([x in ap_ for x in nms])
            A_ = np.array([ap_[x] if x in ap_ else [0.0] * 12 for x in nms], np.float64)
            appP, appR = A_[:, :3], A_[:, 3:].reshape(-1, 3, 3)
            anchor = why >= 2
            # tried first where the answer is known: the anchors of every other ten seconds, carried from the rest
            hide = anchor & ((np.floor((tms - tms.min()) / 10.0).astype(int) % 2) == 1)
            Mt_, dt_, gt_ = bridge_by_app(Ms, anchor & ~hide, appP, appR, appok, tms, reach=60.0)
            kk = hide & dt_
            if kk.sum() >= 20:
                ep_ = np.linalg.norm(Mt_[kk, :3, 3] - Ms[kk, :3, 3], axis=1) * 39.37
                ea_ = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", Mt_[kk, :3, :3], np.asarray(Ms, np.float64)[kk, :3, :3]) - 1) / 2, -1, 1)))
                eu_ = np.abs(Mt_[kk, 1, 3] - np.asarray(Ms, np.float64)[kk, 1, 3]) * 39.37
                print(f"    THE CARRIED CAMERA'S HEIGHT, on the same frames whose place is known: off by {np.median(eu_):.1f} in in the middle, {np.percentile(eu_, 80):.1f} on four in five, {np.percentile(eu_, 95):.1f} on nineteen in twenty (a camera an inch high draws its ground an inch high).", flush=True)
                print(f"    THE APP'S MOTION AS A BRIDGE, tried on frames whose place is known (the frames that agree with the twin, every other ten seconds of them hidden and carried from the rest; {int(kk.sum()):,} frames): from where the solver put them {np.median(ep_):.1f} in in the middle, {np.percentile(ep_, 90):.1f} on nine in ten, {np.percentile(ep_, 99):.1f} at the worst hundredth; turned {np.median(ea_):.2f} deg from it in the middle, {np.percentile(ea_, 90):.2f} on nine in ten.", flush=True)
            # (a frame may be carried from an anchor up to TWO minutes off: 2026-12-22, the owner, of the part of the lot
            # only the second capture walked: "There was also a section of area that I walked in that area that still
            # has no points at all, even at ground level"; 123 frames the twin cannot judge stood over a minute from
            # any frame that agrees with it. A frame the twin can judge is still judged.)
            Ms2, did, gap_ = bridge_by_app(Ms, anchor, appP, appR, appok, tms, reach=120.0)
            if did.sum() >= 5:
                Ms0_ = Ms_solver
                mv_ = np.linalg.norm(Ms2[did, :3, 3] - Ms0_[did, :3, 3], axis=1) * 39.37
                # THE FRAMES THE TWIN CANNOT JUDGE (they look at what the locked walk did not see) are let in on a
                # second witness of their camera: where the solver's camera and the carried one agree (6 in and 2
                # deg; the bridge itself is good to 2.4 in and 0.8 deg in the middle where the answer is known),
                # the solver's is kept; where they do not, the carried one is used and what it draws is marked.
                tu_ = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", Ms2[:, :3, :3], Ms0_[:, :3, :3]) - 1) / 2, -1, 1)))
                mvall_ = np.linalg.norm(Ms2[:, :3, 3] - Ms0_[:, :3, 3], axis=1)
                unt_ = did & (why == 0)
                vch_ = did.copy()
                same_ = did & (mvall_ < 0.15) & (tu_ < 2.0)
                if not mend_places:
                    Ms2[same_] = Ms0_[same_]          # where the two cameras agree, the solver's is kept (as in fill9, whose poles the owner found right)
                # (where the two agree the frame is not marked as carried; its camera is the carried one all the same,
                # which holds the mending of the anchors either side, and is mended again itself where the twin is seen)
                held2, masks2, rows2 = fill_frames(Raw(), Ks, Ms2, L, seenL, far=far, times=tms, trust=unt_, vouched=vch_, refine=mend_places)
                Ms2 = fill_frames.more["c2w"]
                same_dis = same_ & (why == 1); same_ = same_ & unt_
                R2_ = np.array(rows2); why2 = R2_[:, 4].astype(int)
                print(f"    FRAMES THE TWIN CANNOT JUDGE, let in on a second witness of their camera: {int(unt_.sum()):,} of the {int((why == 0).sum()):,} stand within two minutes of a frame that agrees with the twin; the solver's camera and the carried one agree (6 in, 2 deg) for {int(same_.sum()):,} (the solver's kept), not for {int((unt_ & ~same_).sum()):,} (the carried one used; apart {np.median(mvall_[unt_ & ~same_]) * 39.37 if (unt_ & ~same_).any() else 0:.0f} in in the middle); "
                      f"{int((unt_ & (why2 == 3)).sum()):,} of them show something and are fused.", flush=True)
                print(f"    FRAMES THAT DISAGREED WITH THE TWIN, their camera vouched for by the app's motion (the one number may then stand 15% from 1, the depth's own size being what is off; what is left after it as before): of {int((why == 1).sum()):,}, {int((vch_ & (why == 1)).sum()):,} stand within a minute of a frame that agrees; the solver's camera and the carried one agree for {int(same_dis.sum()):,} (the solver's kept); "
                      f"now agree {int((vch_ & (why == 1) & (why2 >= 2)).sum()):,} ({int((same_dis & (why2 >= 2)).sum()):,} with the solver's camera, {int((vch_ & ~same_dis & (why == 1) & (why2 >= 2)).sum()):,} with the carried one), still disagree {int((vch_ & (why == 1) & (why2 == 1)).sum()):,}.", flush=True)
                did = did & ~same_ & ~same_dis
                bins_ = []
                for lo_, hi_ in ((0, 5), (5, 20), (20, 60), (60, 120.01)):
                    m_ = did & (gap_ >= lo_) & (gap_ < hi_)
                    if m_.sum():
                        bins_.append(f"{lo_}-{int(hi_)} s from an anchor: {int(m_.sum()):,} frames, could be told {int((why2[m_] > 0).sum()):,}, agree {int((why2[m_] >= 2).sum()):,}")
                print(f"    FRAMES CARRIED BY THE APP'S MOTION: {int(did.sum()):,} frames that did not agree with the twin or could not be told (of them {int((did & (why == 1)).sum()):,} disagreed) and stand within a minute of a frame that agrees; moved from where the solver had them {np.median(mv_):.0f} in in the middle, {np.percentile(mv_, 90):.0f} on nine in ten. "
                      f"Put to the twin again with the carried camera, of the {int((did & (why == 1)).sum()):,} that disagreed: {int((did & (why == 1) & (why2 >= 2)).sum()):,} now AGREE ({int((did & (why == 1) & (why2 == 3)).sum()):,} show something new and are fused), {int((did & (why == 1) & (why2 == 1)).sum()):,} still disagree, {int((did & (why == 1) & (why2 == 0)).sum()):,} cannot be told. (The counts by distance below take in the frames the twin cannot judge that were let in.) " + "; ".join(bins_) + ".", flush=True)
                carried = did & (why2 == 3)
                held, masks, rows, more, R_, why = held2, masks2, rows2, fill_frames.more, R2_, why2
                Ms = np.asarray(Ms2, np.float32) if np.asarray(Ms).dtype == np.float32 else Ms2
                use = np.flatnonzero(why == 3)
                out.update(carried_tried=int(did.sum()), carried_agree=int((did & (why2 >= 2)).sum()), carried_fused=int(carried.sum()), fused=int(len(use)), disagree=int((why == 1).sum()), untold=int((why == 0).sum()), nothing_new=int((why == 2).sum()))
        except Exception as e:
            print(f"    (the app's motion was not used: {type(e).__name__}: {str(e)[:200]})", flush=True)
    lk = {k_: np.zeros(0) for k_ in ("frames", "passes", "spread", "marked", "flagged")}
    # WHAT THE NEW WALK SAYS OF THE LOCKED POINTS THEMSELVES: confirmed, or seen through
    vt = more.get("votes")
    if vt is not None and len(L):
        wellL = seenL >= 2.0
        lookd = (vt["through"].astype(np.int32) + vt["confirm"]) > 0
        nw = max(1, int((wellL & lookd).sum()))
        print(f"    THE LOCKED POINTS UNDER THE NEW WALK'S EYE (frames that agree with the twin as a whole): of {int(wellL.sum()):,} locked points seen well, {int((wellL & lookd).sum()):,} were looked at; of those, CONFIRMED (the new depth lands on the point) by 3 frames or more {100 * (wellL & (vt['confirm'] >= 3)).sum() / nw:.0f}%, on 2 passes or more {100 * (wellL & (vt['confirm_passes'] >= 2)).sum() / nw:.0f}%; "
              f"SEEN THROUGH (everything round where it falls 10 in or 6% farther) by 3 frames or more {100 * (wellL & (vt['through'] >= 3)).sum() / nw:.1f}%, by 16 or more on 2 passes or more {100 * (wellL & (vt['through'] >= 16) & (vt['through_passes'] >= 2)).sum() / nw:.2f}%. (Thin things, limbs and twigs, are seen through by any frame: the count alone takes nothing.)", flush=True)
        ov = np.flatnonzero(vt["through"] >= 3)
        oo = np.zeros(len(ov), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("through", "u1"), ("tpasses", "u1"), ("confirm", "u1"), ("cpasses", "u1")])
        oo["x"], oo["y"], oo["z"] = L[ov, 0], L[ov, 1], L[ov, 2]
        oo["through"] = np.clip(vt["through"][ov], 0, 255); oo["tpasses"] = vt["through_passes"][ov]; oo["confirm"] = np.clip(vt["confirm"][ov], 0, 255); oo["cpasses"] = vt["confirm_passes"][ov]
        with open(f"{ROOT}/{tag}/out/dense-over.ply", "wb") as f:
            f.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar through\nproperty uchar tpasses\nproperty uchar confirm\nproperty uchar cpasses\nend_header\n" % len(oo)).encode())
            f.write(oo.tobytes())
        out.update(locked_looked_at=int(lookd.sum()), locked_seen_through=int(len(ov)))
    if len(use) < 3:
        P, C = np.zeros((0, 3), np.float32), np.zeros((0, 3), np.uint8); seen = opn = np.zeros(0)
    else:
        class Sky:
            def __getitem__(self, i):
                return well_inside(sky[use[i]]) if sky[use[i]].any() else None
        dep = np.stack([held[i] for i in use]); msk = np.stack([masks[i] for i in use])
        P, C, o2 = tsdf_fuse(dep, Ks[use], Ms[use], np.stack([np.asarray(img[i]) for i in use]), Sky(), msk, far=far, voxel=voxel, front=band, back=band, grow=(band / 4, band / 4), wmin=0.3, say=lambda x: print(x, flush=True), times=tms[use], marks=[more["marks"][i] for i in use], flags=carried[use])
        out.update(field=o2)
        ex = getattr(tsdf_fuse, "last", None)
        if len(P):
            qv = np.floor(P / voxel).astype(np.int64); qv -= qv.min(0)
            key = (qv[:, 0] * (qv[:, 1].max() + 1) + qv[:, 1]) * (qv[:, 2].max() + 1) + qv[:, 2]
            o_ = np.lexsort((-ex["seen"], key))
            k = o_[np.r_[True, key[o_][1:] != key[o_][:-1]]]
            P, C, seen, opn = P[k], C[k], ex["seen"][k], ex["open"][k]
            lk = {k_: ex[k_][k] for k_ in lk}
        else:
            seen = opn = np.zeros(0)
    o = np.zeros(len(P), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1"), ("seen", "u1"), ("open", "u1"), ("frames", "u1"), ("passes", "u1"), ("spread", "u1"), ("marked", "u1"), ("bridged", "u1")])
    if len(P) and len(lk["frames"]) == len(P):
        o["frames"] = np.clip(lk["frames"], 0, 255); o["passes"] = np.clip(lk["passes"], 0, 255); o["spread"] = np.clip(np.round(lk["spread"]), 0, 180); o["marked"] = np.clip(np.round(100 * lk["marked"]), 0, 100)
        o["bridged"] = np.clip(np.round(100 * lk["flagged"]), 0, 100)
        if carried.any():
            print(f"    DRAWN MOSTLY BY FRAMES THE APP'S MOTION CARRIED (half or more of the frames that drew the point): {int((lk['flagged'] >= 0.5).sum()):,} of {len(P):,} points.", flush=True)
        print(f"    BEFORE A SURFACE SEEN WELL, not standing 2 ft clear of it (half or more of the frames that drew the point drew it from such cells): {int((lk['marked'] >= 0.5).sum()):,} of {len(P):,} points; these are asked for a very good look.", flush=True)
        fr_, pa_, sp_ = lk["frames"], lk["passes"], lk["spread"]
        print(f"    HOW GOOD A LOOK THE NEW POINTS GOT: frames that drew a point {np.percentile(fr_, 10):.0f} / {np.median(fr_):.0f} / {np.percentile(fr_, 90):.0f} (one in ten under, the middle, one in ten over); seen on 2 passes or more (30 s apart) {100 * (pa_ >= 2).mean():.0f}%, on 3 or more {100 * (pa_ >= 3).mean():.0f}%; "
              f"the spread of the angles it was seen from {np.percentile(sp_, 10):.0f} / {np.median(sp_):.0f} / {np.percentile(sp_, 90):.0f} deg; over 40 deg {100 * (sp_ > 40).mean():.0f}%.", flush=True)
    for i, nm in enumerate(("x", "y", "z")):
        o[nm] = P[:, i] if len(P) else []
    for i, nm in enumerate(("red", "green", "blue")):
        o[nm] = C[:, i] if len(P) else []
    o["seen"] = np.clip(np.round(seen * 10), 0, 255); o["open"] = np.clip(np.round(opn * 100), 0, 100)
    with open(f"{ROOT}/{tag}/out/dense-fill.ply", "wb") as f:
        f.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nproperty uchar seen\nproperty uchar open\nproperty uchar frames\nproperty uchar passes\nproperty uchar spread\nproperty uchar marked\nproperty uchar bridged\nend_header\n" % len(o)).encode())
        f.write(o.tobytes())
    vol.commit()
    out.update(new_points=int(len(P)), seconds=round(time.time() - t0))
    print(f"    WHAT THE NEW WALK WOULD ADD (before the bars are set): {len(P):,} points (one a {voxel * 39.37:.1f} in box, a weight of 0.3 or more); {out['seconds']} s.", flush=True)
    return out


@app.function(image=base, gpu=GPU, volumes={ROOT: vol}, timeout=2 * 60 * 60, cpu=4.0, memory=49152)
def refuse(tag: str, kind: str = "tsdf", far: float = 20.0, voxel: float = 0.03, poses: str = "", local: bool = True, band: float = 0.08) -> dict:
    """The depth pictures da3() kept for this solve, fused again as one signed-distance field (tsdf_fuse). `kind`:
    "tsdf" every cell with a depth may put a surface; "tsdf-kept" only the cells fuse() kept (agreed with by other
    frames), every cell still saying where the air is open. -> counts; the cloud in out/dense-<kind>.ply.
    Boxes of 1.2 in (2026-12-20: at 1.6 in the whole walk came to 1.4 million points where fuse() gives 2.8 million
    at 1.2 in, and the owner is judging fine things)."""
    import numpy as np
    t0 = time.time()
    vol.reload()
    sd = f"{ROOT}/{tag}/out/store"
    if not os.path.exists(f"{sd}/depth_mm.npy"):
        raise RuntimeError("no depth pictures are kept for this solve: draw them first (dense: da3)")
    dmm = np.load(f"{sd}/depth_mm.npy", mmap_mode="r")
    N, H, W = dmm.shape
    Ks, Ms, img = np.load(f"{sd}/K.npy"), np.load(f"{sd}/c2w.npy"), np.load(f"{sd}/img.npy", mmap_mode="r")
    sky = np.unpackbits(np.load(f"{sd}/sky.npy"), axis=-1)[..., :W].astype(bool)
    kept = np.unpackbits(np.load(f"{sd}/kept.npy"), axis=-1)[..., :W].astype(bool) if kind == "tsdf-kept" else None

    # each frame's depth held to the video's matched points place by place (held_locally): which frame is which is
    # read from the store, or (a store kept before names were) told by the cameras the workflow gives again
    obs_of, K0, spoke = [None] * N, None, [0, 0]
    try:
        names, unit = [], None
        if os.path.exists(f"{sd}/about.json"):
            ab = json.load(open(f"{sd}/about.json")); names, K0, unit = ab.get("names") or [], np.array(ab["K"]), ab["unit"]
        if local and poses and (len(names) != N or K0 is None):
            pj = json.loads(poses)
            cam = pj["camera"]; K0 = np.array([[cam["fx"], 0, cam["cx"]], [0, cam["fy"], cam["cy"]], [0, 0, 1.0]]); unit = float(pj.get("unitM") or 1.0)
            pc = np.array([f["c2w"] for f in pj["frames"]]).reshape(-1, 4, 4)[:, :3, 3]
            from_ = {tuple(np.round(c, 4)): f["name"] for c, f in zip(pc, pj["frames"])}
            names = [from_.get(tuple(np.round(Ms[i][:3, 3], 4)), "") for i in range(N)]
        if local and len(names) == N and K0 is not None:
            best = f"{ROOT}/{tag}/sparse/0"
            try:
                best = open(f"{ROOT}/{tag}/best.txt").read().strip() or best
            except Exception:
                pass
            sp = read_sparse(best, unit)
            obs_of = [sp.get(nm) for nm in names]
            print(f"    the solve's matched points, frame by frame: {sum(o is not None for o in obs_of):,} of {N:,} frames told which they are; {sum(len(o[0]) for o in obs_of if o is not None):,} sightings", flush=True)
    except Exception as ex:
        print(f"    (the frames could not be held place by place: {type(ex).__name__}: {str(ex)[:200]})", flush=True)

    class Depth:                       # metres, a frame at a time
        shape = (N, H, W)

        def __getitem__(self, i):
            d = np.asarray(dmm[i], np.float32) / 1000.0
            if obs_of[i] is not None:
                d, n_ = held_locally(d, Ks[i], K0, obs_of[i])
                spoke[0] += 1 if n_ else 0; spoke[1] += n_
            return d

    class Sky:                         # sky well inside the sky only, as fuse() takes it
        def __getitem__(self, i):
            return well_inside(sky[i]) if sky[i].any() else None
    print(f"    the depth pictures kept: {N:,} frames of {W}x{H}; fused as {kind}", flush=True)
    print(f"    the cut-off before and behind a surface: {band * 39.37:.1f} in, or {100 * band / 4:.0f}% of the frame's distance where that is more", flush=True)
    P, C, out = tsdf_fuse(Depth(), Ks, Ms, img, Sky(), kept, far=far, voxel=voxel, front=band, back=band, grow=(band / 4, band / 4), say=lambda x: print(x, flush=True))
    out["band_in"] = round(band * 39.37, 1)
    # one point a box, as the other clouds are
    if len(P):
        q = np.floor(P / voxel).astype(np.int64); q -= q.min(0)
        key = (q[:, 0] * (q[:, 1].max() + 1) + q[:, 1]) * (q[:, 2].max() + 1) + q[:, 2]
        # of the points in one box, the best seen is kept
        ex = getattr(tsdf_fuse, "last", None)
        o_ = np.lexsort((-ex["seen"], key)) if ex is not None else np.argsort(key, kind="stable")
        k = o_[np.r_[True, key[o_][1:] != key[o_][:-1]]]
        P, C = P[k], C[k]
        seen, opn = (ex["seen"][k], ex["open"][k]) if ex is not None else (np.zeros(len(k)), np.zeros(len(k)))
    else:
        seen = opn = np.zeros(0)
    o = np.zeros(len(P), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1"), ("seen", "u1"), ("open", "u1")])
    for i, nm in enumerate(("x", "y", "z")):
        o[nm] = P[:, i]
    for i, nm in enumerate(("red", "green", "blue")):
        o[nm] = C[:, i]
    o["seen"] = np.clip(np.round(seen * 10), 0, 255)          # tenths of a frame at 5 ft (a weight of 1 is three frames at 10 ft)
    o["open"] = np.clip(np.round(opn * 100), 0, 100)          # per cent
    with open(f"{ROOT}/{tag}/out/dense-{kind}.ply", "wb") as f:
        f.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nproperty uchar seen\nproperty uchar open\nend_header\n" % len(o)).encode())
        f.write(o.tobytes())
    vol.commit()
    out.update(kind=kind, frames=int(N), cubes=int(len(P)), seconds=round(time.time() - t0), held_locally_frames=spoke[0] // 2, held_locally_points_a_frame=round(spoke[1] / max(1, spoke[0])))
    print(f"    HELD TO THE VIDEO'S MATCHED POINTS PLACE BY PLACE: {spoke[0] // 2:,} of {N:,} frames, {round(spoke[1] / max(1, spoke[0])):,} matched points a frame in the middle of it all.", flush=True)
    print(f"    THE DEPTH FUSED AS ONE FIELD ({kind}): {out['blocks']:,} blocks, {out.get('boxes_with_weight', 0):,} boxes holding weight; a frame said 'surface near here' of a box {out.get('said_surface', 0):,} times and 'open air' {out.get('said_open_air', 0):,} times; "
          f"{out.get('points', 0):,} crossings, {len(P):,} points (one a {voxel * 39.37:.1f} in box); {out['seconds']} s.", flush=True)
    return out


@app.function(image=base, volumes={ROOT: vol}, timeout=600)
def fetch(tag: str, name: str, keep: str = "", again: bool = False) -> bytes:
    """The dense cloud drawn under a solve. `keep`: a second name it is kept under on the volume, so the next drawing
    under the same solve (another size of picture, another rule) does not write over it. `again`: nothing was drawn
    this time; what was kept under that name before is read (failing it, the last drawing)."""
    import shutil
    vol.reload()
    d = f"{ROOT}/{tag}/out"
    if again and keep and os.path.exists(f"{d}/{keep}"):
        return open(f"{d}/{keep}", "rb").read()
    if keep and keep != name:
        shutil.copyfile(f"{d}/{name}", f"{d}/{keep}")
        vol.commit()
    return open(f"{d}/{name}", "rb").read()


@app.function(image=base, gpu=GPU, volumes={ROOT: vol, "/w": weights}, timeout=2 * 60 * 60, cpu=4.0, memory=16384)
def things(tag: str, score: float = 0.5, grow: int = 16, far: int = 120) -> dict:
    """WHAT CAN MOVE, FOUND IN THE FRAMES (2026-12-19, the owner: "there may have been a car that changed position...
    showed up partway through the recording, or left"; SCAN-PLAN 204: every stretch the solve misplaced sits 9-13 ft
    off and is well tied to other passes). A solve takes the world as still: a car matched between two passes that
    it moved between ties the frames that see it to where it was. A detector of everyday things (torchvision's
    Mask R-CNN on COCO) marks people and vehicles in every frame; the marks, grown by `grow` px, are written as
    masks beside the frames (masks/<frame>.png, black where no feature is to be taken: COLMAP's own form), and are
    held against the solve already made: of each frame's solved points, how many sit on such a thing, and of those
    TIED TO ANOTHER PASS (also seen by a frame more than `far` frames away), how many. Counts only in the log."""
    import struct
    import numpy as np
    import torch
    import torchvision
    from PIL import Image
    t0 = time.time()
    d = f"{ROOT}/{tag}"
    fr, mk = f"{d}/frames", f"{d}/masks"
    import shutil
    shutil.rmtree(mk, ignore_errors=True); os.makedirs(mk)
    names = sorted(x for x in os.listdir(fr) if x.endswith(".jpg"))
    model = torchvision.models.detection.maskrcnn_resnet50_fpn_v2(weights="DEFAULT").eval().cuda()
    weights.commit()
    # dog and cat (the owner, 2026-12-20: "my dog is always outside with me when I'm doing my walks. I go through great
    # effort to keep the dog out of frame, but it does happen now and then for brief moments")
    KIND = {1: "person", 2: "bicycle", 3: "car", 4: "motorcycle", 6: "bus", 8: "truck", 17: "cat", 18: "dog"}
    seen = {k: 0 for k in KIND.values()}
    area = np.zeros(len(names), np.float32)
    marks = {}
    with torch.no_grad():
        for b in range(0, len(names), 8):
            ims = [torch.from_numpy(np.asarray(Image.open(os.path.join(fr, n)).convert("RGB")).copy()).permute(2, 0, 1).float().div(255).cuda() for n in names[b:b + 8]]
            for q, r in enumerate(model(ims)):
                keep = [i for i in range(len(r["labels"])) if int(r["labels"][i]) in KIND and float(r["scores"][i]) >= score]
                if not keep:
                    continue
                for k in {KIND[int(r["labels"][i])] for i in keep}:
                    seen[k] += 1
                m = (r["masks"][keep, 0] > 0.5).any(0).float()[None, None]
                m = torch.nn.functional.max_pool2d(m, 2 * grow + 1, 1, grow)[0, 0] > 0
                area[b + q] = float(m.float().mean())
                mm = m.cpu().numpy()
                marks[names[b + q]] = mm
                Image.fromarray(np.where(mm, 0, 255).astype(np.uint8)).save(os.path.join(mk, names[b + q] + ".png"))
            if b % 800 == 0:
                print(f"    {b:,} of {len(names):,} frames looked at ({time.time() - t0:.0f} s)", flush=True)
    vol.commit()
    out = {"frames": len(names), "frames_with_something": int((area > 0).sum()), "by_kind": seen, "picture_share_where_any": round(float(area[area > 0].mean()), 3) if (area > 0).any() else 0.0}
    print(f"    WHAT CAN MOVE: in {out['frames_with_something']:,} of {len(names):,} frames (frames with each kind: " + ", ".join(f"{k} {v:,}" for k, v in seen.items() if v) + f"); where there is any it covers {100 * out['picture_share_where_any']:.0f}% of the picture in the middle of cases, grown by {grow} px.", flush=True)
    # AGAINST THE SOLVE ALREADY MADE
    try:
        best = open(f"{d}/best.txt").read().strip()
        bb = open(os.path.join(best, "images.bin"), "rb").read()
        m = struct.unpack_from("<Q", bb, 0)[0]
        o = 8
        two = np.dtype([("x", "<f8"), ("y", "<f8"), ("id", "<i8")])
        F = []
        for _ in range(m):
            o += 64
            e = bb.index(b"\0", o); name = os.path.basename(bb[o:e].decode()); o = e + 1
            c = struct.unpack_from("<Q", bb, o)[0]; o += 8
            pt = np.frombuffer(bb, two, count=c, offset=o); o += 24 * c
            pt = pt[pt["id"] >= 0]
            F.append((int(name[1:7]), name, pt["x"].copy(), pt["y"].copy(), pt["id"].copy()))
        F.sort(key=lambda f: f[0])
        every = np.unique(np.concatenate([f[4] for f in F]))
        lo = np.full(len(every), 1 << 60, np.int64); hi = np.zeros(len(every), np.int64)
        for i, _, _, _, ids in F:
            j = np.searchsorted(every, ids)
            np.minimum.at(lo, j, i); np.maximum.at(hi, j, i)
        idx = np.array([f[0] for f in F]); n = np.zeros(len(F), int); nv = np.zeros(len(F), int); ft = np.zeros(len(F), int); fv = np.zeros(len(F), int)
        for q, (i, name, x, y, ids) in enumerate(F):
            j = np.searchsorted(every, ids)
            tied = (hi[j] - i > far) | (i - lo[j] > far)
            n[q] = len(ids); ft[q] = int(tied.sum())
            mm = marks.get(name)
            if mm is not None and len(ids):
                on = mm[np.clip(y.astype(int), 0, mm.shape[0] - 1), np.clip(x.astype(int), 0, mm.shape[1] - 1)]
                nv[q] = int(on.sum()); fv[q] = int((on & tied).sum())
        fps = float(open(f"{d}/fps.txt").read()) if os.path.exists(f"{d}/fps.txt") else 4.0
        t = (idx - 1) / fps
        out["solved_points_on_them"] = round(float(nv.sum() / max(1, n.sum())), 4)
        out["tied_points_on_them"] = round(float(fv.sum() / max(1, ft.sum())), 4)
        print(f"    AGAINST THE SOLVE: of all the solved points the frames see, {100 * out['solved_points_on_them']:.1f}% sit on something that can move; of those tied to another pass (also seen more than {far / fps:.0f} s away), {100 * out['tied_points_on_them']:.1f}%.", flush=True)
        rows = []
        for a in np.arange(0, t.max() + 1, 10.0):
            w = (t >= a) & (t < a + 10)
            if w.sum() >= 5 and (nv[w].sum() >= 0.05 * max(1, n[w].sum()) or fv[w].sum() >= 0.05 * max(1, ft[w].sum())):
                rows.append(f"{int(a // 60)}:{int(a % 60):02d} {100 * nv[w].sum() / max(1, n[w].sum()):.0f}%/{100 * fv[w].sum() / max(1, ft[w].sum()):.0f}%")
        out["windows"] = len(rows)
        print("    WHERE IN THE WALK (ten seconds at a time, by the video's clock; the share of the solved points on something that can move / the same of the points tied to another pass; shown where either is 5% or more): " + ("; ".join(rows) if rows else "nowhere") + ".", flush=True)
    except Exception as ex:
        print(f"    (not held against a solve: {type(ex).__name__}: {str(ex)[:200]})", flush=True)
    out["seconds"] = round(time.time() - t0)
    return out


def erased_cm(j) -> bytes:
    """What the owner rubbed out of a view, as the page keeps it (scan/public/reference-erased.js; the same reading as
    video_ref.erased_cm): v 1 {"cm"}, v 2 {"z": gzip of each Int32 triplet less the one before}. -> Int32 triplets, bytes."""
    import base64
    import gzip
    import numpy as np
    if isinstance(j, dict) and isinstance(j.get("z"), str):
        d = np.frombuffer(gzip.decompress(base64.b64decode(j["z"])), "<i4")
        return np.cumsum(d[: len(d) // 3 * 3].reshape(-1, 3).astype(np.int64), axis=0).astype("<i4").tobytes()
    if isinstance(j, dict) and isinstance(j.get("cm"), str):
        return base64.b64decode(j["cm"])
    return b""


@app.local_entrypoint()
def main(tag: str, poses: str, model: str = "mapanything", out: str = "dense", stride: int = 2, chunk: int = 0, far: float = 20.0, limit: int = 0, res: int = 504, keep: str = "", again: int = 0,
         fill_from: str = "", erased: str = ""):
    t0 = time.time()
    if model == "things":
        print("  WHAT CAN MOVE: " + json.dumps(things.remote(tag)))
        return
    if model == "fill":     # another walk (placed into this solve, under `fill_from`) fused only where the locked drawing `keep` was not seen well
        import base64
        if not fill_from or not keep:
            raise SystemExit("fill: the name the new walk was placed under, and the locked drawing's name")
        if again == 2:      # ONLY FETCHED: what an earlier filling fused, as it is (a change to the bars or to the ground's one layer, which are set on the runner, costs no GPU)
            os.makedirs(out, exist_ok=True)
            for nm_, tg_, f_ in (("dense.ply", tag, f"dense-{keep}.ply"), ("fill.ply", fill_from, "dense-fill.ply"), ("over.ply", fill_from, "dense-over.ply")):
                try:
                    with open(os.path.join(out, nm_), "wb") as f:
                        f.write(fetch.remote(tg_, f_))
                except Exception as ex:
                    if nm_ != "over.ply":
                        raise
                    os.remove(os.path.join(out, nm_))
            print(f"  WHAT AN EARLIER FILLING FUSED, fetched as it is (nothing drawn, nothing fused): the locked drawing {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB, what the new walk would add {os.path.getsize(os.path.join(out, 'fill.ply')) / 1e6:.1f} MB.")
            return
        pn = new_poses.remote(fill_from, open(poses).read())
        if again:           # the new walk's depth pictures were drawn and kept before: only fused again (a change to the filling's rules costs minutes, not the depth step)
            r = {"depth": "kept from before"}
            print("  DENSE: the new walk's depth pictures kept from an earlier filling; none drawn.")
        else:
            r = {"depth": da3.remote(fill_from, pn, 1, chunk if 0 < chunk < 99 else 20, far, 0, "depth-anything/DA3NESTED-GIANT-LARGE-1.1", max(280, min(1512, res)))}
            print("  DENSE: " + json.dumps(r["depth"]))
        er = erased_cm(json.load(open(erased))) if erased and os.path.exists(erased) else b""
        r["fill"] = fill.remote(fill_from, tag, keep, er, far, hold=chunk not in (91, 93), twin_was=chunk in (92, 93))      # (dense_chunk 91, 92, 93 with a filling fused again: trials that tell changes apart)
        print("  FILL: " + json.dumps(r["fill"]))
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "dense.ply"), "wb") as f:
            f.write(fetch.remote(tag, f"dense-{keep}.ply"))
        with open(os.path.join(out, "fill.ply"), "wb") as f:
            f.write(fetch.remote(fill_from, "dense-fill.ply"))
        if r["fill"].get("locked_seen_through") is not None:        # the locked points the new walk's frames saw through, with their counts
            with open(os.path.join(out, "over.ply"), "wb") as f:
                f.write(fetch.remote(fill_from, "dense-over.ply"))
        print(f"  ALL OF IT: {round(time.time() - t0)} s; the locked drawing {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB, what the new walk would add {os.path.getsize(os.path.join(out, 'fill.ply')) / 1e6:.1f} MB.")
        return
    kept = f"dense-{keep}.ply" if keep else ""
    if again:            # drawn before under this solve: fetched as it is (the page's file made again, no GPU)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "dense.ply"), "wb") as f:
            f.write(fetch.remote(tag, f"dense-{model}.ply", kept, True))
        print(f"  THE DENSE DEPTH DRAWN BEFORE, fetched again (nothing drawn): dense.ply {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB.")
        return
    if model in ("tsdf", "tsdf-kept"):      # the depth pictures kept by an earlier da3 drawing, fused another way
        # the cut-off of the field, given in mm where the depth model's picture size is given (40 to 300; else 80)
        # (and with the go's size given as 99, the frames are NOT held place by place: to tell the two changes apart)
        r = refuse.remote(tag, model, far, 0.03, open(poses).read() if os.path.exists(poses) else "", chunk != 99, res / 1000.0 if 40 <= res <= 300 else 0.08)
        print("  DENSE: " + json.dumps(r))
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "dense.ply"), "wb") as f:
            f.write(fetch.remote(tag, f"dense-{model}.ply", kept))
        print(f"  ALL OF IT: {round(time.time() - t0)} s; dense.ply {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB.")
        return
    p = open(poses).read()
    if model == "da3":
        r = da3.remote(tag, p, stride, chunk or 20, far, limit, "depth-anything/DA3NESTED-GIANT-LARGE-1.1", max(280, min(1512, res)))
    else:
        r = mapanything.remote(tag, p, stride, chunk or 32, far, limit)
    print("  DENSE: " + json.dumps(r))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "dense.ply"), "wb") as f:
        f.write(fetch.remote(tag, f"dense-{model}.ply", kept))
    r["all_seconds"] = round(time.time() - t0)
    json.dump(r, open(os.path.join(out, "dense.json"), "w"))
    print(f"  ALL OF IT: {r['all_seconds']} s; dense.ply {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB.")
