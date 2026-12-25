#!/usr/bin/env python3
"""PHOTO TIES KEPT BACK FROM THE LAYING, TO JUDGE IT BY (core session, 2026-12-25; docs/TWIN-TUNING.md 6.70; the bench alone).

  python -I scan/tools/ties_back.py <ties.npz> <back.npz> <share, 0 to 3> <raw-walk folder>...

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

TILE_M, FOLDS = 5.5, 4


def tiles(xy, tile=TILE_M):
    """places (n,2), nan where nothing places it -> a number for each one's tile, -1 for none"""
    ok = np.isfinite(xy).all(1); k = np.floor(np.where(ok[:, None], xy, 0) / tile).astype(np.int64); return np.where(ok, (k[:, 0] + 50000) * 100003 + k[:, 1] + 50000, -1)      # (west and south of the middle too: a number under 0 is none)


def shares(tile, folds=FOLDS):
    """a tile's share of the lot: the fullest tiles dealt first, each to the share with the least in it. (By a hash of the tile, 2026-12-25, one share had 778 of the first
    lot's 897 ties: they lie in a few tiles.) -> {tile: share}"""
    u, n = np.unique(tile[tile >= 0], return_counts=True); got, out = np.zeros(folds), {}
    for i in sorted(range(len(u)), key=lambda i: (-n[i], u[i])):
        f = int(got.argmin()); got[f] += n[i]; out[int(u[i])] = f
    return out


def main(ties, back, fold, dirs):
    Z = dict(np.load(ties)); names = [str(x) for x in Z["walks"]]; by = {os.path.basename(d.rstrip("/")).split("-")[-1]: d for d in dirs}; X = {}
    for e in "ab":
        X[e] = np.full((len(Z["wa"]), 2), np.nan)
        for i, w in enumerate(names):
            m = Z["w" + e] == i
            if m.any() and w in by:
                X[e][m] = TP.put(by[w], TP.odo_at(by[w], Z["t" + e][m]), Z["P" + e][m])
    two = Z["wa"] != Z["wb"]; n = len(two); at = tiles(np.where(np.isfinite(X["a"]), X["a"], X["b"])); of = shares(np.where(two, at, -1)); mine = np.array([of.get(int(k), -1) for k in at]); out = two & (mine == fold)
    for f, m in ((back, out), (ties, ~out)):
        np.savez_compressed(f, **{k: v[m] if getattr(v, "ndim", 0) and len(v) == n and k != "walks" else v for k, v in Z.items()})
    print(f"KEPT BACK TO JUDGE BY: {out.sum():,} of {two.sum():,} ties between walks, every one in {sum(f == fold for f in of.values())} of the {len(of)} tiles of 18 ft that hold any (share {fold}); the laying does not know of them.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:])
