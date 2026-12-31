#!/usr/bin/env python3
"""
THE STUDY WORD asked-far PUT THROUGH surfaces.py WHOLE (docs/TWIN-TUNING.md 6.103), on the made-up yard of roof_open_yard.py, with a lidar and without: the word prints and changes nothing. And before that, what it says, on a drawn yard and by hand.
  python -I scan/tools/asked_far_yard.py rules      only that, ten seconds
  python -I scan/tools/asked_far_yard.py            and the word off and on: every file the same, the log the same but for the lines added
  BESIDE=<another commit's scan/tools>              and that one's surfaces.py, with its own asked.py, against this one's with the word off: files and log, to the byte
"""
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import asked as ASK  # noqa: E402
import roof_open_yard as RY  # noqa: E402
import square_looks_yard as YD  # noqa: E402

FILES = (*RY.FILES, "structures.json")



def _far_yard(walks=3, aside=0., seed=5, photos=36):
    """judge_far's yard: a house front, a fence of 4 in pickets a foot apart, a railing of 1.5 in bars 5 in apart with a rail over them, a twig a quarter inch thick, and lawn; and points planted in it, a third of a kind a walk. aside: ft the last walk's
    points stand off. -> (points, cameras, walk, spell, looks, what each is)"""
    B = YD.BUILT; ft = YD.FT; pick = [(x, x + .33, 0., .1, 0, 4., B) for x in np.arange(-6, 2, 1.)]; bars = [(x, x + .125, 2., 2.12, 0, 3., B) for x in np.arange(4, 8, .42)] + [(4, 8, 2., 2.15, 3., 3.15, B)]; twig = [(9.5, 9.52, -1., 0., 3.5, 3.52, B)]
    G = YD.shoot(seed, [(-8, 14, 5, 8, 0, 12, B), *pick, *bars, *twig], walks=walks, photos=photos, apart=1.5, pitch=(-22, 8), east=(-6, 11), off=(5, 11), scale=.015, bump=.01, some=.9); looks = [g["ask"] for g in G]; r = np.random.default_rng(seed); X, K = [], []
    for g in G:
        for k in g["ask"]:
            k["V"][2, 3] -= g["zero"] * ft      # (one zero of height for all of them)

    def put(what, e, n, u):
        X.append(np.stack(np.broadcast_arrays(e, n, u), 1)); K.extend([what] * len(X[-1]))
    m = 900; u = r.uniform
    put("stray", u(-6, 11, m), u(-4, -2.6, m), u(2.6, 5, m)); put("fence", r.choice([p[0] for p in pick], m) + u(0, .33, m), 0., u(1.3, 3.9, m)); put("railing", r.choice([p[0] for p in bars[:-1]], m) + u(0, .125, m), 2., u(1.3, 2.9, m))
    put("twig", 9.51, u(-1, 0, m), 3.51); put("house", u(-7, 13, m), 5., u(1.5, 9, m)); put("before the wall", u(-7, 13, m), 4.5, u(1.5, 9, m)); put("behind it", u(-4, 10, m), 20., u(1.5, 6, m)); put("lawn", u(-6, 11, m), u(-4, -1, m), 0.)
    X = np.concatenate(X); w = np.arange(len(X)) % walks; C = np.array([looks[q][0]["V"][:3, 3] for q in w]); off = np.where(w == walks - 1, aside, 0.); X = X + np.c_[0 * off, -off, 0 * off]; return X * ft, C, w, np.full(len(X), 10 ** 6), looks, np.array(K)


def selftest_far(say=print):
    """THERE, CLEAR OR NEITHER, by hand and on a made-up yard (6.103)"""
    names = ["ground", "built", "trees", "low plants", "the rest"]; seen = {}

    def run(**k):
        P, C, w, s, looks, K = _far_yard(**k); R = ASK.ask(P, C, w, s, looks, by=True, clear=True); y, no, cl = R["nyes"], R["nno"], R["nclear"]; W = len(looks); me = np.arange(W)[:, None] != w[None]; m = me & (y + no >= .5); th, c = y > no, 2 * cl >= y + no
        assert (R["nclear"] <= R["nno"] + 1e-4).all(), "clear is a part of seen past"; tot = {v: R[v].sum(0) for v in ("yes", "through", "short")}; S = np.stack([ASK.share({v: tot[v] - R[v][q] for v in tot}) for q in range(W)])
        plain = ASK.ask(P, C, w, s, looks, by=True); assert all(np.array_equal(plain[v], R[v]) for v in plain) and "nclear" not in plain, "the new vote changes no other"
        out = {}
        for z in dict.fromkeys(K):
            q = m & (K == z); out[z] = (int(q.sum()), *(float(x[q].mean()) if q.any() else 0. for x in (th, ~th & c)), float(np.mean(np.nan_to_num(S[me & (K == z)], nan=9) < .1)))
        out["said"] = []; kind = np.array([dict(lawn=0, house=1).get(z, 4 if z == "stray" else 1) for z in K]); out["words"] = ASK.judge_far(P, C, w, s, looks, kind, names, out["said"].append); return out
    for nm, k in (("three walks", {}), ("one of them 8 in aside", dict(aside=.67)), ("two walks", dict(walks=2))):
        o = run(**k); lines, seen[nm] = o.pop("said"), o; o.pop("words"); say(f"  {nm}, there / clear for the walk left out (and a share under 10%): " + "; ".join(f"{z} {100 * a:.0f}% / {100 * b:.0f}% of {n:,} ({100 * lo:.0f}%)" for z, (n, a, b, lo) in o.items()))
        assert o["stray"][0] > 300 and o["stray"][2] > .85, ("a stray in open air is clear", o["stray"]); assert all(o[z][2] < .1 for z in ("fence", "railing", "house", "before the wall", "lawn")), ("a thing the depth catches now and then, and what stands 6 in before a wall, are not", o)
        assert o["behind it"][0] < 30, "what no other walk looked at is not judged"; assert all(len(v) < 890 for v in lines); [say("  | " + v) for v in lines if nm == "three walks"]
    assert seen["three walks"]["twig"][2] > .5, "KNOWN AND SAID: a twig the depth never catches passes for a stray here; rule L alone may take nothing out"
    # the tables by hand: quiet, a lone point, a cube that holds one borne out, and every word at its number
    W, n = 3, 3000; r = np.random.default_rng(1); P = np.c_[np.arange(n) * .2, np.zeros(n), np.zeros(n)]; walk = np.arange(n) % 3; kind = np.zeros(n, int); SH, CO = np.full((W, n), 200, np.uint8), np.ones((W, n), np.uint8); SH[:, ::2] = 255; none = np.zeros((5, 3)); q = lambda P, SH, CO, kind=kind, walk=walk: ASK.tell_far(P, walk, kind, W, SH, CO, none, names, lambda *_: None)  # noqa: E731
    assert q(P, SH, CO)["Q4 ground"][2] == 1000 * 3 - 0 or q(P, SH, CO)["Q4 ground"][2] > 2900, "each quiet one once a judging walk"; far = P.copy(); far[::2, 1] = 5; assert q(far, SH, CO)["Q4 ground"][2] == 0, "none borne out near: not quiet"
    sort = kind.copy(); sort[::2] = 1; assert q(P, SH, CO, sort)["Q4 built"][2] == 0, "its own sort alone counts"; same = P.copy(); same[::2] = P[1::2]; assert q(same, SH, CO)["Q4 ground"][2] < 1100, "a cube that holds one borne out shows that one, not the quiet one"
    big = np.r_[P, P + [0, 50, 0]]; two = lambda a: np.concatenate([a, a], -1); quiet_ = np.cumsum(two(SH)[0] == 255)  # noqa: E731
    for every, want, off in ((11, "FAILS", ()), (9, "HOLDS", ()), (2, "FAILS", (0, 1))):      # (1 in 11 of them not there; 1 in 9; and every other one, with two of the three judging walks finding them all)
        c2 = two(CO); c2[:, (two(SH)[0] == 255) & (quiet_ % every == 0)] = 3; c2[list(off)] = 1; o = []; assert ASK.tell_far(big, two(walk), two(kind), W, two(SH), c2, none, names, o.append)["Q4 ground"][2] > 5900; assert any("RULE Q4, ground" in v and v.endswith(want) for v in o), (every, want, o)
    for clear_, want in ((79, "FAILS"), (82, "HOLDS")):
        k = np.arange(n) % 100; assert q(P, np.zeros_like(SH), np.where(k < clear_, 2, 1).astype(np.uint8)[None].repeat(3, 0), np.full(n, 4))["L"] == want
    assert q(P, np.zeros_like(SH), np.stack([np.where(np.arange(n) % 10 < 9, 2, 1)] * 3).astype(np.uint8), np.full(n, 2))["L"] == "NOT TOLD", "trees are not asked by L"
    one = np.zeros((n, 3)); one[:, 0] = np.where(np.arange(n) < 2000, 1., 100 + np.arange(n) % 7); c1 = np.where(np.arange(n) < 2000, 2, 1).astype(np.uint8)[None].repeat(3, 0); rest = np.full(n, 4); far_ = np.zeros_like(SH); assert q(one, far_, c1, rest)["L"] == "FAILS"; c1[:, 2000:] = np.where(np.arange(1000) % 10 < 3, 1, 2)
    assert q(one, far_, c1, rest)["L_share"] > .85 and q(one, far_, c1, rest)["L"] == "FAILS", "nine in ten clear, and it is one place that makes them so"; alone = c1.copy(); alone[:] = 2; alone[1:] = 0; assert q(one, far_, alone, rest)["L"] == "NOT TOLD", "one walk alone is no word"
    say("asked-far: ok")


def main(say=print):
    t0 = time.time(); selftest_far(say); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="asked-far-")
    try:
        RY.yard(d, ["other", "building", "turf", "tree", "sky"]); i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > 0) & (e < 30))[None] & ((n > 0) & (n < 16))[:, None]
        enc = lambda a: RY.base64.b64encode(RY.zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); json.dump(dict(v=1, cellM=RY.FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w"))  # noqa: E731

        def make(name, study, lidar, py=here, walks=4):
            out = f"{d}/{name}"; os.makedirs(out); p = subprocess.run([sys.executable, f"{py}/surfaces.py", *[f"{d}/w{q}" for q in range(walks)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"})
            assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; raw = lambda f: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(f).read(), count=1) if f.endswith(".bin") else open(f, "rb").read()  # noqa: E731      (the 3D file says when it was made, to the second)
            return [raw(f"{out}/{f}") if os.path.exists(f"{out}/{f}") else None for f in FILES], RY.plain(p.stdout + p.stderr, out)
        for lidar, walks, nm in ((True, 4, "with a lidar"), *(((False, 4, "without"),) if os.environ.get("BESIDE") else ()), (False, 2, "without, two walks alone")):
            base, tag = "default asked-share tops", f"{int(lidar)}{walks}"; off, on = make("off" + tag, base, lidar, walks=walks), make("on" + tag, base + " asked-far", lidar, walks=walks); assert off[0] == on[0], "the word changed a file"
            a, b = off[1].splitlines(), on[1].splitlines(); new = [v for v in b if v not in a]; assert [v for v in b if v in a] == a and len(new) >= 6 and all(len(v) < 890 and "ASKED-FAR " in v for v in new) and "not done" not in " ".join(new) and any("RULE L" in v for v in new) and any("EACH WALK'S SIZE" in v for v in new), new[:9]
            say(f"  {nm}: on against off, {sum(f is not None for f in off[0])} files the same to the byte, {len(new)} lines added to the {len(a)} of the log"); [say("    | " + v.strip()[:400]) for v in new] if walks == 2 else None
            if os.environ.get("BESIDE"):
                was = make("was" + tag, base, lidar, os.environ["BESIDE"], walks); assert was[1] == off[1] and was[0] == off[0], "off is not the commit's"; say(f"  {nm}: off, against the other commit's: files and log ({len(a)} lines) the same to the byte")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    say(f"asked-far through surfaces.py: ok ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    selftest_far() if sys.argv[1:] == ["rules"] else main()
