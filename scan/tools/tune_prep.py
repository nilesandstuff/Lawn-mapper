"""
A WALK'S PHOTOS MADE READY TO BE PLACED IN THE TWIN (core session, 2026-12-23; docs/TWIN-TUNING.md A1).

    python -I scan/tools/tune_prep.py <raw walk dir (its parts as the phone sent them)> <dir with its photos> <out dir>

Writes <out>/stills.json and links the photos beside it. Each: name, w, h, the lens (px of the photo as kept) from the
projection ARCore gave with it, and "app": the app's own camera for it, camera to session, OpenCV axes (x right, y down,
z forward), which the locator uses only to choose frames to compare with. Counts only are printed.
"""
import glob
import json
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import segment_study as SG  # noqa: E402

GL_TO_CV = np.diag([1.0, -1.0, -1.0, 1.0])


def keys_of(d):
    """Every picture's key of a walk, by its number, with "c2w" (camera to session, OpenGL axes) and its lens."""
    ks = []
    for p in sorted(glob.glob(os.path.join(d, "keys-*.json"))):
        ks += json.load(open(p))
    ks.sort(key=lambda k: k["name"])
    track = SG.read_track(d)
    said = SG.pose_keys(ks, track)
    for k in ks:
        P = np.array(k["proj"], np.float64).reshape(4, 4).T
        w, h = k["w"], k["h"]
        k["lens"] = (P[0, 0] * w / 2, P[1, 1] * h / 2, (1 - P[0, 2]) * w / 2, (1 + P[1, 2]) * h / 2)
        k["cv"] = k["c2w"] @ GL_TO_CV
    return ks, said


def main():
    raw, pics, out = sys.argv[1:4]
    ks, said = keys_of(raw)
    os.makedirs(out, exist_ok=True)
    S = []
    for k in ks:
        p = os.path.join(pics, k["name"])
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            continue
        q = os.path.join(out, k["name"])
        if not os.path.exists(q):
            shutil.copyfile(p, q)
        fx, fy, cx, cy = k["lens"]
        S.append(dict(name=k["name"], w=k["w"], h=k["h"], fx=round(fx, 3), fy=round(fy, 3), cx=round(cx, 3), cy=round(cy, 3), t=k["t"], app=[round(float(v), 6) for v in k["cv"].ravel()]))
    json.dump(S, open(os.path.join(out, "stills.json"), "w"))
    f = np.array([[s["fx"], s["fy"], s["cx"] / s["w"], s["cy"] / s["h"]] for s in S]) if S else np.zeros((0, 4))
    m = np.median(f, 0) if len(f) else np.zeros(4)
    print(f"  photos ready: {len(S):,} of {len(ks):,} ({S[0]['w'] if S else 0} x {S[0]['h'] if S else 0}); lens {m[0]:.1f} x {m[1]:.1f} px, middle at {m[2]:.3f}, {m[3]:.3f} of the picture; views kept {said}")


if __name__ == "__main__":
    main()
