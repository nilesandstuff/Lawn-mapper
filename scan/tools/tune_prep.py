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


def on_map(d, placing=None):
    """Where the map's update put each moment of a walk (onref.json: a turn, a shift and a size for each stretch), or, for a
    walk it did not place, one fit of its own corner marks. placing: another file of the same shape to read instead. -> odo -> 4x4 session to map axes (x east, y up, z south), or None."""
    def m4(M):
        c, s = np.cos(M["theta"]) * M.get("s", 1.0), np.sin(M["theta"]) * M.get("s", 1.0)
        # e = c x + s z + tx ; n = s x - c z + ty ; z' = -n (scan/tools/twin-onref.mjs m4Of)
        return np.array([[c, 0, s, M["tx"]], [0, M.get("s", 1.0), 0, M.get("up", 0.0)], [-s, 0, c, -M["ty"]], [0, 0, 0, 1.0]])
    try:
        o = json.load(open(placing or os.path.join(d, "onref.json")))
        W = o.get("windows") or []
        if W:
            cs = np.array([w["c"] for w in W]); Ms = [m4(dict(w["M"], up=w.get("up") or 0.0)) for w in W]
            none = [bool(w.get("none")) for w in W]          # (a part of the walk past a jump that nothing placed: twin-onref.mjs carried)
            return lambda odo: Ms[int(np.argmin(np.abs(cs - odo)))] if np.abs(cs - odo).min() <= 30 and not none[int(np.argmin(np.abs(cs - odo)))] else None
    except Exception:
        pass
    try:
        mk = [m for m in (json.load(open(os.path.join(d, "live.json"))).get("marks") or []) if m.get("kind") == "ref" and m.get("ar") and m.get("map")]
        A = np.array([m["ar"][:2] for m in mk], float); B = np.array([m["map"][:2] for m in mk], float)
        if len({m["id"] for m in mk}) < 2:
            return None
        a, b = A - A.mean(0), B - B.mean(0)
        th = np.arctan2((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(), (a * b).sum())
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        if np.linalg.norm(a @ R.T - b, axis=1).max() > 3:
            return None
        t = B.mean(0) - R @ A.mean(0)
        M = m4(dict(theta=th, tx=t[0], ty=t[1]))
        return lambda odo: M
    except Exception:
        return None


def main():
    raw, pics, out = sys.argv[1:4]
    place = on_map(raw)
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
        M = place(k["odo"]) if place else None
        if M is not None:
            C = M @ k["cv"]
            C[:3, :3] /= np.cbrt(np.linalg.det(C[:3, :3]))
            S[-1]["map"] = [round(float(v), 6) for v in C.ravel()]          # private, with the photos: used to choose frames only
    json.dump(S, open(os.path.join(out, "stills.json"), "w"))
    f = np.array([[s["fx"], s["fy"], s["cx"] / s["w"], s["cy"] / s["h"]] for s in S]) if S else np.zeros((0, 4))
    m = np.median(f, 0) if len(f) else np.zeros(4)
    placed = sum("map" in s for s in S)
    print(f"  photos ready: {len(S):,} of {len(ks):,} ({S[0]['w'] if S else 0} x {S[0]['h'] if S else 0}); lens {m[0]:.1f} x {m[1]:.1f} px, middle at {m[2]:.3f}, {m[3]:.3f} of the picture; on the map {placed:,}; views kept {said}")


if __name__ == "__main__":
    main()
