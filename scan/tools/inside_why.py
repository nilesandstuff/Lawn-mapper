#!/usr/bin/env python3
"""
WHY A HOUSE STAYS OPEN (core session, 2026-12-25; docs/TWIN-TUNING.md 6.72 (a)): what inside_walls.py was given at the lidar's big houses, a layer at a time. The bench alone; reads only. The true lidar file says where a
house is, on a lot where it is known to be right, and changes nothing.

    python scan/tools/inside_why.py <m1-inside.npz, surfaces.py's INSIDE_DUMP> <the true lidar file>
    python scan/tools/inside_why.py --selftest

Prints shares and feet: no ids, no places, no directions.
"""
import base64
import json
import sys
import zlib

import numpy as np

LAYERS = ("to_ground", "to_sky", "to_things", "walked", "ground", "plant", "deck", "roofed", "opened")
SAID = dict(to_ground="a line to the ground", to_sky="a line to the sky", to_things="a line of 20 ft or less, to a thing or the ground", walked="walked", ground="ground seen", plant="a plant's ground", deck="a deck", roofed="under a roof", opened="taken off for a look")


def house(lid, i0, j0, W, H):
    """The lidar's house squares on the walks' own"""
    k = np.frombuffer(zlib.decompress(base64.b64decode(lid["kinds"])), np.uint8).reshape(lid["h"], lid["w"]); r, c = np.mgrid[0:H, 0:W]; r, c = r + j0 - lid["j0"], c + i0 - lid["i0"]
    ok = (r >= 0) & (c >= 0) & (r < lid["h"]) & (c < lid["w"]); out = np.zeros((H, W), bool); out[ok] = k[r[ok], c[ok]] == 1; return out


def why(Z, lid, least=400, say=print):
    from scipy import ndimage
    own, up = Z["own"], Z["up"]; H, W = own.shape; box = lambda n: np.ones((2 * n + 1, 2 * n + 1))  # noqa: E731
    inner = ndimage.binary_erosion(house(lid, int(Z["i0"]), int(Z["j0"]), W, H), structure=box(2)); lab, n = ndimage.label(inner, structure=box(1)); got = []
    for q in sorted(range(1, n + 1), key=lambda q: -(lab == q).sum()):
        m = lab == q
        if m.sum() < least:
            continue
        rim = m & ~ndimage.binary_erosion(m, structure=box(1)); near = lambda x: float(ndimage.binary_dilation(x, structure=box(3))[rim].mean())  # noqa: E731
        band = ndimage.binary_dilation(rim, structure=box(3)); w = band & own; hs = up[w & (up > 0)] * 3.28084; deep = ndimage.binary_erosion(m, structure=box(3)); far = ndimage.distance_transform_edt(m)
        open_ = np.any([Z[k] for k in LAYERS], 0) & ~Z["face"] & ~Z["solid"]; share = {k: float((Z[k] & deep & ~Z["face"]).sum() / max(1, deep.sum())) for k in LAYERS}
        o = dict(sqft=int(m.sum()), seen_wall=near(own), as_high=near(Z["face"]), low=near(Z["low"]), heights=np.percentile(hs, [20, 50, 80]).tolist() if len(hs) else None, under=float((up[w] <= 0).mean()) if w.any() else None,
                 deep=int(deep.sum()), into=float((open_ & deep).sum() / max(1, deep.sum())), share=share, how_deep=np.percentile(far[open_ & deep], [50, 80, 95]).tolist() if (open_ & deep).any() else None,
                 inside_wall=float((Z["face"] & deep).sum() / max(1, deep.sum())))
        got.append(o)
        say(f"  WHY A HOUSE STAYS OPEN ({o['sqft']:,} sq ft): along its outline the walks have a wall of theirs on {100 * o['seen_wall']:.0f}%, one that counts as a house's on {100 * o['as_high']:.0f}%, one seen to end lower on {100 * o['low']:.0f}%"
            + (f"; those walls were seen {hs_(o['heights'])} ft up (20 / 50 / 80%)" if o["heights"] else "") + f". OVER 3 FT INSIDE IT ({o['deep']:,} sq ft): said to be looked into {100 * o['into']:.0f}%"
            + (f", {hs_(o['how_deep'])} ft in from its edge (50 / 80 / 95%)" if o["how_deep"] else "") + "; by " + ", ".join(f"{SAID[k]} {100 * v:.0f}%" for k, v in sorted(share.items(), key=lambda x: -x[1]) if v >= .005)
            + f"; walls of the walks' standing in it {100 * o['inside_wall']:.0f}%.")
    if not got:
        say(f"  WHY A HOUSE STAYS OPEN: the lidar has no house of {least} sq ft here.")
    return got


def hs_(v):
    return " / ".join(f"{x:.1f}" for x in v)


def selftest():
    z = lambda: np.zeros((60, 60), bool); k = np.zeros((60, 60), np.uint8); k[8:44, 8:44] = 1  # noqa: E731
    lid = dict(i0=5, j0=-3, w=60, h=60, kinds=base64.b64encode(zlib.compress(k.tobytes())).decode()); Z = {x: z() for x in (*LAYERS, "own", "face", "solid", "low", "high")}; Z |= dict(i0=5, j0=-3, up=np.zeros((60, 60), np.float32))
    Z["own"][10, 10:42] = Z["own"][41, 10:42] = True; Z["face"][10, 10:42] = True; Z["up"][10, 10:42] = 3; Z["up"][41, 10:42] = 1.5; Z["to_sky"][20:30, 10:42] = True; s = []
    o = why(Z, lid, say=s.append)[0]; assert o["sqft"] == 32 * 32 and .5 < o["seen_wall"] < .65 and .25 < o["as_high"] < .32 and o["deep"] == 26 * 26 and abs(o["into"] - 260 / 676) < 1e-9 and "to the sky 38%" in s[0], (o, s)
    lid["i0"] = 500; assert not why(Z, lid, say=s.append); print("inside_why: ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        why(dict(np.load(sys.argv[1])), json.load(open(sys.argv[2])))
