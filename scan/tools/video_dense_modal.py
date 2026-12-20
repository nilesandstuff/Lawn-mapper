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
        e = b.index(b"\0", o); name = os.path.basename(b[o:e].decode()); o = e + 1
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

def fuse(F, far, cloud, step=2, near=3.0, turn=50.0, most=8, need=2, tol=(0.03, 0.015), farther=((8.0, 1), (14.0, 1))):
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
        if time.time() - said > 60:
            said = time.time()
            print(f"    fusing: {i + 1:,} of {n:,} frames", flush=True)
    c = max(1, tally["cells"])
    print(f"    WHICH CELLS WERE KEPT (agreed with by {need} other frames or more, and by more than see through it): {tally['kept']:,} of {tally['cells']:,} cells with a depth within {far:.0f} m ({100 * tally['kept'] / c:.0f}%); "
          f"too few other frames agreed {100 * tally['too_few_agree'] / c:.0f}%; more frames saw through it than agreed {100 * tally['seen_through'] / c:.0f}% (of those, only because a frame showed open sky there: {tally['by_sky']:,} cells, {100 * tally['by_sky'] / c:.1f}%); no other frame stood near {100 * tally['no_other_frame'] / c:.0f}%. Among the too few: agreed with only by frames of its own go {100 * tally['own_go_only'] / c:.1f}%; far off (3 wanted beyond 8 m, 4 beyond 14) and short of that {100 * tally['far_and_too_few'] / c:.1f}%.", flush=True)
    return tally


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
    frames = [f for f in P["frames"] if f["name"] in have]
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
    out["fused"] = fuse(store, far, cloud, step=2 if res <= 600 else 3)
    cubes, kept = cloud.write(f"{ROOT}/{tag}/out/dense-da3.ply", min_frames=1)
    out.update(frames=done, cubes=cubes, seconds=round(time.time() - t0), held=hold.say(), frame_against_frame=across.say(), sky_pct=round(100 * skyc[0] / max(1, skyc[1])))
    vol.commit()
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


@app.local_entrypoint()
def main(tag: str, poses: str, model: str = "mapanything", out: str = "dense", stride: int = 2, chunk: int = 0, far: float = 20.0, limit: int = 0, res: int = 504, keep: str = "", again: int = 0):
    t0 = time.time()
    if model == "things":
        print("  WHAT CAN MOVE: " + json.dumps(things.remote(tag)))
        return
    kept = f"dense-{keep}.ply" if keep else ""
    if again:            # drawn before under this solve: fetched as it is (the page's file made again, no GPU)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "dense.ply"), "wb") as f:
            f.write(fetch.remote(tag, f"dense-{model}.ply", kept, True))
        print(f"  THE DENSE DEPTH DRAWN BEFORE, fetched again (nothing drawn): dense.ply {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB.")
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
