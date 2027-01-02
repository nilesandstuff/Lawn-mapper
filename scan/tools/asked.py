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

THE GROUND'S OWN (the study word ground-even of surfaces.py, OFF; docs/TWIN-TUNING.md 6.129): a ground point OVER another look's ground is seen past from every side, one UNDER it is heard of only from its own side, so a ground point stands
in doubt for lying high far oftener than for lying low. With `ground` given, a look whose own ground lies over such a point, all round it and by no more than a foot, counts against it from any side: hides(). It only ever makes a point fainter.

  ask(P, C, walk, spell, looks)     P points on the map (east, north, up; m), C each one's own camera, looks a list a walk of its pictures (look())
  judge(...)                        the same with a walk left out as the judge: is a point with a high share there for a walk that was never asked?
  judge_far(...)                    of every point, by a walk left out: is something there, or is it CLEAR for 2 ft round? (word asked-far, off; docs/TWIN-TUNING.md 6.103; tried in asked_far_yard.py)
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
RING = .6096                    # m, 2 ft: CLEAR is said of a point with nothing this near on any side
_k = np.arange(150) + .5; DISC = np.stack([np.sqrt(_k / 150) * np.cos(_k * 2.399963), np.sqrt(_k / 150) * np.sin(_k * 2.399963)], 1)      # 150 places spread evenly over a disc: 3.5 in apart on one 2 ft in radius
CUBE = .0762                    # m, 3 in: the 3D view keeps one dot of such a cube (surfaces.py CLOUD_VOX_M)
IN = 39.37
GROUNDS = (1, 3, 4)             # (ground-even) what a picture must call a cell for it to be its ground: turf, porous, paved (ground_labels.py)
NO_GROUND = (2, 5, 6, 8, 9, 10, 11, 12)      # and the points used as ground that are NOT asked so, by their own names: low plants, rock, a tree, built, a floor, a roof from under, pool, evergreen
PLACE, CELLS, SIDES, UP, CAP, BY = .1524, 3, 3, .8, .3048, .0762      # m on the flat about the point, 6 in; that many cells at least; on that many of its four sides; how far the cell faces up (37 degrees off level); m, 12 in: ground farther over it is a bank or a wall's top, and says nothing; m, 3 in: the nearest cell is no farther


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


def _clear(k, p, d):
    """Which points a picture sees CLEAR all round: of the lines through the 2 ft ball about the point, none ends inside it, and half or more go right through. (One that ends before the ball, leaves the picture or is not known did not see that side.)
    p the points from the camera on the map, d their distances. A thing before the ball or behind it speaks neither way; one inside it speaks against, however thin, where one line in 150 ends on it"""
    out, V, M, r = np.zeros(len(d), bool), k["V"][:3, :3], k["M"], k["r"]; q = np.flatnonzero((d <= NEAR) & (d > 1.2 * RING))
    for i in np.array_split(q, max(1, len(q) // 4000)):
        if not len(i):
            continue
        u = p[i] / d[i, None]; a = np.cross(u, np.where(np.abs(u[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(u, a)
        s = p[i][:, None] + RING * (DISC[None, :, :1] * a[:, None] + DISC[None, :, 1:] * b[:, None]); z = s @ V; w = z @ M[:3, :3].T + M[:3, 3]; w3 = z @ M[3, :3] + M[3, 3]; ok = w3 > 1e-6; f = np.where(ok, w3, 1.); x, y = w[..., 0] / f, w[..., 1] / f; ok &= (np.abs(x) < 1) & (np.abs(y) < 1)
        m = np.where(ok, r[np.clip(((1 - y) / 2 * k["ny"]).astype(np.int64), 0, k["ny"] - 1), np.clip(((x + 1) / 2 * k["nx"]).astype(np.int64), 0, k["nx"] - 1)], 0.)
        l = np.sqrt(d[i, None] ** 2 + (RING ** 2 * (DISC ** 2).sum(1))[None]); mid = d[i, None] ** 2 / l; h = np.sqrt(np.maximum(RING ** 2 - d[i, None] ** 2 + mid ** 2, 0))      # (how far along each line the ball's middle is, and half of what of the line lies in it)
        out[i] = ~((m >= mid - h) & (m <= mid + h) & (m > 0)).any(1) & ((m > mid + h).mean(1) >= .5)
    return out


def hides(k, F, X, up):
    """(ground-even) Does this picture's OWN GROUND lie over the points X (on the map)? Of its cells within 6 in of the point on the flat that it calls ground and that face up, 3 or more, on three of the point's four sides: each is carried to the
    point by its own tilt, and the middle one stands over it by more than `up` (m: the same allowance that a point over the ground has) and by less than a foot;
    and so, over it, stands the nearest of them, within 3 in. All round and no more than a foot, for a kerb, a step and a pit's lip are ground too, and hide true low ground; the nearest by itself, for a small hole has its rim all round"""
    from scipy.spatial import cKDTree
    out, r, V, nx, ny = np.zeros(len(X), bool), k["r"], k["V"], k["nx"], k["ny"]; g = np.flatnonzero((r.ravel() > 0) & k["ground"].ravel() & (np.nan_to_num(F[..., 2]).ravel() > UP))
    if len(g) < CELLS or not len(X):
        return out
    Mi = np.linalg.inv(k["M"]); j, i = np.divmod(g, nx); u, v, o = 2 * (i + .5) / nx - 1, 1 - 2 * (j + .5) / ny, np.ones(len(g)); a, b = (np.stack([u, v, z * o, o], 1) @ Mi.T for z in (-1, 1)); d = (b[:, :3] / b[:, 3:] - a[:, :3] / a[:, 3:]) @ V[:3, :3].T
    Q = V[:3, 3] + d / np.linalg.norm(d, axis=1, keepdims=True) * r.ravel()[g, None]; f = F.reshape(-1, 3)[g]; lo, hi = X[:, :2].min(0) - PLACE, X[:, :2].max(0) + PLACE; w = ((Q[:, :2] >= lo) & (Q[:, :2] <= hi)).all(1); Q, f = Q[w], f[w]
    if len(Q) < CELLS:
        return out
    e, j = cKDTree(Q[:, :2]).query(X[:, :2], k=12, distance_upper_bound=PLACE); has = np.isfinite(e); m = np.flatnonzero(has.sum(1) >= CELLS); has, j = has[m], np.where(has, j, 0)[m]; x = X[m, None, :2] - Q[j][..., :2]; at = (x[..., 0] > 0) * 2 + (x[..., 1] > 0); round_ = sum((has & (at == z)).any(1) for z in range(4)) >= SIDES
    gap = np.where(has, Q[j][..., 2] - (f[j][..., :2] * x).sum(-1) / f[j][..., 2] - X[m, 2:3], np.nan); by = (e[m, 0] <= BY) & (gap[:, 0] > up[m]); gap = np.nanmedian(gap, 1) if len(m) else np.zeros(0); out[m] = round_ & by & (gap > up[m]) & (gap < CAP); return out


def ask(P, C, walk, spell, looks, reach=REACH, by=False, say=None, clear=False, ground=None, rule=None):
    """-> dict(yes, through, short, spells, move (n,3), sure): votes on each point, its own spell's left out. by: a row a walk of each, and the judge's own (near). clear, with by: the judge's own that see clear past (nclear), of the other walks' points alone.
    ground (n, True: a ground point; the pictures then carry their own ground cells, look()["ground"]): three rows more, eyes, ethrough, eshort, the same votes with hides() among them; share(R) is then as ever and evenly(R) the other. rule: asked in the place of hides() (a judge's null)"""
    P, C = np.asarray(P, np.float64), np.asarray(C, np.float64); n, W = len(P), len(looks) if by else 1
    own = P - C; own /= np.maximum(np.linalg.norm(own, axis=1, keepdims=True), 1e-6)
    R = {k: np.zeros((W, n), np.float32) for k in ("yes", "through", "short", "spells", "sure")}; R["move"] = np.zeros((W, n, 3), np.float32)
    if by:
        R |= {k: np.zeros((W, n), np.float32) for k in ("nyes", "nno", "nw") + ("nclear",) * bool(clear)} | {"nmove": np.zeros((W, n, 3), np.float32)}
    R |= {k: np.zeros((W, n), np.float32) for k in ("eyes", "ethrough", "eshort") * (ground is not None)}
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
                if clear:
                    clr = np.zeros(len(i)); t = np.flatnonzero(thr & (walk[i] != q)); clr[t] = _clear(k, p[t], d[t])      # (a walk is no judge of its own points)
                F, S = _faces(k)
                if ground is not None:
                    hid = np.zeros(len(i), bool); t = np.flatnonzero(has & ~yes & ~thr & ~sho & ground[i]) if k.get("ground") is not None else ()
                    if len(t):
                        hid[t] = (rule or hides)(k, F, P[i[t]], tol[t] * np.abs(p[t, 2]) / d[t])      # (the allowance along the line of sight, told in height)
                f = F[cy, cx]; e = S[cy, cx] - d; u = p / d[:, None]; off = e * (u * f).sum(1); ok = np.isfinite(off) & (np.abs(off) <= WIDE) & (np.abs(e) < 2 * WIDE)
                wt = np.minimum(1., (.08 / (.02 + .02 * d)) ** 2); wm = np.where(ok, wt * np.abs((u * np.nan_to_num(f)).sum(1)), 0)
                idx.append(i); val.append(np.c_[wt * yes, wt * thr, wt * sho, wm, np.where(ok[:, None], np.nan_to_num(f) * np.nan_to_num(off)[:, None], 0) * wm[:, None], d <= NEAR, *((wt * clr,) if clear else ()), *((wt * hid,) if ground is not None else ())].astype(np.float32))
            if not idx:
                continue
            i, v = np.concatenate(idx), np.concatenate(val); u = np.unique(i); at[u] = np.arange(len(u)); j = at[i]; add = lambda x: np.bincount(j, x, len(u))      # noqa: E731
            y, t, s, wm = (add(v[:, z]) for z in range(4)); tot = y + t + s; m = np.stack([add(v[:, 4 + z]) for z in range(3)], 1); top = np.zeros(len(u)); np.maximum.at(top, j, v[:, :3].max(1))
            c = np.where(tot > 0, top / np.maximum(tot, 1e-9), 0); R["yes"][row, u] += y * c; R["through"][row, u] += t * c; R["short"][row, u] += s * c; R["spells"][row, u] += tot > 0
            if ground is not None:
                s = s + add(v[:, -1]); tot = y + t + s; np.maximum.at(top, j, v[:, -1]); c = np.where(tot > 0, top / np.maximum(tot, 1e-9), 0); R["eyes"][row, u] += y * c; R["ethrough"][row, u] += t * c; R["eshort"][row, u] += s * c
            tm = np.minimum(wm, 1.); mm = m / np.maximum(wm, 1e-9)[:, None]; R["sure"][row, u] += tm; R["move"][row, u] += mm * tm[:, None]
            if by:
                nr = v[:, 7] > 0; y, t = (np.bincount(j, v[:, z] * nr, len(u)) for z in (0, 1)); wn = np.bincount(j, v[:, 3] * nr, len(u)); R["nyes"][row, u] += y; R["nno"][row, u] += t; R["nw"][row, u] += wn
                R["nmove"][row, u] += np.stack([np.bincount(j, v[:, 4 + z] * nr, len(u)) for z in range(3)], 1)
                if clear:
                    R["nclear"][row, u] += np.bincount(j, v[:, 8] * nr, len(u))
        if say:
            say(f"  asked walk {q + 1} of {len(looks)}: {len(pics):,} pictures")
    return R if by else {k: v[0] for k, v in R.items()}


def share(R):
    """of the votes on a point, how much agrees; nan where nobody else looked (under half a vote)"""
    t = R["yes"] + R["through"] + R["short"]; return np.where(t >= .5, R["yes"] / np.maximum(t, 1e-9), np.nan)


def evenly(R):
    """(ground-even) the same with the looks whose own ground lies over the point. A point is only ever made fainter: never above share(), and one nobody else looked at stays so unless what is now heard is against it"""
    a = share(R); t = R["eyes"] + R["ethrough"] + R["eshort"]; e = np.where(t >= .5, R["eyes"] / np.maximum(t, 1e-9), np.nan); return np.where(np.isnan(a), np.where(np.nan_to_num(e, nan=1.) < .5, e, np.nan), np.fmin(a, e))


def settled(R, least=1.):
    """how far each point moves (n,3): what the looks that agree say together, held back where few say it"""
    return np.where((R["sure"] >= .5)[:, None], R["move"] / np.maximum(R["sure"], least)[:, None], 0.)


BINS = ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1.01))


def judge(P, C, walk, spell, looks, kind, names, say, most=240000, ground=None):
    """Each walk in turn left out and asked from under 13 ft: is a point of the OTHERS there? By the share the rest gave it. And how far from the judge's own surface it lies,
    before the rest moved it and after. kind: each point's group, an index of names. ground: as ask()'s, and the share is then evenly()'s"""
    n = len(P); i = np.sort(np.random.default_rng(1).choice(n, min(n, most), replace=False)); R = ask(P[i], C[i], walk[i], spell[i], looks, by=True, ground=None if ground is None else ground[i]); w, g = walk[i], kind[i]; W = len(looks); of = share if ground is None else evenly
    rows, there, sh, D0, D1, G = [], [], [], [], [], []; tot = {k: R[k].sum(0) for k in ("yes", "through", "short", "sure", "move", *(("eyes", "ethrough", "eshort") if ground is not None else ()))}
    for q in range(W):
        rest = {k: tot[k] - R[k][q] for k in tot}; s = of(rest); y, no = R["nyes"][q], R["nno"][q]; m = (w != q) & (y + no >= .5); rows.append(np.flatnonzero(m)); there.append((y > no)[m]); sh.append(s[m])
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


# ---- EVERY POINT, BY A WALK LEFT OUT: THERE, CLEAR, OR NEITHER (word asked-far, off; docs/TWIN-TUNING.md 6.103; every number of its rules is fixed there) ----
LOOSE_KINDS = (1, 3, 4)          # built, low plants, the rest: what rule L asks (a tree's twigs are looked through)


def tell_far(P, walk, kind, W, SH, CO, votes, names, say):
    """What judge_far says of its two tables: SH[q] each point's share by the walks other than q (0 to 200, 255 nobody), CO[q] what q made of it (1 there, 2 clear, 3 neither, 0 it did not look). -> the words and their numbers"""
    from scipy.spatial import cKDTree
    out = {}; pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "none"  # noqa: E731
    bins = [("under 10%", 0, 20), ("10-25%", 20, 50), ("25-50%", 50, 100), ("50-75%", 100, 150), ("over 75%", 150, 201), ("nobody else looked", 255, 256)]
    T = np.zeros((W, len(names), len(bins), 4), np.int64)
    for q in range(W):
        for b, (_, lo, hi) in enumerate(bins):
            k = (SH[q] >= lo) & (SH[q] < hi); T[q, :, b] = np.bincount(kind[k] * 4 + CO[q][k], minlength=4 * len(names)).reshape(-1, 4)
    A = T.sum(0); out["table"] = A
    say(f"EVERY POINT ASKED OF A WALK LEFT OUT ({len(P):,} points, {int(A[:, :, 1:].sum()):,} times a left-out walk looked at one from under 13 ft): is something there / is it CLEAR, nothing standing within 2 ft of it / neither")
    for z, nm in enumerate(names):
        if A[z, :, 1:].sum() >= 200:
            say(f"  {nm}, by the share of the others that agree: " + "; ".join(f"{b} " + " / ".join(pc(A[z, i, c], A[z, i, 1:].sum()) for c in (1, 2, 3)) + f" of {int(A[z, i, 1:].sum()):,}" for i, (b, _, _) in enumerate(bins) if A[z, i, 1:].any()) + ".")
    say("  WHAT THE OTHERS SAID of points with a share under 10%, of all their votes (there / seen past / stops short of it from the same side): " + "; ".join(f"{nm} " + " / ".join(pc(v, votes[z].sum()) for v in votes[z]) for z, nm in enumerate(names) if votes[z].sum() > 0) + ".")
    # rule L
    L = T[:, list(LOOSE_KINDS), 0].sum(1); n = L[:, 1] + L[:, 2]; far = L[:, 2] / np.maximum(n, 1); asked = n >= 200; N = int(n.sum()); share_ = L[:, 2].sum() / max(1, N)
    place = np.unique(np.floor(P[:, :2] / 8) @ [1e5, 1.], return_inverse=True)[1].ravel(); by_place = np.zeros((int(place.max(initial=0)) + 1, 2), np.int64)      # (26 ft squares: no word may hang on one thing, a car moved or a pane of glass)
    for q in range(W):
        k = (SH[q] < 20) & np.isin(kind, LOOSE_KINDS)
        for z in (1, 2):
            by_place[:, z - 1] += np.bincount(place[k & (CO[q] == z)], minlength=len(by_place))
    rest_ = by_place.sum(0) - by_place[by_place[:, 1].argmax()]; share1 = float(rest_[1] / max(1, rest_.sum())); ok = share_ >= .8 and share1 >= .8 and 3 * int((far[asked] >= .8).sum()) >= 2 * int(asked.sum()); out["L"] = "NOT TOLD" if N < 1000 or rest_.sum() < 500 or asked.sum() < 2 else "HOLDS" if ok else "FAILS"; out["L_share"] = float(share_)
    say(f"  RULE L: of built, low-plant and other points with a share under 10% that are there or clear for the left-out walk, {100 * share_:.0f}% are clear ({N:,}), {100 * share1:.0f}% of {int(rest_.sum()):,} without the one 26 ft square with the most (it asks 80% of 1,000 or more, of 500 without, and in two thirds of the judging walks with 200, two at least); by judging walk: "
        + ", ".join(f"{q + 1}: {100 * far[q]:.0f}% of {int(n[q]):,}{'' if asked[q] else ' (too few)'}" for q in range(W)) + f". {out['L']}")
    # rule Q4: quiet as the 3D view would have it (6.103 (4)): one dot a 3 in cube, one borne out kept before any other
    c = np.floor(P / CUBE).astype(np.int64) + (1 << 20); _, c = np.unique((c[:, 0] << 42) | (c[:, 1] << 21) | c[:, 2], return_inverse=True); c = c.ravel(); m = int(c.max(initial=-1)) + 1; Q = np.zeros((W, 2, 2, 2), np.int64)      # (walk, ground or built, quiet or borne out, there or all)
    for q in range(W):
        rest = walk != q; good = rest & (kind < 2) & (SH[q] >= 100) & (SH[q] <= 200); taken = np.zeros(m, bool); taken[c[good]] = True
        for z in (0, 1):
            g = np.flatnonzero(good & (kind == z)); g = g[np.unique(c[g], return_index=True)[1]]; look_ = rest & (kind == z) & (CO[q] > 0); i = np.flatnonzero(look_ & (SH[q] == 255) & ~taken[c]); Q[q, z, 1] = (CO[q][look_ & good] == 1).sum(), (look_ & good).sum()
            if len(g) >= 3 and len(i):
                i = i[np.isfinite(cKDTree(P[g]).query(P[i], k=3, distance_upper_bound=RING, workers=-1)[0][:, 2])]; Q[q, z, 0] = (CO[q][i] == 1).sum(), len(i)
    word = []
    for z in (0, 1):
        a = Q[:, z].sum(0); s = a[:, 0] / np.maximum(a[:, 1], 1); w = Q[:, z, :, 0] / np.maximum(Q[:, z, :, 1], 1); on = (Q[:, z, 0, 1] >= 300) & (Q[:, z, 1, 1] > 0); less = w[:, 1] - w[:, 0]
        word.append("NOT TOLD" if a[0, 1] < 2000 or on.sum() < 2 else "HOLDS" if s[1] - s[0] >= .1 and 3 * int((less[on] >= .1).sum()) >= 2 * int(on.sum()) else "FAILS"); out[f"Q4 {names[z]}"] = (float(s[0]), float(s[1]), int(a[0, 1]))
        say(f"  RULE Q4, {names[z]}: a QUIET point (nobody else looked, 3 borne out of its own sort within 2 ft) is there for the left-out walk {100 * s[0]:.0f}% of {int(a[0, 1]):,}, one with half or more agreeing {100 * s[1]:.0f}% of {int(a[1, 1]):,} (it asks 10 points in 100 fewer of 2,000 or more, and in two thirds of the judging walks with 300, two at least); by judging walk: "
            + ", ".join(f"{q + 1}: {100 * w[q, 0]:.0f}% to {100 * w[q, 1]:.0f}% ({int(Q[q, z, 0, 1]):,}){'' if on[q] else ' too few'}" for q in range(W)) + f". {word[-1]}")
    out["Q4"] = "FAILS" if "FAILS" in word else "NOT TOLD" if "NOT TOLD" in word else "HOLDS"; say(f"  WORDS OF THIS LOT: L {out['L']}; Q4 {out['Q4']} (Q4 is a rule on the first lot, told on the other). Glass, wires and moved things pass for strays here: L may allow a design, never a taking out."); return out


def judge_far(P, C, walk, spell, looks, kind, names, say, chunk=1000000):
    """Each walk left out in turn, its looks from under 13 ft asked of EVERY point of the others. kind: 0 ground, 1 built, then names' own. Prints; nothing is moved, dropped or kept"""
    P, C, walk, spell, kind = np.asarray(P, np.float64), np.asarray(C, np.float64), np.asarray(walk), np.asarray(spell), np.asarray(kind).astype(np.int64); n, W = len(P), len(looks); SH, CO = np.full((W, n), 255, np.uint8), np.zeros((W, n), np.uint8); votes = np.zeros((len(names), 3))
    for a in range(0, n, chunk):
        i = slice(a, min(n, a + chunk)); R = ask(P[i], C[i], walk[i], spell[i], looks, by=True, clear=True); tot = {k: R[k].sum(0) for k in ("yes", "through", "short")}
        for q in range(W):
            rest = {k: tot[k] - R[k][q] for k in tot}; s = share(rest); y, no = R["nyes"][q], R["nno"][q]; m = (walk[i] != q) & (y + no >= .5)
            CO[q, i] = np.where(~m, 0, np.where(y > no, 1, np.where(2 * R["nclear"][q] >= y + no, 2, 3))); SH[q, i] = np.where(np.isnan(s), 255, np.round(np.nan_to_num(s) * 200)); k = m & (SH[q, i] < 20)
            for v, w in enumerate(("yes", "through", "short")):
                votes[:, v] += np.bincount(kind[i][k], np.maximum(rest[w][k], 0), len(names))
    return tell_far(P, walk, kind, W, SH, CO, votes, names, say)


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
