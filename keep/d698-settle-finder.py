"""Detections drawn from the truth, and two ways to make trunks of them: A the plain vote map of trunk_vote.py as it is; B tracks along a spell, then crossing between spells."""
import os, sys, math, pickle, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, "/tmp/claude-0/s/403355641628/scratchpad/wt6/scan/tools")
import numpy as np
from numba import njit
import trunk_vote as TV, trunk_stripes as TS, trunk_woods as W

PX = 1 / 894.; RB, LB, K = TV.RB, TV.LB, len(TV.RB); D2R = math.pi / 180
MERGED = [0]
BARS = (4, 6, 8, 10, 12, 15, 20, 25, 30, 35, 40, 50, 60, 80, 100)


def draw(w, rec, lam, kind, sig, seed, blind=0.):
    """rec: share of plainly seen trunks (14 px and wider, 0.7 shown) outlined; lam: false ones a photo; kind: 'random', 'stick', 'half'; sig px an edge -> walks of photos for the finder, and the rates as they came out"""
    g = np.random.default_rng(seed); D, ST = w["D"], w["ST"]; S = D["S"]; nS = len(S); typ = np.where(S[:, 9] == 1, 1, S[:, 10]).astype(int); lg = math.log(rec / (1 - rec)); eT = g.normal(0, .8, nS); q = np.exp(g.normal(0, 1., nS + len(ST))); ls, lr = (lam if kind == "stick" else lam / 2 if kind == "half" else 0), (lam if kind == "random" else lam / 2 if kind == "half" else 0)
    tot = n = 0
    for R in w["R"]:
        for p in R:
            it = p["it"]; u = it[:, 0].astype(int); fk = (u < 0) | (typ[u] != 0); fk &= (it[:, 7] > 4) & (np.abs(it[:, 3]) < .4); tot += q[np.where(u < 0, nS - 1 - u, u)][fk].sum(); n += 1
    c = ls * n / max(tot, 1e-9); out = []; stat = np.zeros(6)
    for wi, R in enumerate(w["R"]):
        P = []; ok = [p for p in R if p["ok"] >= 4]; sp = TS.spells_of(np.array([p["t"] for p in ok]), np.zeros(len(ok)))
        for k, L in enumerate(sp):
            eS = {}; xo, xa = g.normal(0, blind * 4 / 12, 3) * [1, 1, 0], g.normal(0, blind * .4 * D2R)
            for i in L:
                p = ok[i]; s = []
                for x in p["it"]:
                    u = int(x[0]); w_ = x[7]
                    if u >= 0 and typ[u] == 0:
                        f = np.clip((w_ - 4) / 10, 0, 1) * np.clip((x[4] - .3) / .4, 0, 1); pr = f / (1 + math.exp(-(lg * 1.2 + eT[u] + eS.setdefault(u, g.normal(0, .8))))); plain = f >= 1; hit = g.random() < pr; stat += (plain, plain and hit, hit, 0, 0, 0)
                    else:
                        pr = min(.8, c * q[nS - 1 - u if u < 0 else u]) if w_ > 4 and abs(x[3]) < .4 else 0; hit = g.random() < pr; stat[3] += hit
                    if hit:
                        l, r = g.normal(0, 1, 2) * np.where(g.random(2) < .25, 2.7, .8) * sig * PX; wd = x[2] + r - l
                        if wd > 2 * PX: s.append((x[1] + (l + r) / 2, wd, x[3] + g.normal(0, 2 * sig * PX), 1., u))
                s.sort(key=lambda v: v[0] - v[1] / 2); z = []
                for v in s:                       # touching outlines come out as one, 6 times in 10
                    if z and v[0] - v[1] / 2 - (z[-1][0] + z[-1][1] / 2) < 4 * PX and g.random() < .6:
                        e_ = z.pop(); A_, B_ = min(e_[0] - e_[1] / 2, v[0] - v[1] / 2), max(e_[0] + e_[1] / 2, v[0] + v[1] / 2); z.append(((A_ + B_) / 2, B_ - A_, (e_[2] + v[2]) / 2, 1., e_[4])); MERGED[0] += 1
                    else: z.append(v)
                s = z
                for _ in range(g.poisson(lr)): s.append((g.uniform(-.3, .3), math.exp(g.uniform(math.log(5), math.log(80))) * PX, g.normal(0, .1), 1., -99999)); stat[4] += 1
                stat[5] += 1; s = np.array(s, float).reshape(-1, 5); sp_ = (-.31 + g.exponential(.015), .31 - g.exponential(.015)); s = s[(s[:, 0] - s[:, 1] / 2 > sp_[0]) & (s[:, 0] + s[:, 1] / 2 < sp_[1])]; P.append(dict(c=p["c"] + xo, m=p["m"] + xa, t=p["t"], spell=k, s=s[:, :4], who=s[:, 4], span=sp_, k=0., bare=False, edges=0))
        out.append(P)
    return out, dict(rec=stat[1] / max(stat[0], 1), true=stat[2] / stat[5], stick=stat[3] / stat[5], rand=stat[4] / stat[5])


# ------------------------------------------------------------- B

@njit(cache=True)
def sc2(x, y, ks, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, sc, ph):
    """The log odds of one spell at a place, for the thicknesses ks[0] to ks[1]-1. A photo where a wider detection covers the bearing is silent. -> photos that speak"""
    sc[:] = 0; ph[:] = 0; held = 0
    for p in range(len(cx)):
        dx, dy = x - cx[p], y - cy[p]; d2 = dx * dx + dy * dy
        if d2 > 45. * 45 or d2 < 4: continue
        b = (math.atan2(dx, dy) - m[p] + math.pi) % (2 * math.pi) - math.pi
        if b < lo[p] + .02 or b > hi[p] - .02: continue
        d = math.sqrt(d2); held += 1; tol = TB + TI / d; Pd0 = PD * min(1., max(.35, 1.2 - .02 * d)); n = SP[p + 1] - SP[p]
        for k in range(ks[0], ks[1]):
            w = 2 * RB[k] / d
            if w > .4 or w < .004: continue
            Pd = Pd0 * min(1., (w / .00112 - 4) / 10) if w / .00112 < 14 else Pd0
            if Pd < .03: Pd = .03
            g = .16 + .002 * d / RB[k] + SW / w; hit = False; cov = False; near = 0
            for s in range(SP[p], SP[p + 1]):
                e = abs(SS[s, 0] - b); lw = abs(math.log(SS[s, 1] / w))
                if lw < g:
                    near += 1
                    if e < tol and not used[s]: hit = True
                if e + w / 2 < SS[s, 1] / 2 + .3 * tol and lw > .2: cov = True
            if hit:
                p0 = max(min(.6, near * 2 * tol / .6), .025); sc[k] += math.log((Pd + (1 - Pd) * p0) / p0); ph[k] += 1
            elif not cov: sc[k] += math.log(1 - Pd)
    return held


@njit(cache=True)
def best2(x, y, k0, slide, st, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, out):
    """A spell's best within the slide and a thickness either way -> out: score, x, y, photos with it, photos that hold it, k"""
    K = len(RB); sc = np.zeros(K); ph = np.zeros(K); ks = (max(0, k0 - 1), min(K, k0 + 2)); out[0] = -99; out[4] = 0; n = int(slide / st + .01)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if i * i + j * j > (n + .3) ** 2: continue
            h = sc2(x + i * st, y + j * st, ks, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, sc, ph)
            if h == 0: continue
            for k in range(ks[0], ks[1]):
                v = sc[k] - .05 * math.sqrt(i * i + j * j)
                if v > out[0]: out[0] = v; out[1] = x + i * st; out[2] = y + j * st; out[3] = ph[k]; out[4] = h; out[5] = k


@njit(cache=True)
def pairs(cx, cy, m, lo, hi, SS, SP, RB, SW, TBR, out):
    """Two photos' detections whose bearings cross 2.5 to 45 ft off with one thickness -> (x, y, k)"""
    N = 0; lb0 = math.log(RB[0]); 
    for i in range(len(cx)):
        for j in range(i + 1, len(cx)):
            bx, by = cx[j] - cx[i], cy[j] - cy[i]
            if bx * bx + by * by < 1.: continue
            for a in range(SP[i], SP[i + 1]):
                A = m[i] + SS[a, 0]; ux, uy = math.sin(A), math.cos(A)
                for b in range(SP[j], SP[j + 1]):
                    B = m[j] + SS[b, 0]; vx, vy = math.sin(B), math.cos(B); cr = ux * vy - uy * vx
                    if abs(cr) < .05: continue
                    t = (bx * vy - by * vx) / cr; s = (bx * uy - by * ux) / cr
                    if t < 2.5 or s < 2.5 or t > 45 or s > 45: continue
                    r1, r2 = SS[a, 1] * t / 2, SS[b, 1] * s / 2
                    if abs(math.log(r1 / r2)) > .25 + SW * 1.4 / min(SS[a, 1], SS[b, 1]) + .02 / abs(cr): continue
                    r = math.sqrt(r1 * r2); k = int(round((math.log(r) - lb0) / .2))
                    if k < -1 or k > len(RB): continue
                    if N < len(out): out[N, 0] = cx[i] + t * ux; out[N, 1] = cy[i] + t * uy; out[N, 2] = min(max(k, 0), len(RB) - 1); N += 1
    return N


@njit(cache=True)
def tracks(H, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, out):
    """Each pair's place asked of its own spell, one step about -> out rows (x, y, k, score, photos)"""
    o = np.zeros(6)
    for i in range(len(H)):
        best2(H[i, 0], H[i, 1], int(H[i, 2]), .3, .3, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, o); out[i, 0] = o[1]; out[i, 1] = o[2]; out[i, 2] = o[5]; out[i, 3] = o[0]; out[i, 4] = o[3]


@njit(cache=True)
def asked(X, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, slide, out):
    o = np.zeros(6); x0, x1, y0, y1 = cx.min() - 45, cx.max() + 45, cy.min() - 45, cy.max() + 45
    for i in range(len(X)):
        out[i] = 0
        if X[i, 0] < x0 or X[i, 0] > x1 or X[i, 1] < y0 or X[i, 1] > y1: continue
        best2(X[i, 0], X[i, 1], int(X[i, 2]), slide, .3, cx, cy, m, lo, hi, SS, SP, used, RB, TB, TI, SW, PD, o)
        if o[4] > 0: out[i] = o


class B:
    """The finder B over spells S (trunk_vote.Spell). sig: the detector's edge error it is told, px; pd: the share it is told to expect"""
    FL = -2.5
    def __init__(s, S, sig=3., pd=.5, slide=.75):
        s.S, s.pd, s.slide, s.memo = S, pd, slide, {}; s.TB = (.2 + .05 * sig) * D2R; s.TI = 2 / 12; s.SW = 1.2 * sig * 1.414 * PX; s.arg = [(q.arg[0], q.arg[1], q.arg[2], q.arg[3], q.arg[4], q.SS, q.SP) for q in S]; s.free = [np.zeros(len(q.SS), bool) for q in S]; s.C = np.array([q.C.mean(0) for q in S]).reshape(-1, 2); buf = np.zeros((400000, 3)); T = []
        g = np.random.default_rng(5); M_ = 150; one = np.zeros((M_, 6)); R = []
        for i, q in enumerate(S):
            X = np.c_[q.C[g.integers(len(q.C), size=M_)] + g.uniform(-32, 32, (M_, 2)), g.integers(K, size=M_)]; s.ask1(i, X, one); o = one[:, 4] > 0; R.append(np.c_[np.full(o.sum(), i), one[o, 4], s.dbin(i, X[o]), X[o, 2] // 2, np.maximum(one[o, 0], s.FL)])
        R = np.concatenate(R); c = R[:, 1:4].astype(int); sp = R[:, 0].astype(int); y = R[:, 4]; hk = np.zeros((13, 6, 2)); np.add.at(hk, (c[:, 0], c[:, 2]), np.c_[y, np.ones(len(y))]); m0 = y.mean(); hk = (hk[..., 0] + 20 * m0) / (hk[..., 1] + 20); t = np.zeros((13, 5, 6, 2)); np.add.at(t, (c[:, 0], c[:, 1], c[:, 2]), np.c_[y, np.ones(len(y))]); s.tab = (t[..., 0] + 20 * hk[:, None]) / (t[..., 1] + 20); e = y - s.tab[c[:, 0], c[:, 1], c[:, 2]]; s.off = np.bincount(sp, e, len(S)) / (np.bincount(sp, minlength=len(S)) + 40)
        for i, q in enumerate(S):
            n = pairs(*s.arg[i], RB, s.SW, s.TB, buf); H = buf[:n].copy()
            if not n: continue
            H = np.unique(np.c_[np.round(H[:, :2] / .4) * .4, H[:, 2]], axis=0); o = np.zeros((len(H), 5)); tracks(H, *s.arg[i], s.free[i], RB, s.TB, s.TI, s.SW, pd, o); o = o[(o[:, 3] > 2.) & (o[:, 4] >= 2)]; o = o[np.argsort(-o[:, 3])]; keep = []
            for r in o:
                if len(keep) >= 40: break
                if all((r[0] - k[0]) ** 2 + (r[1] - k[1]) ** 2 > .8 ** 2 or abs(r[2] - k[2]) > 1 for k in keep): keep.append(r)
            T += [(*r, i) for r in keep]
        s.T = np.array(T, float).reshape(-1, 6)

    def dbin(s, i, X):
        return np.searchsorted([10, 18, 26, 35], np.hypot(X[..., 0] - s.C[i, 0], X[..., 1] - s.C[i, 1]))

    def ask1(s, i, X, out, used=None, slide=None):
        asked(X, *s.arg[i], s.free[i] if used is None else used, RB, s.TB, s.TI, s.SW, s.pd, s.slide if slide is None else slide, out)

    def refine(s, at, use):
        """The place by all its bearings, each spell worth what its laying lets it be: 3 in and half a degree -> x, y"""
        u = np.array(at, float); n = {}
        for i, *_ in use: n[i] = n.get(i, 0) + 1
        for _ in range(4):
            H, h = np.eye(2) * 1e-3, np.zeros(2)
            for i, p, z, *_ in use:
                q = s.S[i]; az = q.arg[2][p] + q.SS[z, 0]; nn = np.array([math.cos(az), -math.sin(az)]); d = math.hypot(*(u - q.C[p])); e = nn @ (u - q.C[p]); v = (.25 ** 2 + (d * .009) ** 2) * n[i]; ww = 1 / v / (1 + (e / (.3 + .01 * d)) ** 2); H += ww * np.outer(nn, nn); h += ww * nn * e
            u = u - np.linalg.solve(H, h)
        return u

    def ask(s, u, r, spells):
        """A place asked of some spells -> score, photos that hold it, how sure (in)"""
        X = np.array([[u[0], u[1], np.abs(LB - math.log(r)).argmin()]], float); o = np.zeros((1, 6)); tot = 0.; held = 0; I = np.zeros((2, 2))
        for i in spells:
            s.ask1(i, X, o)
            if o[0, 4] <= 0: continue
            tot += max(o[0, 0], s.FL) - s.tab[int(o[0, 4]), s.dbin(i, X[0]), int(X[0, 2]) // 2] - s.off[i]; held += int(o[0, 4]); q = s.S[i]; v = u - q.C; d = np.hypot(*v.T); az = np.arctan2(v[:, 0], v[:, 1]); g = (TV.wrap(az - q.arg[2]) > q.arg[3] + .02) & (TV.wrap(az - q.arg[2]) < q.arg[4] - .02) & (d < 45) & (d > 2); y = np.stack([np.cos(az[g]), -np.sin(az[g])], 1) / ((s.TB + s.TI / d[g]) * d[g])[:, None]; I += y.T @ y
        return tot, held, TV.sure(I)

    def seek(s, only=None, least=6., cap=400):
        """Places, strongest first; only: spells that take part (bool)"""
        on = np.ones(len(s.S), bool) if only is None else only; T = s.T[on[s.T[:, 5].astype(int)]] if len(s.T) else s.T; F = []
        if not len(T): return F
        o = np.argsort(T[:, 0]); T = T[o]; sup = np.zeros(len(T))           # tracks of other spells that lie by it
        for i in range(len(T)):
            a, b = np.searchsorted(T[:, 0], [T[i, 0] - 1.2, T[i, 0] + 1.2]); Q = T[a:b]; q = Q[(np.hypot(Q[:, 0] - T[i, 0], Q[:, 1] - T[i, 1]) < 1.2) & (np.abs(Q[:, 2] - T[i, 2]) <= 1)]; v = {}
            for r in q: v[r[5]] = max(v.get(r[5], 0), r[3])
            sup[i] = sum(v.values())
        o = np.argsort(-sup); X = []; cell = {}
        for i in o:
            r = T[i]; c = (int(r[0] // .6), int(r[1] // .6)); 
            if any((r[0] - z[0]) ** 2 + (r[1] - z[1]) ** 2 < .6 ** 2 and abs(r[2] - z[2]) <= 1 for a in (-1, 0, 1) for b in (-1, 0, 1) for z in cell.get((c[0] + a, c[1] + b), ())): continue
            cell.setdefault(c, []).append(r); X.append(r[:3])
            if len(X) >= 1500: break
        X = np.array(X); idx = np.flatnonzero(on); key = [tuple(np.round(x * 100).astype(int)) for x in X]; new = [i for i, k in enumerate(key) if k not in s.memo]
        if new:
            Y = np.zeros((len(s.S), len(new), 6))
            for i in range(len(s.S)): s.ask1(i, X[new], Y[i])
            for n, i in enumerate(new): s.memo[key[i]] = Y[:, n].astype(np.float32)
        A = np.stack([s.memo[k][idx] for k in key]).astype(float)
        s.X, s.A, s.idx = X, A, idx; used = {i: np.zeros(len(s.S[i].SS), bool) for i in idx}
        DB = np.stack([s.dbin(i, X) for i in idx], 1); KB = (X[:, 2] // 2).astype(int); tot = lambda j: np.where(A[j, :, 4] > 0, np.maximum(A[j, :, 0], s.FL) - s.tab[A[j, :, 4].astype(int), DB[j], KB[j]] - s.off[idx], 0)  # noqa: E731
        V = np.array([tot(j).sum() for j in range(len(X))]); dirty = {j: set() for j in range(len(X))}; rng = np.array([[(X[j, 0] - s.C[i, 0]) ** 2 + (X[j, 1] - s.C[i, 1]) ** 2 < 70 ** 2 for i in idx] for j in range(len(X))]); one = np.zeros((1, 6))
        while len(F) < cap:
            j = int(V.argmax())
            if V[j] < least: break
            if dirty[j]:                                                       # asked again with what is spoken for
                for a in dirty[j]:
                    s.ask1(idx[a], X[j:j + 1], one, used[idx[a]]); A[j, a] = one[0]
                dirty[j] = set(); V[j] = tot(j).sum(); continue
            G = tot(j); a_ = np.flatnonzero((A[j, :, 0] > 0) & (A[j, :, 3] > 0)); ph = int(A[j, a_, 3].sum()); V0, V[j] = V[j], -1e9
            if ph < 4: continue
            I = np.zeros((2, 2)); use = []; wd = []
            for a in a_:
                i = idx[a]; q = s.S[i]; x1, y1, k1 = A[j, a, 1], A[j, a, 2], int(A[j, a, 5]); dx, dy = x1 - q.C[:, 0], y1 - q.C[:, 1]; d = np.hypot(dx, dy); az = np.arctan2(dx, dy); b = TV.wrap(az - q.arg[2]); pi = np.searchsorted(q.SP, np.arange(len(q.SS)), "right") - 1; w_ = 2 * RB[k1] / d[pi]; eb = np.abs(q.SS[:, 0] - b[pi]); hit = (eb < s.TB + s.TI / d[pi]) & (np.abs(np.log(q.SS[:, 1] / w_)) < .16 + .002 * d[pi] / RB[k1] + s.SW / w_ + .1) & ~used[i] & (d[pi] < 45)
                for p in np.unique(pi[hit]):
                    z = np.flatnonzero(hit & (pi == p)); z = z[eb[z].argmin()]; use.append((i, p, z, x1, y1)); wd.append(q.SS[z, 1] * d[p] / 2); v = np.array([math.cos(az[p]), -math.sin(az[p])]) / ((s.TB + s.TI / d[p]) * d[p]); I += np.outer(v, v)
            touched = {}
            for i, p, z, *_ in use: used[i][z] = True; touched.setdefault(i, 0); touched[i] += 1
            for a in np.flatnonzero(np.isin(idx, list(touched))):
                for h in np.flatnonzero(rng[:, a]): dirty[h].add(a)
            wts = A[j, a_, 0] + .1; at = np.average(A[j, a_, 1:3], axis=0, weights=wts); two = sum(n >= 2 for n in touched.values()); g_ = np.sort(G)[::-1]
            F.append(dict(at=at, r=float(np.median(wd)) if wd else float(RB[int(X[j, 2])]), score=float(V0), rest=float(V0 - g_[0]), photos=len(use), held=int(A[j, :, 4].sum()), spells=len(touched), two=two, walks=len({s.S[i].walk for i in touched}), fine=s.refine(at, use), axis=TV.sure(I), use=use))
        return F


def null(P, how, g):
    return TV.null(P, how, g)


def told(F, C, two=2):
    """Crossing, within 20 ft of a photo, and borne by two spells that each have two photos of it"""
    return [f for f in F if np.hypot(*(C - f["at"]).T).min() < 20 and f["axis"] <= 5. and f.get("two", 9) >= two]


def bar_of(F, N):
    """N: {null: [finds of each draw]}"""
    return next((t for t in BARS if sum(f["score"] >= t for f in F) >= 4 and max(np.mean([sum(f["score"] >= t for f in d) for d in L]) for L in N.values()) <= .1 * sum(f["score"] >= t for f in F)), None)


# ------------------------------------------------------------- the truth

def truth(w):
    """Stems 5 ft up, both arms of a fork; posts; false things; and which stems walks plainly show: 14 px, 0.7 shown, 6 photos, 20 ft of a photo"""
    D = w["D"]; S = D["S"]; st = np.flatnonzero((S[:, 10] == 0) & (S[:, 9] == 0) & (S[:, 6] > 4) & (np.hypot(S[:, 2], S[:, 3]) < .45)); X = np.c_[S[st, :2] + S[st, 2:4] * 5, S[st, 4]]; n = np.zeros(len(S)); C = np.array([p["c"][:2] for R in w["R"] for p in R])
    for R in w["R"]:
        for p in R:
            q = p["it"]; q = q[(q[:, 0] >= 0) & (q[:, 7] >= 14) & (q[:, 4] >= .7)]; n[q[:, 0].astype(int)] += 1
    near = np.array([np.hypot(*(C - x[:2]).T).min() for x in X]) if len(X) else np.zeros(0); po = np.flatnonzero(S[:, 9] == 1); O = np.concatenate([S[po, :2], w["ST"][:, :2], S[S[:, 10] == 8][:, :2] + 5 * S[S[:, 10] == 8][:, 2:4]])
    return dict(X=X, can=(n[st] >= 6) & (near < 20), O=O, n=n[st])


def mark(F, t, key="fine"):
    """-> finds, on a stem within 6 in, within 12, on a thing that is no trunk, on nothing; stems found within 12 of those that can be"""
    X, O = t["X"], t["O"]; six = twelve = thing = none = 0; got = set()
    for f in F:
        d = np.hypot(*(X[:, :2] - f[key]).T) if len(X) else np.full(1, 99.); i = int(d.argmin())
        if d[i] < 1.: twelve += 1; six += d[i] < .5; got.add(i)
        elif len(O) and np.hypot(*(O - f["at"]).T).min() < 1.25: thing += 1
        else: none += 1
    return dict(n=len(F), six=int(six), twelve=twelve, thing=thing, none=none, got=sum(bool(t["can"][i]) for i in got), can=int(t["can"].sum()))


def spells(P): return [s for w, p in enumerate(P) for s in TV.grouped(p, w)]


NULLS = ("turned", "dealt", "spell")


def judge(b, C, bars, F_by, out=(6., -4.)):
    """6.86 (3): each walk left out in turn. bars, F_by: by walk left out, the bar and the finds of the others -> votes, as trunk_stripes.votes has them"""
    R = []; wh = np.array([s.walk for s in b.S])
    for o, (t, F) in enumerate(zip(bars, F_by)):
        L = [f for f in F if t is not None and f["score"] >= t]; mine = np.flatnonzero(wh == o); at = np.array([f["at"] for f in L]).reshape(-1, 2)
        for f in L:
            q = b.ask(f["at"], f["r"], mine)
            if q[1] >= 8 and q[2] <= 5:
                m = [(v, b.ask(v, f["r"], mine)) for v in TS.moved(f["at"], at)]; R.append(dict(at=f["at"], score=q[0], moved=[(v, z[0]) for v, z in m if z[1] >= 8 and z[2] <= 5], find=f))
    return TS.votes(R)
