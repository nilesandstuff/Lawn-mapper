"""
MADE-UP WOODS DRAWN AS THE WALK'S OWN PHOTOS (core session, 2026-12-28): what trunk_stripes.py is tried on before a real photo is read (docs/TWIN-TUNING.md 6.86 (1) and (6)). Nothing here is of a real yard, and nothing here is imported but by its self-test.

Feet. Bark, trunks 3 to 24 in thick, leaning, some forked, limbs, woods far behind, bushes, posts, a house, a fence, shadows, sloping ground, the lens' bend, blur, noise, jpeg. A stem is a sheared cylinder.
A walk is 230 to 300 photos, one a second; each is laid wrong by a slow error of some 5 in and half a degree, and by 0.4 in and 0.1 degree of its own.
IT LACKS: bent and ivied trunks, real twigs, reflections, a rolling shutter, an error of laying that all walks share.

  make   the wood      grow   the wood and its walks      truth   its stems at 5 ft up      kinds   what a place told stands on
Heights in `make` are over the ground right under; `grow` gives photos in level feet, as a map has them.
"""
import math

import cv2
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter1d as gf

cv2.setNumThreads(1)
W, H, F, CX, CY = 290, 640, 447., 145., 320.             # the app's picture as it is read, and its lens
BEND = .05
YARD = (120, 70)
KINDS = ["other", "grass", "shrub", "tree", "building", "fence", "sky", "other solid"]       # the labeller's words that the made-up names use


@njit(cache=False)
def _hash(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.


@njit(cache=False)
def _noise(x, y, k):
    a, b = int(math.floor(x)), int(math.floor(y)); u, v = x - a, y - b; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
    return (_hash(a, b, k) * (1 - u) + _hash(a + 1, b, k) * u) * (1 - v) + (_hash(a, b + 1, k) * (1 - u) + _hash(a + 1, b + 1, k) * u) * v


@njit(cache=False)
def _shadowed(x, y, S, sx, sy, gz):
    """Is a point of the ground or a wall in the shadow of a stem? The way to the sun is (sx, sy, 1)"""
    for k in range(S.shape[0]):
        ax = x - S[k, 0]; ay = y - S[k, 1]; bx = sx - S[k, 2]; by = sy - S[k, 3]; h = -(ax * bx + ay * by) / max(bx * bx + by * by, 1e-6)
        if S[k, 10] > 6 or h < S[k, 5] - gz or h > S[k, 6] - gz or h <= .05:
            continue
        dx = ax + bx * h; dy = ay + by * h
        if dx * dx + dy * dy < S[k, 4] ** 2:
            return True
    return False


@njit(cache=False)
def _draw(C, R, S, B, Q, sx, sy, gx, gy, bend, im, ids, dep, LO, HI, SH):
    """One photo. S stems (x0, y0, lean x, lean y, half thickness, from, to, tone, ridges, 1 a post, 0 stem / 7 limb / 8 shrub); B brush (x, y, z, half width, half height, tone); Q walls (x0, y0, x1, y1, from, to, 0 siding / 1 pales, tone)"""
    for v in range(H):
        b = (v + .5 - CY) / F; dx = b * R[1, 0] + R[2, 0]; dy = b * R[1, 1] + R[2, 1]; dz = b * R[1, 2] + R[2, 2]; w = dz / max(1e-3, math.hypot(dx, dy))
        if w < -.6 or w > .46:                           # (far over or under the band: not drawn)
            im[v] = 100; ids[v] = -1; dep[v] = 1e9; continue
        for uu in range(2 * W):
            u = uu / 2. - .25; a0 = (u + .5 - CX) / F; b0 = (v + .5 - CY) / F; a, b = a0, b0
            for _ in range(4 if bend else 0):
                q = 1 + bend * (a * a + b * b); a, b = a0 / q, b0 / q
            dx = a * R[0, 0] + b * R[1, 0] + R[2, 0]; dy = a * R[0, 1] + b * R[1, 1] + R[2, 1]; dz = a * R[0, 2] + b * R[1, 2] + R[2, 2] - gx * dx - gy * dy; best = 1e9; who = -1; val = 0.
            if dz < -1e-4 and -C[2] / dz < 400:
                best = -C[2] / dz; who = -2
            for k in range(Q.shape[0]):
                ex, ey = Q[k, 2] - Q[k, 0], Q[k, 3] - Q[k, 1]; L = math.hypot(ex, ey); nx, ny = -ey / L, ex / L; dn = dx * nx + dy * ny
                if abs(dn) < 1e-6:
                    continue
                t = ((Q[k, 0] - C[0]) * nx + (Q[k, 1] - C[1]) * ny) / dn
                if t <= .2 or t >= best:
                    continue
                s = ((C[0] + t * dx - Q[k, 0]) * ex + (C[1] + t * dy - Q[k, 1]) * ey) / L; z = C[2] + t * dz
                if s < 0 or s > L or z < Q[k, 4] or z > Q[k, 5] or (Q[k, 6] == 1 and (s % .62) > .29):
                    continue
                best = t; who = -100 - k
            for k in range(S.shape[0]):
                if u < LO[k] or u > HI[k]:
                    continue
                qx = C[0] - S[k, 0] - S[k, 2] * C[2]; qy = C[1] - S[k, 1] - S[k, 3] * C[2]; ex = dx - S[k, 2] * dz; ey = dy - S[k, 3] * dz; r = S[k, 4]; A = ex * ex + ey * ey; BB = qx * ex + qy * ey; D = BB * BB - A * (qx * qx + qy * qy - r * r)
                if D <= 0:
                    continue
                t = (-BB - math.sqrt(D)) / A
                if t <= .3 or t >= best:
                    continue
                z = C[2] + t * dz; rr = r * (1 - .012 * (z - 5)) if S[k, 9] == 0 else r
                if z < 1 and S[k, 9] == 0:
                    rr *= 1 + .35 * (1 - z) ** 2
                D = BB * BB - A * (qx * qx + qy * qy - rr * rr)
                if D <= 0:
                    continue
                t = (-BB - math.sqrt(D)) / A; z = C[2] + t * dz
                if z < S[k, 5] or z > S[k, 6] or t >= best or t <= .3:
                    continue
                best = t; who = k
            for k in range(B.shape[0]):
                qx, qy, qz = C[0] - B[k, 0], C[1] - B[k, 1], C[2] - B[k, 2]; w = B[k, 3] / B[k, 4]; A = dx * dx + dy * dy + dz * dz * w * w; BB = qx * dx + qy * dy + qz * dz * w * w; D = BB * BB - A * (qx * qx + qy * qy + qz * qz * w * w - B[k, 3] ** 2)
                if D <= 0:
                    continue
                t = (-BB - math.sqrt(D)) / A
                if t <= .3 or t >= best:
                    continue
                x, y, z = C[0] + t * dx, C[1] + t * dy, C[2] + t * dz
                if _noise((x + y) * 7, z * 7 + (x - y) * 4, k + 31) < .5:
                    continue
                best = t; who = 1000000 + k
            x, y, z = C[0] + best * dx, C[1] + best * dy, C[2] + best * dz; fog = max(0., 1 - best / 260.); sun = sx != 0
            if who == -1:                                # woods far behind: streaks and twigs, thinner higher up
                az = math.atan2(dx, dy) * 57.3; el = dz / math.hypot(dx, dy); val = 215. + 18 * _noise(az * .1, el * 4, 5); q = _noise(az * 1.9, el * 2.2, 6) * .6 + _noise(az * 4.5 + el * 9, el * 5, 8) * .4; m = .72 - el * .55
                if q < m:
                    val = val * (1 - min(1., (m - q) * 5) * .5)
            elif who == -2:
                val = 88 + 46 * (_noise(x * 2.2, y * 2.2, 1) - .5) + 40 * (_noise(x * 7, y * 7, 2) - .5) * max(0., 1 - best / 60) + 25 * (_noise(x * .25, y * .25, 3) - .5); val = val * .62 if sun and best < 60 and _shadowed(x, y, SH, sx, sy, 0.) else val; val = val * fog + 130 * (1 - fog)
            elif who >= 1000000:
                k = who - 1000000; val = B[k, 5] + 60 * (_noise((x + y) * 9, z * 9 + x * 3, k + 77) - .5)
            elif who <= -100:
                k = -100 - who; ex, ey = Q[k, 2] - Q[k, 0], Q[k, 3] - Q[k, 1]; L = math.hypot(ex, ey); s = ((x - Q[k, 0]) * ex + (y - Q[k, 1]) * ey) / L; val = Q[k, 7]
                if Q[k, 6] == 0:
                    p = s % 9.; val = val * .72 if (z % .42) < .05 else val
                    if 2 < p < 5 and 2.5 < z < 6.5:
                        val = 60 if (2.3 < p < 4.7 and 2.8 < z < 6.2) else 225
                    elif 6.5 < p < 9 and ((s // 9) % 3 == 1) and z < 7:
                        val = 215 if (p < 6.8 or p > 8.7 or z > 6.7) else 120
                else:
                    val += 20 * (_noise(s * 9, z * 1.5, int(s / .62) + 3) - .5)
                val = val * .6 if sun and _shadowed(x, y, SH, sx, sy, z) else val
            else:
                k = who; px = x - S[k, 0] - S[k, 2] * z; py = y - S[k, 1] - S[k, 3] * z; r = S[k, 4]; arc = math.atan2(py, px) * r * 12
                val = S[k, 7] * (1 + S[k, 8] * ((_noise(arc * .9, z * 1.6, k) - .5) * 1.3 + (_noise(arc * .25, z * .7, k + 9) - .5) * .9)) if S[k, 9] == 0 else S[k, 7] * (1 + .08 * (_noise(arc, z * 3, k) - .5))
                if sun:
                    val *= .72 + .42 * max(0., (px * sx + py * sy) / (max(r, .01) * math.hypot(sx, sy)))
                val = val * fog + 125 * (1 - fog)
            im[v, uu] = val; ids[v, uu] = who; dep[v, uu] = best


def make(seed, space=12., brush=1., house=True, trunks=True, furn=True, slope=.1, busy=False, fence=False):
    """space: ft between trunks on the average, over the yard and 90 ft about it; busy: 110 clumps of shrubs over eye level; fence: a pale fence round the yard. -> dict"""
    g = np.random.default_rng(seed); U = g.uniform; X, Y = YARD; pad = 90; n = int((X + 2 * pad) * (Y + 2 * pad) / space ** 2); path = route(g); P, S, true, Q, B = [], [], [], [], []; off = lambda x, y: np.hypot(path[:, 0] - x, path[:, 1] - y).min()  # noqa: E731
    for x, y in U((-pad, -pad), (X + pad, Y + pad), (n * 2, 2)):
        if len(P) >= n:
            break
        if not (off(x, y) < 2.2 or (P and np.hypot(np.array(P)[:, 0] - x, np.array(P)[:, 1] - y).min() < min(3., space * .3)) or (house and 40 < x < 76 and Y - 22 < y < Y + 6)):
            P.append((x, y))
    for x, y in P if trunks else []:
        r = min(24., 3 + g.exponential(6.)) / 24; ln = min(12., abs(g.normal(0, 4.))) if g.random() < .85 else U(6, 12); a = U(0, 2 * np.pi); lx, ly = math.tan(math.radians(ln)) * np.r_[math.cos(a), math.sin(a)]; tone = U(55, 135); rid = U(.25, .6); fork = g.random() < .15; top = U(35, 60) if not fork else U(2.5, 9)
        S.append((x, y, lx, ly, r, 0, top, tone, rid, 0, 0)); true.append((x + 5 * lx, y + 5 * ly, r, lx, ly, fork and top < 6))
        for s in (-1, 1) if fork else ():
            b = math.radians(U(7, 18)); q = np.r_[lx, ly] + s * math.tan(b) * np.r_[math.cos(a + 1.3), math.sin(a + 1.3)]; f = np.r_[x, y] + top * np.r_[lx, ly] - top * q; S.append((*f, *q, r * .72, top - .3, 45, tone, rid, 0, 0))
        if (0 < x < X and -15 < y < Y + 15) or g.random() < .3:
            for _ in range(int(U(1, 5))):
                b = U(0, 2 * np.pi); m = U(.5, 2.2); z = U(4.5, 16); q = m * np.r_[math.cos(b), math.sin(b)]; f = np.r_[x + lx * z, y + ly * z] - q * z; S.append((*f, *q, U(.03, .09), z, z + U(2, 6) / m, tone, rid, 0, 7))
    for _ in range(5 if furn else 0):
        x, y = U((5, 0), (X - 5, Y * .6)); r = U(.12, .2)
        if off(x, y) >= 2:
            S.append((x, y, 0, 0, r, 0, U(5.5, 9), U(120, 220), 0, 1, 0))
    if house:
        Q += [(40, Y - 20, 76, Y - 20, 0, 18, 0, U(150, 215)), (40, Y + 6, 40, Y - 20, 0, 18, 0, U(140, 205)), (76, Y - 20, 76, Y + 6, 0, 18, 0, U(140, 205))]; S += [(x, Y - 20.25, 0, 0, .13, 0, 17, 225, 0, 1, 0) for x in (40.5, 75.5)]; Q.append((84, Y - 8, 118, Y - 8, 0, 6., 1, U(110, 170)))
    if fence:
        Q = [(0, 24, 118, 24, 0, 6., 1, 130.), (0, 24, 0, 70, 0, 6., 1, 130.), (118, 24, 118, 70, 0, 6., 1, 130.)]
    for x, y in U((-20, -20), (X + 20, Y + 20), (int(brush * (X + 40) * (Y + 40) / 180), 2)):
        r = U(.8, 2.4)
        if off(x, y) >= r + 1:
            B.append((x, y, 0, r, U(1., 3.8), U(50, 125)))
    for x, y in U((-10, -15), (X + 10, Y + 15), (110, 2)) if busy else []:
        if off(x, y) < 2.5:
            continue
        tn = U(55, 130)
        for _ in range(int(U(5, 11))):
            b = U(0, 2 * np.pi); m = math.tan(math.radians(U(2, 25))); S.append((x + g.normal(0, .25), y + g.normal(0, .25), m * math.cos(b), m * math.sin(b), U(.02, .06), 0, U(4, 10), tn, .3, 0, 8))
        if g.random() < .5:
            B.append((x, y, U(1.5, 5), U(.8, 2.), U(.8, 2.2), U(50, 125)))
    sun = g.random() < .5; a = U(0, 2 * np.pi); sl = U(1.2, 2.2); t = lambda L, k: np.array(L, float).reshape(-1, k)  # noqa: E731
    return dict(S=t(S, 11), B=t(B, 6), Q=t(Q, 8), true=t(true, 6), path=path, slope=np.array([slope * math.cos(a + 2), slope * math.sin(a + 2)]), sun=(sl * math.cos(a), sl * math.sin(a)) if sun else (0., 0.), seed=seed)


def route(g, other=0):
    """Two or three legs up and down the yard, winding, a point every half foot"""
    X, Y = YARD; k = np.array([(6, 8), (X * .5, 14 + g.uniform(-5, 5)), (X - 8, 9), (X - 6, Y * .45), (X * .5, Y * .45 + g.uniform(-4, 4)), (8, Y * .5), (6, 12)], float)
    k = k if not other else (k * [.82, 1] + [8, 9 + 3 * other])[::-1] if other == 1 else np.array([(6, 4), (20, 30), (40, 8), (62, 36), (82, 6), (108, 30), (70, 22), (30, 20)], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(k, axis=0).T))]; t = np.arange(0, s[-1], .5)
    p = np.stack([gf(np.interp(t, s, k[:, i]), 12, mode="nearest") for i in (0, 1)], 1); w = gf(g.normal(0, 1, (len(t), 2)), 14, axis=0); return p + w / w.std() * 1.2


def held(a, p, rl=0.):
    """The phone held to bearing a, p up, rolled rl (radians) -> its right, down, forward as rows"""
    f = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)]); r = np.array([math.cos(a), -math.sin(a), 0]); d = np.cross(f, r); c, s = math.cos(rl), math.sin(rl); return np.stack([c * r + s * d, -s * r + c * d, f], 0)


def _cull(D, C, R):
    """The stems a photo can hold, nearest first, and between which columns"""
    S = D["S"]; z = S[:, 5:6] + (np.minimum(S[:, 6:7], 60) - S[:, 5:6]) * np.linspace(0, 1, 9); X = np.stack([S[:, 0:1] + S[:, 2:3] * z, S[:, 1:2] + S[:, 3:4] * z, z], -1) - C; X[..., 2] += X[..., :2] @ D["slope"]; q = X @ R.T; f = q[..., 2] > .3; k = np.maximum(q[..., 2], .3); u = np.where(f, q[..., 0] / k * F + CX, np.nan); pad = S[:, 4:5] * 1.5 / k * F + 9
    lo = np.min(np.where(f, u - pad, np.inf), 1); hi = np.max(np.where(f, u + pad, -np.inf), 1); part = f.any(1) & ~f.all(1); d = np.hypot(*(S[:, :2] - C[:2]).T); near = part & (d < 14); lo[near], hi[near] = -1, W + 1
    k = np.flatnonzero((hi >= 0) & (lo <= W) & (d < 170)); k = k[np.argsort(d[k])]; return k, lo[k], hi[k], S[(d < 75) & (S[:, 10] == 0)]


LOOKS = dict(sweep=lambda t, ph, m: m * math.radians(55 * math.sin(t / 5.5 + ph[0]) + 18 * math.sin(t / 2.1 + ph[1])), ahead=lambda t, ph, m: math.radians(8 * math.sin(t / 3 + ph[0])))      # how the phone is swung: to both sides and back, or hardly


def walk(D, k, look="sweep", line=None, laps=2, bend=BEND, off_in=5., off_deg=.5, names=True, depth=False):
    """Walk k of a wood: a photo each 1.7 ft (3 ft/s). line: along one straight line at this y. -> [dict(C, R as it was, c, r as laid, im, t, lab, hold, vis, g)] in level feet"""
    g = np.random.default_rng(1000 + D["seed"] * 7 + k)
    if line is not None:
        t = np.arange(4, 116, .5); p = np.stack([t, line + .4 * np.sin(t / 9 + k) + k * .7], 1)
    else:                                                # (each later walk goes another way)
        p = D["path"] if not k else route(np.random.default_rng(77 + k), k if k < 3 else k % 3 or 1)
    j0 = np.arange(4, len(p) - 4); j = np.concatenate([j0 if l % 2 == 0 else j0[::-1] for l in range(laps)]); sg = np.repeat([1 if l % 2 == 0 else -1 for l in range(laps)], len(j0)); q = np.arange(0, len(j), 3.4).astype(int); j, sg = j[q], sg[q]; n = len(j); t = np.arange(n) * 1.; side = 1 if k % 2 == 0 else -1; slope = D["slope"]
    al = math.exp(-1 / 30.); e = np.zeros((n, 4)); e[0] = g.normal(0, 1, 4)
    for i in range(1, n):
        e[i] = al * e[i - 1] + math.sqrt(1 - al * al) * g.normal(0, 1, 4)
    e *= np.array([off_in / 12, off_in / 12, off_in / 24, math.radians(off_deg)]) / np.array([1.4, 1.4, 1.4, 1]); out = []; ph = g.uniform(0, 6.28, 3)
    for i, m in enumerate(j):
        d = sg[i] * (p[m + 4] - p[m - 4]); a = math.atan2(d[0], d[1]) + LOOKS[look](t[i], ph, side); pt = math.radians(-6 + 10 * math.sin(t[i] / 4 + ph[2]) + g.normal(0, 4)); rl = math.radians(g.normal(0, 2.5)); C = np.r_[p[m] + sg[i] * np.array([d[1], -d[0]]) / np.hypot(*d) * .5, 5 + .35 * math.sin(t[i]) + g.normal(0, .15)]; R = held(a, pt, rl)
        if len(D["true"]) and np.hypot(*(D["true"][:, :2] - C[:2]).T).min() < 1.6:
            continue
        im, dep = np.zeros((H, 2 * W)), np.zeros((H, 2 * W)); ids = np.zeros((H, 2 * W), np.int64); kk, lo, hi, sh = _cull(D, C, R); b = D["B"]; b = b[(np.hypot(*(b[:, :2] - C[:2]).T) < 60) & (((b[:, :2] - C[:2]) @ R[2, :2]) > -3)]
        _draw(C, R, D["S"][kk], b, D["Q"], *D["sun"], *slope, bend, im, ids, dep, lo, hi, sh); im = im.reshape(H, W, 2).mean(2); ids, dep = ids[:, ::2], dep[:, ::2]; s = (ids >= 0) & (ids < 1000000); ids[s] = kk[ids[s]]
        im = cv2.GaussianBlur(im, (0, 0), g.uniform(.5, 1.3)); m_ = int(g.choice([1, 1, 1, 3, 5, 7])); im = cv2.blur(im, (m_, 1)) if m_ > 1 else im
        im = np.clip(im * math.exp(g.normal(0, .22)) + g.normal(0, 8) + g.normal(0, 3.5, im.shape), 0, 255).astype(np.uint8); jpg = cv2.imencode(".jpg", im, [1, 80])[1]
        c = C + e[i, :3] + g.normal(0, .4 / 12, 3); r = held(a + e[i, 3] + math.radians(g.normal(0, .1)), pt + math.radians(g.normal(0, .1)), rl + math.radians(g.normal(0, .1))); c[2] += slope @ C[:2]; o = dict(C=C + np.r_[0, 0, slope @ C[:2]], R=R, c=c, r=r, im=cv2.imdecode(jpg, 0), jpg=jpg, t=float(t[i]))
        o["hold"], o["vis"] = _seen(D, C, R, dep); o["lab"] = _named(D, ids) if names else None
        if depth:                                        # (as the phone's: 72 x 128 cells of range, a third of them holes, none past 26 ft)
            v, u = (np.arange(128) + .5) * H / 128, (np.arange(72) + .5) * W / 72; f = np.hypot((u - CX) / F, 1)[None] + 0 * v[:, None]; z = dep[v.astype(int)][:, u.astype(int)] * np.hypot(f, ((v - CY) / F)[:, None]); z *= 1 + g.normal(0, .012, z.shape); o["g"] = np.where((z < 26) & (g.random(z.shape) > .33), z, 0)
        out.append(o)
    return out


def _seen(D, C, R, dep):
    """Which trunks a photo holds within 25 ft, and how much of each it shows (nothing standing before it)"""
    T, sl = D["true"], D["slope"]
    if not len(T):
        return np.zeros(0, int), np.zeros(0)
    v = T[:, :2] - C[:2]; d = np.hypot(*v.T); b = (np.arctan2(v[:, 0], v[:, 1]) - math.atan2(R[2, 0], R[2, 1]) + math.pi) % (2 * math.pi) - math.pi; hold = np.flatnonzero((d < 25) & (np.abs(b) < math.radians(17))); vis = []
    for t in hold:
        z = C[2] + (np.linspace(-.2, .12, 13) - v[t] @ sl / d[t]) * d[t]; X = np.stack([T[t, 0] + T[t, 3] * (z - 5), T[t, 1] + T[t, 4] * (z - 5), z], 1) - C; X[:, 2] += X[:, :2] @ sl; q = X @ R.T; u, w = q[:, 0] / q[:, 2] * F + CX, q[:, 1] / q[:, 2] * F + CY; o = (u > 0) & (u < W) & (w > 0) & (w < H) & (z > .3)
        vis.append((np.abs(dep[w[o].astype(int), u[o].astype(int)] - q[o, 2]) < T[t, 2] + .6).mean() if o.sum() >= 5 else 0)
    return hold, np.array(vis)


def _named(D, ids):
    """The names a labeller that errs nowhere would give, 72 x 128, as codes into KINDS: a limb is its tree's, and the woods far behind are trees"""
    i = ids[(np.arange(128) * 5 + 2)][:, ((np.arange(72) + .5) * W / 72).astype(int)]; S = D["S"]; o = np.full(i.shape, KINDS.index("tree"), np.uint8); o[i == -2] = KINDS.index("grass"); o[i >= 1000000] = KINDS.index("shrub")
    for k in range(len(D["Q"])):
        o[i == -100 - k] = KINDS.index("fence" if D["Q"][k, 6] == 1 else "building")
    s = (i >= 0) & (i < 1000000)
    if s.any():
        k = i[s]; o[s] = np.where(S[k, 9] == 1, KINDS.index("other solid"), np.where(S[k, 10] == 8, KINDS.index("shrub"), KINDS.index("tree")))
    return o


def _one(j):
    return walk(*j[:-1], depth=j[-1])


def grow(space, seed, walks=3, look="sweep", line=None, laps=2, bend=BEND, depth=False, each=lambda f, j: [f(x) for x in j], **k):
    """-> the wood, its walks, and the ground each walk saw: points within 14 ft of it, 2 in off, each walk's some inches high or low. each: how the walks are drawn, one by one or by several processes"""
    D = make(seed, space, **k); W_ = each(_one, [(D, i, look, line, laps, bend, depth) for i in range(walks)]); g = np.random.default_rng(seed + 5); E = []
    for L in W_:
        c = np.array([p["C"][:2] for p in L]); q = c[g.integers(len(c), size=8000)] + g.uniform(-14, 14, (8000, 2)); E.append(np.c_[q, q @ D["slope"] + g.normal(0, 2 / 12, len(q)) + g.normal(0, .15)])
    return D, W_, E


def truth(D):
    """The stems, both arms of a forked one, 5 ft up -> (x, y, half thickness)"""
    S = D["S"]; S = S[(S[:, 10] == 0) & (S[:, 6] > 4) & (np.hypot(S[:, 2], S[:, 3]) < .45)] if len(S) else S; return np.c_[S[:, :2] + S[:, 2:4] * 5, S[:, 4]].reshape(-1, 3)


def known(D, W_, least=4):
    """The trunks that 4 photos show, within 20 ft of one"""
    T = D["true"]; n = np.zeros(len(T)); C = np.array([p["C"][:2] for L in W_ for p in L])
    for L in W_:
        for p in L:
            n[p["hold"][p["vis"] > .7]] += 1
    return (n >= least) & (np.hypot(T[:, 0, None] - C[None, :, 0], T[:, 1, None] - C[None, :, 1]).min(1) < 20) if len(T) else np.zeros(0, bool)


def kinds(D, P):
    """What each place told stands on: 0 a stem or a post (within 15 in), 1 a bush or a clump of shrubs, 2 a wall or a fence, 3 from 15 in to 3 ft beside a stem, 4 nothing"""
    X, B, S = truth(D), D["B"], D["S"][D["S"][:, 10] == 8]; o = []; far = lambda A, u: np.hypot(*(A[:, :2] - u).T).min() if len(A) else 99.  # noqa: E731
    for u in np.asarray(P, float).reshape(-1, 2):
        d = far(X, u); b = min((np.hypot(*(B[:, :2] - u).T) - B[:, 3]).min() if len(B) else 99., far(S[:, :2] + 4 * S[:, 2:4], u)); w = 99.
        for q in D["Q"]:
            e = q[2:4] - q[:2]; w = min(w, float(np.hypot(*(q[:2] + np.clip((u - q[:2]) @ e / (e @ e), 0, 1) * e - u))))
        o.append(0 if d < 1.25 else 1 if b < .5 else 2 if w < 1.25 else 3 if d < 3 else 4)
    return np.array(o, int)
