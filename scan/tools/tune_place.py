"""
AN AR WALK PUT ON THE TWIN BY ITS PHOTOS, MOMENT BY MOMENT (core session, 2026-12-23; docs/TWIN-TUNING.md I3).

The twin checks the AR, so a walk may not be laid on it by its own shapes. tune_locate_modal.py solved each photo's camera
in the twin from the picture alone. The phone's own path wanders against the twin (about 0.9 in for every root of a second
an axis; docs/SCAN-PLAN.md 212), so one fit for a walk, or one every 40 s, would charge that wander to the depth. Here the
two are joined: at every moment a shift and a turn about the vertical that follow the solved photos, and between them the
phone's own motion, never carried through a jump of the tracking or a spell when it was lost. One SIZE and one TILT a walk.

    python -I scan/tools/tune_place.py <locate.json> <raw walk dir> <walk id> <out walk-<walk>.npz>
    python -I scan/tools/tune_place.py --selftest

HOW. The states are the camera's place in the twin (3) and the session's turn about the twin's vertical (1), at every pose
of the track and every solved photo. From one to the next the place moves by the phone's own step, turned and sized, and may
wander by q a root second; the turn may wander by its own q. A photo's camera pulls its state by its own error, more loosely
when the phone was turning (its rows are read out one after another). First a photo, or a whole spell of photos, that
disagrees with its neighbours through the phone's own step is dropped and counted; what is left is weighed down as it stands
off. A step that only catches up with a stall of the page (an old pose stamped late, then a fresh one) is no jump. The wander and what a
photo's error lacks are learnt by holding out runs of 10 and 30 s, never single photos (neighbours share their frames, and
so their errors). HOW SURE a moment is comes from the same sums, checked against the held-out runs and scaled up if it
says too little.

A session point P seen at time t is in the twin at  C(t) + size * R(t) (P - cs(t)):  put(z, P, t).
The npz: t (n,) page seconds, C (n,3), R (n,3,3), cs (n,3), size, sd_m (n,) an axis, sd_deg (n,), near_s (n,) seconds to
the nearest solved photo on the same stretch (inf: none; a step out of line by 6 in or more ends a stretch too), broken (n,)
no carrying between pose i-1 and i, doubt (n,) the nearest photo is of a spell at odds with the next. More:
sd_axis (n,3), yaw (n,), tilt (2,) radians about the twin's x and z, size_sd, tilt_sd, q (what was
learnt), late_s and ahead_m (a photo's delay taken out, the photos' offset along their own view), and the photos: ph_name, ph_t,
ph_solved, ph_used, ph_doubt, ph_off_m (from the smooth path), ph_rate (deg/s), ph_pitch (deg), ph_height (m over what lies near the feet).
Judge depth only where near_s < 3 and not doubt. Counts, inches, degrees and shares only are printed.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_lag as TL  # noqa: E402  (first: it holds numpy to one thread a process)
import numpy as np  # noqa: E402
from scipy.linalg import solveh_banded  # noqa: E402

IN, turn, unturn, degs, pcts = TL.IN, TL.turn, TL.unturn, TL.degs, TL.pcts
GL_CV = np.diag([1., -1., -1.])
SHUTTER_M, SHUTTER_S = .001, .010      # what turning makes a photo's camera off by, m for each degree a second; and its turn, s (the review's guess, and only where the learning starts)
UP = np.array([0., 1., 0.])


def ry(p):
    c, s = np.cos(p), np.sin(p); o = np.zeros_like(c); return np.stack([np.stack([c, o, s], -1), np.stack([o, o + 1, o], -1), np.stack([-s, o, c], -1)], -2)


# ---------------------------------------------------------------- what the walk kept

def read_path(d):
    """The track with its breaks: Track (tracked poses), broken (n,) the step into pose i is not the phone's motion, soft
    (n,) m by which a step is out of line without being a break, counts."""
    a = [np.fromfile(p, "<f4") for p in TL._parts(d, "track", "bin")]
    a = np.concatenate([x[:len(x) // 10 * 10].reshape(-1, 10) for x in a]).astype(float) if a else np.zeros((0, 10))
    a = a[np.isfinite(a).all(1)]; a = a[np.argsort(a[:, 0], kind="stable")]; lost = a[:, 9] >= 2; ln = np.cumsum(lost); a, ln = a[~lost], ln[~lost]
    k = np.r_[True, np.diff(a[:, 0]) > 1e-6] if len(a) else np.zeros(0, bool); a, ln = a[k], ln[k]
    tr = TL.Track(a[:, 0], np.round(a[:, 2:5], 3), TL.of_quat(a[:, 5:9])); t, C = tr.t, tr.C; n = len(t); dt = np.diff(t); step = np.diff(C, axis=0)
    # a step against the poses about it: the middle velocity of the second either side
    v = step / np.maximum(dt, .02)[:, None]; V = np.stack([np.median(v[max(0, i - 5):i + 6], 0) for i in range(n - 1)]); off = np.linalg.norm(step - V * np.minimum(dt, 1.5)[:, None], axis=1); lone = off.copy()
    # A STALL OF THE PAGE IS NO JUMP. The first frame it takes up after one is an old frame stamped late, so the phone hardly
    # moved over the gap, and the next is a fresh one with the whole stall's walking in a fifth of a second (docs/SCAN-PLAN.md
    # 59 and the walk of 7 December). So a step after a gap is asked together with the gap: a jump only when the two go
    # farther than the walker could; when they only go another way than before and after, the tie is loosened and the photos say
    gap = dt > .35; plain = np.flatnonzero(~gap & ~np.r_[False, gap[:-1]]); could = np.zeros(n - 1, bool)
    for i in 1 + np.flatnonzero(gap[:-1]):
        j = np.searchsorted(plain, i); near = plain[max(0, j - 5):j + 5]; T = dt[i - 1] + dt[i]; both = step[i - 1] + step[i]
        if len(near):
            two = np.linalg.norm(both - np.median(v[near], 0) * min(T, 2.5)); off[i] = min(off[i], two); off[i - 1] = min(off[i - 1], max(two, .1)); could[i] = np.linalg.norm(both) < .3 + 1.3 * max(.5, np.median(np.linalg.norm(v[near], axis=1))) * T
    bar, fast = max(.45, 6 * 1.4826 * np.median(lone)), np.linalg.norm(v, axis=1) > 3; jump = (off > bar) & fast & ~could
    gone = (np.diff(a[:, 1]) - np.linalg.norm(step[:, [0, 2]], axis=1) > 8) | (np.diff(ln) > 0) | (dt > 5)     # the page adds 10 m to its count of the walk when the phone loses its place
    broken = np.r_[False, jump | gone]; soft = np.r_[0., np.where(broken[1:], 0, np.maximum(0, off - .15 - .5 * np.maximum(0, dt - .25)))]
    return tr, broken, soft, dict(jumps=int((jump & ~gone).sum()), jump_in=(IN * off[jump & ~gone]), lost=int(gone.sum()), caught=int(((lone > bar) & fast & ~jump & ~gone).sum()), stalls=int(((dt > 1) & ~gone).sum()))


def answers(locate, walk):
    """The photos' answers of one walk by name -> dict(c, R (gl axes), sd (3,) m, sd_deg, points, frames) where there is one worth keeping."""
    J = json.load(open(locate)) if isinstance(locate, (str, os.PathLike)) else locate; out, had = {}, 0
    for p in J["walks"].get(str(walk), []):
        a = p.get("all")
        if not a or not a.get("c2w"):
            continue
        had += 1; M = np.array(a["c2w"], float).reshape(4, 4); sd, sg = a.get("sd_m") or [None], a.get("sd_deg") or [None]
        if a.get("points", 0) < 40 or a.get("frames", 0) < 3 or (a.get("against") or 0) > .35 or None in sd or None in sg or max(sd) > .10 or max(sg) > .6 or not np.isfinite(M).all():
            continue                                                       # the locator's own rule (good())
        out[p["name"]] = dict(c=M[:3, 3], R=M[:3, :3] @ GL_CV, sd=np.array(sd, float), sd_deg=float(np.sqrt(np.mean(np.square(sg)))), points=a["points"], frames=a["frames"])
    return out, had, len(J["walks"].get(str(walk), []))


def when(tr, broken, k):
    """The page's time at which the track stood and looked as a photo's own camera did (the photo is up to a second older
    than its key's t). Never inside a break."""
    ts = np.arange(k["t"] - 1.3, k["t"] + .06, .02); j = np.searchsorted(tr.t, ts); ok = (ts > tr.t[0]) & (ts < tr.t[-1]) & ~broken[np.clip(j, 0, len(broken) - 1)]
    if not ok.any():
        return float(np.clip(k["t"] - .3, tr.t[0], tr.t[-1]))
    ts = ts[ok]; R, C = tr.at(ts); return float(ts[np.argmin(degs(R, k["_R"]) / 1.5 + np.linalg.norm(C - k["_C"], axis=1) / .05)])


# ---------------------------------------------------------------- the smoother

class Chain:
    """The states and what ties them. t, cs, Rs the nodes; pk the nodes that are solved photos, with cp, Rp their cameras in
    the twin, sd (m,3) m, sa (m,) rad their own errors, rate (m,) how fast the phone turned, deg/s. th, the learnt: the
    wander of the place (m a root second an axis) and of the turn (rad), what a photo's own error lacks (m, rad), and how much
    of the shutter's guess is so."""

    def __init__(self, t, cs, free, soft, pk, cp, Mp, sd, sa, rate):
        self.t, self.cs, self.d, self.pk, self.cp, self.Mp, self.sd, self.sa, self.rate = t, cs, np.diff(cs, axis=0), pk, cp, Mp, sd, sa, rate
        self.dt, self.free, self.soft, self.n = np.maximum(np.diff(t), 1e-3), free[1:], soft[1:], len(t)

    def var(self, th):
        """The photos' variances (m,3) m^2, (m,) rad^2."""
        return self.sd ** 2 + th[2] ** 2 + (th[4] * SHUTTER_M * self.rate[:, None]) ** 2, self.sa ** 2 + th[3] ** 2 + (th[4] * SHUTTER_S * np.radians(self.rate)) ** 2

    def start(self, w):
        """A first answer: the photos' own turns, their middle; places by the photos, straight between them."""
        y = np.arctan2(self.Mp[:, 0, 2] - self.Mp[:, 2, 0], self.Mp[:, 0, 0] + self.Mp[:, 2, 2]); u = w > .3; y0 = np.angle(np.exp(1j * y[u]).mean()); y = y0 + np.angle(np.exp(1j * (y - y0)))
        o = np.flatnonzero(u); T = self.t[self.pk[o]]; yaw = np.interp(self.t, T, y[o]); off = self.cp[o] - np.einsum("nij,nj->ni", ry(yaw[self.pk[o]]), self.cs[self.pk[o]])
        C = np.einsum("nij,nj->ni", ry(yaw), self.cs) + np.stack([np.interp(self.t, T, off[:, a]) for a in range(3)], 1); return C, yaw, np.zeros(3)

    def build(self, x, th, w):
        """The normal equations about x = (C, yaw, (tilt x, tilt z, ln size)) for the wanders and floors th, photos weighed w."""
        C, yaw, g = x; q, qy = th[:2]; vp, va = self.var(th); n = self.n; Tm = turn(np.array([g[0], 0, g[1]])); s = np.exp(g[2])
        W = 1 / (q * q * self.dt + self.soft ** 2 + 9. * self.free); Wy = 1 / (qy * qy * self.dt + (self.soft / 5) ** 2 + .07 * self.free)
        u = s * np.einsum("ij,njk,nk->ni", Tm, ry((yaw[1:] + yaw[:-1]) / 2), self.d); r = C[1:] - C[:-1] - u; up = Tm @ UP; uy = -.5 * np.cross(up, u); Jg = -np.stack([np.cross([1., 0, 0], u), np.cross([0, 0, 1.], u), u], -1)
        D, E, B, h = np.zeros((n, 4, 4)), np.zeros((n - 1, 4, 4)), np.zeros((n, 4, 3)), np.zeros((n, 4)); I = np.eye(3)
        J0 = np.concatenate([np.broadcast_to(-I, (n - 1, 3, 3)), uy[:, :, None]], 2); J1 = np.concatenate([np.broadcast_to(I, (n - 1, 3, 3)), uy[:, :, None]], 2); wt = lambda A, Q: np.einsum("nki,nkj,n->nij", A, Q, W)
        D[:-1] += wt(J0, J0); D[1:] += wt(J1, J1); E += wt(J0, J1); B[:-1] += wt(J0, Jg); B[1:] += wt(J1, Jg); G = np.einsum("nki,nkj,n->ij", Jg, Jg, W)
        h[:-1] -= np.einsum("nki,nk,n->ni", J0, r, W); h[1:] -= np.einsum("nki,nk,n->ni", J1, r, W); hg = -np.einsum("nki,nk,n->i", Jg, r, W)
        ey = yaw[1:] - yaw[:-1]; D[:-1, 3, 3] += Wy; D[1:, 3, 3] += Wy; E[:, 3, 3] -= Wy; h[:-1, 3] += Wy * ey; h[1:, 3] -= Wy * ey
        k = self.pk; wc = w[:, None] / vp; wa = w / va; rc = C[k] - self.cp; ra = unturn(self.Mp @ np.swapaxes(Tm @ ry(yaw[k]), -1, -2)); A = np.stack([up, [1., 0, 0], [0, 0, 1.]], 1)
        for a in range(3):
            np.add.at(D, (k, a, a), wc[:, a]); np.add.at(h, (k, a), -wc[:, a] * rc[:, a])
        np.add.at(D, (k, 3, 3), wa); np.add.at(h, (k, 3), wa * (ra @ up)); np.add.at(B, (k, 3), np.c_[wa[:, None] * (up @ A[:, 1:]), np.zeros(len(k))])
        G[:2, :2] += wa.sum() * A[:, 1:].T @ A[:, 1:]; hg[:2] += (wa[:, None] * (ra @ A[:, 1:])).sum(0)
        pr = np.array([1 / .05 ** 2, 1 / .05 ** 2, 1 / .1 ** 2]); G += np.diag(pr); hg -= pr * g                 # three degrees and ten per cent, hardly a word
        return D, E, B, G, h, hg, rc, ra

    @staticmethod
    def banded(D, E):
        n = len(D); ab = np.zeros((8, 4 * n)); p = 4 * np.arange(n)
        for a in range(4):
            for b in range(4):
                if a <= b:
                    ab[7 + a - b, p + b] = D[:, a, b]
                ab[3 + a - b, p[1:] + b] = E[:, a, b]
        ab[7] += 1e-9; return ab

    def solve(self, th, w, x=None, rounds=12, robust=True):
        """-> x, w. robust: a photo is weighed by how far off it stands, the bar drawn in as the answer settles."""
        x = x or self.start(w); w0 = w; vp, va = self.var(th); c2 = 54. * (16 if robust else 1)
        for it in range(rounds):
            D, E, B, G, h, hg, rc, ra = self.build(x, th, w)
            X = solveh_banded(self.banded(D, E), np.c_[h.reshape(-1, 1), B.reshape(-1, 3)], overwrite_ab=True, check_finite=False); Bf = B.reshape(-1, 3)
            dg = np.linalg.solve(G - Bf.T @ X[:, 1:], hg - Bf.T @ X[:, 0]); dx = (X[:, 0] - X[:, 1:] @ dg).reshape(-1, 4); x = (x[0] + dx[:, :3], x[1] + dx[:, 3], x[2] + dg)
            big = max(np.abs(dx[:, :3]).max() / .001, np.abs(dx[:, 3]).max() / 1e-4)
            if robust:
                rc, ra = self.misses(x); m2 = (rc ** 2 / vp).sum(1) + (ra ** 2).sum(1) / va; w = w0 / (1 + m2 / c2) ** 2; c2 = max(54., c2 / 2)
            if big < 1 and (not robust or c2 <= 54):
                break
        return x, w

    def misses(self, x):
        """Each photo's camera against the path: place (m), turn (rad), twin axes, path minus photo and photo minus path."""
        Tm = turn(np.array([x[2][0], 0, x[2][1]])); return x[0][self.pk] - self.cp, unturn(self.Mp @ np.swapaxes(Tm @ ry(x[1][self.pk]), -1, -2))

    def sure(self, x, th, ws):
        """The states' own covariances (len(ws), n, 4, 4), for one or more sets of weights at once, and the walk's (3, 3)."""
        L = [self.build(x, th, w) for w in ws]; D, E = np.stack([l[0] for l in L]), L[0][1]; n = self.n; F, K = np.empty_like(D), np.empty_like(D); F[:, 0], K[:, -1] = D[:, 0], D[:, -1]
        for i in range(1, n):
            F[:, i] = D[:, i] - E[i - 1].T @ np.linalg.solve(F[:, i - 1], np.broadcast_to(E[i - 1], (len(ws), 4, 4)))
        for i in range(n - 2, -1, -1):
            K[:, i] = D[:, i] - E[i] @ np.linalg.solve(K[:, i + 1], np.broadcast_to(E[i].T, (len(ws), 4, 4)))
        V = np.linalg.inv(F + K - D); S = []
        for j, l in enumerate(L):
            B = l[2].reshape(-1, 3); X = solveh_banded(self.banded(l[0], l[1]), B, check_finite=False); s = np.linalg.inv(l[3] - B.T @ X); X = X.reshape(-1, 4, 3); V[j] += np.einsum("nai,ij,nbj->nab", X, s, X); S.append(s)
        return V, S


def pairs_say(t, seg, x, y):
    """One number k with y = k x over pairs of photos a few seconds apart (x (m,3) a thing of each photo, y(i, j) what the pair
    is off by). Wrong photos do not lead: the least sum of misses, not of their squares. -> k, give or take"""
    i, j = np.triu_indices(len(t), 1); q = (t[j] - t[i] < 5) & (seg[i] == seg[j]); i, j = i[q], j[q]
    if len(i) < 30:
        return 0., np.inf
    y, x, k = y(i, j), x[j] - x[i], 0.
    for _ in range(30):
        u = 1 / np.maximum(np.linalg.norm(y - k * x, axis=1), 1e-4); k = float((u * (x * y).sum(1)).sum() / max((u * (x * x).sum(1)).sum(), 1e-12))
    return k, float(1.6 * np.median(np.linalg.norm(y - k * x, axis=1)) / np.sqrt((x * x).sum() / len(x) * len(t) * 1.5))


def alike(t, seg, cs, cp, Mp, vp, va, reach=8., q=.025):
    """Which photos agree with their neighbours through the phone's own step between them. The worst is dropped first and the
    rest asked again, so a good photo beside a bad one stays. The bar is what the errors say, or what neighbours commonly
    stand apart when that is more. -> keep (m,), the size used, by how much the bar was opened (place, turn)"""
    m = len(t); keep = np.ones(m, bool); i, j = np.triu_indices(m, 1); near = (np.abs(t[i] - t[j]) < 15) & (seg[i] == seg[j]); i, j = i[near], j[near]
    a, b = np.linalg.norm(cs[i] - cs[j], axis=1), np.linalg.norm(cp[i] - cp[j], axis=1); far = a > 2; s = float(np.clip(np.median(b[far] / a[far]), .85, 1.15)) if far.sum() > 10 else 1.
    k = np.abs(t[i] - t[j]) < reach; i, j, a = i[k], j[k], a[k]; dt = np.abs(t[i] - t[j])
    Mm = turn(.5 * unturn(Mp[j] @ np.swapaxes(Mp[i], -1, -2))) @ Mp[i]                       # the turn half way between the two photos' own
    e = np.linalg.norm(cp[j] - cp[i] - s * np.einsum("nij,nj->ni", Mm, cs[j] - cs[i]), axis=1); v = vp.max(1); e = e / np.sqrt(v[i] + v[j] + 2 * .013 ** 2 + q * q * dt + (.006 * a) ** 2)
    ea = np.radians(degs(Mp[i], Mp[j])) / np.sqrt(va[i] + va[j] + 2 * np.radians(.12) ** 2 + np.radians(.06) ** 2 * dt)
    f = [max(1., float(np.median(x) / 1.54)) if len(x) > 20 else 1. for x in (e, ea)]; bad = (e > 4.5 * f[0]) | (ea > 4.5 * f[1])          # 1.54: the middle length of three errors of one
    while True:
        on = keep[i] & keep[j]; nb = np.bincount(np.r_[i[on], j[on]], minlength=m); n1 = np.bincount(np.r_[i[on & bad], j[on & bad]], minlength=m); sh = np.where(nb >= 2, n1 / np.maximum(nb, 1), 0) * keep
        if sh.max(initial=0) <= .5:
            return keep, s, f
        keep[np.lexsort((n1, sh))[-1]] = False


def spells(t, seg, cs, cp, Mp, vp, keep, size, wide=1., q=.025, reach=8.):
    """WHOLE SPELLS OF PHOTOS PUT WRONG TOGETHER (all matched to frames that were themselves misplaced) agree with one another,
    and by their number would put out the good ones beside them: so this is asked first. A spell ends at `reach` s without a
    photo, or where the next photo stands far off. One that stands off from the spell before AND the one after by far more
    than the phone wanders in that time, while those two agree, is dropped. -> keep, spells of 3 or more dropped, their
    photos, neighbouring spells still at odds, neighbouring spells asked, and the photos in doubt (m,): of two spells at
    odds nobody can say which is wrong, but the one of fewer photos is the likelier"""
    keep = keep.copy(); gone = []

    def apart(a, b):
        i, j = (x.ravel() for x in np.meshgrid(a[-6:], b[:6])); Mm = turn(.5 * unturn(Mp[j] @ np.swapaxes(Mp[i], -1, -2))) @ Mp[i]; e = np.median(cp[j] - cp[i] - size * np.einsum("nij,nj->ni", Mm, cs[j] - cs[i]), 0)
        return np.linalg.norm(e) / wide / np.sqrt(3 * (np.median(vp[a]) + np.median(vp[b]) + 2 * .013 ** 2 + q * q * (t[b[0]] - t[a[-1]])) + (.01 * np.median(np.linalg.norm(cs[i] - cs[j], axis=1))) ** 2)
    far = lambda a, b: seg[a[0]] != seg[b[0]] or t[b[0]] - t[a[-1]] > 90
    while True:
        o = np.flatnonzero(keep); G = np.split(o, 1 + np.flatnonzero([far([a], [b]) or t[b] - t[a] > reach or apart(np.array([a]), np.array([b])) > 3 for a, b in zip(o[:-1], o[1:])]))
        z = [np.nan if far(a, b) else apart(a, b) for a, b in zip(G[:-1], G[1:])]
        bad = [(min(z[k - 1], z[k]), k) for k in range(1, len(G) - 1) if min(z[k - 1], z[k]) > 3 and not far(G[k - 1], G[k + 1]) and apart(G[k - 1], G[k + 1]) < 2.2 and len(G[k]) <= 1.5 * (len(G[k - 1]) + len(G[k + 1]))]
        if not bad:
            gone = [g for g in gone if g > 2]; doubt = np.zeros(len(t), bool)
            for a, b, x in zip(G[:-1], G[1:], z):
                if x > 3:
                    doubt[a if len(a) < len(b) else b] = True
            return keep, len(gone), sum(gone), int(np.sum(np.array(z) > 3)), int(np.isfinite(z).sum()), doubt
        g = G[max(bad)[1]]; keep[g] = False; gone.append(len(g))


def held_out(ch, x, th, w, tph, seg, run, ways):
    """The path without a run of `run` s of photos, against those photos: the seconds to the nearest photo kept, the miss
    (place m, turn about the vertical rad), and what was said of it."""
    b = np.floor(tph / run).astype(int) % ways; ws, xs = [], []
    for f in range(ways):
        wf = np.where(b == f, 0., w); ws.append(wf); xs.append(ch.solve(th, wf, x, rounds=3, robust=False)[0])
    V, _ = ch.sure(x, th, ws); vp, va = ch.var(th); out = []
    for f in range(ways):
        rc, ra = ch.misses(xs[f]); up = turn(np.array([xs[f][2][0], 0, xs[f][2][1]])) @ UP; on = np.flatnonzero((b != f) & (w > .3))
        for k in np.flatnonzero(b == f):                                   # the strays too: to leave them out would flatter the path
            same = on[seg[on] == seg[k]]
            if len(same):
                v = V[f, ch.pk[k]]; out.append([np.abs(tph[same] - tph[k]).min(), *rc[k], ra[k] @ up, *np.sqrt(np.diag(v)[:3] + vp[k]), np.sqrt(v[3, 3] + va[k])])
    return np.array(out).reshape(-1, 9)


NORM4 = 1.203                         # so that errors of the plain bell shape find their own size under the long-tailed guess
START = np.array([.023, np.radians(.04), .013, np.radians(.10), .5])


def learn(ch, w, tph, seg, say):
    """The wanders and what the photos' own errors lack, by the held-out runs: the ones under which what was held out is
    least surprising (a long-tailed guess, so a few bad photos do not lead)."""
    th = START.copy(); t0 = time.time(); x, w1 = ch.solve(th, w); seen = {}
    if len(tph) < 40:
        say(f"  too few photos ({len(tph)}) to learn the wander from: the usual figures are used"); return th

    def cost(th):
        key = tuple(np.round(np.log(th), 3))
        if key not in seen:
            xx, ww = ch.solve(th, w, x, rounds=6); o = np.concatenate([held_out(ch, xx, th, ww, tph, seg, r, 4) for r in (10., 30.)])
            seen[key] = float(np.mean(np.log(o[:, 5:]) + 2.5 * np.log1p((NORM4 * o[:, 1:5] / o[:, 5:]) ** 2 / 4))) if len(o) else 0.
        return seen[key]
    best = cost(th)
    for f in (1.8, 1.8, 1.35, 1.2):
        moved = False
        for a in range(5):
            for g in (f, 1 / f):
                while time.time() - t0 < 420:
                    u = th.copy(); u[a] = np.clip(u[a] * g, [.002, 5e-5, .002, 3e-4, .05][a], [.12, .01, .08, .02, 4.][a]); c = cost(u)
                    if c < best - 1e-4:
                        th, best, moved = u, c, True
                    else:
                        break
        if not moved and f < 1.3:
            break
    say(f"  LEARNT by holding out runs of 10 and 30 s ({len(seen)} tries, {time.time() - t0:.0f} s): the phone's place wanders {IN * th[0]:.2f} in a root second an axis, its turn {np.degrees(th[1]):.3f} deg; beyond its own word a photo is off {IN * th[2]:.2f} in an axis, {np.degrees(th[3]):.2f} deg, and {IN * th[4] * SHUTTER_M * 10:.2f} in, {np.degrees(th[4] * SHUTTER_S * np.radians(10)):.2f} deg more for every 10 deg/s of turning")
    return th


# ---------------------------------------------------------------- what others call

def load(path):
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def moment(z, t):
    """The mapping at times t (k,): C (k,3), R (k,3,3), cs (k,3), near_s (k,), sd_m (k,), sd_deg (k,). Between two poses it
    is drawn straight; across a break, and outside the track, it is nan."""
    t = np.atleast_1d(np.asarray(t, float)); T = z["t"]; i = np.clip(np.searchsorted(T, t), 1, len(T) - 1); f = np.clip((t - T[i - 1]) / (T[i] - T[i - 1]), 0, 1)
    on0, on1 = np.abs(t - T[i - 1]) < 2e-3, np.abs(T[i] - t) < 2e-3; f = np.where(on1, 1., np.where(on0, 0., f)); no = (z["broken"][i] & ~on0 & ~on1) | (t < T[0] - .5) | (t > T[-1] + .5)
    mix = lambda a: a[i - 1] * (1 - f).reshape((-1,) + (1,) * (a.ndim - 1)) + a[i] * f.reshape((-1,) + (1,) * (a.ndim - 1)); C, R, cs = mix(z["C"]), mix(z["R"]), mix(z["cs"]); C[no] = np.nan
    j = np.where(f > .5, i, i - 1); return C, R, cs, np.where(no, np.inf, z["near_s"][j] + np.abs(t - T[j])), np.where(no, np.inf, z["sd_m"][j]), np.where(no, np.inf, z["sd_deg"][j])


def put(z, P, t, within=None):
    """Session points P (k,3) seen at page time t (one, or k) -> twin metres (k,3); nan across a break, or further than
    `within` seconds from a solved photo."""
    P = np.atleast_2d(np.asarray(P, float)); C, R, cs, near, _, _ = moment(z, t); o = C + float(z["size"]) * np.einsum("nij,nj->ni", R, P - cs)
    return np.where((near <= within)[:, None], o, np.nan) if within is not None else o


def camera(z, gl, t):
    """A session camera (4,4) or (k,4,4), "gl" axes, at time t -> the same in the twin (its place sized and put; its turn turned)."""
    gl = np.asarray(gl, float); one = gl.ndim == 2; gl = gl[None] if one else gl; M = np.zeros_like(gl); M[:, 3, 3] = 1
    M[:, :3, 3] = put(z, gl[:, :3, 3], t); M[:, :3, :3] = moment(z, t)[1] @ gl[:, :3, :3]; return M[0] if one else M


# ---------------------------------------------------------------- the run

def place(ans, tr, broken, soft, keys, say=print):
    """-> the npz's fields, or None when the photos cannot carry a walk."""
    ks = [k for k in keys if k["name"] in ans]
    if len(ks) < 8:
        say(f"  TOO FEW PHOTOS WITH A CAMERA ({len(ks)}): this walk cannot be put on the twin by its photos"); return None
    tp = np.array([when(tr, broken, k) for k in ks]); o = np.argsort(tp, kind="stable"); ks = [ks[i] for i in o]; tp = tp[o]; seg_t = np.cumsum(broken); seg = seg_t[np.clip(np.searchsorted(tr.t, tp, side="right") - 1, 0, len(tr.t) - 1)]
    cs, Rs = np.array([k["_C"] for k in ks]), np.array([k["_R"] for k in ks]); A = [ans[k["name"]] for k in ks]; cp, Rp = np.array([a["c"] for a in A]), np.array([a["R"] for a in A]); Mp = Rp @ np.swapaxes(Rs, -1, -2)
    a, b = tr.at(tp - .1)[0], tr.at(tp + .1)[0]; om = unturn(b @ np.swapaxes(a, -1, -2)) / .2; rate = np.degrees(np.linalg.norm(om, axis=1))
    sd, sa = np.array([a["sd"] for a in A]), np.radians([a["sd_deg"] for a in A])
    # IS A PHOTO TAKEN AT ITS POSE'S MOMENT? (its rows are read out one after another.) Two photos would then find the session
    # turned differently by that long times the difference of their turning speeds. (The track's five poses a second smooth
    # the speed: on made-up walks 20 ms read as 23 or 24.)
    ot = np.einsum("nij,nj->ni", Mp, om); late, lse = pairs_say(tp, seg, ot, lambda i, j: unturn(Mp[j] @ np.swapaxes(Mp[i], -1, -2))); take = abs(late) > max(.002, 3 * lse)
    say(f"  a photo is taken {1000 * late:+.1f} ms after its pose, give or take {1000 * lse:.1f}, by the turn left against the turning speed" + ("; taken out" if take else ""))
    if take:
        cp = cp - late * np.einsum("nij,nj->ni", Mp, tr.at(tp + .1)[1] - tr.at(tp - .1)[1]) / .2; Mp = turn(-late * ot) @ Mp
    vp, va = sd ** 2 + (SHUTTER_M * rate[:, None]) ** 2, sa ** 2 + (SHUTTER_S * np.radians(rate)) ** 2; _, s0, wide = alike(tp, seg, cs, cp, Mp, vp, va)
    keep, sp, spn = spells(tp, seg, cs, cp, Mp, vp, np.ones(len(ks), bool), s0, wide[0])[:3]; g = np.flatnonzero(keep); keep[g[~alike(tp[g], seg[g], cs[g], cp[g], Mp[g], vp[g], va[g])[0]]] = False; m = keep.sum(); odd, asked, doubt = spells(tp, seg, cs, cp, Mp, vp, keep, s0, wide[0])[3:]
    say(f"  photos with a camera {len(ks):,}; DROPPED, at odds with their neighbours through the phone's own step: {len(ks) - m:,} ({100 * (~keep).mean():.0f}%); size by pairs of photos {s0:.4f}; neighbours stand apart {wide[0]:.1f} times (place), {wide[1]:.1f} times (turn) what their errors say" if max(wide) > 1.05 else f"  photos with a camera {len(ks):,}; DROPPED, at odds with their neighbours through the phone's own step: {len(ks) - m:,} ({100 * (~keep).mean():.0f}%); size by pairs of photos {s0:.4f}")
    say(f"    of them whole spells of 3 photos or more, off alike from the spells before and after: {sp} ({spn:,} photos); neighbouring spells still farther apart than the phone wanders: {odd} of {asked}" + (f". ONE OF EACH SUCH TWO IS WRONG and which is not known: the shorter ({doubt.sum():,} photos) is marked in doubt" if odd else ""))
    # DO THE PHOTOS STAND AHEAD OF THEMSELVES? A lens not quite right puts every camera off along its own view, always the same
    # way, and no averaging shows it: neighbours that look different ways do (on made-up
    # walks about two thirds of it is read). Said, not taken out
    f_, fse = pairs_say(tp[keep], seg[keep], -Rp[keep][:, :, 2], lambda i, j: cp[keep][j] - cp[keep][i] - s0 * np.einsum("nij,nj->ni", turn(.5 * unturn(Mp[keep][j] @ np.swapaxes(Mp[keep][i], -1, -2))) @ Mp[keep][i], cs[keep][j] - cs[keep][i]))
    say(f"  the photos' cameras stand {IN * f_:+.1f} in along their own view of where the phone's path has them, give or take {IN * fse:.1f} (a lens a little off would do that)")
    if m < 8:
        say("  too few photos agree with one another: this walk cannot be put on the twin"); return None
    # the chain: every pose and every photo kept, in time
    t = np.r_[tr.t, np.clip(tp[keep], tr.t[0], tr.t[-1])]; own = np.r_[np.arange(len(tr.t)), -1 - np.arange(m)]; o = np.lexsort((own < 0, t)); t, own = t[o], own[o]; n = len(t)
    c = np.r_[tr.C, cs[keep]][o]; isp = own < 0; at = np.empty(m, int); at[-1 - own[isp]] = np.flatnonzero(isp); free, sft = np.zeros(n, bool), np.zeros(n)
    # a break belongs to the first step into the pose after it, and a photo between the two poses goes with the side it stands on
    for i in np.flatnonzero(broken):
        j = int(np.flatnonzero(own == i)[0]); lo = int(np.flatnonzero(own == i - 1)[0]); q = lo + 1
        while q < j and np.linalg.norm(c[q] - tr.C[i - 1]) <= np.linalg.norm(c[q] - tr.C[i]):
            q += 1
        free[q] = True
    for i in np.flatnonzero(soft > 0):
        sft[int(np.flatnonzero(own == i)[0])] = soft[i]
    nseg = np.cumsum(free); tied = np.cumsum(free | (sft > .15)); seg = tied[at];      # over a tie loosened by 6 in or more no photo speaks for the other side
    ch = Chain(t, c, free, sft, at, cp[keep], Mp[keep], sd[keep], sa[keep], rate[keep]); tph = t[at]; w = np.ones(m)
    th = learn(ch, w, tph, seg, say); x, w = ch.solve(th, w); used = w > .3; (V,), (Sg,) = ch.sure(x, th, [w])
    # HOW FAR OFF WHAT WAS HELD OUT IS, by the time to the nearest photo kept
    H = np.concatenate([held_out(ch, x, th, w, tph, seg, r, k) for r, k in ((10., 4), (25., 3), (60., 3))]); scale = 1.
    if len(H):
        r = np.abs(H[:, 1:4]) / H[:, 5:8]; near = H[:, 0] < 12; scale = float(np.clip(np.sqrt(np.median(r[near] ** 2) / .455), 1, 3)) if near.sum() > 20 else 1.
        for a, b in ((0, 3), (3, 6), (6, 12), (12, 30)):
            k = (H[:, 0] >= a) & (H[:, 0] < b)
            say(f"    held out, {a}-{b} s from a photo kept: {k.sum():,} photos; place {pcts(IN * np.linalg.norm(H[k, 1:4], axis=1))} in, height alone {pcts(IN * np.abs(H[k, 2]))} in, turn {pcts(np.degrees(np.abs(H[k, 4])), '%.2f')} deg (50/80/95%, the held-out photo's own error in it); "
                f"off by {np.sqrt(np.median(r[k] ** 2) / .455) if k.any() else np.nan:.2f} of what was said")
        say(f"  the path's own word for its error is " + (f"scaled by {scale:.2f}" if scale > 1.05 else "borne out") + " by the held-out runs")
    size, ssd, tilt, tsd = float(np.exp(x[2][2])), float(np.sqrt(Sg[2, 2]) * np.exp(x[2][2])), x[2][:2], np.sqrt(np.diag(Sg)[:2])
    # SIZE AND TILT AGAIN with a tenth of the walk left out each time: what the sums cannot know of
    te = np.minimum(9, (10 * (tph - t[0]) / (t[-1] - t[0])).astype(int)); J = []
    for f in range(10):
        if (te == f).sum() and ((te != f) & used).sum() > 8:
            J.append(ch.solve(th, np.where(te == f, 0., w), x, rounds=3, robust=False)[0][2])
    J = np.array(J); jk = np.sqrt((len(J) - 1) * J.var(0)) if len(J) > 2 else np.zeros(3); ssd, tsd = max(ssd, float(jk[2]) * size), np.maximum(tsd, jk[:2])
    say(f"  SIZE: the twin is {size:.4f} of the walk ({100 * (size - 1):+.2f}%, give or take {100 * ssd:.2f}); TILT between the two frames {np.degrees(np.linalg.norm(tilt)):.2f} deg, give or take {np.degrees(np.linalg.norm(tsd) / np.sqrt(2)):.2f} each way")
    # the local size, 15 s at a time, by the photos' own places
    Li = []; T0 = turn(np.array([tilt[0], 0, tilt[1]])); rng = np.random.default_rng(0); sim = []
    for a in np.arange(t[0], t[-1], 15.):
        for sg in np.unique(seg):
            k = used & (tph >= a) & (tph < a + 15) & (seg == sg)
            if k.sum() >= 8:
                P = ch.cs[at[k]]; Q = ch.cp[k]; P0, Q0 = P - P.mean(0), Q - Q.mean(0)
                if np.ptp(P, 0).max() > 5:
                    def lam(Q0):
                        U, S, Vt = np.linalg.svd(Q0.T @ P0); return (S * [1, 1, np.sign(np.linalg.det(U @ Vt))]).sum() / (P0 ** 2).sum()
                    Li.append(lam(Q0)); tk = tph[k]; e = np.cumsum(rng.normal(0, th[0], (len(tk), 3)) * np.sqrt(np.diff(tk, prepend=tk[0]))[:, None], 0) + rng.normal(0, 1, (len(tk), 3)) * np.sqrt(ch.var(th)[0][k])
                    E = size * P0 @ (T0 @ ry(np.array(x[1][at[k]].mean()))).T + e; sim.append(lam(E - E.mean(0)))
    if len(Li) >= 3:
        s_ = lambda a: 1.4826 * np.median(np.abs(a - np.median(a))); say(f"  LOCAL SIZE, {len(Li)} windows of 15 s: {pcts(100 * (np.array(Li) - 1), '%+.2f', (10, 50, 90))}% (10/50/90%), a spread of {100 * s_(np.array(Li)):.2f}% where the wander and the photos' errors alone would give {100 * s_(np.array(sim)):.2f}%")
    # out: the track's own poses
    q = np.empty(len(tr.t), int); q[own[~isp]] = np.flatnonzero(~isp); R = T0 @ ry(x[1][q]); C = x[0][q]; var = V[q] * scale ** 2; sdx = np.sqrt(var[:, [0, 1, 2], [0, 1, 2]]); near = np.full(len(q), np.inf); unsure = np.zeros(len(q), bool); dk = doubt[keep]
    for sg in np.unique(tied):
        a, b = np.flatnonzero(tied[q] == sg), np.flatnonzero(used & (seg == sg)); b = b[np.argsort(tph[b], kind="stable")]
        if len(a) and len(b):
            j = np.clip(np.searchsorted(tph[b], tr.t[a]), 1, max(1, len(b) - 1)); l, r_ = b[j - 1], b[np.minimum(j, len(b) - 1)]; dl, dr = np.abs(tr.t[a] - tph[l]), np.abs(tr.t[a] - tph[r_]); near[a] = np.minimum(dl, dr); unsure[a] = np.where(dl < dr, dk[l], dk[r_])
    br = np.r_[False, np.diff(nseg[q]) > 0]; rc, ra = ch.misses(x)
    z = dict(t=tr.t, C=C, R=R, cs=tr.C, size=size, sd_m=np.sqrt((sdx ** 2).mean(1)), sd_deg=np.degrees(np.sqrt(var[:, 3, 3] + (tsd ** 2).sum())), near_s=near, doubt=unsure, broken=br, sd_axis=sdx, yaw=x[1][q], tilt=tilt, size_sd=ssd, tilt_sd=tsd, q=th, sd_scale=scale, late_s=late if take else 0., ahead_m=f_)
    share = " / ".join(f"{100 * (near < a).mean():.0f}" for a in (3, 6, 12)); say(f"  of the walk's poses {share}% stand within 3 / 6 / 12 s of a photo used ({used.sum():,} photos); there (3 s) the place is good to {pcts(IN * z['sd_m'][near < 3], '%.1f')} in an axis, the turn to {pcts(z['sd_deg'][near < 3], '%.2f')} deg")
    k = used; say(f"  photos against the path (those used): {pcts(IN * np.linalg.norm(rc[k], axis=1))} in, {pcts(np.degrees(np.linalg.norm(ra[k], axis=1)), '%.2f')} deg; weighed down as strays {(~k).sum():,}; by turning under 10, 10-25, over 25 deg/s: " + ", ".join(f"{np.median(IN * np.linalg.norm(rc[k & g], axis=1)) if (k & g).any() else np.nan:.1f} in ({(k & g).sum()})" for g in (lambda r: (r < 10, (r >= 10) & (r < 25), r >= 25))(rate[keep])))
    # THE APP'S WANDER against the twin: one turn, one shift, one size for the whole walk, and what is left
    k = np.flatnonzero(near < 3); P, Q = tr.C[k] * size, C[k] @ T0; w_ = np.ones(len(k))
    for _ in range(20):
        mp, mq = (P * w_[:, None]).sum(0) / w_.sum(), (Q * w_[:, None]).sum(0) / w_.sum(); a, b = P - mp, Q - mq; y = np.arctan2((w_ * (a[:, 2] * b[:, 0] - a[:, 0] * b[:, 2])).sum(), (w_ * (a[:, 0] * b[:, 0] + a[:, 2] * b[:, 2])).sum())
        e = b - a @ ry(np.array(y)).T; r = np.linalg.norm(e, axis=1); w_ = 1 / np.maximum(r, .02)
    te = np.minimum(9, (10 * (tr.t[k] - tr.t[0]) / (tr.t[-1] - tr.t[0])).astype(int)); yw = np.degrees(np.abs(x[1][q][k] - np.median(x[1][q][k])))
    say(f"  THE APP'S PATH AGAINST THE TWIN, one turn, shift, size and tilt for the whole walk: {pcts(IN * r)} in off (50/80/95%), height alone {pcts(IN * np.abs(e[:, 1]))}, turn {pcts(yw, '%.2f')} deg; by tenths of the walk, the middle, in: " + " ".join(f"{IN * np.median(r[te == f]):.0f}" if (te == f).any() else "-" for f in range(10)))
    if br.any():
        g = np.cumsum(br)[k]; r2 = np.concatenate([np.linalg.norm(e[g == i] - np.median(e[g == i], 0), axis=1) for i in np.unique(g)]); say(f"    with a shift of its own for each of the {len(np.unique(g))} stretches between breaks: {pcts(IN * r2)} in")
    dn = {k_["name"] for k_, v in zip(ks, doubt) if v}; off = {k_["name"]: float(v) for k_, v in zip([k_ for k_, a in zip(ks, keep) if a], np.linalg.norm(rc, axis=1))}; us = {k_["name"] for k_, v in zip([k_ for k_, a in zip(ks, keep) if a], used) if v}
    z.update(ph_name=np.array([k["name"] for k in keys]), ph_solved=np.array([k["name"] in ans for k in keys]), ph_used=np.array([k["name"] in us for k in keys]), ph_off_m=np.array([off.get(k["name"], np.nan) for k in keys]), ph_doubt=np.array([k["name"] in dn for k in keys]))
    return z


def photos(z, tr, broken, keys, raw, say=print):
    """How the photos that got a camera differ from those that did not: they are not a fair sample of the walk."""
    t = np.array([when(tr, broken, k) for k in keys]); a, b = tr.at(t - .1)[0], tr.at(t + .1)[0]; rate = degs(a, b) / .2; pit = np.degrees(np.arcsin(np.clip([-k["_R"][1, 2] for k in keys], -1, 1))); C = np.array([k["_C"] for k in keys]); high = np.full(len(keys), np.nan)
    P = TL.read_points(raw)
    if P:
        for i in range(len(keys)):                                  # the camera over what lies near the feet, within 3 s and 5 ft of level distance
            q = slice(*np.searchsorted(P["t"], [t[i] - 3, t[i] + 3])); p = P["xyz"][q]; un = C[i, 1] - p[:, 1]; k = (np.hypot(p[:, 0] - C[i, 0], p[:, 2] - C[i, 2]) < 1.5) & (un > .4) & (un < 2.8)
            if k.sum() >= 8:
                high[i] = np.median(un[k])
    z.update(ph_t=t, ph_rate=rate, ph_pitch=pit, ph_height=high); s = z["ph_solved"]; f = lambda m: f"turning {pcts(rate[m], '%.0f')} deg/s (50/80/95%), looking {pcts(pit[m], '%+.0f', (10, 50, 90))} deg (10/50/90%, + up), held {pcts(IN / 12 * high[m], '%.1f', (10, 50, 90))} ft over what lies near the feet"
    say(f"  WHICH PHOTOS GOT A CAMERA, {s.sum():,} of {len(s):,}: {f(s)}"); say(f"    those that did not: {f(~s)}")
    sh = lambda m: f"{100 * s[m].mean():.0f}% of {m.sum()}" if m.any() else "none"
    say(f"    share with one, turning under 10, 10-25, 25-50, over 50 deg/s: {', '.join(sh((rate >= a) & (rate < b)) for a, b in ((0, 10), (10, 25), (25, 50), (50, 1e9)))}; looking 20 deg down or more, level, 15 up or more: {', '.join(sh((pit >= a) & (pit < b)) for a, b in ((-91, -20), (-20, 15), (15, 91)))}")


def run(locate, raw, walk, out, say=print):
    t0 = time.time(); ans, had, asked = answers(locate, walk); keys, bad = TL.read_keys(raw); tr, broken, soft, N = read_path(raw)
    say(f"  photos asked {asked:,}, answered {had:,}, good enough by the locator's own rule {len(ans):,}; poses {len(tr.t):,} over {(tr.t[-1] - tr.t[0]) / 60:.1f} min; JUMPS of the tracking {N['jumps']} ({pcts(N['jump_in'], '%.0f')} in), spells lost {N['lost']}, page stalls over a second {N['stalls']}, steps that only caught up with a stall {N['caught']}, steps a little out of line {int((soft > 0).sum())}")
    if len(tr.t) < 50 or not keys:
        say("  no path or no pictures here"); return None
    z = place(ans, tr, broken, soft, keys, say)
    if z is None:
        return None
    photos(z, tr, broken, keys, raw, say); np.savez_compressed(out, **z); say(f"  kept: {os.path.getsize(out) / 1e6:.2f} MB, {time.time() - t0:.0f} s"); return z


def _made_up(d, seed=0, mins=12., q=.023, qy=np.radians(.04), size=1.012, tilt=(.004, -.003), jumps=2, stray=.06, off=(.018, .12), late=0., ahead=0., stalls=0, spell=None):
    """A phone carried about a lawn, a twin in which it wanders, photos solved in spells, some of them wrong; its parts
    written into d. stalls: times the page stood still for 1.4 s (an old pose stamped late, then a fresh one). spell: a
    second from which 7 s of photos are all put 18 in off together. -> the locator's answer, and the truth."""
    from scipy.signal import lfilter
    from scipy.spatial.transform import Rotation
    rng = np.random.default_rng(seed); os.makedirs(d, exist_ok=True); dt = .02; n = int(mins * 60 / dt); T = 5 + np.arange(n) * dt; k_ = np.hanning(int(.5 / dt)); k_ /= k_.sum()
    ou = lambda tau, sg: np.convolve(lfilter([1], [1, -np.exp(-dt / tau)], sg * np.sqrt(1 - np.exp(-2 * dt / tau)) * rng.normal(size=n)), k_, "same")      # a hand's motion is smooth
    h, p = 0., np.zeros(2); H, X = np.zeros(n), np.zeros((n, 2)); tw = ou(3., 25.)
    for i in range(n):                                                    # round and round a lot of about 100 ft
        h += np.radians(tw[i]) * dt
        if np.abs(p).max() > 15:
            h += dt * 1.5 * np.sin(np.arctan2(p[0], p[1]) - h)            # -z is ahead: turned back to the middle
        p = p + .75 * dt * np.array([-np.sin(h), -np.cos(h)]); H[i], X[i] = h, p
    look = H + np.radians(ou(1.5, 22.)); pit = np.radians(-12 + ou(2., 11.)); Y = 1.4 + .05 * X[:, 0] + ou(5., .06); Rt = ry(look) @ turn(np.stack([pit, 0 * pit, 0 * pit], 1)); Ct = np.stack([X[:, 0], Y, X[:, 1]], 1)      # the truth, in the twin
    # the phone's own path: its steps turned and sized back, wandering; at a jump all of it is put down elsewhere
    T0 = turn(np.array([tilt[0], 0, tilt[1]])); psi = .7 + np.cumsum(rng.normal(0, qy * np.sqrt(dt), n)); st = np.diff(Ct, axis=0) + rng.normal(0, q * np.sqrt(dt), (n - 1, 3)); M = T0 @ ry(psi)
    cs = np.r_[np.zeros((1, 3)), np.cumsum(np.einsum("nji,nj->ni", M[1:], st) / size, 0)]; Rs = np.swapaxes(M, -1, -2) @ Rt; at = np.sort(rng.choice(np.arange(3000, n - 3000), jumps, replace=False)) if jumps else np.zeros(0, int)
    lost = np.zeros(n, bool); odo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cs, axis=0), axis=1))]
    for j, i in enumerate(at):
        cs[i:] += (lambda v: v / np.linalg.norm(v) * .85)(rng.normal(size=3) * [1, .2, 1])
        if j % 2:
            lost[i - 40:i + 40] = True; odo[i:] += 10
    k = np.arange(0, n, 10); k = k[~lost[k]]; src = k.copy()
    for i in 10 * np.linspace(100, n // 10 - 100, stalls).astype(int):
        if np.abs(at - i).min(initial=n) > 500:
            m = (k <= i) | (k >= i + 70); k, src = k[m], src[m]; src[k == i + 70] = i + 2
    np.c_[T[k], odo[src], np.round(cs[src], 3), Rotation.from_matrix(Rs[src]).as_quat(), 0 * T[k]].astype("<f4").tofile(f"{d}/track-0000.bin")
    keys, P, i, on, end = [], [], 50, True, 0.
    while i < n - 60:
        if T[i] > end:
            on = not on; end = T[i] + rng.exponential(25 if on else 12) + 2
        if spell and spell - 10 < T[i] < spell + 17:
            on = True
        if not lost[i]:
            V = np.eye(4); V[:3, :3] = Rs[i].T; V[:3, 3] = -Rs[i].T @ cs[i]; nm = f"key-{len(keys):04d}.jpg"; Pm = TL.proj_of(np.array([1.54, .7, .5, .5])); keys.append(dict(name=nm, t=round(float(T[i] + rng.uniform(.1, .6)), 3), w=480, h=1059, proj=list(Pm.T.ravel()), view=[round(float(v), 6) for v in V.T.ravel()]))
            sd = np.array([1, .8, 1]) * rng.uniform(.006, .02); sg = rng.uniform(.05, .15); c = Ct[i] + rng.normal(0, np.sqrt(sd ** 2 + off[0] ** 2)); j_ = i + int(round(late / dt)) if late else i; R = turn(rng.normal(0, np.radians(np.hypot(sg, off[1])), 3)) @ Rt[j_]; wrong = rng.uniform() < stray
            if wrong:
                c = c + rng.normal(0, .5, 3); R = turn(rng.normal(0, .05, 3)) @ R
            if spell and spell <= T[i] < spell + 7:
                c, wrong = c + [.33, .05, -.3], True
            c = c - ahead * R[:, 2]; M4 = np.eye(4); M4[:3, :3], M4[:3, 3] = R @ GL_CV, c
            P.append(dict(name=nm, all=dict(c2w=[float(v) for v in M4.ravel()], sd_m=sd.tolist(), sd_deg=[sg] * 3, points=200, frames=8) if on else None, passes=[], wrong=bool(wrong and on)))
        i += int(rng.uniform(.9, 1.6) / dt)
    json.dump(keys, open(f"{d}/keys-0000.json", "w"))
    i = np.sort(rng.integers(0, n, 9000)); v = np.c_[rng.uniform(-1, 1, 9000), np.full(9000, -1.45) + rng.normal(0, .03, 9000), rng.uniform(-1, 1, 9000)]; np.c_[T[i], 0 * T[i], cs[i] + v, 0 * T[i]].astype("<f4").tofile(f"{d}/cloud-0000.bin")   # the ground near the feet
    return dict(refs=[], walks={"1": P}), dict(T=T, C=Ct, R=Rt, cs=cs, Rs=Rs, M=M, jump=T[at], lost=lost)


def selftest():
    import tempfile
    t0 = time.time(); quiet = lambda *a, **k: None
    with tempfile.TemporaryDirectory() as t:
        d = f"{t}/a"; L, W = _made_up(d, mins=7., late=.02, ahead=.04, stalls=5, spell=60.); json.dump(L, open(f"{t}/l.json", "w")); said = []; z = run(f"{t}/l.json", d, "1", f"{t}/a.npz", say=lambda x: (said.append(x), print(x))); z = load(f"{t}/a.npz"); wrong = np.array([p["wrong"] for p in L["walks"]["1"]]); s = z["ph_solved"]
        true = lambda tt: np.stack([np.interp(tt, W["T"], W["C"][:, a]) for a in range(3)], 1); e = z["C"] - true(z["t"]); near = z["near_s"] < 3; e3 = IN * np.linalg.norm(e[near], axis=1); r = np.abs(e[near]) / z["sd_axis"][near]
        i = np.clip(np.searchsorted(W["T"], z["t"]), 0, len(W["T"]) - 1); ey = degs(z["R"], W["M"][i])[near]
        print(f"  made up: within 3 s of a photo the path is {pcts(e3)} in off, turned {pcts(ey, '%.2f')} deg; off by {np.sqrt(np.median(r ** 2) / .455):.2f} of what it says; of {wrong.sum()} wrong photos {(wrong & ~z['ph_used']).sum()} not used, of {(s & ~wrong).sum()} right ones {(s & ~wrong & ~z['ph_used']).sum()} lost")
        assert abs(z["size"] - 1.012) < max(.004, 3 * z["size_sd"]) and z["size_sd"] < .01 and np.degrees(np.linalg.norm(z["tilt"] - [.004, -.003])) < .15, "size or tilt not got back"
        assert np.percentile(e3, 50) < 1.6 and np.percentile(e3, 95) < 4 and .6 < np.sqrt(np.median(r ** 2) / .455) < 1.5 and np.percentile(ey, 80) < .35
        assert (wrong & z["ph_used"]).sum() <= .1 * wrong.sum() and (s & ~wrong & ~z["ph_used"]).sum() <= .05 * s.sum()
        assert z["broken"].sum() == 2 and all(np.abs(z["t"][z["broken"]] - j).min() < 1.2 for j in W["jump"]), "the planted jumps were not found"
        assert abs(np.nanmedian(z["ph_height"]) - 1.45) < .06
        # what others call: points put, no carrying across a break, a camera carried whole
        j = np.flatnonzero(near)[::50]; tt = z["t"][j]; k = np.clip(np.searchsorted(W["T"], tt), 0, len(W["T"]) - 1); v = np.random.default_rng(1).normal(0, 2, (len(j), 3)); P = W["cs"][k] + v; want = W["C"][k] + 1.012 * np.einsum("nij,nj->ni", W["M"][k], v)
        assert np.median(IN * np.linalg.norm(put(z, P, tt) - want, axis=1)) < 2.5; b = int(np.flatnonzero(z["broken"])[0]); assert np.isnan(put(z, P[:1], (z["t"][b] + z["t"][b - 1]) / 2)).all() and np.isfinite(put(z, P[:1], z["t"][b])).all()
        G = TL.four(W["Rs"][k], W["cs"][k]); G2 = camera(z, G, tt); assert np.median(degs(G2[:, :3, :3], W["R"][k])) < .4 and np.isnan(put(z, P, tt, within=-1.)).all()
        for sg in np.unique(np.cumsum(z["broken"])):                       # the seconds to a photo are counted on one side of a break
            m = np.cumsum(z["broken"]) == sg; u = z["ph_t"][z["ph_used"]]; assert (z["near_s"][m] + .05 >= np.abs(z["t"][m][:, None] - u[None]).min(1)).all()
        num = lambda what, of: float(next(x for x in of if what in x).split(what)[1].split()[0]); assert 15 < num("photo is taken", said) < 26 and .9 < num("cameras stand", said) < 2.4, "the late photos or the lens' error were not seen"
        # NOTHING PLANTED: no jump, no size, no tilt, no wander, no wrong photo is reported
        d = f"{t}/b"; L, W = _made_up(d, 1, 5., q=1e-5, qy=1e-6, size=1., tilt=(0., 0.), jumps=0, stray=0.); said = []; z = run(L, d, "1", f"{t}/b.npz", say=said.append); s = z["ph_solved"]
        print(f"  nothing planted: size {z['size']:.4f} +- {z['size_sd']:.4f}, tilt {np.degrees(np.linalg.norm(z['tilt'])):.3f} deg, breaks {z['broken'].sum()}, photos lost {(s & ~z['ph_used']).sum()} of {s.sum()}, wander learnt {IN * z['q'][0]:.2f} in a root second")
        assert abs(z["size"] - 1) < max(.0015, 3 * z["size_sd"]) and np.degrees(np.linalg.norm(z["tilt"])) < .06 and z["broken"].sum() == 0 and (s & ~z["ph_used"]).sum() <= .03 * s.sum() and IN * z["q"][0] < .35 and abs(num("photo is taken", said)) < 3 and abs(num("cameras stand", said)) < .5
        # too few photos: said, and nothing written
        for p in L["walks"]["1"][5:]:
            p["all"] = None
        assert run(L, d, "1", f"{t}/c.npz", say=quiet) is None and not os.path.exists(f"{t}/c.npz")
    print(f"tune_place: ok ({time.time() - t0:.0f} s)")


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    if len(a) != 4:
        raise SystemExit("tune_place.py <locate.json> <raw walk dir> <walk id> <out npz>  |  --selftest")
    print(f"walk {a[2]}, put on the twin by its photos"); run(*a)


if __name__ == "__main__":
    main()
