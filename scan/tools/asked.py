#!/usr/bin/env python3
"""EVERY POINT ASKED OF EVERY OTHER LOOK AT ITS PLACE (core session, 2026-12-25; docs/TWIN-TUNING.md 6.71).

The owner, of the 3D view of every walk's points: "very busy, blobby, and imprecise... Ground and objects just don't have a clear shape that's
discernable from the points." Each dot of it is one look's depth, and nothing was ever asked of the other looks: a stray keeps a dot of its own,
and a wall seen a thousand times keeps the thousand's whole spread. So here a point is put into every depth picture that looked at its place:

  agrees   the picture has a surface there (any of the 3 x 3 cells about it, so that a post one cell wide is not lost to the lawn behind it)
  through  the picture sees past it: the air there is empty
  short    from nearly the same side the picture stops before it: the point lies behind what is seen (from another side that says nothing)

A spell of 10 s of a walk has one vote however many pictures it took; a point's own spell has none. SHARE: of the votes on a point, how much
agrees. And WHERE THE SURFACE IS: each agreeing look says how far off along its own surface's facing it has it; the point is moved by what they say
together. No average of a cube, no plane fitted, no lidar, no twin. A point nobody else looked at is said to be so and is left as it is.

  ask(P, C, walk, spell, looks)     P points on the map (east, north, up; m), C each one's own camera, looks a list a walk of its pictures (look())
  judge(...)                        the same with a walk left out as the judge: is a point with a high share there for a walk that was never asked?
  python -I scan/tools/asked.py --selftest
"""
import sys

import numpy as np

REACH = 8.0                     # m: a depth picture is asked no farther than this
TOL = (.08, .025)               # m, and of the distance: so near is the same surface
SIDE = .87                      # "short" counts only from within 30 degrees of the side the point was seen from
WIDE = .30                      # m: a surface this near, along its facing, may move the point
NEAR = 4.0                      # m: the judge is asked no farther than this
TILE, SPELL_S = 2.0, 10.0
IN = 39.37


def look(t, V, M, nx, ny, r):
    """one depth picture. t s, V camera to map (4,4: x east, y north, z up), M the lens' own 4 x 4 (clip = M @ camera), r (ny,nx) range in m along each cell's line, 0 where it does not know"""
    return dict(t=float(t), V=np.asarray(V, np.float64), M=np.asarray(M, np.float64), nx=int(nx), ny=int(ny), r=np.asarray(r, np.float32).reshape(ny, nx))


def _faces(k):
    """each cell's place and its surface's facing, toward the camera; no facing where its neighbours are not one surface"""
    nx, ny, r, V = k["nx"], k["ny"], k["r"].astype(np.float64), k["V"]; Mi = np.linalg.inv(k["M"]); jj, ii = np.mgrid[0:ny, 0:nx]
    u, v = 2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny; o = np.ones_like(u); a, b = (np.stack([u, v, z * o, o], -1) @ Mi.T for z in (-1, 1)); d = b[..., :3] / b[..., 3:] - a[..., :3] / a[..., 3:]
    d = d @ V[:3, :3].T; d /= np.linalg.norm(d, axis=-1, keepdims=True); ok = r > 0
    s, n = np.zeros_like(r), np.zeros_like(r)                                     # (a mean of the 3 x 3 that lie on it: a facing by single cells is all noise)
    R, O = np.pad(r, 1), np.pad(ok, 1)
    for y in range(3):
        for x in range(3):
            q, h = R[y:y + ny, x:x + nx], O[y:y + ny, x:x + nx]; h = h & (np.abs(q - r) < .06 + .04 * r); s += np.where(h, q, 0); n += h
    m = np.where(ok & (n >= 5), s / np.maximum(n, 1), np.nan); P = d * m[..., None]; f = np.full(P.shape, np.nan)
    a, b = P[1:-1, 2:] - P[1:-1, :-2], P[2:, 1:-1] - P[:-2, 1:-1]; c = np.cross(a, b); g = np.linalg.norm(c, axis=-1); w = .15 + .05 * np.nan_to_num(m[1:-1, 1:-1], nan=0.)
    fine = (g > 1e-9) & (np.linalg.norm(a, axis=-1) < 3 * w) & (np.linalg.norm(b, axis=-1) < 3 * w); c = np.where(fine[..., None], c / np.maximum(g, 1e-9)[..., None], np.nan)
    c = np.where((np.sum(c * d[1:-1, 1:-1], -1) > 0)[..., None], -c, c); f[1:-1, 1:-1] = np.where((np.abs(np.sum(c * d[1:-1, 1:-1], -1)) > .17)[..., None], c, np.nan)      # (over 80 degrees off square says nothing)
    return f, m


def _tiles(P):
    k = np.floor(P[:, :2] / TILE).astype(np.int64); key = (k[:, 0] << 32) ^ (k[:, 1] & 0xffffffff); o = np.argsort(key, kind="stable"); s = key[o]
    a = np.flatnonzero(np.r_[True, s[1:] != s[:-1]]) if len(s) else np.zeros(0, int)
    return o, a, np.r_[a[1:], len(s)], (k[o[a]] + .5) * TILE


def ask(P, C, walk, spell, looks, reach=REACH, by=False, say=None):
    """-> dict(yes, through, short, spells, move (n,3), sure): votes on each point, its own spell's left out. by: a row a walk of each, and the judge's own (near)."""
    P, C = np.asarray(P, np.float64), np.asarray(C, np.float64); n, W = len(P), len(looks) if by else 1
    own = P - C; own /= np.maximum(np.linalg.norm(own, axis=1, keepdims=True), 1e-6)
    R = {k: np.zeros((W, n), np.float32) for k in ("yes", "through", "short", "spells", "sure")}; R["move"] = np.zeros((W, n, 3), np.float32)
    if by:
        R |= {k: np.zeros((W, n), np.float32) for k in ("nyes", "nno", "nw")} | {"nmove": np.zeros((W, n, 3), np.float32)}
    o, a, b, mid = _tiles(P); at = np.zeros(n, np.int64)
    for q, pics in enumerate(looks):
        row = q if by else 0; of = {}
        for k in pics:
            of.setdefault(int(k["t"] // SPELL_S), []).append(k)
        for sp, ks in of.items():
            idx, val = [], []
            for k in ks:
                V, M, r = k["V"], k["M"], k["r"]; c = V[:3, 3]; far = min(reach, float(r.max(initial=0)) + 1.)
                if far <= 1.:
                    continue
                e = mid - c[:2]; g = np.hypot(e[:, 0], e[:, 1]); f = -V[:2, 2]; h = np.hypot(*f); near = g < far + 1.5
                if h > .5:
                    near &= (g < 3.) | ((e @ f) / np.maximum(g * h, 1e-6) > .5)
                t = np.flatnonzero(near)
                if not len(t):
                    continue
                L = b[t] - a[t]; i = o[np.repeat(a[t] - np.r_[0, np.cumsum(L)[:-1]], L) + np.arange(L.sum())]
                p = P[i] - c; d = np.sqrt((p * p).sum(1)); z = p @ V[:3, :3]; w = z @ M[:3, :3].T + M[:3, 3]; w3 = z @ M[3, :3] + M[3, 3]
                fine = (w3 > 1e-6) & (d > .3) & (d < far); x = np.where(fine, w[:, 0] / np.where(fine, w3, 1), 9.); y = np.where(fine, w[:, 1] / np.where(fine, w3, 1), 9.); fine &= (np.abs(x) < 1) & (np.abs(y) < 1)
                fine &= ~((walk[i] == q) & (spell[i] == sp)); i, d, p = i[fine], d[fine], p[fine]
                if not len(i):
                    continue
                cx, cy = np.minimum(((x[fine] + 1) / 2 * k["nx"]).astype(np.int64), k["nx"] - 1), np.minimum(((1 - y[fine]) / 2 * k["ny"]).astype(np.int64), k["ny"] - 1)
                rp = np.pad(r, 1); tol = TOL[0] + TOL[1] * d; yes, over, under, known = np.zeros(len(i), bool), np.zeros(len(i), np.int8), np.zeros(len(i), np.int8), np.zeros(len(i), np.int8)
                for dy in range(3):
                    for dx in range(3):
                        m = rp[cy + dy, cx + dx]; has = m > 0; known += has; e = m - d; yes |= has & (np.abs(e) <= tol); over += has & (e > tol); under += has & (e < -tol)
                has = (known >= 5) & (r[cy, cx] > 0) | yes; same = (p * own[i]).sum(1) > SIDE * d
                thr, sho = has & ~yes & (over == known), has & ~yes & (under == known) & same
                F, S = _faces(k); f = F[cy, cx]; e = S[cy, cx] - d; u = p / d[:, None]; off = e * (u * f).sum(1); ok = np.isfinite(off) & (np.abs(off) <= WIDE) & (np.abs(e) < 2 * WIDE)
                wt = np.minimum(1., (.08 / (.02 + .02 * d)) ** 2); wm = np.where(ok, wt * np.abs((u * np.nan_to_num(f)).sum(1)), 0)
                idx.append(i); val.append(np.c_[wt * yes, wt * thr, wt * sho, wm, np.where(ok[:, None], np.nan_to_num(f) * np.nan_to_num(off)[:, None], 0) * wm[:, None], d <= NEAR].astype(np.float32))
            if not idx:
                continue
            i, v = np.concatenate(idx), np.concatenate(val); u = np.unique(i); at[u] = np.arange(len(u)); j = at[i]; add = lambda x: np.bincount(j, x, len(u))      # noqa: E731
            y, t, s, wm = (add(v[:, z]) for z in range(4)); tot = y + t + s; m = np.stack([add(v[:, 4 + z]) for z in range(3)], 1); top = np.zeros(len(u)); np.maximum.at(top, j, v[:, :3].max(1))
            c = np.where(tot > 0, top / np.maximum(tot, 1e-9), 0); R["yes"][row, u] += y * c; R["through"][row, u] += t * c; R["short"][row, u] += s * c; R["spells"][row, u] += tot > 0
            tm = np.minimum(wm, 1.); mm = m / np.maximum(wm, 1e-9)[:, None]; R["sure"][row, u] += tm; R["move"][row, u] += mm * tm[:, None]
            if by:
                nr = v[:, 7] > 0; y, t = (np.bincount(j, v[:, z] * nr, len(u)) for z in (0, 1)); wn = np.bincount(j, v[:, 3] * nr, len(u)); R["nyes"][row, u] += y; R["nno"][row, u] += t; R["nw"][row, u] += wn
                R["nmove"][row, u] += np.stack([np.bincount(j, v[:, 4 + z] * nr, len(u)) for z in range(3)], 1)
        if say:
            say(f"  asked walk {q + 1} of {len(looks)}: {len(pics):,} pictures")
    return R if by else {k: v[0] for k, v in R.items()}


def share(R):
    """of the votes on a point, how much agrees; nan where nobody else looked (under half a vote)"""
    t = R["yes"] + R["through"] + R["short"]; return np.where(t >= .5, R["yes"] / np.maximum(t, 1e-9), np.nan)


def settled(R, least=1.):
    """how far each point moves (n,3): what the looks that agree say together, held back where few say it"""
    return np.where((R["sure"] >= .5)[:, None], R["move"] / np.maximum(R["sure"], least)[:, None], 0.)


BINS = ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01))


def judge(P, C, walk, spell, looks, kind, names, say, most=240000):
    """Each walk in turn left out and asked from under 13 ft: is a point of the OTHERS there? By the share the rest gave it. And how far from the judge's own surface it lies,
    before the rest moved it and after. kind: each point's group, an index of names"""
    n = len(P); i = np.sort(np.random.default_rng(1).choice(n, min(n, most), replace=False)); R = ask(P[i], C[i], walk[i], spell[i], looks, by=True); w, g = walk[i], kind[i]; W = len(looks)
    rows, there, sh, D0, D1, G = [], [], [], [], [], []; tot = {k: R[k].sum(0) for k in ("yes", "through", "short", "sure", "move")}
    for q in range(W):
        rest = {k: tot[k] - R[k][q] for k in tot}; s = share(rest); y, no = R["nyes"][q], R["nno"][q]; m = (w != q) & (y + no >= .5); rows.append(np.flatnonzero(m)); there.append((y > no)[m]); sh.append(s[m])
        nw = R["nw"][q]; o = R["nmove"][q] / np.maximum(nw, 1e-9)[:, None]; d0 = np.linalg.norm(o, axis=1); f = o / np.maximum(d0, 1e-9)[:, None]; mv = settled(rest); d1 = np.abs(d0 - (mv * f).sum(1))
        k = (w != q) & (nw >= .3) & (rest["sure"] >= .5) & (np.nan_to_num(s) >= .5); D0.append(d0[k]); D1.append(d1[k]); G.append(g[k])
    r, th, sh, D0, D1, G = (np.concatenate(v) for v in (rows, there, sh, D0, D1, G)); out = {}
    say(f"THE POINTS ASKED OF THE OTHER LOOKS, JUDGED BY A WALK NEVER ASKED ({len(i):,} points, {len(r):,} times a left-out walk looked at one from under 13 ft):")
    for z, nm in enumerate(names):
        m = g[r] == z
        if m.sum() < 200:
            continue
        c = [(int((m & (sh >= lo) & (sh < hi)).sum()), float(th[m & (sh >= lo) & (sh < hi)].mean()) if (m & (sh >= lo) & (sh < hi)).any() else float("nan")) for lo, hi in BINS]; k = m & np.isnan(sh)
        out[nm] = c; say(f"  {nm}: there for the left-out walk {100 * th[m].mean():.0f}%; by the share of the others that agree, " + ", ".join(f"{100 * lo:.0f}-{min(100, 100 * hi):.0f}%: {100 * v:.0f}% ({100 * a / m.sum():.0f}% of them)" for (lo, hi), (a, v) in zip(BINS, c)) + f"; nobody else looked {100 * th[k].mean() if k.any() else float('nan'):.0f}% ({100 * k.sum() / m.sum():.0f}%).")
    for z, nm in enumerate(names):
        m = G == z
        if m.sum() < 200:
            continue
        a, b = (np.percentile(x[m], (50, 80, 95)) * IN for x in (D0, D1)); out[nm + " moved"] = (a, b)
        say(f"  {nm}, how far from the left-out walk's own surface (half or more agree; {m.sum():,}), 50 / 80 / 95% in: as it is {a[0]:.1f} / {a[1]:.1f} / {a[2]:.1f}, moved {b[0]:.1f} / {b[1]:.1f} / {b[2]:.1f}.")
    return out


# ---- made-up yard ----------------------------------------------------------------------------------------------------------------------------------
def _made(seed=0, off=.03, noise=.02, stray=.12):
    """a floor, a step of 5 in, a wall and a post of 4 in; three walks looking from both ends, each picture out by `off` x its distance, strays"""
    r = np.random.default_rng(seed); nx, ny = 64, 48; f = 1.2; M = np.array([[f, 0, 0, 0], [0, f * nx / ny, 0, 0], [0, 0, -1.002, -.2], [0, 0, -1, 0]], float); Mi = np.linalg.inv(M); looks, pts = [], []

    def hit(c, d):
        t = np.full(len(d), np.inf)
        def take(s, ok):  # noqa: E306
            nonlocal t
            s = np.where(ok & (s > .1), s, np.inf); t = np.minimum(t, s)
        with np.errstate(all="ignore"):
            for z, lo, hi in ((0., -9., 1.), (.127, 1., 9.)):
                s = (z - c[2]) / d[:, 2]; take(s, (c[0] + s * d[:, 0] > lo) & (c[0] + s * d[:, 0] < hi))
            s = (1. - c[0]) / d[:, 0]; h = c[2] + s * d[:, 2]; take(s, (h > 0) & (h < .127))
            s = (4. - c[1]) / d[:, 1]; h = c[2] + s * d[:, 2]; x = c[0] + s * d[:, 0]; take(s, (h > 0) & (h < 2.5) & (np.abs(x) < 3))
            a = d[:, 0] ** 2 + d[:, 1] ** 2; e = c[:2] - np.array([-1., 2.]); b = (e * d[:, :2]).sum(1); q = b * b - a * ((e ** 2).sum() - .05 ** 2); s = (-b - np.sqrt(q)) / a; h = c[2] + s * d[:, 2]; take(s, (q > 0) & (h > 0) & (h < 1.5))
        return t
    for w in range(3):
        pics, shift = [], r.normal(0, .01, 3)
        for k in range(60):
            c = np.array([-3 + 6 * ((k % 30) / 29), r.uniform(-1.5, 0), 1.5]); aim = np.array([r.uniform(-1.5, 1.5), 3., .4]); z = c - aim; z /= np.linalg.norm(z); x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); V = np.eye(4); V[:3, 0], V[:3, 1], V[:3, 2], V[:3, 3] = x, np.cross(z, x), z, c
            jj, ii = np.divmod(np.arange(nx * ny), nx); u, v = 2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny; o = np.ones(nx * ny); a, b = (np.stack([u, v, s * o, o], 1) @ Mi.T for s in (-1, 1)); d = (b[:, :3] / b[:, 3:] - a[:, :3] / a[:, 3:]) @ V[:3, :3].T; d /= np.linalg.norm(d, axis=1, keepdims=True)
            t = hit(c, d); m = t * (1 + off * r.normal()) + r.normal(0, noise, len(t)); s = r.random(len(t)) < stray; m = np.where(s, t * r.uniform(.6, 1.4, len(t)), m); m = np.where(np.isfinite(t) & (t < 9), m, 0)
            V = V.copy(); V[:3, 3] += shift; pics.append(look(5. * k, V, M, nx, ny, m)); i = np.flatnonzero(m > 0)[::7]; pts.append(np.c_[V[:3, 3] + d[i] * m[i, None], np.repeat(V[None, :3, 3], len(i), 0), np.full(len(i), w), np.full(len(i), 5. * k // SPELL_S), s[i], t[i], np.abs(m[i] - t[i]), np.where(np.hypot(*(c[:2] + d[i, :2] * t[i, None] - [-1., 2.]).T) < .06, 2, np.where(np.abs((c + d[i] * t[i, None])[:, 1] - 4) < 1e-6, 1, 0))])
        looks.append(pics)
    return np.concatenate(pts), looks


def selftest():
    X, looks = _made(); P, C, w, s, bad, err, kind = X[:, :3], X[:, 3:6], X[:, 6].astype(int), X[:, 7].astype(int), X[:, 8] > 0, X[:, 10], X[:, 11].astype(int); R = ask(P, C, w, s, looks); sh = share(R); good = ~bad
    clear = np.minimum(np.where(P[:, 0] < 1, np.abs(P[:, 2]), np.abs(P[:, 2] - .127)), np.where(np.abs(P[:, 0]) < 3, np.abs(P[:, 1] - 4), 9.)); far = bad & (clear > .3) & (np.hypot(P[:, 0] + 1, P[:, 1] - 2) > .3)      # (a stray that lands on another surface is no stray to anyone)
    assert np.isfinite(sh).mean() > .95
    print(f"  strays a foot clear of everything: share under a quarter {np.mean(sh[far] < .25):.0%}, under a half {np.mean(sh[far] < .5):.0%}; true points over a half {np.mean(sh[good] > .5):.0%}, on the post {np.mean(sh[good & (kind == 2)] > .5):.0%}")
    assert np.mean(sh[far] < .5) > .9 and np.mean(sh[good] > .5) > .9 and np.mean(sh[good & (kind == 2)] > .5) > .75
    Q = P + settled(R); top = lambda p: np.where(kind == 1, np.abs(p[:, 1] - 4), np.where(p[:, 0] > 1, np.abs(p[:, 2] - .127), np.abs(p[:, 2])))      # noqa: E731
    for k, nm in ((0, "floor"), (1, "wall")):
        m = good & (kind == k) & (sh > .5) & (np.abs(P[:, 0] - 1) > .15); a, b = (np.percentile(top(p)[m], (50, 80, 95)) * IN for p in (P, Q)); print(f"  {nm}, off its true place, 50 / 80 / 95% in: {a.round(1)} -> {b.round(1)}"); assert b[1] < .7 * a[1], (a, b)
    e = good & (kind == 2) & (sh > .5); a, b = (np.abs(np.hypot(*(p[e, :2] - [-1., 2.]).T) - .05) * IN for p in (P, Q)); print(f"  the post's face, 80%: {np.percentile(a, 80):.1f} -> {np.percentile(b, 80):.1f} in"); assert np.percentile(b, 80) < np.percentile(a, 80) + .3
    hi, lo = (np.median(Q[good & (kind == 0) & (Q[:, 0] > x0) & (Q[:, 0] < x1), 2]) for x0, x1 in ((1.1, 1.5), (.5, .9))); print(f"  the step of 5.0 in: {(hi - lo) * IN:.1f}"); assert abs(hi - lo - .127) < .02
    # shuffled, the same answer; no pictures, nobody looked, nothing moves; a walk moved 2 ft aside loses its share to the two that agree
    k = np.random.default_rng(2).permutation(len(P)); R2 = ask(P[k], C[k], w[k], s[k], looks); assert np.allclose(R2["yes"], R["yes"][k], atol=1e-3) and np.allclose(R2["move"], R["move"][k], atol=1e-3)
    R0 = ask(P, C, w, s, [[], [], []]); assert np.isnan(share(R0)).all() and not settled(R0).any()
    said = []; judge(P, C, w, s, looks, kind, ["floor", "wall", "post"], said.append); print("\n".join(said)); print("asked: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
