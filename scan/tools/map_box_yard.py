#!/usr/bin/env python3
"""A made-up yard for box-shapes (map_box.py; docs/TWIN-TUNING.md 6.112) and for the first bundle of small gains made together (docs/SCAN-PLAN.md 220): small_level_yard.py's yard with a second lidar house
that the map's edge cuts. Python 3.11, about 3 min.   python -I scan/tools/map_box_yard.py [<another commit's surfaces.py, for the off arm>]"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

BUNDLE = " ground-under=sheet step-tilt ceil-agree ceil-asked roof-open built-on-map-plants tree-green small-seen deck-level box-shapes"


def main(other=None, say=print):
    import base64
    import zlib

    import own_ground_judge as OJ
    import small_level_yard as SL
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="map-box-"); enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode()
    try:
        SL.yard(d); SL.lidar(f"{d}/l0.json")

        def make(nm, word, lid, py=f"{here}/surfaces.py"):
            out = f"{d}/{nm}"; os.makedirs(out); env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "SURF_STUDY": "default asked-share tops" + word}
            if lid:
                shutil.copy(lid, f"{out}/lidar-built.json")
            open(f"{out}/walks.txt", "w").write("\n".join(f"w{q}" for q in range(SL.WALKS)))
            p = subprocess.run([sys.executable, py, *[f"{d}/w{q}" for q in range(SL.WALKS)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{out}/lidar-built.json"] if lid else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env=env)
            assert p.returncode == 0, (nm, p.stderr[-1500:]); return out, p.stdout
        first, _ = make("first", "", f"{d}/l0.json"); J = json.load(open(f"{first}/structures.json")); x1, y0 = J["i0"] + J["w"], J["j0"]      # the map's right edge
        L = json.load(open(f"{d}/l0.json")); k = np.frombuffer(zlib.decompress(base64.b64decode(L["kinds"])), np.uint8).reshape(L["h"], L["w"]).copy(); t = np.frombuffer(zlib.decompress(base64.b64decode(L["tops"])), np.uint8).reshape(L["h"], L["w"]).copy()
        c = x1 - L["i0"]; r = y0 + J["h"] // 2 - L["j0"]; assert k[r - 5:r + 6, c - 4:c + 16].shape == (11, 20) and not k[r - 5:r + 6, c - 4:c + 16].any(), "room for the second house"; k[r - 5:r + 6, c - 4:c + 16] = 1; t[r - 5:r + 6, c - 4:c + 16] = 45; L["kinds"], L["tops"] = enc(k), enc(t); json.dump(L, open(f"{d}/l1.json", "w"))
        jobs = [("off", "", f"{d}/l1.json"), ("box", " box-shapes", f"{d}/l1.json"), ("all", BUNDLE, f"{d}/l1.json"), ("same", " box-shapes", f"{d}/l0.json"), ("none", "", None), ("none-box", " box-shapes", None)] + ([("was", "", f"{d}/l1.json", other)] if other else [])
        with ThreadPoolExecutor(2) as Q:
            R = {j[0]: x for j, x in zip(jobs, Q.map(lambda j: make(*j), jobs))}
        S = {n: SL.sheets(R[n][0]) for n in ("off", "box", "all")}; far = lambda n: (lambda k_, E, N: int(((k_ > 0) & (E > x1 - 4) & (E < x1 + 16) & (abs(N - (r + L["j0"] + .5)) < 6)).sum()))(S[n][0], S[n][3], S[n][4])      # noqa: E731
        H = {n: far(n) for n in S}; say(f"  the house the edge cuts, squares of its 220 on the map: today {H['off']}, box-shapes {H['box']}, all the words together {H['all']}"); assert H["off"] <= 50 and H["box"] >= 150 and H["all"] >= 150, H

        def inside(n):                      # what the map says on today's own squares, away from that house
            k_, E, N = S[n][0], S[n][3], S[n][4]; m = (E > J["i0"]) & (E < x1 - 12) & (N > y0) & (N < y0 + J["h"]); return k_[m]
        a, b = inside("off"), inside("box"); assert len(a) == len(b) and (a == b).all(), "on the squares it had, the map is as it was"; say("  on the squares it had already: the same to the square")
        assert OJ.same(first, R["same"][0]) == [], OJ.same(first, R["same"][0]); assert OJ.same(R["none"][0], R["none-box"][0]) == [] and R["none"][1] == R["none-box"][1]; say("  no shape cut, or no lidar: every file the same to the byte")
        if other:
            assert OJ.same(R["off"][0], R["was"][0]) == [] and R["off"][1] == R["was"][1]; say("  off, against the other commit: files and log the same to the byte")
        say("  THE BUNDLE'S WORDS TOGETHER ran whole: " + "; ".join(f"{w} {'spoke' if any(w.split('=')[0] in x for x in R['all'][1].splitlines()) else 'said nothing'}" for w in BUNDLE.split())); assert max(map(len, R["all"][1].splitlines())) < 2000
        k0, ka = S["off"][0], S["all"][0]; say(f"  solid / open deck, sq ft: today {(k0 == 4).sum()} / {(k0 == 5).sum()}, the bundle {(ka == 4).sum()} / {(ka == 5).sum()}")
        say("map_box_yard: ok")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


if __name__ == "__main__":
    main(*sys.argv[1:2])
