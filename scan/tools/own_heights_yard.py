#!/usr/bin/env python3
"""
THE MADE-UP YARD OF THE STUDY WORDS ground-under=at<x><z> AND own-heights (docs/TWIN-TUNING.md 6.109): own_ground_yard.py's rising lawn with a wall across it, through surfaces.py whole (about a minute on two cores). It proves the code, and no number of a lot.
  python -I scan/tools/own_heights_yard.py
  BESIDE=<another commit's scan/tools/surfaces.py>    and that one's files and log against this one's with the words off, to the byte
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import own_ground_judge as OJ  # noqa: E402
import own_ground_yard as GY  # noqa: E402
import own_heights as HT  # noqa: E402

FT = .3048


def main(say=print):
    import base64
    import zlib

    import roof_open_yard as RO
    t0 = time.time(); HT.selftest(say); here = os.path.dirname(os.path.abspath(__file__)); py = f"{here}/surfaces.py"; d = tempfile.mkdtemp(prefix="own-heights-"); enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode()  # noqa: E731
    try:
        def make(a):
            nm, word, lidar, code, walks, more = a; out = f"{d}/{nm}-{lidar}"; os.makedirs(out); env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", **more}; env.pop("SURF_STUDY", None)
            if word is not None:
                env["SURF_STUDY"] = "default asked-share tops" + word
            p = subprocess.run([sys.executable, code, *[f"{d}/y/w{q}" for q in range(walks)], "--reach", "14", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env=env); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (nm, (p.stdout + p.stderr)[-2500:]); return out, RO.plain(p.stdout + p.stderr, out)
        i0, j0, w, h = -40, -40, 110, 70; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; E, N = np.meshgrid(e, n); k = (E > -16) & (E < 46) & (N > 0) & (N < 16)
        json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 60), ground=base64.b64encode(zlib.compress(np.round(GY.land(E, N, 1) * FT * 100).astype("<i2").tobytes(), 9)).decode(), groundBaseM=0.), open(f"{d}/l.json", "w"))
        GY.yard(f"{d}/y", 1)
        for q in range(3):      # an outline of ARCore's lying on each walk's lawn, 2 ft up: what planes() is for
            r = np.fromfile(f"{d}/y/w{q}/cloud-0.bin", np.float32).reshape(-1, 6); g = r[np.isfinite(r).all(1)]; c = np.median(g[:, [2, 4]], 0); x = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * 1. + c; y = [float(np.percentile(g[np.argsort(np.hypot(*(g[:, [2, 4]] - v).T))[:15], 3], 25)) + 2 * FT for v in x]; json.dump(dict(planes=[["p", 0, 0, np.c_[x[:, 0], y, x[:, 1]].ravel().tolist()]]), open(f"{d}/y/w{q}/planes.json", "w"))
        W = dict(off="", none=None, at00=" ground-under=at00", at44=" ground-under=at44", half=" ground-under=half", at13=" ground-under=at13", own=" own-heights", one=" own-heights=one", against=" own-heights=against"); T = dict(TUNE_OLD="groundunder ownheights"); both = " own-heights ground-under=at13"
        beside = bool(os.environ.get("BESIDE")); jobs = [(a, W[a], 1, py, 3, {}) for a in W if a != "none" or beside] + [(a, W[a], 0, py, 3, {}) for a in ("off", "own", "none")[:2 + beside]] + [("back", both, 1, py, 3, T), ("moved", " asked-apply own-heights", 1, py, 3, {}), ("lone", "", 1, py, 1, {}), ("lonely", W["own"], 1, py, 1, {})]
        if beside:
            jobs += [("was" + a, W[a], l, os.environ["BESIDE"], 3, {}) for l in (0, 1) for a in ("off", "none")]
        with ThreadPoolExecutor(2) as Q:
            R = {(j[0], j[2]): r for j, r in zip(jobs, Q.map(make, jobs))}
        alike = lambda a, b: [f for f in GY.FILES if (os.path.exists(f"{a}/{f}"), os.path.exists(f"{b}/{f}")) != (False, False) and GY.raw(f"{a}/{f}") != GY.raw(f"{b}/{f}")]; mine = lambda s: [x for x in s.splitlines() if "THE DOTS AT THEIR OWN HEIGHTS" in x]  # noqa: E731
        off, said = R["off", 1]; assert not mine(said)
        for l in (0, 1) if beside else ():
            for x in ("off", "none"):
                (p, s), (q, t) = R["was" + x, l], R[x, l]; assert s == t and not alike(p, q), (x, l, alike(p, q)); say(f"  {'with' if l else 'no'} lidar, {'the bench words' if x == 'off' else 'no study word given'}: off, against the other commit's surfaces.py: {sum(os.path.exists(f'{q}/{f}') for f in GY.FILES)} files and the log ({len(t.splitlines())} lines) the same to the byte")
        assert not alike(off, R["back", 1][0]) and said == R["back", 1][1]; say("  turned back by TUNE_OLD (groundunder ownheights): the files and the log as if the words had not been given")
        # A: the draws. at00 is today; at44 is `half` in every file of the map, and in the 3D file but for the heights, where `half` had 6.108's lift() and a draw has today's
        z = OJ.same(off, R["at00", 1][0]); assert set(z) == {"square-tops gund_arm in one alone", "square-tops gund_done in one alone"}, z; z = [x for x in OJ.same(R["half", 1][0], R["at44", 1][0]) if x != "square-tops gund_arm"]; a, b = (HT.cloud(f"{R[x, 1][0]}/mapcloud.bin") for x in ("half", "at44")); say(f"  at00 is today's map to the byte; at44 beside half differs in: {', '.join(z) or 'nothing'}; dots {len(a[1]):,} and {len(b[1]):,}")
        assert not [x for x in z if not x.startswith(("mapcloud", "square-tops"))], z; assert OJ.same(off, R["at13", 1][0]) and str(np.load(f"{R['at13', 1][0]}/square-tops.npz")["gund_arm"]) == "at13" and "ground-under=at13" in R["at13", 1][1]
        # B: nothing but heights
        for a, l in (("own", 1), ("one", 1), ("against", 1), ("own", 0)):
            out, log = R[a, l]; f = R["off", l]; r = HT.against(f[0], out); assert r[1] == "HOLDS" and len(r[2]) < 890, r; q = subprocess.run([sys.executable, f"{here}/solids_beside.py", f[0], out], capture_output=True, text=True); assert q.stdout.splitlines()[-1].strip() == r[2], q.stderr; L = mine(log); assert len(L) == 1 and len(L[0]) < 890 and HT.TAG in L[0] and "NOT DONE" not in L[0] and [x for x in log.splitlines() if x not in L] == f[1].splitlines(), [x for x in log.splitlines() if x not in L and x not in f[1].splitlines()][:3]; say(f"    | {L[0].strip()}\n  {r[2]}")
            H, P, rest = HT.cloud(f"{out}/mapcloud.bin"); u = np.frombuffer(rest, np.uint8, H["n"], 4 * H["n"] + -(6 * H["n"]) % 4); at = 0; assert len(H["planes"]) == 3 and (u == 1).any()
            for q, w_ in enumerate(H["walks"]):      # the outline 2 ft over the lawn still stands 2 ft over that walk's own dots
                g = P[at:at + w_["n"]][u[at:at + w_["n"]] == 1]; at += w_["n"]; c = np.array(H["planes"][q][2]).reshape(-1, 3); near = np.hypot(*(g[:, :2] - c[0, :2]).T) < 45; z = np.percentile(g[near, 2], 50) if near.sum() > 5 else np.nan; assert not np.isfinite(z) or abs(c[0, 2] - z - 61) < 20, (a, q, c[0], z)
        assert HT.against(off, off) is None and HT.against(off, R["at13", 1][0]) is None and "VOID" in HT.against(R["at13", 1][0], R["own", 1][0])[2]
        assert "NOT DONE" in mine(R["moved", 1][1])[0] and "heights" not in HT.cloud(f"{R['moved', 1][0]}/mapcloud.bin")[0]; r = HT.against(R["lone", 1][0], R["lonely", 1][0]); assert r[1] == "HOLDS", r; say(f"  one walk alone: {r[2]}")
        bad = subprocess.run([sys.executable, py, f"{d}/y/w0"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "default own-heights=sheet"}); assert bad.returncode and "Error: own-heights=sheet" in bad.stderr, bad.stderr[-300:]
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)
    say(f"own_heights_yard OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
