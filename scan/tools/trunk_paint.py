"""
TREE TRUNKS PAINTED IN PHOTOS BY A TAUGHT NET (core session, 2026-12-30; docs/TWIN-TUNING.md 6.98 (2), steps 1 and 2). BENCH ONLY: the net grew from NVIDIA's weights, whose terms are research only; nothing of it goes into the live map.

The net is SegFormer-B2 taught on GOOSE (64 names), written out in plain torch; its weights are plain numbers (safetensors), read here by hand and only if their sha256 is the one below.

  Net          the weights, ready to paint: net(picture 288 x 640) -> chance of tree_trunk, winning name, each on the net's own grid (a quarter of the picture's size)
  photos       a list of photo files -> each one's grid and names
  chance       a grid -> the chance at 640 tall, as the outline reads it
  frame        a picture of the marks' size (1280) painted at half size; wider than a phone's: in slices of a phone's width
  as_phone     a picture made as the phone keeps them (the exam)

THE NUMBERS IN NUM ARE FROZEN (6.98): they are what gave "still 50% / 0.05 / 0 of 88, shaken 38% / 0.09 / 0 of 88" on the trial's public photos. No walk, no lidar and no twin is read here.
"""
import hashlib
import json

import cv2
import numpy as np

NUM = dict(sha256="3efcf89fb97951ccf4034027b7359455a5be809d1d97890bace011a72981d1db", size=(288, 640), step=32, mean=(123.675, 116.28, 103.53), std=(58.395, 57.12, 57.375),
           slice=580, apart=350,                                    # a picture wider than a phone's: slices this wide, so far apart at most (px at 1280)
           kept=.8336, jpeg=80, shake=5)                            # the phone's: 640 tall enlarged to 1067, saved, shrunk again; px of shake at 640
NAMES = "undefined,traffic_cone,snow,cobble,obstacle,leaves,street_light,bikeway,ego_vehicle,pedestrian_crossing,road_block,road_marking,car,bicycle,person,bus,forest,bush,moss,traffic_light,motorcycle,sidewalk,curb,asphalt,gravel,boom_barrier,rail_track,tree_crown,tree_trunk,debris,crops,soil,rider,animal,truck,on_rails,caravan,trailer,building,wall,rock,fence,guard_rail,bridge,tunnel,pole,traffic_sign,misc_sign,barrier_tape,kick_scooter,low_grass,high_grass,scenery_vegetation,sky,water,wire,outlier,heavy_machinery,container,hedge,barrel,pipe,tree_root,military_vehicle".split(",")
TRUNK = NAMES.index("tree_trunk")
KINDS = {"F64": np.float64, "F32": np.float32, "F16": np.float16, "I64": np.int64, "I32": np.int32}


def weights(path):
    """The file's numbers by name; an error if it is not the very file 6.98 names. Nothing in it is ever run"""
    b = open(path, "rb").read(); h = hashlib.sha256(b).hexdigest()
    if h != NUM["sha256"]:
        raise ValueError(f"these are not the weights of 6.98: sha256 {h[:12]}, wanted {NUM['sha256'][:12]}")
    n = int.from_bytes(b[:8], "little"); return {k: np.frombuffer(b, KINDS[v["dtype"]], int(np.prod(v["shape"])), 8 + n + v["data_offsets"][0]).reshape(v["shape"]) for k, v in json.loads(b[8:8 + n]).items() if k != "__metadata__"}


class Net:
    """SegFormer (MiT-B2, the head of mmsegmentation with its batch norms kept) by its numbers alone"""
    HEADS, SHRINK, STRIDE, PAD, DEEP = (1, 2, 5, 8), (8, 4, 2, 1), (4, 2, 2, 2), (3, 1, 1, 1), (3, 4, 6, 3)

    def __init__(s, path, threads=3):
        import torch
        torch.set_num_threads(int(threads)); s.torch, s.F = torch, torch.nn.functional; s.w = {k: torch.from_numpy(v.astype(np.float32)) for k, v in weights(path).items()}

    def norm(s, x, k):
        return s.F.layer_norm(x, x.shape[-1:], s.w[k + ".weight"], s.w[k + ".bias"], 1e-6)

    def conv(s, x, k):
        w = s.w; x = s.F.conv2d(x, w[k + ".conv.weight"], w.get(k + ".conv.bias")); return s.F.relu(s.F.batch_norm(x, w[k + ".bn.running_mean"], w[k + ".bn.running_var"], w[k + ".bn.weight"], w[k + ".bn.bias"], eps=1e-5))

    def logits(s, x):
        w, F, torch, outs = s.w, s.F, s.torch, []
        for i in range(4):
            q = f"backbone.layers.{i}.0."; x = F.conv2d(x, w[q + "projection.weight"], w[q + "projection.bias"], stride=s.STRIDE[i], padding=s.PAD[i]); B, C, H, W = x.shape; x = s.norm(x.flatten(2).transpose(1, 2), q + "norm")
            for j in range(s.DEEP[i]):
                b = f"backbone.layers.{i}.1.{j}."; y = s.norm(x, b + "norm1"); kv = y
                if s.SHRINK[i] > 1:
                    z = F.conv2d(y.transpose(1, 2).reshape(B, C, H, W), w[b + "attn.sr.weight"], w[b + "attn.sr.bias"], stride=s.SHRINK[i]); kv = s.norm(z.flatten(2).transpose(1, 2), b + "attn.norm")
                a, c = w[b + "attn.attn.in_proj_weight"].chunk(3), w[b + "attn.attn.in_proj_bias"].chunk(3); q, k, v = (F.linear(t, a[n], c[n]).reshape(B, -1, s.HEADS[i], C // s.HEADS[i]).transpose(1, 2) for n, t in enumerate((y, kv, kv)))
                x = x + F.linear(F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(B, -1, C), w[b + "attn.attn.out_proj.weight"], w[b + "attn.attn.out_proj.bias"])
                z = s.norm(x, b + "norm2").transpose(1, 2).reshape(B, C, H, W); z = F.conv2d(z, w[b + "ffn.layers.0.weight"], w[b + "ffn.layers.0.bias"]); z = F.conv2d(z, w[b + "ffn.layers.1.weight"], w[b + "ffn.layers.1.bias"], padding=1, groups=z.shape[1])
                x = x + F.conv2d(F.gelu(z), w[b + "ffn.layers.4.weight"], w[b + "ffn.layers.4.bias"]).flatten(2).transpose(1, 2)
            x = s.norm(x, f"backbone.layers.{i}.2").transpose(1, 2).reshape(B, C, H, W); outs.append(x)
        o = [F.interpolate(s.conv(t, f"decode_head.convs.{i}"), size=outs[0].shape[2:], mode="bilinear", align_corners=False) for i, t in enumerate(outs)]
        return F.conv2d(s.conv(torch.cat(o, 1), "decode_head.fusion_conv"), w["decode_head.conv_seg.weight"], w["decode_head.conv_seg.bias"])

    def __call__(s, im):
        """im: RGB, whole numbers 0 to 255, sides in steps of 32 -> (chance of tree_trunk, winning name's number), a quarter as large"""
        x = ((im.astype("float32") - NUM["mean"]) / NUM["std"]).astype("float32")
        with s.torch.inference_mode():
            p = s.logits(s.torch.from_numpy(x).permute(2, 0, 1)[None]).softmax(1)[0]; return p[TRUNK].numpy(), p.argmax(0).numpy().astype(np.uint8)


def steps(im):
    """A picture of the marks' size -> half as large, each side to the net's nearest step of 32, shrunk by area"""
    h, w = (max(NUM["step"], round(t * .5 / NUM["step"]) * NUM["step"]) for t in im.shape[:2]); return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)


def halved(a):
    """Paint 1280 tall in whole numbers -> the chance, half as large"""
    return cv2.resize(a.astype(np.float32) / 255, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_LINEAR)


def chance(grid):
    """A phone photo's grid -> the chance of tree_trunk at 288 x 640. By way of 576 x 1280 in whole numbers, as the settled numbers were made"""
    w, h = NUM["size"]; return halved((cv2.resize(grid.astype(np.float32), (2 * w, 2 * h)) * 255).astype(np.uint8))


def photos(files, net):
    """Photo files -> (file, dict(grid, win)) one by one; (file, None): it cannot be read, or is not of a phone's shape to a twentieth. Each shrunk by area to 288 x 640 and painted once"""
    w, h = NUM["size"]
    for f in files:
        im = cv2.imread(str(f))
        if im is None or abs(np.log(im.shape[1] / im.shape[0] * h / w)) > .05:
            yield f, None; continue
        g, n = net(cv2.resize(im[:, :, ::-1], (w, h), interpolation=cv2.INTER_AREA)); yield f, dict(grid=g, win=n)


def frame(im, net):
    """A picture of the marks' size (a phone's cut: 576 x 1280) -> its paint, as large, in whole numbers 0 to 255. Wider than 580: in slices, each column by the slice it stands nearest the middle of (the trial's photos)"""
    H, W = im.shape[:2]; w = NUM["slice"]; run = lambda x: net(steps(x))[0]
    if W <= w:
        return (cv2.resize(run(im), (W, H)) * 255).astype(np.uint8)
    n = int(np.ceil((W - w) / NUM["apart"])) + 1; out, best, x = np.zeros((H, W), np.float32), np.full(W, -1.), np.arange(w)
    for a in (round(i * (W - w) / (n - 1)) for i in range(n)):
        p = cv2.resize(run(im[:, a:a + w].copy()), (w, H)); c = np.minimum(x, w - 1 - x) + 1.; c = np.where((a == 0) & (x < w / 2) | (a == W - w) & (x > w / 2), 1e9, c); q = np.flatnonzero(c > best[a:a + w]); out[:, a + q] = p[:, q]; best[a + q] = c[q]
    return (out * 255).astype(np.uint8)


def as_phone(im, shake=0, seed=0):
    """A picture of the marks' size (RGB, 1280) -> as the phone keeps it, at the same size again: shrunk by half (640 tall), shaken by so many px along a line of a drawn direction, enlarged to 480 x 1067, saved as a JPEG of 80"""
    H, W = im.shape[:2]; x = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    if shake:
        a = np.random.default_rng(seed).uniform(0, 3.14); r = shake // 2; k = np.zeros((shake, shake), np.float32); cv2.line(k, (int(round(r - r * np.cos(a))), int(round(r - r * np.sin(a)))), (int(round(r + r * np.cos(a))), int(round(r + r * np.sin(a)))), 1.); x = cv2.filter2D(x, -1, k / k.sum())
    x = cv2.resize(x, (round(W * NUM["kept"]), round(H * NUM["kept"])), interpolation=cv2.INTER_LINEAR); x = cv2.imdecode(cv2.imencode(".jpg", x[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, NUM["jpeg"]])[1], cv2.IMREAD_COLOR)[:, :, ::-1]
    return cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)


def grey(im):
    """A picture of the marks' size -> its grey, half as large, as the stripes read it"""
    g = cv2.cvtColor(np.ascontiguousarray(im), cv2.COLOR_RGB2GRAY); return cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2), interpolation=cv2.INTER_AREA)
