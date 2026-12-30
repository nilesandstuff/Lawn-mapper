"""Made-up woods of trunk_woods.py, no picture drawn: rays along 14 rows a photo say what each stem shows. -> <name>.pkl"""
import sys, math, pickle, time
sys.path.insert(0, "/tmp/claude-0/s/403355641628/scratchpad/wt6/scan/tools")
import numpy as np
from numba import njit
import trunk_woods as W

PX = 1 / 894.                                   # one pixel of the 1280 picture, rad
NC = 561; AZ = (np.arange(NC) - NC // 2) * PX * 1.0
ROWS = np.arange(-.24, .42, .05)                # rise by run from the middle line (which follows the ground)


@njit(cache=True)
def cast(C, a0, S, B, Q, AZ, SL, ids, dep):
    """C height over the ground; SL slopes over the GROUND (sheared frame)"""
    for r in range(len(SL)):
        for c in range(len(AZ)):
            a = a0 + AZ[c]; dx, dy, dz = math.sin(a), math.cos(a), SL[r]; best = 1e9; who = -1
            if dz < -1e-4:
                best = -C[2] / dz; who = -2
            for k in range(Q.shape[0]):
                ex, ey = Q[k, 2] - Q[k, 0], Q[k, 3] - Q[k, 1]; L = math.hypot(ex, ey); nx, ny = -ey / L, ex / L; dn = dx * nx + dy * ny
                if abs(dn) < 1e-6: continue
                t = ((Q[k, 0] - C[0]) * nx + (Q[k, 1] - C[1]) * ny) / dn
                if t <= .2 or t >= best: continue
                s = ((C[0] + t * dx - Q[k, 0]) * ex + (C[1] + t * dy - Q[k, 1]) * ey) / L; z = C[2] + t * dz
                if s < 0 or s > L or z < Q[k, 4] or z > Q[k, 5] or (Q[k, 6] == 1 and (s % .62) > .29): continue
                best = t; who = -100 - k
            for k in range(S.shape[0]):
                qx = C[0] - S[k, 0] - S[k, 2] * C[2]; qy = C[1] - S[k, 1] - S[k, 3] * C[2]; ex = dx - S[k, 2] * dz; ey = dy - S[k, 3] * dz; rr = S[k, 4]; A = ex * ex + ey * ey; BB = qx * ex + qy * ey
                D = BB * BB - A * (qx * qx + qy * qy - rr * rr)
                if D <= 0: continue
                t = (-BB - math.sqrt(D)) / A; z = C[2] + t * dz
                if t <= .3 or t >= best or z < S[k, 5] or z > S[k, 6]: continue
                best = t; who = k
            for k in range(B.shape[0]):
                qx, qy, qz = C[0] - B[k, 0], C[1] - B[k, 1], C[2] - B[k, 2]; w = B[k, 3] / B[k, 4]; A = dx * dx + dy * dy + dz * dz * w * w; BB = qx * dx + qy * dy + qz * dz * w * w; D = BB * BB - A * (qx * qx + qy * qy + qz * qz * w * w - B[k, 3] ** 2)
                if D <= 0: continue
                t = (-BB - math.sqrt(D)) / A
                if t <= .3 or t >= best: continue
                x, y, z = C[0] + t * dx, C[1] + t * dy, C[2] + t * dz
                if W._noise((x + y) * 7, z * 7 + (x - y) * 4, k + 31) < .5: continue
                best = t; who = 1000000 + k
            ids[r, c] = who; dep[r, c] = best


def sticks(D, g):
    """Things that are no trunk and that a detector may take for one, each at a fixed place: corners, window sides, fence posts, a stem in a bush -> (x, y, half thickness, from, to)"""
    o = []; U = g.uniform
    for q in D["Q"]:
        L = math.hypot(q[2] - q[0], q[3] - q[1]); step = 8. if q[6] == 1 else 4.5
        for s in np.arange(0, L + .1, step):
            o.append((q[0] + (q[2] - q[0]) * s / L, q[1] + (q[3] - q[1]) * s / L, U(.1, .3), 0, min(q[5], 12)))
    for b in D["B"]:
        if b[4] > 1.6: o.append((*(b[:2] + g.normal(0, b[3] * .4, 2)), U(.06, .2), 0, b[4]))
    return np.array(o, float).reshape(-1, 5)


def one(j):
    D, k, laps, ST = j; g = np.random.default_rng(1000 + D["seed"] * 7 + k)
    p = D["path"] if not k else W.route(np.random.default_rng(77 + k), k if k < 3 else k % 3 or 1); p = p + (g.normal(0, 1.2, 2) if k >= 3 else 0)
    j0 = np.arange(4, len(p) - 4); jj = np.concatenate([j0 if l % 2 == 0 else j0[::-1] for l in range(laps)]); sg = np.repeat([1 if l % 2 == 0 else -1 for l in range(laps)], len(j0)); q = np.arange(0, len(jj), 3.4).astype(int)[:700]; jj, sg = jj[q], sg[q]; n = len(jj); t = np.arange(n) * 1.; side = 1 if k % 2 == 0 else -1; slope = D["slope"]
    al = math.exp(-1 / 30.); e = np.zeros((n, 4)); e[0] = g.normal(0, 1, 4)
    for i in range(1, n): e[i] = al * e[i - 1] + math.sqrt(1 - al * al) * g.normal(0, 1, 4)
    e *= np.array([5 / 12, 5 / 12, 5 / 24, math.radians(.5)]) / np.array([1.4, 1.4, 1.4, 1]); ph = g.uniform(0, 6.28, 3); up = np.repeat(g.random(n // 15 + 1) < .35, 15)[:n]; out = []; lift = 0.
    S = D["S"]; T = S[(S[:, 10] == 0) & (S[:, 9] == 0)]
    for i, m in enumerate(jj):
        d = sg[i] * (p[m + 4] - p[m - 4]); a = math.atan2(d[0], d[1]) + W.LOOKS["sweep"](t[i], ph, side); pt = -6 + 10 * math.sin(t[i] / 4 + ph[2]) + g.normal(0, 4) + (28 if up[i] else 0); C = np.r_[p[m] + sg[i] * np.array([d[1], -d[0]]) / np.hypot(*d) * .5, 5 + .35 * math.sin(t[i]) + g.normal(0, .15)]
        if np.hypot(T[:, 0] - C[0], T[:, 1] - C[1]).min(initial=99) < 1.6: continue
        gr = slope @ [math.sin(a), math.cos(a)]; el = np.degrees(np.arctan(ROWS + gr)); ok = (el > pt - 34) & (el < pt + 34); dd = np.hypot(S[:, 0] - C[0], S[:, 1] - C[1]); b = (np.arctan2(S[:, 0] - C[0], S[:, 1] - C[1]) - a + math.pi) % (2 * math.pi) - math.pi; kk = np.flatnonzero((dd < 130) & ((np.abs(b) < .5) | (dd < 14))); kk = kk[np.argsort(dd[kk])]; B = D["B"]; B = B[np.hypot(B[:, 0] - C[0], B[:, 1] - C[1]) < 60]
        ids = np.zeros((len(ROWS), NC), np.int64); dep = np.zeros((len(ROWS), NC)); cast(C, a, S[kk], B, D["Q"], AZ, ROWS, ids, dep); s = (ids >= 0) & (ids < 1000000); ids[s] = kk[ids[s]]; it = []
        if ok.sum() >= 4:
            for u in np.unique(ids[ok][s[ok]]):
                want = got = 0; L = []; R = []; Y = []
                r = S[u, 4]
                for ro in np.flatnonzero(ok):       # rows where it should be, and shows
                    z = C[2] + ROWS[ro] * dd[u]; x0, y0 = S[u, 0] + S[u, 2] * z - C[0], S[u, 1] + S[u, 3] * z - C[1]
                    if z < S[u, 5] or z > S[u, 6]: continue
                    dr = math.hypot(x0, y0); br = (math.atan2(x0, y0) - a + math.pi) % (2 * math.pi) - math.pi; hw = math.asin(min(.9, r / dr))
                    if br - hw < AZ[0] or br + hw > AZ[-1]: continue
                    want += 1; c = np.flatnonzero(ids[ro] == u)
                    if len(c) * PX > .55 * 2 * hw: got += 1; L.append(AZ[c[0]] - PX / 2); R.append(AZ[c[-1]] + PX / 2); Y.append(ROWS[ro])
                if want >= 4 and got >= 3:
                    Y = np.array(Y); A = np.c_[np.ones(len(Y)), Y + .04]; l, h = (np.linalg.lstsq(A, np.array(v), rcond=None)[0] for v in (L, R)); it.append((u, (l[0] + h[0]) / 2, h[0] - l[0], (l[1] + h[1]) / 2, got / want, dd[u], Y.max() - Y.min(), 2 * r / dd[u] / PX))
            for w, x in enumerate(ST):                # is a false thing in sight?
                v = x[:2] - C[:2]; dr = math.hypot(*v); br = (math.atan2(*v) - a + math.pi) % (2 * math.pi) - math.pi
                if dr > 60 or abs(br) > .3: continue
                z = C[2] + ROWS * dr; q_ = ok & (z > x[3]) & (z < x[4]); c = int(round(br / PX)) + NC // 2
                if q_.sum() >= 3 and (dep[q_, c] > dr - 1.2 - (2.5 if w >= 0 else 0)).mean() > .5: it.append((-1 - w, br, 2 * x[2] / dr, 0., 1., dr, .4, 2 * x[2] / dr / PX))
        c = C + e[i, :3] + g.normal(0, .4 / 12, 3); c[2] += slope @ C[:2]
        out.append(dict(c=c, m=a + e[i, 3] + math.radians(g.normal(0, .14)), t=float(t[i]), it=np.array(it, float).reshape(-1, 8), ok=int(ok.sum()), C=C, a=a))
    return out


KINDS = dict(brushy=dict(space=12., slope=.15, brush=3), busy=dict(space=15., slope=.1, busy=True), dense=dict(space=8., slope=.2, brush=1.5), bare=dict(space=12., slope=.15, brush=3, trunks=False, busy=True))
if __name__ == "__main__":
    import multiprocessing as mp
    t0 = time.time()
    for spec in sys.argv[1:]:
        kind, seed = spec.split(":"); K = dict(KINDS[kind]); D = W.make(int(seed), K.pop("space"), **K); ST = sticks(D, np.random.default_rng(int(seed) + 3))
        with mp.get_context("fork").Pool(4) as p: R = p.map(one, [(D, k, 7, ST) for k in range(5)], chunksize=1)
        pickle.dump(dict(D=D, R=R, ST=ST), open(f"{kind}{seed}.pkl", "wb")); P = [q for r in R for q in r]
        print(spec, [len(r) for r in R], "stems seen a photo", np.mean([(q["it"][:, 0] >= 0).sum() for q in P]).round(1), "of 700", len(D["true"]), len(ST), "false things a photo", np.mean([(q["it"][:, 0] < 0).sum() for q in P]).round(1), f"{time.time() - t0:.0f} s", flush=True)
