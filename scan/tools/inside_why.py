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
        if "gsq" in Z:
            o["cells"] = by_cell(Z, deep, say)
        if "names" in Z:
            o["walks"] = by_walk(Z, deep, H, W, say)
    if not got:
        say(f"  WHY A HOUSE STAYS OPEN: the lidar has no house of {least} sq ft here.")
    return got


GROUND, BUILT, USED_OUT = (1, 3, 4, 5), 8, 4      # surfaces.py's kinds of cell, and "left out" among its uses


def by_cell(Z, deep, say):
    """The very cells the map calls ground there: by walk (its number in the line-up), from a picture or among the points the phone kept, how far off, what the phone calls them"""
    k = Z["gsq"]; m = deep.ravel()[k]; k, s, r, l = k[m], Z["gsrc"][m], Z["grng"][m], Z["glab"][m]; out = []
    if not len(k):
        say("    NO GROUND CELL lies there."); return out
    w, kept = s // 100000, s % 100000 == 99999; n = np.bincount(k, minlength=deep.size)
    say(f"    THE GROUND CELLS THERE: {len(k):,} on {(n > 0).sum():,} sq ft (3 or more on {(n >= 3).sum():,}), {100 * kept.mean():.0f}% of them points the phone kept and in no picture; on {(np.bincount(np.unique(k * 1000 + w) // 1000, minlength=deep.size) > 1).sum():,} sq ft of two walks or more; by the phone's own label "
        + ", ".join(f"{int(v)}: {100 * (l == v).mean():.0f}%" for v in np.unique(l)))
    for q in np.unique(w):
        a = w == q; R = r[a & np.isfinite(r)] * 3.28084; d = dict(walk=int(q) + 1, cells=int(a.sum()), sqft=int((np.bincount(k[a], minlength=deep.size) >= 3).sum()), kept=float(kept[a].mean()), pics=len(np.unique(s[a & ~kept])))
        out.append(d); say(f"      walk {d['walk']} of the line-up: {d['cells']:,} cells, 3 or more on {d['sqft']:,} sq ft, {100 * d['kept']:.0f}% kept points, {d['pics']} pictures" + (f", {hs_(np.percentile(R, [20, 50, 80]))} ft off" if len(R) else ""))
    return out


def by_walk(Z, deep, H, W, say, cell=0.3048):
    """WHOSE is what stands in the house: every fourth cell of each walk that lies over 3 ft inside it. through: the line from its camera crosses a wall of the walks' own that stands as high as a house's (or the camera was inside: indoors)"""
    out = []
    for i, name in enumerate(Z["names"]):
        P = Z.get(f"p{i}")
        if P is None or not len(P):
            continue
        q = lambda x, y: (np.floor(y / cell).astype(int) - int(Z["j0"]), np.floor(x / cell).astype(int) - int(Z["i0"]))  # noqa: E731
        def on(m, x, y):
            r, c = q(x, y); ok = (r >= 0) & (c >= 0) & (r < H) & (c < W); v = np.zeros(len(r), bool); v[ok] = m[r[ok], c[ok]]; return v
        P = P[on(deep, P[:, 0], P[:, 1]) & (P[:, 8] != USED_OUT)]; gr = np.isin(P[:, 6], GROUND) & (np.abs(P[:, 4]) <= .15); hi = (P[:, 6] == BUILT) & (P[:, 4] > 2)
        if gr.sum() + hi.sum() < 20:
            continue
        cam = on(deep, P[:, 2], P[:, 3]); thru = np.zeros(len(P), bool)
        for s in np.linspace(.02, .98, 60):
            thru |= on(Z["face"], P[:, 2] + s * (P[:, 0] - P[:, 2]), P[:, 3] + s * (P[:, 1] - P[:, 3]))
        d = dict(walk=str(name), out=float(Z["out"][i]), ground=int(gr.sum()), overhead=int(hi.sum()), indoors=float(cam[gr | hi].mean()), through=float((thru & ~cam)[gr | hi].mean()), pics=int(len(np.unique(P[gr | hi][:, 9]))), rng=(np.percentile(P[gr | hi][:, 5], [20, 50, 80]) * 3.28084).tolist())
        r, c = q(P[gr][:, 0], P[gr][:, 1]); d["sqft"] = len(np.unique(r * W + c)); out.append(d)
        say(f"    {d['walk']}{' (out of place by ' + format(d['out'] * 3.28084, '.1f') + ' ft)' if d['out'] else ''}: ground on {d['sqft']:,} sq ft of it, {4 * d['ground']:,} cells, and {4 * d['overhead']:,} built ones over 6.6 ft up, from {d['pics']} pictures {hs_(d['rng'])} ft off; the camera itself in the house for "
            f"{100 * d['indoors']:.0f}% of them, a wall of the walks' in the way for {100 * d['through']:.0f}%.")
    return out


def hs_(v):
    return " / ".join(f"{x:.1f}" for x in v)


def selftest():
    z = lambda: np.zeros((60, 60), bool); k = np.zeros((60, 60), np.uint8); k[8:44, 8:44] = 1  # noqa: E731
    lid = dict(i0=5, j0=-3, w=60, h=60, kinds=base64.b64encode(zlib.compress(k.tobytes())).decode()); Z = {x: z() for x in (*LAYERS, "own", "face", "solid", "low", "high")}; Z |= dict(i0=5, j0=-3, up=np.zeros((60, 60), np.float32))
    Z["own"][10, 10:42] = Z["own"][41, 10:42] = True; Z["face"][10, 10:42] = True; Z["up"][10, 10:42] = 3; Z["up"][41, 10:42] = 1.5; Z["to_sky"][20:30, 10:42] = True; s = []
    o = why(Z, lid, say=s.append)[0]; assert o["sqft"] == 32 * 32 and .5 < o["seen_wall"] < .65 and .25 < o["as_high"] < .32 and o["deep"] == 26 * 26 and abs(o["into"] - 260 / 676) < 1e-9 and "to the sky 38%" in s[0], (o, s)
    P = np.zeros((400, 10), np.float32); P[:, 0] = np.linspace(20, 30, 400) * .3048; P[:, 1] = 25.5 * .3048; P[:, 6] = 1; P[:, 5] = 6; P[:, 2] = P[:, 0]; P[:, 3] = 0; Q = P.copy(); Q[:, 3] = 25.5 * .3048      # (one walk looks through the wall, one stands in the house)
    Z |= dict(gsq=np.r_[np.full(4, 25 * 60 + 25), 30 * 60 + 30], gsrc=np.r_[[7] * 4, 199999], grng=np.r_[[6.0] * 4, np.nan], glab=np.full(5, 7)); s.clear(); why(Z, lid | dict(i0=0, j0=0), say=s.append); assert "5 on 2 sq ft (3 or more on 1), 20%" in s[1] and "walk 2 of the line-up: 1 cells" in s[3], s
    Z |= dict(i0=0, j0=0, names=np.array(["a", "b"]), out=np.zeros(2), p0=P, p1=Q); lid |= dict(i0=0, j0=0); o = why(Z, lid, say=s.append)[0]["walks"]; assert [round(x["through"]) for x in o] == [1, 0] and [round(x["indoors"]) for x in o] == [0, 1] and o[0]["sqft"] in (10, 11), o
    lid["i0"] = 500; assert not why(Z, lid, say=s.append); print("inside_why: ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        why(dict(np.load(sys.argv[1])), json.load(open(sys.argv[2])))
