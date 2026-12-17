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
cameras are GIVEN, so the goes agree with each other by construction: nothing is stitched. Each depth cell becomes a
point (the model's depth, the given camera); a point is kept only where TWO OR MORE FRAMES put one in the same 4 cm
cube (one frame's guess alone is not kept), nearer than `far` metres, and above the model's own low-confidence cut.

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


def _common(tag, poses):
    import numpy as np
    P = json.loads(poses)
    cam = P["camera"]
    K = np.array([[cam["fx"], 0, cam["cx"]], [0, cam["fy"], cam["cy"]], [0, 0, 1.0]])
    fr = f"{ROOT}/{tag}/frames"
    have = set(os.listdir(fr)) if os.path.isdir(fr) else set()
    frames = [f for f in P["frames"] if f["name"] in have]
    c2w = {f["name"]: np.array(f["c2w"], np.float64).reshape(4, 4) for f in frames}
    return K, cam, fr, [f["name"] for f in frames], c2w


@app.function(image=img_ma, gpu=GPU, volumes={ROOT: vol, "/w": weights}, timeout=4 * 60 * 60, cpu=4.0, memory=32768)
def mapanything(tag: str, poses: str, stride: int = 2, chunk: int = 32, far: float = 20.0, limit: int = 0, which: str = "facebook/map-anything") -> dict:
    import inspect
    import numpy as np
    import torch
    from PIL import Image
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    t0 = time.time()
    K, cam, fr, names, c2w = _common(tag, poses)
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
        for i in own:
            p = pred[i - b]
            d = p["depth_z"][0, ..., 0].float().cpu().numpy()
            Kp = p["intrinsics"][0].float().cpu().numpy().astype(np.float64)
            cf = p["conf"][0].float().cpu().numpy() if "conf" in p else None
            mk = p["mask"][0, ..., 0].cpu().numpy().astype(bool) if "mask" in p else np.ones_like(d, bool)
            rgb = (p["img_no_norm"][0].float().cpu().numpy() * (255.0 if float(p["img_no_norm"].max()) <= 1.5 else 1.0)).clip(0, 255).astype(np.uint8)
            d = np.where(mk, d, 0)
            cut = float(np.percentile(cf[mk], 15)) if cf is not None and mk.any() else 0.0
            xyz, col = lift(d, Kp, c2w[use[i]], rgb, cf, cut, far)
            cloud.add_frame(xyz, col)
            done += 1
        if time.time() - said > 60:
            said = time.time()
            print(f"    {done:,} of {len(use):,} frames, {(time.time() - t0) / 60:.0f} min", flush=True)
    os.makedirs(f"{ROOT}/{tag}/out", exist_ok=True)
    cubes, kept = cloud.write(f"{ROOT}/{tag}/out/dense-mapanything.ply")
    out.update(frames=done, cubes=cubes, kept_two_frames=kept, seconds=round(time.time() - t0))
    vol.commit()
    return out


@app.function(image=img_da, gpu=GPU, volumes={ROOT: vol, "/w": weights}, timeout=4 * 60 * 60, cpu=4.0, memory=32768)
def da3(tag: str, poses: str, stride: int = 2, chunk: int = 20, far: float = 20.0, limit: int = 0, which: str = "depth-anything/DA3NESTED-GIANT-LARGE-1.1") -> dict:
    import inspect
    import numpy as np
    import torch
    from PIL import Image
    t0 = time.time()
    K, cam, fr, names, c2w = _common(tag, poses)
    use, goes = plan(names, stride, chunk)
    if limit:
        goes = goes[:limit]
    print(f"    {len(names):,} solved frames on the volume; {len(use):,} used, in {len(goes)} goes of up to {chunk}", flush=True)
    from depth_anything_3.api import DepthAnything3
    model = DepthAnything3.from_pretrained(which).to(device=torch.device("cuda"))
    weights.commit()
    print(f"    the model is loaded: {time.time() - t0:.0f} s", flush=True)
    cloud, done, said = Cloud(), 0, time.time()
    out = {"model": which, "frames": 0, "goes": len(goes)}
    for b, e, own in goes:
        ns = use[b:e]
        ext = np.stack([np.linalg.inv(c2w[n]) for n in ns]).astype(np.float32)      # world to camera, as it asks
        ixt = np.stack([K for _ in ns]).astype(np.float32)
        try:
            with torch.no_grad():
                pred = model.inference(image=[os.path.join(fr, n) for n in ns], extrinsics=ext, intrinsics=ixt, align_to_input_ext_scale=True, infer_gs=False,
                                       ref_view_strategy="middle", process_res=504, process_res_method="upper_bound_resize")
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
        for i in own:
            j = i - b
            c = cf[j] if cf is not None else None
            cut = float(np.percentile(c, 30)) if c is not None else 0.0
            xyz, col = lift(dep[j], Kp[j], c2w[use[i]], imgs[j], c, cut, far)
            cloud.add_frame(xyz, col)
            done += 1
        if time.time() - said > 60:
            said = time.time()
            print(f"    {done:,} of {len(use):,} frames, {(time.time() - t0) / 60:.0f} min", flush=True)
    os.makedirs(f"{ROOT}/{tag}/out", exist_ok=True)
    cubes, kept = cloud.write(f"{ROOT}/{tag}/out/dense-da3.ply")
    out.update(frames=done, cubes=cubes, kept_two_frames=kept, seconds=round(time.time() - t0))
    vol.commit()
    return out


@app.function(image=base, volumes={ROOT: vol}, timeout=600)
def fetch(tag: str, name: str) -> bytes:
    vol.reload()
    return open(f"{ROOT}/{tag}/out/{name}", "rb").read()


@app.local_entrypoint()
def main(tag: str, poses: str, model: str = "mapanything", out: str = "dense", stride: int = 2, chunk: int = 0, far: float = 20.0, limit: int = 0):
    t0 = time.time()
    p = open(poses).read()
    if model == "da3":
        r = da3.remote(tag, p, stride, chunk or 20, far, limit)
    else:
        r = mapanything.remote(tag, p, stride, chunk or 32, far, limit)
    print("  DENSE: " + json.dumps(r))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "dense.ply"), "wb") as f:
        f.write(fetch.remote(tag, f"dense-{model}.ply"))
    r["all_seconds"] = round(time.time() - t0)
    json.dump(r, open(os.path.join(out, "dense.json"), "w"))
    print(f"  ALL OF IT: {r['all_seconds']} s; dense.ply {os.path.getsize(os.path.join(out, 'dense.ply')) / 1e6:.1f} MB.")
