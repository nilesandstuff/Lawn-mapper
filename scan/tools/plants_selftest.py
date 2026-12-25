"""
PLANTS.PY ON A MADE-UP LOT WITH A KNOWN ANSWER (core session, 2026-12-23; docs/TWIN-TUNING.md 3): the ground under a point.

The lot falls 8% one way and 3% the other. A phone walks a loop on it, its height drifting 8 in over the walk, and sees
shrubs 4 ft tall: one from near, one 25-50 ft up the slope, one as far down it, and a limb 10-14 ft up over the last. Its
points are written as the page writes them (scan/lib/locate.js addDepth, scan/lib/twin.js addPoints): from near with
their own column's floor, on 5 cm steps; past 20 ft, and in the once-a-second wide look, with the crosshair's running
average. The lidar's ground is the same slope with its own bumps, from a zero of its own. What must hold:

  1. as before (no lidar given) the far shrubs come out wrong: uphill floating, downhill not there;
  2. with the lidar each is drawn where it stands, near and far, and the open air reads as it does on a flat lot;
  3. the same walk already stretched onto the map (twin-onref.mjs, ground-own.bin) gives the same boxes, and the
     pictures' cells beside it (cast_plants.py, which hands on the ground of the points round them) do not spoil them;
  4. on a flat lot, where the crosshair's number is right, nothing is changed;
  5. a lidar the walk does not lie on is found out and not used; with none the walk's own near ground still is;
  6. TUNE_OLD=plantground, or no lidar given, is to the byte what it was;
  7. a deck the phone stands on is not taken for its own drift: what it sees from there keeps the lawn's ground (2026-12-23,
     the checker's: it was lifted by the whole deck, 32 in), nor is a deck's top the ground of what stands over it; and a
     jump of the tracking is still followed;
  8. the step failing leaves the plants as they were, and says so.

    python scan/tools/plants_selftest.py
"""
import base64
import contextlib
import io
import json
import os
import sys
import tempfile
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plants as P  # noqa: E402

FT = 3.28084
SHRUBS = {"near": (2.5, -9.5), "uphill": (13.0, -6.0), "downhill": (-13.0, -10.0)}    # x, z of their middles, 6 ft across
TALL = 1.2


def ground(x, z, slope=(0.08, 0.03)):
    return slope[0] * x + slope[1] * z


def drift(t, T, m=0.2):
    return m * np.sin(np.pi * np.asarray(t) / T)


def walk(d, slope=(0.08, 0.03), T=120.0, theta=0.7, shift=(31.0, -12.0), s=1.04, moved=False, seed=3):
    """The made-up walk as a twin folder. moved: as twin-onref.mjs leaves it. -> the fit"""
    rng = np.random.default_rng(seed)
    tt = np.arange(0, T, 0.2)
    a = 2 * np.pi * tt / T
    cam = np.stack([4.0 * np.cos(2 * a), np.zeros(len(tt)), -4.0 + 6.0 * np.sin(a)], 1)
    cam[:, 1] = ground(cam[:, 0], cam[:, 2], slope) + drift(tt, T) + 1.4
    track = np.zeros((len(tt), 10), "<f4"); track[:, 0] = tt; track[:, 1] = tt; track[:, 2:5] = cam; track[:, 8] = 1
    recs, labs, looks = [], [], []
    cross = None

    def surface(k):
        """points of the ground and the shrubs in sight of the phone at tt[k], with the depth's own scatter along the line"""
        n = 160
        r, b = 1.0 + 13.0 * rng.random(n) ** 1.2, 2 * np.pi * rng.random(n)
        X, Z = cam[k, 0] + r * np.cos(b), cam[k, 2] + r * np.sin(b)
        pts = [np.stack([X, ground(X, Z, slope), Z, np.zeros(n)], 1)]
        for (sx, sz) in SHRUBS.values():
            m = 40
            X, Z, h = sx + 1.8 * (rng.random(m) - 0.5), sz + 1.8 * (rng.random(m) - 0.5), 0.1 + (TALL - 0.1) * rng.random(m)
            pts.append(np.stack([X, ground(X, Z, slope) + h, Z, np.ones(m)], 1))
        sx, sz = SHRUBS["downhill"]; m = 30
        X, Z, h = sx + 1.8 * (rng.random(m) - 0.5), sz + 1.8 * (rng.random(m) - 0.5), 3.1 + 1.1 * rng.random(m)
        pts.append(np.stack([X, ground(X, Z, slope) + h, Z, np.ones(m)], 1))
        p = np.concatenate(pts); p[:, 1] += drift(tt[k], T)
        v = p[:, :3] - cam[k]; L = np.linalg.norm(v, axis=1)
        p[:, :3] = cam[k] + v * (1 + 0.012 * rng.standard_normal(len(p)))[:, None]
        return p[L <= 15], L[L <= 15]
    floor = lambda x, z, t: (np.floor((ground(np.floor(x) + 0.5, np.floor(z) + 0.5, slope) + drift(t, T)) / 0.05) + 0.5) * 0.05  # noqa: E731
    for k in range(0, len(tt), 2):
        ahead = cam[k, 0] + 2.0, cam[k, 2]
        y = ground(*ahead, slope) + drift(tt[k], T) + 0.02 * rng.standard_normal()
        cross = y if cross is None else 0.9 * cross + 0.1 * y
        for wide in ((False, True) if k % 5 == 0 else (False,)):
            p, L = surface(k)
            g = np.full(len(p), cross)
            if not wide:
                own = (L <= 6) | (p[:, 1] - cross >= 2.4)
                g[own] = floor(p[own, 0], p[own, 2], tt[k])
            t = tt[k] + (0.03 if wide else 0.0)
            recs.append(np.column_stack([np.full(len(p), t), np.full(len(p), t), p[:, :3], g]))
            labs.append(np.where(p[:, 3] > 0, 4, 7))
        look = []                                   # a near look: quarter-metre squares within 2.5 m of the foot, their mean heights in mm
        for i in range(-10, 11):
            for j in range(-10, 11):
                ix, iz = int(np.floor(cam[k, 0] / 0.25)) + i, int(np.floor(cam[k, 2] / 0.25)) + j
                x, z = (ix + 0.5) * 0.25, (iz + 0.5) * 0.25
                if np.hypot(x - cam[k, 0], z - cam[k, 2]) <= 2.5 and rng.random() < 0.5:
                    look += [ix, iz, int(round(1000 * (ground(x, z, slope) + drift(tt[k], T) + 0.02 * rng.standard_normal()))), 9]
        looks.append([(tt[k] + 812.4) * 1000, *[float(v) for v in cam[k]], look])
    R, lab = np.concatenate(recs).astype("<f4"), np.concatenate(labs)
    fit = {"theta": theta, "tx": shift[0], "ty": shift[1], "s": s}
    c, n = np.cos(theta) * s, np.sin(theta) * s
    if moved:                                       # x east, z south, heights stretched; whose ground each point carries read first
        q = R[:, 5].astype(np.float64) / 0.05 - 0.5
        (np.abs(q - np.round(q)) < 1e-4).astype(np.uint8).tofile(os.path.join(d, "ground-own.bin"))

        def mv(A, i):
            X, Z = A[:, i].astype(np.float64), A[:, i + 2].astype(np.float64)
            A[:, i] = c * X + n * Z + shift[0]; A[:, i + 2] = -(n * X - c * Z + shift[1]); A[:, i + 1] *= s
        mv(R, 2); R[:, 5] *= s; mv(track, 2)
        for r in looks:
            sqs = np.array(r[4], np.float64).reshape(-1, 4); X, Z = (sqs[:, 0] + 0.5) * 0.25, (sqs[:, 1] + 0.5) * 0.25
            e, nn = c * X + n * Z + shift[0], n * X - c * Z + shift[1]
            r[4] = np.stack([np.round(e * 1000), np.round(-nn * 1000), np.round(sqs[:, 2] * s), sqs[:, 3]], 1).astype(int).ravel().tolist()
            x0, z0 = r[1], r[3]; r[1], r[2], r[3] = c * x0 + n * z0 + shift[0], r[2] * s, -(n * x0 - c * z0 + shift[1])
        fit = {"theta": 0, "tx": 0, "ty": 0, "s": 1}
    R.tofile(os.path.join(d, "cloud-0000.bin")); track.tofile(os.path.join(d, "track-0000.bin"))
    np.stack([lab, np.full(len(lab), 200), np.full(len(lab), 200), np.zeros(len(lab))], 1).astype(np.uint8).tofile(os.path.join(d, "labels-0000.bin"))
    json.dump({"v": 1, "cellM": 0.25, "looks": looks, **({"moved": True} if moved else {})}, open(os.path.join(d, "near-0000.json"), "w"))
    json.dump({"ok": True, "n": 4, "worstM": 0.1, "T": fit}, open(os.path.join(d, "fit.json"), "w"))
    return {"theta": theta, "tx": shift[0], "ty": shift[1], "s": s}


def lidar_file(f, fit, slope=(0.08, 0.03), bumps=0.05, wrong=False, seed=5):
    """The lidar's ground as lidar-built.mjs writes it: the same slope in the map's frame and metres, with bumps of its
    own, from a zero of its own. wrong: a ground of 6 ft waves the walk never saw. None of it: no ground kept."""
    rng = np.random.default_rng(seed)
    i0, j0, w, h, c = -40, -160, 260, 260, 0.3048
    J, I = np.mgrid[0:h, 0:w]
    e, n = (i0 + I + 0.5) * c - fit["tx"], (j0 + J + 0.5) * c - fit["ty"]
    ct, st = np.cos(fit["theta"]) / fit["s"], np.sin(fit["theta"]) / fit["s"]
    x, z = ct * e + st * n, st * e - ct * n                 # the map back to the walk's level
    Z = ground(x, z, slope) * fit["s"] + 0.03 * np.sin(e / 3) + bumps * (rng.random((h // 4 + 1, w // 4 + 1)).repeat(4, 0).repeat(4, 1)[:h, :w] - 0.5)
    if wrong:
        Z = 1.8 * np.sin(e / 4) * np.cos(n / 5)
    q = np.round((Z - Z.min()) * 100).astype("<i2")
    json.dump({"v": 1, "cellM": c, "i0": i0, "j0": j0, "w": w, "h": h, "ground": base64.b64encode(zlib.compress(q.tobytes())).decode(), "groundBaseM": 317.0}, open(f, "w"))


CLEAR_OF = P.clear_of


def run(d, *more, old="", clear=False):
    P.OLD = set(old.split())
    P.clear_of = CLEAR_OF if clear else (lambda *a, **k: (None, {}))      # (the slowest part, wanted only where files are compared)
    argv, sys.argv = sys.argv, ["plants.py", d, os.path.join(d, "plants.json"), *more]
    b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b):
            assert P.main() == 0
    finally:
        sys.argv = argv; P.OLD = set()
    keep = {f: open(os.path.join(d, f), "rb").read() for f in ("plants-map.json", "plants.json", "plants-phone.json")}
    doc = json.loads(keep["plants-map.json"])
    seen = np.frombuffer(zlib.decompress(base64.b64decode(doc["seen"]["clearTo"])), np.uint8)
    run.shut = int((seen == 0).sum())      # squares the walk looked over and did not see open from the ground
    return doc["boxes"], next((ln for ln in b.getvalue().splitlines() if "THE GROUND UNDER" in ln), ""), keep


def drawn(boxes, fit):
    """Each shrub as it was drawn: {name: (share of its middle squares with a low box, its foot ft, its top ft)}, and the limb over the last."""
    out = {}
    c, s = np.cos(fit["theta"]) * fit["s"], np.sin(fit["theta"]) * fit["s"]
    B = np.array(boxes, float).reshape(-1, 4)
    be, bn = (B[:, 0] + 0.5) * 0.3048 - fit["tx"], (B[:, 1] + 0.5) * 0.3048 - fit["ty"]
    x, z = (c * be + s * bn) / fit["s"] ** 2, (s * be - c * bn) / fit["s"] ** 2
    for name, (sx, sz) in SHRUBS.items():
        m = (np.abs(x - sx) <= 0.6) & (np.abs(z - sz) <= 0.6)
        want = (1.2 * fit["s"] / 0.3048) ** 2
        low, high = m & (B[:, 2] < 18), m & (B[:, 2] >= 18)
        out[name] = (len(np.unique(B[low, :2], axis=0)) / want, *(np.median(B[low][:, 2:4], 0) * 0.1 * FT if low.any() else (np.nan, np.nan)))
        if name == "downhill":
            out["limb"] = (len(np.unique(B[high, :2], axis=0)) / want, *(np.median(B[high][:, 2:4], 0) * 0.1 * FT if high.any() else (np.nan, np.nan)))
    return out


def right(q, foot=(0.0, 1.0), top=(3.4, 4.7)):
    return q[0] >= 0.7 and foot[0] <= q[1] <= foot[1] and top[0] <= q[2] <= top[1]


def deck(stay=50.0, jump=-0.36, T=400.0, seed=1):
    """A bank, a deck 0.9 m up the phone stands on for `stay` seconds, its height drifting, and a jump of the tracking late
    in the walk: ground_under against the ground that is truly under each point. -> inches off (80%) of the far points seen
    from the lawn, from the deck, and over the deck: as the phone wrote it, and now; the line said"""
    rng = np.random.default_rng(seed)
    lawn = lambda x, z: 0.10 * x + 0.04 * z - 1.5 / (1 + np.exp((x + 12) / 0.7))  # noqa: E731
    over = lambda x, z: (np.abs(x - 11) < 3) & (np.abs(z) < 3)  # noqa: E731
    stood = lambda x, z: np.where(over(x, z), lawn(11.0, 0.0) + 0.9, lawn(x, z))  # noqa: E731
    t = np.arange(0, T, 0.4); a = 2 * np.pi * t / 60; up = (t > 0.45 * T) & (t < 0.45 * T + stay)
    x, z = np.where(up, 11 + 1.5 * np.cos(3 * a), 7 * np.cos(a) - 2), np.where(up, 1.5 * np.sin(3 * a), 8 * np.sin(a))
    w = 0.15 * np.sin(2 * np.pi * t / T) + np.where(t > 0.75 * T, jump, 0.0)
    n, m = 220, 60
    K, r, b = np.repeat(np.arange(len(t)), n), 0.8 + 13.5 * rng.random(n * len(t)), 2 * np.pi * rng.random(n * len(t))
    X, Z = x[K] + r * np.cos(b), z[K] + r * np.sin(b)
    Y = stood(X, Z) + w[K] + np.where(rng.random(len(K)) < 0.45, 3 * rng.random(len(K)), 0.0)
    cross = (stood(x + 1, z) + w)[K]; floor = stood(np.floor(X) + 0.5, np.floor(Z) + 0.5) + w[K]
    rgn = np.sqrt(r ** 2 + (Y - stood(x, z)[K] - w[K] - 1.4) ** 2); own = (rgn <= 6) & (floor <= cross + 0.5)
    rec = np.c_[t[K], t[K], X, Y, Z, np.where(own, floor, cross)]
    k, r, b = np.repeat(np.arange(len(t)), m), 2.5 * np.sqrt(rng.random(m * len(t))), 2 * np.pi * rng.random(m * len(t))
    nx, nz = x[k] + r * np.cos(b), z[k] + r * np.sin(b)
    near = (t[k], nx, stood(nx, nz) + w[k] + 0.02 * rng.standard_normal(len(k)), nz)
    fit = {"theta": 0.0, "tx": 60.0, "ty": 40.0, "s": 1.05}
    g, st = P.ground_under(rec, np.zeros(len(rec), np.uint8), own, np.c_[t, x, stood(x, z) + w + 1.4, z], 0.0, fit, lambda e, nn: 250 + 1.05 * lawn((e - 60) / 1.05, (40 - nn) / 1.05) + 0.06 * np.sin(1.3 * e) * np.cos(nn), near)
    true, far, top = lawn(X, Z) + w[K], rgn > 6.5, over(X, Z)
    off = lambda v, q: round(39.37 * float(np.percentile(np.abs(v - true)[q], 80)), 1)  # noqa: E731
    return [(off(rec[:, 5], q), off(g, q)) for q in (far & ~top & ~up[K], far & ~top & up[K], far & top & ~up[K])], P.ground_said(st)


def terrace(run=2.0, word=True, labels=None, holes=False, T=400.0, seed=2, rail=0.0):
    """Ground filled 2 ft up since the lidar flew, 26 x 16 ft, coming down in a slope `run` m long (0.05: a deck's edge, or a wall's), with a hedge 3 ft thick across the middle of it that hides its own ground, and a phone that
    walks round and over it. labels: what the phone names its ground (a kind of trunks.py KINDS), None no labels. holes: the lidar has no ground there at all (a house stood there). -> inches the ground is off (80%) under the
    hedge's far points, and under other far points on top; what is said; the ground made"""
    rng = np.random.default_rng(seed); half = (4.0, 2.5)
    lawn = lambda x, z: 0.04 * x + 0.02 * z  # noqa: E731
    up = lambda x, z: 0.61 * np.clip(1 - np.hypot(np.maximum(0, np.abs(x) - half[0]), np.maximum(0, np.abs(z) - half[1])) / run, 0, 1)  # noqa: E731
    stood = lambda x, z: lawn(x, z) + up(x, z)  # noqa: E731
    hedge = lambda x, z: (np.abs(z) < 0.9) & (np.abs(x) < half[0])  # noqa: E731
    t = np.arange(0, T, 0.4); a = 2 * np.pi * t / 70; over = (t % 100) < 30
    x, z = np.where(over, 3.4 * np.cos(3 * a), 10 * np.cos(a)), np.where(over, np.sign(np.sin(a) + 1e-9) * 1.8, 8 * np.sin(a)); w = 0.15 * np.sin(2 * np.pi * t / T)
    n, m = 220, 60; K, q, b = np.repeat(np.arange(len(t)), n), 0.8 + 13.5 * rng.random(n * len(t)), 2 * np.pi * rng.random(n * len(t))
    X, Z = x[K] + q * np.cos(b), z[K] + q * np.sin(b); inh = hedge(X, Z); Y = stood(X, Z) + w[K] + np.where(inh, 0.2 + 1.0 * rng.random(len(K)), 0.0)
    cross = (lawn(x, z) + w)[K]; floor = stood(np.floor(X) + 0.5, np.floor(Z) + 0.5) + w[K]; rgn = np.sqrt(q ** 2 + (Y - stood(x, z)[K] - w[K] - 1.4) ** 2); own = (rgn <= 6) & ~inh
    rec = np.c_[t[K], t[K], X, Y, Z, np.where(own, floor, cross)]; k, q, b = np.repeat(np.arange(len(t)), m), 2.5 * np.sqrt(rng.random(m * len(t))), 2 * np.pi * rng.random(m * len(t))
    nx, nz = x[k] + q * np.cos(b), z[k] + q * np.sin(b); ok = ~hedge(nx, nz); near = (t[k][ok], nx[ok], (stood(nx, nz) + w[k] + 0.02 * rng.standard_normal(len(k)))[ok], nz[ok]); fit = {"theta": 0.0, "tx": 60.0, "ty": 40.0, "s": 1.05}

    def lidar(e, nn):
        X_, Z_ = (e - 60) / 1.05, (40 - nn) / 1.05; v = 250 + 1.05 * lawn(X_, Z_) + 0.04 * np.sin(1.3 * e) * np.cos(nn); return np.where(holes & (np.abs(X_) < 5) & (np.abs(Z_) < 3.5), np.nan, v)
    kinds = None if labels is None else np.where(inh, P.TR.KINDS.index("tree"), P.TR.KINDS.index(labels)).astype(np.uint8); was, P.NEW = P.NEW, ["terrace"] if word else []
    try:
        g, st = P.ground_under(rec, np.zeros(len(rec), np.uint8), own, np.c_[t, x, stood(x, z) + w + 1.4, z], 0.0, fit, lidar, near, **({"kinds": kinds} if word else {}))
    finally:
        P.NEW = was
    true, far = stood(X, Z) + w[K], rgn > 6.5; top = up(X, Z) > 0.55; off = lambda v: round(39.37 * float(np.percentile(np.abs(g - true)[v], 80)), 1); return off(far & inh), off(far & top & ~inh), P.ground_said(st), g  # noqa: E731


def main():
    # A TERRACE WITH A HEDGE ON IT (on trial, TUNE_NEW=terrace): the hedge stands on the terrace and not 2 ft under it; a deck stays a deck; the labels, where there are any, have the first word
    a, b, c, d_, e, f, h = terrace(word=False), terrace(), terrace(0.05), terrace(0.05, labels="grass"), terrace(labels="built"), terrace(word=False, holes=True), terrace(holes=True)
    print(f"a terrace 2 ft up, the ground under far points off by (80%, in; the hedge on it / beside the hedge): as it was {a[:2]}, asked whether it is a deck {b[:2]}; its edge a drop: {c[:2]}, and named grass {d_[:2]}; sloped but named built {e[:2]}; no lidar ground there {f[:2]}, asked {h[:2]}")
    assert min(a[:2]) > 18 and max(b[:2]) < 4 and min(c[:2]) > 18 and max(d_[:2]) < 4 and min(e[:2]) > 18 and f[0] > 20 and max(h[:2]) < 7, (a[:2], b[:2], c[:2], d_[:2], e[:2], f[:2], h[:2])
    assert "ON TRIAL, terrace" in b[2] and "terrace" not in a[2] and all(len(ln) < 890 for ln in b[2].split("\n"))
    was = {stay: deck(stay) for stay in (50.0, 85.0)}; P.NEW = ["terrace"]
    try:
        for stay, (off, _) in was.items():
            now = deck(stay)[0]; assert all(abs(x[1] - y[1]) < 0.3 for x, y in zip(off, now)), ("a deck with a pot on it is not as it was", stay, off, now)
    finally:
        P.NEW = []
    for stay in (50.0, 85.0):
        off, said = deck(stay)
        print(f"a deck stood on for {stay:.0f} s, far points' ground off by (80%, in, as written and now): from the lawn {off[0]}, from the deck {off[1]}, over the deck {off[2]}")
        assert all(b < 3 and a > 15 for a, b in off), off
        assert all(len(ln) < 600 and "THE GROUND UNDER" in ln for ln in said.split("\n")) and "CHECKED on" in said, said
    show = lambda q: "; ".join(f"{k} {v[0] * 100:.0f}% from {v[1]:.1f} to {v[2]:.1f} ft" for k, v in q.items())  # noqa: E731
    with tempfile.TemporaryDirectory() as tmp:
        def new(name, **kw):
            d = os.path.join(tmp, name); os.mkdir(d)
            return d, walk(d, **kw)
        lid, bad = os.path.join(tmp, "lidar.json"), os.path.join(tmp, "bad.json")
        d, fit = new("slope")
        lidar_file(lid, fit); lidar_file(bad, fit, wrong=True)
        b0, line0, k0 = run(d, clear=True)
        q0, shut0 = drawn(b0, fit), run.shut
        assert line0 == "" and right(q0["near"], top=(3.4, 5.6)), show(q0)
        assert not right(q0["uphill"]) and not right(q0["downhill"]), f"the fault is not in the made-up walk: {show(q0)}"
        print("as it was:        ", show(q0))
        b1, line1, _ = run(d, "--lidar", lid)
        q1, shut1 = drawn(b1, fit), run.shut
        print("with the ground:  ", show(q1)); print(line1)
        assert all(right(q1[k]) for k in SHRUBS), show(q1)
        assert right(q1["limb"], (9.4, 11.0), (13.0, 14.6)), q1["limb"]
        assert len(line1) < 900 and "the lidar's ground, set at the height" in line1 and "317" not in line1
        _, line_o, ko = run(d, "--lidar", lid, old="rooftop plantground", clear=True)
        assert ko == k0 and line_o == "", "turned back, the files are not what they were"
        # 3. the same walk as twin-onref.mjs leaves it: moved onto the map, whose ground each point carries kept beside it
        dm, _ = new("moved", moved=True)
        bm, linem, _ = run(dm, "--lidar", lid)
        qm = drawn(bm, fit)
        print("already on the map:", show(qm))
        assert all(right(qm[k]) for k in SHRUBS), show(qm)
        A, B = {tuple(v[:2]) for v in b1}, {tuple(v[:2]) for v in bm}
        assert len(A & B) >= 0.93 * len(A | B), f"{len(A & B)} of {len(A | B)} squares alike"
        r = np.fromfile(os.path.join(dm, "cloud-0000.bin"), "<f4").reshape(-1, 6)
        lb = np.fromfile(os.path.join(dm, "labels-0000.bin"), np.uint8).reshape(-1, 4)
        r = r[lb[:, 0] == 4][::9].copy(); r[:, 5] += 0.9; r.tofile(os.path.join(dm, "cloud-9000.bin")); np.tile(np.array([4, 200, 255, 0], np.uint8), (len(r), 1)).tofile(os.path.join(dm, "labels-9000.bin"))
        qc = drawn(run(dm, "--lidar", lid)[0], fit)
        assert all(right(qc[k]) for k in SHRUBS), "with the pictures' cells beside: " + show(qc)
        for x in ("cloud-9000.bin", "labels-9000.bin"):
            os.remove(os.path.join(dm, x))
        os.remove(os.path.join(dm, "ground-own.bin"))      # a walk moved with that file lost: its near looks alone say its ground
        ql = drawn(run(dm, "--lidar", lid)[0], fit)
        assert all(right(ql[k]) for k in ("uphill", "downhill")), show(ql)
        # 5. a lidar the walk does not lie on; and a file with no ground in it
        bb, lineb, _ = run(d, "--lidar", bad)
        assert "DOES NOT LIE ON THE LIDAR'S GROUND" in lineb, lineb
        assert right(drawn(bb, fit)["near"])
        j = json.load(open(lid)); j.pop("ground"); json.dump(j, open(lid + ".none", "w"))
        bn, linen, _ = run(d, "--lidar", lid + ".none")
        assert "no lidar ground was given" in linen and right(drawn(bn, fit)["near"])
        # 8. the step failing
        def broken(*_):
            raise ValueError("a place no log may show")
        whole, P.near_ground = P.near_ground, broken
        try:
            b8, line8, _ = run(d, "--lidar", lid)
        finally:
            P.near_ground = whole
        assert b8 == b0 and "LEFT AS THE PHONE WROTE IT" in line8 and "a place" not in line8, line8
        # 4. a flat lot: the crosshair's number is right, and the boxes stay as they were
        f, ffit = new("flat", slope=(0.0, 0.0))
        lidar_file(lid, ffit, slope=(0.0, 0.0))
        f0, shutf, f1 = run(f)[0], run.shut, run(f, "--lidar", lid)
        print(f"squares looked over and not seen open from the ground: {shut0} as it was, {shut1} with the ground, {shutf} on the flat lot")
        assert shut0 > 1.5 * shutf and abs(shut1 - shutf) < 0.1 * shutf
        s0, s1 = drawn(f0, ffit), drawn(f1[0], ffit)
        print("a flat lot:        as it was:", show(s0)); print("                   now:      ", show(s1))
        assert all(right(s0[k]) and right(s1[k]) for k in SHRUBS)
        A, B = {tuple(v[:2]) for v in f0}, {tuple(v[:2]) for v in f1[0]}
        assert len(A & B) >= 0.95 * len(A | B), f"{len(A & B)} of {len(A | B)} squares alike on a flat lot"
    print("plants: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
