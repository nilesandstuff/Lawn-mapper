"""MADE-UP HOUSES WITH TEXTURE, PHOTOGRAPHED AS THE PHONE KEEPS PHOTOS: what edges.py is proved on before it sees a real one (core session, 2026-12-28; docs/TWIN-TUNING.md 6.82 (2)). Read by edges.py --selftest alone.

288 x 640 of the camera's own pixels, the phone's length (443 px) and the bend of +0.050 our solves found. Feet. x along the wall, y out of the wall to the walker, z up: x, y and z as a walk's own plan frame has them (photo_ties.plan).
The houses, the walker and the cameras' errors are those the rule was tried on (scratchpad edge/refute/s/yard.py), number for number: a seed gives the same house, walk and errors as there. Added here: the bend, a rolling shutter, a second walk of one house, and all of it on files as a phone and a map's update leave them.
WHAT NO YARD HERE HAS: real light, reflections, walls that are not flat, sagging gutters, icicles, the labels' true error at an edge. The real lots will be worse.
"""
import base64
import json
import math
import os
import zlib

import cv2
import numpy as np

W, H, F, BEND = 288, 640, 443., .05
SKY, BLD, TREE, GND = 0, 1, 2, 3
CODE = np.array([4, 1, 2, 5], np.uint8)         # the same by eaves.py's OVER: sky 4, building 1, plant or tree 2, the ground 5
FT = 3.28084


def noise(r, h, w, scale, sd):
    n = r.normal(0, 1, (max(2, int(h / scale) + 2), max(2, int(w / scale) + 2))).astype(np.float32); n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); return n * sd / (n.std() + 1e-6)


class Quad:
    """A flat piece: its corner o, unit axes u and v, its picture (rows v, columns u) at res px a foot, how much of it is there, its class"""
    def __init__(s, o, u, v, tex, res, cls, name, alpha=None):
        s.o, s.u, s.v = (np.asarray(a, np.float32) for a in (o, u, v)); s.n = np.cross(s.u, s.v); s.tex = tex.astype(np.float32); s.res = res; s.cls = cls; s.name = name; s.a = alpha


def siding(r, w, h, res, base, con, rows=5 / 12, win=True):
    T = np.full((int(h * res), int(w * res)), base, np.float32); z = np.arange(T.shape[0]) / res; T += (((z / rows) % 1) * con * .4)[:, None]; T[((z / rows) % 1) < .12] -= con; T += noise(r, *T.shape, 2, 3) + noise(r, *T.shape, res * 2, 5)
    if win:
        x = 2. + r.uniform(0, 3)
        while x + 3 < w - 1:
            for z0 in np.arange(3., h - 4.2, 9.):
                a, b, c, d = (int(q * res) for q in (z0, z0 + 4, x, x + 3)); t = int(.33 * res); T[max(0, a - t):b + t, max(0, c - t):d + t] = min(235, base + 45); T[a:b, c:d] = base * .35 + noise(r, b - a, d - c, res * .6, 12); T[(a + b) // 2 - 2:(a + b) // 2 + 2, c:d] = base + 30
            x += r.uniform(6, 10)
        xd = int((w - 1.2) * res); T[:, xd:xd + int(.25 * res)] = base + 35        # (a downspout)
    return T


def shingles(r, w, h, res, base):
    T = np.full((int(h * res), int(w * res)), base, np.float32); z = np.arange(T.shape[0]) / res; T[((z / .42) % 1) < .15] -= 9; return T + noise(r, *T.shape, 3, 7) + noise(r, *T.shape, res * .5, 5)


def branches(r, w, h, res):
    a = np.zeros((int(h * res), int(w * res)), np.uint8)

    def go(x, z, ang, L, th, k):
        x2, z2 = x + L * np.sin(ang), z + L * np.cos(ang); cv2.line(a, (int(x * res), int(z * res)), (int(x2 * res), int(z2 * res)), 255, max(1, int(th * res)), cv2.LINE_AA)
        if k:
            for _ in range(r.integers(2, 4)):
                go(x2, z2, ang + r.normal(0, .5), L * r.uniform(.6, .85), th * .6, k - 1)
    for _ in range(max(1, int(w / 9))):
        go(r.uniform(0, w), 0, r.normal(0, .08), h * .25, .8, 7)
    t = r.uniform(50, 95) + noise(r, *a.shape, 2, 14); return t, a.astype(np.float32) / 255


def flat(r, w, h, res, base, sd):
    return np.full((int(h * res), int(w * res)), base, np.float32) + noise(r, int(h * res), int(w * res), 2, sd) + noise(r, int(h * res), int(w * res), res * 2, sd)


def house(kind, back, seed, wire=False, shadow=False):
    """kind: low (one storey, eave 9 ft), tall (18 ft), gable (the wall runs up into a gable). back: sky, trees, setback (an upper storey 4 to 6 ft behind), roof2, neighbour, ground. wire: a cable 2.5 ft out and 1.5 ft over the eave, and three street wires. shadow: the eave's own on the wall -> the pieces, what is true"""
    r = np.random.default_rng(seed); L = 30.; E = dict(low=9., tall=18., gable=9.)[kind]; ov = r.uniform(.8, 2.); Q = []; g = .42                      # (a gutter 5 in deep)
    base = r.uniform(105, 165); con = r.uniform(8, 22); trim = r.choice([base + r.uniform(30, 60), base - r.uniform(35, 55)]); rb = r.uniform(60, 110); pit = .5; T = dict(ov=ov, E=E, kind=kind, back=back, L=L); ex, ey, ez = np.eye(3); s = np.array([0, -1, pit]) / np.hypot(1, pit)
    if kind != "gable":
        Q.append(Quad((0, 0, 0), ex, ez, siding(r, L, E, 30, base, con), 30, BLD, "wall")); Q.append(Quad((-.8, 0, E - g), ex, ey, flat(r, L + 1.6, ov, 20, trim * .55, 2), 20, BLD, "soffit")); Q.append(Quad((-.8, ov, E - g), ex, ez, flat(r, L + 1.6, g, 40, trim, 2), 40, BLD, "gutter"))
        run = 14 + ov; Q.append(Quad((-.8, ov, E), ex, s, shingles(r, L + 1.6, run * np.hypot(1, pit), 20, rb), 20, BLD, "roof")); T["edges"] = [(ov, E, 0.), (ov, E - g, 0.)]
    else:
        top = E + L / 2 * pit; w = siding(r, L, top, 30, base, con); a = np.ones_like(w); zz, xx = np.mgrid[:w.shape[0], :w.shape[1]] / 30.; a[zz > E + pit * np.minimum(xx, L - xx)] = 0; Q.append(Quad((0, 0, 0), ex, ez, w, 30, BLD, "wall", a))
        for sx, x0 in ((1, -ov), (-1, L + ov)):
            u = np.array([sx, 0, pit]) / np.hypot(1, pit); le = (L / 2 + ov) * np.hypot(1, pit); o = np.array([x0, ov, E - ov * pit + g * .2]); Q.append(Quad(o, u, np.array([-sx * pit, 0, 1]) / np.hypot(1, pit), flat(r, le, g, 40, trim, 2), 40, BLD, "rake")); Q.append(Quad(o, u, -ey, flat(r, le, ov, 20, trim * .55, 2), 20, BLD, "soffit"))
        T["rake"] = (ov, E + g * .2, g)
    hi = 0 if kind == "low" else 1
    if back == "roof2":
        d = r.uniform(8, 13); e2 = E + 9 + 13 * hi; Q.append(Quad((-6, -d, 0), ex, ez, siding(r, L + 14, e2, 20, base * r.uniform(.9, 1.05), con), 20, BLD, "wall2")); Q.append(Quad((-7, -d + 1, e2), ex, s, shingles(r, L + 16, 16, 14, rb), 14, BLD, "roof2"))
    if back == "neighbour":
        d = r.uniform(30, 45); b2 = r.uniform(90, 175); Q.append(Quad((-25, -d, 0), ex, ez, siding(r, L + 50, E + 22 + 22 * hi, 12, b2, con), 12, BLD, "next")); Q.append(Quad((-25, -d + 1, E + 22 + 22 * hi), ex, s, shingles(r, L + 50, 18, 10, r.uniform(60, 110)), 10, BLD, "next roof"))
    if back == "setback":
        d = r.uniform(4, 6); e2 = E + 9 + 13 * hi; w2 = siding(r, L + 1, e2, 24, base, con); Q.append(Quad((-.5, -d, 0), ex, ez, w2, 24, BLD, "upper")); Q.append(Quad((-1.3, -d + ov, e2 - g), ex, ez, flat(r, L + 2.6, g, 40, trim, 2), 40, BLD, "upper gutter")); Q.append(Quad((-1.3, -d, e2 - g), ex, ey, flat(r, L + 2.6, ov, 20, trim * .55, 2), 20, BLD, "upper soffit"))
        Q.append(Quad((-1.3, -d + ov, e2), ex, s, shingles(r, L + 2.6, 14, 20, rb), 20, BLD, "upper roof"))
    if wire:
        top = E + (3 if kind == "gable" else 0)
        for y, z, k in ((2.5, top + 1.5, .08), (9., top + 3, .07), (9., top + 4, .07), (9., top + 5, .07)):
            Q.append(Quad((-15, y, z), ex, ez, np.full((max(2, int(k * 60)), (int(L) + 30) * 60), 30., np.float32), 60, 9, "wire"))
    if shadow:
        for q in Q:
            if q.name == "wall":
                zz, xx = np.mgrid[:q.tex.shape[0], :q.tex.shape[1]] / q.res; lim = (E - g - 1.1) if kind != "gable" else E + pit * np.minimum(xx, L - xx) - 1.1; q.tex = np.where(zz > lim, q.tex * .6, q.tex).astype(np.float32)
    if back == "ground":
        Q.append(Quad((-60, -18, (E - 1) * hi), ex, np.array([0, -1, 1.2]) / np.hypot(1, 1.2), flat(r, L + 120, 110, 8, r.uniform(80, 120), 9), 8, GND, "bank"))
    if back == "trees":
        for y in (-17., -20, -26, -34, -45):
            t, a = branches(r, L + 60 + abs(y), 40, 14 if y > -30 else 9); Q.append(Quad((-30 - abs(y) / 2, y, 0), ex, ez, t, 14 if y > -30 else 9, TREE, "tree", a))
    lawn = flat(r, 160, 120, 8, 95, 8); Q.append(Quad((-60, 60, 0), ex, -ey, lawn, 8, GND, "lawn")); T["sky"] = (r.uniform(150, 215), r.uniform(-25, 25), noise(r, 90, 90, 25, 3)); return Q, T


def cam(yaw, pit, roll=0.):
    """yaw 0 looks at the wall (-y) -> R whose rows are the camera's right, down, forward"""
    f = np.array([np.sin(yaw) * np.cos(pit), -np.cos(yaw) * np.cos(pit), np.sin(pit)]); rt = np.cross(f, [0, 0, 1.]); rt /= np.linalg.norm(rt); d = np.cross(f, rt); c, s = np.cos(roll), np.sin(roll); return np.array([c * rt + s * d, -s * rt + c * d, f])


def straightened(x, y, k):
    """Bent places in a picture (over the lens' length) -> as a straight lens would have them: x bent = x (1 + k r^2)"""
    if not k:
        return x, y
    a, b = x, y
    for _ in range(6):
        q = 1 + k * (a * a + b * b); a, b = x / q, y / q
    return a, b


def shot(Q, T, C, R, r, ss=2, noise_sd=4., shake=None, foc=.7, dull=1., bend=BEND, long=1., rolling=None):
    """One photo -> grey (H, W) u8, the class of each pixel, a colour of no meaning for the sky. rolling: (3,) radians the camera turns, in its own axes, while the picture is read from its first row to its last; the pose given with it is its middle row's"""
    w, h = W * ss, H * ss; f_ = F * long; xx, yy = np.meshgrid(((np.arange(w) + .5) / ss - W / 2) / f_, ((np.arange(h) + .5) / ss - H / 2) / f_); xx, yy = straightened(xx, yy, bend); D = np.stack([xx, yy, np.ones_like(xx)], -1)
    if rolling is not None:
        u = ((np.arange(h) + .5) / h - .5)[:, None, None]; D = D + np.cross(np.asarray(rolling, float)[None, None] * u, D)
    D = (D @ R).astype(np.float32); g, sl, sn = T["sky"]; el = D[..., 2] / np.linalg.norm(D, axis=-1); im = (g + sl * el + cv2.resize(sn, (w, h), interpolation=cv2.INTER_CUBIC)).astype(np.float32); cl = np.zeros((h, w), np.uint8); L = []
    for k, q in enumerate(Q):
        den = D @ q.n; num = float((q.o - C) @ q.n)
        with np.errstate(all="ignore"):
            t = num / den
        t[~np.isfinite(t) | (t < .5)] = 1e6; P = D * t[..., None] + (C - q.o).astype(np.float32); u = (P @ q.u) * q.res; v = (P @ q.v) * q.res; ok = (t < 1e5) & (u >= 0) & (v >= 0) & (u < q.tex.shape[1]) & (v < q.tex.shape[0])
        if ok.any():
            L.append((float(np.median(t[ok])), k, t, u, v, ok))
    zb = np.full((h, w), 1e6, np.float32); tree = lambda l: Q[l[1]].a is not None and Q[l[1]].cls == TREE  # noqa: E731
    for _, k, t, u, v, ok in [l for l in L if not tree(l)]:
        q = Q[k]
        if q.a is not None:
            ok = ok & (cv2.remap(q.a.astype(np.float32), u, v, cv2.INTER_NEAREST) > .5)
        ok = ok & (t < zb); im[ok] = cv2.remap(q.tex, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[ok]; zb[ok] = t[ok]; cl[ok] = q.cls if q.cls != 9 else cl[ok]
    for _, k, t, u, v, ok in sorted([l for l in L if tree(l)], key=lambda l: -l[0]):
        q = Q[k]; a = cv2.remap(q.a, u, v, cv2.INTER_LINEAR) * (ok & (t < zb)); im = im * (1 - a) + a * cv2.remap(q.tex, u, v, cv2.INTER_LINEAR); cl[a > .4] = TREE
    im = (im - 128) * dull + 128; im = cv2.GaussianBlur(im, (0, 0), foc * ss)
    if shake is not None and np.hypot(*shake) > .3:
        n = max(3, int(np.hypot(*shake) * ss) | 1); K = np.zeros((n, n), np.float32); c = n // 2; d = np.array(shake) / np.hypot(*shake) * n / 2; cv2.line(K, (int(round(c - d[0])), int(round(c - d[1]))), (int(round(c + d[0])), int(round(c + d[1]))), 1.); im = cv2.filter2D(im, -1, K / K.sum())
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA) + r.normal(0, noise_sd, (H, W)); return np.clip(im, 0, 255).astype(np.uint8), cl[::ss, ::ss]


def kept(im):
    """As the app keeps a photo: enlarged by the nearest pixel to 480 x 1067, JPEG 80"""
    return cv2.imdecode(cv2.imencode(".jpg", cv2.resize(im, (480, 1067), interpolation=cv2.INTER_NEAREST), [1, 80])[1], 0)


def shrunk(big):
    return cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA)


def grid_of(cl, r, wander=1., wrong=.05):
    """The labeller's 72 x 128 grid: its edges wander by so many cells (sd, smooth over some 6), and patches of it are wrong. ASSUMED: how true it is at an edge was never measured"""
    dx = noise(r, 128, 72, 6, wander * W / 72); dy = noise(r, 128, 72, 6, wander * H / 128); xx, yy = np.meshgrid((np.arange(72) + .5) * W / 72, (np.arange(128) + .5) * H / 128); f = np.stack([cv2.blur((cl == k).astype(np.float32), (9, 9)) for k in range(4)])
    g = np.argmax([cv2.remap(q, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q in f], 0).astype(np.uint8)
    if wrong:
        m = noise(r, 128, 72, 8, 1.); bad = m > np.quantile(m, 1 - wrong); g[bad] = r.integers(0, 4)
    return g


def walk(T, seed, along=False):
    """Two passes: one 15 to 20 ft off along the wall, one slanting from some 28 ft to 10 ft a minute later (along: the first again, backwards); a photo each 2.2 ft, the phone tipped at the wall's top -> [(place, yaw, tip, roll, s)]"""
    r = np.random.default_rng(seed + 900); P = []; L = T["L"]; E = T["E"] + (3 if T["kind"] == "gable" else 0); far = 1.3 if T["kind"] == "tall" else 1.; d1 = r.uniform(14, 20) * far; x = np.arange(-6, L + 6, 2.2); a = [(xx, d1 + r.normal(0, .6), i * 1.6) for i, xx in enumerate(x)]
    n = 16; b = [(L + 4 - (L + 4) * i / n, (28 - 18 * i / n) * far + r.normal(0, .5), 60 + a[-1][2] + i * 1.6) for i in range(n + 1)]
    if along:
        b = [(xx, d1 + r.normal(0, .6), 60 + a[-1][2] + i * 1.6) for i, xx in enumerate(x[::-1])]
    for x, y, t in a + b:
        z = 5 + r.normal(0, .3); tx = np.clip(x + r.normal(0, 4), 1, L - 1); yaw = np.arctan2(tx - x, y) + r.normal(0, .08); pit = np.arctan2(E - z, np.hypot(tx - x, y)) + r.normal(-.03, .1); P.append((np.array([x, y, z]), yaw, pit, r.normal(0, .03), t))
    return P


def errors(ts, r, jit=0.):
    """What the phone's own path is off by: a slow wander and each photo's own, set to what was measured on real walks (middle some 1.5 in and .16 degree over 0 to 3 s, 5 in and .4 degree over 12 to 30). jit: each photo's own turn, degrees over all three axes"""
    ts = np.asarray(ts); n = len(ts); a = np.zeros((n, 3)); p = np.zeros((n, 3)); sa, sp = .24, 2.6 / 12; tau = 20.; ca = r.normal(0, sa, 3); cp = r.normal(0, sp, 3)
    for i in range(n):
        if i:
            q = np.exp(-(ts[i] - ts[i - 1]) / tau); ca = ca * q + r.normal(0, sa * np.sqrt(1 - q * q), 3); cp = cp * q + r.normal(0, sp * np.sqrt(1 - q * q), 3)
        a[i] = ca + r.normal(0, jit / 1.54 if jit else .06, 3); p[i] = cp + r.normal(0, .5 / 12, 3)
    return np.radians(a), p


def turned(R, v):
    return R @ cv2.Rodrigues(np.asarray(v, float))[0].T


def taken(Q, T, seed, which=0, along=False, jit=0., dull=1., bend=BEND, long=1., rolling=0., big=False):
    """A walk's photos of a house -> [dict(im, lab (OVER's codes), C, R (as the phone says they stood, in the walk's own frame), C0, R0 (as they truly did), t)] and how the wall is held: (off, turned): 3.5 in and 1 degree (sd). which: 0, 1.. another walk of the same house. rolling: degrees a second the phone turns while a picture is read (20 ms), and its blur by the same turning"""
    s = seed + 5000 * which; r = np.random.default_rng(s + 77); P = walk(T, s, along); ea, ep = errors([p[4] for p in P], r, jit); wall = r.normal(0, 3.5 / 12); eps = np.radians(r.normal(0, 1.)); out = []
    for i, p in enumerate(P):
        R = cam(*p[1:4]); rate = np.exp(r.normal(np.log(14), .7)); ms = r.uniform(8, 20) / 1000; an = r.uniform(0, np.pi); rate = rolling or rate; b = F * np.radians(rate) * ms; w = np.radians(rate) * .02 * np.array([-np.sin(an), np.cos(an), 0]) if rolling else None
        im, cl = shot(Q, T, p[0], R, r, shake=(b * np.cos(an), b * np.sin(an)), dull=dull, bend=bend, long=long, rolling=w); im = kept(im); g = grid_of(cl, r, 1.) if r.random() > .1 else np.where(r.random((128, 72)) < .6, grid_of(cl, r, 3., .3), 3).astype(np.uint8)
        out.append(dict(im=im if big else shrunk(im), lab=CODE[g], C=p[0] + ep[i], R=turned(R, ea[i]), C0=p[0], R0=R, t=p[4]))
    return out, (wall, eps)


def held_top(T, seed):
    """How high the walks hold the wall at its foot of the slope, ft: 1 to 3.5 ft under the truth"""
    return T["E"] - np.random.default_rng(seed + 5).uniform(1, 3.5)


def rise(T, x):
    """How much higher a gable's wall is there, ft"""
    return .5 * np.minimum(x, T["L"] - np.asarray(x, float)) if T["kind"] == "gable" else 0. * np.asarray(x, float)


def truth(T, o, h, m, xc, wall, C=None):
    """A line told (o ft out of the wall as held, h ft high at xc, sloping m) against the roof's true edges, both faces of the gutter -> in off in height, in off in how far out, off in slope, and how far (in) the nearest edge passes the sight lines from the photos C that told it"""
    if T["kind"] != "gable":
        A = [(b, a) for a, b, _ in T["edges"]]; ms = 0.
    else:
        a, z, g = T["rake"]; hx = T["E"] + .5 * min(xc, T["L"] - xc); A = [(hx + g * .2, a), (hx + g * .2 + g * 1.118, a)]; ms = .5 * (1 if xc < T["L"] / 2 else -1)
    q = [(h - b, o - (a - wall)) for b, a in A]; k = int(np.argmin([abs(a) + .3 * abs(b) for a, b in q])); see = 99.
    if C is not None and len(C):
        see = min(np.median(np.abs(h - (b + (o - a + wall) * (b - C[:, 2]) / (a - wall - C[:, 1])))) * 12 for b, a in A)
    return q[k][0] * 12, q[k][1] * 12, abs(m - ms), float(see)


# ---------------------------------------------------------------- the same on files

AX = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])               # session (x, y up, z) -> plan (x, -z, y)


def on_disk(d, name, photos, plane, laid, zero=0., ref=False, ground=0.):
    """A walk as the phone sends it and a map's update leaves it. photos: as `taken` gives them, big; plane: its wall (off, turned, held top ft, length, x at its middle); laid: (turn, east, north, size, up): where the map has it, map = size * turned(own) + shift, own heights raised by up; its own frame is the map's undone. ref: put by the reference (no word of when or how sure) -> its folder"""
    raw = os.path.join(d, f"raw-{name}"); os.makedirs(raw); a, e0, n0, s, up = laid; c_, s_ = math.cos(a), math.sin(a); Z = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]); own = lambda p: ((np.asarray(p, float) - [e0, n0, up]) @ Z) / s; keys, tr, cl = [], [], []; g = np.random.default_rng(int(name) % 1000); odo = 0.; last = None  # noqa: E731
    for i, f in enumerate(photos):
        n = f"key-{i:04d}"; cv2.imwrite(f"{raw}/{n}.jpg", f["im"], [cv2.IMWRITE_JPEG_QUALITY, 98]); h, w = f["im"].shape; lab = np.zeros(256, np.uint8); lab[[4, 1, 2, 5]] = [1, 2, 3, 4]; L = lab[f["lab"]]; np.r_[np.array([72, 0, 128, 0], np.uint8), L.ravel()].tofile(f"{raw}/{n}.sem")
        C, R = own(f["C"] / FT - [0, 0, zero]), Z.T @ f["R"].T; odo += np.linalg.norm(C - last) if last is not None else 0.; last = C; c2w = np.eye(4); c2w[:3, :3] = AX.T @ R @ np.diag([1, -1, -1.]); c2w[:3, 3] = AX.T @ C; Pr = np.zeros((4, 4)); k = w / W; Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2 * F * k / w, 2 * F * (h / H) / h, -1, -.1, -1; t = 1. + f["t"]
        keys.append(dict(name=f"{n}.jpg", t=t, re=1, odo=odo, w=w, h=h, view=np.linalg.inv(c2w).T.ravel().tolist(), proj=Pr.T.ravel().tolist())); tr.append([t, odo, *(AX.T @ C), 0, 0, 0, 1, 0])
        q = np.c_[f["C"][:2] / FT + g.uniform(-3, 3, (60, 2)), np.full(60, ground)] - [0, 0, zero]; y = own(q) @ AX; cl.append(np.c_[np.full(60, t), np.full(60, odo), y, y[:, 1]])
    T = np.array(tr); tt = np.unique(np.concatenate([np.arange(T[0, 0], T[-1, 0], .2), T[:, 0]])); T = np.stack([np.interp(tt, T[:, 0], T[:, j]) if j else tt for j in range(T.shape[1])], 1)
    json.dump(keys, open(f"{raw}/keys-0000.json", "w")); T.astype("<f4").tofile(f"{raw}/track-0000.bin"); np.concatenate(cl).astype("<f4").tofile(f"{raw}/cloud-0000.bin")
    off, eps, top, x0, x1 = plane; mid = (x0 + x1) / 2; P = np.array([[x, off + math.tan(eps) * (x - mid), z] for x, z in ((x0, -.5), (x1, -.5), (x1, top), (x0, top))]) / FT; json.dump(dict(planes=[[0, 2, 1, [float(v) for v in (own(P - [0, 0, zero]) @ AX).ravel()]]]), open(f"{raw}/planes.json", "w"))
    M = dict(theta=a, tx=e0, ty=n0, s=s); W_ = [dict(c=float(c), t=float(np.interp(c, T[:, 1], T[:, 0])), sd=.05, M=M, up=up) for c in np.arange(0, odo + 4, 4.)]
    if ref:
        W_ = [dict(c=x["c"], M=x["M"], up=up) for x in W_]
    json.dump(dict(v=1, by="the reference" if ref else "the walks together", windows=W_), open(f"{raw}/onref.json", "w")); return raw


def made_map(d, box=(-60, -60, 60, 60), ground=0.):
    """A made map's folder: its lidar's ground (flat) and no solid squares at all, so that the walks' planes are the walls"""
    import sky_open as SO
    os.makedirs(d); lid = SO._lidar_file(os.path.join(d, "lidar-built.json"), box, lambda e, n: 0 * e, lambda e, n: (0 * e, 0 * e), lambda e, n: 0 * e); J = json.load(open(lid)); J["groundBaseM"] = ground; json.dump(J, open(lid, "w")); z = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes())).decode()  # noqa: E731
    n = np.zeros((J["h"], J["w"])); json.dump(dict(cellM=J["cellM"], i0=J["i0"], j0=J["j0"], w=J["w"], h=J["h"], kinds=z(n + 255), tops=z(n), seenTops=z(n)), open(os.path.join(d, "structures.json"), "w")); return d


def judges(d, T, shift=(0., 0.)):
    """What `run` may be given besides: a roof grid of the lidar's, a clean twin of one gutter in a frame of its own, and its evidence -> the words for the command line"""
    import tune_clean as TC
    grid = os.path.join(d, "grid"); os.makedirs(grid); h = w = 200; x = np.arange(w) * .5 - 50 + .25; E, N = np.meshgrid(x, x[::-1]); u, v = (E - shift[0]) * FT, (N - shift[1]) * FT; ov, top = T["ov"], T["E"]; Z = np.where((u > -.8) & (u < T["L"] + .8) & (v < ov) & (v > -14), (top + .5 * (ov - v)) / FT, np.nan)
    json.dump(dict(w=w, h=h, nz=40, z0=-1., dz=.5), open(os.path.join(grid, "grid.json"), "w")); x.astype("<f4").tofile(os.path.join(grid, "grid-east.f32")); x[::-1].astype("<f4").tofile(os.path.join(grid, "grid-north.f32")); np.zeros((h, w), "<f4").tofile(os.path.join(grid, "grid-ground.f32")); Z.astype("<f4").tofile(os.path.join(grid, "light-roofs.f32"))
    np.where(np.arange(40) * .5 - 1 > 9, 3, 1).astype(np.uint8)[None, None].repeat(h, 0).repeat(w, 1).tofile(os.path.join(grid, "ev-verdict.u8")); M = np.array([[.8, 0, -.6, 3.], [-.6, 0, -.8, -2.], [0, 1., 0, .4], [0, 0, 0, 1]]); I = np.linalg.inv(M); at = lambda p: p @ I[:3, :3].T + I[:3, 3]; f = TC.LOCK - 1  # noqa: E731
    cut = [(-.8, 9.), (10., 19.), (20., T["L"] + .8)]; G = [(np.array([a / FT + shift[0], ov / FT + shift[1], top / FT]), np.array([b / FT + shift[0], ov / FT + shift[1], top / FT])) for a, b in cut]
    TC.write_clean(os.path.join(d, "clean.npz"), dict(e=dict(a=at(np.array([g[0] for g in G])), b=at(np.array([g[1] for g in G])), normal=np.array([[0., 1, 0]] * len(G)) @ I[:3, :3].T, judges=np.full(len(G), TC.BIT["eave_place"] | TC.BIT["eave_height"], np.uint32), fold=np.full(len(G), f))), dict(v=1)); json.dump(dict(M=M.ravel().tolist(), ok=True), open(os.path.join(d, "twin-map.json"), "w"))
    return ["--roofs", grid, grid, "--twin", os.path.join(d, "clean.npz"), os.path.join(d, "twin-map.json"), "--evidence", grid, grid]
