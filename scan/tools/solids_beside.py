#!/usr/bin/env python3
"""
WHAT ONE MADE MAP HAS SOLID, OR A DECK, AND ANOTHER HAS NOT (core session, 2026-12-25; docs/TWIN-TUNING.md 6.73). The bench alone: the maps of one `make` run, each beside its first. It judges what the walks put by the walks' own
walls; the lidar's houses are read for one thing, whether a standing house lost any of its solid.

    python scan/tools/solids_beside.py <first map's folder> <the other's>
    python scan/tools/solids_beside.py --selftest

Reads structures.json, and square-tops.npz where both runs had the study word `tops` (by which way each square was made). Prints square feet and shares: no ids, no places, no directions.
"""
import base64
import json
import os
import sys
import zlib

import numpy as np

SOLID, DECK, OWN_FT = 4, 5, 2


def laid(f, k, box):
    """A map's layer on the squares of `box` (i0, j0, w, h)"""
    a = np.frombuffer(zlib.decompress(base64.b64decode(f[k])), np.uint8).reshape(f["h"], f["w"]); out = np.zeros((box[3], box[2]), np.uint8); r, c = f["j0"] - box[1], f["i0"] - box[0]
    out[r:r + f["h"], c:c + f["w"]] = a; return out


def beside(A, B, lid=None, ways=None):
    """A, B: structures.json as read; lid: the lidar's file; ways: B's {(i, j): way}, tune_tops.WAYS -> counts, sq ft (a square is a foot)"""
    from scipy import ndimage
    fs = [f for f in (A, B, lid) if f]; i0, j0 = min(f["i0"] for f in fs), min(f["j0"] for f in fs); box = (i0, j0, max(f["i0"] + f["w"] for f in fs) - i0, max(f["j0"] + f["h"] for f in fs) - j0)
    a, b = laid(A, "kinds", box), laid(B, "kinds", box); new, gone = (b == SOLID) & (a != SOLID), (a == SOLID) & (b != SOLID); big = lambda m: (lambda l, n: sorted((np.bincount(l.ravel())[1:]).tolist(), reverse=True)[:5] if n else [])(*ndimage.label(m, np.ones((3, 3))))  # noqa: E731
    o = dict(was=int((a == SOLID).sum()), now=int((b == SOLID).sum()), new=int(new.sum()), gone=int(gone.sum()), new_deck=int((new & (a == DECK)).sum()), deck_was=int((a == DECK).sum()), deck_now=int((b == DECK).sum()), pieces=big(new), pieces_gone=big(gone))
    if lid:
        h = laid(lid, "kinds", box) == 1; o |= dict(house=int(h.sum()), house_was=int((h & (a == SOLID)).sum()), house_now=int((h & (b == SOLID)).sum()), house_lost=int((h & gone).sum()), new_in=int((h & new).sum()))
    if ways is not None:
        w = np.zeros((box[3], box[2]), np.uint8)
        for (i, j), v in ways.items():
            w[j - j0, i - i0] = v
        own = np.isin(w, (3, 4, 5, 6)) & (b == SOLID); near = ndimage.binary_dilation(own, np.ones((3, 3)), iterations=OWN_FT); v, n = np.unique(w[new], return_counts=True)
        o |= dict(by={int(x): int(y) for x, y in zip(v, n)}, bare=int((new & ~near).sum()))
    return o


def said(o, name=""):
    n = lambda v: f"{v:,}"  # noqa: E731
    s = f"  BESIDE THE FIRST MAP{f' ({name})' if name else ''}: solid {n(o['was'])} -> {n(o['now'])} sq ft, {n(o['new'])} new ({100 * o['new'] / max(1, o['was']):.1f}% of what was; {n(o['new_deck'])} of it was deck; pieces {', '.join(map(n, o['pieces'])) or 'none'}), {n(o['gone'])} gone ({', '.join(map(n, o['pieces_gone'])) or 'none'}); deck {n(o['deck_was'])} -> {n(o['deck_now'])}."
    if "house" in o:
        s += f" Under the lidar's houses, {n(o['house'])} sq ft: solid {n(o['house_was'])} -> {n(o['house_now'])}, {n(o['house_lost'])} lost, {n(o['new_in'])} of the new."
    if "bare" in o:
        from tune_tops import WAYS
        s += f" The new squares by how they were made: {'; '.join(f'{WAYS[k]} {n(v)}' for k, v in sorted(o['by'].items(), key=lambda x: -x[1])) or 'none'}. NO WALL OF THE WALKS' OWN WITHIN {OWN_FT} FT of {n(o['bare'])} of them ({100 * o['bare'] / max(1, o['new']):.0f}%)."
    return s


def ways_of(d):
    f = os.path.join(d, "square-tops.npz")
    if not os.path.exists(f):
        return None
    z = np.load(f); i0, j0, W, _ = (int(v) for v in z["grid"]); return {(i0 + int(q) % W, j0 + int(q) // W): int(v) for q, v in zip(z["at"], z["way"])}


def selftest():
    pack = lambda m, i, j: dict(i0=i, j0=j, w=m.shape[1], h=m.shape[0], kinds=base64.b64encode(zlib.compress(m.astype(np.uint8).tobytes())).decode())  # noqa: E731
    a, b = np.zeros((20, 30)), np.zeros((22, 34)); a[5:8, 5:8] = SOLID; a[12, 12] = SOLID; a[15, 5:9] = DECK; b[7:10, 7:12] = SOLID; b[17, 7:9] = SOLID; h = np.zeros((20, 30)); h[4:10, 4:11] = 1      # (b's corner lies 2 squares off a's)
    o = beside(pack(a, 0, 0), pack(b, -2, -2), pack(h, 0, 0), {(5, 5): 1, (8, 5): 3, (5, 15): 7, (6, 15): 7})
    assert (o["was"], o["now"], o["new"], o["gone"], o["new_deck"]) == (10, 17, 8, 1, 2) and (o["house_was"], o["house_now"], o["house_lost"], o["new_in"]) == (9, 15, 0, 6) and o["pieces"] == [6, 2] and o["bare"] == 2 and o["by"][7] == 2, o
    said(o); print("solids_beside: ok")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        a, b = sys.argv[1:3]; J = lambda d, f: json.load(open(os.path.join(d, f)))  # noqa: E731
        lid = next((x for x in (J(d, "lidar-built.json") for d in (a, b) if os.path.exists(os.path.join(d, "lidar-built.json"))) if x.get("kinds")), None)
        print(said(beside(J(a, "structures.json"), J(b, "structures.json"), lid, ways_of(b)), os.path.basename(b.rstrip("/")).replace("maps-", "")))
        if (r := __import__("deck_own").against(a, b)):      # (the second made with deck-own, 6.106: O0 and O3 last, which is the line the bench prints)
            print("  " + r[2])
        if (r := __import__("step_tilt").against(a, b)):      # (the same of a map made with step-tilt, 6.107)
            print("  " + r[2])
        if (r := __import__("own_heights").against(a, b)):      # (the same of a map made with own-heights, 6.109: B0 last)
            print("  " + r[2])
        if (r := __import__("own_ground_judge").against(a, b)):      # (made with ground-why or ground-under, 6.108: W1 or M0 last)
            print("  " + r[2])
        if (r := __import__("small_seen").against(a, b)):      # (made with a word of 6.110 or 6.111, beside a map on the same grid: S0 and D0 last)
            print("  " + r[1])
        if (r := __import__("ground_even").against(a, b)):      # (made with ground-even, 6.129, beside a map without: E0 over every file but the 3D view's, last)
            print("  " + r[1])
