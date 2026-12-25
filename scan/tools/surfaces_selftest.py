"""
A DRAWN WALK FOR surfaces.py (core session, 2026-11-27): a twin folder made from a scene of known shapes, run through
surfaces.py --ade --keep, and the kept squares checked. The scene, in the walk's own metres (y up, the walk's ground
at y = 0): a lawn, a paved strip down its west side with a 2 ft x 2 ft speck of grass in it, a 3 ft hole in the lawn
where nothing was seen, a deck's boards 0.6 m up, a pool in front of it (by its label alone), and a wall. Two pictures look at the deck and the wall.

    python scan/tools/surfaces_selftest.py
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import zlib

import numpy as np

FT = 3.28084
HERE = os.path.dirname(os.path.abspath(__file__))


def persp(fov_y=np.radians(60), aspect=72 / 128, n=0.1, f=50.0):
    t = 1 / np.tan(fov_y / 2)
    return np.array([[t / aspect, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])


def look_at(eye, target):
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    fwd = target - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = right, up, -fwd, eye
    return M    # camera to session


DECK = (2.0, 4.5, -7.0, -4.0, 0.6)     # x0, x1, z0, z1, height
SHED = (-4.5, -2.5, -8.0, -6.5)        # x0, x1, z0, z1: a shed 2 m tall, only the walk's kept points on its walls
WALL_Z = -10.0
POOL = (2.0, 4.0, -3.9, -2.9)          # x0, x1, z0, z1: ground the yard labeller calls pool (2026-11-28), in front of the deck


def scene_hit(o, d):
    """The nearest of: the deck's top, the wall (z = WALL_Z, 0-3 m up), the ground. -> (t, what) what: 0 ground, 1 deck, 2 wall."""
    best, what = np.inf, -1
    if d[1] < 0:
        t = -o[1] / d[1]; best, what = t, 0
        t = (DECK[4] - o[1]) / d[1]; p = o + t * d
        if 0 < t < best and DECK[0] <= p[0] <= DECK[1] and DECK[2] <= p[2] <= DECK[3]:
            best, what = t, 1
    if d[2] < 0:
        t = (WALL_Z - o[2]) / d[2]; p = o + t * d
        if 0 < t < best and 0 <= p[1] <= 3 and -6 <= p[0] <= 6:
            best, what = t, 2
    return best, what


def make(d):
    rng = np.random.default_rng(3)
    # the walk's kept points: the ground every 0.1 m over x -6..6, z -12..0; paving x < -3; the speck of grass at
    # x -5.2..-4.6, z -6.0..-5.4; nothing in the hole x 0..0.9, z -3..-2.1; the wall's face (the phone's "building")
    xs, zs = np.meshgrid(np.arange(-6, 6, 0.1) + 0.05, np.arange(-12, 0, 0.1) + 0.05)
    xs, zs = xs.ravel(), zs.ravel()
    hole = (xs >= 0) & (xs <= 0.9) & (zs >= -3) & (zs <= -2.1)
    under_deck = (xs >= DECK[0]) & (xs <= DECK[1]) & (zs >= DECK[2]) & (zs <= DECK[3])
    in_shed = (xs >= SHED[0]) & (xs <= SHED[1]) & (zs >= SHED[2]) & (zs <= SHED[3])
    keep = ~hole & ~under_deck & ~in_shed & (zs > WALL_Z)
    xs, zs = xs[keep], zs[keep]
    speck = (xs >= -5.2) & (xs <= -4.6) & (zs >= -6.0) & (zs <= -5.4)
    lab = np.where((xs < -3) & ~speck, 6, 7).astype(np.uint8)          # sidewalk 5 + 1, terrain 6 + 1
    wx = rng.uniform(-6, 0, 3000); wy = rng.uniform(0.4, 2.8, 3000)   # the phone labelled only the wall's west half
    # a tree's trunk in the lawn the phone called "building" (one source: the walk's kept points), 0.3 m across, 0.4-2.5 m up
    tx_ = -1.0 + rng.uniform(-0.15, 0.15, 400); tz_ = -7.5 + rng.uniform(-0.15, 0.15, 400); ty_ = rng.uniform(0.4, 2.5, 400)
    wx, wy = np.r_[wx, tx_], np.r_[wy, ty_]
    wz = np.r_[np.full(3000, WALL_Z + 0.02), tz_]
    # the shed's four walls, 0.2-2.0 m up, a point every 5 cm along them
    sx_, sz_ = [], []
    for t_ in np.arange(0, 1, 0.025):
        for (ax, az, bx, bz) in ((SHED[0], SHED[2], SHED[1], SHED[2]), (SHED[1], SHED[2], SHED[1], SHED[3]), (SHED[1], SHED[3], SHED[0], SHED[3]), (SHED[0], SHED[3], SHED[0], SHED[2])):
            sx_.append(ax + t_ * (bx - ax)); sz_.append(az + t_ * (bz - az))
    sx_, sz_ = np.repeat(sx_, 10), np.repeat(sz_, 10)
    sy_ = np.tile(np.linspace(0.2, 2.0, 10), len(sx_) // 10)
    wx, wy, wz = np.r_[wx, sx_], np.r_[wy, sy_], np.r_[wz, sz_]
    t = np.arange(len(xs) + len(wx), dtype=np.float32) * 0.01
    recs = np.zeros((len(xs) + len(wx), 6), np.float32)
    recs[:, 0] = t
    recs[:len(xs), 2], recs[:len(xs), 3], recs[:len(xs), 4] = xs, 0.0, zs
    recs[len(xs):, 2], recs[len(xs):, 3], recs[len(xs):, 4] = wx, wy, wz
    recs[:, 5] = 0.0
    labs = np.zeros((len(recs), 4), np.uint8)
    labs[:len(xs), 0] = lab
    labs[len(xs):, 0] = 3                                              # building 2 + 1
    recs.tofile(os.path.join(d, "cloud-0.bin")); labs.tofile(os.path.join(d, "labels-0.bin"))
    # pictures from the lawn at the deck and the wall
    nx, ny = 72, 128
    P = persp()
    keys, track, yard = [], [], {}
    # (since the rule wants two sources for a built square and a picture's built cells only within 5 m: two looks at the
    # deck, and five along the wall from 4.5 m)
    views = [([1.0, 1.5, -2.5], [3.2, 0.3, -5.5]), ([5.5, 1.5, -3.0], [3.2, 0.3, -5.5])]
    views += [([x0, 1.5, -5.5], [x0, 1.2, WALL_Z]) for x0 in (-4.0, -2.0, 0.0, 2.0, 4.0)]
    views += [([3.0, 1.5, -0.8], [3.0, 0.0, -3.4]), ([0.6, 1.5, -1.6], [3.0, 0.0, -3.4])]   # two looks at the pool (a pool square wants two sources too)
    for i, (eye, tgt) in enumerate(views):
        C = look_at(eye, tgt)
        name = f"key-{i:04d}.jpg"
        keys.append({"name": name, "t": 1.0 + i, "view": C.T.ravel().tolist(), "proj": P.T.ravel().tolist()})
        track.append([1.0 + i, 0, *eye, 0, 0, 0, 0, 0])
        Pi = np.linalg.inv(P)
        yi = np.zeros(nx * ny, np.uint8)
        dist = np.zeros(nx * ny); conf = np.zeros(nx * ny); sem = np.zeros(nx * ny, np.uint8); ade = np.zeros(nx * ny, np.uint8)
        for jj in range(ny):
            for ii in range(nx):
                u, v = 2 * (ii + 0.5) / nx - 1, 1 - 2 * (jj + 0.5) / ny
                a4 = Pi @ [u, v, -1, 1]; b4 = Pi @ [u, v, 1, 1]
                dc = b4[:3] / b4[3] - a4[:3] / a4[3]
                dw = C[:3, :3] @ dc; dw /= np.linalg.norm(dw)
                tt, what = scene_hit(np.asarray(eye, float), dw)
                k = jj * nx + ii
                if what < 0 or tt > 12:
                    continue
                dist[k], conf[k] = tt, 1.0
                sem[k] = (6, 7, 2)[what]          # terrain, structure, building
                ade[k] = (1, 8, 8)[what]          # turf, and the deck's boards labelled "wall" like the wall (the owner's deck, 2026-11-27): the shape must tell them apart
                hp = np.asarray(eye, float) + tt * dw
                if what == 0 and POOL[0] <= hp[0] <= POOL[1] and POOL[2] <= hp[2] <= POOL[3]:
                    ade[k] = 11                   # a pool (the yard labeller's own kind)
                yi[k] = (17, 9, 1)[what]          # the yard labeller: lawn, deck, house (yard_labels.THINGS, 1-based)
        r = np.concatenate([[nx, ny], np.round(dist * 1000), np.round(conf * 255)]).astype("<u2")
        r.tofile(os.path.join(d, name.replace(".jpg", ".rdepth")))
        hdr = np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8)
        np.concatenate([hdr, sem, np.full(nx * ny, 255, np.uint8)]).tofile(os.path.join(d, name.replace(".jpg", ".sem")))
        np.concatenate([hdr, ade]).tofile(os.path.join(d, name.replace(".jpg", ".ade")))
        yard[name] = yi.reshape(ny, nx)
    json.dump(keys, open(os.path.join(d, "keys-0.json"), "w"))
    nm_ = sorted(yard)
    np.savez_compressed(os.path.join(d, "yard-labels.npz"), version=1, pics=json.dumps(nm_), things="[]", idx=np.stack([yard[n] for n in nm_]), conf=np.stack([yard[n] for n in nm_]))
    # ARCore's surfaces: the whole wall; a fence along the east side (no building seen along it); the deck's boards
    wall = [-6, 0, WALL_Z, 6, 0, WALL_Z, 6, 2.8, WALL_Z, -6, 2.8, WALL_Z]
    fence = [5.8, 0, -9, 5.8, 0, -2, 5.8, 1.2, -2, 5.8, 1.2, -9]
    deck = [DECK[0], DECK[4], DECK[2], DECK[1], DECK[4], DECK[2], DECK[1], DECK[4], DECK[3], DECK[0], DECK[4], DECK[3]]
    # and a ceiling ARCore placed over the lawn outside the house (2026-11-28: a drifting walk's soffit), 2.6 m up
    ceil = [0.5, 2.6, -9.0, 2.0, 2.6, -9.0, 2.0, 2.6, -7.8, 0.5, 2.6, -7.8]
    # and the soffit under the house's eave, between the wall and the roof's edge, 2.4 m up (2026-11-29, the owner: "we
    # do want to map where the eaves are, and the walls")
    eave = [-4.0, 2.4, WALL_Z + 0.05, -1.0, 2.4, WALL_Z + 0.05, -1.0, 2.4, WALL_Z + 0.58, -4.0, 2.4, WALL_Z + 0.58]
    json.dump({"v": 1, "planes": [[1, 2, 0, wall], [2, 2, 0, fence], [3, 0, 0, deck], [4, 1, 0, ceil], [5, 1, 0, eave]]}, open(os.path.join(d, "planes.json"), "w"))
    np.array(track, np.float32).tofile(os.path.join(d, "track-0.bin"))
    json.dump({"ok": True, "T": {"theta": 0, "tx": 0, "ty": 0, "s": 1}, "n": 3, "worstM": 0.1}, open(os.path.join(d, "fit.json"), "w"))


def lidar_file(path):
    """The lidar's shapes for the scene (lidar-built.mjs's file): the house behind the wall, its roof's edge 2 ft out
    over the lawn (the lidar sees the eaves, not the wall), and the deck as a low structure."""
    c = 0.3048
    i0, j0, w, h = -30, -10, 60, 60
    k = np.zeros((h, w), np.uint8); t = np.zeros((h, w), np.uint8)
    for r in range(h):
        for q in range(w):
            x, n = (i0 + q + 0.5) * c, (j0 + r + 0.5) * c          # n = -z
            if -6 <= x <= 6 and n >= -WALL_Z - 0.6:
                k[r, q], t[r, q] = 1, 60
            if DECK[0] <= x <= DECK[1] and -DECK[3] <= n <= -DECK[2]:
                k[r, q], t[r, q] = 4, 6
            if SHED[0] <= x <= SHED[1] and -SHED[3] <= n <= -SHED[2]:
                k[r, q], t[r, q] = 4, 20
    enc = lambda a: base64.b64encode(zlib.compress(a.tobytes(), 9)).decode()
    json.dump({"v": 1, "cellM": c, "i0": i0, "j0": j0, "w": w, "h": h, "enc": "zlib+base64", "kinds": enc(k), "tops": enc(t)}, open(path, "w"))


def noise_check():
    # NOISE OFF A WALL (dense_only, 2026-11-29): a dense wall line, a few cells floating 3 ft off it, and a lone faint
    # wall far from any other: the floating cells go, the lone wall stays (it has no denser wall near it)
    sys.path.insert(0, HERE)
    import surfaces as SF
    n = np.zeros((40, 20)); n[5, 2:18] = 200; n[8, 4:9] = 3; n[30, 5:9] = 4
    m = n > 0
    k = SF.dense_only(m, n, SF.WALL_SHARE, 4)
    assert k[5, 2:18].all() and not k[8, 4:9].any() and k[30, 5:9].all(), "noise off a wall left out, a lone faint wall kept"
    assert SF.wmedian(np.array([0.0, 3.0, 0.1, 3.2]), np.array([200.0, 3.0, 180.0, 2.0])) <= 0.1, "the dense wall's offset, not the noise's"
    print("surfaces selftest, noise off a wall: ok")
    # THE WALLS, POINT BY POINT (wall_study, 2026-11-29): an L of walls, each walk's own cells 2 in thick across, one walk
    # put 2 in east and 4 in north of the others, 3% of the cells floating a foot or more in front, filled by the
    # smoothed depth: its shift found, the walks' middles apart, the floating counted and all in front
    r = np.random.default_rng(3)
    def walk(sh, n=20000):
        h = n // 2
        e1 = r.uniform(0, 12, h); n1 = 5.0 + r.normal(0, 0.02, h); n2 = r.uniform(6, 18, h); e2 = r.normal(0, 0.02, h)
        k = int(h * 0.03); n1[:k] -= r.uniform(0.4, 1.0, k); e2[:k] -= r.uniform(0.4, 1.0, k)
        F = np.zeros(n, bool); F[:k] = True; F[h:h + k] = True
        return (np.r_[e1, e2] + sh[0], np.r_[n1, n2] + sh[1], r.uniform(1, 8, n), F, np.r_[e1, np.full(h, -3.0)], np.r_[np.full(h, 1.0), n2], r.integers(0, 40, n), r.uniform(0.5, 2.5, n))
    o = SF.wall_study([walk((0, 0)), walk((0.0508, 0.1016)), walk((0, 0))], quiet=True)
    e_, n_ = o["shifts"][1][:2]
    assert abs(e_ - 2) < 0.5 and abs(n_ - 4) < 0.5 and o["shifts"][1][4], f"the misplaced walk's shift found ({e_:.1f}, {n_:.1f} in)"
    assert 1.5 < o["own"] < 3 and o["apart"] > 1.5 and o["back"] == 0 and o["front"] > 1500 and o["fillFloating"] > 0.95 and o["fillNear"] < 0.05, o
    assert 1.5 < o["low"] < 3 and 1.5 < o["high"] < 3 and abs(o["highOut"]) < 0.5, (o["low"], o["high"], o["highOut"])
    assert 1.5 < o["picture"] < 3 and o["fix"]["moved"] < o["all"] - 0.5 and o["fix"]["moved"] < 3.5, (o["picture"], o["all"], o["fix"])
    print("surfaces selftest, the walls point by point: ok")
    # THE WEAKER DEPTH UNTIL BETTER IS SEEN (better_depth, the owner 2026-11-29): a wall seen near and raw by one walk and
    # far and filled by another, 1 ft off it; a second wall seen only far: the far cells by the near wall left out, the
    # far wall kept whole; the ground and the cells the map did not use untouched
    def cw(e, n, h, used, q):
        return {"e": np.asarray(e, float), "n": np.asarray(n, float), "h": np.asarray(h, float), "used": np.asarray(used, np.uint8),
                "q": np.asarray(q, np.uint8), "kind": np.zeros(len(e), np.uint8), "rgb": np.zeros((len(e), 3), np.uint8)}
    a = np.linspace(0, 6, 400)
    near = cw(a, np.full(400, 2.0), np.full(400, 1.0), np.full(400, 2), np.full(400, 2))
    far = cw(np.r_[a, a + 20, a], np.r_[np.full(400, 2.3), np.full(400, 2.0), np.full(400, 2.3)], np.full(1200, 1.0),
             np.r_[np.full(800, 2), np.full(400, 1)], np.zeros(1200))
    far["h"][800:] = 0.0
    loose = cw(a, np.full(400, 2.2), np.full(400, 1.0), np.zeros(400), np.zeros(400))
    bd = SF.better_depth([near, far, loose])
    kf = bd["keep"][1]
    assert len(bd["keep"][0]) == 400 and len(bd["keep"][2]) == 400, "the better cells and the unused ones all kept"
    assert not (kf < 400).any() and (kf >= 400).sum() == 800, f"the far wall's cells by the near wall out, the far-only wall and the ground in ({len(kf)})"
    assert bd["dropped"] == [0, 400] and bd["kept"][1] == [400, 0, 400], bd["kept"]
    print("surfaces selftest, the weaker depth until better is seen: ok")
    # THE GROUND'S RISE AND FALL (terrain_of, the owner 2026-11-29: "the 5-6 feet of elevation change between my front and
    # back yard is not visible at all"): two walks on ground rising 0.15 m a metre northward, their sessions 1.5 m apart
    # in height, one seeing only the south half: the walks set on one another and the slope kept
    r = np.random.default_rng(5)
    def gw_(n_lo, n_hi, base, k=6000):
        e = r.uniform(0, 12, k); n = r.uniform(n_lo, n_hi, k)
        return {"e": e, "n": n, "h": np.zeros(k), "used": np.ones(k, np.uint8), "gy": base + 0.15 * n + r.normal(0, 0.01, k)}
    tw = [gw_(0, 12, 1.0), gw_(0, 6, -0.5)]
    G, off, said, _have, _spread = SF.terrain_of(tw, 0, 0, 40, 40)
    assert abs((off[1] - off[0]) + 1.5) < 0.02, off
    rise = G[30:36, 5:35].mean() - G[3:9, 5:35].mean()
    assert abs(rise - 0.15 * 27 * SF.CELL) < 0.05, f"the slope kept ({rise:.2f} m)"
    assert "THE GROUND'S RISE AND FALL" in said and "80% within" in said, said
    print("surfaces selftest, the ground's rise and fall: ok")
    # A PART NOTHING TIED TO THE OTHER WALKS (docs/TWIN-TUNING.md 6.30): walk 1 sees the north half again after a jump, 1.8 m too high; walk 2 saw it all
    def lw_(n_lo, n_hi, base, st, loose, k=6000):
        e = r.uniform(0, 12, k); n = r.uniform(n_lo, n_hi, k); return e, n, base + 0.15 * n + r.normal(0, 0.01, k), np.full(k, st), np.full(k, loose)
    A_, B_ = lw_(0, 6, 1.0, 0, False), lw_(6, 12, 2.8, 5, True); two = lw_(0, 12, -0.5, 0, False)
    w1 = {"looks": tuple(np.concatenate([x, y]) for x, y in zip(A_, B_))}; lone = {"looks": two}
    rise_ = lambda G: G[30:36, 5:35].mean() - G[3:9, 5:35].mean()  # noqa: E731
    G, off, said, _h, spread = SF.terrain_of([w1, lone], 0, 0, 40, 40, mode="looks"); assert abs(rise_(G) - 0.15 * 27 * SF.CELL) < 0.05 and "walk 1's parts nothing tied" in said and len(off) == 3, (rise_(G), said)
    out_ = {}; SF.terrain_of([w1, lone], 0, 0, 40, 40, mode="looks", out=out_); assert sorted(out_["per"]) == [0, 1] and out_["loose"][0].any() and not out_["loose"][0].all() and 1 not in out_["loose"], "the passes themselves stay the walk's, marked"
    os.environ["TUNE_OLD"] = "groundparts"; G2 = SF.terrain_of([w1], 0, 0, 40, 40, mode="looks")[0]; del os.environ["TUNE_OLD"]; assert abs(rise_(G2) - 0.15 * 27 * SF.CELL - 1.8) < 0.05, "one height for both: the step stands"
    pic = np.r_[np.zeros(6000, int), np.ones(6000, int)]; f3 = tuple(np.concatenate([x, y]) for x, y in zip(A_[:3], B_[:3])); w3 = {"fit": f3 + (f3[2], f3[2], f3[2], pic), "loose_pics": np.array([1])}; f4 = two[:3] + (two[2], two[2], two[2], np.zeros(6000, int))
    G = SF.terrain_of([w3, {"fit": f4}], 0, 0, 40, 40, mode="looks")[0]; assert abs(rise_(G) - 0.15 * 27 * SF.CELL) < 0.05, "the same by the pictures' fitted ground"
    w5 = gw_(0, 6, 1.0); x5 = gw_(6, 12, 2.8); w5 = {k: np.r_[w5[k], x5[k]] for k in w5}; w5["pic"], w5["loose_pics"] = pic, np.array([1])
    G, off, said, _h, _s = SF.terrain_of([w5, gw_(0, 12, -0.5)], 0, 0, 40, 40, mode="cell"); assert abs(rise_(G) - 0.15 * 27 * SF.CELL) < 0.05 and len(off) == 3, "and by the ground's own cells"
    print("surfaces selftest, a part nothing tied to the other walks: ok")
    # THE DEPTH THAT LOOKED THROUGH A WALL (occluded, docs/SCAN-PLAN.md 133): a camera 5 m from a wall seen near and raw;
    # weaker cells 3 m behind it (the owner's lines in the house) left out; weaker cells in front of it, and the far end
    # of a side wall seen along it, kept
    r = np.random.default_rng(6)
    def pl_(k, x, y, z):
        return np.c_[x(k), y(k), z(k)]
    wall = pl_(20000, lambda k: np.full(k, 5.0) + r.normal(0, 0.02, k), lambda k: r.uniform(0, 3, k), lambda k: r.uniform(-2.5, 1.5, k))
    side = pl_(4000, lambda k: r.uniform(1, 4.5, k), lambda k: r.uniform(0, 3, k), lambda k: np.full(k, 3.0))
    behind = pl_(3000, lambda k: r.uniform(7, 9, k), lambda k: r.uniform(0.3, 2.5, k), lambda k: r.uniform(-2, 1, k))
    front = pl_(3000, lambda k: r.uniform(1.5, 3.5, k), lambda k: r.uniform(0.3, 2.5, k), lambda k: r.uniform(-2, 2, k))
    sfar = pl_(3000, lambda k: r.uniform(4.6, 7.5, k), lambda k: r.uniform(0.5, 2.5, k), lambda k: np.full(k, 3.0))
    P = np.r_[wall, side, behind, front, sfar]
    q = np.r_[np.full(24000, 2), np.zeros(6000), np.ones(3000)].astype(np.uint8)
    us = np.full(len(P), 2, np.uint8)
    oc = SF.occluded(P, np.tile([0.0, 1.5, 0.0], (len(P), 1)), q, us)
    assert not oc[:24000].any(), "the best depth is never left out"
    assert oc[24000:27000].mean() > 0.95, f"behind the wall left out ({oc[24000:27000].mean():.2f})"
    assert oc[27000:30000].mean() < 0.01, f"in front of it kept ({oc[27000:30000].mean():.2f})"
    assert oc[30000:].mean() < 0.1, f"the side wall's far end kept ({oc[30000:].mean():.2f})"
    # THE PICTURES SET ONTO THEIR WALK'S AGREED WALL (cloud_study.register_pictures): an L of walls, 60 pictures each put
    # off by its own drift (up to 8 in, slowly changing); the walls thinner after, on tiles not fitted on
    import cloud_study as CS
    r = np.random.default_rng(7)
    k = 60000
    pic = np.sort(r.integers(0, 60, k))
    drift = np.c_[0.2 * np.sin(np.arange(60) / 9.0), 0.2 * np.cos(np.arange(60) / 7.0)]
    side = r.random(k) < 0.5
    t = r.uniform(0, 12, k)
    x = np.where(side, t, 0.0) + r.normal(0, 0.03, k); z = np.where(side, 0.0, t) + r.normal(0, 0.03, k)
    x += drift[pic, 0]; z += drift[pic, 1]
    sx, sz, rs = CS.register_pictures(x, z, np.full(k, 1.5), np.full(k, 8, np.uint8), pic)
    assert rs is not None and rs["after"] < 0.6 * rs["before"] and rs["apartAfter"] < 0.5 * rs["apartBefore"], rs
    print(f"surfaces selftest, the pictures set onto their wall: ok (a wall {rs['before'] * 39.37:.1f} in thick before, {rs['after'] * 39.37:.1f} in after, on tiles not fitted on)")
    # THE SKY SEEN THROUGH (cloud_study.sky_counts): three pictures' rays up at 45 degrees cross the blocks along them
    # and nothing else; a block is counted once a ray
    dd = np.tile(np.array([[0.7071, 0.7071, 0.0]]), (50, 1))
    g = CS.sky_counts([(np.array([0.0, 1.5, 0.0]), dd)] * 3, np.array([-1.0, 0.0, -1.0]), np.array([40, 40, 8]), 0.3048, reach=10.0)
    on = g[tuple(np.floor((np.array([5.0, 6.5, 0.0]) - [-1.0, 0.0, -1.0]) / 0.3048).astype(int))]
    off = g[tuple(np.floor((np.array([5.0, 1.0, 0.0]) - [-1.0, 0.0, -1.0]) / 0.3048).astype(int))]
    assert on == 150 and off == 0, (on, off)
    # THE CROWNS CARVED BY THE WALK'S SKY (cloud_study.carve_crowns), two made-up trees, forty pictures round each:
    # the lidar says a crown 8 m tall over x 10-16 m but its east half is gone; and a crown the lidar has over x 10-12.5
    # m that has grown out to 14 m since. Each picture sees tree where the tree stands and sky past it.
    def crown_case(lidar_x, real_x, sky_x, use):
        rg = np.random.default_rng(11)
        Lc = {"i0": 0, "j0": -50, "cell": 0.3048, "tops": np.zeros((100, 100)), "vtops": np.zeros((100, 100))}
        cx_ = (np.arange(100) + 0.5) * 0.3048; cn_ = (np.arange(100) - 50 + 0.5) * 0.3048
        Lc["vtops"][np.ix_((np.abs(cn_) < 2.0), (cx_ > lidar_x[0]) & (cx_ < lidar_x[1]))] = 8.0
        real_ = lambda p_: (p_[..., 0] > real_x[0]) & (p_[..., 0] < real_x[1]) & (np.abs(p_[..., 2]) < 2) & (p_[..., 1] > 3) & (p_[..., 1] < 8)  # noqa: E731
        Cs, Ds, Ks, Ps = [], [], [], []
        for pi_ in range(40):
            a_ = 2 * np.pi * pi_ / 40
            cam = np.array([13 + 9 * np.cos(a_), 1.5, 9 * np.sin(a_)])
            for code_, lo_, hi_ in ((2, [real_x[0] + 0.2, 3.5, -1.8], [real_x[1] - 0.2, 7.8, 1.8]), (0, [sky_x[0], 3.5, -1.8], [sky_x[1], 7.8, 1.8])):
                tg = rg.uniform(lo_, hi_, (60, 3))
                d_ = tg - cam; d_ /= np.linalg.norm(d_, axis=1, keepdims=True)
                if code_ == 0:       # a sky line cannot pass through the tree that stands
                    ss_ = np.arange(0.5, 40, 0.2)
                    d_ = d_[~real_(cam[None, None, :] + d_[:, None, :] * ss_[None, :, None]).any(1)]
                Cs.append(np.repeat(cam[None, :], len(d_), 0)); Ds.append(d_); Ks.append(np.full(len(d_), code_, np.uint8)); Ps.append(np.full(len(d_), pi_))
        C_, D_, K_, P_ = (np.concatenate(v_) for v_ in (Cs, Ds, Ks, Ps))
        cr = CS.carve_crowns(C_, D_, K_, P_, (-5.0, -30.0, 1.0, np.zeros((60, 60))), lambda x_, z_: (x_, -z_), Lc, room_use=use)
        pc = lambda a__: a__[0] / max(1, a__[1])  # noqa: E731
        return cr, pc(cr["said"]["lidarMeets"]["sky"]), pc(cr["said"]["rooms"][use]["sky"]), pc(cr["said"]["rooms"][use]["tree"]), (K_ == 2).sum()
    cr, sky_l, sky_c, tree_c, nt = crown_case((10, 16), (10, 13), (13.3, 15.8), "lidar")
    assert sky_l > 0.8 and sky_c < 0.5 * sky_l and tree_c > 0.8, (sky_l, sky_c, tree_c, cr["said"])
    assert len(cr["pos"]) > 0.8 * nt and np.mean(cr["pos"][:, 0] < 13.6) > 0.9, (len(cr["pos"]), np.mean(cr["pos"][:, 0] < 13.6))
    print(f"surfaces selftest, the crowns carved by the sky: ok (the sky lines meeting the crown {100 * sky_l:.0f}% by the lidar, {100 * sky_c:.0f}% carved; the tree lines {100 * tree_c:.0f}%)")
    cr, sky_l, sky_c, tree_c, nt = crown_case((10, 12.5), (10, 14), (14.4, 16), "grown-depth")
    tl = cr["said"]["lidarMeets"]["tree"]; tree_l = tl[0] / max(1, tl[1])
    xs = cr["pos"][:, 0]
    assert tree_c > 0.9 and np.mean(xs > 12.8) > 0.25 and np.mean(xs < 14.6) > 0.9 and cr["said"]["beyond"]["under 6 ft out"] > 0, (tree_l, tree_c, np.mean(xs > 12.8), cr["said"])
    print(f"surfaces selftest, a crown grown past the lidar: ok (the tree lines meeting the lidar's crown {100 * tree_l:.0f}%, the grown room's carved {100 * tree_c:.0f}%; "
          f"{100 * np.mean(xs > 12.8):.0f}% of the tree points past the lidar's edge, {cr['said']['beyond']['under 6 ft out']:,} blocks under 6 ft out)")
    # THE TREES FROM THE WALK ALONE (cloud_study.walk_trees): no lidar crown at all; a tree x 10-14 m, 3-8 m up, seen by
    # pictures all round it and then by pictures from one side only; tree pixels, sky past it and grass before and
    # round it. Its tree points are put inside it, and the air before it (no sky seen there) is not taken.
    def wt_case(arc):
        rg = np.random.default_rng(5)
        Lw = {"i0": 0, "j0": -50, "cell": 0.3048, "tops": np.zeros((100, 100)), "vtops": np.zeros((100, 100))}
        real_ = lambda p_: (p_[..., 0] > 10) & (p_[..., 0] < 14) & (np.abs(p_[..., 2]) < 2) & (p_[..., 1] > 3) & (p_[..., 1] < 8)  # noqa: E731
        Cs, Ds, Ks, Ps = [], [], [], []
        for pi_ in range(40):
            a_ = arc[0] + (arc[1] - arc[0]) * pi_ / 39
            cam = np.array([12 + 10 * np.cos(a_), 1.5, 10 * np.sin(a_)])
            for code_, lo_, hi_ in ((2, [10.2, 3.2, -1.8], [13.8, 7.8, 1.8]), (0, [6, 9, -8], [18, 14, 8]), (4, [0, 0.0, -14], [24, 0.0, 14])):
                tg = rg.uniform(lo_, hi_, (80, 3))
                d_ = tg - cam; d_ /= np.linalg.norm(d_, axis=1, keepdims=True)
                if code_ != 2:   # a sky or grass line cannot pass through the tree
                    ss_ = np.arange(0.5, 40, 0.2)
                    d_ = d_[~real_(cam[None, None, :] + d_[:, None, :] * ss_[None, :, None]).any(1)]
                Cs.append(np.repeat(cam[None, :], len(d_), 0)); Ds.append(d_); Ks.append(np.full(len(d_), code_, np.uint8)); Ps.append(np.full(len(d_), pi_))
        C_, D_, K_, P_ = (np.concatenate(v_) for v_ in (Cs, Ds, Ks, Ps))
        nr_ = rg.uniform([10.2, 3.2, -1.8], [13.8, 7.8, 1.8], (400, 3))
        wt = CS.walk_trees(C_, D_, K_, P_, (-5.0, -30.0, 1.0, np.zeros((60, 60))), lambda x_, z_: (x_, -z_), Lw, near=(nr_, np.arange(400)))
        ps = wt["pos"]
        inside = np.mean((ps[:, 0] > 9.4) & (ps[:, 0] < 14.6) & (np.abs(ps[:, 2]) < 2.6) & (ps[:, 1] > 2.4) & (ps[:, 1] < 8.6))
        return wt, inside
    wt, inside = wt_case((0, 2 * np.pi))
    r_ = wt["said"]["rules"]["+spread"]
    assert inside > 0.85 and r_["tree"][0] > 0.7 * r_["tree"][1] and r_["sky"][0] < 0.1 * r_["sky"][1] and r_["ground"][0] < 0.1 * max(1, r_["ground"][1]) and r_["near"][0] > 0.7 * r_["near"][1], (inside, r_)
    wt1, inside1 = wt_case((2 * np.pi / 3, 4 * np.pi / 3))
    assert inside1 > 0.7, (inside1, wt1["said"])
    print(f"surfaces selftest, the trees from the walk alone: ok ({100 * inside:.0f}% of the tree points inside the tree seen all round, {100 * inside1:.0f}% seen from one side; "
          f"held out, the near tree cells held {100 * r_['near'][0] / max(1, r_['near'][1]):.0f}%)")
    # A LAWN RINGED BY TREES (walk_trees' anchor, SCAN-PLAN 149): 48 pictures from a circle of 6 m look at trees standing
    # in a ring 15 m out, 2-12 m up, the sky seen only over them. Their tree lines cross all over the air above the lawn
    # and nothing sees it empty, so without the anchor nearly every point is put over the lawn's middle. The phone's own
    # depth touched the ring's trees low down; grown only from there, none is.
    def ring_case(anchor):
        rg = np.random.default_rng(9)
        Lw = {"i0": -100, "j0": -100, "cell": 0.3048, "tops": np.zeros((200, 200)), "vtops": np.zeros((200, 200))}
        Cs, Ds, Ks, Ps = [], [], [], []
        for pi_ in range(48):
            a_ = 2 * np.pi * pi_ / 48
            cam = np.array([6 * np.cos(a_), 1.5, 6 * np.sin(a_)])
            b_ = rg.uniform(0, 2 * np.pi, 240)
            for code_, tg in ((2, np.c_[15 * np.cos(b_[:160]), rg.uniform(2.0, 12.0, 160), 15 * np.sin(b_[:160])]),
                              (0, np.c_[15 * np.cos(b_[:80]), rg.uniform(22.0, 34.0, 80), 15 * np.sin(b_[:80])]),
                              (4, np.c_[rg.uniform(-14, 14, 80), np.zeros(80), rg.uniform(-14, 14, 80)])):
                d_ = tg - cam; d_ /= np.linalg.norm(d_, axis=1, keepdims=True)
                Cs.append(np.repeat(cam[None, :], len(d_), 0)); Ds.append(d_); Ks.append(np.full(len(d_), code_, np.uint8)); Ps.append(np.full(len(d_), pi_))
        C_, D_, K_, P_ = (np.concatenate(v_) for v_ in (Cs, Ds, Ks, Ps))
        bn_ = rg.uniform(0, 2 * np.pi, 600); rr_ = rg.uniform(14.2, 15.8, 600)
        nr_ = np.c_[rr_ * np.cos(bn_), rg.uniform(1.0, 3.5, 600), rr_ * np.sin(bn_)]
        ps = CS.walk_trees(C_, D_, K_, P_, (-30.0, -30.0, 1.0, np.zeros((60, 60))), lambda x_, z_: (x_, -z_), Lw, anchor=anchor, near=(nr_, rg.integers(0, 48, 600)))["pos"]
        return len(ps), int((np.hypot(ps[:, 0], ps[:, 2]) < 9).sum())
    (n0_, mid0_), (n2_, mid2_) = ring_case(0), ring_case(2)
    assert mid0_ > 0.8 * n0_ and n2_ > 1000 and mid2_ == 0, (n0_, mid0_, n2_, mid2_)
    print(f"surfaces selftest, a lawn ringed by trees: ok (without the anchor {mid0_:,} of {n0_:,} tree points over the lawn's middle; grown from where the depth touched a tree, {mid2_} of {n2_:,})")
    # A CELL'S OWN SIGNALS (cloud_study.cell_signals): a made-up picture, sky over far trees (no depth) over a deck's roof
    # at 5 m; the three rows of tree just over the roof carry the roof's depth, as the owner saw ("tree was visible
    # behind the covered deck... the trees about 30 feet further away got closer depth points attached"); a shrub at 3 m
    # with its own depth all through stands beside
    Dg_ = np.zeros((128, 72)); Gg_ = np.zeros((128, 72), int); Vg_ = np.zeros((128, 72), bool)
    Gg_[:30] = 4; Gg_[30:70] = 3; Gg_[70:] = 2; Dg_[70:] = 5.0; Vg_[70:] = True
    Dg_[67:70] = 5.1; Vg_[67:70] = True
    Gg_[90:, :20] = 3; Dg_[90:, :20] = 3.0
    Sg_ = CS.cell_signals(Dg_, Vg_, Gg_); ix_ = CS.SIG.index
    assert Sg_[68, 40, ix_("borrow")] <= 10 and Sg_[68, 40, ix_("from")] == 2 and Sg_[68, 40, ix_("ownv")] < 125, "the tree over the roof carries the roof's depth, and most of its own kind has none"
    assert Sg_[110, 5, ix_("borrow")] == 255 and Sg_[110, 5, ix_("ownv")] == 250, "the shrub's own depth is its own"
    assert Sg_[110, 19, ix_("borrow")] > 80, "the shrub's edge is not at the roof's depth"
    print("surfaces selftest, a cell's own signals: ok (the tree over a roof found by the roof's depth on it; the shrub beside left alone)")
    # SEEN THROUGH BY THE WALK'S OTHER PICTURES (cloud_study.seen_through): a wall 10 m off seen by six pictures, and a
    # sheet hung in the air 5 m off by the first picture alone; the others' lines to the wall pass through the sheet
    rs_ = np.random.default_rng(1); Pq_, Cq_, pq_ = [], [], []
    for k_ in range(6):
        cm_ = np.array([0.0, k_ * 1.5 - 3.75, 1.5])
        Pq_.append(np.c_[np.full(2000, 10.0), rs_.uniform(-5, 5, 2000), rs_.uniform(0, 3, 2000)]); Cq_.append(np.repeat(cm_[None], 2000, 0)); pq_ += [k_] * 2000
    Pq_.append(np.c_[np.full(500, 5.0), rs_.uniform(-2, 2, 500), rs_.uniform(0.5, 2.5, 500)]); Cq_.append(np.repeat(np.array([[0.0, -3.75, 1.5]]), 500, 0)); pq_ += [0] * 500
    Pq_ = np.concatenate(Pq_); th_ = CS.seen_through(Pq_, np.concatenate(Cq_), np.array(pq_), np.ones(len(Pq_), bool))
    assert (th_[:12000] >= 2).mean() < 0.02 and (th_[12000:] >= 2).mean() > 0.7, ((th_[:12000] >= 2).mean(), (th_[12000:] >= 2).mean())
    print(f"surfaces selftest, seen through by the walk's other pictures: ok (the wall {100 * (th_[:12000] >= 2).mean():.0f}%, the sheet hung before it {100 * (th_[12000:] >= 2).mean():.0f}%)")
    # THE CANOPY FROM ABOVE (cloud_study.naip_canopy; a study's witness only): a made-up lot, a smooth bright lawn, four
    # rough darker crowns and a grey drive in NAIP; the lidar knows three crowns (the fourth planted since). The map's
    # canopy: one crown right, the new crown right, and a false sheet over open lawn
    from scipy import ndimage as _nd
    rn_ = np.random.default_rng(3); yy_, xx_ = np.mgrid[0:200, 0:200]
    Rn_ = np.full((200, 200), 60.0); Gn_ = np.full((200, 200), 110.0); Nn_ = np.full((200, 200), 200.0)
    disc_ = lambda cy_, cx_, rr_: (yy_ - cy_) ** 2 + (xx_ - cx_) ** 2 < rr_ * rr_  # noqa: E731
    cr_ = disc_(50, 50, 25) | disc_(140, 60, 30) | disc_(90, 150, 28) | disc_(160, 160, 20)
    tx_ = _nd.uniform_filter(rn_.normal(0, 35, (200, 200)), 3) * 3
    Nn_[cr_] = 150 + tx_[cr_]; Gn_[cr_] = 80; Rn_[cr_] = 45
    dv_ = (xx_ > 95) & (xx_ < 110); Rn_[dv_] = Gn_[dv_] = 120; Nn_[dv_] = 100; cr_ &= ~dv_
    NGt_ = {"i0": 0, "j0": 0, "cell": 0.3048, "r": Rn_.clip(0, 255), "g": Gn_, "b": np.full((200, 200), 60.0), "n": Nn_.clip(0, 255)}
    LGt_ = {"i0": 0, "j0": 0, "cell": 0.3048, "vtops": np.where(cr_ & ~disc_(160, 160, 20), 8.0, 0.0), "tops": np.zeros((200, 200))}

    def pts_(mk_, n_=4000):
        j_, i_ = np.nonzero(mk_); k_ = rn_.choice(len(j_), min(n_, len(j_)), replace=False)
        return (i_[k_] + 0.5) * 0.3048, (j_[k_] + 0.5) * 0.3048
    te_, tn_ = (np.concatenate(v_) for v_ in zip(pts_(disc_(50, 50, 25)), pts_(disc_(160, 160, 20)), pts_((yy_ > 100) & (yy_ < 120) & (xx_ > 10) & (xx_ < 40))))
    ge_, gn_ = pts_(~cr_, 20000)
    wk_ = {"e": np.r_[te_, ge_], "n": np.r_[tn_, gn_], "h": np.r_[np.full(len(te_), 5.0), np.zeros(len(ge_))],
           "kind": np.r_[np.full(len(te_), 6), np.ones(len(ge_))].astype(np.uint8), "used": np.r_[np.zeros(len(te_)), np.ones(len(ge_))].astype(np.uint8)}
    nl_ = CS.naip_canopy([wk_], NGt_, LGt_)[0]
    mm_ = re.search(r"THE MAP'S CANOPY[^:]*: [\d,]+ sq ft; NAIP calls it canopy on (\d+)%, green but not canopy \(lawn\) on (\d+)%", nl_)
    assert mm_ and 75 <= int(mm_.group(1)) <= 92 and 8 <= int(mm_.group(2)) <= 25, nl_[:400]
    print(f"surfaces selftest, the canopy from above: ok (the map's canopy {mm_.group(1)}% on NAIP's canopy, the crown planted since the lidar among it; the false sheet over the lawn, {mm_.group(2)}%, called lawn)")
    # EACH FRAME BY ITSELF (naip_frames.py): the mosaic an autumn one whose crowns read as the lawn does (the same
    # bands, smooth), and a summer frame at its own pixels where the crowns are rough: the reading is taken from the
    # frame that agrees best with the lidar's crowns on the half not fitted on
    Nf_ = np.full((200, 200), 200.0); Nf_[dv_] = 100
    flat_ = {"i0": 0, "j0": 0, "cell": 0.3048, "r": np.where(dv_, 120.0, 60.0), "g": np.where(dv_, 120.0, 110.0), "b": np.full((200, 200), 60.0), "n": Nf_,
             "each": [{"date": "2022-08-23", "r": NGt_["r"], "g": NGt_["g"], "b": NGt_["b"], "n": NGt_["n"], "t": np.where(cr_ | disc_(160, 160, 20), 90.0, 6.0)}]}
    nl2_ = CS.naip_canopy([wk_], flat_, LGt_)[0]
    m2_ = re.search(r"calls (\d+)% of the lidar's crown squares canopy and (\d+)% of its open squares open \(READ FROM ([^;]+);", nl2_)
    assert m2_ and m2_.group(3) == "2022-08-23" and int(m2_.group(1)) >= 85 and int(m2_.group(2)) >= 85, nl2_[:500]
    print(f"surfaces selftest, the canopy from above by each frame: ok (read from {m2_.group(3)}: {m2_.group(1)}% of the crowns, {m2_.group(2)}% of the open)")
    # THE LIDAR'S BUILT SQUARES A WALK'S OWN DEPTH CALLS PLANTS (cloud_study.shapes_by_walk): ONE lidar shape, a house
    # with a shrub touching it that the lidar took into the building; the walk saw walls on the house and plants on the
    # shrub (and a few cells called built there): the shrub's squares' tops go, the house's stay
    tp_ = np.zeros((60, 60)); tp_[10:30, 10:30] = 6.0; tp_[30:38, 14:22] = 2.5
    Ls_ = {"i0": 0, "j0": 0, "cell": 0.3048, "tops": tp_, "vtops": np.zeros((60, 60))}
    rq_ = np.random.default_rng(5)
    he_, hn_ = rq_.uniform(10, 30, 4000) * 0.3048, rq_.uniform(10, 30, 4000) * 0.3048        # the house's walls
    pe_, pn_ = rq_.uniform(14, 22, 1200) * 0.3048, rq_.uniform(30, 38, 1200) * 0.3048        # the shrub, called low plants
    be_, bn_ = rq_.uniform(14, 22, 150) * 0.3048, rq_.uniform(30, 38, 150) * 0.3048          # and a few cells called built on it
    L2_, sv_ = CS.shapes_by_walk(Ls_, np.r_[he_, pe_, be_], np.r_[hn_, pn_, bn_], np.r_[np.full(4000, 8), np.full(1200, 2), np.full(150, 8)],
                                 np.full(5350, 2), np.full(5350, 1.5))
    assert (L2_["tops"][33:38, 14:22] == 0).all() and (L2_["tops"][10:27, 10:30] == 6.0).all(), sv_
    print(f"surfaces selftest, the lidar's squares a walk calls plants: ok (the shrub's {sv_['sqft']} sq ft taken out of the one shape, the house kept)")
    # THE GROUND SEEN THROUGH WHERE BOARDS WOULD LIE (cloud_study.ground_through): a deck 0.75 m up over squares 20-40
    # east, and a patio east of it, squares 40-50, that a lidar shape also called deck. One camera stands ON the deck
    # and sees the patio and the lawn past the deck's edge; one stands in the yard to the south and sees the ground
    # UNDER the deck. The patio's squares are crossed at the boards' height by lines that end on the ground; the
    # deck's own are not 
    rt_ = np.random.default_rng(11); c_ = 0.3048
    def gcells(n_, x0, x1, y0, y1, cam, pic):
        e_, n2_ = rt_.uniform(x0, x1, n_) * c_, rt_.uniform(y0, y1, n_) * c_
        return {"e": e_, "n": n2_, "h": rt_.normal(0, 0.03, n_), "kind": np.full(n_, 4, np.uint8), "used": np.ones(n_, np.uint8), "q": np.full(n_, 2, np.uint8),
                "rng": np.hypot(np.hypot(e_ - cam[0], n2_ - cam[1]), cam[2]).astype(np.float32), "pic": rt_.integers(pic, pic + 4, n_).astype(np.uint32),
                "ce": np.full(n_, cam[0]), "cn": np.full(n_, cam[1]), "ch": np.full(n_, cam[2])}
    on_deck = gcells(8000, 42.3, 56, 20, 40, (36 * c_, 30 * c_, 0.75 + 1.4), 0)     # from on the deck: the patio, as near as the edge lets it see
    in_yard = gcells(3000, 22, 38, 22, 30, (30 * c_, 8 * c_, 1.4), 10)             # from the yard: the ground under the deck
    gl_, gp_ = CS.ground_through([{k_: np.concatenate([on_deck[k_], in_yard[k_]]) for k_ in on_deck}], 0, 0, 60, 60, c_)
    lv_ = int(round((0.75 - 0.3) / 0.15))
    hit_ = (gl_[lv_] >= 3) & (gp_[lv_] >= 2)
    assert hit_[24:36, 41:47].mean() > 0.9 and not hit_[20:40, 20:36].any(), (hit_[24:36, 41:47].mean(), int(hit_[20:40, 20:36].sum()))
    # and where a walk takes the boards for its ground: its ground on the deck stands the deck's height over the yard
    yd_ = gcells(6000, 0, 60, 0, 18, (30 * c_, 8 * c_, 1.4), 20); yd_["gy"] = np.full(6000, 10.0)
    bd_ = gcells(4000, 20, 40, 20, 40, (30 * c_, 30 * c_, 1.4), 30); bd_["gy"] = np.full(4000, 10.75)        # the boards, called ground
    pt_ = gcells(2000, 40, 50, 20, 40, (30 * c_, 30 * c_, 1.4), 40); pt_["gy"] = np.full(2000, 10.03)        # the patio, level with the yard
    ins_ = np.zeros((60, 60), bool); ins_[20:40, 20:50] = True
    stp_ = CS.ground_step([{k_: np.concatenate([yd_[k_], bd_[k_], pt_[k_]]) for k_ in yd_}], 0, 0, 60, 60, c_, ins_, r=14)
    assert abs(np.nanmedian(stp_[20:28, 22:38]) - 0.75) < 0.05 and abs(np.nanmedian(stp_[20:28, 41:49]) - 0.03) < 0.05, (np.nanmedian(stp_[20:28, 22:38]), np.nanmedian(stp_[20:28, 41:49]))
    print(f"surfaces selftest, the ground seen through where boards would lie: ok (the patio's squares crossed at the boards' height {100 * hit_[24:36, 41:47].mean():.0f}%, "
          f"the deck's own {int(hit_[20:40, 20:36].sum())}, though the yard saw the ground under it)")
    # THE YARD LABELLER'S OWN KINDS, SQUARE BY SQUARE (cloud_study.kind_detail): a paved strip half pavers and half
    # concrete, a porous bed half gravel and half mulch, a fence line along one side and an evergreen in a corner; a
    # tenth of every cell's name is wrong
    rk = np.random.default_rng(11)
    nm_ = ["other", "grass", "mulch", "bare ground", "gravel", "concrete", "blacktop", "pavers", "rock", "plant", "shrub", "tree", "evergreen", "house", "deck", "fence", "pool", "hot tub", "shed", "sky", "movable"]
    g8k = np.zeros((60, 60), np.uint8); g8k[:, :] = 1; g8k[10:20, 5:45] = 2; g8k[30:40, 5:45] = 3
    def kc(n_, c0, c1, r0, r1, kind, h0=0.0, h1=0.0):
        k_ = np.full(n_, nm_.index(kind)); bad = rk.random(n_) < 0.1; k_[bad] = rk.integers(0, len(nm_), int(bad.sum()))
        return rk.uniform(c0 * c_, c1 * c_, n_), rk.uniform(r0 * c_, r1 * c_, n_), rk.uniform(h0, h1, n_) + rk.normal(0, 0.02, n_), k_
    sets_ = [kc(6000, 5, 25, 10, 20, "pavers"), kc(6000, 25, 45, 10, 20, "concrete"), kc(6000, 5, 25, 30, 40, "gravel"), kc(6000, 25, 45, 30, 40, "mulch"),
             kc(20000, 0, 60, 0, 60, "grass"), kc(3000, 2, 3, 5, 55, "fence", 0.7, 1.6), kc(4000, 48, 56, 48, 56, "evergreen", 1.0, 5.0)]
    kd_ = CS.kind_detail(*(np.concatenate([s_[i] for s_ in sets_]) for i in range(4)), nm_, 0, 0, 60, 60, c_, g8k)
    w3_, _ = kd_["votes"]["paved3"]; p3_, _ = kd_["votes"]["porous3"]; up_, _ = kd_["votes"]["up"]
    assert (w3_[10:20, 5:25] == 0).mean() > 0.95 and (w3_[10:20, 25:45] == 1).mean() > 0.95, ((w3_[10:20, 5:25] == 0).mean(), (w3_[10:20, 25:45] == 1).mean())
    assert (p3_[30:40, 5:25] == 0).mean() > 0.95 and (p3_[30:40, 25:45] == 1).mean() > 0.95, ((p3_[30:40, 5:25] == 0).mean(), (p3_[30:40, 25:45] == 1).mean())
    assert (up_[8:52, 2] == 4).mean() > 0.9 and (up_[49:55, 49:55] == 1).mean() > 0.9, ((up_[8:52, 2] == 4).mean(), (up_[49:55, 49:55] == 1).mean())
    assert any("three times as long as wide" in l_ and " 1 three times" in l_ for l_ in kd_["lines"]), [l_ for l_ in kd_["lines"] if "fence" in l_]
    # and the finer kinds a byte a square (cover_detail): the same scene with the pavers' middle unseen (no cells): it
    # takes the pavers round it; the turf is turf; nothing is called outside what the map calls paved or porous
    hole_ = [s_ for s_ in sets_]
    e0_, n0_, h0_, k0_ = (np.concatenate([s_[i] for s_ in sets_]) for i in range(4))
    out_ = ~((e0_ > 12 * c_) & (e0_ < 18 * c_) & (n0_ > 12 * c_) & (n0_ < 18 * c_))
    dt_, ds_ = CS.cover_detail(e0_[out_], n0_[out_], h0_[out_], k0_[out_], nm_, 0, 0, 60, 60, c_, g8k)
    P_, C_, G_, M_ = (CS.DETAIL.index(k_) for k_ in ("pavers", "concrete", "gravel", "mulch"))
    assert (dt_[10:20, 5:25] == P_).mean() > 0.97 and (dt_[12:18, 12:18] == P_).all() and (dt_[10:20, 25:45] == C_).mean() > 0.97, ((dt_[10:20, 5:25] == P_).mean(), (dt_[10:20, 25:45] == C_).mean())
    assert (dt_[30:40, 5:25] == G_).mean() > 0.97 and (dt_[30:40, 25:45] == M_).mean() > 0.97 and (dt_[g8k == 1] == 1).all()
    assert ds_["pavers"][1] >= 30, ds_["pavers"]
    # LOW PLANTS AS THE GROUND THEY STAND ON (cloud_study.low_plant_ground): a bed the map calls nothing, low plants in
    # it with mulch seen between them on one half and no ground seen on the other (it takes the turf beside it, within
    # 4 ft); a shrub 5 ft tall on nothing stays nothing; a low plant on an erased square stays nothing
    g8p = np.ones((60, 60), np.uint8); g8p[20:26, 10:50] = 0; g8p[40:46, 10:20] = 0
    lp_sets = [kc(3000, 10, 30, 20, 26, "plant", 0.2, 0.5), kc(2000, 10, 30, 20, 26, "mulch"), kc(3000, 30, 50, 20, 26, "plant", 0.2, 0.5),
               kc(2000, 10, 20, 40, 46, "shrub", 0.2, 0.55), kc(4000, 10, 20, 40, 46, "shrub", 0.7, 1.6)]
    er_ = np.zeros((60, 60), bool); er_[20:26, 44:50] = True
    g8q, lq_ = CS.low_plant_ground(*(np.concatenate([s_[i] for s_ in lp_sets]) for i in range(4)), nm_, 0, 0, 60, 60, c_, g8p, blocked=er_)
    assert (g8q[20:26, 10:30] == 3).mean() > 0.95 and (g8q[20:26, 30:44] == 9).mean() > 0.95, ((g8q[20:26, 10:30] == 3).mean(), (g8q[20:26, 30:44] == 9).mean())
    assert (g8q[20:26, 44:50] == 0).all() and (g8q[40:46, 10:20] == 0).all() and (g8q[g8p == 1] == 1).all(), (int((g8q[20:26, 44:50] != 0).sum()), int((g8q[40:46, 10:20] != 0).sum()))
    assert lq_["own"] > 100 and lq_["near"] > 60 and lq_["to"][10] == 0, lq_
    # and what stands over 2 ft by name (standing_kinds): the evergreen's corner is evergreen, a tree beside a shrub one kind
    st_sets = sets_ + [kc(4000, 30, 38, 48, 56, "tree", 1.0, 5.0), kc(2000, 38, 44, 48, 56, "shrub", 0.7, 1.5)]
    sd_, ss_ = CS.standing_kinds(*(np.concatenate([s_[i] for s_ in st_sets]) for i in range(4)), nm_, 0, 0, 60, 60, c_)
    assert (sd_[49:55, 49:55] == 2).mean() > 0.95 and (sd_[49:55, 31:43] == 1).mean() > 0.95 and (sd_[10:20, 5:45] == 0).mean() > 0.95, ((sd_[49:55, 49:55] == 2).mean(), (sd_[49:55, 31:43] == 1).mean(), (sd_[10:20, 5:45] == 0).mean())
    print(f"surfaces selftest, the labeller's own kinds square by square: ok ({len(kd_['lines'])} lines; pavers from concrete, gravel from mulch, one fence line, one evergreen)")
    # KEPT BY WHAT ONE WALK KNOWS (cloud_study.trust): four walks see one wall with their best depth near by, and each
    # also keeps weaker depth from far off, half on the wall and half scattered in the air before it (higher, so in bins
    # of their own); the scattered bins go
    rg = np.random.default_rng(7)
    def walk_(s_):
        n1, n2 = 4000, 4000
        e = np.r_[rg.uniform(0, 10, n1), rg.uniform(0, 10, n2 // 2), rg.uniform(0, 10, n2 // 2)]
        nn = np.r_[np.full(n1, 5.0), np.full(n2 // 2, 5.0), rg.uniform(2, 8, n2 // 2)] + rg.normal(0, 0.03, n1 + n2)
        h = np.r_[rg.uniform(0.2, 2.2, n1), rg.uniform(0.2, 2.2, n2 // 2), rg.uniform(0.2, 2.2, n2 // 2)]
        return {"e": e, "n": nn, "z": h, "h": h, "q": np.r_[np.full(n1, 2), np.zeros(n2, int)].astype(np.uint8),
                "used": np.zeros(n1 + n2, np.uint8), "kind": np.full(n1 + n2, 8, np.uint8),
                "seen": np.r_[np.full(n1, 6), np.full(n2 // 2, 1), np.full(n2 // 2, 1)],
                "rng": np.r_[np.full(n1, 1.0), np.full(n2 // 2, 9.0), np.full(n2 // 2, 9.0)].astype(np.float32)}
    tw = [walk_(i) for i in range(4)]
    for w_ in tw:
        w_["h"] = w_["z"] = np.r_[w_["h"][:6000], w_["h"][6000:] + 3.0]
    keeps, said, rt = CS.trust(tw, min_n=100)
    k0 = keeps[0]
    assert k0[:6000].mean() > 0.95 and k0[6000:].mean() < 0.2, (k0[:6000].mean(), k0[6000:].mean(), said)
    w9 = walk_(9); w9["h"] = w9["z"] = np.r_[w9["h"][:6000], w9["h"][6000:] + 3.0]
    k1, said1, _ = CS.trust([w9], table=rt)       # a map of ONE walk, by the table fitted on the four
    assert said1 and k1[0][:6000].mean() > 0.95 and k1[0][6000:].mean() < 0.2, (said1, k1[0][6000:].mean())
    print(f"surfaces selftest, kept by what one walk knows: ok (the wall {100 * k0[:6000].mean():.0f}% kept, the scattered {100 * k0[6000:].mean():.0f}%)")
    # THE PHOTOS' LINES PAST THEIR DEPTH (cloud_study.march): a 6 m building 20 m east of a camera 1.5 m up on flat
    # ground; a line rising slowly toward it stops at its face, one over it goes on, a sky line under its top is told
    G = np.zeros((60, 60))
    Lg = {"i0": 0, "j0": -30, "cell": 1.0, "tops": np.zeros((60, 60)), "vtops": np.zeros((60, 60))}
    Lg["tops"][:, 20:26] = 6.0
    tomap = lambda x_, z_: (x_, -z_)
    Dm = np.array([[1.0, 0.1, 0.0], [1.0, 0.6, 0.0], [1.0, 0.15, 0.0]]); Dm /= np.linalg.norm(Dm, axis=1, keepdims=True)
    mr = CS.march(np.tile([0.0, 1.5, 0.0], (3, 1)), Dm, np.array([1, 1, 0], np.uint8), (0.0, -30.0, 1.0, G), tomap, Lg)
    assert list(mr["hit"]) == [0, 2] and abs(mr["pos"][0][0] - 20.0) < 0.5 and 3.0 < mr["pos"][0][1] < 4.0 and list(mr["what"]) == [1, 1], mr
    # A ROOF'S TOP FROM THE WALK'S OWN SKY (cloud_study.sky_blocks, sky_ceiling): a gable roof 8 m by 10 m, eaves 3 m
    # up, the ridge 6 m, on flat ground; cameras 1.5 m up on a ring 14 m off and on one 6 m off, each looking every
    # way; a pixel is sky where its line never goes under the roof (march, the roof as the lidar's top). From the sky
    # lines alone the ridge comes out within 2 ft of 6 m and is never put under the roof.
    Gr = np.zeros((80, 80))
    Lr = {"i0": -40, "j0": -40, "cell": 0.5, "tops": np.zeros((80, 80)), "vtops": np.zeros((80, 80))}
    xs_ = (np.arange(80) - 40 + 0.5) * 0.5
    Lr["tops"][20:60, 24:56] = np.broadcast_to(6.0 - 3.0 * np.abs(xs_[24:56]) / 4.0, (40, 32))        # e -4..4, n -10..10
    az_, el_ = np.meshgrid(np.radians(np.arange(0, 360, 3)), np.radians(np.arange(2, 60, 2)))
    Dr = np.c_[(np.cos(el_) * np.cos(az_)).ravel(), np.sin(el_).ravel(), (np.cos(el_) * np.sin(az_)).ravel()]
    cams_ = [(rr_ * np.cos(a_), 1.5, rr_ * np.sin(a_)) for rr_ in (14.0, 9.0) for a_ in np.radians(np.arange(0, 360, 20))]
    Cr = np.concatenate([np.tile(c_, (len(Dr), 1)) for c_ in cams_]); Dr2 = np.tile(Dr, (len(cams_), 1))
    Pr = np.repeat(np.arange(len(cams_)), len(Dr))
    gr_ = (-40.0, -40.0, 1.0, Gr)
    mrr = CS.march(Cr, Dr2, np.zeros(len(Cr), np.uint8), gr_, tomap, Lr, step=0.1)
    sky_ = np.ones(len(Cr), bool); sky_[mrr["hit"]] = False
    ln_, pc_ = CS.sky_blocks(Cr[sky_], Dr2[sky_], Pr[sky_], gr_, tomap, Lr)
    ce_ = CS.sky_ceiling(ln_, pc_)
    tb_ = Lr["tops"].reshape(40, 2, 40, 2).mean(axis=(1, 3))          # a block's roof in the middle (roof_sky_said's own measure)
    rid_ = (tb_ >= 5.5) & np.isfinite(ce_)
    assert rid_.sum() >= 10, int(rid_.sum())
    gap_ = ce_[rid_] - tb_[rid_]
    assert np.median(np.abs(gap_)) <= 0.4 and gap_.min() >= -0.4, (float(np.median(gap_)), float(gap_.min()), float(gap_.max()))
    on_ = (tb_ > 0) & np.isfinite(ce_)
    assert (ce_[on_] - tb_[on_]).min() >= -0.5, float((ce_[on_] - tb_[on_]).min())
    rs_ = CS.roof_sky_said([("1", ln_, pc_)], Lr)
    assert len(rs_) == 1 and "RIDGE" in rs_[0] and "CROWN blocks with no building 0 sq ft" in rs_[0], rs_
    print(f"surfaces selftest, a roof's top from the sky: ok (the ridge {np.median(gap_) * 3.281:+.1f} ft from the roof's own in the middle, on {int(rid_.sum())} blocks; the whole roof never more than {-(ce_[on_] - tb_[on_]).min() * 3.281:.1f} ft under)")
    print(f"surfaces selftest, the depth that looked through a wall: ok (behind {oc[24000:27000].mean():.0%} out, the side wall's far end {oc[30000:].mean():.0%})")


def main():
    noise_check()
    with tempfile.TemporaryDirectory() as tmp:
        d = os.path.join(tmp, "m1-1")
        os.makedirs(d)
        make(d)
        out = os.path.join(tmp, "surfaces-map.json")
        r = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), d, "--ade", "--keep", out], capture_output=True, text=True)
        print(r.stdout[-3000:]); print(r.stderr[-3000:])
        assert r.returncode == 0, "surfaces.py failed"
        check(json.load(open(out)), r, tmp)
        # AND WITH THE LIDAR'S SHAPES (--lidar): the walls placed where the walks saw them, 2 ft in from the roof's edge
        lf = os.path.join(tmp, "lidar-built.json"); lidar_file(lf)
        r = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), d, "--ade", "--keep", out, "--lidar", lf], capture_output=True, text=True)
        print(r.stdout[-3000:]); print(r.stderr[-3000:])
        assert r.returncode == 0, "surfaces.py failed"
        j = json.load(open(out))
        g = check(j, r, tmp)
        c = j["cellM"]
        at = lambda x, z: g[int(np.floor(-z / c)) - j["j0"], int(np.floor(x / c)) - j["i0"]]
        yl = [l for l in r.stdout.splitlines() if "THE YARD LABELS ON THE LIDAR'S SHAPES" in l]
        assert yl and "(building, 80 sq ft, confirmed): " in yl[0] and "house 8" in yl[0] and "a deck): " in yl[0] and "deck 3" in yl[0].split("a deck): ")[1], f"the yard labels on the shapes ({yl})"
        assert "THE LIDAR'S SHAPES, CHECKED BY THE WALKS: 3 shapes" in r.stdout and "confirmed with their walls placed 2" in r.stdout and "a deck, not a building 1" in r.stdout, "the shapes' verdicts"
        assert at(0.0, WALL_Z + 0.45) == 7, f"under the eaves, between the roof's edge and the wall: not solid, a roof over open air ({at(0.0, WALL_Z + 0.45)})"
        assert at(-5.0, WALL_Z + 0.1) == 4, "the wall, all along the lidar's shape"
        pe_ = __import__("re").search(r"edge squares placed by ARCore's wall planes ([0-9,]+)", r.stdout)
        assert pe_ and int(pe_.group(1).replace(",", "")) > 0, "the house's south face placed by its wall plane"
        sj = json.load(open(os.path.join(tmp, "structures.json")))
        sk = np.frombuffer(zlib.decompress(base64.b64decode(sj["kinds"])), np.uint8).reshape(sj["h"], sj["w"])
        assert not (sk == 6).any(), "no lidar shape here is a tree: nothing taken away"
        assert at(1.2, -8.4) != 4, f"a ceiling outside every roof the lidar saw is not under a roof ({at(1.2, -8.4)})"
        assert "one walk's alone, not taken, 20" in r.stdout, "the ceiling of one walk alone outside the lidar's roofs"
        assert at(-2.5, WALL_Z + 0.3) == 7, f"under the eave, its soffit seen: a roof over open air ({at(-2.5, WALL_Z + 0.3)})"
        # A DECK BY ITS LABEL (--deck-label): never less deck than by the shape of its cells alone
        open_of = lambda out_: int(__import__("re").search(r"OPEN \(a deck's boards\) ([0-9,]+) sq ft", out_).group(1).replace(",", ""))
        rl = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), d, "--ade", "--deck-label", "--keep", out, "--lidar", lf], capture_output=True, text=True)
        assert rl.returncode == 0, rl.stderr[-2000:]
        assert open_of(rl.stdout) >= open_of(r.stdout), f"the deck by its label ({open_of(rl.stdout)} sq ft against {open_of(r.stdout)})"
        print(f"surfaces selftest, the deck by its label: {open_of(rl.stdout)} sq ft open (by the cells' shape {open_of(r.stdout)})")
        # TWO WALKS, THE SECOND PUT 1 FT EAST AND 1 FT NORTH: the walls against each other say so
        d2 = os.path.join(tmp, "m1-2")
        import shutil
        shutil.copytree(d, d2)
        json.dump({"ok": True, "T": {"theta": 0, "tx": 0.3048, "ty": 0.3048, "s": 1}, "n": 3, "worstM": 0.1}, open(os.path.join(d2, "fit.json"), "w"))
        cf_ = os.path.join(tmp, "mapcloud.bin")
        r2 = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), d, d2, "--ade", "--keep", out, "--lidar", lf, "--cloud", cf_], capture_output=True, text=True)
        assert r2.returncode == 0, r2.stderr[-2000:]
        assert "THE WALLS, POINT BY POINT (" in r2.stdout, "the walls measured point by point on a real run"
        # the day's studies run on it (SURF_STUDY; cloud_study.py), the pictures moved
        rs_ = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), d, d2, "--ade", "--keep", out, "--lidar", lf, "--cloud", cf_ + ".s"], capture_output=True, text=True,
                             env={**os.environ, "SURF_STUDY": "ground tree-near tree-agree=2 kinds reg-apply hreg-apply reliab trust-apply trust-thru sky far-apply signals sky-label rim-apply shapes decks built-on-map-apply deck-seen=3 dedupe"})
        assert rs_.returncode == 0, rs_.stderr[-2000:]
        assert "STUDY THE WALKS' GROUND, THREE WAYS" in rs_.stdout and "THREE WAYS: not measured" not in rs_.stdout, "the walks' ground measured three ways"
        assert "STUDY THE CELLS' OWN SIGNALS" in rs_.stdout, "the cells' own signals measured (cloud_study.signals)"
        assert "STUDY CONFIRMED BY ANOTHER WALK" in rs_.stdout and "STUDY KEPT BY WHAT ONE WALK KNOWS" in rs_.stdout, [l_[:300] for l_ in rs_.stdout.splitlines() if "STUDY" in l_ or "TOGETHER" in l_]
        for l_ in rs_.stdout.splitlines():
            if "STUDY" in l_:
                print("  (study on the made-up walks) " + l_.strip()[:260])
        # EVERY POINT ASKED OF THE OTHER LOOKS (asked.py): the wall stands where it did, a byte a point says how many agree, and the walk left out is asked
        ra_ = subprocess.run([sys.executable, os.path.join(HERE, "surfaces.py"), d, d2, "--ade", "--keep", out + ".a", "--lidar", lf, "--cloud", cf_ + ".a"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "default asked asked-apply"})
        assert ra_.returncode == 0 and "JUDGED BY A WALK NEVER ASKED" in ra_.stdout and "THE POINTS ASKED OF THE OTHER LOOKS: not done" not in ra_.stdout, [l_[:300] for l_ in ra_.stdout.splitlines() if "ASKED" in l_] + [ra_.stderr[-800:]]
        import gzip as _gza
        ba_ = _gza.open(cf_ + ".a").read(); ha_ = int(np.frombuffer(ba_[4:8], "<u4")[0]); ja_ = json.loads(ba_[8:8 + ha_]); na_ = ja_["n"]; la_ = na_ + (-na_ % 4); sa_ = np.frombuffer(ba_[len(ba_) - la_:len(ba_) - la_ + na_], np.uint8)
        pa_ = np.frombuffer(ba_[8 + ha_ + (-(8 + ha_) % 4):][:6 * na_], "<i2").reshape(-1, 3) / 100.0 + [ja_["middle"][0], ja_["middle"][1], 0]; wa_ = pa_[(np.abs(pa_[:, 0]) < 3) & (pa_[:, 2] > .8) & (pa_[:, 2] < 1.8) & (np.abs(pa_[:, 1] + WALL_Z) < 1)]
        assert ja_["asked"] and ((sa_ <= 200) | (sa_ == 255)).all() and (sa_ <= 200).any() and len(wa_) > 20 and abs(np.median(wa_[:, 1]) + WALL_Z) < .5, (ja_.get("asked"), np.bincount(sa_)[[0, 200, 255]] if sa_.max() == 255 else sa_.max(), len(wa_), np.median(wa_[:, 1]) if len(wa_) else None)
        for l_ in ra_.stdout.splitlines():
            if "ASKED" in l_ or "left-out walk" in l_:
                print("  (asked, on the made-up walks) " + l_.strip()[:400])
        assert "BY THE TOGETHER FILE'S RULE" in r2.stdout and "The weaker depth left out where better was seen" not in r2.stdout, "the rule measured, not applied to the file (BETTER_ON)"
        assert "THE GROUND'S RISE AND FALL" in r2.stdout and "BUILT POINTS DEEP INSIDE THE LIDAR'S BUILDINGS" in r2.stdout and "THE DEPTH THAT LOOKED THROUGH A WALL" in r2.stdout and "SEEN BY" in r2.stdout and "LEFT OUT AS IMPOSSIBLE" in r2.stdout, "the ground's heights and the points inside the buildings said"
        # THE GROUND'S OWN HEIGHT BESIDE THE SQUARES (2026-12-02): two bytes a square, centimetres over the lowest stood
        # on, 65535 where no walk stood; the made-up yard is level, so what was stood on is within a few inches
        import base64 as _b64g, zlib as _zg
        kj_ = json.load(open(out))
        assert "THE GROUND'S OWN HEIGHT, kept a square at a time" in r2.stdout and "ground" in kj_ and kj_["groundNotSeen"] == 65535, "the ground's own height kept with the squares"
        gq_ = np.frombuffer(_zg.decompress(_b64g.b64decode(kj_["ground"])), "<u2")
        assert len(gq_) == kj_["w"] * kj_["h"] and (gq_ != 65535).sum() > 50 and gq_[gq_ != 65535].min() == 0 and gq_[gq_ != 65535].max() < 60, (len(gq_), int((gq_ != 65535).sum()), int(gq_[gq_ != 65535].max()))
        # THE 3D VIEW OF EVERY WALK TOGETHER (--cloud): both walks, the wall standing where it is, the map's squares beside
        import gzip
        b_ = gzip.open(cf_).read()
        assert b_[:4] == b"MCL1", "the together file's mark"
        hl_ = int(np.frombuffer(b_[4:8], "<u4")[0]); hd_ = json.loads(b_[8:8 + hl_]); o_ = 8 + hl_ + (-(8 + hl_) % 4)
        n_ = hd_["n"]; P_ = np.frombuffer(b_[o_:o_ + 6 * n_], "<i2").reshape(-1, 3) / 100.0; o_ += 6 * n_ + (-(6 * n_) % 4)
        C_ = np.frombuffer(b_[o_:o_ + 4 * n_], np.uint8).reshape(-1, 4); o_ += 4 * n_
        U_ = np.frombuffer(b_[o_:o_ + n_], np.uint8); o_ += n_ + (-n_ % 4)
        gw_, gh_ = hd_["grid"]["w"], hd_["grid"]["h"]
        G_ = np.frombuffer(b_[o_:o_ + gw_ * gh_], np.uint8); o_ += gw_ * gh_ + (-(gw_ * gh_) % 4)
        L_ = np.frombuffer(b_[o_:o_ + gw_ * gh_], np.uint8)
        assert len(hd_["walks"]) == 2 and sum(w["n"] for w in hd_["walks"]) == n_ and n_ > 1000, f"two walks' points ({hd_['walks']})"
        assert (U_ == 1).sum() > 100 and (U_ == 2).sum() > 100, f"ground and built points marked as used ({np.bincount(U_)})"
        ew_ = P_[U_ == 2] + [hd_["middle"][0], hd_["middle"][1], 0]
        wall_ = ew_[(np.abs(ew_[:, 0]) < 4) & (ew_[:, 2] > 0.5)]
        assert len(wall_) > 20 and abs(np.median(wall_[:, 1]) - (-WALL_Z)) < 0.6, f"the wall's points stand at the wall ({np.median(wall_[:, 1]) if len(wall_) else None})"
        assert (G_ == 4).any() and (L_ == 1).any() and len(hd_["planes"]) >= 8, "the map's squares, the lidar's and ARCore's surfaces in the file"
        print(f"surfaces selftest, every walk together: {n_:,} points, {(U_ > 0).sum():,} used, {len(b_) / 1e3:.0f} KB unzipped")
        nr_ = __import__("re").search(r"two walks' ceilings agreeing, ([0-9,]+) sq ft", r2.stdout)
        assert nr_ and int(nr_.group(1).replace(",", "")) > 0, "the same ceiling seen by two walks outside the lidar's roofs: a roof since the flight"
        al = [l for l in r2.stdout.splitlines() if "THE WALKS' WALLS AGAINST EACH OTHER" in l]
        print(al)
        import re as _re
        m2 = _re.search(r"walk 2: ([+-][0-9.]+) ft east, ([+-][0-9.]+) ft north", al[0] if al else "")
        assert m2 and abs(float(m2.group(1)) - 1) <= 0.5 and abs(float(m2.group(2)) - 1) <= 0.5, f"walk 2 found 1 ft east and 1 ft north of walk 1 ({al})"
        kinds = np.bincount(g.ravel(), minlength=11)
        print("surfaces selftest with the lidar: ok;", ", ".join(f"{k}: {v}" for k, v in enumerate(kinds) if v))


def check(j, r, tmp):
    if True:
        g = np.frombuffer(zlib.decompress(base64.b64decode(j["kinds"])), np.uint8).reshape(j["h"], j["w"])
        c = j["cellM"]
        at = lambda x, z: g[int(np.floor(-z / c)) - j["j0"], int(np.floor(x / c)) - j["i0"]]   # north = -z
        assert at(-5.0, -5.7) == 2, f"the speck of grass in the paving is paving now ({at(-5.0, -5.7)})"
        assert at(0.45, -2.55) == 9, f"the hole in the lawn is turf, guessed ({at(0.45, -2.55)})"
        assert at(3.2, -5.5) == 5, f"the deck's boards are an open structure ({at(3.2, -5.5)})"
        assert at(0.0, WALL_Z + 0.1) == 4, f"the wall is a solid structure ({at(0.0, WALL_Z + 0.1)})"
        assert at(2.0, -1.0) == 1 and at(-4.5, -1.0) == 2, "the lawn and the paving as seen"
        assert at(5.0, WALL_Z + 0.1) == 4, f"the wall's east end, by ARCore's plane where the labels saw nothing ({at(5.0, WALL_Z + 0.1)})"
        assert at(5.8, -5.0) != 4, "the fence's plane is not a wall"
        assert "ARCORE'S SURFACES: 2 walls, 1 of them" in r.stdout, "the surfaces' line"
        sj = json.load(open(os.path.join(tmp, "structures.json")))
        sk = np.frombuffer(zlib.decompress(base64.b64decode(sj["kinds"])), np.uint8).reshape(sj["h"], sj["w"])
        tp = np.frombuffer(zlib.decompress(base64.b64decode(sj["tops"])), np.uint8).reshape(sj["h"], sj["w"])
        sat = lambda a, x, z: a[int(np.floor(-z / c)) - sj["j0"], int(np.floor(x / c)) - sj["i0"]]
        assert sat(sk, 3.2, -5.5) == 5 and abs(sat(tp, 3.2, -5.5) - 6) <= 1, "the deck's boards at 0.6 m for the fused model"
        assert sat(sk, 0.0, WALL_Z + 0.1) == 4 and sat(tp, 0.0, WALL_Z + 0.1) >= 25, "the wall's top for the fused model"
        assert sat(sk, 2.0, -1.0) == 0, "the lawn: looked at, no claim"
        assert at(-1.0, -7.5) != 4, f"a trunk only the walk's points called building is not solid ({at(-1.0, -7.5)})"
        assert at(3.0, -3.4) == 6, f"the pool, its own kind ({at(3.0, -3.4)})"
        assert at(3.0, -2.0) != 6 and at(3.0, -4.6) != 6, "the pool no bigger than it is (the lawn before it, the deck behind it)"
        kinds = np.bincount(g.ravel(), minlength=11)
        print("surfaces selftest: ok;", ", ".join(f"{k}: {v}" for k, v in enumerate(kinds) if v))
        return g


def fill_height():
    """A wall beside a gable: the inside between them stands as high as the solid squares nearest it, not as the tallest within 8 ft"""
    b, t = np.zeros((30, 30), bool), np.zeros((30, 30)); b[5:25, 5] = b[5, 5:25] = True; t[b] = 5.; b[12, 12] = True; t[12, 12] = 8.5; f = np.zeros_like(b); f[6:12, 6:12] = True
    now, was = S.fill_top(b, t, f, 8), S.fill_top(b, t, f, 8, near=0)
    assert now[7, 7] == 5 and was[7, 7] == 8.5 and now[5, 5] == 5 and now[12, 12] == 8.5 and S.fill_top(b & False, t, f, 8)[7, 7] == 0, (now[7, 7], was[7, 7])
    print("a building's never-seen inside as high as what stands nearest it: ok")


if __name__ == "__main__":
    main()


# A FENCE IS A LINE (cloud_study.thin_pieces, the study word fence): a line that turns a corner is kept whole, a blob
# and a stub are not, and its length is its squares
def _fence_lines_test():
    import cloud_study as CS
    m = np.zeros((60, 60), bool); m[10, 5:40] = True; m[10:30, 40] = True; m[40:50, 40:50] = True; m[55, 2:5] = True
    thin, k, kk, ln = CS.thin_pieces(m, 0.3048)
    assert (k, kk) == (3, 1) and thin[10, 20] and thin[25, 40] and not thin[45, 45] and not thin[55, 3], (k, kk)
    assert 50 <= ln <= 60, ln
    said = CS.fence_said([("a", m), ("b", m)], np.zeros_like(m), 0.3048)
    assert "within 2 ft of b 100%" in said[1], said[1]
    # the trial's rule: a fence named along half of it (1), one not named (2), a house's wall with taller cells beside
    # it (none), a line right by a built square (none), a line the name alone says (3)
    n = np.zeros((80, 80), np.int64); top = np.zeros((80, 80)); tall = np.zeros((80, 80), bool); off = np.ones((80, 80), bool); named = np.zeros((80, 80), bool)
    for r in (10, 20, 30, 40):
        n[r, 5:45] = 6; top[r, 5:45] = 1.5
    named[11, 5:25] = True; tall[29:32, 5:45] = True; off[39:42, :] = False; named[60, 5:45] = True
    n[50, 5:45] = 6; top[50, 5:45] = 0.4                                    # a planter's edge: too low
    g, shape = CS.fence_trial(n, top, tall, off, named, 0.3048)
    assert (g[10, 5:45] == 1).all() and (g[20, 5:45] == 2).all() and not g[30].any() and not g[40].any() and not g[50].any() and (g[60, 5:45] == 3).all(), [int(g[r, 20]) for r in (10, 20, 30, 40, 50, 60)]
    print(f"a fence is a line: ok ({ln:.0f} ft of line from 55 squares; the blob and the stub left out; named, unnamed, a wall, by a building, too low, name alone told apart)")


_fence_lines_test()


# THE GROUND UNDER THE FEET (cloud_study.feet_said, bridge 11): the phone 5 ft over the plane, the depth 2 in high near
# and 6 in high far; a record with nothing usable is passed over
def _feet_test():
    import cloud_study as CS
    rng = np.random.default_rng(3); recs = []
    for k in range(200):
        cy = 0.3 + 0.01 * k; py = cy - 1.524
        recs.append([k * 1000.0, 0.0, cy, 0.0, [[0.5, 0.84, 0.0, py, 1.0, 3, 1.5, py + 0.05 + rng.normal(0, 0.01), 1.5], [0.5, 0.62, 0.0, py, 4.5, 3, 4.8, py + 0.15 + rng.normal(0, 0.02), 4.7], [0.25, 0.94, 0.0, py, 0.5, 4, 1.2, None, None]]])
    recs.append("junk")
    said = CS.feet_said(recs)
    assert "200 moments, 600 lines" in said and "in the middle 5.0 ft" in said and "between 4 and 6 ft on 100%" in said, said
    assert "within 6.5 ft (200 lines) +2.0 in" in said and "farther (200 lines) +5.9 in" in said, said
    assert CS.feet_said([]) is None
    print("the ground under the feet: ok (the phone 5.0 ft over the plane; the depth 2 in high near, 6 in far)")


_feet_test()


# A SMALL TILTED PLANE THROUGH A PICTURE'S GROUND CELLS (cloud_study.local_ground_fit): a 10% slope with an inch of
# noise, a clump of tall grass and a stray depth on it: the plane is the slope, the clump left out; a wall is not ground
def _fit_test():
    import cloud_study as CS
    rng = np.random.default_rng(5)
    x = rng.uniform(-2, 2, 600); z = rng.uniform(1, 4, 600); y = -1.5 + 0.1 * x + 0.02 * z + rng.normal(0, 0.012, 600)
    y[:40] += 0.25; y[40:45] -= 0.6
    a, b, c, mid, keep, sp = CS.local_ground_fit(np.c_[x, y, z])
    assert abs(a - 0.1) < 0.01 and abs(b - 0.02) < 0.01 and not keep[:45].any() and keep[45:].mean() > 0.95 and sp < 0.02, (a, b, keep[:45].sum(), sp)
    at = lambda px, pz: a * (px - mid[0]) + b * (pz - mid[1]) + c  # noqa: E731
    assert abs(at(0, 2) - (-1.5 + 0.04)) < 0.01, at(0, 2)
    assert CS.local_ground_fit(np.c_[x[:30], y[:30], z[:30]]) is None, "too few cells"
    assert CS.local_ground_fit(np.c_[x, 2.0 * x + rng.normal(0, 0.01, 600), z]) is None, "a wall is not ground"
    print(f"a small plane through a picture's ground: ok (the slope {a:.3f}, the cells {sp * 39.37:.1f} in about it, the tall grass left out)")


_fit_test()


# THE PICTURES TIED TO EACH OTHER (cloud_study.level_pictures): twelve pictures along a path over a 6% slope with a 4
# in step in it, each picture's whole patch 0-3 in too high or low: tied, they agree and the step and the slope stand
def _level_test():
    import cloud_study as CS
    rng = np.random.default_rng(11); cell = 0.3048
    truth = lambda e_, n_: 0.06 * e_ + np.where(e_ > 6.0, 0.10, 0.0)  # noqa: E731
    E, N, Y, Pc, off = [], [], [], [], rng.uniform(-0.075, 0.075, 12)
    for k in range(12):
        e_ = rng.uniform(k * 1.0, k * 1.0 + 3.0, 900); n_ = rng.uniform(0, 3, 900)
        E.append(e_); N.append(n_); Y.append(truth(e_, n_) + off[k]); Pc.append(np.full(900, k))
    E, N, Y, Pc = map(np.concatenate, (E, N, Y, Pc))
    yl, st = CS.level_pictures(E, N, Y, Pc, cell)
    assert st and st["pictures"] == 12 and st["after"] < 0.2 * st["before"] and st["after"] < 0.006, st
    err = (yl - truth(E, N)); err -= np.median(err)
    assert np.percentile(np.abs(err), 90) < 0.02, float(np.percentile(np.abs(err), 90))
    lo, hi = np.median(yl[(E > 5.4) & (E < 5.9)]), np.median(yl[(E > 6.1) & (E < 6.6)])
    assert 0.10 < hi - lo < 0.19, (hi - lo)
    assert CS.level_pictures(E[:900], N[:900], Y[:900], Pc[:900], cell)[1] is None, "one picture: nothing to tie"
    print(f"the pictures tied to each other: ok (pairs apart {st['before'] * 39.37:.1f} in before, {st['after'] * 39.37:.2f} after; the step kept: {(hi - lo) * 39.37:.1f} in across it)")


_level_test()


def _thin_test():
    """A wall thinned across its own run (surfaces.py THIN_ACROSS, on trial): off, the old rule to the square; on, less past the wall
    and no less of the wall, though half of it was seen eight times less than the other."""
    import surfaces as SF
    from scipy import ndimage
    assert SF.THIN_ACROSS == 0.0, "off unless TUNE_NEW asks"
    r0 = np.random.default_rng(0); n = r0.integers(0, 300, (60, 70)); st = n > 200
    assert (SF.smear_of(st, n, 0.2) == (st & (n < 0.2 * ndimage.maximum_filter(np.where(st, n, 0), size=5)))).all()
    said = []
    for ang in (0, 20, 45, 70, 110):
        a, L = np.radians(ang), 40
        t = np.r_[r0.uniform(0, L / 2, 20000), r0.uniform(L / 2, L, 2500)]; o = r0.normal(0, 1.0, len(t)); m = np.zeros((90, 90))
        np.add.at(m, ((45 + (t - 20) * np.sin(a) + o * np.cos(a)).astype(int), (45 + (t - 20) * np.cos(a) - o * np.sin(a)).astype(int)), 1); st = m >= 20
        r, c = np.indices(m.shape) + 0.5; al = (c - 45) * np.cos(a) + (r - 45) * np.sin(a) + 20; of = -(c - 45) * np.sin(a) + (r - 45) * np.cos(a)
        got = []
        for T in (0.0, 0.7):
            q = st & ~SF.smear_of(st, m, 0.2, T) & (al > 0) & (al < L)
            got.append(((q & (np.abs(of) > 1)).sum() / L, np.mean([(q & (np.abs(al - k - 0.5) < 0.7) & (np.abs(of) < 1)).any() for k in range(L)])))
        assert got[1][0] < 0.3 * got[0][0] and got[1][1] >= got[0][1], (ang, got); said.append(got)
    print(f"a wall thinned across its run: ok (past the wall {np.mean([g[0][0] for g in said]):.2f} sq ft a foot before, {np.mean([g[1][0] for g in said]):.2f} after; the wall found {np.mean([g[0][1] for g in said]):.0%} and {np.mean([g[1][1] for g in said]):.0%})")


_thin_test()


def _fill_height_test():
    """A wall beside a gable: the inside between them stands as high as the solid squares nearest it, not as the tallest within 8 ft (docs/TWIN-TUNING.md 6.28)"""
    import surfaces as SF
    b, t = np.zeros((30, 30), bool), np.zeros((30, 30)); b[5:25, 5] = b[5, 5:25] = True; t[b] = 5.; b[12, 12] = True; t[12, 12] = 8.5; f = np.zeros_like(b); f[6:12, 6:12] = True
    now, was = SF.fill_top(b, t, f, 8), SF.fill_top(b, t, f, 8, near=0)
    assert now[7, 7] == 5 and was[7, 7] == 8.5 and now[5, 5] == 5 and now[12, 12] == 8.5 and SF.fill_top(b & False, t, f, 8)[7, 7] == 0, (now[7, 7], was[7, 7])
    print("a building's never-seen inside as high as what stands nearest it: ok")


_fill_height_test()


# WHAT THE LIDAR MAY NOT DECIDE ALONE (2026-12-25, docs/LIDAR-GATES.md rows 2, 5, 6, 7, 8, 10, 12, 21): a drawn yard of small lots 14 m apart, each a
# case of its own, walked once and drawn by its pictures; surfaces.py run with no study word beside the default's, then with each new one
LOTS = {}


def _yard():
    """-> (boxes, views, lidar shapes, plant boxes, planes). A box: x0, x1, n0, n1, y0, y1 (metres east, north, up), what. A lidar shape: x0, x1, n0, n1, kind, top."""
    B, V, Ls, Pl, Pn = [], [], [], [], []
    names = ["gone", "stands", "porch", "halfseen", "maple", "spruce", "post", "gazebo", "screened", "halfdeck", "decwall", "lowwall", "carport", "strip", "plane"]
    for i, nm in enumerate(names):
        LOTS[nm] = (7.0 + 14 * (i % 5), 7.0 + 14 * (i // 5))
    box = lambda nm, x0, x1, n0, n1, y0, y1, what: B.append((LOTS[nm][0] + x0, LOTS[nm][0] + x1, LOTS[nm][1] + n0, LOTS[nm][1] + n1, y0, y1, what))  # noqa: E731
    lid = lambda nm, x0, x1, n0, n1, k, t: Ls.append((LOTS[nm][0] + x0, LOTS[nm][0] + x1, LOTS[nm][1] + n0, LOTS[nm][1] + n1, k, t))  # noqa: E731

    def look(nm, eye, to):
        x, n = LOTS[nm]; V.append(([x + eye[0], eye[2] if len(eye) > 2 else 1.5, -(n + eye[1])], [x + to[0], to[2], -(n + to[1])]))

    def ring(nm, r, up, k=12, frm=0, till=360, at=(0, 0)):
        for a in np.radians(np.linspace(frm, till, k, endpoint=till - frm < 360)):
            look(nm, (at[0] + r * np.cos(a), at[1] + r * np.sin(a)), (at[0], at[1], up))
    # 1 a garage of 13 by 13 ft, 10 ft tall, in the lidar and gone: the lawn walked round and over, looking down and up
    lid("gone", -2, 2, -2, 2, 1, 3.0); ring("gone", 4.0, 0.3, 16); ring("gone", 4.0, 2.6, 16); ring("gone", 1.0, 3.4, 12)
    # 2 the same, standing
    lid("stands", -2, 2, -2, 2, 1, 3.0); box("stands", -1.6, 1.6, -1.6, 1.6, 0, 2.6, "wall"); ring("stands", 4.6, 0.8, 16); ring("stands", 4.6, 2.4, 16)
    # 3 a porch's roof on its posts, looked at under and from under; 13 its like, nobody ever looking up (a carport)
    for nm in ("porch", "carport"):
        lid(nm, -2, 2, -2, 2, 1, 2.8); box(nm, -2, 2, -2, 2, 2.5, 2.8, "roof"); ring(nm, 3.6, 0.0, 16)
    ring("porch", 2.6, 2.3, 16)
    box("carport", 2.3, 2.45, -1.5, 1.5, 0, 1.4, "wall")                 # ...and a low fence a foot off that roof's edge
    # 4 a garage gone, its west half behind a hedge taller than the walker, walked past on the east alone
    lid("halfseen", -3, 3, -2, 2, 1, 3.0); box("halfseen", -0.3, 0.0, -2.5, 2.5, 0, 2.6, "tree"); ring("halfseen", 2.6, 0.2, 9, -70, 70, at=(0.8, 0)); ring("halfseen", 2.6, 2.8, 9, -70, 70, at=(0.8, 0))
    Pl += [(-0.3, 0.0, -2.5, 2.5, 0, 26, "halfseen")]
    # 5 a house under a maple, a hedge all round it, so that no wall was seen: plant over all of it, higher than its roof
    lid("maple", -2, 2, -2, 2, 1, 3.0); box("maple", -1.7, 1.7, -1.7, 1.7, 0, 3.0, "wall")
    for x0, x1, n0, n1 in ((-2.4, 2.4, -2.4, -2.0), (-2.4, 2.4, 2.0, 2.4), (-2.4, -2.0, -2.4, 2.4), (2.0, 2.4, -2.4, 2.4)):
        box("maple", x0, x1, n0, n1, 0, 3.1, "tree"); Pl.append((x0, x1, n0, n1, 0, 30, "maple"))
    Pl.append((-2, 2, -2, 2, 36, 60, "maple")); ring("maple", 4.6, 1.2, 16)
    # 6 a tree the lidar calls a shed: its branches from 6 ft up, bare lawn under it
    lid("spruce", -1.6, 1.6, -1.6, 1.6, 1, 5.0); box("spruce", -1.6, 1.6, -1.6, 1.6, 1.9, 5.0, "tree"); Pl.append((-1.6, 1.6, -1.6, 1.6, 19, 40, "spruce")); ring("spruce", 3.6, 0.0, 16); ring("spruce", 1.0, 0.0, 6)
    # 7 a post a foot square, seen from all round; and a stray lump seen from one spot by two pictures
    box("post", -2.0, -1.7, -0.15, 0.15, 0, 2.2, "wall"); ring("post", 2.6, 1.1, 8, at=(-1.85, 0)); box("post", 3.0, 3.3, 3.0, 3.3, 0, 1.5, "wall")
    look("post", (5.6, 3.1), (3.1, 3.1, 0.9)); look("post", (5.6, 3.2), (3.1, 3.1, 0.9))
    # 8 a gazebo no lidar has: a roof on four posts
    box("gazebo", -1.5, 1.5, -1.5, 1.5, 2.4, 2.6, "roof"); ring("gazebo", 2.6, 2.2, 14); ring("gazebo", 3.6, 1.0, 10)
    for x in (-1.5, 1.2):
        for n in (-1.5, 1.2):
            box("gazebo", x, x + 0.3, n, n + 0.3, 0, 2.4, "wall")
    # 9 a screened porch: boards 20 in up under a roof the lidar has as a building
    lid("screened", -2, 2, -2, 2, 1, 3.4); box("screened", -2, 2, -2, 2, 0, 0.5, "deck"); box("screened", -2, 2, -2, 2, 3.1, 3.4, "roof"); ring("screened", 3.8, 0.3, 16)
    # 10 a low shape of the lidar's 26 ft long, only its east half ever seen
    lid("halfdeck", -4, 4, -1.5, 1.5, 4, 0.6); box("halfdeck", -4, 4, -1.5, 1.5, 0, 0.6, "deck"); ring("halfdeck", 2.8, 0.4, 9, -60, 60, at=(1.6, 0))
    # 11 a low shape the walks call a deck, with a wall of its own standing beside the boards
    lid("decwall", -2.5, 2.5, -2, 2, 4, 0.7); box("decwall", -2.5, 0.6, -2, 2, 0, 0.7, "deck"); box("decwall", 1.6, 1.9, -1.9, 1.9, 0, 2.4, "wall"); ring("decwall", 4.2, 0.8, 16)
    # 12 a wall 6 ft 6 in tall under a lidar top of 16 ft, clear sky over it
    lid("lowwall", -2, 2, -2, 2, 1, 5.0); box("lowwall", -1.7, 1.7, -1.7, 1.7, 0, 2.0, "wall"); ring("lowwall", 4.4, 1.6, 16); ring("lowwall", 4.6, 3.0, 16)
    # 14 a ceiling of ARCore's over open lawn, no picture naming a roof there; 15 a wall by its plane, the labels along a third of it only
    Pn += [[1, ("strip", [(-1, -1, 2.6), (1, -1, 2.6), (1, 1, 2.6), (-1, 1, 2.6)])], [2, ("plane", [(-4, 0, 0), (4, 0, 0), (4, 0, 2.4), (-4, 0, 2.4)])]]
    ring("strip", 3.0, 0.2, 8); lid("plane", -2, 2, 0, 3, 1, 3.0); box("plane", -1.6, 1.6, 0, 0.3, 0, 2.4, "wall"); ring("plane", 3.4, 1.1, 5, 230, 310)
    return B, V, Ls, Pl, Pn


SEM = {"wall": 2, "roof": 2, "deck": 7, "tree": 3}                       # the phone's own label: building, structure, tree
ADE_K = {"wall": 8, "roof": 10, "deck": 9, "tree": 6}
YK = ["sky", "grass", "building", "deck", "tree"]


def draw_walk(d, B, V, Pn, shift=(0, 0), fit=None, size=(70, 42), views=None):
    """A twin folder of the yard: the walk's kept ground points and what each picture's depth, labels and sky come to."""
    os.makedirs(d)
    xs, ns = np.meshgrid(np.arange(0, size[0], 0.15) + 0.07, np.arange(0, size[1], 0.15) + 0.07); xs, ns = xs.ravel(), ns.ravel()
    under = np.zeros(len(xs), bool)
    for x0, x1, n0, n1, y0, y1, what in B:
        if y0 < 0.1:
            under |= (xs >= x0) & (xs <= x1) & (ns >= n0) & (ns <= n1)
    xs, ns = xs[~under], ns[~under]
    recs = np.zeros((len(xs), 6), np.float32); recs[:, 0] = np.arange(len(xs)) * 0.001; recs[:, 2] = xs - shift[0]; recs[:, 4] = -(ns - shift[1])
    lab = np.zeros((len(xs), 4), np.uint8); lab[:, 0] = 7
    recs.tofile(os.path.join(d, "cloud-0.bin")); lab.tofile(os.path.join(d, "labels-0.bin"))
    nx, ny = 72, 128; P = persp(); Pi = np.linalg.inv(P); keys, track = [], []
    jj, ii = np.divmod(np.arange(nx * ny), nx); u, v = 2 * (ii + 0.5) / nx - 1, 1 - 2 * (jj + 0.5) / ny
    a4 = np.stack([u, v, -np.ones_like(u), np.ones_like(u)], 1) @ Pi.T; b4 = np.stack([u, v, np.ones_like(u), np.ones_like(u)], 1) @ Pi.T; dc = b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]
    lo = np.array([[b[0], b[4], -b[3]] for b in B]); hi = np.array([[b[1], b[5], -b[2]] for b in B]); hdr = np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8)
    sem_of, ade_of, yk_of = (np.array([t[b[6]] for b in B]) for t in (SEM, ADE_K, {"wall": 2, "roof": 2, "deck": 3, "tree": 4}))
    for i, (eye, to) in enumerate(V if views is None else views):
        C = look_at(eye, to); D = dc @ C[:3, :3].T; D /= np.linalg.norm(D, axis=1, keepdims=True); eye = np.asarray(eye, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            t0, t1 = (lo[None] - eye) / D[:, None], (hi[None] - eye) / D[:, None]
        near, far = np.nanmax(np.minimum(t0, t1), axis=2), np.nanmin(np.maximum(t0, t1), axis=2); hit = np.where((near < far) & (near > 0.05), near, np.inf)
        k = hit.argmin(1); tb = hit[np.arange(len(k)), k]; tg = np.where(D[:, 1] < -1e-6, -eye[1] / np.minimum(D[:, 1], -1e-6), np.inf); on_b = tb < tg; dist = np.minimum(tb, tg)
        sky = ~np.isfinite(dist); seen = dist < 12
        name = f"key-{i:04d}.jpg"; C2 = C.copy(); C2[0, 3] -= shift[0]; C2[2, 3] += shift[1]
        keys.append({"name": name, "t": 1.0 + i, "view": C2.T.ravel().tolist(), "proj": P.T.ravel().tolist()}); track.append([1.0 + i, 0, *C2[:3, 3], 0, 0, 0, 0, 0])
        sem, ade, yk = np.where(on_b, sem_of[k], 6), np.where(on_b, ade_of[k], 1), np.where(sky, 0, np.where(on_b, yk_of[k], 1))
        np.concatenate([[nx, ny], np.where(seen, np.round(np.where(seen, dist, 0) * 1000), 0), np.where(seen, 255, 0)]).astype("<u2").tofile(os.path.join(d, name.replace(".jpg", ".rdepth")))
        np.concatenate([hdr, np.where(seen, sem, 0).astype(np.uint8), np.full(nx * ny, 255, np.uint8)]).tofile(os.path.join(d, name.replace(".jpg", ".sem")))
        np.concatenate([hdr, np.where(seen, ade, 0).astype(np.uint8)]).tofile(os.path.join(d, name.replace(".jpg", ".ade"))); np.concatenate([hdr, yk.astype(np.uint8)]).tofile(os.path.join(d, name.replace(".jpg", ".yk")))
    json.dump(keys, open(os.path.join(d, "keys-0.json"), "w")); json.dump({"kinds": YK}, open(os.path.join(d, "yard-kinds.json"), "w")); np.array(track, np.float32).tofile(os.path.join(d, "track-0.bin"))
    json.dump({"v": 1, "planes": [[i + 1, kd, 0, [c for e, n, y in pts for c in (LOTS[nm][0] + e - shift[0], y, -(LOTS[nm][1] + n - shift[1]))]] for i, (kd, (nm, pts)) in enumerate(Pn)]}, open(os.path.join(d, "planes.json"), "w"))
    json.dump(fit or {"ok": True, "T": {"theta": 0, "tx": 0, "ty": 0, "s": 1}, "n": 3, "worstM": 0.1}, open(os.path.join(d, "fit.json"), "w"))


def yard_files(tmp, Ls, Pl, size=(70, 42)):
    c = 0.3048; w, h = int(size[0] / c) + 1, int(size[1] / c) + 1; k, t = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)
    x, n = np.meshgrid((np.arange(w) + 0.5) * c, (np.arange(h) + 0.5) * c)
    for x0, x1, n0, n1, kd, top in Ls:
        m = (x >= x0) & (x <= x1) & (n >= n0) & (n <= n1); k[m] = kd; t[m] = round(top * 10)
    enc = lambda a: base64.b64encode(zlib.compress(a.tobytes(), 9)).decode()  # noqa: E731
    json.dump({"v": 1, "cellM": c, "i0": 0, "j0": 0, "w": w, "h": h, "enc": "zlib+base64", "kinds": enc(k), "tops": enc(t)}, open(os.path.join(tmp, "yard-lidar.json"), "w"))
    bx = []
    for x0, x1, n0, n1, lo, hi, nm in Pl:
        a, b = LOTS[nm]; bx += [[int(i), int(j), lo, hi] for j, i in zip(*np.nonzero((x >= a + x0 - 0.1) & (x <= a + x1 + 0.1) & (n >= b + n0 - 0.1) & (n <= b + n1 + 0.1)))]
    json.dump({"cellM": c, "boxes": bx}, open(os.path.join(tmp, "yard-plants.json"), "w"))


# the study words that were live before 2026-12-25, when five of the words tested here became the default: the drawn yards are asked each word off and on, beside these
WAS = "hreg-apply sky-label sky-apply rim-apply far-apply tree-near tree-agree=4 built-on-map-apply trust-apply trust-tree=0.25 trust-built dedupe"
LIVE = "solid-seen tree-by-look small-by-look tops-by-look seen-tops"


def run_yard(tmp, dirs, study, tool="surfaces.py", old=None, new=None, cloud=True, lidar=None, more=()):
    """surfaces.py on the yard with these study words -> (what it printed, at(lot, east, north) -> (the map's kind, the fused model's, its top dm), its files' bytes)"""
    o = os.path.join(tmp, "out"); os.makedirs(o, exist_ok=True); out = os.path.join(o, "surfaces-map.json"); study = WAS if study is None else None if study == "live" else re.sub(r"\bdefault\b", WAS, study)
    env = {k: v for k, v in os.environ.items() if k not in ("SURF_STUDY", "TUNE_OLD", "TUNE_NEW")}; env.update({"SURF_STUDY": study} if study is not None else {}); env.update({"TUNE_OLD": old} if old else {}); env.update({"TUNE_NEW": new} if new else {})
    r = subprocess.run([sys.executable, os.path.join(HERE, tool), *dirs, "--ade", "--keep", out, "--lidar", lidar or os.path.join(tmp, "yard-lidar.json"), *more, "--plants", os.path.join(tmp, "yard-plants.json"), *(["--cloud", os.path.join(o, "c.bin")] if cloud else [])], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[-3000:]
    j, s = json.load(open(out)), json.load(open(os.path.join(o, "structures.json"))); un = lambda q, f: np.frombuffer(zlib.decompress(base64.b64decode(q[f])), np.uint8).reshape(q["h"], q["w"])  # noqa: E731
    g, k, t = un(j, "kinds"), un(s, "kinds"), un(s, "tops")

    def at(nm, x, n):
        c = j["cellM"]; a, b = int(np.floor((LOTS[nm][1] + n) / c)) - j["j0"], int(np.floor((LOTS[nm][0] + x) / c)) - j["i0"]
        return int(g[a, b]), int(k[a, b]), int(t[a, b])
    return r.stdout, at, (open(out, "rb").read(), open(os.path.join(o, "structures.json"), "rb").read())


def cloud_kinds(path):
    """The together file's points -> (metres on the map east, north, up; kind; what the map used it for)"""
    import gzip
    b = gzip.open(path).read(); hl = int(np.frombuffer(b[4:8], "<u4")[0]); hd = json.loads(b[8:8 + hl]); o = 8 + hl + (-(8 + hl) % 4); n = hd["n"]
    P = np.frombuffer(b[o:o + 6 * n], "<i2").reshape(-1, 3) / 100.0 + [*hd["middle"][:2], 0]; o += 6 * n + (-(6 * n) % 4); K = np.frombuffer(b[o:o + 4 * n], np.uint8).reshape(-1, 4)[:, 3]; o += 4 * n
    return P, K, np.frombuffer(b[o:o + n], np.uint8)


def _look_test():
    with tempfile.TemporaryDirectory() as tmp:
        B, V, Ls, Pl, Pn = _yard(); yard_files(tmp, Ls, Pl); one = os.path.join(tmp, "w-1"); draw_walk(one, B, V, Pn)
        fence = lambda b: (lambda j, a, f: "fence" in j and f[a] > 0)(*(lambda j: (j, (int(np.floor((LOTS["carport"][1]) / j["cellM"])) - j["j0"], int(np.floor((LOTS["carport"][0] + 2.35) / j["cellM"])) - j["i0"]),  # noqa: E731
            np.frombuffer(zlib.decompress(base64.b64decode(j["fence"])), np.uint8).reshape(j["h"], j["w"]) if "fence" in j else None))(json.loads(b)))
        near = lambda P, nm, x, n: (np.abs(P[:, 0] - LOTS[nm][0] - x) < 0.35) & (np.abs(P[:, 1] - LOTS[nm][1] - n) < 0.35) & (P[:, 2] > 0.6)  # noqa: E731
        # AS IT STANDS (no word): what the rules by the lidar's shapes make of each
        _s0, a0, f0 = run_yard(tmp, [one], None); c0 = cloud_kinds(os.path.join(tmp, "out", "c.bin"))
        assert a0("gone", 0, 0)[0] == 4 and a0("maple", 0, 0)[1] == 6 and a0("spruce", 0, 0)[1] == 6 and a0("post", -1.85, 0)[0] == 1 and a0("gazebo", 0, 0)[0] == 1 and a0("screened", 0, 0)[0] == 4, "today's rules on the drawn yard"
        assert a0("porch", 0, 0)[0] == 4 and a0("halfdeck", -3.5, 0)[0] == 5 and a0("decwall", 1.9, 0)[0] == 5 and a0("lowwall", 1.5, 0)[2] == 50 and a0("plane", -3, -0.1)[0] == 1 and not fence(f0[0]), "today's rules on the drawn yard, the rest"
        assert (c0[1][near(c0[0], "post", -1.85, 0)] == 7).mean() > 0.9, "today a post the map has no square for is called other"
        # ROWS 2, 7, 21
        s1, a1, f1 = run_yard(tmp, [one], "default solid-seen small-by-look tops-by-look fence-anywhere")
        for x in (-1.9, 0, 1.7):
            assert a1("gone", x, 0)[:2] == (1, 6) and a1("gone", 0, x)[:2] == (1, 6), f"a garage gone since the flight: lawn, and not built here ({a1('gone', x, 0)})"
        for x in np.arange(-2.2, 2.3, 0.3):
            for n in np.arange(-2.2, 2.3, 0.3):
                assert a1("stands", x, n)[:2] == a0("stands", x, n)[:2], f"the garage that stands is as it was ({x:.1f}, {n:.1f}: {a0('stands', x, n)}, {a1('stands', x, n)})"
        assert a1("porch", 0, 0)[:2] == (7, 0) and a1("carport", 0, 0)[:2] == (7, 0), f"the ground seen under a roof takes no roof away ({a1('porch', 0, 0)}, {a1('carport', 0, 0)})"
        assert a1("halfseen", -1.5, 0) == a0("halfseen", -1.5, 0) and a1("halfseen", -1.5, 0)[0] == 4 and a1("halfseen", 1.0, 0)[1] == 6, "of a garage gone, the half behind the hedge, never looked at, stays the lidar's"
        assert a1("post", -1.85, 0)[:2] == (4, 4) and a1("post", 3.15, 3.15)[0] == 1, f"a post seen from all round stands; a lump two pictures saw from one spot does not ({a1('post', -1.85, 0)}, {a1('post', 3.15, 3.15)})"
        assert a1("decwall", 1.9, 0)[:2] == (4, 4) and a1("decwall", -1, 0)[:2] == (5, 5), "a wall on a low shape of the lidar's called a deck is a wall, the boards beside it boards"
        assert a1("plane", -3, -0.1)[0] == 4, "a wall by its plane, past the lidar's corner"
        assert 15 <= a1("lowwall", 1.6, 0)[2] <= 22 and a1("lowwall", 0, 0)[2] == 50, f"a wall as high as it was seen, what was not seen as before ({a1('lowwall', 1.6, 0)})"
        assert fence(f1[0]), "the fence beside a lidar roof's edge"
        # ROWS 5, 6, 8, 10
        s2, a2, f2 = run_yard(tmp, [one], "default tree-by-look roof-by-look deck-by-look built-on-map-plants"); c2 = cloud_kinds(os.path.join(tmp, "out", "c.bin"))
        assert a2("maple", 0, 0)[:2] == (4, 4) and a2("spruce", 0, 0)[1] == 6, f"a house under a tree nobody saw through stays; a tree the lidar calls a shed goes ({a2('maple', 0, 0)}, {a2('spruce', 0, 0)})"
        assert a2("gone", 0, 0)[0] == 4, "a building with no plant over it is not this word's"
        assert a2("gazebo", 0, 0)[0] == 7 and a2("gazebo", 0, 0)[2] == 0 and a2("strip", 0, 0)[0] == 1, f"a gazebo no lidar has: a roof over open air; a ceiling nobody named, with nothing under it, none ({a2('gazebo', 0, 0)}, {a2('strip', 0, 0)})"
        assert a2("screened", 0, 0)[:2] == (7, 0), f"a screened porch's boards: open under a roof, and no claim to the fused model that would take the roof away ({a2('screened', 0, 0)})"
        assert a2("halfdeck", 1, 0)[0] == 5 and a2("halfdeck", -3.5, 0)[0] == 4, "a deck where its boards were seen, the lidar's own word past that"
        assert (c2[1][near(c2[0], "post", -1.85, 0)] == 8).mean() > 0.9, "a post keeps its name in the 3D file"
        # ROW 12, and all of them at once: a second walk that may be 20 in out of place, 1 ft east of where it should be. What it saw of the lump, the first walk saw too; what it alone saw is nowhere
        two = os.path.join(tmp, "w-2"); lone = (LOTS["strip"][0] - 3, LOTS["strip"][0] + 3, LOTS["strip"][1] + 4.0, LOTS["strip"][1] + 4.3, 0, 2.0, "wall"); V2 = []
        for a in np.radians(np.arange(0, 360, 45)):
            for (nm, x, n, r) in (("post", 3.15, 3.15, 2.4), ("strip", 0, 4.15, 3.4)):
                e_, n_ = LOTS[nm][0] + x, LOTS[nm][1] + n; V2.append(([e_ + r * np.cos(a), 1.5, -(n_ + r * np.sin(a))], [e_, 0.8, -n_]))
        draw_walk(two, B + [lone], V2, [], shift=(-0.3, 0), fit={"ok": True, "T": {"theta": 0, "tx": 0, "ty": 0, "s": 1}, "n": 3, "worstM": 0.5}); words = "solid-seen tree-by-look small-by-look roof-by-look deck-by-look built-on-map-plants tops-by-look fence-anywhere"
        s3, a3, f3 = run_yard(tmp, [one, two], f"default {words}"); s4, a4, f4 = run_yard(tmp, [one, two], f"default {words} loose-built")
        assert a3("post", 3.15, 3.15)[0] == 1 and a4("post", 3.15, 3.15)[0] == 4, f"what a walk out of place saw beside another's: a second witness ({a3('post', 3.15, 3.15)}, {a4('post', 3.15, 3.15)})"
        assert all(a4("strip", x, 4.15)[0] != 4 for x in np.arange(-3, 3, 0.3)), "what a walk out of place alone saw stands nowhere"
        all_ = {nm: a4(nm, x, n) for nm, x, n in (("gone", 0, 0), ("stands", 0, 0), ("maple", 0, 0), ("spruce", 0, 0), ("porch", 0, 0), ("screened", 0, 0), ("gazebo", 0, 0))}; post_ = max(a4("gazebo", x, n)[1] == 4 and a4("gazebo", x, n)[0] == 4 for x in (1.2, 1.5) for n in (1.2, 1.5))
        assert all_["gone"][1] == 6 and all_["stands"][1] == 4 and all_["maple"][1] == 4 and all_["spruce"][1] == 6 and all_["porch"][0] == 7 and all_["screened"][0] == 7 and all_["gazebo"][0] == 7 and post_, f"all of them at once ({all_}, {post_})"
        # NOBODY LOOKED WITHOUT THE SIGHT LINES, and TUNE_OLD turns any word back, to the byte
        s5, a5, f5 = run_yard(tmp, [one], "default solid-seen", cloud=False)
        assert a5("gone", 0, 0)[0] == 4 and "nobody looked" in s5, "without --cloud there are no sight lines and the lidar stays"
        _s6, _a6, f6 = run_yard(tmp, [one], f"default {words} loose-built", old="solidseen treebylook smallbylook roofbylook deckbylook builtonmapplants topsbylook fenceanywhere loosebuilt")
        assert f6 == f0, "every word turned back by TUNE_OLD: the map and the built things to the byte"
        # WHAT RUNS WITH NO WORD AT ALL is the words of before and the five, and each of the five has its way back
        f7, f8, f9 = run_yard(tmp, [one], "live")[2], run_yard(tmp, [one], f"default {LIVE}")[2], run_yard(tmp, [one], "live", old=LIVE.replace("-", ""))[2]
        assert f7 == f8 and f7 != f0 and f9 == f0, "the live rules are the ones named here, and TUNE_OLD gives back the ones before"
        r = subprocess.run([sys.executable, "-c", "import sys; sys.argv = ['x']; sys.path.insert(0, %r); import surfaces as S; print(sorted(S.STUDY))" % HERE], capture_output=True, text=True, env={**{k: v for k, v in os.environ.items() if k != "SURF_STUDY"}, "TUNE_OLD": "treeagree pool, skyapply"})
        assert r.returncode == 0 and "tree-agree" not in r.stdout and "'sky-apply'" not in r.stdout and "dedupe" in r.stdout, (r.stdout, r.stderr[-500:])
        for l_ in (s1 + s2 + s4).splitlines():
            if any(w_ in l_ for w_ in ("-by-look)", "SAW THROUGH", "(loose-built)")):
                print("  (the drawn yard) " + l_.strip()[:330])
        print("surfaces selftest, what the lidar may not decide alone: ok (a garage gone, a porch, a house under a maple, a tree called a shed, a post, a gazebo, a screened porch, half a deck, a low wall, a fence, a walk out of place; each off and on)")


def _look_far_test():
    """What the drawn yard above did not ask (2026-12-25): a walk out of place opens no shed that stands and makes no wall; shrubs under a house's eaves do not make it a tree"""
    keep = dict(LOTS); LOTS.clear(); LOTS["a"] = (8.0, 8.0); size = (16, 16); fit = lambda m: {"ok": True, "T": {"theta": 0, "tx": 0, "ty": 0, "s": 1}, "n": 3, "worstM": m}  # noqa: E731
    box = lambda x0, x1, n0, n1, y0, y1, w: (8 + x0, 8 + x1, 8 + n0, 8 + n1, y0, y1, w)  # noqa: E731

    def ring(r, up, k=16, at=(0, 0)):
        return [([8 + at[0] + r * np.cos(a), 1.5, -(8 + at[1] + r * np.sin(a))], [8 + at[0], up, -(8 + at[1])]) for a in np.arange(k) * 2 * np.pi / k]

    def kinds(walks, Ls, Pl, words):
        with tempfile.TemporaryDirectory() as tmp:
            yard_files(tmp, Ls, Pl, size=size); ds = []
            for i, (B, V, shift, m, loose) in enumerate(walks):
                ds.append(os.path.join(tmp, f"w-{i + 1}")); draw_walk(ds[-1], B, V, [], shift=shift, fit=fit(m), size=size)
                if loose:                      # every picture of a part nothing tied to the others (twin-onref.mjs), the walk itself laid by them
                    p = os.path.join(ds[-1], "keys-0.json"); K = json.load(open(p)); json.dump([{**k, "loose": True} for k in K], open(p, "w"))
                    p = os.path.join(ds[-1], "fit.json"); J = json.load(open(p)); json.dump({**J, "by": "the walks together"}, open(p, "w"))
            at = run_yard(tmp, ds, words)[1]; c = 0.3048
            return np.array([[at("a", -3.35 + c * b, 3.35 - c * a)[:2] for b in range(22)] for a in range(22)]).transpose(2, 0, 1)
    shed = box(-1.6, 1.6, -1.6, 1.6, 0, 2.6, "wall"); L = [(8 - 2, 8 + 2, 8 - 2, 8 + 2, 1, 3.0)]; look = ring(4.6, 0.8) + ring(4.6, 2.4); away = [([10.0, 1.5, -2.0], [8.5, 0.0, -0.5])] * 3
    # one walk in place that never looked at the shed, one 5 ft out of place (its corners say so; then only its pictures do) that walked round it
    a = kinds([([shed], away, (0, 0), 0.1, 0), ([shed], look, (-1.5, 0), 1.6, 0)], L, [], "default solid-seen"); b = kinds([([shed], away, (0, 0), 0.1, 0), ([box(7.5, 7.7, 7.5, 7.7, 0, 0.2, "wall")], look, (-1.5, 0), 0.6, 1)], L, [], "default solid-seen")
    assert (a[1] == 6).sum() == 0 and (a[0] == 4).sum() == 121, f"a walk out of place opened a shed that stands ({(a[1] == 6).sum()} squares gone)"
    assert (b[1] == 6).sum() == 0, f"pictures nothing tied opened a shed ({(b[1] == 6).sum()} squares gone)"
    # a house under a tree, its walls hidden by shrubs that stand under its eaves, 2 ft inside what the lidar has
    ed = [(-2.0, 2.0, -2.0, -1.6), (-2.0, 2.0, 1.6, 2.0), (-2.0, -1.6, -2.0, 2.0), (1.6, 2.0, -2.0, 2.0)]; P = [(*e, 0, 24, "a") for e in ed] + [(-2, 2, -2, 2, 40, 70, "a")]
    c = kinds([([shed] + [box(*e, 0, 2.4, "tree") for e in ed], ring(4.8, 1.2) + ring(4.8, 2.2), (0, 0), 0.1, 0)], [(8 - 2.3, 8 + 2.3, 8 - 2.3, 8 + 2.3, 1, 3.0)], P, "default solid-seen tree-by-look")
    assert (c[1] == 6).sum() == 0 and (c[0] == 4).sum() >= 160, f"a house whose walls the shrubs under its eaves hide is no tree ({(c[1] == 6).sum()} squares gone)"
    # a second witness: 16 ft out it is none; 20 in out, it is no weight either (a wall it saw much oftener is the wall the other walk placed)
    far = [([12.0, 1.5, -9.1], [9.1, 0.9, -9.1]), ([12.0, 1.5, -9.2], [9.1, 0.9, -9.1])]; none = [(15, 15.5, 15, 15.5, 1, 3.0)]
    d = kinds([([box(1, 1.3, 1, 1.3, 0, 1.6, "wall")], far, (0, 0), 0.1, 0), ([box(-3.5, 3.5, -3.4, -3.1, 0, 2.2, "wall")], ring(4, 1.0, 24, at=(0, -3.2)), (0, 0), 5.0, 0)], none, [], "default small-by-look loose-built")
    assert (d[0] == 4).sum() == 0, "a walk 16 ft out of place is no second witness of a lump"
    W = [box(-2.5, 2.5, 0, 0.3, 0, 2.2, "wall")]; one = (W, ring(3.4, 1.0, 6), (0, 0), 0.1, 0); e, f = kinds([one], none, [], "default small-by-look"), kinds([one, (W, ring(3.4, 1.0, 40), (-0.5, 0.4), 0.7, 0)], none, [], "default small-by-look loose-built")
    assert ((e[0] == 4) & (f[0] != 4)).sum() == 0 and (f[0] == 4).sum() >= 13, f"a witness thinned the wall the walk in place saw ({(e[0] == 4).sum()} squares, {(f[0] == 4).sum()})"
    LOTS.clear(); LOTS.update(keep); print("surfaces selftest, a walk out of place, pictures nothing tied, shrubs under the eaves: ok")


def _seen_test():
    """What the first run on the real lots asked for (2026-12-25): the small pieces take nothing from the house beside them; solid-seen takes whole buildings alone; the tops the walks themselves saw"""
    keep = dict(LOTS); LOTS.clear(); LOTS["a"] = (10.0, 10.0); size = (20, 20); c = 0.3048
    box = lambda x0, x1, n0, n1, y0, y1, w: (10 + x0, 10 + x1, 10 + n0, 10 + n1, y0, y1, w)  # noqa: E731
    see = lambda ex, en, x, n, u: ([10 + ex, 1.5, -(10 + en)], [10 + x, u, -(10 + n)])  # noqa: E731

    def run(B, V, Ls, words, planes=(), **k):
        with tempfile.TemporaryDirectory() as tmp:
            yard_files(tmp, [(10 + a, 10 + b, 10 + d, 10 + e, kd, t) for a, b, d, e, kd, t in Ls], [], size=size); one = os.path.join(tmp, "w-1"); draw_walk(one, B, V, [[2, ("a", p)] for p in planes], size=size)
            r, _at, (m, st) = run_yard(tmp, [one], words, **k); j, s_ = json.loads(m), json.loads(st); un = lambda q, f: np.frombuffer(zlib.decompress(base64.b64decode(q[f])), np.uint8).reshape(q["h"], q["w"]).astype(int)  # noqa: E731
            full = lambda q, f, none=0: np.pad(un(q, f), ((40 + q["j0"], 100 - q["j0"] - q["h"]), (40 + q["i0"], 100 - q["i0"] - q["w"])), constant_values=none)  # noqa: E731
            return r, full(j, "kinds"), full(s_, "tops"), full(s_, "seenTops") if "seenTops" in s_ else None, (m, st), full(s_, "kinds")
    at = lambda g, x, n: int(g[40 + int(np.floor((10 + n) / c)), 40 + int(np.floor((10 + x) / c))])  # noqa: E731
    # ROW 7, THE HOUSE THAT SANK TO A PATCH OF ITS WALL: a house 25 ft tall the lidar has in two pieces, 8 ft apart; across the mouth between them a gate 5 ft tall, and of the wall behind it only small patches are seen, over the gate, to 9 ft
    tall = [box(-5, -1.2, 0, 4, 0, 7.6, "wall"), box(1.2, 5, 0, 4, 0, 7.6, "wall"), box(-1.2, 1.2, 0.1, 0.25, 0, 1.5, "wall"), box(-1.2, 1.2, 1.5, 4, 0, 7.6, "wall")]; two = [(-5, -1.2, 0, 4, 1, 7.6), (1.2, 5, 0, 4, 1, 7.6)]
    front = [see(x, -3.2, 0.7 * x, 0.1, u) for x in np.linspace(-4, 4, 12) for u in (0.4, 1.2)]
    _r, k0, t0, _s, _b, _k = run(tall, front, two, "default"); r1, k1, t1, _s, _b, _k = run(tall, front, two, "default small-by-look")
    deep = [(at(t0, x, n), at(t1, x, n)) for x in np.arange(-0.8, 0.9, c) for n in np.arange(1.0, 3.0, c)]
    assert re.search(r"adds \((\d+) sq ft\) \1 stand in the never-seen inside", r1) and "adds (0 " not in r1 and at(t1, 0, 0.15) == at(t0, 0, 0.15) >= 14, "the patches are added, all of them in the house's never-seen inside, and the gate stands"
    assert ((k0 == 4) & (k1 != 4)).sum() == 0 and ((k0 == 4) & (t1 < t0)).sum() == 0, f"no square of the house is lost or lower for the patches ({((k0 == 4) & (k1 != 4)).sum()} lost, {((k0 == 4) & (t1 < t0)).sum()} lower)"
    assert sum(a_ == 76 for a_, _ in deep) > 20 and all(a_ == b_ for a_, b_ in deep), "the house's never-seen inside behind the gate is as high as it was"
    # ... and between small pieces with nothing else near, the inside is theirs: three sides of a bin's shelter 5 ft square, looked at from the front and the sides, the lidar without it (the last box: no ground was ever seen inside)
    bin_ = [box(-0.75, 0.75, -0.75, -0.6, 0, 1.5, "wall"), box(-0.75, -0.6, -0.75, 0.7, 0, 1.5, "wall"), box(0.6, 0.75, -0.75, 0.7, 0, 1.5, "wall"), box(-0.6, 0.6, -0.6, 0.7, 0, 0.01, "deck")]; far = [(-9, -8.7, -9, -8.7, 1, 3.0)]; arc = [see(3.2 * np.cos(a), 3.2 * np.sin(a), 0, -0.3, u) for a in np.radians(np.arange(180, 361, 20)) for u in (0.4, 1.2)]
    _r, k2, _t, _s, _b, _k = run(bin_, arc, far, "default"); _r, k3, t3, _s, _b, _k = run(bin_, arc, far, "default small-by-look")
    assert at(k2, 0, -0.65) != 4 and at(k3, 0, -0.65) == 4 and at(k3, 0, 0) == 4 and 12 <= at(t3, 0, 0) <= 16, f"a shelter of small walls alone: its inside filled, as high as they are ({at(k3, 0, 0)}, {at(t3, 0, 0)} dm)"
    # ROW 2, A HOUSE THAT STANDS, seen under its eaves at one corner alone: a glance takes nothing from it whole; the word of its own takes the squares seen through
    house = [box(-4.2, 4.2, -3.2, 3.2, 0, 4.4, "wall"), box(-5, 5, -4, 4, 4.4, 5.0, "roof")]; lid = [(-5, 5, -4, 4, 1, 5.0)]; past = [see(-7, -1.5 - t, -3.5, -6, u) for t in (0, 0.4, 0.8) for u in (0.0, 0.5)]
    _r, k4, _t, _s, b4, _k = run(house, past, lid, "default"); r5, _k5, _t, _s, b5, _k = run(house, past, lid, "default solid-seen tree-by-look"); r6, k6, _t, _s, _b, s6 = run(house, past, lid, "default solid-seen-squares")
    assert b4 == b5 and "WHOLE (solid-seen, tree-by-look): 0 shapes gone" in r5 and "A SQUARE AT A TIME" not in r5, "a standing house seen through at one corner is as it was, to the byte"
    lost = (k4 == 4) & (k6 != 4)
    assert 0 < lost.sum() < 20 and (k6[lost] == 7).all() and not (s6 == 6).any() and "A SQUARE AT A TIME (solid-seen-squares): 1 shapes" in r6 and "WHOLE (" not in r6, f"solid-seen-squares: the squares seen through are no wall under a roof that stays ({lost.sum()})"
    # ROW 4b, THE TOPS THE WALKS SAW: the same house again (its walls are seen to 13 ft at most), and a deck
    deck = tall + [box(-9, -6, -2, 1, 0, 0.6, "deck")]; look = front + [see(-7.5 + 3 * np.cos(a), -0.5 + 3 * np.sin(a), -7.5, -0.5, 0.5) for a in np.radians(np.arange(150, 331, 20))]
    _r, k7, t7, s7, b7, _k = run(deck, look, two, "default"); r8, k8, t8, s8, b8, sk = run(deck, look, two, "default seen-tops")
    assert s7 is None and b7[0] == b8[0] and (t7 == t8).all() and {k_: v_ for k_, v_ in json.loads(b8[1]).items() if k_ not in ("seenTops", "what")} == {k_: v_ for k_, v_ in json.loads(b7[1]).items() if k_ != "what"}, "seen-tops adds a layer and changes nothing else"
    assert at(t8, -3, 2) == 76 and at(s8, -3, 2) == 0 and at(t8, 0, 2) == 76 and at(s8, 0, 2) == 0, "the lidar's own height, and a filled square's, are not heights a walk saw"
    both, front_ = (sk == 4) & (t8 == 76) & (s8 > 0), [(at(t8, x, 0.02), at(s8, x, 0.02)) for x in np.arange(-3.4, -1.4, c)]      # the wall's side, in the lidar's outline; its front, a foot out of it
    assert both.sum() >= 3 and s8[both].min() >= 14 and s8[both].max() <= 40 and all(a_ == b_ and 20 <= b_ <= 40 for a_, b_ in front_), f"a wall as high as it was seen ({s8[both].tolist()}, {front_})"
    assert np.isin(sk[s8 > 0], (4, 5)).all() and 5 <= at(s8, -7.5, -0.5) <= 7 and at(s8, -7.5, -0.5) == at(t8, -7.5, -0.5) and at(sk, -7.5, -0.5) == 5, f"a deck's boards where they were seen ({at(s8, -7.5, -0.5)} dm)"
    # WHAT THE SECOND READER BROKE (2026-12-25). A branch named built over a shed 7 ft tall: no wall by the walks' own tests, so the shed is seen no higher than the map has it
    shed = [box(-1.5, 1.5, -1.5, 1.5, 0, 2.2, "wall"), box(-0.5, 2.2, -0.2, 0.0, 3.3, 3.5, "wall")]; round_ = [see(4.2 * np.cos(a), 4.2 * np.sin(a), 0, 0, u) for a in np.arange(16) * np.pi / 8 for u in (1.4, 3.0)]
    _r, _k, t9, s9, _b, k9 = run(shed, round_, [(-1.8, 1.8, -1.8, 1.8, 1, 2.4)], "default seen-tops")
    assert (k9 == 4).sum() > 80 and at(s9, -1.4, 1.4) >= 17 and at(s9, 0, -0.1) > 0 and (s9 <= t9).all(), f"a branch over a shed lifts it nowhere ({at(s9, 0, -0.1)} over {at(t9, 0, -0.1)})"
    # ... a gable's wall by ARCore's plane: over each square as high as the outline goes there, not its peak out to the eaves
    gable = [(-3, -2, 0), (3, -2, 0), (3, -2, 3.0), (0, -2, 6.5), (-3, -2, 3.0)]
    _r, _k, _t, s10, _b, _k = run([box(-3, 3, -2, 2, 0, 3.0, "wall")], [see(x, -5.5, 0.8 * x, -2, 1.2) for x in np.linspace(-3, 3, 8)], [(-3.3, 3.3, -2.3, 2.3, 1, 4.5)], "default seen-tops", planes=[gable])
    assert max(at(s10, x, -2) for x in (-2.8, 2.8)) <= 36 and at(s10, 0, -2) >= 60, f"a gable's plane by its outline ({[at(s10, x, -2) for x in np.arange(-2.8, 2.9, 0.7)]})"
    # ... a house and the carport on its end, one shape to the lidar: the air under the carport is no wall, the house's end wall, 10 ft of it, stays and as high
    end = [box(-5, 0, -1.5, 1.5, 0, 3, "wall"), box(0, 4.5, -1.5, 1.5, 2.7, 3.0, "roof")]; both = [(-5, 4.5, -1.5, 1.5, 1, 3.0)]
    into = [see(2.6, n, 0, 0.8 * n, u) for n in np.linspace(-1.3, 1.3, 7) for u in (0.4, 1.4)] + [see(x, d_ * 4, x + 0.3, 0, 0.3) for x in (2.5, 3.5) for d_ in (-1, 1)] + [see(6.5, n, 2.5, 0.3 * n, 0) for n in np.linspace(-1.2, 1.2, 7)]
    _r, k11, t11, _s, _b, _k = run(end, into, both, "default"); r12, k12, t12, _s, _b, _k = run(end, into, both, "default solid-seen"); wall_ = [(at(k11, x, n), at(k12, x, n), at(t11, x, n), at(t12, x, n)) for x in (-0.5, 0.02) for n in np.arange(-0.6, 0.9, c)]
    assert at(k11, 3, 0) == 4 and at(k12, 3, 0) == 7 and "1 seen through under a roof" in r12 and all(a_ == b_ == 4 and h_ == g_ for a_, b_, h_, g_ in wall_), f"a house's end wall under its carport stays, as high as it was ({at(k12, 3, 0)}, {wall_})"
    # ... and a lean-to that is gone off a house that stands, one shape to the lidar, the house's end wall never seen well enough to be a wall by itself: the lean-to goes, the house keeps every square and its height
    off = [see(2.6, 0, 0, 0, 1.2)] + [see(x, d_ * 4, x + 0.2, 0, u) for x in (1.2, 1.8, 2.4, 3.0, 3.6) for d_ in (-1, 1) for u in (0.2, 3.2)] + [see(5.2, n, 2.6, 0.4 * n, u) for n in (-2, -0.8, 0.8, 2) for u in (0.2, 2.6)]; one_ = [(-5, 3.6, -2, 2, 1, 3.0)]
    _r, k13, t13, _s, _b, _k = run([box(-5, 0, -2, 2, 0, 3, "wall")], off, one_, "default"); r14, k14, t14, _s, _b, s14 = run([box(-5, 0, -2, 2, 0, 3, "wall")], off, one_, "default solid-seen")
    house_ = [(at(k13, x, n), at(k14, x, n), at(t13, x, n), at(t14, x, n)) for x in np.arange(-4, 0, c) for n in np.arange(-1.6, 1.7, c)]
    assert at(k13, 2, 0) == 4 and at(s14, 2, 0) == 6 and at(s14, 3, 1) == 6 and "1 shapes gone" in r14 and all(a_ == b_ == 4 and h_ == g_ for a_, b_, h_, g_ in house_), "a lean-to gone off a house that stands takes no square of the house and none of its height"
    LOTS.clear(); LOTS.update(keep)
    for l_ in (r1 + r6 + r8).splitlines():
        if any(w_ in l_ for w_ in ("SMALL SOLIDS", "small-by-look adds", "SAW THROUGH", "(seen-tops)")):
            print("  (made up) " + l_.strip()[:330])
    print("surfaces selftest, the small pieces beside a tall house, a glance under a standing house's eaves, the end wall under a carport, the tops the walks saw: ok")


GATES = {"gate8": 2.44, "gate12": 3.66, "gate20": 6.1}


def _rough(d, off, seed):
    """THE DEPTH OF A REAL PHONE in a drawn walk's pictures: each picture's whole depth off by a share of it (`off`, one sigma), and waving as much again across the picture (a wall at 16 to 26 ft is 11 in off in the
    middle, SCAN-PLAN 60: 4 to 5%). The drawn walks have no error at all, and the first version of inside-by-walls, which passed on them, left houses empty at 3%"""
    import glob
    from scipy import ndimage
    r = np.random.default_rng(seed)
    for f in sorted(glob.glob(os.path.join(d, "*.rdepth"))):
        a = np.fromfile(f, "<u2"); nx, ny = int(a[0]), int(a[1]); k = nx * ny; g = ndimage.gaussian_filter(r.normal(size=(ny, nx)), 8); g /= g.std()
        a[2:2 + k] = np.clip(np.round(a[2:2 + k].reshape(ny, nx) * (1 + off * r.normal() + off * g)), 0, 65535).ravel(); a.tofile(f)


def _inside_yard(only=None):
    """-> (boxes, views, lidar shapes), of these lots alone where they are named. Houses are boxes of wall; a thin `deck` under ground level's first half inch stands for ground nobody ever saw (its kept points are left out)"""
    B, V, Ls = [], [], []
    for i, nm in enumerate(["house", "tall", "oneside", "twosides", "fence", "court", "garden", "porch", "strip", "rubbed", "garage", "wing", "gate8", "gate12", "gate20"]):
        LOTS[nm] = (13.0 + 26 * (i % 4), 12.0 + 24 * (i // 4))
    here = lambda nm: only is None or nm in only  # noqa: E731
    box = lambda nm, x0, x1, n0, n1, y0, y1, what: B.append((LOTS[nm][0] + x0, LOTS[nm][0] + x1, LOTS[nm][1] + n0, LOTS[nm][1] + n1, y0, y1, what)) if here(nm) else None  # noqa: E731

    def look(nm, eye, to, up):
        x, n = LOTS[nm]
        if here(nm): V.append(([x + eye[0], 1.5, -(n + eye[1])], [x + to[0], up, -(n + to[1])]))

    def round_(nm, x0, x1, n0, n1, sides="snwe", off=3.4, ups=(0.6, 2.4), step=1.9):
        """walked past, `off` m from its walls, along these sides"""
        for a in np.arange(x0 + 0.3, x1, step):
            for sd, n, e in (("s", n0, -1), ("n", n1, 1)):
                [look(nm, (a, n + e * off), (a, n), u) for u in ups if sd in sides]
        for a in np.arange(n0 + 0.3, n1, step):
            for sd, x, e in (("w", x0, -1), ("e", x1, 1)):
                [look(nm, (x + e * off, a), (x, a), u) for u in ups if sd in sides]

    def walls(nm, x0, x1, n0, n1, top, t=0.2, gate=0.0):
        for b in ((x0, -gate, n0, n0 + t), (gate, x1, n0, n0 + t), (x0, x1, n1 - t, n1), (x0, x0 + t, n0, n1), (x1 - t, x1, n0, n1)):
            box(nm, *b, 0, top, "wall")
        box(nm, x0, x1, n0, n1, 0, 0.01, "deck")
    H = (-6.1, 6.1, -4.0, 4.0)                                           # 40 by 26 ft
    box("house", *H, 0, 2.7, "wall"); round_("house", *H); Ls.append(("house", *H, 1, 5.0))
    box("tall", *H, 0, 5.8, "wall"); round_("tall", *H, ups=(0.6, 2.8, 4.2))          # two storeys
    box("oneside", *H, 0, 2.7, "wall"); round_("oneside", *H, "swe")     # its back never walked
    box("twosides", *H, 0, 2.7, "wall"); round_("twosides", *H, "sw")    # HARD: the back and one end never walked: not to be made up
    walls("fence", *H, 1.8); round_("fence", *H)                         # a yard inside a fence 6 ft tall, never looked into
    # a court with walls 9 ft tall and an opening of 5 ft in one of them, looked into through it; and its like with nobody ever looking in ("garden"), which nothing tells from a house with an open garage
    for nm in ("court", "garden"):
        walls(nm, *H, 2.8, gate=0.8); round_(nm, *H, "nwe")
        round_(nm, H[0], -2.2, H[2], H[3], "s"); round_(nm, 2.2, H[1], H[2], H[3], "s")
    for e in np.linspace(-3.2, 3.2, 9):
        [look("court", (e, -5.6 + 0.2 * abs(e)), (-1.3 * e, 1.0), u) for u in (0.0, 1.2)]
    # a porch 26 ft long on posts, its roof 9 ft up, open on every side and looked under; its boards never named
    box("porch", -4, 4, -2, 2, 2.6, 2.8, "roof"); [box("porch", x, x + 0.25, n, n + 0.25, 0, 2.6, "wall") for x in (-4, -1.4, 1.2, 3.75) for n in (-2, 1.75)]; box("porch", -4, 4, -2, 2, 0, 0.01, "deck"); round_("porch", -4, 4, -2, 2, off=2.6, ups=(0.3, 1.5))
    # two houses 6 ft apart, nobody ever between them, looked at along the strip from its two ends
    box("strip", -7.5, -0.9, -3.2, 3.2, 0, 2.7, "wall"); box("strip", 0.9, 7.5, -3.2, 3.2, 0, 2.7, "wall"); box("strip", -0.9, 0.9, -3.2, 3.2, 0, 0.01, "deck"); round_("strip", -7.5, 7.5, -3.2, 3.2)
    box("rubbed", *H, 0, 2.7, "wall"); round_("rubbed", *H)              # the owner rubbed out the east half of it
    box("garage", -2, 2, -2, 2, 0, 2.7, "wall"); round_("garage", -2, 2, -2, 2, step=1.2); Ls.append(("garage", -2.3, 2.3, -2.3, 2.3, 1, 3.4))         # 13 ft: the old closing has it
    box("wing", -6.1, 6.1, -4, 0, 0, 2.7, "wall"); box("wing", -6.1, -1.5, 0, 5, 0, 2.7, "wall"); round_("wing", -6.1, 6.1, -4, 5, "sw"); round_("wing", 6.1, 6.1, -4, 0, "e")       # an L
    for a in np.arange(-3.7, 0, 1.3): [look("wing", (9.5, a), (6.1, a), u) for u in (0.6, 2.4)]
    for a in np.arange(-1.0, 6, 1.3): [look("wing", (a, 3.6), (a, 0), u) for u in (0.6, 2.4)]
    for a in np.arange(0.8, 5, 1.3): [look("wing", (2.0, a), (-1.5, a), u) for u in (0.6, 2.4)]
    for a in np.arange(-5.8, -1.5, 1.3): [look("wing", (a, 8.4), (a, 5), u) for u in (0.6, 2.4)]
    # a side yard of 8, 12 and 20 ft between two houses, shut at both ends by a gate 5 ft 11 in tall; walked along the front, the back and the outer ends, nobody ever in it
    for nm, w in GATES.items():
        q = w / 2 + 6.5; box(nm, -q, -w / 2, -4, 4, 0, 2.7, "wall"); box(nm, w / 2, q, -4, 4, 0, 2.7, "wall"); box(nm, -w / 2, w / 2, -4, -3.9, 0, 1.8, "wall"); box(nm, -w / 2, w / 2, 3.9, 4, 0, 1.8, "wall"); box(nm, -w / 2, w / 2, -4, 4, 0, 0.01, "deck"); round_(nm, -q, q, -4, 4)
    return B, V, Ls


def _inside_test():
    """The study word inside-by-walls (inside_walls.py, docs/TWIN-TUNING.md 6.72) and a lot with no lidar (--lidar -), on fifteen drawn lots, walked once with a perfect phone, and by two walks that disagree with a real one's depth"""
    import importlib
    IW = importlib.import_module("inside_walls"); IW.selftest()
    nb = importlib.import_module("surfaces").named_built; assert nb(np.array([3, 3, 7, 7, 4, 3]), np.array([0, 1, 0, 8, 0, 9])).tolist() == [True, False, False, True, False, False], "a wall's foot is no ground; a name of the yard labeller's for ground, or its floor, is heard over the phone's building"
    keep = dict(LOTS); LOTS.clear(); B, V, Ls = _inside_yard(); size = (104, 96); c = 0.3048
    with tempfile.TemporaryDirectory() as tmp:
        yard_files(tmp, [(LOTS[nm][0] + a, LOTS[nm][0] + b, LOTS[nm][1] + d, LOTS[nm][1] + e, k, t) for nm, a, b, d, e, k, t in Ls], [], size=size); one = os.path.join(tmp, "w-1"); draw_walk(one, B, V, [], size=size)
        ed = os.path.join(tmp, "edits.json"); x, n = LOTS["rubbed"]; json.dump({"cellM": c, "erased": [["g", i, j, "solid"] for i in range(int(x / c) + 2, int((x + 5) / c)) for j in range(int((n - 3) / c), int((n + 3) / c))]}, open(ed, "w"))

        def run(words, walks=(one,), **k):
            said, at, b = run_yard(tmp, list(walks), words, more=("--edits", ed), **k); d = json.loads(b[1]); m = np.frombuffer(zlib.decompress(base64.b64decode(d["builtNotSeen"])), np.uint8).reshape(d["h"], d["w"]) if "builtNotSeen" in d else None

            def part(nm, x0, x1, n0, n1):
                """-> (share solid on the map, share solid in the fused model's file, the middle top there in dm, the share marked built-not-seen by its walls)"""
                g = [(*at(nm, a, b_), int(m[int(np.floor((LOTS[nm][1] + b_) / c)) - d["j0"], int(np.floor((LOTS[nm][0] + a) / c)) - d["i0"]]) if m is not None else 0) for a in np.arange(x0, x1, c) for b_ in np.arange(n0, n1, c)]
                g = np.array(g); return (g[:, 0] == 4).mean(), (g[:, 1] == 4).mean(), float(np.median(g[g[:, 1] == 4, 2])) if (g[:, 1] == 4).any() else 0.0, (g[:, 3] == 1).mean()
            return said, part, b, d
        inn = (-5.2, 5.2, -3.1, 3.1)
        s0, p0, b0, d0 = run("default small-by-look", lidar="-"); s1, p1, b1, d1 = run("default small-by-look inside-by-walls", lidar="-")
        for l_ in s1.splitlines():
            if "INSIDE OF A HOUSE" in l_: print("  (made up) " + l_.strip()[:600])
        q0, q1 = ({nm: p(nm, *inn) for nm in LOTS} for p in (p0, p1)); say = lambda nm: f"{nm}: solid {q0[nm][1]:.0%} -> {q1[nm][1]:.0%}, {q1[nm][2]:.0f} dm"  # noqa: E731
        print("  (made up) of each lot's inside, a foot in from its walls: " + "; ".join(say(nm) for nm in LOTS))
        # THE LOT WITH NO LIDAR: a garage of 13 ft is solid by the closing alone, wider houses are rings
        assert p0("garage", -1.2, 1.2, -1.2, 1.2)[1] == 1 and q0["house"][1] < .3 and "builtNotSeen" not in d0, "with no lidar at all the walks' own walls make solids"
        # FILLED: a house of 40 by 26 ft, the same of two storeys, one whose back was never walked; as high as its walls were seen, the tall one no higher than the 13 ft a built cell is put down at
        for nm in ("house", "tall", "oneside"): assert q1[nm][0] > .95 and q1[nm][1] > .95 and q1[nm][3] > .5, say(nm)
        assert 20 <= q1["house"][2] <= 28 and 28 <= q1["tall"][2] <= 41, (say("house"), say("tall")); assert p1("wing", -5.5, 5.5, -3.4, -.6)[1] > .95 and p1("wing", -5.5, -2.1, .6, 4.4)[1] > .95 and p1("wing", .5, 5.5, 1.5, 4.5)[1] == 0, "an L of 13 and 15 ft"
        # HARD: two sides never walked: a corner of wall is not made into a house. NULL: a fenced yard, a court looked into, a porch, the strip between two houses, the owner's erasures
        assert q1["garden"][1] > .9, "WHAT IT CANNOT TELL, held here so that nobody forgets it: the same court with nobody ever looking in is filled as a house"
        for nm, lo in (("twosides", .1), ("fence", .15), ("court", .1), ("porch", .02)): assert q1[nm][1] <= q0[nm][1] + 1e-9 and q1[nm][1] < lo and q1[nm][3] == 0, say(nm)
        a, b_, st = p1("strip", -6.6, -1.4, -2.4, 2.4), p1("strip", 1.4, 6.6, -2.4, 2.4), p1("strip", -.5, .5, -2.9, 2.9); assert a[1] > .9 and b_[1] > .9 and st[1] == 0, ("two houses and the strip between them", a[1], b_[1], st[1])
        assert p1("rubbed", -5, -.5, -3, 3)[1] > .95 and p1("rubbed", 1.2, 4.2, -2.4, 2.4)[1] == 0, "what the owner rubbed out is not filled in again"
        ga = lambda p: {nm: (p(nm, -w / 2 - 5.5, -w / 2 - 1, -3, 3)[1], p(nm, w / 2 + 1, w / 2 + 5.5, -3, 3)[1], p(nm, -w / 2 + .6, w / 2 - .6, -3, 3)[3]) for nm, w in GATES.items()}  # noqa: E731
        g1 = ga(p1); print("  (made up) two houses and the share filled of the side yard behind gates between them: " + "; ".join(f"{nm} {a:.0%} {b_:.0%}, {y:.0%}" for nm, (a, b_, y) in g1.items()))
        for nm, (a, b_, y) in g1.items(): assert a > .95 and b_ > .95 and y == 0, ("a side yard behind gates", nm, a, b_, y)
        # nothing but those squares is touched: every other square of both files as it was
        un = lambda q, f: np.frombuffer(zlib.decompress(base64.b64decode(q[f])), np.uint8)  # noqa: E731
        by = un(d1, "builtNotSeen") == 1; assert (un(d0, "kinds") == un(d1, "kinds"))[~by].all() and (un(d0, "tops") == un(d1, "tops"))[~by].all() and (un(d1, "kinds")[by] == 4).all() and "builtNotSeen" in d1["what"], "only never-seen squares are changed, and each is marked"
        # THE SAME LOTS AS A PHONE SEES THEM: two walks 8 in apart, each picture's depth 4% off and waving 4% more. The houses fill all the same, and what was to stay open does
        B, V, _l = _inside_yard(("house", "oneside", "twosides", "fence", "court", "porch", "strip", "gate8", "gate12")); two = [os.path.join(tmp, f"r-{q + 1}") for q in range(2)]
        for q, d_ in enumerate(two): draw_walk(d_, B, V, [], size=size, shift=((0, 0), (.16, .12))[q]); _rough(d_, .04, 7 + q)
        # (with ground-by-name too: what the walls' feet say of the ground is taken back, and what was to stay open stays open)
        s3, p3, _b3, _d3 = run("default small-by-look inside-by-walls ground-by-name", walks=two, lidar="-"); g3 = ga(p3); assert "GROUND BY ITS NAME" in s3
        assert p3("house", *inn)[1] > .85 and max([p3(nm, *inn)[3] for nm in ("twosides", "fence", "court", "porch")] + [p3("strip", -.5, .5, -2.9, 2.9)[3]] + [g3[nm][2] for nm in ("gate8", "gate12")]) < .03, "ground-by-name fills nothing it should not"
        s2, p2, _b, _d = run("default small-by-look inside-by-walls", walks=two, lidar="-"); g2 = ga(p2)
        for l_ in s2.splitlines():
            if "INSIDE OF A HOUSE" in l_: print("  (made up, as a phone sees it) " + l_.strip()[72:900])
        hs = {"house": p2("house", *inn)[1], "one side never walked": p2("oneside", *inn)[1], "by the strip": min(p2("strip", -6.6, -1.4, -2.4, 2.4)[1], p2("strip", 1.4, 6.6, -2.4, 2.4)[1]), "by a gate": min(min(g2[nm][:2]) for nm in ("gate8", "gate12"))}
        no = {**{nm: p2(nm, *inn)[3] for nm in ("twosides", "fence", "court", "porch")}, "strip": p2("strip", -.5, .5, -2.9, 2.9)[3], **{nm: g2[nm][2] for nm in ("gate8", "gate12")}}
        print("  (made up, as a phone sees it) houses solid: " + ", ".join(f"{k} {v:.0%}" for k, v in hs.items()) + "; filled where nothing should be: " + ", ".join(f"{k} {v:.0%}" for k, v in no.items()))
        assert min(hs.values()) > .85 and max(no.values()) < .03, (hs, no)
    LOTS.clear(); LOTS.update(keep); print("surfaces selftest, the inside of a house by its walls, and a lot with no lidar: ok")


if __name__ == "__main__":
    _look_test()
    _look_far_test()
    _seen_test()
    _inside_test()
