#!/usr/bin/env python3
"""
THE MADE-UP YARD OF THE STUDY WORD roof-open (docs/TWIN-TUNING.md 6.102): a house with a roof's edge 2 ft deep 8 ft up beside its wall, a low wall under a part of it, a porch on two posts, the same edge where the lidar has its roof, and a ceiling over the lawn where there is none;
drawn by square_looks_yard.py, put through surfaces.py whole, with a lidar and without.
  python -I scan/tools/roof_open_yard.py            the word off and on, and the looks' rule by hand
  BESIDE=<another commit's scan/tools/surfaces.py>  and that one's files and log against this one's with the word off, to the byte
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import square_looks_yard as YD  # noqa: E402
import tune_tops as TT  # noqa: E402

FT, B, H, W, I0, J0 = YD.FT, YD.BUILT, YD.H, YD.W, YD.I0, YD.J0
EAVE, PORCH, PHANTOM, UNDER, LIDARS = (0, 10, -2, 0), (12, 20, -8, 0), (22, 29, -14, -8), (4, 8, -1.6, -.6), (22, 30, -2, 0)
FILES = ("surfaces-map.json", "mapcloud.bin", "square-tops.npz")


def rule(say):
    """R4's own rule, by hand"""
    n = 41; thr, end = np.zeros((n, TT.NB), int), np.zeros((n, TT.NB), int); u = np.full(n, 2.4); thr[:, 1:6] = 5
    assert TT.looks_under(u, thr, end) == (41, 41, 205, 0, "HOLDS"), "a line counted for each foot it crosses is one line"; end[:11, 2] = 5; assert TT.looks_under(u, thr, end)[1::3] == (30, "FAILS"), "as many ended as went through is not more"; end[10, 2] = 4; assert TT.looks_under(u, thr, end)[1::3] == (31, "HOLDS")
    thr[:, 6:9] = 50; assert TT.looks_under(u, thr, end)[1] == 31, "the foot under the roof, and over it, is not asked"; assert TT.looks_under(u[:39], thr[:39], end[:39])[4] == "NOT TOLD" and TT.looks_under(u[:0], thr[:0], end[:0])[4] == "NOT TOLD"; say("  the looks' rule: counted once however many feet it crosses, the last foot under the roof not asked, 39 squares are not told")


def yard(d, yk):
    top = 8.; b = lambda r, a, z: (*r, a, z, B)  # noqa: E731
    G = YD.shoot(11, [(0, 30, 0, 16, 0, 18, B), b(EAVE, top, top + .7), b(PORCH, 8.5, 9.2), b(LIDARS, top, top + .7), b(UNDER, 0, 4), (12.2, 12.9, -7.8, -7.1, 0, 8.5, B), (19.1, 19.8, -7.8, -7.1, 0, 8.5, B)], walks=4, photos=60, apart=2, east=(-3, 33), pitch=(-14, 30))
    up = lambda r, z: (1, [(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)])  # noqa: E731
    for q, w in enumerate(G):
        YD.files(f"{d}/w{q}", w, [up(EAVE, top), up(PORCH, 8.5 - .5 * q), up(PHANTOM, 8.), up(LIDARS, top)] if q < 2 else [], yk)


def sheet(s, k):
    a = np.frombuffer(zlib.decompress(base64.b64decode(s[k])), np.uint8).reshape(s["h"], s["w"]); o = np.zeros((H, W), np.uint8); y, x = np.indices((H, W)); y, x = y + J0 - s["j0"], x + I0 - s["i0"]; ok = (y >= 0) & (x >= 0) & (y < s["h"]) & (x < s["w"]); o[ok] = a[y[ok], x[ok]]; return o


def plain(log, out):
    return re.sub(r"\d+(\.\d+)? s\b", "- s", log.replace(out, "OUT"))      # (a stopwatch is no part of what it says)


def main(say=print):
    t0 = time.time(); rule(say); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="roof-open-"); box = lambda *r: YD.box(*r)  # noqa: E731
    try:
        yard(d, ["other", "building", "turf", "tree", "sky"]); i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > 0) & (e < 30))[None] & ((n > 0) & (n < 16))[:, None] | ((e > LIDARS[0]) & (e < LIDARS[1]))[None] & ((n > LIDARS[2]) & (n < LIDARS[3]))[:, None]; enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode()  # noqa: E731
        json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w"))

        def make(name, study, lidar, py=f"{here}/surfaces.py"):
            out = f"{d}/{name}{lidar}"; os.makedirs(out); p = subprocess.run([sys.executable, py, *[f"{d}/w{q}" for q in range(4)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"})
            assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; return out, plain(p.stdout + p.stderr, out)
        raw = lambda p: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(p).read(), count=1) if p.endswith(".bin") else open(p, "rb").read()  # noqa: E731      (the 3D file says when it was made, to the second)
        for lidar in (True, False):
            nm = "with a lidar" if lidar else "without"; base = "default asked-share tops" + ("" if lidar else " roof-by-look"); off, said = make("off", base, lidar); on, told = make("on", base + " roof-open", lidar); a, b = (json.load(open(f"{x}/structures.json")) for x in (off, on)); what = b.pop("what"); U = sheet(b, "roofUnder"); b.pop("roofUnder"); aw = a.pop("what")
            assert "roofUnder" not in a and a == b and what.startswith(aw) and all(raw(f"{off}/{f}") == raw(f"{on}/{f}") for f in FILES[:2]), "the word adds a layer and changes nothing"; x, y = (dict(np.load(f"{q}/square-tops.npz")) for q in (off, on)); ru = y.pop("roof_under"); assert x.keys() == y.keys() and all(np.array_equal(x[q], y[q], equal_nan=x[q].dtype.kind == "f") for q in x)
            new = [q for q in told.splitlines() if q not in said.splitlines()]; assert len(new) == 2 + ("structures.json (" in "".join(new[2:])) and all(len(q) < 890 and "built things for the fused model" in q or "The built things for the fused model" in q for q in new), new; [say("    | " + q.strip()) for q in new[:2]]
            K, T = sheet(b, "kinds"), sheet(b, "tops"); at = {q: box(r) & (K == 4) for q, r in dict(eave=EAVE, porch=PORCH, phantom=PHANTOM, under=UNDER, lidar=LIDARS).items()}; at["eave"] &= ~box(UNDER); told_ = {q: (int(m.sum()), int(((U >= 15) & (U < 255) & m).sum())) for q, m in at.items()}; g = lambda q: U[at[q] & (U >= 15) & (U < 255)] / 10 / FT  # noqa: E731
            say(f"  {nm}: solid as made, and of it a roof over open air: " + ", ".join(f"{q} {x_} and {y_}" for q, (x_, y_) in told_.items()) + "; undersides " + ", ".join(f"{q} {np.median(g(q)):.1f} ft" for q in at if len(g(q))) + f"; {int((T[(U >= 15) & (U < 255)] == 0).sum())} without a top"); assert (K[(U > 0)] == 4).all() and not (U[box((0, 30, 0, 16))] > 0).any(), "no wall and no ground is a roof over open air"
            assert told_["eave"][1] <= told_["eave"][0] and told_["porch"][1] >= 30 and told_["phantom"][1] >= 30 and abs(np.median(g("phantom")) - 8) < .6 and abs(np.median(g("porch")) - 8.) < .6, told_; assert told_["under"][1] <= .35 * max(1, told_["under"][0]), told_      # (the porch: the lower of two walks' outlines, 8.5 and 8 ft)
            post = box((12, 13, -8, -7), (19, 20, -8, -7)); say(f"    the posts' own squares told open: {int(((U >= 15) & (U < 255) & post).sum())} of {int(post.sum())}")
            if os.environ.get("BESIDE"):
                was, w_said = make("was", base, lidar, os.environ["BESIDE"]); assert w_said == said and all(raw(f"{was}/{f}") == raw(f"{off}/{f}") for f in (*FILES, "structures.json")), "off is not the commit's"; say(f"  {nm}: off, against the other commit's surfaces.py: {len(FILES) + 1} files and the log ({len(said.splitlines())} lines) the same to the byte")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)
    say(f"roof-open selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
