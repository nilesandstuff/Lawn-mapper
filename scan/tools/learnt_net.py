"""
DEPTH FROM SEVERAL PHOTOS WHOSE CAMERAS ARE KNOWN: THE TAUGHT NET OF docs/TWIN-TUNING.md 6.118 (5), ITS LAYERS ALONE (core session, 2027-01-01). BENCH ONLY: learnt_depth.py asks it; no map reads it.

The net is Depth Anything 3 BASE. Its layers are written out here in plain torch, from its own code at the commit in NUM; its weights are plain numbers (safetensors), read by hand and only if their size and sha256 are the
ones below. Nothing of theirs is run: no package of theirs, no script, no download. Float32 on the processor, whatever the processor can.

  weights      the file -> its numbers by name; refused if it is not the very file, or if a name or a shape is another than the six that are known to be missing (they belong to a part that is not copied)
  Net          net(pictures (n, 3, 644, 294), turns and places, lengths) -> how far AHEAD (z) each pixel stands, in a size of the net's own that is near the places' unit and not it; the net's own sureness (1 and up; used in nothing); and the scale its own guess of the cameras asks for (told only: every scale used is the marks')
  cameras      our own 15 lines: what the net is told of a camera (place, turn as four numbers, two fields of view)
  sized        our own 5 lines: how many times as far apart one set of places stands as another

WHAT IS COPIED, AND WHOSE IT IS. Everything in class Net follows, layer for layer, these files of github.com/ByteDance-Seed/Depth-Anything-3 (src/depth_anything_3/model/):
  dualdpt.py, dpt.py, cam_enc.py, cam_dec.py, da3.py, utils/attention.py, utils/block.py, utils/head_utils.py
      Copyright (c) 2025 ByteDance Ltd. and/or its affiliates
  dinov2/vision_transformer.py, dinov2/layers/rope.py, attention.py, block.py, mlp.py, patch_embed.py, layer_scale.py
      Copyright (c) Meta Platforms, Inc. and affiliates.
      (References: https://github.com/facebookresearch/dino/blob/main/vision_transformer.py, https://github.com/rwightman/pytorch-image-models/tree/master/timm/models/vision_transformer.py)
  Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License. You may obtain a copy of the License at
      http://www.apache.org/licenses/LICENSE-2.0
  Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
  License for the specific language governing permissions and limitations under the License. Its own text lies beside this file: learnt_net.LICENSE
CHANGED BY US (the licence asks that it be said): written as plain functions over the file's numbers; the parts for rays and for choosing a first picture left out, with torch.jit.script, and of the part that guesses a camera all but where it stands; what the net is
told of a camera (`cameras`) is NOT copied: the origin of that file of theirs is not clear, so it is written here from what it must say.
"""
import hashlib
import json
import math

import numpy as np

NUM = dict(sha256="e01067dc1659613083d9145a9a2547ccdbe6ccbbf83c4fe7b3e8a4e2bdae78b5", bytes=541518028, commit="3d835ec1a5802d64a8b8b15f817a1ab54809bfe4", name="Depth Anything 3 BASE, Apache-2.0",
           size=(294, 644), mean=(.485, .456, .406), std=(.229, .224, .225))      # px wide and high the net is given; what each colour (0 to 1) has taken off it and is divided by
SIX = tuple(f"head.scratch.output_conv2_aux.{i}.2.{w}" for i in (1, 2, 3) for w in ("bias", "weight"))      # one set of numbers shared by four, kept once: not in the file, and of the part for rays


def wanted():
    """Every name the whole net has at that commit, the parts not copied among them, and its shape"""
    w = {}; d = 768

    def both(k, *s):
        w[k + ".weight"], w[k + ".bias"] = s, (s[0],)

    def block(b, look=0):
        both(b + "attn.qkv", 3 * d, d); both(b + "attn.proj", d, d); both(b + "mlp.fc1", 4 * d, d); both(b + "mlp.fc2", d, 4 * d); w[b + "ls1.gamma"] = w[b + "ls2.gamma"] = (d,); [both(b + n, d) for n in ("norm1", "norm2")]; [both(b + f"attn.{n}_norm", look) for n in "qk" if look]
    p = "backbone.pretrained."; w[p + "cls_token"], w[p + "camera_token"], w[p + "pos_embed"] = (1, 1, d), (1, 2, d), (1, 1370, d); both(p + "patch_embed.proj", d, 3, 14, 14); both(p + "norm", d); [block(f"{p}blocks.{i}.", 64 if i >= 4 else 0) for i in range(12)]
    both("cam_enc.pose_branch.fc1", d // 2, 9); both("cam_enc.pose_branch.fc2", d, d // 2); both("cam_enc.token_norm", d); both("cam_enc.trunk_norm", d); [block(f"cam_enc.trunk.{i}.") for i in range(4)]
    both("cam_dec.backbone.0", 2 * d, 2 * d); both("cam_dec.backbone.2", 2 * d, 2 * d); both("cam_dec.fc_t", 3, 2 * d); both("cam_dec.fc_qvec", 4, 2 * d); both("cam_dec.fc_fov.0", 2, 2 * d)
    both("head.norm", 2 * d); c = (96, 192, 384, 768); [both(f"head.projects.{i}", n, 2 * d, 1, 1) for i, n in enumerate(c)]; both("head.resize_layers.0", 96, 96, 4, 4); both("head.resize_layers.1", 192, 192, 2, 2); both("head.resize_layers.3", 768, 768, 3, 3); s = "head.scratch."
    for i, n in enumerate(c):
        w[f"{s}layer{i + 1}_rn.weight"] = (128, n, 3, 3)
        for a in ("", "_aux"):
            r = f"{s}refinenet{i + 1}{a}."; both(r + "out_conv", 128, 128, 1, 1); [both(f"{r}resConfUnit{u}.conv{v}", 128, 128, 3, 3) for u in ((1, 2) if i < 3 else (2,)) for v in (1, 2)]
        [both(f"{s}output_conv1_aux.{i}.{j}", *((64, 128) if j % 2 == 0 else (128, 64)), 3, 3) for j in range(5)]; both(f"{s}output_conv2_aux.{i}.0", 32, 64, 3, 3); both(f"{s}output_conv2_aux.{i}.2", 32); both(f"{s}output_conv2_aux.{i}.5", 7, 32, 1, 1)
    both(s + "output_conv1", 64, 128, 3, 3); both(s + "output_conv2.0", 32, 64, 3, 3); both(s + "output_conv2.2", 2, 32, 1, 1); return w


def summed(path):
    """Is this the very file? -> its sha256, or an error. Read in pieces: no photo and no torch is wanted for it"""
    h = hashlib.sha256(); n = 0
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b); n += len(b)
    if n != NUM["bytes"] or h.hexdigest() != NUM["sha256"]:
        raise ValueError(f"these are not the weights of 6.118: {n:,} bytes, sha256 {h.hexdigest()[:12]}, wanted {NUM['bytes']:,} and {NUM['sha256'][:12]}")
    return h.hexdigest()


def named(got, want=None):
    """Names and shapes of a file against the net's own -> nothing, or an error: the six alone may be missing, and nothing may be over or of another shape"""
    want = want or wanted(); less, more = sorted(set(want) - set(got)), sorted(set(got) - set(want)); other = [k for k in got if k in want and tuple(got[k]) != tuple(want[k])]
    if less != sorted(SIX) or more or other:
        raise ValueError(f"not the net of 6.118: {len(less)} names missing where six are known, {len(more)} over, {len(other)} of another shape")


def weights(path):
    """The file's numbers by name (without the leading "model."). Nothing in it is ever run"""
    summed(path)
    with open(path, "rb") as f:
        n = int.from_bytes(f.read(8), "little"); J = {k[6:] if k.startswith("model.") else k: v for k, v in json.loads(f.read(n)).items() if k != "__metadata__"}
    named({k: v["shape"] for k, v in J.items()}); assert all(v["dtype"] == "F32" for v in J.values()), "other numbers than F32"; b = np.memmap(path, np.uint8, "r", 8 + n)
    return {k: np.frombuffer(b[v["data_offsets"][0]:v["data_offsets"][1]], "<f4").reshape(v["shape"]).copy() for k, v in J.items() if not k.startswith(("cam_dec.fc_q", "cam_dec.fc_f")) and "_aux." not in k and not k.endswith("camera_token")}


def four(R):
    """(3, 3) turn -> the same as four numbers, x y z and then w, w never under 0. The turn's own table of products has them as the one direction it does not shorten"""
    a, b, c = R[0], R[1], R[2]; K = np.array([[a[0] - b[1] - c[2], 0, 0, 0], [b[0] + a[1], b[1] - a[0] - c[2], 0, 0], [c[0] + a[2], c[1] + b[2], c[2] - a[0] - b[1], 0], [c[1] - b[2], a[2] - c[0], b[0] - a[1], a[0] + b[1] + c[2]]]) / 3
    q = np.linalg.eigh(K)[1][:, -1]; return q if q[3] >= 0 else -q


def cameras(R, C, f, size=NUM["size"]):
    """R (n, 3, 3): rows right, down, ahead; C (n, 3): places; f (n, 2): the lens' lengths, px of the net's picture -> what the net is told (n, 9): where each stands and how it is turned as the FIRST sees it, the height's and the width's field of view; and the unit the places are told in: the middle of the four distances from the first, 0.1 at least (metres in, metres out). The net's answer is NOT in it but for some size of its own, as its makers' api.py has it: see sized()"""
    R, C, f = (np.asarray(v, float) for v in (R, C, f)); P = (C - C[0]) @ R[0].T; unit = max(float(np.median(np.linalg.norm(P, axis=1))), .1); return np.stack([np.r_[p / unit, four(R[0] @ r.T), 2 * math.atan(size[1] / 2 / l[1]), 2 * math.atan(size[0] / 2 / l[0])] for p, r, l in zip(P, R, f)]), unit



def sized(P, Q):
    """Places P (n, 3) and the same as Q has them -> how many times as far apart P stands as Q, once Q is turned and moved onto it as well as it goes (least squares, no mirror); nan if Q stands still"""
    a, b = P - P.mean(0), Q - Q.mean(0); U, S, V = np.linalg.svd(a.T @ b); k = (S * [1, 1, np.sign(np.linalg.det(U) * np.linalg.det(V))]).sum(); return float(k / (b * b).sum()) if k > 0 and (b * b).sum() > 1e-9 else math.nan


class Net:
    """The several-photo net by its numbers alone: each photo looked at by itself four times over, then by itself and with the others in turn; then the head that paints depth"""
    def __init__(s, path, threads=4):
        import torch
        torch.set_num_threads(int(threads)); s.torch, s.F = torch, torch.nn.functional; s.w = {k: torch.from_numpy(v) for k, v in weights(path).items()}; s.seen = {}

    def norm(s, x, k, eps=1e-5):
        return s.F.layer_norm(x, x.shape[-1:], s.w[k + ".weight"], s.w[k + ".bias"], eps)

    def line(s, x, k):
        return s.F.linear(x, s.w[k + ".weight"], s.w[k + ".bias"])

    def conv(s, x, k, **o):
        return s.F.conv2d(x, s.w[k + ".weight"], s.w.get(k + ".bias"), **o)

    def turned(s, x, at):
        """Rotary places: half of each head's numbers turned by the patch's row, half by its column"""
        out = []
        for v, (c, n) in zip(x.chunk(2, -1), at):
            a, b = v.chunk(2, -1); out.append(v * c + s.torch.cat((-b, a), -1) * n)
        return s.torch.cat(out, -1)

    def block(s, x, b, heads, eps=1e-5, at=None):
        B, N, C = x.shape; q, k, v = s.line(s.norm(x, b + "norm1", eps), b + "attn.qkv").reshape(B, N, 3, heads, C // heads).permute(2, 0, 3, 1, 4)
        if at is not None:
            q, k = (s.turned(s.norm(t, f"{b}attn.{n}_norm"), at) for t, n in ((q, "q"), (k, "k")))
        x = x + s.line(s.F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(B, N, C), b + "attn.proj") * s.w[b + "ls1.gamma"]; return x + s.line(s.F.gelu(s.line(s.norm(x, b + "norm2", eps), b + "mlp.fc1")), b + "mlp.fc2") * s.w[b + "ls2.gamma"]

    def places(s, h, w):
        """What does not hang on the picture: each patch's own number, and its row and column as turns (the first is no patch: 0; between photos every patch is 1)"""
        if (h, w) not in s.seen:
            T = s.torch; p = s.w["backbone.pretrained.pos_embed"]; d = p.shape[-1]; q = s.F.interpolate(p[:, 1:].reshape(1, 37, 37, d).permute(0, 3, 1, 2), mode="bicubic", antialias=False, scale_factor=((h + .1) / 37, (w + .1) / 37)); assert tuple(q.shape[-2:]) == (h, w)
            a = T.arange(0, 32, 2).float() / 32; a = T.arange(max(h, w) + 1).float()[:, None] * (1 / 100. ** a)[None]; a = T.cat((a, a), -1); cos, sin = a.cos(), a.sin(); y, x = (T.cat((T.zeros(1, dtype=T.long), v.flatten() + 1)) for v in T.meshgrid(T.arange(h), T.arange(w), indexing="ij"))
            s.seen[h, w] = T.cat((p[:, :1], q.permute(0, 2, 3, 1).reshape(1, -1, d)), 1), [(cos[v], sin[v]) for v in (y, x)], [(cos[v.clamp(max=1)], sin[v.clamp(max=1)]) for v in (y, x)]
        return s.seen[h, w]

    def looked(s, x, told):
        """Pictures and what is told of their cameras -> four layers' numbers of each patch, and where the net itself would have the cameras stand"""
        T = s.torch; p = "backbone.pretrained."; n, _, H, W = x.shape; own, alone, across = s.places(H // 14, W // 14); x = s.conv(x, p + "patch_embed.proj", stride=14).flatten(2).transpose(1, 2); x = T.cat((s.w[p + "cls_token"].expand(n, -1, -1), x), 1) + own; out = []; d = x.shape[-1]
        c = s.norm(s.line(s.F.gelu(s.line(told, "cam_enc.pose_branch.fc1")), "cam_enc.pose_branch.fc2"), "cam_enc.token_norm")[None]
        for i in range(4):
            c = s.block(c, f"cam_enc.trunk.{i}.", 16)
        c = s.norm(c, "cam_enc.trunk_norm")[0]
        for i in range(12):
            b = f"{p}blocks.{i}."
            if i == 4:
                x = T.cat((c[:, None], x[:, 1:]), 1)
            if i >= 4 and i % 2:      # (all the photos' patches together)
                by = x; x = s.block(x.reshape(1, -1, d), b, 12, 1e-6, [(T.cat([v] * n), T.cat([q] * n)) for v, q in across]).reshape(n, -1, d); out.append(T.cat((by, s.norm(x, p + "norm")), -1)[:, 1:]); g = T.cat((by[:, 0], x[:, 0]), -1)
            else:
                x = s.block(x, b, 12, 1e-6, alone if i >= 4 else None)
        for i in (0, 2):
            g = s.F.relu(s.line(g, f"cam_dec.backbone.{i}"))
        return out, s.line(g, "cam_dec.fc_t")

    def where(s, x, W, H):
        """A tenth of each place's own waves, added"""
        T = s.torch; c, h, w = x.shape[1:]; k = (c, h, w, W, H)
        if k not in s.seen:
            a = W / H; g = (a * a + 1) ** .5; u, v = (T.linspace(-m * (n - 1) / n, m * (n - 1) / n, n) for m, n in ((a / g, w), (1 / g, h))); o = 1 / 100. ** (T.arange(c // 4).float() / (c / 4.)); f = lambda t: T.cat((T.sin(t[:, None] * o), T.cos(t[:, None] * o)), 1)      # noqa: E731
            s.seen[k] = .1 * T.cat((f(u)[None].expand(h, -1, -1), f(v)[:, None].expand(-1, w, -1)), -1).permute(2, 0, 1)[None]
        return x + s.seen[k]

    def folded(s, x, k):
        F = s.F; return x + s.conv(F.relu(s.conv(F.relu(x), k + "conv1", padding=1)), k + "conv2", padding=1)

    def painted(s, L, H, W):
        """The four layers -> depth and sureness, px by px"""
        F, w, h = s.F, s.w, "head."; up = lambda x, size: F.interpolate(x, size=size, mode="bilinear", align_corners=True); P = []      # noqa: E731
        for i, x in enumerate(L):
            x = s.where(s.conv(s.norm(x, h + "norm").permute(0, 2, 1).reshape(len(x), -1, H // 14, W // 14), f"{h}projects.{i}"), W, H); k = f"{h}resize_layers.{i}"; x = F.conv_transpose2d(x, w[k + ".weight"], w[k + ".bias"], stride=4 if i == 0 else 2) if i < 2 else s.conv(x, k, stride=2, padding=1) if i == 3 else x; P.append(s.conv(x, f"{h}scratch.layer{i + 1}_rn", padding=1))
        y = None
        for i in (3, 2, 1, 0):
            r = f"{h}scratch.refinenet{i + 1}."; y = P[3] if y is None else y + s.folded(P[i], r + "resConfUnit1."); y = s.folded(y, r + "resConfUnit2."); y = s.conv(up(y, tuple(P[i - 1].shape[2:]) if i else tuple(2 * v for v in y.shape[2:])), r + "out_conv")
        y = s.where(up(s.conv(y, h + "scratch.output_conv1", padding=1), (H, W)), W, H); y = s.conv(F.relu(s.conv(y, h + "scratch.output_conv2.0", padding=1)), h + "scratch.output_conv2.2"); return y[:, 0].exp(), y[:, 1].exp() + 1

    def __call__(s, x, R, C, f):
        """x (n, 3, 644, 294), the colours as NUM has them; R, C, f: see cameras() -> z (n, 644, 294), C's unit times the net's own size; the sureness; and what to multiply z by so that the net's own guess of the places stands as far apart as C (told only)"""
        T = s.torch; x = T.from_numpy(np.ascontiguousarray(x, np.float32)); H, W = x.shape[2:]; c, unit = cameras(R, C, f, (W, H))
        with T.inference_mode():
            L, at = s.looked(x, T.from_numpy(c.astype(np.float32))); z, sure = s.painted(L, H, W)
        return z.numpy() * unit, sure.numpy(), 1 / sized(at.numpy().astype(float), c[:, :3])


def picture(im):
    """A photo already of the net's size, (644, 294, 3) red green blue 0 to 255 -> as the net wants it"""
    return ((np.asarray(im, np.float32) / 255 - np.array(NUM["mean"], np.float32)) / np.array(NUM["std"], np.float32)).transpose(2, 0, 1)
