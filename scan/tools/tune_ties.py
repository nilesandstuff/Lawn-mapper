"""
ARE THE WALKS' PHOTO TIES RIGHT? (core session, 2026-12-23; docs/TWIN-TUNING.md 6.19). photo_ties.py lays two walks on one another at
a place by two of their own photos, and nothing of the twin is in it. The twin's photo locator gave many photos a camera of their
own (tune_place.py, walk-<walk>-<run>.npz). Where both moments of a tie stand near such a photo, the twin says where each walk's
point truly is, and how far the two stand apart is the tie's error (and the two photos' own, about 2 in each). A JUDGE ONLY.

    python -I scan/tools/tune_ties.py <ties.npz> <walk-<walk>-<run>.npz> ... [--near 2.0]
Counts, inches and degrees only are printed.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import tune_place as TP  # noqa: E402
from photo_ties import cuts, IN  # noqa: E402


def in_twin(z, t, P, near_s):
    """Points P (n,3) (plan: x, -z, y of the walk's session) as the twin has them by the photos about the moments t. -> (n,3), ok, the walk's turn there"""
    C, R, cs, near, _, _ = TP.moment(z, t); size = float(z["size"]) if "size" in z else 1.; p = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
    k = np.clip(np.searchsorted(z["t"], t), 0, len(z["t"]) - 1); ok = (near <= near_s) & np.isfinite(C).all(1) & (~z["doubt"][k].astype(bool) if "doubt" in z else True)
    return C + size * np.einsum("nij,nj->ni", R, p - cs), ok, np.arctan2(R[:, 0, 2] - R[:, 2, 0], R[:, 0, 0] + R[:, 2, 2])


def main():
    a = sys.argv[1:]; near = 2.0
    if "--near" in a:
        i = a.index("--near"); near = float(a[i + 1]); del a[i:i + 2]
    T = dict(np.load(a[0], allow_pickle=False)); ids = [str(w) for w in T["walks"]]; Z = {re.search(r"walk-(\d+)-", os.path.basename(p)).group(1): TP.load(p) for p in a[1:]}
    n = len(T["wa"]); X, Y, ok = np.full((n, 3), np.nan), np.full((n, 3), np.nan), np.ones(n, bool); ha, hb = np.zeros(n), np.zeros(n)
    for i, w in enumerate(ids):
        for s, t, P, O, h in (("wa", "ta", "Pa", X, ha), ("wb", "tb", "Pb", Y, hb)):
            m = np.flatnonzero(T[s] == i)
            if w not in Z:
                ok[m] = False; continue
            if len(m):
                O[m], g, h[m] = in_twin(Z[w], T[t][m], T[P][m], near); ok[m] &= g
    D = X - Y; e, z = np.linalg.norm(D[:, [0, 2]], axis=1), D[:, 1]; dq = np.degrees((ha - hb + T["turn"] + np.pi) % (2 * np.pi) - np.pi); dq2 = np.degrees((ha - hb - T["turn"] + np.pi) % (2 * np.pi) - np.pi)
    dq = dq if np.nanmedian(np.abs(dq[ok])) < np.nanmedian(np.abs(dq2[ok])) else dq2; two = T["wa"] != T["wb"]
    print(f"THE TIES AGAINST THE TWIN: {ok.sum():,} of {n:,} have both moments within {near:g} s of a photo it placed.")
    for m, s in ((ok & two, "between two walks"), (ok & ~two, "a walk to itself")):
        if m.sum() >= 5:
            print(f"  {s}, {m.sum():,}: the two sights of one point stand {cuts(e[m], k=IN)} in apart across the ground (50 / 80 / 95%), {cuts(z[m], k=IN)} in height, {cuts(dq[m])} deg; over a foot {100 * np.mean(e[m] > .3048):.0f}%, over 2 ft {100 * np.mean(e[m] > .61):.0f}%; as the map has them today {cuts(T['today'][m], k=IN)}.")
    if (ok & two).sum() >= 40:
        m = ok & two
        for nm, v in (("marks that agree", T["marks"]), ("in it says of itself", T["sd"][:, 0] * IN), ("ft between the cameras", T["apart"] * 3.28084), ("px off", T["miss"])):
            q = np.quantile(v[m], [0, .25, .5, .75, 1]); print(f"  by {nm}: " + "; ".join(f"{q[i]:.1f} to {q[i + 1]:.1f}: {cuts(e[m & (v >= q[i]) & (v <= q[i + 1])], (50, 90), IN)}" for i in range(4)) + " in (50 / 90%).")


if __name__ == "__main__":
    main()
