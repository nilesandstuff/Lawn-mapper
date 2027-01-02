#!/usr/bin/env python3
"""
THE MADE-UP YARDS THAT TRY 6.128 (core session, 2027-01-02; docs/TWIN-TUNING.md 6.128 (6)): each thing that can move D4 put in by itself, through ground-sheet.mjs --level and ground_sheet_level.py whole. No lot's numbers are in it.

    python -I scan/tools/ground_sheet_level.py --selftest            (a minute and a half; node is needed)
    python -I scan/tools/ground_sheet_level_yard.py <cause>[,<cause>..] <seed>[,<seed>..] [side, ft]      what the print says of them
"""
import base64
import gzip
import json
import os
import subprocess
import sys
import tempfile
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ground_sheet_judge as GJ  # noqa: E402
import ground_sheet_level as L  # noqa: E402
import ground_sheet_yard as Y  # noqa: E402

FT, IN = .3048, 2.54      # m; cm
BOLD, FAINT = 180, 40


# r, x and y (ft, the map's own), height (cm), which walk -> height, what the other looks say of it
def none(r, x, y, z, q):
    """strays either way, faint or not by lot"""
    return z, r.random(len(z)) < .13


def asking(r, x, y, z, q, many=.25, far=7):
    """6.128 (1): as many strays over the floor as under it; the other looks find 9 in 10 of those over it and 1 in 10 of those under it"""
    k, up = r.random(len(z)) < many, r.random(len(z)) < .5; return z + k * IN * np.where(up, 1, -1) * r.uniform(3, far, len(z)), k & (r.random(len(z)) < np.where(up, .9, .1))


def patches(r, x, y, z, q):
    """the same, where some 3 ft places have four times the strays of others"""
    return asking(r, x, y, z, q, np.where((np.floor(x / 3) * 7 + np.floor(y / 3) * 13) % 3 == 0, .5, .12), 10)


def plants(r, x, y, z, q):
    """low plants in one 3 ft place of four: 3 dots in 10 stand 2 to 8 in up there and are rightly faint"""
    k = (np.floor(x / 3) * 7 + np.floor(y / 3) * 13) % 4 == 0; f = r.random(len(z)) < np.where(k, .3, .07); return z + f * k * IN * r.uniform(2, 8, len(z)), f


def both(r, x, y, z, q):
    """`asking` everywhere alike AND `plants` in places: the bold are the nearer where the plants stand and the worse everywhere else. Half the lift and more is the surface's rightly, and nobody may say THE BOLD ARE RIGHT"""
    z, f = asking(r, x, y, z, q); z, g = plants(r, x, y, z, q); return z, f | g


def region(r, x, y, z, q):
    """the same, the asking's lean over half the yard alone"""
    a, f = asking(r, x, y, z, q); k = y < np.median(y); z, g = plants(r, x, y, np.where(k, a, z), q); return z, f & k | g


def strewn(r, x, y, z, q):
    """3 faint dots in 4 stand over the floor, everywhere alike, and no dot under it is wrongly bold: nothing here can tell this from `asking`"""
    f = r.random(len(z)) < .13; return z + f * IN * np.where(r.random(len(z)) < .75, 1, -1) * r.uniform(2, 9, len(z)), f


def one_walk(r, x, y, z, q):
    """one walk stands 7 in high on a third of the yard, and most of its dots there are faint"""
    k = (q == 2) & (y < np.percentile(y, 33)); return z + k * 7 * IN, np.where(k, r.random(len(z)) < .85, r.random(len(z)) < .05)


def low_bold(r, x, y, z, q):
    """in one 4 ft place of five the many agree and stand 3.5 in low; the faint ones there have it right"""
    k = (np.floor(x / 4) * 7 + np.floor(y / 4) * 13) % 5 == 0; f = r.random(len(z)) < np.where(k, .35, .03); return z - (k & ~f) * 3.5 * IN, f


def places(r, x, y, z, q):
    """whole 12 ft places stand up by lot, a few of them much, dots, floor and all: no square's floor is moved"""
    t = r.exponential(5, (60, 60)); return z + IN * t[np.floor(x / 12).astype(int) % 60, np.floor(y / 12).astype(int) % 60], r.random(len(z)) < .13


def floors(r, x, y, z, q):
    """the asking's lean by whole floors: each walk stands a few inches off by 4 ft places of its own, and where it stands high it is found faint, where low hardly ever. The bold stand too low; a high walk is wrong all the same"""
    t = r.normal(0, 3, (int(q.max()) + 1, 200, 200)) * IN; t = t[q, np.floor(x / 4).astype(int) % 200, np.floor(y / 4).astype(int) % 200]; return z + t, r.random(len(z)) < np.where(t > 3 * IN, .8, np.where(t < -3 * IN, .05, .03))


CAUSES = dict(both=both, region=region, floors=floors, none=none, asking=asking, patches=patches, plants=plants, strewn=strewn, one_walk=one_walk, low_bold=low_bold, places=places)


def planted(d, cause, seed=1, off=0., steps=0., passes=False, **kw):
    """-> a yard's file with the cause in it, its twin beside it. off: how far (m) the file stands from the twin before it is brought to it; steps: how high (in) a step the twin calls one square foot in six; passes: near looks beside it, half an inch off the truth a square, and one walk's wild ones"""
    f = Y.yard(d, **{**dict(seed=seed, extra=False, s=3.2, own=1.5, per=5), **kw}); b = bytearray(gzip.open(f).read()); n = int.from_bytes(b[4:8], "little"); h = json.loads(bytes(b[8:8 + n])); N, up = h["n"], lambda k: k + -k % 4; at = up(8 + n); P = np.frombuffer(bytes(b[at:at + 6 * N]), "<i2").reshape(-1, 3).copy()
    z, faint = CAUSES[cause](np.random.default_rng(seed), *((P[:, :2] / 100. + h["middle"]) / FT).T, P[:, 2].astype(float), np.repeat(np.arange(len(h["walks"])), [w["n"] for w in h["walks"]])); P[:, 2] = np.round(z); b[at:at + 6 * N] = P.astype("<i2").tobytes(); g = h["grid"]; a = at + up(6 * N) + up(4 * N) + up(N) + 2 * up(g["w"] * g["h"]) + 2 * up(N)
    b[a:a + N] = np.where(faint, FAINT, BOLD).astype("u1").tobytes(); gzip.open(f, "wb", 1).write(bytes(b)); M = np.array(json.load(open(f"{d}/map.json"))["M"]).reshape(4, 4); M[2, 3] -= off; json.dump(dict(M=M.ravel().tolist()), open(f"{d}/map.json", "w"))
    if steps:
        C = dict(np.load(f"{d}/clean.npz")); k = np.random.default_rng(seed + 50).random(len(C["g_y"])) < 1 / 6; C["g_step"] = k; C["g_lo"], C["g_hi"] = (C["g_y"] + s * k * steps / 2 * .0254 for s in (-1, 1)); np.savez_compressed(f"{d}/clean.npz", **C)
    if passes:
        M[2, 3] += off; q = np.arange(g["w"] * g["h"]); B = np.linalg.inv(M); X = np.c_[(q % g["w"] + .5 + g["i0"]) * FT, (q // g["w"] + .5 + g["j0"]) * FT, 0. * q] @ B[:3, :3].T + B[:3, 3]; x, y = X[:, 0] / FT, X[:, 2] / FT; q = q[(x > 0) & (y > 0) & (x < Y.SIDE) & (y < Y.SIDE)]; r = np.random.default_rng(seed); W = []; z_ = lambda v: base64.b64encode(zlib.compress(v.tobytes())).decode()  # noqa: E731
        for i, wild in enumerate((0, 0, 1)):
            k = q[r.random(len(q)) < .6]; W.append(dict(walk=Y.UNREAD if wild else str(100 + i), k="", z="", sk=z_(np.r_[k, k + g["w"] * g["h"]].astype("<i4")), sz=z_(np.tile((Y.truth(x[k], y[k], "yard") + r.normal(0, .5, len(k)) + wild * r.normal(0, 90, len(k))) * .0254 + 3.3 * i, 2).astype("<f4"))))
        json.dump(dict(w=g["w"], h=g["h"], i0=g["i0"], j0=g["j0"], walks=W), open(f"{d}/ground-passes.json", "w"))
    return f


def go(cause, seed=1, twin=True, spoil=None, leave=(), **kw):
    """One yard through the whole of it -> its cause, whose middle is wrong, its numbers, the word of the bold's own surface, the lines"""
    with tempfile.TemporaryDirectory() as d:
        f = planted(d, cause, seed, **kw); q = subprocess.run(["node", os.path.join(HERE, "ground-sheet.mjs"), f"{d}/sheet", "--level", *([] if twin else ["--alone"]), f"made={f}"], capture_output=True, text=True, stdin=subprocess.DEVNULL); assert q.returncode == 0, q.stdout + q.stderr
        if spoil:
            spoil(f"{d}/sheet")
        out = []; W, N, O = L.run(f"{d}/sheet", dict(made=f), *((f"{d}/clean.npz", f"{d}/map.json") if twin else (None, None)), leave, out.append); assert max(map(len, out)) < 890, max(out, key=len); return (*W["made"], N["made"], O["made"], out)


def higher(folder):
    """The drawing's own fault: every surface put up by 0.4 in of what its dots say"""
    for m in ("made", "made-bold"):
        for k in ("at", "centre8", "z8"):
            a = np.load(f"{folder}/{m}/{k}.npy"); on = np.load(f"{folder}/{m}/on8.npy") > 0 if k == "z8" else True; np.save(f"{folder}/{m}/{k}.npy", (a + np.where(on, 1, 0)).astype(a.dtype))


def selftest(say=print):
    Y.SIDE = 72

    def must(what, cause, why, whose, both=None, **kw):
        c, w, R, O, out = go(cause, **kw); say(f"  {what}: {c}, {w}; D4 {R.get('D4', np.nan):+.2f}, of it the heaps {R.get('heap', np.nan):+.2f}, the faint's say {R.get('say', np.nan):+.2f}, counted {R.get('count', np.nan):+.2f}; the bold alone {O}"); assert (why is None or c == why) and w == whose and (both is None or both(R, out)), (what, c, w, R, out); return R
    must("nothing wrong", "none", "NONE", "NOT TOLD", lambda R, o: abs(R["by_all"]) < .1)
    must("the asking's lean, everywhere alike: the place is known, not who is right", "asking", "THE FAINT DOTS", "NOT TOLD", lambda R, o: R["say"] > .25 and abs(R["heap"] + R["say"] + R["count"] + R["round"] - R["D4"]) < 1e-6)
    must("the same, more of it in some places: the bold stand too low", "patches", "THE FAINT DOTS", "THE SURFACE IS RIGHT")
    must("the asking's lean by whole walks' floors: no walk by itself may say the bold are right", "floors", "THE FAINT DOTS", "NOT TOLD", lambda R, o: R["say"] > .25, own=1., s=2.4)
    must("low plants, rightly faint; near looks beside, one walk's of them wild and not to be read", "plants", "THE FAINT DOTS", "THE BOLD ARE RIGHT", lambda R, o: R["even"][2] < .15 and any("NEAR LOOKS" in v and "THE FLOOR OF THE BOLD IS THE NEARER" in v for v in o), passes=True)
    for what, cause in (("the asking's lean everywhere AND low plants in places: the bold are nearer in places and too low everywhere, so not told", "both"), ("the same, the lean over half the yard alone", "region")):
        must(what, cause, "THE FAINT DOTS", "NOT TOLD", lambda R, o: R["shape"] == -1 and R["even"][0] > .4 and any("everywhere alike, and of that" in v for v in o))
    must("the bold low in places", "low_bold", None, "THE SURFACE IS RIGHT")
    must("faint dots strewn over the floor everywhere alike", "strewn", "THE FAINT DOTS", "NOT TOLD")
    must("whole 12 ft places lie unevenly on the twin: no floor moved", "places", "TWO HEAPS", "NOT TOLD", lambda R, o: abs(R["D4"]) > .15 and abs(R["by_all"]) < .1)
    must("the surface itself put up", "none", "THE DRAWING", "NOT TOLD", lambda R, o: R["by_bold"] > .3, spoil=higher)
    a, b = (must(f"step squares in the twin, the file brought from {t}", "none", "NONE", "NOT TOLD", steps=9, off=m) for t, m in (("under", -208.), ("over", 208.)))
    assert a["judged"] < a["D4"] - .05 and b["judged"] > b["D4"] + .05 and abs(a["over"] - b["judged"]) < .02 and abs(a["D4"] - b["D4"]) < .01 and max(abs(v["own"]) for v in (a, b)) < .1, ("the zero's two answers", a, b)
    c, w, R, O, out = go("asking", twin=False); assert c is None and w == "NOT TOLD" and O == "HOLDS step 0" and R["by_all"] - R["by_bold"] > .25 and not any("BY THE TWIN" in v for v in out), (c, w, O, out); say(f"  the asking's lean on a lot with no twin: by the dots alone; the bold alone {O}")
    assert L.cause(.3, .15, .15, 0, .15, .0) == "SEVERAL" and L.cause(-.3, 0, -.3, 0, -.3, 0) == "THE FAINT DOTS" and L.cause(.3, .3, 0, 0, .3, .3) == "THE DRAWING" and L.cause(.3, .3, 0, 0, -.4, -.4) == "TWO HEAPS"
    print("ground_sheet_level selftest: ok")


if __name__ == "__main__":
    Y.SIDE = int(sys.argv[3]) if len(sys.argv) > 3 else 96
    for c_ in sys.argv[1].split(","):
        for s_ in sys.argv[2].split(","):
            r_ = go(c_, int(s_)); print(f"===== {c_} {s_}: {r_[0]}, {r_[1]}; the bold alone {r_[3]}"); [print(v) for v in r_[4] if "WHY" in v]
