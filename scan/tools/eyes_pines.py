#!/usr/bin/env python3
"""TWELVE CROWNS THE OWNER IS ASKED ABOUT, OUTLINED ON THE WALKS' OWN PHOTOS (core session, 2027-01-02; docs/TWIN-TUNING.md 6.125, its rule written before one was shown): the bench's part of the page /ask.html?ask=pines.

    python -I scan/tools/eyes_pines.py walks                                          the walks whose photos may show a crown, a line (pine_trail.py SIX: the walk kept unread is not among them)
    python -I scan/tools/eyes_pines.py ask <pines.json> --lot second --run <run> --of <run of task pines> --kept <pines-<of>.json> --lidar <lidar-built.json> [--answers <pines-said.json>] --walk <walk put on the map> <its mended grids> [--walk ..]
    python -I scan/tools/eyes_pines.py --selftest

pine_trail.py kept twelve crowns, each with the photo that shows it best (its number in the walk) and the cells of that photo that are the crown. Here each becomes one shown place: that photo with a thin line round the crown; the same nearer; and the photo of ANOTHER walk that holds most of the same crown.
  THE PHOTO'S NUMBER IS AMONG THE WALK'S PHOTOS AS THE MAP'S MAKING READ THEM, those without a place left out; so the walks are put on the map again by the same tool (tune-move.mjs) and counted alike. CHECKED, for an outline on the wrong photo would be worse than none: every cell of the crown holds a distance there, as it did then, and nine in ten of
  them land in one crown again, where that run had it. One that fails is left out and counted; three that fail, and nothing is asked. A crown whose cells lie so thinly that no outline can be drawn is left out too, with its own reason: that says nothing of a wrong photo, so it is not one of the three.
  THE OTHER WALK'S PHOTO is outlined by its own distances: the cells the phone itself calls a tree, as high as the crown was seen, that lie on the squares of that crown.
  WHICH SORT A CROWN IS OF (named evergreen, by which labeller, green) is in no question, in no number of its place and in no line of the log: the crowns are mixed by a lot of their own, and the judge (owner_pines.py) reads the sort from pines-<of>.json when all is answered.
NO PICTURE IS OPENED HERE. The lidar says one thing, as in the run itself: which squares are one crown. The log: counts, shares, feet. The file is private.
"""
import json
import math
import os
import re
import sys
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import pine_trail as PT  # noqa: E402

FT = PT.FT
TREE, REACH = 3, 12.                         # the phone's own word for a tree (key-NNNN.sem); m: what the map reads of a photo's depth (surfaces.py --reach 12)
TOLD, ONE, AWAY, FAILED = .98, .9, 25, 3     # of a crown's cells in its photo: how many must hold a distance, and land in one crown again; ft its middle may be from where that run had the crown's; so many crowns that fail, and nothing is asked
SECOND, TURN = 3 * PT.PHOTO_CELLS, 30.       # cells another walk's photo must have of it; degrees a second over which a photo is blurred
NEARER, LEAST = .4, .1                       # the nearer look: so much of the crown's length; a piece of the outline under so much of the crown is not drawn
THIN = "its cells lie too thinly for an outline"
say = PT.say


def put_on_map(d, mend):
    """A walk tune-move.mjs has put on the map, its mended grids apart -> its photos in the map's own counting: key, camera to map, lens undone, how fast the phone turned"""
    import segment_study as SS
    K = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        K += json.load(open(os.path.join(d, n)))
    SS.pose_keys(K, SS.read_track(d)); s = float((json.load(open(os.path.join(d, "fit.json"))) if os.path.exists(os.path.join(d, "fit.json")) else {}).get("castScale") or 1.); t = np.array([float(k["t"]) for k in K]); dt = np.diff(t); u = 1000. if len(dt) and np.median(dt[dt > 0]) > 50 else 1.; turn = np.full(len(K), 15.)
    for i in range(1, len(K)):
        if .02 < dt[i - 1] / u <= 3:
            A, B = (np.asarray(K[j]["c2w"], float)[:3, :3] for j in (i, i - 1)); turn[i] = math.degrees(math.acos(np.clip((np.trace(A @ B.T) - 1) / 2, -1, 1))) / (dt[i - 1] / u)
    return dict(id=PT._id(d), d=d, mend=mend, keys=K, scale=s, turn=turn)


def cells(W, i):
    """One photo's cells as the map has them -> (distance m, 0 none; east, north, up; the phone's word; the grid's sides), or None where it has no depth or no names"""
    k = W["keys"][i]; s = os.path.join(W["mend"], k["name"][:-4])
    if not (os.path.exists(s + ".rdepth") and os.path.exists(s + ".sem")):
        return None
    r, b = np.fromfile(s + ".rdepth", "<u2"), np.fromfile(s + ".sem", np.uint8); nx, ny = int(r[0]), int(r[1]); n = nx * ny
    if len(r) < 2 + 2 * n or len(b) < 4 + n or int(b[0]) | int(b[1]) << 8 != nx:
        return None
    raw = r[2:2 + n] / 1000. * W["scale"]; f = np.where((raw > .4) & (r[2 + n:2 + 2 * n] / 255. >= .3), raw, 0.)
    if os.path.exists(s + ".sdepth"):        # (where the raw depth has nothing, the smoothed one, as the map reads it)
        q = np.fromfile(s + ".sdepth", "<u2"); q = q[2:2 + n] / 1000. * W["scale"] if len(q) >= 2 + n and int(q[0]) == nx and int(q[1]) == ny else np.zeros(n); f = np.where((f == 0) & (q > .4), q, f)
    jj, ii = np.divmod(np.arange(n), nx); P = np.linalg.inv(np.asarray(k["proj"], float).reshape(4, 4).T); u, v = 2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny; a, c = (np.stack([u, v, z * np.ones(n), np.ones(n)], 1) @ P.T for z in (-1, .5)); V = np.asarray(k["c2w"], float)
    d = (c[:, :3] / c[:, 3:4] - a[:, :3] / a[:, 3:4]) @ V[:3, :3].T; X = V[:3, 3] + d / np.linalg.norm(d, axis=1, keepdims=True) * f[:, None]; return f, X[:, 0], -X[:, 2], X[:, 1], b[4:4 + n], nx, ny


def which(K, i0, j0, e, n):
    """Which crown each place is in, by pine_trail.py crowns' own rule: the lidar's, or where that has none a plain 10 ft tile"""
    r, c = np.floor(n / FT).astype(np.int64), np.floor(e / FT).astype(np.int64); t = (np.floor_divide(r, PT.TILE) + (1 << 14)) * (1 << 15) + np.floor_divide(c, PT.TILE) + (1 << 14); y, x = r - j0, c - i0; ok = (y >= 0) & (x >= 0) & (y < K.shape[0]) & (x < K.shape[1]); k = np.full(len(r), -1); k[ok] = K[y[ok], x[ok]]; return np.where(k >= 0, (1 << 40) + k, t)


def outline(on, nx, ny):
    """Cells of one photo -> closed loops round them, 0-1 of the photo: small gaps between twigs closed, strays left out, and the line a cell outside what it goes round, so that it lies on no needle of it"""
    from scipy import ndimage as nd

    import eyes_ask as EA
    m = np.zeros((ny + 8, nx + 8), bool); j, i = np.divmod(np.asarray(on), nx); m[j + 4, i + 4] = True; disk = np.hypot(*np.mgrid[-2:3, -2:3]) < 2.5; g = nd.binary_fill_holes(nd.binary_closing(m, disk)); g |= m; l, k = nd.label(g, np.ones((3, 3))); n = np.bincount(l[m], minlength=k + 1); keep = n >= LEAST * m.sum(); keep[0] = False
    g = nd.binary_dilation(keep[l], np.ones((3, 3)))[4:-4, 4:-4]; y, x = np.nonzero(nd.binary_fill_holes(g)); return [(q / [nx, ny]).round(4).tolist() for q in EA.border(np.c_[x, y]) if len(q) >= 8]


def nearer(on, nx, ny):
    """The part of it to look at from nearer: where most of its cells stand in a window of NEARER its longer side -> [loop], or none where the crown is that small itself"""
    from scipy import ndimage as nd
    j, i = np.divmod(np.asarray(on), nx); long_ = max(np.ptp(i) / nx, np.ptp(j) / ny * 2.2); s = min(max(NEARER * long_, .16), .5)       # (shares of the photo's width; the photo stands 2.2 times as high as it is wide)
    if s > .6 * long_:
        return None
    m = np.zeros((ny, nx)); m[j, i] = 1; w, h = max(3, round(s * nx)), max(3, round(s / 2.2 * ny)); q = nd.uniform_filter(m, (h, w), mode="constant"); y, x = np.unravel_index(np.argmax(q - 1e-6 * np.hypot(np.arange(ny)[:, None] - np.median(j), np.arange(nx) - np.median(i))), q.shape); a, b, c, d = (x - w / 2) / nx, (y - h / 2) / ny, (x + w / 2) / nx, (y + h / 2) / ny; return [[[round(float(u), 4), round(float(v), 4)] for u, v in ((a, b), (c, b), (c, d), (a, d))]]


def find(R, walks, lidar):
    """R: pines-<run>.json; walks: put_on_map's; lidar: lidar_tops' -> the crowns that can be shown, each with its photos; why the others cannot, a count each"""
    K, i0, j0 = PT.cut(lidar[0]), lidar[1], lidar[2]; by = {w["id"]: w for w in walks}; mid = {c["id"]: (c["e"], c["n"]) for c in R["crowns"]}; out, no = [], {}
    for a in R["ask"]:
        w = by.get(a["walk"]); c = np.array(a["cells"]); i = int(a["photo"]); g = cells(w, i) if w and i < len(w["keys"]) else None; why = None
        if g is None:
            why = "its photo or the photo's depth is not here"
        elif c.max() >= len(g[0]) or ((g[0][c] > .4) & (g[0][c] <= REACH)).mean() < TOLD:
            why = "its cells hold no distance in that photo: not the photo it was"
        else:
            f, e, n, up, _, nx, ny = g; t = f[c] > 0; u, m = np.unique(which(K, i0, j0, e[c][t], n[c][t]), return_counts=True)
            if m.max() < ONE * t.sum():
                why = "its cells lie in no one crown"
            elif math.dist(mid[a["id"]], (np.median(e[c][t]), np.median(n[c][t]))) > AWAY * FT:
                why = "its cells lie elsewhere than that run had the crown"
            elif not outline(c, nx, ny):
                why = THIN
        if why:
            no[why] = no.get(why, 0) + 1; continue
        out.append(dict(crown=int(a["id"]), at=int(u[m.argmax()]), low=float(np.percentile(up[c][t], 5)) - 1 * FT, mid=(float(np.median(e[c])), float(np.median(n[c]))), walk=w["id"], key=w["keys"][i]["name"], ft=float(np.median(f[c])) / FT, on=c, side=(nx, ny), group=a["group"], xy=mid[a["id"]], best=(0., None)))
    for w in walks:                          # (every photo once, for all the crowns it may show)
        for i, k in enumerate(w["keys"]):
            C = np.asarray(k["c2w"], float)[:3, 3]; ask = [o for o in out if o["walk"] != w["id"] and math.hypot(C[0] - o["mid"][0], -C[2] - o["mid"][1]) < 60 * FT]
            if not ask or w["turn"][i] > TURN or (g := cells(w, i)) is None:
                continue
            f, e, n, up, sem, nx, ny = g; j = np.flatnonzero((f > .4) & (f <= REACH) & (sem == TREE)); t = which(K, i0, j0, e[j], n[j])
            for o in ask:
                on = j[(t == o["at"]) & (up[j] >= o["low"])]
                if len(on) >= SECOND and (v := len(on) * (1 - w["turn"][i] / 60)) > o["best"][0] and outline(on, nx, ny):
                    o["best"] = v, dict(walk=w["id"], key=k["name"], ft=float(np.median(f[on])) / FT, on=on, side=(nx, ny))
    return out, no


def ask(R, of, run, lot, found, no, answers=None, say=say):
    """-> the questions, mixed by a lot of their own"""
    from eyes_eaves import standing
    if standing(answers, "of"):
        raise SystemExit("the owner has answered some of the batch that is there: it is judged as it is (docs/TWIN-TUNING.md 6.125), and no other is made in its place")
    import owner_pines as OP
    bad = {k: v for k, v in no.items() if k != THIN}; most = {k: OP.places([o["xy"] for o in found if o["group"] == k]) for k in OP.SORTS}
    if sum(bad.values()) >= FAILED:
        raise SystemExit(f"{sum(bad.values())} of {len(R['ask'])} crowns cannot be shown ({'; '.join(f'{v} {k}' for k, v in bad.items())}): so many, and the photos are not counted as that run counted them. NOTHING ASKED")
    asks = []
    for o in sorted(found, key=lambda o: zlib.crc32(f"{of}/{o['crown']}".encode())):
        P = [{"walk": p["walk"], "key": p["key"], "out": outline(p["on"], *p["side"]), "ft": round(p["ft"], 1)} for p in (o, o["best"][1]) if p]; near = nearer(o["on"], *o["side"])
        if near:
            P.insert(1, {**P[0], "near": near})
        asks.append({"id": "%s-%d-%08x" % (run, len(asks) + 1, zlib.crc32("/".join((of, str(o["crown"]), o["key"])).encode())), "kind": "pine", "crown": o["crown"], "of": of, "after": "", "photos": P})      # (the crown's number tells nothing of its sort. Nothing is told after an answer: it would lean on the next)
    ft = [a["photos"][0]["ft"] for a in asks]; two = [o["best"][1]["ft"] for o in found if o["best"][1]]; say(f"CROWNS TO ASK THE OWNER ABOUT, lot {lot}, of the {len(R['ask'])} that {of} kept: {len(asks)}" + (f"; the best photo of each from {min(ft):.0f} to {max(ft):.0f} ft; {len(two)} have a photo of another walk too" + (f", from {min(two):.0f} to {max(two):.0f} ft" if two else "") + f"; {sum('near' in p for a in asks for p in a['photos'])} can be looked at from nearer" if asks else "") + ". Left out: " + ("; ".join(f"{v}, {k}" for k, v in no.items()) or "none") + ".")
    say(f"  They stand in {OP.places([o['xy'] for o in found])} separate places, {OP.ONE_PLACE} ft or more from each other (crowns nearer than that may be one tree); the two signs of 6.125 have {' and '.join(map(str, sorted((most[OP.WAS], most[OP.GREEN]))))} of them, and one with under {OP.RIGHT} cannot be called right whatever is answered. Which sort each is of is in no line here."); return asks


# ---------------------------------------------------------------- the self-test: a made-up lot, its trees seen by made-up photos

def made_lot(d, lost=()):
    """Files as the store and tune-move.mjs leave them: three trees of 20 ft, 40 ft apart, walked past by two walks, each photo's depth and names cast; and what pine_trail.py would have kept of them -> (R, lidar, [(walk's folder, grids)], the trees' middles ft). lost: photos of the first walk that have no place on the map"""
    import cv2
    T = np.array([[60., 60.], [100., 60.], [140., 62.]]); H, W = 200, 260; y, x = np.mgrid[0:H, 0:W] + .5; V = np.zeros((H, W)); I0, J0, g = 10000, 20000, np.random.default_rng(3)
    for a, b in T:
        r = np.hypot(x - a, y - b); V = np.maximum(V, np.where(r < 8, 7 - .3 * r, 0))
    nx, ny, pw, ph = 72, 128, 480, 1067; Pr = np.zeros((4, 4)); Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2.9, 1.3, -1, -.1, -1; jj, ii = np.divmod(np.arange(nx * ny), nx); D = np.stack([(2 * (ii + .5) / nx - 1) / 2.9, (1 - 2 * (jj + .5) / ny) / 1.3, -np.ones(nx * ny)], 1); D /= np.linalg.norm(D, axis=1, keepdims=True); walks, kept = [], []
    for w, (name, north, way) in enumerate((("1700000000001", 32., 1), ("1700000000002", 90., -1))):
        m, mend = os.path.join(d, f"m1-{name}"), os.path.join(d, f"mend-{name}"); os.makedirs(m); os.makedirs(mend); keys, tr, real = [], [], 0
        for i, e in enumerate(np.arange(40, 165, 2.5)):
            f = np.array([0, .35, -1. * way]); f /= np.linalg.norm(f); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); Rm = np.stack([s, np.cross(s, f), -f], 1); C = np.array([(I0 + e) * FT, 30 + 5 * FT, -(J0 + north) * FT]); q = D @ Rm.T; z = np.full(nx * ny, 99.); l = np.where(q[:, 1] > 0, 1, 4).astype(np.uint8)
            for a, b in T:                   # a crown: a ball of 7 ft, 9 to 23 ft up, with sky through it; its trunk
                o = C - [(I0 + a) * FT, 30 + 16 * FT, -(J0 + b) * FT]; B = q @ o; h = B * B - (o @ o - (7 * FT) ** 2); k = (h > 0) & (-B - np.sqrt(np.maximum(h, 0)) < z) & (g.random(nx * ny) > .3); z[k] = (-B - np.sqrt(np.maximum(h, 0)))[k]; l[k] = TREE
            dn = q[:, 1] < -.05; zg = np.where(dn, -5 * FT / np.where(dn, q[:, 1], -1), 99.); k = zg < z; z[k] = zg[k]; l[k] = 4; z = np.where(z < 20, z, 0); c = np.where(z > 0, 200, 0); thin = g.random(nx * ny) < .2; stem = os.path.join(mend, f"key-{i:04d}"); np.r_[nx, ny, np.round(1000 * np.where(thin, 0, z)), c].astype("<u2").tofile(stem + ".rdepth"); np.r_[nx, ny, np.round(1000 * z)].astype("<u2").tofile(stem + ".sdepth"); np.r_[np.array([nx, 0, ny, 0], np.uint8), l].tofile(stem + ".sem")
            V4 = np.eye(4); V4[:3, :3], V4[:3, 3] = Rm, C; gone = w == 0 and i in lost; keys.append(dict(name=f"key-{i:04d}.jpg", t=1. + i, w=pw, h=ph, view=None if gone else np.linalg.inv(V4).T.ravel().tolist(), proj=Pr.T.ravel().tolist())); tr.append([1. + i, 0, *C, 0, 0, 0, 1, 0])
            if w == 0 and not gone:
                kept.append((real, i, z, q, C, l))
            real += not gone
        json.dump(keys, open(f"{m}/keys-0000.json", "w")); np.array(tr).astype("<f4").tofile(f"{m}/track-0000.bin"); json.dump(dict(castScale=1.), open(f"{m}/fit.json", "w")); walks.append((m, mend))
    A = []
    for t, (a, b) in enumerate(T):           # (as pick has it: the photo with most of its cells, by its number among those with a place)
        best = max((((z > 0) & (z <= REACH) & (l == TREE) & (np.hypot((C[0] + q[:, 0] * z) / FT - I0 - a, -(C[2] + q[:, 2] * z) / FT - J0 - b) < 7), n) for n, i, z, q, C, l in kept), key=lambda v: v[0].sum()); A.append(dict(id=7 * t, group=("none of these", "named evergreen", "green, not so named by either")[t], walk="1700000000001", photo=best[1], cells=np.flatnonzero(best[0]).tolist()))
    return dict(ask=A, crowns=[dict(id=7 * t, e=(I0 + T[t][0]) * FT, n=(J0 + T[t][1]) * FT) for t in range(3)], bad=[]), (V, I0, J0), walks, T


def selftest(say=say):
    import tempfile

    import eyes_ask as EA
    t0 = time.time(); log = []
    with tempfile.TemporaryDirectory(prefix="pines-") as d:
        R, lid, W, T = made_lot(d, lost=(3, 11)); w = [put_on_map(*v) for v in W]; assert len(w[0]["keys"]) == 48 and len(w[1]["keys"]) == 50, "photos without a place are not counted"; F, no = find(R, w, lid); assert len(F) == 3 and not no, no
        for o, (a, b) in zip(F, T):          # each crown's second photo is of the other walk, and shows that tree and no other
            p = o["best"][1]; assert p and p["walk"] == "1700000000002", p; g = cells(w[1], next(i for i, k in enumerate(w[1]["keys"]) if k["name"] == p["key"])); assert np.hypot(g[1][p["on"]] / FT - lid[1] - a, g[2][p["on"]] / FT - lid[2] - b).max() < 8
        A = ask(R, "pn9", "q1", "second", F, no, say=log.append); assert sorted(a["crown"] for a in A) == [0, 7, 14] and all(len(a["photos"]) == 3 and "near" in a["photos"][1] and a["photos"][0]["key"] == a["photos"][1]["key"] for a in A), A
        assert ask(R, "pn9", "q1", "second", F, no, say=log.append) == A and not re.search(r"evergreen|green|named|labeller|key-|\d{10}", json.dumps([{k: v for k, v in a.items() if k != "photos"} for a in A]) + " ".join(log)), "the sort of a crown, a photo or a walk is told"
        assert "They stand in 3 separate places" in log[-1] and "have 0 and 1 of them" in log[-1], log[-1]
        # the line goes round the crown, a cell outside it, and not about the sky beside it
        on, (nx, ny) = F[0]["on"], F[0]["side"]; L = outline(on, nx, ny); assert len(L) == 1; import cv2; c = np.array(L[0], np.float32) * [nx, ny]; c = c.astype(np.float32); j, i = np.divmod(on, nx); far = [cv2.pointPolygonTest(c, (float(a) + .5, float(b) + .5), True) for a, b in zip(i, j)]; assert min(far) > .4, min(far); assert cv2.contourArea(c) < 1.9 * len(on) / .7, (cv2.contourArea(c), len(on))
        assert len(outline(np.r_[on, [0, 1]], nx, ny)) == 1, "two strays in a corner draw nothing"; q = np.array(nearer(on, nx, ny)[0])
        assert np.ptp(q[:, 0]) < .6 * max(np.ptp(i) / nx, np.ptp(j) / ny * 2.2); assert nearer(np.array([j_ * nx + i_ for j_ in range(60, 66) for i_ in range(30, 36)]), nx, ny) is None, "a crown that small needs no nearer look"
        # a crown seen so thinly that no outline can be drawn: left out with its own reason, and no matter how many, they say nothing of a wrong photo
        dots = np.array([y * nx + x for y in range(4, 124, 16) for x in range(4, 68, 9)]); assert outline(dots, nx, ny) == []; real = globals()["outline"]
        try:
            globals()["outline"] = lambda c, *s: [] if np.array_equal(c, F[0]["on"]) or any(np.array_equal(c, o["best"][1]["on"]) for o in F) else real(c, *s); F5, no5 = find(R, w, lid); assert len(F5) == 2 and no5 == {THIN: 1}, no5; A5 = ask(R, "pn9", "q1", "second", F5, no5, say=log.append); assert all(p["out"] for a in A5 for p in a["photos"]) and len(ask(R, "pn9", "q1", "second", F5, {THIN: 9}, say=log.append)) == 2
            assert all(o["best"][1] is None or not np.array_equal(o["best"][1]["on"], F[i + 1]["best"][1]["on"]) for i, o in enumerate(F5)), "a second photo that no outline can be drawn on is not taken"
        finally:
            globals()["outline"] = real
        # the photos counted otherwise than the run counted them: found out, and nothing asked
        for by in (1, -1, 12):
            off = dict(R, ask=[dict(a, photo=a["photo"] + by) for a in R["ask"]]); F2, no2 = find(off, w, lid); assert sum(no2.values()) == 3, (by, no2)
        for bad, why in ((lambda: ask(off, "pn9", "q1", "second", F2, no2, say=log.append), "NOTHING ASKED"), (lambda: ask(R, "pn9", "q2", "second", F, no, answers=dict(answers=[dict(id="x", ask=A[0]["id"], say="bare", of="pn9", crown=0)]), say=log.append), "has answered"), (lambda: main(["ask", "x", "--walk", f"m1-{PT.NEVER}", "y"]), "kept unread")):
            try:
                bad(); raise AssertionError(f"not refused: {why}")
            except SystemExit as e:
                assert why in str(e), e
        assert len(ask(R, "pn9", "q2", "second", F, no, answers=dict(answers=[dict(id="x", ask="a", say="bare", of="pn9", crown=0), dict(id="y", undo="x")]), say=log.append)) == 3, "all taken back: asked anew"
        F4, no4 = find(dict(R, crowns=[dict(c, n=c["n"] + 30 * FT) for c in R["crowns"]]), w, lid); assert not F4 and list(no4) == ["its cells lie elsewhere than that run had the crown"], no4
        one = dict(R, ask=[dict(R["ask"][0], photo=999), *R["ask"][1:]]); F3, no3 = find(one, w, lid); assert len(ask(one, "pn9", "q1", "second", F3, no3, say=log.append)) == 2 and "Left out: 1, " in log[-2]
        alone, _ = find(R, w[:1], lid); assert all(o["best"][1] is None for o in alone), "no other walk: one photo, and the nearer look"
    say(f"eyes_pines: ok ({time.time() - t0:.0f} s); {log[0]}{log[1]}")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if any(PT.NEVER in v for v in a):
        raise SystemExit("the walk kept unread is named: nothing is read")
    if a == ["walks"]:
        return print(*PT.SIX, sep="\n")
    if a[:1] != ["ask"] or len(a) < 3:
        raise SystemExit(__doc__)
    opt, walks, i = {}, [], 2
    while i < len(a):
        if a[i] == "--walk":
            walks.append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--lot", "--run", "--of", "--kept", "--lidar", "--answers"):
            opt[a[i][2:]] = a[i + 1]; i += 2
        else:
            raise SystemExit(f"not a word it knows: {a[i]}")
    J = lambda k: json.load(open(opt[k])) if k in opt and os.path.exists(opt[k]) else None; R = J("kept"); t0 = time.time()  # noqa: E731
    if opt["lot"] != "second" or not R or not R.get("ask") or R.get("bad"):
        raise SystemExit("not the second lot, or that run kept no crowns or was void: nothing asked")
    W = [put_on_map(*w) for w in walks]; say("  Photos with a place, by walk: " + ", ".join(f"{len(w['keys'])}" for w in W) + "."); F, no = find(R, W, PT.lidar_tops(opt["lidar"])); A = ask(R, opt["of"], opt["run"], opt["lot"], F, no, J("answers"))
    json.dump(dict(v=1, lot=opt["lot"], run=opt["run"], of=opt["of"], made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), asks=A), open(a[1], "w")); say(f"  {os.path.getsize(a[1]) / 1e3:.0f} KB, {time.time() - t0:.0f} s.")


if __name__ == "__main__":
    main(sys.argv[1:])
