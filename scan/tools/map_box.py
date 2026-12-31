#!/usr/bin/env python3
"""THE MAP'S EDGES HOLD THE LIDAR'S SHAPES THEY TOUCH (core session, 2026-12-31; docs/TWIN-TUNING.md 6.112; study word box-shapes, OFF).

THE FAULT: surfaces.py draws the map's edges round the farthest cells called ground, so a few far cells decide where the map ends, and a lidar building across that edge is
cut through or left out. With the walks' ground told better (ground-under=sheet) those few cells moved, the edges drew in, and 1,659 sq ft of the lidar's buildings that nobody
had looked at left the map (6.108 (14)): it read as lost walls.

grown(box, lidar) -> the edges grown until no lidar shape is cut by them, GROW ft at most on each side. Nothing is ever taken off a side: no square a walk saw can go.

  python -I scan/tools/map_box.py --selftest
"""
import sys

import numpy as np

GROW = 60       # map squares (feet) a side may move out at most: a row of joined houses is not followed down the street


def grown(i0, j0, w, h, li0, lj0, kinds, grow=GROW):
    """The map's first column and row, width and height; the lidar file's first column and row, and its kinds (0 none) -> the same four, grown, and how many shapes are now held whole that were not"""
    from scipy import ndimage
    if not np.asarray(kinds).any():
        return i0, j0, w, h, 0
    lab, n = ndimage.label(np.asarray(kinds) > 0, structure=np.ones((3, 3)))
    b = [i0, j0, i0 + w, j0 + h]; first = list(b); held = set()
    S = [(li0 + s[1].start, lj0 + s[0].start, li0 + s[1].stop, lj0 + s[0].stop, k + 1) for k, s in enumerate(ndimage.find_objects(lab)) if s]
    more = True
    while more:
        more = False
        for x0, y0, x1, y1, k in S:
            if x0 >= b[2] or x1 <= b[0] or y0 >= b[3] or y1 <= b[1] or (x0 >= b[0] and y0 >= b[1] and x1 <= b[2] and y1 <= b[3]):
                continue
            c = lab[max(0, b[1] - lj0):max(0, b[3] - lj0), max(0, b[0] - li0):max(0, b[2] - li0)]      # (its own squares, not only the rectangle round it)
            if k in held or not (c == k).any():
                continue
            held.add(k); more = True
            b = [max(min(b[0], x0), first[0] - grow), max(min(b[1], y0), first[1] - grow), min(max(b[2], x1), first[2] + grow), min(max(b[3], y1), first[3] + grow)]
    return b[0], b[1], b[2] - b[0], b[3] - b[1], len(held)


def selftest():
    k = np.zeros((200, 300), np.uint8); k[50:80, 90:130] = 1; k[90:100, 128:150] = 2; k[10:20, 200:280] = 1; k[150:160, 0:300] = 1
    # the lidar file starts at (-20, -30): the first house lies at columns 70 to 110, rows 20 to 50
    assert grown(0, 0, 60, 60, -20, -30, k) == (0, 0, 60, 60, 0), "nothing touched, nothing moved"
    assert grown(0, 0, 75, 60, -20, -30, k)[:4] == (0, 0, 110, 60), "a house across the edge is held whole"
    assert grown(0, 0, 200, 65, -20, -30, k)[:4] == (0, 0, 200, 70), "one across the bottom edge moves that edge and no other"
    a = grown(0, 0, 75, 65, -20, -30, k); assert a[:4] == (0, 0, 130, 70) and a[4] == 2, ("what the grown map then cuts is held too", a)
    a = grown(0, 0, 60, 125, -20, -30, k); assert a[:4] == (-20, 0, 140, 130), ("a long row is followed 60 ft a side and no farther", a)
    g = np.random.default_rng(3)
    for _ in range(300):
        q = (int(g.integers(-40, 200)), int(g.integers(-40, 120)), int(g.integers(1, 150)), int(g.integers(1, 120))); r = grown(*q, -20, -30, k); assert r[0] <= q[0] and r[1] <= q[1] and r[0] + r[2] >= q[0] + q[2] and r[1] + r[3] >= q[1] + q[3], "never smaller"
    assert grown(0, 0, 9, 9, 0, 0, np.zeros((0, 0), np.uint8)) == (0, 0, 9, 9, 0)
    print("map_box: ok")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else sys.exit("map_box.py --selftest")
