"""
NEVER CLEAR FROM ANYWHERE: IS SOMETHING THERE? (core session, 2026-12-23; docs/TWIN-TUNING.md 6.32.) sky_open.py finds the air nothing stands in: one clean look at the sky
through it is enough. This asks the other way about: a spot that many photos look at against the sky, and that none sees a clean hole at, does something stand in it? If so
the photos alone would say where crowns stand, far past the reach of the phone's depth. Judged by the twin (tune_evidence.py's verdicts).

    python -I scan/tools/tune_hull.py <sky-run.npz> <evidence dir> <grid dir>

HOW IT IS READ: of the cells the twin is sure something stands in, the share that is never clear, beside the same share of the cells it is sure are empty. Their ratio is what
a cell's being never clear is worth: 1 nothing, 10 that it is ten times likelier than before to hold something. The twin tells the two kinds unequally often, so a plain "share of
the never-clear that is plant" would say nothing and is not given. The lock box (fold 3) is left out. Counts and shares only.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FT = 3.28084
BANDS, SEEN, HOLES = (0, 8, 15, 30, 60, 1e9), (1, 3, 6, 12, 24, 1e9), (.05, .10, .15, .30)


def table(k, best, seen, V, sure, fold, hgt, say=print):
    """best (cells, pieces): the widest clean hole from any place; seen: how many places had the cell in a picture."""
    use = fold != 3; wide = best.max(1); mid = np.median(best, 1); S, E = use & sure & ((V == 1) | (V == 2)), use & sure & (V == 3); b, n = np.digitize(hgt, BANDS) - 1, np.digitize(seen, SEEN) - 1; got = {}
    name = lambda L, i, u: f"{L[i]:.0f}-{L[i + 1] - (u == ''):.0f}{u}" if L[i + 1] < 1e8 else f"{L[i]:.0f}{u} or more"  # noqa: E731
    for what, x in (("EVERY piece of the cell never clear", wide), ("HALF its pieces never clear", mid)):
        say(f" {what} (no clean hole so wide from any place): of the cells something stands in / of the empty ones, and how many times likelier:")
        for bi in range(1, len(BANDS) - 1):
            for ni in range(len(SEEN) - 1):
                m = (b == bi) & (n == ni); s, e = m & S, m & E; row = []
                for r in HOLES:
                    if s.sum() >= 30 and e.sum() >= 30:
                        p, q = float((x[s] < r).mean()), float((x[e] < r).mean()); got[what[:4], bi, ni, r] = p, q, int(s.sum()), int(e.sum()); row.append(f"{100 * r / 2.54:.0f} in {100 * p:.0f} / {100 * q:.0f}% ({p / max(q, 1e-3):.1f})")
                if row:
                    say(f"   {name(BANDS, bi, ' ft')} up, in pictures from {name(SEEN, ni, '')} places ({int(s.sum()):,} / {int(e.sum()):,} cells): " + "; ".join(row))
    return got


def main():
    import tune_evidence as TE
    f, ev, grid = sys.argv[1:4]; G = TE.read_grid(grid); z = np.load(f); k, best, seen = z["cells"], z["best"][:, :, 0].astype(np.float32), z["seen"]; rd = lambda a: np.fromfile(os.path.join(ev, a), np.uint8)  # noqa: E731
    V, flip, fold = rd("ev-verdict.u8"), rd("ev-flip.u8"), rd("ev-fold.u8"); col = k // G["nz"]; hgt = (G["z0"] + (k % G["nz"] + .5) * G["dz"] - G["ground"].ravel()[col]) * FT
    print(f"NEVER CLEAR FROM ANYWHERE: {len(k):,} cells, {int((seen > 0).sum()):,} in some photo with a sky; by the middle one of them, {np.median(seen[seen > 0]):.0f} places."); table(k, best, seen, V[k], flip[k] == 0, fold[col], hgt)


if __name__ == "__main__":
    main()
