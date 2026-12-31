#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF THE STUDY WORDS ground-why AND ground-under (docs/TWIN-TUNING.md 6.108).
  python -I scan/tools/own_ground_yard.py             the sheet and the judges by themselves, then two yards through surfaces.py whole: a lawn rising 20% to a house with a wall 2.5 ft high across it, without a lidar and with, and a level one (two minutes on two cores)
  python -I scan/tools/own_ground_yard.py hand        the first part and the twin's judges alone
  BESIDE=<another commit's scan/tools/surfaces.py>    and that one's files and log against this one's with the words off, to the byte
They prove the code, and no number of a lot.
"""
import base64
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import own_ground as OG  # noqa: E402
import own_ground_judge as OJ  # noqa: E402

FT, IN = .3048, 39.37
RISE, WALL, UP = .2, 26., 2.5                                      # rise over run to the house along n = 0; the wall across the lawn, ft east, and how high the ground stands past it
FILES = ("surfaces-map.json", "mapcloud.bin", "square-tops.npz", "structures.json", "ground-passes.json")
raw = lambda p: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(p).read(), count=1) if p.endswith(".bin") else open(p, "rb").read()  # noqa: E731


def land(e, n, falls):
    e, n = np.asarray(e, float), np.asarray(n, float); return RISE * (n + 14) + UP * (e > WALL) if falls else 0. * e


def yard(d, falls):
    """Three walks. Each point past 20 ft carries the running average of what the phone last aimed at, as the app writes it (the second fault of 6.108 (1)); near ones their own column's floor; and near looks as the app keeps them since its bridge 13. A strip 12 ft wide each walk saw from afar alone, the others from near"""
    import square_looks_yard as YD
    B = YD.BUILT; boxes = [(-16, 46, 0, 16, -4, 21, B)]
    if falls:      # (shoot() has ground that falls to the east alone: here it is steps of half a foot north, an inch and a fifth each)
        boxes += [(a, b, n, n + .5, -9, float(land(a + 1, n + .25, 1)), B) for a, b in ((-60, WALL), (WALL, 80)) for n in np.arange(-40, 0, .5)]
    yk = ["other", "building", "turf", "tree", "sky"]; G = [YD.shoot(50 + q + 10 * falls, boxes, walks=1, photos=110, apart=1, east=(-15 + 9 * q, 24 + 9 * q), off=(9, 14), pitch=(-45, -6), scale=.01, bump=.01)[0] for q in range(3)]
    for q, w in enumerate(G):
        eyes = np.array([k["V"][0, 3] / FT for k in w["ask"]]); strip = 2 + 6 * ((q + 1) % 3); f = f"{d}/w{q}"; YD.files(f, w, [], yk); r = np.random.default_rng(q); R, LK = [], []; run = None
        for i, k in enumerate(w["ask"]):
            p = k["V"][:3, 3] + k["r"].reshape(-1, 1) * (YD.RAYS @ k["V"][:3, :3].T); e, n, h = p[:, 0] / FT, p[:, 1] / FT, p[:, 2] / FT - w["zero"]; hit = k["r"].ravel() > 0; up = h - land(e, n, falls); built = hit & ((n > -.1) | (up > .5) & (abs(e - WALL) > .4)); F = f"{f}/key-{i:04d}"
            a, y, m = (np.fromfile(F + x, np.uint8) for x in (".ade", ".yk", ".sem")); nn = hit.size; a[4:4 + nn] = np.where(built, 8, np.where(hit, 1, 0)); y[4:4 + nn] = np.where(hit, np.where(built, 1, 2), y[4:4 + nn]); m[4:4 + nn] = np.where(hit, np.where(built, 2, 6), 0); [v.tofile(F + x) for v, x in ((a, ".ade"), (y, ".yk"), (m, ".sem"))]
            # its kept points: 700 of the picture's own; what it aims at (the picture's middle), averaged over the last looks
            t = 1. + k["t"]; c = np.flatnonzero(hit & ~built); eye = k["V"][:3, 3] / FT - [0, 0, w["zero"]]
            if len(c) < 50:
                continue
            j = c[np.argmin(np.abs(c - nn // 2))]; run = h[j] if run is None else .8 * run + .2 * h[j]; s = r.choice(np.flatnonzero(hit), 700); afar = (e[s] > strip) & (e[s] < strip + 12); near = (k["r"].ravel()[s] < 6.) & ~afar; floor = (np.floor((land((np.floor(e[s] * FT) + .5) / FT, (np.floor(n[s] * FT) + .5) / FT, falls) + w["zero"]) * FT / .05) + .5) * .05; z = np.zeros((len(s), 6), "<f4"); z[:, 0] = np.where(afar, 1. + w["ask"][int(np.argmax(np.abs(eyes - strip - 6)))]["t"], t); z[:, 2], z[:, 3], z[:, 4] = e[s] * FT, p[s, 2], -n[s] * FT; z[:, 5] = np.where(near, floor, (run + w["zero"]) * FT + .0137); lb = np.zeros((len(s), 4), np.uint8); lb[:, 0] = np.where(built[s], 3, 7); R.append((z, lb))
            g = np.stack(np.meshgrid(np.arange(-8, 9), np.arange(-8, 9)), -1).reshape(-1, 2) + np.floor([eye[0] * FT / .25, -eye[1] * FT / .25]); a, b = (g[:, 0] + .5) * .25 / FT, -(g[:, 1] + .5) * .25 / FT; o = b < -.5; y = (land(a, b, falls) + w["zero"]) * FT + r.normal(0, .012) + r.normal(0, .01, len(g)); LK.append([round(1000 * t), *[round(float(v), 3) for v in (eye[0] * FT, k["V"][2, 3], -eye[1] * FT)], np.c_[g, np.round(1000 * y), 0 * y + 20][o].astype(int).ravel().tolist()])
        o = np.argsort(np.concatenate([z for z, _ in R])[:, 0], kind="stable"); R = [(np.concatenate([z for z, _ in R])[o], np.concatenate([b for _, b in R])[o])]; np.concatenate([z for z, _ in R]).tofile(f"{f}/cloud-0.bin"); np.concatenate([b for _, b in R]).tofile(f"{f}/labels-0.bin"); json.dump(dict(cellM=.25, looks=LK), open(f"{f}/near-0000.json", "w"))


def heights(out):
    """The 3D file: each point's place, how high it stands, whether the map took it for ground"""
    b = gzip.open(f"{out}/mapcloud.bin").read(); n = int.from_bytes(b[4:8], "little"); H = json.loads(b[8:8 + n]); at = 8 + n; at += -at % 4; P = np.frombuffer(b, "<i2", 3 * H["n"], at).reshape(-1, 3); at += 6 * H["n"]; at += -at % 4; at += 4 * H["n"]; u = np.frombuffer(b, np.uint8, H["n"], at); return P[:, :2] / 100 + H["middle"], P[:, 2] / 100, u


def dots(out, falls):
    """How far the bold ground dots stand from the true ground, the middle of each square foot of them (a dot's own depth errs by inches either way), the whole's middle taken out, in, at 50/80/95; on either side of the wall, how high its far side stands over the near one, ft"""
    P, z, u = heights(out); e, n = (P / FT).T; k = (u == 1) & (n < -1) & (n > -20) & (e > -12) & (e < 38) & (abs(e - WALL) > .6); d = z[k] / FT - land(e[k], n[k], falls); m = OJ.by_square(np.floor(e[k]).astype(int) * 1000 + np.floor(n[k]).astype(int), d)[1][0]; off = np.percentile(np.abs(m - np.median(m)) * 12, (50, 80, 95)); a, b = (np.median((z / FT - RISE * n * falls)[k][(lambda q: (q > lo) & (q < hi))(e[k] - WALL)]) for lo, hi in ((-2.5, -.6), (.6, 2.5))); return off, b - a


def whole(say):
    import roof_open_yard as RO
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="own-ground-"); enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode()  # noqa: E731
    try:
        def make(a):
            nm, word, falls, lidar, py, more = a; out = f"{d}/{nm}-{falls}{lidar}"; os.makedirs(out); env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", **more}; env.pop("SURF_STUDY", None)
            if word is not None:
                env["SURF_STUDY"] = "default asked-share tops" + word
            p = subprocess.run([sys.executable, py, *[f"{d}/{falls}/w{q}" for q in range(3)], "--reach", "14", "--ade", "--deck-label", *(["--lidar", f"{d}/l{falls}.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env=env); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]
            if lidar:
                subprocess.run(["node", f"{here}/ground-fix.mjs", f"{out}/surfaces-map.json", f"{d}/l{falls}.json"], check=True, capture_output=True)
            return out, RO.plain(p.stdout + p.stderr, out)
        i0, j0, w, h = -40, -40, 110, 70; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > -16) & (e < 46))[None] & ((n > 0) & (n < 16))[:, None]; json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 60)), open(f"{d}/l.json", "w")); E, N = np.meshgrid(e, n); g16 = lambda a: base64.b64encode(zlib.compress(np.round(a * FT * 100).astype("<i2").tobytes(), 9)).decode()  # noqa: E731
        for falls in (0, 1):      # (the lidar's own ground, for public/lib/walk-ground.js: what the walks' believed ground is set on)
            json.dump(dict(json.load(open(f"{d}/l.json")), ground=g16(land(E, N, falls)), groundBaseM=0.), open(f"{d}/l{falls}.json", "w"))
        for falls in (0, 1):
            yard(f"{d}/{falls}", falls)
        ways = ((1, 0), (1, 1), (0, 1)); py = f"{here}/surfaces.py"; W = dict(off="", why=" ground-why", sheet=" ground-under=sheet", own=" ground-under=own", half=" ground-under=half", none=None); jobs = [(a, W[a], *f, py, {}) for f in ways for a in W if a not in ("own", "half") or f == (1, 1)] + [("back", W["sheet"] + " ground-why", 1, 1, py, dict(TUNE_OLD="groundunder groundwhy"))]
        for q in range(3):      # (a lot whose walks are from before the near looks, as the first lot's all are)
            shutil.copytree(f"{d}/1/w{q}", f"{d}/2/w{q}"); os.remove(f"{d}/2/w{q}/near-0000.json")
        shutil.copy(f"{d}/l1.json", f"{d}/l2.json"); jobs.append(("why", W["why"], 2, 1, py, {}))
        if os.environ.get("BESIDE"):
            jobs += [("was" + a, W[a], *f, os.environ["BESIDE"], {}) for f in ways for a in ("off", "none")]
        with ThreadPoolExecutor(2) as Q:
            R = {(j[0], *j[2:4]): r for j, r in zip(jobs, Q.map(make, jobs))}
        alike = lambda a, b, fs=FILES: [f for f in fs if (os.path.exists(f"{a}/{f}"), os.path.exists(f"{b}/{f}")) != (False, False) and raw(f"{a}/{f}") != raw(f"{b}/{f}")]; tag = lambda s: [x for x in s.splitlines() if OG.TAG in x and "6.108" in x]  # noqa: E731
        for falls, lidar in ways:
            nm = ("the lawn rising 20%, a wall 2.5 ft across it" if falls else "a level lawn") + (", the lidar's house" if lidar else ", no lidar"); (off, said), (why, told), (new, log) = (R[a, falls, lidar] for a in ("off", "why", "sheet")); L = [x for x in told.splitlines() if x not in said.splitlines()]; assert not alike(off, why, [f for f in FILES if f != "square-tops.npz"]) and OJ.same(off, why) == [] and not tag(said), (nm, alike(off, why), OJ.same(off, why)[:5]); assert tag("\n".join(L)) == L and len(L) == 5 and max(map(len, L)) < 890, L; [say("    | " + x.strip()) for x in L] if lidar else None
            r = OJ.against(off, why); assert r[1] == "YES" and OJ.against(off, off) is None; q = subprocess.run([sys.executable, f"{here}/solids_beside.py", off, new], capture_output=True, text=True); r = OJ.against(off, new); assert q.stdout.splitlines()[-1].strip() == r[2] and len(tag(log)) == 4, (q.stderr, tag(log)); say(f"  {nm}: {r[2]}")
            assert r[1] == ("HOLDS" if lidar else "NOT TOLD") and (not lidar or json.load(open(f"{off}/surfaces-map.json"))["groundFix"]["n"] > 300), r[2]; assert json.load(open(f"{off}/ground-passes.json"))["walks"]
            (a, up0), (b, up1) = dots(off, falls), dots(new, falls); say(f"  {nm}: the 3D file's ground off the true one at 50/80/95, in: {OJ.three(a)} as made today, {OJ.three(b)} on the sheet" + (f"; the ground past the wall stands {up0:.1f} and {up1:.1f} ft over the ground before it ({UP} true)" if falls else "")); D = np.load(f"{why}/square-tops.npz"); assert {x[:5] for x in set(D.files) - set(np.load(f"{off}/square-tops.npz").files)} == {"gwhy_"} and D["gwhy_g"].shape[:2] == (3, 4)
            T = json.loads(str(D["gwhy_told"])); J = [json.load(open(f"{x}/ground-passes.json")) for x in (off, new)]; same_ = J[0] == J[1] or [J[0][x] for x in ("i0", "j0", "w", "h")] != [J[1][x] for x in ("i0", "j0", "w", "h")]; assert same_, "the walks' passes moved in one and the same box"
            if falls:
                assert b[1] < .6 * a[1] and abs(up1 - UP) < .35 and T["S2"]["sheet"] < .5 and T["S3"]["sheet"] < .6, (a, b, up1, T)
            else:
                assert b[1] < a[1] + .4, (a, b)
            assert not alike(R["none", falls, lidar][0], R["none", falls, lidar][0])
            if os.environ.get("BESIDE"):
                for x in ("off", "none"):
                    p, s = R["was" + x, falls, lidar]; q, t = R[x, falls, lidar]; assert s == t and not alike(p, q), ("off is not the commit's", nm, x, alike(p, q)); say(f"  {nm}, {'the bench words' if x == 'off' else 'no study word given'}: off, against the other commit's surfaces.py: {sum(os.path.exists(f'{q}/{f}') for f in FILES)} files and the log ({len(t.splitlines())} lines) the same to the byte")
        L = tag(R["why", 2, 1][1]); f = [x for x in L if "WITHOUT NEAR LOOKS" in x]; T = json.loads(str(np.load(f"{R['why', 2, 1][0]}/square-tops.npz")["gwhy_told"])); say("    | " + "".join(f).strip()); assert len(f) == 1 and len(L) == 6 and max(map(len, L)) < 890 and set(T["W2"].values()) == {"NOT TOLD"} and T["first"]["W2"]["sheet"] == T["first"]["W3"]["sheet"] == "HOLDS", (L, T)
        off = R["off", 1, 1]; back = R["back", 1, 1]; assert not alike(off[0], back[0]) and off[1] == back[1]; say("  turned back by TUNE_OLD (groundunder groundwhy): the files and the log as if the words had not been given")
        a, h, o, s = (dots(R[x, 1, 1][0], 1)[0] for x in ("off", "half", "own", "sheet")); say(f"  the rivals on the rising lawn: today {OJ.three(a)}, the null {OJ.three(h)}, own floors only {OJ.three(o)}, the sheet {OJ.three(s)}"); assert s[1] < .6 * min(h[1], a[1]) and s[1] < o[1] + .3 and h[1] > .8 * a[1]; assert all(np.load(f"{R[x, 1, 1][0]}/square-tops.npz")["gund_arm"] == x for x in ("own", "half", "sheet")); passes = [json.load(open(f"{R[x, 1, 1][0]}/ground-passes.json")) for x in ("off", "half", "own", "sheet")]; box = [[p[k] for k in ("i0", "j0", "w", "h")] for p in passes]; say(f"  the walks' passes of the four maps: {sum(p == passes[0] for p in passes)} of 4 the same, their boxes {'the same' if len({tuple(b) for b in box}) == 1 else 'not all the same: ' + str(box)}")
        bad = subprocess.run([sys.executable, py, f"{d}/1/w0"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "default ground-under=sheat"}); assert bad.returncode and "Error: ground-under=sheat is not known" in bad.stderr, bad.stderr[-300:]
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


def main(what="", say=print):
    t0 = time.time(); OG.selftest(say); OJ.selftest(say)
    if what != "hand":
        whole(say)
    say(f"own_ground_yard OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:])
