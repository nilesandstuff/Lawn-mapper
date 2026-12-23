"""
THE TOGETHER FILE'S POINTS, STUDIED (core session, 2026-11-30; surfaces.py calls these when SURF_STUDY asks).

The owner, for the day: "work on these things to get the most of the data we have and trim the bad data and unnecessary
data. Refine the walls, the ground, trees, and use the improved sky labels to get a better view of roof peaks and trees...
find ways to do it programmatically with the goal of having it all work when the eventual live app launches... For my
property we have the advantage of having a lot of walks... Most users of the live app won't have this many walks". So
every rule here works on ONE walk by itself; the many walks only measure it.

  register_pictures   each picture's wall cells set onto the wall its walk's pictures agree on (a shift across the
                      walls, in the plan), proved on squares it was not fitted on (docs/SCAN-PLAN.md 127: one walk's
                      pictures stand 26.8 in apart on a wall)
  sky_counts          how many of a walk's sky rays (the yard labeller's sky, the cells all round it sky too) pass
                      through each block: a cell where the walk saw sky through is not there
  reliability         which cells another walk's best depth confirms, by what one walk alone knows of them (its depth,
                      its range, how many of its own pictures saw that foot): the rules a single walk can keep
  trust               those rules as a table (bins of what one walk knows), fitted on half the walks and measured on
                      the other half; trust-apply leaves out the bins under half confirmed

Counts, shares and distances only: the log is public.
"""
import numpy as np

WALL_K = 8


def _tiles(x, z, tile):
    ix = np.floor(x / tile).astype(np.int64); iz = np.floor(z / tile).astype(np.int64)
    return ((ix + (1 << 20)) << 21) | (iz + (1 << 20)), ix, iz


def _fill_smooth(sx, sz, has, win=5):
    """The shifts of the pictures with walls, a running median over the pictures in order, carried to the pictures
    without (the nearest by number): the phone's drift is slow."""
    idx = np.flatnonzero(has)
    if not len(idx):
        return sx * 0, sz * 0
    hx, hz = sx[idx], sz[idx]
    mx = np.array([np.median(hx[max(0, i - win // 2):i + win // 2 + 1]) for i in range(len(idx))])
    mz = np.array([np.median(hz[max(0, i - win // 2):i + win // 2 + 1]) for i in range(len(idx))])
    allp = np.arange(len(sx))
    near = idx[np.clip(np.searchsorted(idx, allp), 0, len(idx) - 1)]
    near2 = idx[np.clip(np.searchsorted(idx, allp) - 1, 0, len(idx) - 1)]
    pick = np.where(np.abs(near - allp) <= np.abs(near2 - allp), near, near2)
    pos = np.searchsorted(idx, pick)
    return mx[pos], mz[pos]


def _patches(X, Z, PI, tile=1.2, radius=1.0, across=0.6, min_cells=40, min_pics=3, line=0.2):
    """The walls' patches: a centre every tile the walls' cells fill, the cells within radius of it, their line by PCA
    (kept when thin: the smaller spread under line of the larger), and the cells within across of that line. -> [(member
    indices, normal (2,), centre (2,), parity)]"""
    from scipy.spatial import cKDTree
    key, ix, iz = _tiles(X, Z, tile)
    u, inv = np.unique(key, return_inverse=True); inv = inv.ravel()
    n = np.bincount(inv, minlength=len(u))
    cx = np.bincount(inv, X, len(u)) / np.maximum(n, 1); cz = np.bincount(inv, Z, len(u)) / np.maximum(n, 1)
    par = np.zeros(len(u), np.int64); par[inv] = (ix + iz) & 1
    tree = cKDTree(np.c_[X, Z])
    out = []
    for t in np.flatnonzero(n >= min_cells // 2):
        m = np.asarray(tree.query_ball_point([cx[t], cz[t]], radius), np.int64)
        if len(m) < min_cells:
            continue
        px, pz = X[m] - X[m].mean(), Z[m] - Z[m].mean()
        cov = np.array([[px @ px, px @ pz], [px @ pz, pz @ pz]]) / len(m)
        ev, evec = np.linalg.eigh(cov)
        if ev[0] > line * ev[1]:
            continue
        nrm = evec[:, 0]
        d = px * nrm[0] + pz * nrm[1]
        m = m[np.abs(d - np.median(d)) < across]
        if len(m) < min_cells or len(np.unique(PI[m])) < min_pics:
            continue
        out.append((m, nrm, np.array([X[m].mean(), Z[m].mean()]), int(par[t])))
    return out


def register_pictures(x, z, h, kind, pic, tile=1.2, iters=3, smooth=5, ridge=0.5):
    """THE PICTURES SET ONTO THEIR WALK'S AGREED WALL. x, z (session, m), h over the ground, kind, picture -> (shift x,
    shift z per picture number (arrays as long as the largest number + 1), what was measured {before, after, apart
    before/after, pictures, tiles}). Fitted on the patches of one parity, measured on the others; then fitted on all for
    the shifts returned."""
    pic = pic.astype(np.int64)
    P = int(pic.max()) + 1 if len(pic) else 1
    wl = (kind == WALL_K) & (h > 0.5) & (h < 2.5)
    if wl.sum() < 500:
        return np.zeros(P), np.zeros(P), None
    X, Z, PI = x[wl].astype(np.float64), z[wl].astype(np.float64), pic[wl]
    pts = _patches(X, Z, PI, tile)
    if len(pts) < 6:
        return np.zeros(P), np.zeros(P), None

    def middles(sx, sz, sel):
        """per (patch, picture): the median across the wall, the count; the agreed middle per patch"""
        rows = []
        for i, (m, nrm, c, pr) in enumerate(pts):
            if not sel(pr):
                continue
            d = (X[m] - sx[PI[m]] - c[0]) * nrm[0] + (Z[m] - sz[PI[m]] - c[1]) * nrm[1]
            o = np.argsort(PI[m], kind="stable"); pp, dd = PI[m][o], d[o]
            up, st, cnt = np.unique(pp, return_index=True, return_counts=True)
            med = np.array([np.median(dd[a:a + k]) for a, k in zip(st, cnt)])
            cons = np.median(med)
            for p_, md, k in zip(up, med, cnt):
                rows.append((i, p_, md - cons, k))
        return np.array(rows, np.float64).reshape(-1, 4)

    def fit(sel):
        sx = np.zeros(P); sz = np.zeros(P)
        for _ in range(iters):
            R = middles(sx, sz, sel)
            if not len(R):
                break
            ti, tp, r, k = R[:, 0].astype(np.int64), R[:, 1].astype(np.int64), R[:, 2], R[:, 3]
            nx = np.array([pts[i][1][0] for i in ti]); nz = np.array([pts[i][1][1] for i in ti])
            w = np.minimum(k, 50)
            Sxx = np.bincount(tp, w * nx * nx, P); Sxz = np.bincount(tp, w * nx * nz, P); Szz = np.bincount(tp, w * nz * nz, P)
            bx = np.bincount(tp, w * nx * r, P); bz = np.bincount(tp, w * nz * r, P); W = np.bincount(tp, w, P)
            lam = ridge * W / np.maximum(np.bincount(tp, None, P), 1)
            a_, b_, c_ = Sxx + lam, Sxz, Szz + lam
            det = a_ * c_ - b_ * b_
            ok = (det > 0) & (W > 0)
            dx = np.where(ok, (c_ * bx - b_ * bz) / np.where(ok, det, 1), 0.0)
            dz = np.where(ok, (a_ * bz - b_ * bx) / np.where(ok, det, 1), 0.0)
            if smooth:
                dx, dz = _fill_smooth(dx, dz, ok, smooth)
            sx += dx; sz += dz
        return sx, sz

    def stats(sx, sz, sel):
        th, ap = [], []
        for m, nrm, c, pr in pts:
            if not sel(pr):
                continue
            d = (X[m] - sx[PI[m]] - c[0]) * nrm[0] + (Z[m] - sz[PI[m]] - c[1]) * nrm[1]
            th.append(np.percentile(d, 90) - np.percentile(d, 10))
            o = np.argsort(PI[m], kind="stable"); pp, dd = PI[m][o], d[o]
            up, st, cnt = np.unique(pp, return_index=True, return_counts=True)
            med = np.array([np.median(dd[a:a + k]) for a, k, in zip(st, cnt) if k >= 3])
            if len(med) >= 3:
                ap.append(np.percentile(med, 90) - np.percentile(med, 10))
        return (float(np.median(th)) if th else float("nan")), (float(np.median(ap)) if ap else float("nan")), len(th)
    z0 = np.zeros(P)
    sx, sz = fit(lambda pr: pr == 0)
    b_th, b_ap, n_t = stats(z0, z0, lambda pr: pr == 1)
    a_th, a_ap, _ = stats(sx, sz, lambda pr: pr == 1)
    sx, sz = fit(lambda pr: True)
    seen = np.unique(PI)
    mv = np.hypot(sx - np.median(sx[seen]), sz - np.median(sz[seen]))
    said = {"tiles": int(n_t), "pictures": int(len(seen)), "before": b_th, "after": a_th, "apartBefore": b_ap, "apartAfter": a_ap,
            "moved50": float(np.median(mv[seen])), "moved90": float(np.percentile(mv[seen], 90))}
    return sx - np.median(sx[seen]), sz - np.median(sz[seen]), said


def sky_counts(rays, lo, shape, vox, reach=30.0, start=0.6):
    """rays: [(camera (3,), directions (k, 3))] in the walk's frame -> int32 grid of shape: how many sky rays crossed
    each block (from start to reach metres out, within the grid)."""
    g = np.zeros(int(np.prod(shape)), np.int32)
    if not rays:
        return g.reshape(shape)
    C = np.concatenate([np.repeat(c[None, :], len(dd), 0) for c, dd in rays]); D = np.concatenate([dd for _, dd in rays])
    step = vox / 2
    for a in range(0, len(C), 200_000):
        c_, d_ = C[a:a + 200_000], D[a:a + 200_000]
        last = np.full(len(c_), -1, np.int64)
        for s in np.arange(start, reach, step):
            x = np.floor((c_ + d_ * s - lo) / vox).astype(np.int64)
            ins = np.all((x >= 0) & (x < shape), 1)
            if not ins.any():
                if s > 5:
                    break
                continue
            k = np.full(len(c_), -1, np.int64)
            k[ins] = np.ravel_multi_index(x[ins].T, shape)
            new = ins & (k != last)                  # a block once a ray
            np.add.at(g, k[new], 1)
            last = np.where(ins, k, last)
    return g.reshape(shape)


def _confirmed(walks, block=0.3048, col=1.83, looked_min=20, good=None):
    """For each walk with cells: (confirmed, looked) per cell. CONFIRMED: another walk has a cell of the best depth
    (near and raw) in its 1 ft block or one beside it; LOOKED AT: another walk has looked_min cells or more in its 6 ft
    column. Heights over the map's ground already lifted into "z"."""
    W = [w for w in walks if len(w["e"])]
    if len(W) < 2:
        return W, []
    from scipy import ndimage
    E = np.concatenate([w["e"] for w in W]); N = np.concatenate([w["n"] for w in W])
    lo = np.array([np.percentile(E, 0.5), np.percentile(N, 0.5), -3.0]); hi = np.array([np.percentile(E, 99.5), np.percentile(N, 99.5), 15.0])
    shape = np.ceil((hi - lo) / block).astype(np.int64) + 1
    while np.prod(shape) > 60_000_000:
        block *= 1.5; shape = np.ceil((hi - lo) / block).astype(np.int64) + 1
    bits = np.zeros(shape, np.uint16)
    cshape = np.ceil((hi[:2] - lo[:2]) / col).astype(np.int64) + 1
    cols = np.zeros((len(W),) + tuple(cshape), np.int32)
    idx = []
    for q, w in enumerate(W):
        b = np.floor((np.c_[w["e"], w["n"], w["z"]] - lo) / block).astype(np.int64)
        ins = np.all((b >= 0) & (b < shape), 1)
        idx.append((b, ins))
        g = np.zeros(shape, bool)
        good_ = ins & (w["q"] >= 2) & (True if good is None else good(w))     # good: which best-depth cells bear witness
        g[tuple(b[good_].T)] = True
        g = ndimage.binary_dilation(g, np.ones((3, 3, 3), bool))
        bits |= (g.astype(np.uint16) << q)
        c = np.floor((np.c_[w["e"], w["n"]] - lo[:2]) / col).astype(np.int64)
        ci = np.all((c >= 0) & (c < cshape), 1)
        np.add.at(cols[q], tuple(c[ci].T), 1)
    out = []
    for q, w in enumerate(W):
        b, ins = idx[q]
        conf = np.zeros(len(b), bool)
        conf[ins] = (bits[tuple(b[ins].T)] & ~np.uint16(1 << q)) != 0
        c = np.clip(np.floor((np.c_[w["e"], w["n"]] - lo[:2]) / col).astype(np.int64), 0, cshape - 1)
        oth = np.delete(cols, q, 0)
        looked = (oth[:, c[:, 0], c[:, 1]] >= looked_min).any(0) & ins
        out.append((conf, looked))
    return W, out


def _group(w):
    return np.where(w["used"] == 1, 0, np.where(w["used"] >= 2, 1, np.where(w["kind"] == 6, 2, 3)))


def reliability(walks, block=0.3048, col=1.83, looked_min=20):
    """WHICH CELLS ANOTHER WALK'S BEST DEPTH CONFIRMS (a study; see _confirmed). Of the looked-at cells, the confirmed
    share by what one walk alone knows of a cell. -> printable lines"""
    W, CL = _confirmed(walks, block, col, looked_min)
    if not CL:
        return []
    rows = {}
    for q, w in enumerate(W):
        conf, looked = CL[q]
        grp = _group(w)
        feats = {
            "depth": np.where(w["q"] >= 2, 2, np.where(w["q"] == 1, 1, 0)),
            "range": np.digitize(w["rng"], [2, 4, 6, 8]),
            "filled": w["fill"].astype(np.int64),
            "raw conf": np.where(w["fill"] > 0, 3, np.digitize(w["conf"], [128, 204])),
            "own pictures": np.digitize(w["seen"], [2, 3, 5, 10]),
            "height": np.digitize(w["h"], [0.3, 1.0, 2.5, 4.0, 6.0]),
        }
        for gi in range(4):
            for fn, fv in feats.items():
                for v in np.unique(fv):
                    s = looked & (grp == gi) & (fv == v)
                    a = rows.setdefault((gi, fn, int(v)), [0, 0])
                    a[0] += int(s.sum()); a[1] += int((s & conf).sum())
    names = {"depth": ["neither near nor raw", "one", "near and raw"], "range": ["<6 ft", "6-13", "13-20", "20-26", "26+"],
             "filled": ["raw", "filled"], "raw conf": ["raw <50%", "raw 50-80%", "raw 80%+", "filled"],
             "own pictures": ["1", "2", "3-4", "5-9", "10+"], "height": ["<1 ft", "1-3", "3-8", "8-13", "13-20", "20+"]}
    out = []
    for gi, gn in enumerate(["ground", "built", "tree", "the rest"]):
        parts = []
        for fn in names:
            cells = [f"{names[fn][v]} {100 * c / n:.0f}% of {n:,}" for (g_, f_, v), (n, c) in sorted(rows.items()) if g_ == gi and f_ == fn and n >= 200]
            if cells:
                parts.append(f"{fn}: " + ", ".join(cells))
        tot = [rows[k] for k in rows if k[0] == gi and k[1] == "depth"]
        n_ = sum(a[0] for a in tot); c_ = sum(a[1] for a in tot)
        if n_:
            out.append(f"STUDY CONFIRMED BY ANOTHER WALK, {gn.upper()} ({100 * c_ / n_:.0f}% of {n_:,} looked at): " + "; ".join(parts) + ".")
    return out


def _trust_key(w, thru=False):
    """A cell's bin by what ONE walk knows of it: its group (ground, built, tree, the rest), its depth (neither near nor
    raw, one, both), how many of its walk's own pictures saw its foot (1, 2, 3-4, 5-9, 10+), its range (<6, 6-13, 13-20,
    20-26, 26+ ft) and its height (under 8 ft, 8-20, 20+)."""
    d = np.where(w["q"] >= 2, 2, np.where(w["q"] == 1, 1, 0))
    p = np.digitize(w["seen"], [2, 3, 5, 10]); r = np.digitize(w["rng"], [2, 4, 6, 8]); hb = np.digitize(w["h"], [2.5, 6.0])
    k = (((_group(w) * 3 + d) * 5 + p) * 5 + r) * 3 + hb
    if not thru:
        return k
    # and (thru, docs/SCAN-PLAN.md 145) how many of its walk's OTHER pictures' raw depth lines pass through its 6 in
    # block (none, 1-2, 3 or more): not a sign of empty air but of space the walk measured well, and the more the surer
    t = np.digitize(w["sig"][:, SIG_THRU], [1, 3]) if "sig" in w and len(w["sig"]) else np.zeros(len(k), np.int64)
    return k * 3 + t


TRUST_BINS = 4 * 3 * 5 * 5 * 3
SIG_THRU = 14          # SIG.index("thru")


def trust(walks, thr=0.5, min_n=300, thr_tree=None, built=False, table=None, thru=False):
    """WHICH CELLS TO KEEP BY WHAT ONE WALK KNOWS (a study): each bin of _trust_key's confirmed share among the cells
    another walk looked at; a bin under thr is left out (one with fewer than min_n looked-at cells, or any cell the map
    used or of the best depth, stays). Proved two ways round: fitted on half the walks, measured on the other half.
    thr_tree: the trees' own threshold (their crowns are seldom reachable by any walk's best depth, so seldom
    confirmed, right or wrong); built: the map's built cells of the weaker depth may go too (the ground never does).
    table: the rates fitted before on many walks (trust-table.json), used when the map has one walk only, as most
    will. Walks need "z" and "seen" (own pictures). -> (keep mask a walk, printable lines, the rate table)"""
    W, CL = _confirmed(walks)
    keeps = [np.ones(len(w["e"]), bool) for w in walks]
    K = [_trust_key(w, thru) for w in W]
    NB = TRUST_BINS * (3 if thru else 1)
    if table is not None and len(table) != NB:          # a table fitted without (or with) the lines through: not this one's
        table = None
    at = [i for i, w in enumerate(walks) if len(w["e"])]

    def drop(q, rate):
        w = W[q]
        rt = rate[K[q]]
        th = np.where((w["kind"] == 6) & (w["used"] == 0), thr if thr_tree is None else thr_tree, thr)
        ok = (w["used"] == 0) | (built & (w["used"] >= 2) & (w["used"] != 4))
        return (rt < th) & ok & (w["q"] < 2)

    if not CL:
        if table is None or not W:
            return keeps, [], None
        rate = np.asarray(table, np.float64)
        nd = 0
        for q in range(len(W)):
            dr = drop(q, rate); keeps[at[q]] = ~dr; nd += int(dr.sum())
        return keeps, [f"STUDY KEPT BY WHAT ONE WALK KNOWS, by the table fitted before: {nd:,} of {sum(len(w['e']) for w in W):,} cells left out."], rate

    def fit(ix):
        n = np.zeros(NB); c = np.zeros(NB)
        for q in ix:
            cf, lk = CL[q]
            np.add.at(n, K[q][lk], 1); np.add.at(c, K[q][lk & cf], 1)
        return np.where(n >= min_n, c / np.maximum(n, 1), np.nan)

    names = ["ground", "built", "tree", "the rest"]
    tot = {g: [0, 0, 0, 0, 0] for g in range(4)}      # looked, dropped, confirmed kept, kept, confirmed dropped
    halves = [list(range(0, len(W), 2)), list(range(1, len(W), 2))]
    for a, b in ((0, 1), (1, 0)):
        rate = fit(halves[a])
        for q in halves[b]:
            cf, lk = CL[q]; dr = drop(q, rate); g = _group(W[q])
            for gi in range(4):
                s = lk & (g == gi)
                t = tot[gi]
                t[0] += int(s.sum()); t[1] += int((s & dr).sum()); t[2] += int((s & ~dr & cf).sum()); t[3] += int((s & ~dr).sum()); t[4] += int((s & dr & cf).sum())
    lines = []
    parts = []
    for gi in range(4):
        lk, dr, ck, kp, cd = tot[gi]
        if lk:
            parts.append(f"{names[gi]}: of {lk:,} looked at, {100 * dr / lk:.0f}% left out, confirmed {100 * ck / max(kp, 1):.0f}% of the kept "
                         f"and {100 * cd / max(dr, 1):.0f}% of the left out, {100 * cd / max(ck + cd, 1):.0f}% of the confirmed lost")
    lines.append(f"STUDY KEPT BY WHAT ONE WALK KNOWS (bins under {100 * thr:.0f}% confirmed left out"
                 + (f", the trees' under {100 * thr_tree:.0f}%" if thr_tree is not None else "") + (", the map's built of the weaker depth too" if built else "") + "; fitted on half the walks, measured on the other): " + "; ".join(parts) + ".")
    rate = fit(range(len(W)))
    n_all = 0; d_all = np.zeros(4, np.int64); n_g = np.zeros(4, np.int64)
    for q, w in enumerate(W):
        dr = drop(q, rate); g = _group(w)
        keeps[at[q]] = ~dr
        n_all += len(dr)
        for gi in range(4):
            d_all[gi] += int((dr & (g == gi)).sum()); n_g[gi] += int((g == gi).sum())
    nb = [int(np.sum(rate[gi * (NB // 4):(gi + 1) * (NB // 4)] < thr)) for gi in range(4)]
    lines.append(f"STUDY KEPT BY WHAT ONE WALK KNOWS, fitted on every walk: {int(d_all.sum()):,} of {n_all:,} cells would go ("
                 + ", ".join(f"{names[gi]} {d_all[gi]:,} of {n_g[gi]:,}, {nb[gi]} bins" for gi in range(4)) + ").")
    return keeps, lines, rate



def shapes_by_walk(L, e, n, kind, q, h, min_n=10, win=5, low=3.5):
    """THE LIDAR'S BUILT SQUARES THE WALK'S OWN DEPTH CALLS PLANTS (2026-12-01; the owner, of built points in the 3D
    view: "suspiciously clustered on the lidar line... that lidar line is false... There's low plants there, but no
    building... three 8-10 foot shrubs"). The photos' building lines past their depth were put where they first go under
    a lidar building's top (march), whatever the walk itself saw there. A shape at a time cannot tell (run 46729123201:
    the house and all that touches it are ONE lidar shape of 4,414 sq ft, shrubs and all -- "it can get confused when
    trees touch the building"), so square by square: round each lidar built square (win squares across) the walk's own
    cells off the ground with the depth near or raw, plants (the labeller's tree and low plants) against built. A
    square with min_n plant cells or more round it and more of them than built is NOT BUILT to this walk: its top is
    taken out, so a line passes on to what stands behind.
    AND A LOW SQUARE WANTS THE WALK'S OWN WORD (run 46730887024: with the plant squares out the lines only passed on to
    the next lidar square behind, 43,107 placed of 43,169): a lidar built square under `low` m tall (a shrub's height,
    not a roof's) with fewer than min_n built cells of the walk round it takes no line either. A roof stands higher, or
    over walls the walk saw.
    L {i0, j0, cell, tops}; e, n the cells on the map; kind, q, h theirs. -> (L with those tops out, said)"""
    from scipy import ndimage
    tops = np.asarray(L["tops"])
    H, W = tops.shape
    said = {"squares": int((tops > 0).sum()), "plants": 0, "sqft": 0, "seen": 0, "low": 0}
    c = np.floor(np.asarray(e) / L["cell"]).astype(np.int64) - L["i0"]; r = np.floor(np.asarray(n) / L["cell"]).astype(np.int64) - L["j0"]
    ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (np.asarray(q) >= 1) & (np.asarray(h) > 0.3)
    if not ok.any():
        return L, said

    def grid(m):
        g = np.bincount(r[m] * W + c[m], minlength=H * W).reshape(H, W).astype(np.float64)
        return ndimage.uniform_filter(g, win, mode="constant") * win * win
    nb = grid(ok & np.isin(kind, (8, 9, 10))); npl = grid(ok & np.isin(kind, (2, 6)))
    rej = (tops > 0) & (npl >= min_n - 0.5) & (npl > nb)
    lowq = (tops > 0) & (tops < low) & (nb < min_n - 0.5) & ~rej
    said["low"] = int(round(lowq.sum() * (L["cell"] * 3.281) ** 2))
    said["seen"] = int(((tops > 0) & ((nb + npl) >= min_n - 0.5)).sum())
    said["plants"] = int(rej.sum()); said["sqft"] = int(round(rej.sum() * (L["cell"] * 3.281) ** 2))
    if not (rej | lowq).any():
        return L, said
    out = dict(L); t2 = tops.copy(); t2[rej | lowq] = 0; out["tops"] = t2
    return out, said


def shapes_table(L, e, n, kind, q, h, used, pe=None, pn=None, least=20, grow=2):
    """WHAT A WALK HAS ON EACH LIDAR SHAPE (a study's table, sizes and counts only): for each shape (its squares joined,
    `grow` squares round them) the walk's own cells off the ground by what the labeller calls them and by the depth's
    quality, and (pe, pn) the photos' building lines the march put on it. -> printable parts, the largest count first"""
    from scipy import ndimage
    tops = np.asarray(L["tops"])
    lab, k = ndimage.label(tops > 0, structure=np.ones((3, 3)))
    if not k:
        return []
    big = ndimage.grey_dilation(lab, size=(2 * grow + 1, 2 * grow + 1))
    H, W = tops.shape

    def at(e_, n_):
        c = np.floor(np.asarray(e_) / L["cell"]).astype(np.int64) - L["i0"]; r = np.floor(np.asarray(n_) / L["cell"]).astype(np.int64) - L["j0"]
        ok = (c >= 0) & (r >= 0) & (c < W) & (r < H)
        li = np.zeros(len(c), np.int64); li[ok] = big[r[ok], c[ok]]
        return li
    li = at(e, n)
    up = np.asarray(h) > 0.3
    grp = np.where(np.isin(kind, (8, 9, 10)), 0, np.where(np.isin(kind, (2, 6)), 1, np.where(np.isin(kind, (1, 3, 4, 5)), 2, 3)))
    cnt = np.zeros((k + 1, 4, 2), np.int64)
    np.add.at(cnt, (li[up], grp[up], (np.asarray(q)[up] >= 1).astype(np.int64)), 1)
    pl = np.bincount(at(pe, pn), minlength=k + 1) if pe is not None and len(pe) else np.zeros(k + 1, np.int64)
    area = np.bincount(lab.ravel(), minlength=k + 1) * (L["cell"] * 3.281) ** 2
    top = ndimage.maximum(tops, lab, index=np.arange(k + 1))
    out = []
    for i in np.argsort(-(cnt[:, :, :].sum((1, 2)) + pl)):
        if i == 0 or (cnt[i].sum() + pl[i]) < least:
            continue
        c = cnt[i]
        out.append(f"a shape of {area[i]:,.0f} sq ft, {top[i] * 3.281:.0f} ft tall: the walk's cells called built {c[0].sum():,} (near or raw {c[0, 1]:,}), plants {c[1].sum():,} ({c[1, 1]:,}), "
                   f"ground {c[2].sum():,} ({c[2, 1]:,}), other {c[3].sum():,} ({c[3, 1]:,}); building lines put on it {pl[i]:,}")
    return out


def march(C, D, code, ground, tomap, L, step=0.3, start=1.0, reach=45.0):
    """THE PHOTOS' LINES PAST THEIR DEPTH, ON THE LIDAR (2026-11-30; the owner: "use the improved sky labels to get a
    better view of roof peaks and trees", and of 2026-11-24: "comparing whether or not tree or sky is visible from a
    position and comparing that with what the lidar says there should be... And we use the lidar to estimate what the
    distance should be"). C cameras, D directions (n, 3) in the walk's frame; code 1 a building's cell, 2 a tree's, 0 the
    sky; ground (x0, z0, cell, G) the walk's ground height on its own squares; tomap(x, z) -> (e, n) the map's frame;
    L {i0, j0, cell, tops, vtops (metres over the ground, 0 none)}. A building's line stops where it first goes under a
    lidar building's top, a tree's under a crown's top (or a building's: then said so); a sky line where it first goes
    under either (the lidar says something stands where the photo saw sky).
    -> {"hit": ray indices, "pos": (k, 3) session x, height over the ground, z, "under": metres under the lidar top,
        "what": 1 building, 2 crown, for every stop}"""
    n = len(C)
    gx0, gz0, gc, G = ground
    tops, vtops = L["tops"], L["vtops"]
    H, W = tops.shape
    alive = np.ones(n, bool)
    hit_s = np.full(n, np.nan); hit_w = np.zeros(n, np.uint8); hit_u = np.zeros(n)
    over_sq = np.zeros(n, np.uint8)        # the line passed over a lidar square of that kind (any height): 1 building, 2 crown, 3 both
    for s in np.arange(start, reach, step):
        if not alive.any():
            break
        a = np.flatnonzero(alive)
        p = C[a] + D[a] * s
        gi = np.clip(np.floor((p[:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
        hh = p[:, 1] - G[gj, gi]
        e, nn = tomap(p[:, 0], p[:, 2])
        c = np.floor(e / L["cell"]).astype(np.int64) - L["i0"]; r = np.floor(nn / L["cell"]).astype(np.int64) - L["j0"]
        ins = (c >= 0) & (r >= 0) & (c < W) & (r < H)
        tb = np.zeros(len(a)); tt = np.zeros(len(a))
        tb[ins] = tops[r[ins], c[ins]]; tt[ins] = vtops[r[ins], c[ins]]
        over_sq[a] |= ((tb > 0).astype(np.uint8) | ((tt > 0).astype(np.uint8) << 1))
        under_b = (tb > 0) & (hh <= tb); under_t = (tt > 0) & (hh <= tt)
        cd = code[a]
        stop = np.where(cd == 1, under_b, np.where(cd == 2, under_t | under_b, under_b | under_t))
        if stop.any():
            k = a[stop]
            hit_s[k] = s
            hit_w[k] = np.where(under_b[stop], 1, 2)
            hit_u[k] = np.where(under_b[stop], tb[stop], tt[stop]) - hh[stop]
            alive[k] = False
        alive[a[hh > 40]] = False          # far over everything
    k = np.flatnonzero(np.isfinite(hit_s))
    p = C[k] + D[k] * hit_s[k][:, None]
    gi = np.clip(np.floor((p[:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
    return {"hit": k, "pos": np.c_[p[:, 0], p[:, 1] - G[gj, gi], p[:, 2]], "gy": G[gj, gi], "under": hit_u[k], "what": hit_w[k], "range": hit_s[k], "over": over_sq}


# ---------------------------------------------------------------- a roof's top from the walk's own sky (2026-12-02)

SKY_DZ = 0.25      # m: a block's height
SKY_NZ = 80        # blocks up: 20 m over the walk's ground


def sky_blocks(C, D, pic, ground, tomap, L, block=2, dz=SKY_DZ, nz=SKY_NZ, step=0.25, start=1.0, reach=45.0):
    """THE AIR THE SKY WAS SEEN THROUGH, IN BLOCKS OVER THE MAP (the owner, 2026-11-30: "use the improved sky labels to
    get a better view of roof peaks"). C cameras, D directions (n, 3) of the pixels the yard labeller calls sky, pic
    their pictures; ground and tomap as march's; L only for its squares (i0, j0, cell, the shape of tops): a block is
    `block` of them square and dz high over the walk's own ground. A sky line says the whole of its way is empty.
    -> (lines, pics) int32 (nz, Hb, Wb): the sky lines that crossed each block (once a line), and the pictures."""
    gx0, gz0, gc, G = ground
    H, W = L["tops"].shape
    Hb, Wb = -(-H // block), -(-W // block)
    lines = np.zeros(nz * Hb * Wb, np.int32); pics = np.zeros(nz * Hb * Wb, np.int32)
    if not len(C):
        return lines.reshape(nz, Hb, Wb), pics.reshape(nz, Hb, Wb)
    S = np.arange(start, reach, step)
    order = np.argsort(pic, kind="stable")
    for idx in np.split(order, np.flatnonzero(np.diff(np.asarray(pic)[order])) + 1):
        mine = []
        for a in range(0, len(idx), 2000):
            ix = idx[a:a + 2000]
            p = C[ix][:, None, :] + D[ix][:, None, :] * S[None, :, None]
            gi = np.clip(np.floor((p[..., 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[..., 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
            z = np.floor((p[..., 1] - G[gj, gi]) / dz).astype(np.int64)
            e, n = tomap(p[..., 0], p[..., 2])
            c = np.floor(e / L["cell"]).astype(np.int64) - L["i0"]; r = np.floor(n / L["cell"]).astype(np.int64) - L["j0"]
            ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (z >= 0) & (z < nz)
            if not ok.any():
                continue
            key = (z[ok] * Hb + r[ok] // block) * Wb + c[ok] // block
            ray = np.broadcast_to(np.arange(len(ix))[:, None], ok.shape)[ok]
            vox = np.unique(key * len(ix) + ray) // len(ix)             # a block once a line
            np.add.at(lines, vox, 1)
            mine.append(vox)
        if mine:
            pics[np.unique(np.concatenate(mine))] += 1                  # a block once a picture
    return lines.reshape(nz, Hb, Wb), pics.reshape(nz, Hb, Wb)


def sky_ceiling(lines, pics, dz=SKY_DZ, lines_min=3, pics_min=2, run=4):
    """THE LOWEST HEIGHT THE SKY WAS SEEN DOWN TO over each block column: the bottom of the lowest `run` blocks in a row
    (1 m) that each had lines_min sky lines from pics_min pictures through them. A line or two that the labeller
    called sky on a wall crosses a column in one block's height; a metre of them in a row from several pictures is
    open air. Whatever stands in the column is no higher than this: from the ground a roof's RIDGE makes the line
    against the sky when it is seen from far enough off, its eave when from near, so the height is the roof's own at
    those and over it in between. -> float (Hb, Wb) metres over the ground, nan where the sky was not seen so."""
    seen = (lines >= lines_min) & (pics >= pics_min)
    nz = seen.shape[0]
    ok = seen[:nz - run + 1].copy()
    for k in range(1, run):
        ok &= seen[k:nz - run + 1 + k]
    first = np.argmax(ok, axis=0).astype(np.float64)
    return np.where(ok.any(axis=0), first * dz, np.nan)


def roof_sky_said(walks_lp, L, block=2, dz=SKY_DZ):
    """THE ROOFS' TOPS FROM THE WALK'S OWN SKY, AGAINST THE LIDAR'S (a study's measure; the lidar is the witness, roofs
    being what it sees best). walks_lp: [(name, lines, pics)] of sky_blocks, one a walk. For every walk pooled and
    for each alone: of the lidar's building blocks (half or more of a block's squares under a lidar building; its top
    the mean of them), how many the sky was seen down to, and that height less the lidar's top; the same for the
    RIDGE blocks (the highest square within 6 in of the highest within 2 blocks every way, 8 ft up or more). -> printable lines"""
    from scipy import ndimage
    tops = np.asarray(L["tops"], np.float64)
    H, W = tops.shape; Hb, Wb = -(-H // block), -(-W // block)
    pad = np.zeros((Hb * block, Wb * block)); pad[:H, :W] = tops
    t4 = pad.reshape(Hb, block, Wb, block)
    top = t4.max(axis=(1, 3)); bld = (t4 > 0).mean(axis=(1, 3)) >= 0.5
    ridge = bld & (top >= 2.44) & (top >= ndimage.maximum_filter(top, size=5) - 0.15)
    # measured against the MEAN of a block's roof squares: over a pitched roof a line along the slope passes lower
    # over a block's low side than its high side stands, so the sky is rightly seen down to between the two
    top = np.where(bld, t4.sum(axis=(1, 3)) / np.maximum((t4 > 0).sum(axis=(1, 3)), 1), 0.0)
    # and the lidar's crowns beside, for what the same sky says of a tree's top (bare branches let the sky through)
    v4 = np.zeros((Hb * block, Wb * block)); v4[:H, :W] = np.asarray(L["vtops"], np.float64); v4 = v4.reshape(Hb, block, Wb, block)
    crown = ((v4 >= 2.0).mean(axis=(1, 3)) >= 0.5) & ~(t4 > 0).any(axis=(1, 3))
    vtop = np.where(crown, np.where(v4 >= 2.0, v4, 0).sum(axis=(1, 3)) / np.maximum((v4 >= 2.0).sum(axis=(1, 3)), 1), 0.0)
    ft = 3.281; bft = (block * float(L["cell"]) * ft) ** 2
    bands = ((-1e9, -0.91, "over 3 ft UNDER the lidar's top"), (-0.91, -0.3, "1-3 ft under"), (-0.3, 0.3, "within 1 ft"), (0.3, 0.91, "1-3 ft over"), (0.91, 1.83, "3-6 ft over"), (1.83, 3.05, "6-10 ft over"), (3.05, 1e9, "over 10 ft over"))

    def said(lines, pics, ce=None):
        ce = sky_ceiling(lines, pics, dz) if ce is None else ce
        out = []
        for nm, m, tp in (("the lidar's building blocks", bld, top), ("its RIDGE blocks", ridge, top), ("the lidar's CROWN blocks with no building", crown, vtop)):
            k = m & np.isfinite(ce)
            if not k.any():
                out.append(f"{nm} {int(m.sum() * bft):,} sq ft, the sky seen down to none"); continue
            g = ce[k] - tp[k]
            out.append(f"{nm} {int(m.sum() * bft):,} sq ft, the sky seen down to {100 * k.sum() / max(1, m.sum()):.0f}%: that height less the lidar's top in the middle {np.median(g) * ft:+.1f} ft "
                       f"(10th-90th {np.percentile(g, 10) * ft:+.1f} to {np.percentile(g, 90) * ft:+.1f}); " + ", ".join(f"{b_} {100 * ((g >= lo) & (g < hi)).mean():.0f}%" for lo, hi, b_ in bands))
        return "; ".join(out)
    L_ = sum(a_[1].astype(np.int64) for a_ in walks_lp); P_ = sum(a_[2].astype(np.int64) for a_ in walks_lp)
    lines_ = [f"STUDY THE ROOFS' TOPS FROM THE WALK'S OWN SKY (blocks of {block * float(L['cell']) * ft:.0f} ft, {dz * 39.37:.0f} in high; the sky seen down to: the bottom of the lowest metre of blocks each with 3 sky lines from 2 pictures), every walk: " + said(L_, P_) + "."]
    if len(walks_lp) > 1:
        # a lowest height is pulled down by every wrong line there is, and nine walks have nine walks' wrong lines:
        # the same with more asked of a block, and with two walks asked to agree (the second lowest of their own)
        lines_.append("STUDY THE ROOFS' TOPS FROM THE WALK'S OWN SKY, every walk, MORE ASKED OF A BLOCK (12 sky lines from 4 pictures): " + said(L_, P_, sky_ceiling(L_, P_, dz, 12, 4)) + ".")
        own = np.stack([sky_ceiling(a_[1], a_[2], dz) for a_ in walks_lp])
        n_ = np.isfinite(own).sum(0); srt = np.sort(np.where(np.isfinite(own), own, np.inf), axis=0)
        lines_.append("STUDY THE ROOFS' TOPS FROM THE WALK'S OWN SKY, TWO WALKS AGREEING (the second lowest of the walks' own heights, where two or more saw the sky): "
                      + said(L_, P_, np.where(n_ >= 2, srt[1], np.nan)) + ".")
    for nm, l_, p_ in walks_lp:
        if len(walks_lp) > 1:
            lines_.append(f"STUDY THE ROOFS' TOPS FROM THE WALK'S OWN SKY, walk {nm} alone: " + said(l_, p_) + ".")
    return lines_


ROOMS = ("lidar", "lidar-depth", "grown-depth", "shaped-depth", "anywhere-depth")


def carve_crowns(C, D, code, pic, ground, tomap, L, free=None, room_use="shaped-depth", block=2, dz=0.5, step=0.25, start=1.0, reach=45.0,
                 tmin=2, pics_min=3, frac=0.05, grow=3, up=3.0, top_any=15.0, base_frac=0.3, base_min=1.5, up_shaped=1.0, place_by="most"):
    """THE CROWNS CARVED BY THE WALK'S OWN SKY (2026-12-01; the owner: "Keep trying with the trees", and of 2026-11-24:
    "we can rely on color a lot for tweaking canopies beyond the distance of the actual depth finding by comparing
    whether or not tree or sky is visible from a position and comparing that with what the lidar says there should
    be... And we use the lidar to estimate what the distance should be"). Every one of the walk's tree lines (code 2)
    and sky lines (code 0) is followed through a ROOM a crown may be in, and each block of it counts the lines of each
    that crossed it (once a line; a line stops where it goes under a lidar building's top). A block is CROWN when tmin
    or more tree lines crossed it and the lines that say it is empty are at most frac of all (a sky line says the whole
    of its way is empty, a tree line only that something is somewhere along it).
    THE ROOMS (the owner, 2026-12-01: "We also need to be able to add trees... The lidar at my house is like 10 years
    old, so branches will have grown somewhat since then"):
      lidar           the lidar's crowns a block round, from 1 m up to 1.5 m over their top (docs/SCAN-PLAN.md 140)
      lidar-depth     the same, the walk's depth lines (free: camera, direction, length) also saying their way is empty
      grown-depth     the lidar's crowns grow blocks round and up metres over their top, with the depth lines
      shaped-depth    grown-depth's plan, but from base_frac of the NEAREST crown's own top (base_min at the least)
                      to up_shaped over it: the owner, 2026-12-01, of grown-depth: "columns of trees... near crowns,
                      but extend too high or too low" (its room took the highest crown 6 ft round, 3 m over, from 1 m up)
      anywhere-depth  any block from 1 m to top_any up (a tree the lidar never saw), with the depth lines
    A block also needs tree lines from pics_min different pictures (lines of one picture are near one another: two of
    them cross a block by the camera with nothing there).
    Each measured on the pictures it was not carved from (odd against even and back): the share of their sky lines
    that meet the crown and of their depth lines (both lower is better), and of their tree lines (higher is better).
    -> {"pos": (k, 3) x, height over the ground, z of each tree line where it first meets the room_use crown carved
        from every picture, "gy": the ground there, "hit": the line indices, "said": {...}}"""
    from scipy import ndimage
    gx0, gz0, gc, G = ground
    vt = np.asarray(L["vtops"], np.float64); tops = np.asarray(L["tops"], np.float64)
    H0, W0 = vt.shape
    Hb, Wb = -(-H0 // block), -(-W0 // block)
    pad = np.zeros((Hb * block, Wb * block)); pad[:H0, :W0] = vt
    vt2 = pad.reshape(Hb, block, Wb, block).max(axis=(1, 3))
    vtd = ndimage.maximum_filter(vt2, size=3); vtg = ndimage.maximum_filter(vt2, size=2 * grow + 1)
    if (vt2 > 0).any():      # each block's nearest crown, its own top, and how far it is (blocks)
        dblk, ind = ndimage.distance_transform_edt(~(vt2 > 0), return_indices=True)
        vtn = vt2[ind[0], ind[1]]
    else:
        dblk = np.full(vt2.shape, 1e9); vtn = np.zeros(vt2.shape)
    nz = int(np.ceil(max(top_any, vtg.max() + up) / dz)) + 1
    zc = (np.arange(nz) + 0.5) * dz
    Z = zc[None, None, :]
    rooms = {"lidar": (vtd[:, :, None] > 0) & (Z >= 1.0) & (Z <= vtd[:, :, None] + 1.5)}
    rooms["lidar-depth"] = rooms["lidar"]
    rooms["grown-depth"] = (vtg[:, :, None] > 0) & (Z >= 1.0) & (Z <= vtg[:, :, None] + up)
    rooms["shaped-depth"] = ((dblk <= grow)[:, :, None] & (vtn[:, :, None] > 0) & (Z >= np.maximum(base_min, base_frac * vtn)[:, :, None])
                             & (Z <= vtn[:, :, None] + up_shaped))
    rooms["anywhere-depth"] = rooms["grown-depth"] | ((Z >= 1.0) & (Z <= top_any) & np.ones((Hb, Wb, 1), bool))
    lidar = (vt2[:, :, None] > 0) & (Z <= vt2[:, :, None])
    shape = (Hb, Wb, nz); nb = int(np.prod(shape))
    big = rooms["anywhere-depth"].ravel() | lidar.ravel()
    code = np.asarray(code).astype(np.int64); pic = np.asarray(pic).astype(np.int64)
    ln = np.full(len(C), reach)
    if free is not None and len(free[0]):          # the depth lines: code 3, each as long as its depth less 0.6 m
        C = np.concatenate([C, free[0]]); D = np.concatenate([D, free[1]]); ln = np.r_[ln, np.minimum(free[2] - 0.6, reach)]
        code = np.r_[code, np.full(len(free[0]), 3)]; pic = np.r_[pic, free[3].astype(np.int64)]
    n = len(C)
    li, ls, lk = [], [], []
    alive = np.ones(n, bool); last = np.full(n, -1, np.int64)
    for s in np.arange(start, reach, step):
        alive &= ln > s
        a = np.flatnonzero(alive)
        if not len(a):
            break
        p = C[a] + D[a] * s
        gi = np.clip(np.floor((p[:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
        hh = p[:, 1] - G[gj, gi]
        e, nn = tomap(p[:, 0], p[:, 2])
        c = np.floor(e / L["cell"]).astype(np.int64) - L["i0"]; r = np.floor(nn / L["cell"]).astype(np.int64) - L["j0"]
        ins = (c >= 0) & (r >= 0) & (c < W0) & (r < H0)
        tb = np.zeros(len(a)); tb[ins] = tops[r[ins], c[ins]]
        bld = ins & (tb > 0) & (hh <= tb)
        alive[a[bld | (hh > nz * dz + 2)]] = False
        k_ = np.floor(hh / dz).astype(np.int64)
        ok = ins & ~bld & (k_ >= 0) & (k_ < nz)
        if ok.any():
            kk = np.ravel_multi_index((r[ok] // block, c[ok] // block, k_[ok]), shape)
            ai = a[ok]
            new = big[kk] & (kk != last[ai])
            li.append(ai[new].astype(np.int32)); ls.append(np.full(int(new.sum()), s, np.float32)); lk.append(kk[new].astype(np.int32))
            last[ai[new]] = kk[new]
    li = np.concatenate(li).astype(np.int64) if li else np.zeros(0, np.int64)
    ls = np.concatenate(ls) if ls else np.zeros(0, np.float32)
    lk = np.concatenate(lk).astype(np.int64) if lk else np.zeros(0, np.int64)
    cd = code[li]; par = pic[li] % 2

    def carve(sel, rm, depth, with_tp=False):
        tw = sel & (cd == 2)
        t = np.bincount(lk[tw], minlength=nb)
        pr = np.unique(lk[tw] * (1 << 20) + (pic[li[tw]] & ((1 << 20) - 1)))
        tp = np.bincount(pr >> 20, minlength=nb)       # the different pictures whose tree lines crossed each block
        e = np.bincount(lk[sel & ((cd == 0) | ((cd == 3) & depth))], minlength=nb)
        vol = rm.ravel() & (t >= tmin) & (tp >= pics_min) & (e <= frac * (t + e))
        return (vol, tp) if with_tp else vol

    def place(vol, tp=None, sel=None):
        """each tree line where it first meets vol; with tp (the pictures whose tree lines crossed each block), at the
        first block of vol along it that half as many pictures' tree lines cross as the most along it (2026-12-01: placed first-met, 55-89% of the
        points sat in the room's outer ring, the side of the crown facing the walk, where nothing carves: the hull of
        a few views is fat toward them; the branches are where lines from many sides meet) -> (lines, positions, ground)"""
        m = np.flatnonzero(vol[lk] & (cd == 2) & (True if sel is None else sel))
        if tp is None:
            first = np.full(n, np.inf)
            np.minimum.at(first, li[m], ls[m].astype(np.float64))
            hit = np.flatnonzero(np.isfinite(first)); at = first[hit]
        else:                # the first block along the line with at least half the line's most
            mx = np.zeros(n); np.maximum.at(mx, li[m], tp[lk[m]].astype(np.float64))
            m = m[tp[lk[m]] >= 0.5 * mx[li[m]]]
            first = np.full(n, np.inf)
            np.minimum.at(first, li[m], ls[m].astype(np.float64))
            hit = np.flatnonzero(np.isfinite(first)); at = first[hit]
        fm = m[ls[m].astype(np.float64) == first[li[m]]]                     # the entry each line was placed at
        bk = np.full(n, -1, np.int64); bk[li[fm]] = lk[fm]
        place.block = bk[hit]
        p = C[hit] + D[hit] * at[:, None]
        gi = np.clip(np.floor((p[:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
        return hit, p, G[gj, gi]

    def where(p, gy):        # the placed points against the lidar: past its top, low, out from its crowns
        e, nn = tomap(p[:, 0], p[:, 2])
        c = np.clip((np.floor(e / L["cell"]).astype(np.int64) - L["i0"]) // block, 0, Wb - 1); r = np.clip((np.floor(nn / L["cell"]).astype(np.int64) - L["j0"]) // block, 0, Hb - 1)
        hh = p[:, 1] - gy; top = vtn[r, c]; dd = dblk[r, c] * block * L["cell"]
        k = max(1, len(p))
        return {"n": len(p), "over the top 3 ft+": round(100 * float(np.sum(hh > top + 1.0)) / k), "under 6 ft up": round(100 * float(np.sum(hh < 1.83)) / k),
                "under a third of the top": round(100 * float(np.sum(hh < top / 3)) / k), "out from the crowns": round(100 * float(np.sum(dd > 0.3)) / k)}

    def meets(vol, sel):
        m = vol[lk] & sel
        hit = np.zeros(n, bool); hit[li[m]] = True
        out = {}
        for code_, nm in ((0, "sky"), (2, "tree"), (3, "depth")):
            lines = np.zeros(n, bool); lines[li[sel & (cd == code_)]] = True     # the lines of that kind through the room
            out[nm] = [int((hit & lines).sum()), int(lines.sum())]
        return out

    def add(a_, b_):
        for k_ in b_:
            a_[k_][0] += b_[k_][0]; a_[k_][1] += b_[k_][1]

    said = {"lidarBlocks": int(lidar.sum()), "rooms": {}, "lidarMeets": {"sky": [0, 0], "tree": [0, 0], "depth": [0, 0]},
            "treeLines": int((code == 2).sum()), "depthLines": int((code == 3).sum())}
    for nm in ROOMS:
        said["rooms"][nm] = {"sky": [0, 0], "tree": [0, 0], "depth": [0, 0], "blocks": 0, "room": int(rooms[nm].sum())}
    for tr, te in ((0, 1), (1, 0)):
        add(said["lidarMeets"], meets(lidar.ravel(), par == te))
        for nm in ROOMS:
            vol, tq_ = carve(par == tr, rooms[nm], nm.endswith("-depth"), with_tp=True)
            add(said["rooms"][nm], meets(vol, par == te))
            said["rooms"][nm]["blocks"] += int(vol.sum()) // 2
            if nm == room_use:   # the points it puts on the map against the pictures not used (as walk_trees: "contra", "unseen")
                place(vol, tq_ if place_by == "most" else None, par == tr); pb = place.block
                hs = par == te
                ht = np.bincount(lk[hs & (cd == 2)], minlength=nb)
                he = np.bincount(lk[hs & ((cd == 0) | (cd == 3) | (cd == 4))], minlength=nb)
                cu = said.setdefault("held", {"contra": [0, 0], "unseen": [0, 0]})
                cu["contra"][0] += int(((he[pb] >= 2) & (he[pb] > ht[pb])).sum()); cu["contra"][1] += len(pb)
                cu["unseen"][0] += int(((he[pb] + ht[pb]) == 0).sum()); cu["unseen"][1] += len(pb)
    said["placed"] = {}
    for nm in ROOMS:
        v_, tp_ = carve(np.ones(len(li), bool), rooms[nm], nm.endswith("-depth"), with_tp=True)
        h_, p_, g_ = place(v_, tp_ if place_by == "most" else None)
        said["placed"][nm] = where(p_, g_)
        if nm in ("lidar", "shaped-depth"):      # the other way, beside it, for the measure
            said["placed"][nm + (" first-met" if place_by == "most" else " most-crossed")] = where(*place(v_, None if place_by == "most" else tp_)[1:])
        if nm == room_use:
            vol, hit, p, gyh = v_, h_, p_, g_
    said["carved"] = int(vol.sum()); said["use"] = room_use
    said["stopped"] = len(hit)
    # the carved crown's blocks past the lidar's crowns (grown branches, trees it never saw), by how far out
    vb = vol.reshape(shape)
    dist = ndimage.distance_transform_edt(~(vt2 > 0)) * block * L["cell"]
    out_ = vb & ~lidar
    said["beyond"] = {"over the lidar's top": int((out_ & (vt2[:, :, None] > 0)).sum()),
                      "under 6 ft out": int((out_ & ((dist > 0) & (dist <= 1.83))[:, :, None]).sum()),
                      "6-15 ft out": int((out_ & ((dist > 1.83) & (dist <= 4.6))[:, :, None]).sum()),
                      "farther": int((out_ & (dist > 4.6)[:, :, None]).sum())}
    return {"pos": np.c_[p[:, 0], p[:, 1] - gyh, p[:, 2]], "gy": gyh, "hit": hit, "said": said}


WT_RULES = ("sky+depth", "sky+depth+ground", "+spread", "+spread, 5 pictures", "+spread, from 6 ft")


def walk_trees(C, D, code, pic, ground, tomap, L, free=None, near=None, use="+spread, from 6 ft", block=2, dz=0.5, step=0.25, start=1.0, reach=45.0,
               lo=1.0, hi=25.0, frac=0.05, spread=0.95, tree_from=0.0, sky_near=0, anchor=0):
    """THE TREES FROM THE WALK ALONE (2026-12-01). The owner, of 140-142: "I'm not liking the reliance on the lidar.
    Lidar is honestly just poor at seeing trees... skinny trees completely just don't show up... trees grow out over
    time, not just up... homeowners can prune trees dramatically... trees can be planted after the lidar is flown...
    We have a tremendous advantage over lidar by having on the ground views... I'd rather we figure out how to make
    better use of that". So no lidar crown here at all: any 2 ft block from lo to hi metres up may be tree. (L gives only
    the squares' frame, and its buildings' tops, where a line stops: the walk's house, 139.)
    WHAT EACH LINE SAYS: a tree line (code 2; a tree pixel the depth did not reach) that a tree is somewhere along it;
    a sky line (0) that its whole way is empty; a GROUND line (4; a pixel of grass, paving, bare ground...) that its way
    is empty down to where it meets the walk's own ground (what carves the air under and before the crowns, where no
    sky is seen); a depth line (free: camera, direction, length) that its way is empty to 0.6 m short of its depth.
    A block is TREE when tree lines of 3 different pictures (5 in the last rule) crossed it, the lines saying empty are
    at most frac of all, and (+spread) the tree lines through it came from different sides: the length of the mean of
    their directions in the plan at most spread (0.95: about 35 degrees apart; lines from one place cross by the camera
    with nothing there, lines from many places cross only where the thing is).
    Measured on the pictures it was not made from (odd against even, and back): the share of their sky, ground and depth
    lines meeting it (lower is better), of their tree lines (higher), and of their NEAR TREE CELLS (near: positions and
    pictures of tree cells within 13 ft of both depths, 138's best tree evidence) in a block of it or one beside.
    -> {"pos", "gy", "hit": the tree lines placed, "said"}: each tree line at the first block along it crossed by 85% as
    many pictures' tree lines as the most along it (made up, a tree seen from one side: at half, 52% of the points fell
    inside it, the rest on the side facing the walk; at 85%, 99%, and still most of its blocks hold a point)"""
    from scipy import ndimage
    gx0, gz0, gc, G = ground
    tops = np.asarray(L["tops"], np.float64)
    H0, W0 = tops.shape
    Hb, Wb = -(-H0 // block), -(-W0 // block)
    nz = int(np.ceil(hi / dz)) + 1
    shape = (Hb, Wb, nz); nb = int(np.prod(shape))
    k_lo = int(np.floor(lo / dz))
    code = np.asarray(code).astype(np.int64); pic = np.asarray(pic).astype(np.int64)
    ln = np.full(len(C), reach)
    if free is not None and len(free[0]):
        C = np.concatenate([C, free[0]]); D = np.concatenate([D, free[1]]); ln = np.r_[ln, np.minimum(free[2] - 0.6, reach)]
        code = np.r_[code, np.full(len(free[0]), 3)]; pic = np.r_[pic, free[3].astype(np.int64)]
    n = len(C)
    li, ls, lk = [], [], []
    alive = np.ones(n, bool); last = np.full(n, -1, np.int64)
    for s in np.arange(start, reach, step):
        alive &= ln > s
        a = np.flatnonzero(alive)
        if not len(a):
            break
        p = C[a] + D[a] * s
        gi = np.clip(np.floor((p[:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
        hh = p[:, 1] - G[gj, gi]
        e, nn = tomap(p[:, 0], p[:, 2])
        c = np.floor(e / L["cell"]).astype(np.int64) - L["i0"]; r = np.floor(nn / L["cell"]).astype(np.int64) - L["j0"]
        ins = (c >= 0) & (r >= 0) & (c < W0) & (r < H0)
        tb = np.zeros(len(a)); tb[ins] = tops[r[ins], c[ins]]
        bld = ins & (tb > 0) & (hh <= tb)
        gnd = (code[a] == 4) & (hh <= 0.15)
        alive[a[bld | gnd | (hh > hi + 2) | (hh < -1.0)]] = False
        k_ = np.floor(hh / dz).astype(np.int64)
        ok = ins & ~bld & ~gnd & (k_ >= k_lo) & (k_ < nz)
        if s < tree_from:
            # A TREE LINE SAYS NOTHING OF THE AIR NEAR ITS CAMERA (tree_from, m; 2026-12-01, SCAN-PLAN 149): a tree line
            # is a tree pixel whose depth was past the cast's reach or none, and near the camera the phone's own depth is
            # the witness of a tree. Lines from all round a lawn ringed by trees cross over its middle, where no sky,
            # ground or depth line passes 6-25 ft up to say it is empty.
            ok &= code[a] != 2
        if ok.any():
            kk = np.ravel_multi_index((r[ok] // block, c[ok] // block, k_[ok]), shape)
            ai = a[ok]
            new = kk != last[ai]
            li.append(ai[new].astype(np.int32)); ls.append(np.full(int(new.sum()), s, np.float32)); lk.append(kk[new].astype(np.int32))
            last[ai[new]] = kk[new]
    li = np.concatenate(li).astype(np.int64) if li else np.zeros(0, np.int64)
    ls = np.concatenate(ls) if ls else np.zeros(0, np.float32)
    lk = np.concatenate(lk).astype(np.int64) if lk else np.zeros(0, np.int64)
    cd = code[li]; par = pic[li] % 2
    dpl = D[:, [0, 2]] / np.maximum(np.linalg.norm(D[:, [0, 2]], axis=1, keepdims=True), 1e-9)
    nkey = None
    if near is not None and len(near[0]):        # the near tree cells' blocks
        e, nn = tomap(near[0][:, 0], near[0][:, 2])
        gi = np.clip(np.floor((near[0][:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((near[0][:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
        rr_ = (np.floor(nn / L["cell"]).astype(np.int64) - L["j0"]) // block; cc_ = (np.floor(e / L["cell"]).astype(np.int64) - L["i0"]) // block
        kz_ = np.floor((near[0][:, 1] - G[gj, gi]) / dz).astype(np.int64)
        okn = (rr_ >= 0) & (cc_ >= 0) & (rr_ < Hb) & (cc_ < Wb) & (kz_ >= k_lo) & (kz_ < nz)
        nkey = (rr_[okn], cc_[okn], kz_[okn], near[1][okn] % 2)

    def carve(sel, rule, seed_par=None):
        tw = sel & (cd == 2)
        t = np.bincount(lk[tw], minlength=nb)
        pr = np.unique(lk[tw] * (1 << 20) + (pic[li[tw]] & ((1 << 20) - 1)))
        tp = np.bincount(pr >> 20, minlength=nb)
        emp = (cd == 0) | (cd == 3) | ((cd == 4) & (rule != "sky+depth"))
        e = np.bincount(lk[sel & emp], minlength=nb)
        vol = (t >= 2) & (tp >= (5 if rule.endswith("5 pictures") else 3)) & (e <= frac * (t + e))
        if rule.endswith("from 6 ft"):          # under 6 ft only the phone's own depth says tree (a trunk, a shrub): no crossing lines
            vol &= (np.arange(nb) % nz) >= int(np.ceil(1.83 / dz))
        if rule.startswith("+spread"):
            sx = np.bincount(lk[tw], weights=dpl[li[tw], 0], minlength=nb); sz = np.bincount(lk[tw], weights=dpl[li[tw], 1], minlength=nb)
            vol &= np.hypot(sx, sz) <= spread * np.maximum(t, 1)
        if sky_near:
            # ONLY WHERE THE SKY BOUNDS IT (sky_near, blocks; 2026-12-01, SCAN-PLAN 149): tree-or-not lines give a tree's
            # outline only where the sky is seen past it. A block of air 6-25 ft over a lawn ringed by trees is seen
            # against trees from every side and no sky, ground or depth line passes it, so it passed every test above
            # (the placed points lay on NAIP's canopy no more often than the lot at large: 35%, at every distance from
            # their camera). So a block is tree only within sky_near blocks of air that 2 sky lines or more crossed.
            es = (np.bincount(lk[sel & (cd == 0)], minlength=nb) >= 2).reshape(shape)
            vol &= ndimage.binary_dilation(es, structure=np.ones((3, 3, 3), bool), iterations=int(sky_near)).ravel() if es.any() else False
        if anchor:
            # ONLY ROUND A TREE THE PHONE'S OWN DEPTH TOUCHED (anchor, steps; 2026-12-01, SCAN-PLAN 149). Tree-or-not lines
            # cannot say how far along them the tree is: over a lawn ringed by trees they cross in the air over its
            # middle, and nothing in the walk sees that air empty 6-25 ft up. What the walk does know is where its depth
            # found a tree from within 13 ft (the near tree cells). So the crossing lines only EXTEND those trees, up and
            # out past the depth's reach: the blocks over a near tree cell's square (and the squares beside) start it,
            # and it grows through the blocks the lines call tree, `anchor` steps of one block sideways (2 ft) and two up
            # or down. A tree no walk came within 13 ft of is not placed by lines at all.
            v3 = vol.reshape(shape)
            if nkey is None or not len(nkey[0]):
                return np.zeros(nb, bool), tp
            sk = np.ones(len(nkey[0]), bool) if seed_par is None else (nkey[3] == seed_par)
            col = np.zeros((Hb, Wb), bool); col[nkey[0][sk], nkey[1][sk]] = True
            col = ndimage.binary_dilation(col, structure=np.ones((3, 3), bool))
            seed = v3 & col[:, :, None]
            vol = (ndimage.binary_dilation(seed, structure=np.ones((3, 3, 5), bool), iterations=int(anchor), mask=v3) if seed.any() else seed).ravel()
        return vol, tp

    def meets(vol, sel, te):
        m = vol[lk] & sel
        hit = np.zeros(n, bool); hit[li[m]] = True
        out = {}
        for code_, nm in ((0, "sky"), (2, "tree"), (3, "depth"), (4, "ground")):
            lines = np.zeros(n, bool); lines[li[sel & (cd == code_)]] = True
            out[nm] = [int((hit & lines).sum()), int(lines.sum())]
        if nkey is not None:
            v3 = ndimage.binary_dilation(vol.reshape(shape), np.ones((3, 3, 3), bool))
            s_ = nkey[3] == te
            out["near"] = [int(v3[nkey[0][s_], nkey[1][s_], nkey[2][s_]].sum()), int(s_.sum())]
        else:
            out["near"] = [0, 0]
        return out

    def place(vol, tp, sel=None):
        m = np.flatnonzero(vol[lk] & (cd == 2) & (True if sel is None else sel))
        mx = np.zeros(n); np.maximum.at(mx, li[m], tp[lk[m]].astype(np.float64))
        m = m[tp[lk[m]] >= 0.85 * mx[li[m]]]
        first = np.full(n, np.inf)
        np.minimum.at(first, li[m], ls[m].astype(np.float64))
        hit = np.flatnonzero(np.isfinite(first)); at = first[hit]
        fm = m[ls[m].astype(np.float64) == first[li[m]]]                     # the entry each line was placed at
        bk = np.full(n, -1, np.int64); bk[li[fm]] = lk[fm]
        place.block = bk[hit]
        p = C[hit] + D[hit] * at[:, None]
        gi = np.clip(np.floor((p[:, 0] - gx0) / gc).astype(np.int64), 0, G.shape[1] - 1); gj = np.clip(np.floor((p[:, 2] - gz0) / gc).astype(np.int64), 0, G.shape[0] - 1)
        return hit, p, G[gj, gi]

    said = {"lines": {nm: int((code == c_).sum()) for c_, nm in ((2, "tree"), (0, "sky"), (4, "ground"), (3, "depth"))},
            "near": 0 if nkey is None else len(nkey[0]), "rules": {}, "placed": {}, "use": use}
    for rule in WT_RULES:
        tot = {k_: [0, 0] for k_ in ("sky", "tree", "depth", "ground", "near")}; nbk = 0
        tot["contra"] = [0, 0]; tot["unseen"] = [0, 0]
        for tr, te in ((0, 1), (1, 0)):
            vol, tp_ = carve(par == tr, rule, tr)
            m_ = meets(vol, par == te, te)
            for k_ in m_:
                tot[k_][0] += m_[k_][0]; tot[k_][1] += m_[k_][1]
            nbk += int(vol.sum())
            # THE POINTS IT PUTS ON THE MAP, against the pictures not used: a point whose block the held-out pictures saw
            # empty (2 or more empty lines, more than their tree lines) is contradicted; one no held-out line crossed, unseen
            place(vol, tp_, par == tr); pb = place.block
            hs = par == te
            ht = np.bincount(lk[hs & (cd == 2)], minlength=nb)
            he = np.bincount(lk[hs & ((cd == 0) | (cd == 3) | (cd == 4))], minlength=nb)
            tot["contra"][0] += int(((he[pb] >= 2) & (he[pb] > ht[pb])).sum()); tot["contra"][1] += len(pb)
            tot["unseen"][0] += int(((he[pb] + ht[pb]) == 0).sum()); tot["unseen"][1] += len(pb)
        tot["blocks"] = nbk // 2
        said["rules"][rule] = tot
    out = None
    for rule in WT_RULES:
        vol, tp = carve(np.ones(len(li), bool), rule)
        hit, p, gy = place(vol, tp)
        hh = p[:, 1] - gy; k = max(1, len(hh))
        said["placed"][rule] = {"n": len(hit), "low": round(100 * float(np.sum(hh < 1.83)) / k), "mid": round(100 * float(np.sum((hh >= 1.83) & (hh < 6.1))) / k),
                                "high": round(100 * float(np.sum(hh >= 6.1)) / k)}
        if rule == use:
            out = {"pos": np.c_[p[:, 0], hh, p[:, 2]], "gy": gy, "hit": hit}
    out["said"] = said
    return out



# ---------------------------------------------------------------- what else a depth cell knows of itself (2026-12-01)

SIG = ("edge", "rs", "lab", "borrow", "from", "ownv", "ownr", "inc", "bord", "skyd", "tex", "turn", "speed", "skyx", "thru")
SIG_N = len(SIG)
RIM = 5            # cells: how far round a cell another kind's depth is looked for (cell_signals' borrow)
SIG_BINS = {      # name: (edges on the stored byte, the bins' names, the byte meaning "not known" or None)
    "edge": ([10, 30, 80], ("a step under 5% to its neighbours", "5-15%", "15-40%", "40% or more"), 255),
    "rs": ([10, 30, 80], ("raw and smoothed within 5%", "5-15%", "15-40%", "40% or more"), 255),
    "lab": ([2, 3, 5, 10], ("1 cell from another label", "2", "3-4", "5-9", "10 or more"), None),
    "borrow": ([10, 30, 80], ("within 5% of another kind's depth 5 cells round", "5-15%", "15-40%", "40% or more"), 255),
    "ownv": ([62, 125, 187], ("under a quarter of its own kind round it has depth", "a quarter to a half", "a half to three quarters", "over three quarters"), None),
    "ownr": ([60, 85, 115], ("under 0.6 of its own kind's depth round it", "0.6-0.85", "0.85-1.15", "over 1.15"), 255),
    "inc": ([62, 125, 187], ("seen at under 15 degrees to its surface", "15-30", "30-49", "49 or more"), 255),
    "bord": ([2, 5], ("at the picture's edge (0-1 cells)", "2-4 cells in", "5 or more"), None),
    "skyd": ([1, 2, 4, 10], ("called sky itself", "1 cell from sky", "2-3", "4-9", "no sky within 10"), None),
    "tex": ([4, 10, 25], ("flat colour (spread under 4)", "4-10", "10-25", "25 or more"), 255),
    "turn": ([10, 30, 60], ("the camera turning under 10 degrees a second", "10-30", "30-60", "60 or more"), 255),
    "thru": ([1, 2, 3, 5], ("no other picture's raw depth passes through its 6 in block", "1 picture's", "2", "3-4", "5 or more"), None),
    "speed": ([30, 80, 150], ("the camera moving under 1 ft a second", "1-2.6", "2.6-5", "5 or more"), 255),
}
SIG_GROUPS = ("none", "ground", "built", "tree", "sky", "pool")     # a picture's label groups (cell_signals' G)


def cell_signals(D, valid, G, P=None, cam=None, raw=None, sm=None, lum=None, turn=None, speed=None):
    """WHAT ELSE A DEPTH CELL KNOWS OF ITSELF, beside its range and how often it was seen (the owner, 2026-12-01: "Are
    there other signals, besides just raw distance and number of times seen, that we can use to determine the
    trustworthiness of depth points?... a point is correctly labeled tree, but an object closer to the camera places
    the depth closer... tree was visible behind the covered deck. Because the roof and the deck was closer to the
    camera, the trees about 30 feet further away got closer depth points attached"). One picture's grid (ny, nx):
    D the depth used (m), valid where a cell is kept, G its label group (SIG_GROUPS), P the cells in space (ny, nx, 3)
    and cam the camera, raw / sm the raw and the smoothed depth (0 where none), lum the picture's brightness spread a
    cell, turn (degrees a second) and speed (m a second) of the camera. -> uint8 (ny, nx, SIG_N), the columns SIG:
      edge    the largest step to a kept neighbour (4 round), as a share of the depth, x200 (255: no kept neighbour)
      rs      raw against smoothed, |raw - sm| / sm x200 (255: one is missing)
      lab     cells to the nearest cell of another label group (1-10)
      borrow  the nearest depth among kept cells of ANOTHER solid group within RIM (5) cells, as a share, x200 (255: none):
              small means this cell's depth is its neighbour's of another kind -- THE NEARER THING'S DEPTH ON A FAR LABEL
      from    that neighbour's group
      ownv    of its own group's cells within 5 cells, the share with a kept depth, x250 (a far thing mostly has none)
      ownr    its depth over the mean depth of its own group's kept cells within 5 cells, x100 (255: none)
      inc     the sine of the angle between its line of sight and its surface (from its neighbours in space), x250
      bord    cells from the picture's edge (0-10)
      skyd    cells to the nearest sky cell (0: called sky itself; 10: none within)
      tex     the picture's brightness spread in the cell (255: no picture)
      turn, speed   the camera's, clipped (255: not known)
      skyx    left 0 here: the walk's sky lines through its block, set later
      thru    left 0 here: the OTHER pictures of its walk whose raw depth passes through its block (seen_through)"""
    from scipy import ndimage
    ny, nx = D.shape
    S = np.zeros((ny, nx, SIG_N), np.uint8)
    Dn = np.where(valid, D, np.nan)

    def sh(a, dj, di, fill):
        out = np.full(a.shape, fill, a.dtype)
        js, jd = (slice(max(0, -dj), ny - max(0, dj)), slice(max(0, dj), ny - max(0, -dj)))
        is_, id_ = (slice(max(0, -di), nx - max(0, di)), slice(max(0, di), nx - max(0, -di)))
        out[jd, id_] = a[js, is_]
        return out

    with np.errstate(invalid="ignore", divide="ignore"):
        e = np.full((ny, nx), -1.0)
        for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            r = np.abs(sh(Dn, dj, di, np.nan) - Dn) / Dn
            e = np.where(np.isfinite(r), np.maximum(e, r), e)
        S[..., 0] = np.where(e < 0, 255, np.clip(np.round(e * 200), 0, 250))
        if raw is not None and sm is not None:
            both = (raw > 0) & (sm > 0)
            S[..., 1] = np.where(both, np.clip(np.round(np.abs(raw - sm) / np.where(sm > 0, sm, 1) * 200), 0, 250), 255)
        else:
            S[..., 1] = 255
        lab = np.zeros((ny, nx), np.int32)
        for g in np.unique(G):
            lab = np.where(G == g, ndimage.distance_transform_cdt(G == g, metric="chessboard"), lab)
        S[..., 2] = np.clip(np.where(lab <= 0, 10, lab), 1, 10)             # a group filling the picture: 10
        best = np.full((ny, nx), np.inf); frm = np.zeros((ny, nx), np.uint8)
        solid = np.isin(G, (1, 2, 3, 5))
        for dj in range(-RIM, RIM + 1):
            for di in range(-RIM, RIM + 1):
                if not (dj or di):
                    continue
                Gs = sh(G, dj, di, -1); Ds = sh(Dn, dj, di, np.nan)
                ok = np.isfinite(Ds) & (Gs != G) & sh(solid, dj, di, False)
                r = np.where(ok, np.abs(Ds - Dn) / Dn, np.inf)
                tk = r < best
                best = np.where(tk, r, best); frm = np.where(tk, Gs, frm).astype(np.uint8)
        S[..., 3] = np.where(np.isfinite(best), np.clip(np.round(best * 200), 0, 250), 255)
        S[..., 4] = np.where(np.isfinite(best), frm, 0)
        ownv = np.zeros((ny, nx)); ownr = np.full((ny, nx), np.nan)
        for g in np.unique(G):
            own = G == g
            cnt = ndimage.uniform_filter(own.astype(np.float64), 11, mode="constant") * 121
            cv = ndimage.uniform_filter((own & valid).astype(np.float64), 11, mode="constant") * 121
            sd = ndimage.uniform_filter(np.where(own & valid, D, 0.0).astype(np.float64), 11, mode="constant") * 121
            ownv = np.where(own, cv / np.maximum(cnt, 1e-9), ownv)
            ownr = np.where(own & (cv > 0.5), D / np.where(cv > 0.5, sd / np.maximum(cv, 1e-9), 1.0), ownr)
        S[..., 5] = np.clip(np.round(ownv * 250), 0, 250)
        S[..., 6] = np.where(np.isfinite(ownr), np.clip(np.round(ownr * 100), 0, 250), 255)
        if P is not None and cam is not None:
            Pn = np.where(valid[..., None], P, np.nan)
            a = sh(Pn, 0, -1, np.nan) - sh(Pn, 0, 1, np.nan); b = sh(Pn, -1, 0, np.nan) - sh(Pn, 1, 0, np.nan)
            n_ = np.cross(a, b); v = Pn - np.asarray(cam, np.float64)[None, None, :]
            c = np.abs((n_ * v).sum(2)) / (np.linalg.norm(n_, axis=2) * np.linalg.norm(v, axis=2))
            S[..., 7] = np.where(np.isfinite(c), np.clip(np.round(c * 250), 0, 250), 255)
        else:
            S[..., 7] = 255
        jj, ii = np.mgrid[0:ny, 0:nx]
        S[..., 8] = np.clip(np.minimum(np.minimum(ii, nx - 1 - ii), np.minimum(jj, ny - 1 - jj)), 0, 10)
        sky = G == 4
        S[..., 9] = np.clip(ndimage.distance_transform_cdt(~sky, metric="chessboard"), 0, 10) if sky.any() else 10
        S[..., 10] = 255 if lum is None else np.clip(np.round(lum), 0, 250)
        S[..., 11] = 255 if turn is None else int(np.clip(round(turn), 0, 250))
        S[..., 12] = 255 if speed is None else int(np.clip(round(speed * 100), 0, 250))
    return S


def ground_through(walks, i0, j0, W, H, cell, lev0=0.3, step=0.15, nlev=11, reach=6.0, low=0.15, kinds=(1, 3, 4, 5)):
    """THE GROUND SEEN THROUGH WHERE BOARDS WOULD LIE (2026-12-01; the owner, of deck squares where there is "grass,
    brick patio, leaf-off shrubs, and dormant/died-back plants"): a deck's boards hide the ground under them from a
    camera above them. So a sight line that ends on the GROUND (a ground label AND within `low` m of the ground, the
    two agreeing; depth of quality 1 or better; within `reach` m) and came down through a height z over some square
    says no boards lie at z there. The ground under a raised deck seen from the yard is no such line: it goes in
    under the boards and crosses their height outside the deck. Needs only one walk.

    walks: CLOUD_MAP's entries with ce, cn (the camera, on the map) and ch (the camera over the cell's ground).
    -> (lines, pictures): uint16 (nlev, H, W), the lines crossing level lev0 + l * step over each square, and how
    many pictures they came from. The ground between the cell and the crossing is taken as level."""
    lines = np.zeros(nlev * H * W, np.int64); pics = np.zeros(nlev * H * W, np.int64)
    for q, w in enumerate(walks):
        if "ce" not in w or not len(w["e"]):
            continue
        m = np.isin(w["kind"], kinds) & (np.abs(w["h"]) <= low) & (w["q"] >= 1) & (w["rng"] <= reach) & (w["rng"] > 0.5) & (w["used"] != 4)
        if not m.any():
            continue
        e, n, h = w["e"][m], w["n"][m], w["h"][m]
        ce, cn, ch = w["ce"][m], w["cn"][m], w["ch"][m]
        src = q * 100000 + (w["pic"][m].astype(np.int64) % 100000)
        for l in range(nlev):
            z = lev0 + l * step
            ok = ch > z + 0.3                       # the camera a foot or more over the level
            if not ok.any():
                continue
            f = (z - h[ok]) / (ch[ok] - h[ok])
            ci = np.floor((e[ok] + f * (ce[ok] - e[ok])) / cell).astype(np.int64) - i0
            cj = np.floor((n[ok] + f * (cn[ok] - n[ok])) / cell).astype(np.int64) - j0
            inb = (ci >= 0) & (cj >= 0) & (ci < W) & (cj < H)
            k = (l * H + cj[inb]) * W + ci[inb]
            lines += np.bincount(k, minlength=len(lines))
            u = np.unique(k * 10_000_000 + src[ok][inb]) // 10_000_000
            pics += np.bincount(u, minlength=len(pics))
    return (np.minimum(lines, 65535).astype(np.uint16).reshape(nlev, H, W), np.minimum(pics, 65535).astype(np.uint16).reshape(nlev, H, W))


def ground_step(walks, i0, j0, W, H, cell, inside, r=10, low=0.15, kinds=(1, 3, 4, 5)):
    """HOW HIGH THE GROUND A WALK SAW ON A SQUARE STANDS OVER THE YARD BESIDE IT (2026-12-01; for ground_through's
    one way of being wrong: where a walk takes a deck's BOARDS for its ground, the boards are "ground cells at ground
    height" and the camera's lines to them cross the lidar's deck height over the deck itself). Each walk by itself,
    for its heights are its own: the mean height of its ground cells on a square, less the mean over the squares NOT
    `inside` (no structure, nor within 2 squares of one) within r squares. Boards stand a deck's height over the yard;
    a patio does not. -> (H, W) the middle of the walks' answers, nan where no walk saw both."""
    from scipy import ndimage
    out_ok = ~ndimage.binary_dilation(inside, structure=np.ones((3, 3), bool), iterations=2) if inside.any() else ~inside
    ds = []
    for w in walks:
        if not len(w["e"]):
            continue
        m = np.isin(w["kind"], kinds) & (np.abs(w["h"]) <= low) & (w["q"] >= 1) & (w["used"] != 4)
        ci = np.floor(w["e"][m] / cell).astype(np.int64) - i0; cj = np.floor(w["n"][m] / cell).astype(np.int64) - j0
        ok = (ci >= 0) & (cj >= 0) & (ci < W) & (cj < H)
        if ok.sum() < 50:
            continue
        k = cj[ok] * W + ci[ok]
        cnt = np.bincount(k, minlength=H * W).reshape(H, W).astype(np.float64)
        sm = np.bincount(k, weights=w["gy"][m][ok], minlength=H * W).reshape(H, W)
        has = cnt >= 3
        g = np.where(has, sm / np.maximum(cnt, 1), 0.0)
        o = (has & out_ok).astype(np.float64)
        on = ndimage.uniform_filter(o, 2 * r + 1, mode="constant"); og = ndimage.uniform_filter(g * o, 2 * r + 1, mode="constant")
        need = 8.0 / (2 * r + 1) ** 2                                   # eight yard squares or more to stand against
        ds.append(np.where(has & (on >= need), g - og / np.maximum(on, 1e-12), np.nan))
    if not ds:
        return np.full((H, W), np.nan)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return np.nanmedian(np.stack(ds), 0)


def kind_detail(e, n, h, yk, names, i0, j0, W, H, cell, g8, min_cells=3, low=0.15, knee=0.6):
    """THE YARD LABELLER'S OWN KINDS, SQUARE BY SQUARE (the owner's classes for the other maps, 2026-12-02: pavers apart
    from concrete and blacktop, gravel apart from mulch and bare ground, evergreen apart from tree and shrub, fences,
    rocks). The twelve map kinds lump these (ground_labels.py YARD_TO); the labeller's own number is kept per picture
    (.yk), so each depth cell can still say which. e, n, h: the cells on the map and over their own ground; yk: the
    labeller's kind number; names: its kinds in that order; g8: the 2D map's squares (1 grass, 2 paved, 3 porous,
    4 solid, 5 deck, 6 pool, 7 roof over open air). Three height bands: on the ground (within low), low (to knee, the
    owner's 2 ft), up (over knee). A square votes among a group of kinds when min_cells or more of its cells in the band
    are of the group. Returns {"lines": what was measured, in sq ft and counts only, "votes": {group: (winner index
    into its kinds or -1, share of the winner)}}."""
    nk = len(names); ft2 = (cell * 3.28084) ** 2
    e = np.asarray(e, np.float64); n = np.asarray(n, np.float64); h = np.asarray(h, np.float64); yk = np.asarray(yk).astype(np.int64)
    c = np.floor(e / cell).astype(np.int64) - i0; r = np.floor(n / cell).astype(np.int64) - j0
    band = np.where(np.abs(h) <= low, 0, np.where(h <= knee, 1, 2))
    ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (yk < nk) & (h >= -low)
    hist = np.bincount(((band[ok] * nk + yk[ok]) * H + r[ok]) * W + c[ok], minlength=3 * nk * H * W).reshape(3, nk, H, W)
    ix = {k: i for i, k in enumerate(names)}
    a = lambda m: f"{int(round(m.sum() * ft2)):,}"  # noqa: E731
    lines, votes = [], {}

    def vote(bands, kinds):
        ks = [k for k in kinds if k in ix]
        if not ks:
            return ks, np.full((H, W), -1), np.zeros((H, W)), np.zeros((H, W), np.int64)
        sub = np.stack([sum(hist[b][ix[k]] for b in bands) for k in ks])
        tot = sub.sum(0); win = sub.argmax(0); share = sub.max(0) / np.maximum(tot, 1)
        return ks, np.where(tot >= min_cells, win, -1), share, tot

    def split(title, where, bands, kinds, key):
        ks, win, share, tot = vote(bands, kinds)
        votes[key] = (win, share)
        if not ks:
            lines.append(f"{title}: the labeller has none of these kinds."); return
        got = where & (win >= 0)
        parts = ", ".join(f"{k} {a(got & (win == i))} (two thirds or more of the vote on {a(got & (win == i) & (share >= 0.667))})" for i, k in enumerate(ks))
        lines.append(f"{title}, {a(where)} sq ft: {parts}; no vote ({min_cells} cells) on {a(where & (win < 0))}.")

    allg = [k for k in ("grass", "mulch", "bare ground", "gravel", "concrete", "blacktop", "pavers", "paving", "rock") if k in ix]
    split("THE PAVED SQUARES BY THE LABELLER'S OWN GROUND KINDS", g8 == 2, (0,), allg, "paved")
    split("THE POROUS SQUARES", g8 == 3, (0,), allg, "porous")
    split("THE TURF SQUARES", g8 == 1, (0,), allg, "turf")
    # the pavers against the slab alone, and the gravel against the mulch alone: what a finer map kind would be cut from
    split("PAVERS AGAINST SLAB on the paved squares (only those three kinds voting)", g8 == 2, (0,), ("pavers", "concrete", "blacktop"), "paved3")
    split("GRAVEL AGAINST MULCH AND BARE GROUND on the porous squares (only those three)", g8 == 3, (0,), ("gravel", "mulch", "bare ground"), "porous3")
    # what stands up: tree, evergreen, shrub, low plant, fence, by the cells over the knee
    ks, win, share, tot = vote((2,), ("tree", "evergreen", "shrub", "plant", "fence", "house", "shed", "building", "wall", "window", "other solid", "hot tub", "deck", "movable"))
    votes["up"] = (win, share)
    if ks:
        seen = win >= 0
        lines.append(f"WHAT STANDS OVER {knee * 3.28084:.0f} FT, {a(seen)} sq ft of squares with a vote: "
                     + ", ".join(f"{k} {a(seen & (win == i))} (two thirds or more on {a(seen & (win == i) & (share >= 0.667))})" for i, k in enumerate(ks)) + ".")
        for k in ("fence", "evergreen", "shrub", "movable"):
            if k in ks:
                m = seen & (win == ks.index(k))
                lines.append(f"  the {k} squares, {a(m)} sq ft, on the map: " + ", ".join(
                    f"{nm} {a(m & (g8 == v))}" for v, nm in ((0, "nothing"), (1, "grass"), (2, "paved"), (3, "porous"), (4, "solid"), (5, "deck"), (6, "pool"), (7, "roof")) if (m & (g8 == v)).any()) + ".")
        if "fence" in ks:
            # a fence is a line: its squares in pieces, and how long against how wide
            lab, k_ = _label8(seen & (win == ks.index("fence")))
            if k_:
                sz = np.bincount(lab.ravel())[1:]
                big = [i + 1 for i in np.flatnonzero(sz >= 4)]
                lens = []
                for i in big:
                    rr, cc = np.nonzero(lab == i)
                    d = np.c_[rr - rr.mean(), cc - cc.mean()]
                    ev = np.sqrt(np.maximum(np.linalg.eigvalsh(d.T @ d / len(d)), 1e-9))
                    lens.append((ev[1] * 3.46 * cell * 3.28084, ev[0] * 3.46 * cell * 3.28084))
                thin = sum(1 for L_, w_ in lens if L_ >= 3 * w_)
                lines.append(f"  the fence squares in {k_} pieces, {len(big)} of 4 squares or more; of those {thin} three times as long as wide"
                             + (f", together {sum(L_ for L_, w_ in lens if L_ >= 3 * w_):,.0f} ft long" if thin else "") + ".")
    # low plants (under the knee) and rocks: which ground they stand on
    for k, bands, nm in (("plant", (1,), f"LOW PLANTS (the labeller's plant, {low * 39.37:.0f} in to {knee * 3.28084:.0f} ft up)"), ("rock", (0, 1), "ROCK (on the ground or low)"), ("shrub", (1,), "SHRUB under the knee")):
        if k in ix:
            cnt = sum(hist[b][ix[k]] for b in bands); allc = sum(hist[b].sum(0) for b in bands)
            m = (cnt >= min_cells) & (cnt * 2 >= allc)
            lines.append(f"{nm}: half or more of the band's cells on {a(m)} sq ft; on the map: " + (", ".join(
                f"{n2} {a(m & (g8 == v))}" for v, n2 in ((0, "nothing"), (1, "grass"), (2, "paved"), (3, "porous"), (4, "solid"), (5, "deck"), (6, "pool"), (7, "roof")) if (m & (g8 == v)).any()) or "none") + ".")
    tot_k = hist.sum(axis=(2, 3))
    lines.append("THE CELLS BY KIND (on the ground / low / up, thousands): " + ", ".join(
        f"{k} {tot_k[0, i] / 1e3:.0f}/{tot_k[1, i] / 1e3:.0f}/{tot_k[2, i] / 1e3:.0f}" for i, k in enumerate(names) if tot_k[:, i].sum()) + ".")
    return {"lines": lines, "votes": votes}


DETAIL = ["not known", "turf", "pavers", "concrete", "blacktop", "gravel", "mulch", "bare ground", "rock"]


def cover_detail(e, n, h, yk, names, i0, j0, W, H, cell, g8, min_cells=3, share=0.5, reach_ft=10.0, low=0.15):
    """THE GROUND'S FINER KINDS, A BYTE A SQUARE (the owner's classes for the other maps, 2026-12-02: "paving (brick,
    stones)" apart from "concrete, blacktop", "gravel" apart from "mulch and bare ground", "rocks, as in boulders"). It
    only REFINES what the map already calls a square, never contradicts it: a paved square (g8 2, or 10 guessed) is
    pavers, concrete or blacktop by the vote of the yard labeller's own kinds among its ground cells (within low m of
    the ground; min_cells of the three, the winner share of them or more); a porous square (3) gravel, mulch or bare
    ground the same way; a turf square (1, 9) is turf; a ground square where rock is half the ground cells is rock. A
    square with no vote takes the nearest voted square's kind in its own connected piece of paving (or of porous
    ground) within reach_ft: a patio is one material. -> (detail uint8 (H, W), indices into DETAIL, 0 not known;
    {name: (sq ft, of it filled from a neighbour)})."""
    from scipy import ndimage
    nk = len(names); ft = cell * 3.28084
    e = np.asarray(e, np.float64); n = np.asarray(n, np.float64); h = np.asarray(h, np.float64); yk = np.asarray(yk).astype(np.int64)
    c = np.floor(e / cell).astype(np.int64) - i0; r = np.floor(n / cell).astype(np.int64) - j0
    ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (yk < nk) & (np.abs(h) <= low)
    hist = np.bincount((yk[ok] * H + r[ok]) * W + c[ok], minlength=nk * H * W).reshape(nk, H, W)
    ix = {k: i for i, k in enumerate(names)}
    det = np.zeros((H, W), np.uint8); filled = np.zeros((H, W), bool)
    det[np.isin(g8, (1, 9))] = 1
    for group, kinds in ((np.isin(g8, (2, 10)), ("pavers", "concrete", "blacktop")), (g8 == 3, ("gravel", "mulch", "bare ground"))):
        ks = [k for k in kinds if k in ix]
        if not ks or not group.any():
            continue
        sub = np.stack([hist[ix[k]] for k in ks]); tot = sub.sum(0)
        win = sub.argmax(0); voted = group & (tot >= min_cells) & (sub.max(0) >= share * tot)
        code = np.array([DETAIL.index(k) for k in ks], np.uint8)
        det[voted] = code[win[voted]]
        if voted.any():
            lab, _ = ndimage.label(group, structure=np.ones((3, 3)))
            dist, (ri, ci) = ndimage.distance_transform_edt(~voted, return_indices=True)
            take = group & ~voted & (dist * ft <= reach_ft) & (lab[ri, ci] == lab)
            det[take] = det[ri[take], ci[take]]; filled |= take
    if "rock" in ix:
        allg = sum(hist[ix[k]] for k in ("grass", "mulch", "bare ground", "gravel", "concrete", "blacktop", "pavers", "paving", "rock") if k in ix)
        rk = np.isin(g8, (1, 2, 3, 9, 10)) & (hist[ix["rock"]] >= min_cells) & (2 * hist[ix["rock"]] >= allg)
        det[rk] = DETAIL.index("rock"); filled &= ~rk
    said = {DETAIL[v]: (float((det == v).sum() * ft * ft), float(((det == v) & filled).sum() * ft * ft)) for v in range(1, len(DETAIL))}
    said["not known"] = (float(((det == 0) & np.isin(g8, (2, 3, 10))).sum() * ft * ft), 0.0)
    return det, said


def low_plant_ground(e, n, h, yk, names, i0, j0, W, H, cell, g8, blocked=None, min_cells=3, low=0.15, knee=0.6, reach_ft=4.0):
    """LOW PLANTS AS THE GROUND THEY STAND ON (the owner's classes, 2026-12-02: "low plants, but low plants under 2 feet
    can be lumped in with whatever ground cover they're on"). A square the map calls nothing (g8 0, not blocked), where
    the yard labeller's plant or shrub cells stand 6 in to knee (2 ft) up, min_cells or more, and no more of its plant,
    shrub, tree or evergreen cells stand over the knee than in that band (a LOW plant, not a shrub's skirt). Its ground:
    the square's own ground cells' vote (grass -> guessed turf 9; pavers, concrete, blacktop -> guessed paving 10; mulch,
    bare ground, gravel -> porous 3), else the nearest square of ground the map calls within reach_ft (turf 9, paving
    10, porous 3). -> (g8 with them written, {"low": squares found, "own": by their own vote, "near": by the nearest,
    "left": no ground within reach, "to": {9: n, 10: n, 3: n}, "on": {map kind: low plant squares already on it}})."""
    from scipy import ndimage
    nk = len(names); ft = cell * 3.28084
    e = np.asarray(e, np.float64); n = np.asarray(n, np.float64); h = np.asarray(h, np.float64); yk = np.asarray(yk).astype(np.int64)
    c = np.floor(e / cell).astype(np.int64) - i0; r = np.floor(n / cell).astype(np.int64) - j0
    band = np.where(np.abs(h) <= low, 0, np.where(h <= knee, 1, 2))
    ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (yk < nk) & (h >= -low)
    hist = np.bincount(((band[ok] * nk + yk[ok]) * H + r[ok]) * W + c[ok], minlength=3 * nk * H * W).reshape(3, nk, H, W)
    ix = {k: i for i, k in enumerate(names)}
    S = lambda b, ks: sum((hist[b][ix[k]] for k in ks if k in ix), np.zeros((H, W), np.int64))  # noqa: E731
    lowp = S(1, ("plant", "shrub")); up = S(2, ("plant", "shrub", "tree", "evergreen", "tree or evergreen"))
    isl = (lowp >= min_cells) & (up <= lowp)
    out = g8.copy(); free = (g8 == 0) & (~blocked if blocked is not None else True)
    said = {"low": int(isl.sum()), "own": 0, "near": 0, "left": 0, "to": {9: 0, 10: 0, 3: 0},
            "on": {int(v): int((isl & (g8 == v)).sum()) for v in np.unique(g8[isl])} if isl.any() else {}}
    todo = isl & free
    if not todo.any():
        return out, said
    votes = np.stack([S(0, ("grass",)), S(0, ("pavers", "concrete", "blacktop", "paving")), S(0, ("mulch", "bare ground", "gravel"))])
    code = np.array([9, 10, 3], np.uint8)
    tot = votes.sum(0); own = todo & (tot >= min_cells) & (2 * votes.max(0) >= tot)
    out[own] = code[votes.argmax(0)[own]]; said["own"] = int(own.sum())
    ground = np.isin(g8, (1, 2, 3, 9, 10))
    rest = todo & ~own
    if rest.any() and ground.any():
        dist, (ri, ci) = ndimage.distance_transform_edt(~ground, return_indices=True)
        near = rest & (dist * ft <= reach_ft)
        src = g8[ri[near], ci[near]]
        out[near] = np.where(np.isin(src, (1, 9)), 9, np.where(np.isin(src, (2, 10)), 10, 3)).astype(np.uint8)
        said["near"] = int(near.sum()); rest = rest & ~near
    said["left"] = int(rest.sum())
    for v in (9, 10, 3):
        said["to"][v] = int(((out == v) & todo).sum())
    return out, said


STANDING = ["not known", "tree or shrub", "evergreen"]


def standing_kinds(e, n, h, yk, names, i0, j0, W, H, cell, min_cells=3, knee=0.6):
    """WHAT STANDS OVER 2 FT, A BYTE A SQUARE, BY THE YARD LABELLER'S OWN NAMES (the owner's classes, 2026-12-02:
    "shrubs or trees (the distinction between them is not hugely important)"; "evergreen. This does need a different
    class from trees and shrubs"). Among a square's cells over knee m that the labeller calls tree, evergreen, shrub or
    plant (min_cells or more): evergreen (2) where half or more say evergreen, else tree or shrub (1). It says what
    KIND the plants are where the labeller saw plants; where plants ARE is the plants file's and the 3D file's.
    -> (uint8 (H, W), indices into STANDING; {name: sq ft})."""
    nk = len(names); ft = cell * 3.28084
    e = np.asarray(e, np.float64); n = np.asarray(n, np.float64); h = np.asarray(h, np.float64); yk = np.asarray(yk).astype(np.int64)
    c = np.floor(e / cell).astype(np.int64) - i0; r = np.floor(n / cell).astype(np.int64) - j0
    ix = {k: i for i, k in enumerate(names)}
    ev = np.isin(yk, [ix[k] for k in ("evergreen",) if k in ix]); pl = np.isin(yk, [ix[k] for k in ("tree", "shrub", "plant", "tree or evergreen") if k in ix])
    ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (h > knee) & (ev | pl)
    ne = np.bincount((r[ok & ev]) * W + c[ok & ev], minlength=H * W).reshape(H, W)
    np_ = np.bincount((r[ok & pl]) * W + c[ok & pl], minlength=H * W).reshape(H, W)
    out = np.zeros((H, W), np.uint8)
    seen = (ne + np_) >= min_cells
    out[seen] = 1; out[seen & (ne >= np_)] = 2
    return out, {STANDING[v]: float((out == v).sum() * ft * ft) for v in (1, 2)}


def local_ground_fit(P, min_n=60, max_slope=0.7, iters=4, floor=0.03):
    """A SMALL TILTED PLANE THROUGH ONE PICTURE'S SURE GROUND CELLS NEAR THE FEET (2026-12-03; the owner's reading,
    by way of another assistant: "fit a local horizontal/tilted plane to a small cluster of high-confidence ground
    points near your feet/aim point, and compute the perpendicular distance from the camera position to that local
    plane"; and "do not use a global ARCore Plane to measure lawn bumps"). P: (n, 3) cells in the walk's own frame, y
    up. Least squares y = a x + b z + c about the cells' middle, the cells farther from it than 2.5 of their own
    spread (never under `floor` m) left out and fitted again, `iters` times: a grass blade, a leaf pile's edge, a
    stray depth do not tilt it. None when fewer than min_n cells are left, or under half of them, or the plane is
    steeper than max_slope (rise over run): that is not ground seen well.
    -> (a, b, c with x and z measured from mid, mid (x, z), the cells kept (bool), their spread about the plane m)"""
    P = np.asarray(P, np.float64)
    if len(P) < min_n:
        return None
    mid = np.array([P[:, 0].mean(), P[:, 2].mean()])
    A = np.c_[P[:, 0] - mid[0], P[:, 2] - mid[1], np.ones(len(P))]
    keep = np.ones(len(P), bool); co = None
    for _ in range(iters):
        if keep.sum() < min_n:
            return None
        co, *_r = np.linalg.lstsq(A[keep], P[keep, 1], rcond=None)
        res = P[:, 1] - A @ co
        sp = 1.4826 * float(np.median(np.abs(res[keep] - np.median(res[keep]))))
        keep = np.abs(res) <= max(floor, 2.5 * sp)
    if keep.sum() < max(min_n, 0.5 * len(P)) or float(np.hypot(co[0], co[1])) > max_slope:
        return None
    res = P[keep, 1] - A[keep] @ co
    return float(co[0]), float(co[1]), float(co[2]), mid, keep, float(np.sqrt(np.mean(res ** 2)))


def level_pictures(e, n, y, pic, cell, min_shared=20, prior=0.05):
    """THE PICTURES TIED TO EACH OTHER: A LEVELLING RUN THROUGH A WALK'S PICTURES (2026-12-03, docs/SCAN-PLAN.md 164-165).
    Each picture's fitted ground (local_ground_fit) is flat to half an inch in itself and sits inches off its
    neighbours' as a whole. Two pictures that look at the same squares measure how far each is off: the mean of the
    difference of their planes over the squares both cover. One height correction a picture is solved for, by least
    squares over every pair sharing min_shared squares or more (a pair counts in proportion to what it shares, up to
    100 squares), held loosely to nought (`prior`: the walk's own track is believed where the pictures say nothing).
    Only heights are moved, by one number a picture: no tilt, nothing from the lidar, no picture bent.
    e, n, y: the fitted cells on the map and their plane's height (the walk's frame); pic: each cell's picture.
    -> (y with each picture's correction taken off, {"pictures", "pairs", "before": the pairs' differences rms m,
        "after", "moved": the corrections' middle size m, "moved90"}) ; y unchanged and None when under 3 pictures tie."""
    e = np.asarray(e, np.float64); n = np.asarray(n, np.float64); y = np.asarray(y, np.float64); pic = np.asarray(pic)
    up, pi = np.unique(pic, return_inverse=True); pi = pi.ravel()
    c = np.floor(e / cell).astype(np.int64); r = np.floor(n / cell).astype(np.int64)
    sq = (r - r.min()) * (int(c.max() - c.min()) + 1) + (c - c.min())
    us, si = np.unique(sq, return_inverse=True); si = si.ravel()
    P, S = len(up), len(us)
    if P < 3:
        return y, None
    # each picture's height on each square it covers (the mean of its cells there)
    key = pi.astype(np.int64) * S + si
    uk, ki, cnt = np.unique(key, return_inverse=True, return_counts=True)
    hsum = np.bincount(ki.ravel(), weights=y, minlength=len(uk))
    from scipy import sparse
    rows, cols = uk // S, uk % S
    M = sparse.csr_matrix((hsum / cnt, (rows, cols)), shape=(P, S))
    B = sparse.csr_matrix((np.ones(len(uk)), (rows, cols)), shape=(P, S))
    N = (B @ B.T).toarray()
    D = (M @ B.T - B @ M.T).toarray()                    # the sum over shared squares of (picture i - picture j)
    iu, ju = np.nonzero(np.triu(N >= min_shared, 1))
    if len(iu) < 2:
        return y, None
    d = D[iu, ju] / N[iu, ju]; w = np.sqrt(np.minimum(1.0, N[iu, ju] / 100.0))
    A = np.zeros((len(iu) + P, P)); b = np.zeros(len(iu) + P)
    A[np.arange(len(iu)), iu] = w; A[np.arange(len(iu)), ju] = -w; b[:len(iu)] = w * d
    A[len(iu) + np.arange(P), np.arange(P)] = np.sqrt(prior)
    delta, *_r = np.linalg.lstsq(A, b, rcond=None)
    tied = np.zeros(P, bool); tied[iu] = True; tied[ju] = True
    delta = np.where(tied, delta, 0.0)
    after = d - (delta[iu] - delta[ju])
    # the pairs by how far apart in the walk the two pictures were taken (their numbers run with time, about 0.7 s a
    # picture): neighbours within about 5 s, against revisits half a minute or more later. Neighbours apart by inches
    # is each picture's own error; only revisits apart is the walk's height wandering as it goes.
    gap = np.abs(up[iu].astype(np.int64) - up[ju].astype(np.int64))
    rms = lambda m: (float(np.sqrt(np.mean(d[m] ** 2))), int(m.sum())) if m.any() else (float("nan"), 0)  # noqa: E731
    return y - delta[pi], {"pictures": int(tied.sum()), "pairs": int(len(iu)), "before": float(np.sqrt(np.mean(d ** 2))), "after": float(np.sqrt(np.mean(after ** 2))),
                           "moved": float(np.median(np.abs(delta[tied]))), "moved90": float(np.percentile(np.abs(delta[tied]), 90)),
                           "near": rms(gap <= 7), "mid": rms((gap > 7) & (gap <= 40)), "far": rms(gap > 40)}


def halves_by_count(e, n, y, pic, cell, counts=(1, 2, 4, 8), w=None):
    """HOW GOOD IS A SQUARE SEEN BY MANY PICTURES? (docs/SCAN-PLAN.md 169). One walk's fitted ground: its pictures in two
    halves (every other picture as taken), each square's height in each half the middle of that half's pictures there.
    For the squares each half saw with k pictures or more: how far apart the two halves put it. A picture's tilt is
    its own, so many pictures of one square should average it out: if they do, the halves close up as k grows.
    w (2026-12-04, 172): a weight for each cell (a picture's look at a square weighs the mean of its cells' there); the
    square's height in a half is then the WEIGHTED middle of its pictures, so a look from near counts for more.
    -> [(k, squares, the halves apart in the middle m, 80% within m)]"""
    e = np.asarray(e, np.float64); n = np.asarray(n, np.float64); y = np.asarray(y, np.float64); pic = np.asarray(pic)
    up, pi = np.unique(pic, return_inverse=True); pi = pi.ravel()
    c = np.floor(e / cell).astype(np.int64); r = np.floor(n / cell).astype(np.int64)
    sq = (r - r.min()) * (int(c.max() - c.min()) + 1) + (c - c.min())
    us, si = np.unique(sq, return_inverse=True); si = si.ravel(); S = len(us)
    key = pi.astype(np.int64) * S + si
    uk, ki, cnt = np.unique(key, return_inverse=True, return_counts=True)
    h = np.bincount(ki.ravel(), weights=y, minlength=len(uk)) / cnt          # one height a picture a square
    hw = np.ones(len(uk)) if w is None else np.bincount(ki.ravel(), weights=np.asarray(w, np.float64), minlength=len(uk)) / cnt
    kp, ks = uk // S, uk % S

    def middle(a_, w_):
        if w is None:
            return np.median(a_)
        o_ = np.argsort(a_); cw_ = np.cumsum(w_[o_])
        return a_[o_][min(len(a_) - 1, int(np.searchsorted(cw_, 0.5 * cw_[-1])))]

    out = []
    med = {}
    for half in (0, 1):
        m = (kp % 2) == half
        o = np.argsort(ks[m], kind="stable"); s_, h_, w_ = ks[m][o], h[m][o], hw[m][o]
        u, st, ct = np.unique(s_, return_index=True, return_counts=True)
        md = np.array([middle(a_, b_) for a_, b_ in zip(np.split(h_, st[1:]), np.split(w_, st[1:]))]) if len(u) else np.zeros(0)
        full = np.full(S, np.nan); num = np.zeros(S, np.int64); full[u] = md; num[u] = ct
        med[half] = (full, num)
    for k in counts:
        both = (med[0][1] >= k) & (med[1][1] >= k)
        if both.sum() < 30:
            continue
        d = np.abs(med[0][0][both] - med[1][0][both])
        out.append((k, int(both.sum()), float(np.median(d)), float(np.percentile(d, 80))))
    return out


def feet_said(records):
    """THE GROUND UNDER THE FEET, AS ARCORE HELD IT (bridge 11, scan/lib/feet.js; docs/SCAN-PLAN.md 162): a walk's
    feet-NNNN.json records, [t ms, camera x, y, z, [[u, v, x, y, z, plane id, how far, the depth's y on the same line
    or None, how far that was or None], ...]]. What they say, in counts and inches only: how many moments and lines;
    HOW HIGH THE PHONE WAS CARRIED over the plane under it (measured, never assumed: the owner, 2026-12-02, "4-6 feet
    probably 90% of the time"); and THE DEPTH AGAINST THE PLANE ON THE SAME LINE, the owner's check ("to be sure the
    depth points hit the real ground"): the depth's height less the plane's, in the middle and its spread, near and
    far. -> a printable line, or None when there are no records."""
    cam, rows = [], []
    for r in records or []:
        try:
            cy = float(r[2])
            for h in r[4]:
                rows.append((cy, float(h[3]), float(h[6]), float(h[7]) if h[7] is not None else np.nan, int(h[5]), float(r[0])))
            cam.append(cy)
        except Exception:
            continue
    if not rows:
        return None
    a = np.array(rows, np.float64); ft, inch = 3.28084, 39.37
    up = a[:, 0] - a[:, 1]                                  # the camera over the plane the line met
    d = a[:, 3] - a[:, 1]; has = np.isfinite(d)
    out = (f"{len(cam):,} moments, {len(a):,} lines that met a plane facing up under the camera ({len(set(a[:, 4].astype(int)))} planes); "
           f"the phone over that plane: in the middle {np.median(up) * ft:.1f} ft, 5th-95th {np.percentile(up, 5) * ft:.1f} to {np.percentile(up, 95) * ft:.1f} ft, between 4 and 6 ft on {100 * ((up >= 1.219) & (up <= 1.829)).mean():.0f}% of the lines")
    if has.sum() >= 20:
        parts = []
        for lo, hi, nm in ((0, 2.0, "within 6.5 ft"), (2.0, 4.0, "6.5-13 ft"), (4.0, 99, "farther")):
            m = has & (a[:, 2] >= lo) & (a[:, 2] < hi)
            if m.sum() >= 10:
                parts.append(f"{nm} ({int(m.sum()):,} lines) {np.median(d[m]) * inch:+.1f} in in the middle, 10th-90th {np.percentile(d[m], 10) * inch:+.1f} to {np.percentile(d[m], 90) * inch:+.1f}")
        out += f"; THE DEPTH'S GROUND LESS THE PLANE'S ON THE SAME LINE ({int(has.sum()):,} lines with both): " + ("; ".join(parts) if parts else "too few in any band")
    else:
        out += "; too few lines with the depth beside the plane to compare"
    # minute by minute, by the lines that met the plane within 6.5 ft (the nearest look at the ground): the phone over
    # the plane, and over the depth's ground on the same line. For a walk whose carrying height the owner measured.
    nearl = a[:, 2] < 2.0
    if nearl.sum() >= 30:
        mn = np.floor((a[:, 5] - a[:, 5].min()) / 60000.0).astype(int)
        seq = []
        for k in range(int(mn.max()) + 1):
            m = nearl & (mn == k)
            if m.sum() >= 5:
                dm = m & has
                seq.append(f"{k + 1}: {np.median(up[m]) * ft:.1f}" + (f"/{np.median((a[:, 0] - a[:, 3])[dm]) * ft:.1f}" if dm.sum() >= 5 else ""))
        out += "; MINUTE BY MINUTE, the phone over the plane / over the depth's ground on the same line, ft: " + ", ".join(seq)
    return "THE GROUND UNDER THE FEET, AS ARCORE HELD IT: " + out + "."


def thin_pieces(m, cell, min_len_ft=6.0, max_thick_sq=3, close=True):
    """THE LINE-LIKE PIECES OF A SET OF SQUARES (a fence is a line, whatever it is called): its pieces, joined by a face
    or a corner after one-square gaps are closed, that are nowhere thicker than max_thick_sq squares and whose box is
    min_len_ft or more from corner to corner (so a fence that turns a corner is still one line; a blob is not).
    -> (bool mask of the squares of m in such pieces, pieces in all, pieces kept, their length in ft: each one's
    squares over its own mean thickness)."""
    from scipy import ndimage
    m = np.asarray(m, bool)
    if not m.any():
        return np.zeros_like(m), 0, 0, 0.0
    j = (ndimage.binary_closing(m, structure=np.ones((3, 3))) | m) if close else m
    lab, k = ndimage.label(j, structure=np.ones((3, 3)))
    dt = ndimage.distance_transform_cdt(np.pad(j, 1), metric="chessboard")[1:-1, 1:-1]
    thick = ndimage.maximum(dt, lab, index=np.arange(1, k + 1)) * 2 - 1
    keep = np.zeros(k + 1, bool); length = 0.0; ft = cell * 3.28084
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if thick[i] > max_thick_sq:
            continue
        h_, w_ = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if np.hypot(h_, w_) * ft < min_len_ft:
            continue
        keep[i + 1] = True
        piece = lab[sl] == i + 1
        length += piece.sum() / max(1.0, float((dt[sl][piece] * 2 - 1).mean())) * ft
    return keep[lab] & m, int(k), int(keep.sum()), float(length)


def fence_trial(n_low, top, tall, off, named, cell, min_cells=3, min_top=0.8, near_ft=2.0):
    """THE FENCES BY SHAPE, THEN BY NAME (a trial, docs/SCAN-PLAN.md 158). n_low: built cells 1-8 ft up a square; top:
    their 90th percentile height (m); tall: squares with built cells higher than a fence, or beside one (a building's
    wall); off: squares away from every built square of the map; named: squares a labeller calls fence. A fence by
    shape is a line (thin_pieces) of squares with min_cells such cells standing min_top or more and nothing taller
    beside. -> (uint8: 1 a line by shape named a fence along a third or more of it, 2 a line by shape not named, 3 a
    line by name alone and not within near_ft of one by shape; bool: the lines by shape)."""
    from scipy import ndimage
    it = max(1, int(round(near_ft / (cell * 3.28084)))); one = np.ones((3, 3))
    cand = (n_low >= min_cells) & (np.nan_to_num(top) >= min_top) & ~tall & off
    shape = thin_pieces(cand, cell)[0]
    g = np.zeros(cand.shape, np.uint8)
    if shape.any():
        lab, k = ndimage.label(ndimage.binary_closing(shape, structure=one) | shape, structure=one)
        near = ndimage.binary_dilation(named, structure=one, iterations=it) if named.any() else named
        share = np.r_[0.0, ndimage.mean(near.astype(np.float64), np.where(shape, lab, 0), index=np.arange(1, k + 1))]
        g[shape] = np.where(np.nan_to_num(share)[lab[shape]] >= 1 / 3, 1, 2)
    lines = thin_pieces(named & off, cell)[0]
    if lines.any():
        g[lines & (g == 0) & ~(ndimage.binary_dilation(shape, structure=one, iterations=it) if shape.any() else shape)] = 3
    return g, shape


def fence_said(witnesses, built, cell, near_ft=2.0):
    """THE FENCE'S WITNESSES AGAINST EACH OTHER (a study's measure; docs/SCAN-PLAN.md 158). witnesses: [(name, bool
    squares)], each a different thing that might mark a fence; built: the map's solid, deck and roof squares (a wall of
    a house is not a fence). For each: its squares off the built ones, its line-like pieces (thin_pieces) and their
    length; then, for each pair, how much of one's lines lies within near_ft of the other's squares. Counts and feet
    only. -> printable lines"""
    from scipy import ndimage
    ft2 = (cell * 3.28084) ** 2; it = max(1, int(round(near_ft / (cell * 3.28084))))
    off = ~ndimage.binary_dilation(built, structure=np.ones((3, 3)), iterations=it) if built.any() else np.ones_like(built)
    got, parts = [], []
    for nm, m in witnesses:
        m = np.asarray(m, bool) & off
        thin, k, kk, ln = thin_pieces(m, cell)
        got.append((nm, m, thin))
        parts.append(f"{nm}: {int(m.sum() * ft2):,} sq ft off the built squares, in {k} pieces, {kk} of them lines (thin, 6 ft or more), about {ln:,.0f} ft of line")
    pair = []
    for a, (na, ma, ta) in enumerate(got):
        for b, (nb, mb, tb) in enumerate(got):
            if a == b or not ta.any():
                continue
            nb_ = ndimage.binary_dilation(mb, structure=np.ones((3, 3)), iterations=it) if mb.any() else mb
            pair.append(f"of the lines of {na}, within {near_ft:.0f} ft of {nb} {100 * (ta & nb_).sum() / ta.sum():.0f}%")
    return ["STUDY THE FENCE'S WITNESSES: " + "; ".join(parts) + ".", "STUDY THE FENCE'S WITNESSES, EACH BY THE OTHERS: " + ("; ".join(pair) or "no lines") + "."]


def _label8(m):
    from scipy import ndimage
    return ndimage.label(m, structure=np.ones((3, 3)))


def seen_through(P, C, pic, src, vox=0.15, margin=0.6, start=0.5, reach=18.0, max_lines=600_000):
    """HOW MANY OTHER PICTURES OF THE WALK MEASURED A DEPTH STRAIGHT THROUGH A CELL (2026-12-01; the owner's deck: "the
    trees about 30 feet further away got closer depth points attached" -- a point hung in the air before the far thing,
    and a picture that looks past it to the ground or the wall behind says the air is empty). P cells (n, 3) and C
    their cameras, one frame; pic their pictures; src which cells' lines are good enough to say so (the raw depth,
    not the filled). Each such line runs from start m off its camera to margin short of its depth (the depth is off
    3-6% of the distance), through vox blocks. -> uint8 (n,): the pictures, other than the cell's own, with a line
    through its block (a picture's own lines pass its nearer things' edges, and say nothing)."""
    out = np.zeros(len(P), np.uint8)
    li = np.flatnonzero(src)
    if len(li) < 100:
        return out
    if len(li) > max_lines:
        li = np.sort(np.random.default_rng(len(P)).choice(li, max_lines, replace=False))
    lo = np.percentile(P, 0.5, axis=0) - 1.0; hi = np.percentile(P, 99.5, axis=0) + 1.0
    shape = np.ceil((hi - lo) / vox).astype(np.int64) + 1
    while int(np.prod(shape)) > 400_000_000:
        vox *= 1.25; shape = np.ceil((hi - lo) / vox).astype(np.int64) + 1
    c0 = C[li].astype(np.float64); d = P[li].astype(np.float64) - c0; ln = np.linalg.norm(d, axis=1)
    d /= np.maximum(ln, 1e-9)[:, None]
    stop = np.minimum(ln - margin, reach); pc = pic[li].astype(np.int64)
    NP = int(pic.max()) + 1
    keys = []
    for s_ in np.arange(start, reach, vox * 0.75):
        a = np.flatnonzero(stop > s_)
        if not len(a):
            break
        b = np.floor((c0[a] + d[a] * s_ - lo) / vox).astype(np.int64)
        ok = np.all((b >= 0) & (b < shape), 1)
        if ok.any():
            keys.append(np.unique(np.ravel_multi_index(b[ok].T, shape) * NP + pc[a[ok]]))
    if not keys:
        return out
    keys = np.unique(np.concatenate(keys))
    uv, cnt = np.unique(keys // NP, return_counts=True)
    b = np.floor((P.astype(np.float64) - lo) / vox).astype(np.int64)
    ins = np.all((b >= 0) & (b < shape), 1)
    v = np.ravel_multi_index(b[ins].T, shape)
    j = np.clip(np.searchsorted(uv, v), 0, len(uv) - 1)
    n = np.where(uv[j] == v, cnt[j], 0)
    ko = v * NP + pic[ins].astype(np.int64)
    jo = np.clip(np.searchsorted(keys, ko), 0, len(keys) - 1)
    n = n - (keys[jo] == ko)
    out[ins] = np.clip(n, 0, 255)
    return out


def signals(walks, sky_min=3, min_n=2000):
    """WHICH OF A CELL'S OWN SIGNALS SAY IT IS WRONG (a study). Two witnesses, neither the lidar: CONFIRMED, another walk
    put a cell of the best depth in its 1 ft block or one beside it, among the cells another walk looked at
    (_confirmed); and SKY THROUGH, sky_min or more of its own walk's sky lines crossed its block (column skyx), among
    every cell. For each signal's bins and each group (ground, built, tree, the rest): the cells, the confirmed share,
    WHAT THE TRUST TABLE EXPECTS of the same cells from their group, depth, pictures, range and height alone (139: so a
    gap between the two is what the signal adds), and the sky-through share. Then the borrowed depth by pairs: a cell
    of one group whose depth is within 15% of another kind's within 3 cells. -> printable lines"""
    W, CL = _confirmed(walks)
    if not CL or not all("sig" in w for w in W):
        return []
    K = np.concatenate([_trust_key(w) for w in W]); G = np.concatenate([_group(w) for w in W])
    cf = np.concatenate([c for c, _ in CL]); lk = np.concatenate([l for _, l in CL])
    S = np.concatenate([w["sig"] for w in W]); conf = np.concatenate([w["conf"] for w in W]); rng = np.concatenate([w["rng"] for w in W])
    q = np.concatenate([w["q"] for w in W])
    n_ = np.bincount(K[lk], minlength=TRUST_BINS).astype(np.float64); c_ = np.bincount(K[lk], weights=cf[lk], minlength=TRUST_BINS)
    gr = np.array([cf[lk & (G == g)].mean() if (lk & (G == g)).any() else 0.0 for g in range(4)])
    exp = np.where(n_[K] >= 100, c_[K] / np.maximum(n_[K], 1), gr[G])
    skyx = S[:, SIG.index("skyx")] >= sky_min
    names = ("ground", "built", "tree", "the rest")
    pc = lambda a: f"{100 * float(a):.0f}%"  # noqa: E731

    def row(sel):
        a = sel & lk
        if int(a.sum()) < min_n:
            return f"{int(sel.sum()):,} cells (too few looked at)"
        return f"{int(sel.sum()):,} cells, confirmed {pc(cf[a].mean())} (the table expects {pc(exp[a].mean())}), sky through {pc(skyx[sel].mean())}"

    out = ["STUDY THE CELLS' OWN SIGNALS (confirmed: another walk's best depth in its block, of the cells another walk looked at; the table: "
           "what group, depth, pictures, range and height alone expect of the same cells; sky through: 3 or more of its own walk's sky lines cross its block): "
           + "; ".join(f"{names[g]} {row(G == g)}" for g in range(4)) + "."]
    cols = dict(SIG_BINS)
    cols["conf"] = ([127, 191, 229], ("raw confidence under 0.5", "0.5-0.75", "0.75-0.9", "0.9 or more"), None)
    cols["range"] = ([2, 4, 6, 8, 10, 12, 15], ("under 6 ft", "6-13 ft", "13-20", "20-26", "26-33", "33-39", "39-49", "49 ft or more"), None)
    for nm, (edges, bn, unk) in cols.items():
        v = conf if nm == "conf" else rng if nm == "range" else S[:, SIG.index(nm)]
        b = np.digitize(v, edges)
        known = np.ones(len(v), bool) if unk is None else (v != unk)
        for g in range(4):
            parts = [f"{bn[i]}: {row((G == g) & known & (b == i))}" for i in range(len(bn)) if ((G == g) & known & (b == i)).sum() >= min_n]
            if unk is not None and ((G == g) & ~known).sum() >= min_n:
                parts.append(f"not known: {row((G == g) & ~known)}")
            if parts:
                out.append(f"STUDY SIGNAL {nm}, {names[g]}: " + "; ".join(parts) + ".")
    # THE BORROWED DEPTH, by pairs: the cell's own label group in its picture is not kept, so by the map's group
    bw = S[:, SIG.index("borrow")]; fr = S[:, SIG.index("from")]; lb = S[:, SIG.index("lab")]; ov = S[:, SIG.index("ownv")]
    near = (bw <= 30) & (lb <= RIM)
    parts = []
    for g in range(4):
        for f_ in (1, 2, 3):
            sel = (G == g) & near & (fr == f_)
            if sel.sum() >= min_n:
                parts.append(f"{names[g]} with the depth of {SIG_GROUPS[f_]} beside it: {row(sel)}; and under half of its own kind round it has depth: {row(sel & (ov < 125))}")
        parts.append(f"{names[g]} with no other kind's depth beside it: {row((G == g) & ~near)}")
    out.append("STUDY THE NEARER THING'S DEPTH ON ANOTHER LABEL (a cell within 5 cells of another label group whose kept depth is within 15% of its own): " + "; ".join(parts) + ".")
    # WHAT IS THERE BY ANOTHER WALK'S BEST DEPTH, AND OF WHICH KIND: "confirmed" above asks only whether anything is
    # there, and a tree label carrying a roof's depth sits ON the roof, so it is confirmed (42% against 21% expected,
    # run 46594692225). Here the witness says its kind: another walk's best-depth ground, built or tree in the block.
    kt = []
    for g in range(3):
        _, cl = _confirmed(walks, good=lambda w, g=g: _group(w) == g)
        kt.append(np.concatenate([c for c, _ in cl]))
    kt = np.stack(kt, 1)

    def there(sel, least=None):
        a = sel & lk
        if int(a.sum()) < (min_n if least is None else least):
            return f"{int(sel.sum()):,} cells (too few looked at)"
        return (f"{int(sel.sum()):,} cells; another walk's best depth there is ground {pc(kt[a, 0].mean())}, built {pc(kt[a, 1].mean())}, tree {pc(kt[a, 2].mean())}, "
                f"nothing {pc((~kt[a].any(1)).mean())}; sky through {pc(skyx[sel].mean())}")
    rb = np.digitize(rng, [4, 8, 12]); rn = ("under 13 ft", "13-26 ft", "26-39 ft", "39 ft or more")
    for g in range(4):
        parts = [f"all: {there(G == g)}"] + [f"the weaker depth {rn[i]}: {there((G == g) & (q < 2) & (rb == i))}" for i in range(4) if ((G == g) & (q < 2) & (rb == i)).sum() >= min_n]
        out.append(f"STUDY WHAT IS THERE BY ANOTHER WALK'S BEST DEPTH, cells called {names[g]}: " + "; ".join(parts) + ".")
    tr = G == 2
    parts = [f"a tree cell with the depth of built beside it: {there(tr & near & (fr == 2))}",
             f"and under half of its own kind round it has depth: {there(tr & near & (fr == 2) & (ov < 125))}",
             f"and its depth under 0.85 of its own kind's round it: {there(tr & near & (fr == 2) & (S[:, SIG.index('ownr')] < 85))}",
             f"a tree cell with the depth of ground beside it: {there(tr & near & (fr == 1))}",
             f"a tree cell with no other kind's depth beside it: {there(tr & ~near)}",
             f"a cell of the rest with the depth of built beside it: {there((G == 3) & near & (fr == 2))}",
             f"a cell of the rest with the depth of tree beside it: {there((G == 3) & near & (fr == 3))}",
             f"a built cell with the depth of tree beside it: {there((G == 1) & near & (fr == 3))}",
             f"a cell the labeller calls sky: {there(S[:, SIG.index('skyd')] == 0)}"]
    out.append("STUDY THE NEARER THING'S DEPTH, BY WHAT IS THERE: " + "; ".join(parts) + ".")
    # THE SAME, RANGE FOR RANGE AND DEPTH FOR DEPTH (the rim cells sit nearer the walk than most tree cells, so "more
    # confirmed" alone says little): a tree cell in the rim of its label (1, 2, 3 cells from another) carrying built's
    # depth, against the tree cells of the same range and depth quality with no other kind's depth beside them
    rb3 = np.digitize(rng, [4, 8]); rn3 = ("under 13 ft", "13-26 ft", "26 ft or more")
    for qsel, qn in ((q >= 2, "the best depth"), (q < 2, "the weaker depth")):
        parts = []
        for i in range(3):
            base = tr & qsel & (rb3 == i)
            if base.sum() < min_n:
                continue
            parts.append(f"{rn3[i]}: with built's depth beside it {there(base & near & (fr == 2))}; with ground's {there(base & near & (fr == 1))}; with neither {there(base & ~near)}")
        if parts:
            out.append(f"STUDY THE TREE CELLS IN THEIR LABEL'S RIM, {qn}: " + "; ".join(parts) + ".")
    # HOW WIDE THE RIM IS: the same tree cells by how many cells they sit from the other label
    parts = []
    for i in range(3):
        base = tr & (rb3 == i) & near & (fr == 2)
        sub = [f"{c_} cell{'s' if c_ > 1 else ''} in {there(base & (lb == c_), 300)}" for c_ in range(1, RIM + 1) if (base & (lb == c_)).sum() >= min_n // 4]
        if sub:
            parts.append(f"{rn3[i]}: " + ", ".join(sub))
    if parts:
        out.append("STUDY THE TREE CELLS WITH BUILT'S DEPTH BESIDE THEM, BY HOW DEEP IN THEIR LABEL: " + "; ".join(parts) + ".")
    bl = G == 1
    for qsel, qn in ((q >= 2, "the best depth"), (q < 2, "the weaker depth")):
        parts = []
        for i in range(3):
            base = bl & qsel & (rb3 == i)
            if base.sum() < min_n:
                continue
            parts.append(f"{rn3[i]}: with tree's depth beside it {there(base & near & (fr == 3))}; with ground's {there(base & near & (fr == 1))}; with neither {there(base & ~near)}")
        if parts:
            out.append(f"STUDY THE BUILT CELLS IN THEIR LABEL'S RIM, {qn}: " + "; ".join(parts) + ".")
    # SEEN THROUGH BY THE WALK'S OTHER PICTURES, by what is there and by the depth's quality
    th = S[:, SIG.index("thru")]; tb = np.digitize(th, [1, 2, 3, 5]); tn = ("none", "1 picture", "2", "3-4", "5 or more")
    for g in range(4):
        for qsel, qn in ((q >= 2, "the best depth"), (q < 2, "the weaker depth")):
            parts = [f"{tn[i]}: {row((G == g) & qsel & (tb == i))}; {there((G == g) & qsel & (tb == i))}" for i in range(5) if ((G == g) & qsel & (tb == i)).sum() >= min_n]
            if parts:
                out.append(f"STUDY SEEN THROUGH BY THE WALK'S OTHER PICTURES, {names[g]}, {qn}: " + "; ".join(parts) + ".")
    # SEEN THROUGH AGAINST SEEN: the count alone goes the wrong way (run 46695641150: the more pictures' lines pass a
    # cell's block the MORE it is confirmed, tree 73% against 32% expected at 5 or more: a line grazes the things it
    # passes, so the count says the walk looked there a lot). What may say empty is lines passing where few pictures
    # put a point: by how many of the walk's pictures have a point in its 1 ft block (seen) and how many pass through
    sn = np.concatenate([np.asarray(w["seen"]) for w in W]); sb = np.digitize(sn, [2, 4]); snm = ("seen by 1 picture", "by 2-3", "by 4 or more")
    tb3 = np.digitize(th, [1, 3]); tn3 = ("none through", "1-2 through", "3 or more through")
    for g in range(4):
        parts = [f"{snm[a_]}, {tn3[b_]}: {row((G == g) & (q < 2) & (sb == a_) & (tb3 == b_))}" for a_ in range(3) for b_ in range(3)
                 if ((G == g) & (q < 2) & (sb == a_) & (tb3 == b_)).sum() >= min_n]
        if parts:
            out.append(f"STUDY SEEN THROUGH AGAINST SEEN, {names[g]}, the weaker depth: " + "; ".join(parts) + ".")
    # weaker depth only (what a rule could leave out), by depth quality
    for g in range(4):
        parts = [f"{nm_}: {row((G == g) & (q == i))}" for i, nm_ in enumerate(("neither near nor raw", "one", "both"))]
        out.append(f"STUDY SIGNAL depth quality, {names[g]}: " + "; ".join(parts) + ".")
    return out



# ---------------------------------------------------------------- the canopy from above: NAIP, a study's witness (2026-12-01)

def naip_canopy(walks, NG, LG, up=1.83, block_m=10.0, tol=(0.0, 1.0, 2.0, 3.0)):
    """THE MAP'S CANOPY AGAINST NAIP FROM ABOVE (a study's witness only; the owner: "we can tentatively include an NAIP
    check, atleast for the pre-production phase... NAIP can still be up to 3 years old, so I don't want to be
    permanently reliant on it"). walks: the together file's walks (e, n, h, kind, used); NG: NAIP's bands on the map's
    squares {i0, j0, cell, r, g, b, n (h, w) rows south to north} (naip-squares.mjs); LG: the lidar's squares, the
    same frame (vtops: its crowns' tops).
    WHAT NAIP CALLS CANOPY: a picture from above has no heights, and a lawn is as green as a crown. So NAIP is read
    the way the lidar's crowns teach ON THIS LOT: a small logistic fit of five things a square shows (its greenness
    (n - r) / (n + r), its green and near infrared brightness, the near infrared's spread over 5 ft and over 11 ft: a
    crown is rough and shadowed, a lawn smooth and bright) to the lidar's crown / no crown, fitted on one half of
    the lot in 33 ft blocks (a chequerboard) and measured on the other. The lidar here only teaches what a tree looks
    like from above; where NAIP then differs from it is NAIP's own word (newer, and never the walks').
    THE MEASURES: the map's canopy squares (a tree point `up` m or more over the ground) by what NAIP calls them, and
    how many lie within 0-3 m of NAIP's canopy (a tall crown leans away from the picture's centre by a few metres);
    the lidar's crowns by the same measure, beside; and of NAIP's canopy where the walks saw the ground within 10 ft,
    the share the map's canopy reaches. -> printable lines"""
    from scipy import ndimage
    R, Gn, B, N = (np.asarray(NG[k_], np.float64) for k_ in ("r", "g", "b", "n"))
    H, W = N.shape; cell = float(NG["cell"])
    lit = (R + Gn + B + N) > 0
    if lit.mean() < 0.5:
        return ["STUDY THE CANOPY FROM ABOVE: NAIP covers under half of the lot's squares; not measured."]
    nd = (N - R) / np.maximum(N + R, 1.0)
    w1, w2 = max(3, int(round(1.5 / cell)) | 1), max(5, int(round(3.3 / cell)) | 1)

    def spread(a, k_):
        m_ = ndimage.uniform_filter(a, k_, mode="nearest"); m2 = ndimage.uniform_filter(a * a, k_, mode="nearest")
        return np.sqrt(np.maximum(m2 - m_ * m_, 0.0))
    F = np.stack([nd, Gn / 255.0, N / 255.0, spread(N, w1) / 64.0, spread(N, w2) / 64.0], -1).reshape(-1, 5)
    # EACH FRAME BY ITSELF (naip_frames.py, 2026-12-01): the mosaic is one frame, resampled, and on the owner's lot an
    # October one. Each frame at its own pixels gives the same five things and three more: the near infrared's spread
    # over 3 x 3 of ITS pixels (t), that spread's mean over 5 ft and 11 ft. Read from the mosaic, from each frame, and
    # from every frame together; the reading that agrees best with the lidar's crowns on the half not fitted on is used.
    sets = [("the mosaic", F)]
    for f_ in (NG.get("each") or []):
        r_, g_, n_, t_ = (np.asarray(f_[k_], np.float64) for k_ in ("r", "g", "n", "t"))
        if r_.shape != N.shape:
            continue
        cols_ = [(n_ - r_) / np.maximum(n_ + r_, 1.0), g_ / 255.0, n_ / 255.0, spread(n_, w1) / 64.0, spread(n_, w2) / 64.0,
                 t_ / 64.0, ndimage.uniform_filter(t_, w1, mode="nearest") / 64.0, ndimage.uniform_filter(t_, w2, mode="nearest") / 64.0]
        sets.append((str(f_.get("date")), np.stack(cols_, -1).reshape(-1, len(cols_))))
    if len(sets) > 2:
        sets.append(("every frame together", np.concatenate([f_ for _, f_ in sets[1:]], 1)))
    # the lidar's squares on NAIP's frame (the same i0, j0 when both came of lidar-built.mjs; else put over)
    vt = np.zeros((H, W)); bt = np.zeros((H, W))
    di, dj = int(LG["i0"]) - int(NG["i0"]), int(LG["j0"]) - int(NG["j0"])
    lh, lw = LG["vtops"].shape
    r0, c0 = max(0, dj), max(0, di); r1, c1 = min(H, dj + lh), min(W, di + lw)
    if r1 > r0 and c1 > c0:
        vt[r0:r1, c0:c1] = LG["vtops"][r0 - dj:r1 - dj, c0 - di:c1 - di]; bt[r0:r1, c0:c1] = LG["tops"][r0 - dj:r1 - dj, c0 - di:c1 - di]
    y = (vt >= 2.0).ravel()
    use = lit.ravel() & (bt.ravel() <= 0)                     # a building's roof teaches nothing of trees
    jj, ii = np.divmod(np.arange(H * W), W)
    bk = int(round(block_m / cell)); half = ((jj // bk + ii // bk) % 2) == 0

    def fit(X, sel):
        k_ = np.flatnonzero(sel)
        if len(k_) > 300_000:
            k_ = np.random.default_rng(7).choice(k_, 300_000, replace=False)
        Xa, ya = X[k_], y[k_].astype(np.float64)
        wt = np.where(ya > 0, 0.5 / max(ya.mean(), 1e-6), 0.5 / max(1 - ya.mean(), 1e-6))    # crowns and open weigh alike
        b_ = np.zeros(X.shape[1])
        for _ in range(400):
            p_ = 1 / (1 + np.exp(-np.clip(Xa @ b_, -30, 30)))
            b_ -= 0.5 * (Xa.T @ ((p_ - ya) * wt)) / len(ya)
        return b_
    if y[use].sum() < 500 or (~y[use]).sum() < 500:
        return ["STUDY THE CANOPY FROM ABOVE: the lidar shows too few crowns or too little open ground here to teach NAIP; not measured."]
    tried = []                # (name, crown squares called canopy %, open called open %, X)
    for name_, F_ in sets:
        mu = F_[use].mean(0); sd = F_[use].std(0) + 1e-9
        X = np.c_[(F_ - mu) / sd, np.ones(len(F_))]
        ag_ = [0, 0, 0, 0]    # crown squares called canopy, crown squares; open called open, open
        for a_, b_ in ((half, ~half), (~half, half)):
            w_ = fit(X, use & a_); te = use & b_
            pr = (X[te] @ w_) > 0
            ag_[0] += int((pr & y[te]).sum()); ag_[1] += int(y[te].sum()); ag_[2] += int((~pr & ~y[te]).sum()); ag_[3] += int((~y[te]).sum())
        tried.append((name_, 100 * ag_[0] / max(1, ag_[1]), 100 * ag_[2] / max(1, ag_[3]), X))
    best = max(tried, key=lambda t_: t_[1] + t_[2])
    agree = [best[1], 100, best[2], 100]
    X = best[3]
    w_ = fit(X, use)
    can = ((X @ w_) > 0).reshape(H, W) & lit & (bt <= 0)
    can = ndimage.binary_opening(can, np.ones((3, 3), bool))                # a speck of one square is noise
    veg = (nd > 0.1) & lit
    # the map's canopy squares, and the ground the walks saw
    mp = np.zeros((H, W), bool); gr = np.zeros((H, W), bool)
    for w in walks:
        if not len(w["e"]):
            continue
        c = np.floor(w["e"] / cell).astype(np.int64) - int(NG["i0"]); r = np.floor(w["n"] / cell).astype(np.int64) - int(NG["j0"])
        ok = (c >= 0) & (r >= 0) & (c < W) & (r < H)
        t = ok & (w["kind"] == 6) & (w["used"] != 1) & (w["h"] >= up)
        mp[r[t], c[t]] = True
        g = ok & (w["used"] == 1)
        gr[r[g], c[g]] = True
    sq = (cell * 3.281) ** 2
    dist = ndimage.distance_transform_edt(~can) * cell
    lid = (vt >= 2.0) & lit

    def against(m):
        n_ = max(1, int(m.sum()))
        return (f"{int(m.sum() * sq):,} sq ft; NAIP calls it canopy on {100 * (m & can).sum() / n_:.0f}%, green but not canopy (lawn) on {100 * (m & ~can & veg).sum() / n_:.0f}%, "
                f"not green on {100 * (m & ~can & ~veg).sum() / n_:.0f}%; within " + ", ".join(f"{t_ * 3.281:.0f} ft of NAIP's canopy {100 * (m & (dist <= t_ + 1e-9)).sum() / n_:.0f}%" for t_ in tol))
    # WHICH OF THE MAP'S TREE POINTS THE VIEW FROM ABOVE AGREES WITH (2026-12-01, SCAN-PLAN 148): the same measure on
    # parts of the map's canopy, a square counted in each part that has a point on it: by how the point got its place
    # (the walk's own depth, or placed along a picture's line: used 4), by its height, by the camera's distance for the
    # walk's own depth, and by how many walks put a tree there. Beside them the reading's own two rates WHERE THE WALKS
    # WENT (within 10 ft of ground they saw), for a part can do no better than the reading does on the lidar's crowns.
    parts = {}

    def part(name_, r_, c_):
        g_ = parts.setdefault(name_, np.zeros((H, W), bool)); g_[r_, c_] = True
    nwalk = np.zeros((H, W), np.int32)
    for w in walks:
        if not len(w["e"]):
            continue
        c = np.floor(w["e"] / cell).astype(np.int64) - int(NG["i0"]); r = np.floor(w["n"] / cell).astype(np.int64) - int(NG["j0"])
        t = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (w["kind"] == 6) & (w["used"] != 1) & (w["h"] >= up)
        if not t.any():
            continue
        one = np.zeros((H, W), bool); one[r[t], c[t]] = True; nwalk += one
        pl = w["used"] == 4; rg = w["rng"] if "rng" in w else np.zeros(len(c))
        for name_, m_ in (("the walk's own depth", t & ~pl), ("placed along a picture's line", t & pl),
                          ("placed within 13 ft of its camera", t & pl & (rg <= 4.0)), ("placed 13-26 ft", t & pl & (rg > 4.0) & (rg <= 8.0)), ("placed 26-40 ft", t & pl & (rg > 8.0) & (rg <= 12.2)),
                          ("placed 40-66 ft", t & pl & (rg > 12.2) & (rg <= 20.0)), ("placed beyond 66 ft", t & pl & (rg > 20.0)),
                          ("placed 6-12 ft up, within 40 ft", t & pl & (w["h"] < 3.66) & (rg <= 12.2)), ("placed 6-12 ft up, beyond 40 ft", t & pl & (w["h"] < 3.66) & (rg > 12.2)),
                          ("placed 12 ft up or more, within 40 ft", t & pl & (w["h"] >= 3.66) & (rg <= 12.2)), ("placed 12 ft up or more, beyond 40 ft", t & pl & (w["h"] >= 3.66) & (rg > 12.2)),
                          ("own depth, the camera within 13 ft", t & ~pl & (rg <= 4.0)), ("own depth, 13-26 ft", t & ~pl & (rg > 4.0) & (rg <= 8.0)), ("own depth, beyond 26 ft", t & ~pl & (rg > 8.0)),
                          ("6-12 ft up", t & (w["h"] < 3.66)), ("12-25 ft up", t & (w["h"] >= 3.66) & (w["h"] < 7.62)), ("25 ft up or more", t & (w["h"] >= 7.62))):
            if m_.any():
                part(name_, r[m_], c[m_])
    for k_, name_ in ((1, "one walk alone"), (2, "two walks"), (3, "three walks or more")):
        g_ = (nwalk == k_) if k_ < 3 else (nwalk >= 3)
        if g_.any():
            parts[name_] = g_
    # THE WALK'S OWN TREE DEPTH PAST 13 FT, BY HOW MANY PICTURES AGREE (2026-12-02, SCAN-PLAN 151's next step): a tree's
    # depth from far is poor one picture at a time (138: 16-26% confirmed). Where pictures taken from different places
    # put a tree cell in the same 2 ft block (1.6 ft high), is it a tree from above? By the pictures in the block and by
    # how far apart their cameras stood. (Only when the far tree cells are in the file: without tree-near.)
    for w in walks:
        if not len(w["e"]) or "ce" not in w:
            continue
        t = (w["kind"] == 6) & (w["used"] != 1) & (w["used"] != 4) & (w["h"] >= up) & (w["rng"] > 4.0)
        if t.sum() < 10:
            continue
        c = np.floor(w["e"][t] / cell).astype(np.int64) - int(NG["i0"]); r = np.floor(w["n"][t] / cell).astype(np.int64) - int(NG["j0"])
        ok = (c >= 0) & (r >= 0) & (c < W) & (r < H)
        c, r = c[ok], r[ok]; k3 = ((r // 2) * W + (c // 2)) * 64 + np.clip(np.floor(w["h"][t][ok] / 0.5), 0, 63).astype(np.int64)
        pic_ = w["pic"][t][ok].astype(np.int64); ce_, cn_ = w["ce"][t][ok], w["cn"][t][ok]
        u, inv = np.unique(k3, return_inverse=True)
        pk = np.unique(inv * 1_000_000 + (pic_ % 1_000_000)); npic = np.bincount(pk // 1_000_000, minlength=len(u))
        lo_e = np.full(len(u), np.inf); hi_e = np.full(len(u), -np.inf); lo_n = np.full(len(u), np.inf); hi_n = np.full(len(u), -np.inf)
        np.minimum.at(lo_e, inv, ce_); np.maximum.at(hi_e, inv, ce_); np.minimum.at(lo_n, inv, cn_); np.maximum.at(hi_n, inv, cn_)
        base = np.hypot(hi_e - lo_e, hi_n - lo_n)[inv]; npc = npic[inv]
        for name_, m_ in (("own depth past 13 ft, 1 picture in its block", npc == 1), ("past 13 ft, 2-3 pictures", (npc >= 2) & (npc <= 3)), ("past 13 ft, 4-9 pictures", (npc >= 4) & (npc <= 9)),
                          ("past 13 ft, 10 pictures or more", npc >= 10),
                          ("past 13 ft, 4 pictures or more, cameras under 3 ft apart", (npc >= 4) & (base < 1.0)), ("past 13 ft, 4 or more, cameras 3-10 ft apart", (npc >= 4) & (base >= 1.0) & (base < 3.0)),
                          ("past 13 ft, 4 or more, cameras 10 ft or more apart", (npc >= 4) & (base >= 3.0)), ("past 13 ft, 10 or more, cameras 10 ft or more apart", (npc >= 10) & (base >= 3.0))):
            if m_.any():
                part(name_, r[m_], c[m_])
        # ... AND BY HOW MANY OTHER PICTURES OF THE WALK MEASURED A DEPTH STRAIGHT THROUGH THE CELL (seen_through, the
        # study word thru; 2026-12-02, the strays the owner still sees among the agreed far trees): a bare crown is
        # legitimately seen through, so the question is whether the count separates canopy from not at all.
        if "sig" in w and w["sig"].shape[1] > 14 and w["sig"][:, 14].any():
            th = w["sig"][:, 14][t][ok].astype(np.int64); hh = w["h"][t][ok]
            for name_, m_ in (("past 13 ft, no other picture's depth through it", th == 0), ("past 13 ft, 1-2 pictures' depth through it", (th >= 1) & (th <= 2)),
                              ("past 13 ft, 3-9 through it", (th >= 3) & (th <= 9)), ("past 13 ft, 10 or more through it", th >= 10),
                              ("past 13 ft, 6-12 ft up, none through it", (th == 0) & (hh < 3.66)), ("past 13 ft, 6-12 ft up, 3 or more through it", (th >= 3) & (hh < 3.66)),
                              ("past 13 ft, 12 ft up or more, none through it", (th == 0) & (hh >= 3.66)), ("past 13 ft, 12 ft up or more, 3 or more through it", (th >= 3) & (hh >= 3.66))):
                if m_.any():
                    part(name_, r[m_], c[m_])
    # ... AND BY HOW MUCH TREE STANDS TOGETHER (2026-12-02; the owner, of the agreed far trees: "some stray points out of
    # place"): every walk's tree cells in 2 ft blocks 1.6 ft high, the blocks that touch (corners too) taken as one
    # clump; is a far tree cell in a small clump a tree from above as often as one in a large clump?
    try:
        B3 = np.zeros((H // 2 + 1, W // 2 + 1, 64), bool); far3 = []
        for w in walks:
            if not len(w["e"]):
                continue
            c = np.floor(w["e"] / cell).astype(np.int64) - int(NG["i0"]); r = np.floor(w["n"] / cell).astype(np.int64) - int(NG["j0"])
            t = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (w["kind"] == 6) & (w["used"] != 1) & (w["used"] != 4) & (w["h"] >= 0.3)
            z = np.clip(np.floor(w["h"] / 0.5), 0, 63).astype(np.int64)
            B3[r[t] // 2, c[t] // 2, z[t]] = True
            f = t & (w["h"] >= up) & ((w["rng"] > 4.0) if "rng" in w else False)
            far3.append((r[f], c[f], z[f]))
        lab3, _n3 = ndimage.label(B3, structure=np.ones((3, 3, 3)))
        sz3 = np.bincount(lab3.ravel())
        for r_, c_, z_ in far3:
            if not len(r_):
                continue
            s_ = sz3[lab3[r_ // 2, c_ // 2, z_]]
            for name_, m_ in (("past 13 ft, in a clump of 1-2 blocks", s_ <= 2), ("past 13 ft, a clump of 3-9 blocks", (s_ >= 3) & (s_ <= 9)), ("past 13 ft, a clump of 10-49", (s_ >= 10) & (s_ <= 49)),
                              ("past 13 ft, a clump of 50-499", (s_ >= 50) & (s_ <= 499)), ("past 13 ft, a clump of 500 blocks or more", s_ >= 500)):
                if m_.any():
                    part(name_, r_[m_], c_[m_])
    except MemoryError:
        pass
    # THE PLACED POINTS BY HOW FAR THEY STAND FROM A TREE THE PHONE'S OWN DEPTH TOUCHED (any walk's tree cell with its own
    # depth, a foot or more up): is a line's tree found where the depth found one?
    own = np.zeros((H, W), bool); plc = []
    for w in walks:
        if not len(w["e"]):
            continue
        c = np.floor(w["e"] / cell).astype(np.int64) - int(NG["i0"]); r = np.floor(w["n"] / cell).astype(np.int64) - int(NG["j0"])
        ok = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (w["kind"] == 6)
        o_ = ok & (w["used"] != 4) & (w["used"] != 1) & (w["h"] >= 0.3)
        own[r[o_], c[o_]] = True
        p_ = ok & (w["used"] == 4) & (w["h"] >= up)
        plc.append((r[p_], c[p_]))
    if own.any():
        do = ndimage.distance_transform_edt(~own) * cell
        for lo_, hi_, name_ in ((0, 1.0, "placed within 3 ft of an own-depth tree cell"), (1.0, 2.0, "placed 3-7 ft from one"), (2.0, 4.0, "placed 7-13 ft from one"), (4.0, 8.0, "placed 13-26 ft from one"), (8.0, 1e9, "placed beyond 26 ft of any")):
            g_ = np.zeros((H, W), bool)
            for r_, c_ in plc:
                m_ = (do[r_, c_] >= lo_) & (do[r_, c_] < hi_)
                g_[r_[m_], c_[m_]] = True
            if g_.any():
                parts[name_] = g_
        parts["the own-depth tree cells' squares, any height"] = own
    wz = ndimage.binary_dilation(gr, iterations=max(1, int(round(3.05 / cell)))) & lit & (bt <= 0)
    yz = (vt >= 2.0) & wz; oz = ~(vt >= 2.0) & wz
    by_part = (f" BY PART (sq ft; NAIP calls it canopy; within 7 ft of NAIP's canopy), where the reading itself calls {100 * (yz & can).sum() / max(1, yz.sum()):.0f}% of the lidar's crowns canopy and "
               f"{100 * (oz & can).sum() / max(1, oz.sum()):.0f}% of the lidar's open ground canopy within 10 ft of ground the walks saw: "
               + "; ".join(f"{n_} {int(g_.sum() * sq):,}, {100 * (g_ & can).sum() / max(1, g_.sum()):.0f}%, {100 * (g_ & (dist <= 2.0)).sum() / max(1, g_.sum()):.0f}%" for n_, g_ in parts.items()) + ".") if parts else ""
    near = ndimage.binary_dilation(gr, iterations=max(1, int(round(3.05 / cell)))) & can
    dm = ndimage.distance_transform_edt(~mp) * cell; dl = ndimage.distance_transform_edt(~lid) * cell
    nn = max(1, int(near.sum()))
    return [f"STUDY THE CANOPY FROM ABOVE, NAIP read the way the lidar's crowns teach on this lot (a study's witness only): on the half of the lot not fitted on, "
            f"NAIP's reading calls {100 * agree[0] / max(1, agree[1]):.0f}% of the lidar's crown squares canopy and {100 * agree[2] / max(1, agree[3]):.0f}% of its open squares open"
            + (" (READ FROM " + best[0] + "; by what it is read from, crowns called canopy / open called open: " + ", ".join(f"{n_} {c_:.0f}% / {o_:.0f}%" for n_, c_, o_, _x in tried) + ")" if len(tried) > 1 else "") + "; "
            f"NAIP's canopy {int(can.sum() * sq):,} sq ft of {int(lit.sum() * sq):,}. "
            f"THE MAP'S CANOPY (tree points {up * 3.281:.0f} ft up or more): {against(mp)}. THE LIDAR'S CROWNS, the same way: {against(lid)}. "
            f"NAIP's canopy within 10 ft of ground the walks saw, {int(near.sum() * sq):,} sq ft: the map's canopy within 3 ft of {100 * (near & (dm <= 0.92)).sum() / nn:.0f}%, "
            f"within 7 ft of {100 * (near & (dm <= 2.0)).sum() / nn:.0f}%; the lidar's crowns within 3 ft of {100 * (near & (dl <= 0.92)).sum() / nn:.0f}%, within 7 ft of {100 * (near & (dl <= 2.0)).sum() / nn:.0f}%.{by_part}"]


def _group_pct(v, g, qs):
    """per group (g, sorted unique): the percentiles qs of v. -> (groups, counts, array (len(groups), len(qs)))"""
    o = np.lexsort((v, g)); v, g = v[o], g[o]
    u, st, cnt = np.unique(g, return_index=True, return_counts=True)
    out = np.empty((len(u), len(qs)))
    for j, q in enumerate(qs):
        pos = st + (cnt - 1) * q / 100.0
        lo = np.floor(pos).astype(np.int64); hi = np.minimum(lo + 1, st + cnt - 1); fr = pos - lo
        out[:, j] = v[lo] * (1 - fr) + v[hi] * fr
    return u, cnt, out


def register_heights(x, z, h, kind, pic, sq=0.6096, smooth=5, iters=2):
    """THE PICTURES SET ONTO THEIR WALK'S AGREED GROUND (the owner, 2026-11-30: of the ground, "the consensus gets
    clearer the more dots accumulate in the same spot"): each picture's ground cells (the labeller's ground kinds, within
    2 ft of the walk's ground) against the median of the pictures' middles on each 2 ft square; one height a picture,
    smoothed over the pictures in order. Fitted on the squares of one parity, measured on the others. -> (the height to
    take off each picture, by number; what was measured {before, after: the middle of a square's 10th-90th spread;
    apartBefore/After: the pictures' middles; squares, pictures})"""
    pic = pic.astype(np.int64)
    P = int(pic.max()) + 1 if len(pic) else 1
    g = np.isin(kind, (1, 2, 3, 4, 5)) & (np.abs(h) < 0.6)
    if g.sum() < 1000:
        return np.zeros(P), None
    X, Z, Hh, PI = x[g], z[g], h[g].astype(np.float64), pic[g]
    key, ix, iz = _tiles(X, Z, sq)
    u, inv = np.unique(key, return_inverse=True); inv = inv.ravel()
    par = np.zeros(len(u), np.int64); par[inv] = (ix + iz) & 1
    k2 = inv.astype(np.int64) * (1 << 24) + PI

    def rows(off, sel):
        uq, cnt, md = _group_pct(Hh - off[PI], k2, [50])
        med = md[:, 0]
        t, p = uq >> 24, uq & ((1 << 24) - 1)
        keep = sel[t] & (cnt >= 3)
        t, p, med, cnt = t[keep], p[keep], med[keep], cnt[keep]
        if not len(t):
            return t, p, med, cnt, med, t
        ut, nper, cons = _group_pct(med, t, [50])
        ti = np.searchsorted(ut, t)
        ok = nper[ti] >= 3
        return t[ok], p[ok], med[ok] - cons[ti, 0][ok], cnt[ok], med[ok], ti[ok]

    def fit(sel):
        off = np.zeros(P)
        for _ in range(iters):
            t, p, r, c, _, _ = rows(off, sel)
            if not len(t):
                break
            w = np.minimum(c, 30).astype(np.float64)
            W = np.bincount(p, w, P)
            d = np.bincount(p, w * r, P) / np.maximum(W + 5.0, 1e-9)
            if smooth:
                d, _ = _fill_smooth(d, d * 0, W > 0, smooth)
            off += d
        return off - np.median(off[np.unique(PI)])

    def stats(off, sel):
        s_ = sel[inv]
        ut, cnt, pc = _group_pct((Hh - off[PI])[s_], inv[s_], [10, 90])
        th = (pc[:, 1] - pc[:, 0])[cnt >= 30]
        t, p, r, c, med, ti = rows(off, sel)
        ap = []
        if len(ti):
            uu, nn, pp = _group_pct(med, ti, [10, 90])
            ap = (pp[:, 1] - pp[:, 0])[nn >= 3]
        return (float(np.median(th)) if len(th) else float("nan")), (float(np.median(ap)) if len(ap) else float("nan")), int(len(th))
    even, odd = par == 0, par == 1
    off = fit(even)
    z0 = np.zeros(P)
    b_th, b_ap, n_s = stats(z0, odd); a_th, a_ap, _ = stats(off, odd)
    off = fit(np.ones(len(u), bool))
    seen = np.unique(PI)
    return off, {"squares": n_s, "pictures": int(len(seen)), "before": b_th, "after": a_th, "apartBefore": b_ap, "apartAfter": a_ap,
                 "moved50": float(np.median(np.abs(off[seen]))), "moved90": float(np.percentile(np.abs(off[seen]), 90))}


def near_cells(looks, cell_m=0.25, moved=False, stretch_s=10.0):
    """THE NEAR LOOKS AS GROUND CELLS (bridge 13; docs/SCAN-PLAN.md 172-181). looks: [t ms, camera x, y, z, squares
    flat]; a square is [square x, square z, height mm, pixels] in quarter-metre squares of the session, or, once a walk
    has been moved onto the map (twin-onref.mjs, moved=True), [x mm, z mm, height mm, pixels] as a point of the map.
    Each look's squares are fitted with a small tilted plane (local_ground_fit: what stands off it, a shrub, a chair,
    is left out) and the squares kept are given back with their OWN heights and the PLANE's there.
    A STRETCH is `stretch_s` seconds of the walk: looks 0.4 s apart share their error (180), so the honest count behind
    a square's height is how many separate stretches saw it, not how many looks.
    -> {"x", "z", "y" (own), "yp" (plane), "look", "t" (ms), "stretch", "camh" (per look kept), "rms", "nsq", "ts", "loose" (of a part the graph left where it was)}"""
    E_, N_, Yo, Yp, L_, T_, camh, rms, nsq, ts, lo_ = [], [], [], [], [], [], [], [], [], [], []
    for i, r in enumerate(looks):
        try:
            t, cx, cy, cz, s = r[:5]
            a = np.asarray(s, np.float64).reshape(-1, 4)
        except Exception:
            continue
        ts.append(float(t))
        if len(a) < 20:
            continue
        if moved:
            P = np.c_[a[:, 0] / 1000.0, a[:, 2] / 1000.0, a[:, 1] / 1000.0]
        else:
            P = np.c_[(a[:, 0] + 0.5) * cell_m, a[:, 2] / 1000.0, (a[:, 1] + 0.5) * cell_m]
        f = local_ground_fit(P, min_n=20)
        if f is None:
            continue
        af, bf, cf, mid, keep, sp = f
        pk = P[keep]
        yp = af * (pk[:, 0] - mid[0]) + bf * (pk[:, 2] - mid[1]) + cf
        E_.append(pk[:, 0]); N_.append(pk[:, 2]); Yo.append(pk[:, 1]); Yp.append(yp)
        L_.append(np.full(len(pk), i, np.int64)); T_.append(np.full(len(pk), float(t))); lo_.append(np.full(len(pk), len(r) > 5 and bool(r[5])))      # loose: twin-onref.mjs nearestOf
        camh.append((cy - (af * (cx - mid[0]) + bf * (cz - mid[1]) + cf)) / np.sqrt(1 + af * af + bf * bf))
        rms.append(sp); nsq.append(len(pk))
    if not E_:
        return None
    tt = np.concatenate(T_)
    return {"x": np.concatenate(E_), "z": np.concatenate(N_), "y": np.concatenate(Yo), "yp": np.concatenate(Yp), "look": np.concatenate(L_), "t": tt,
            "stretch": np.floor((tt - tt.min()) / (1000.0 * stretch_s)).astype(np.int64), "camh": np.array(camh), "rms": np.array(rms), "nsq": np.array(nsq), "ts": np.array(sorted(ts)), "loose": np.concatenate(lo_)}


def near_said(looks, cell_m=0.25, sq=0.3048, moved=False):
    """THE GROUND NEAR THE FEET BY EVERY DEPTH PICTURE (bridge 13, 2026-12-04; near-NNNN.json; docs/SCAN-PLAN.md 172-173).
    THE QUESTION IS WHETHER LOOKS 0.4 s APART ERR SEPARATELY. So the halves measure (halves_by_count) is taken three
    ways: every other LOOK, every other 2 s of the walk, every other 10 s. If looks close in time share their error,
    halves made of alternate looks agree with each other better than halves made of alternate 10 s do.
    -> a sentence, or "" when there are too few looks."""
    c = near_cells(looks, cell_m, moved)
    if c is None:
        return ""
    e, n, yo, yp, lk, tt, camh, rms, nsq, ts = c["x"], c["z"], c["y"], c["yp"], c["look"], c["t"], c["camh"], c["rms"], c["nsq"], c["ts"]
    if len(camh) < 40:
        return ""
    gap = float(np.median(np.diff(ts))) if len(ts) > 2 else float("nan")
    out = (f"THE GROUND NEAR THE FEET BY EVERY DEPTH PICTURE (bridge 13): {len(ts):,} looks, {gap / 1000:.2f} s apart in the middle, {len(camh):,} with a fitted ground "
           f"({np.median(nsq):.0f} quarter-metre squares kept in the middle look, {np.median(rms) * 39.37:.1f} in about their plane); the phone over it {np.median(camh) * 3.281:.2f} ft in the middle, "
           f"10th-90th {np.percentile(camh, 10) * 3.281:.2f} to {np.percentile(camh, 90) * 3.281:.2f}. ONE WALK'S LOOKS IN TWO HALVES, a square foot's height in each the middle of its looks there, the halves apart by how many each had: ")
    rows = []
    for nm, yy in (("the squares' own heights", yo), ("the fitted plane's heights", yp)):
        for bn, blk in (("every other look", lk), ("every other 2 s", np.floor((tt - tt.min()) / 2000.0).astype(np.int64)), ("every other 10 s", np.floor((tt - tt.min()) / 10000.0).astype(np.int64))):
            hb = halves_by_count(e, n, yy, blk, sq, counts=(1, 2, 4, 8, 16))
            if hb:
                rows.append(f"[{nm}, halves of {bn}] " + "; ".join(f"{k}+ ({m:,} sq) {a * 39.37:.1f} in, 80% {b * 39.37:.1f}" for k, m, a, b in hb))
    return out + " ".join(rows) + "."
