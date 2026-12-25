#!/usr/bin/env python3
"""PHOTO TIES KEPT BACK FROM THE LAYING, TO JUDGE IT BY (core session, 2026-12-25; docs/TWIN-TUNING.md 6.70; the bench alone).

  python -I scan/tools/ties_back.py <ties.npz> <back.npz> <raw-walk folder>...

walk_graph.py asks ties its solves never saw, but then DECIDES by them which parts to move, and the last solve sees them all: so nothing is left to say how
good the map it makes is. Here a quarter of the lot, in 18 ft tiles, gives up every tie BETWEEN walks before the laying starts: they are written to <back.npz>
and are gone from <ties.npz>, which is written over. A tie lies where the map has its first end today, so all the pairs of walks that saw one spot go together.
Counts alone are printed.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tie_plans as TP  # noqa: E402

TILE_M, EVERY = 5.5, 4


def kept_back(xy, tile=TILE_M, every=EVERY):
    """places (n,2), nan where nothing places it -> which are kept back: by tile, one in `every`, always the same ones"""
    ok = np.isfinite(xy).all(1); k = np.floor(np.where(ok[:, None], xy, 0) / tile).astype(np.int64); h = (k[:, 0] * 73856093) ^ (k[:, 1] * 19349663)
    return ok & (((h >> 3) ^ h) % every == 0)


def main(ties, back, dirs):
    Z = dict(np.load(ties)); names = [str(x) for x in Z["walks"]]; by = {os.path.basename(d.rstrip("/")).split("-")[-1]: d for d in dirs}; X = {}
    for e in "ab":
        X[e] = np.full((len(Z["wa"]), 2), np.nan)
        for i, w in enumerate(names):
            m = Z["w" + e] == i
            if m.any() and w in by:
                X[e][m] = TP.put(by[w], TP.odo_at(by[w], Z["t" + e][m]), Z["P" + e][m])
    two = Z["wa"] != Z["wb"]; out = two & (kept_back(X["a"]) | kept_back(X["b"])); n = len(out)
    for f, m in ((back, out), (ties, ~out)):
        np.savez_compressed(f, **{k: v[m] if getattr(v, "ndim", 0) and len(v) == n and k != "walks" else v for k, v in Z.items()})
    print(f"KEPT BACK TO JUDGE BY: {out.sum():,} of {two.sum():,} ties between walks, every one in a quarter of the lot's 18 ft tiles; the laying does not know of them.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
