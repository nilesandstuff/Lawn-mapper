"""
IS A PICTURE'S DEPTH FROM ANOTHER MOMENT THAN THE PICTURE? (core session, 2026-12-13)

The owner, 2026-12-13, of the "about a degree" between a picture and the points put into it (docs/SCAN-PLAN.md 188):
"How could that be possible? Are you sure it's not that the photos and the AR at the same moment are suffering some
sort of lag?"

Read from the code: a kept picture carries the pose of ITS OWN camera frame (ArEngine.snapPicture: one frame gives the
picture and its view). Its depth grid does not: the page asks for a picture "now", is handed the latest one the app
made (one is made every 0.7 s), and fills key-NNNN.rdepth and .sem from the latest DEPTH snapshot (one every 0.2 s),
measured from where the phone is NOW. So three moments are put together as one.

Measured here on a walk already made: the turn and the step between a picture's own pose and the phone's pose at the
moment the page kept it (the track's nearest pose, five a second), and how fast the phone turns as it is carried.

    python scan/tools/lag_study.py <twin dir>        reads keys-*.json and track-*.bin; prints counts and angles only
"""
import json
import os
import re
import sys

import numpy as np


def rot(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def ang(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def main():
    d = sys.argv[1]
    tr = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"track-\d+\.bin", x)):
        a = np.fromfile(os.path.join(d, n), dtype="<f4")
        tr.append(a[: len(a) // 10 * 10].reshape(-1, 10))
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    if not tr or not keys:
        print("  No track or no pictures.")
        return 0
    tr = np.concatenate(tr).astype(np.float64)
    tr = tr[np.argsort(tr[:, 0])]
    tr = tr[tr[:, 9] == 0] if (tr[:, 9] == 0).sum() > 10 else tr
    Rt = [rot(q) for q in tr[:, 5:9]]
    # how fast the phone turns: between poses 0.15 to 0.5 s apart
    rate = []
    for i in range(1, len(tr)):
        dt = tr[i, 0] - tr[i - 1, 0]
        if 0.15 <= dt <= 0.5:
            rate.append(ang(Rt[i - 1].T @ Rt[i]) / dt)
    rate = np.array(rate)
    rel, gap, step = [], [], []
    for k in keys:
        try:
            V = np.asarray(k["view"], np.float64).reshape(4, 4).T
        except Exception:
            continue
        if V.shape != (4, 4) or not np.isfinite(V).all():
            continue
        C = np.linalg.inv(V)                      # the app keeps session-to-camera
        i = int(np.clip(np.searchsorted(tr[:, 0], k["t"]), 1, len(tr) - 1))
        i = i - 1 if abs(tr[i - 1, 0] - k["t"]) < abs(tr[i, 0] - k["t"]) else i
        if abs(tr[i, 0] - k["t"]) > 0.25:
            continue
        rel.append(C[:3, :3].T @ Rt[i]); gap.append(abs(tr[i, 0] - k["t"])); step.append(np.linalg.norm(C[:3, 3] - tr[i, 2:5]))
    # SINCE 2026-12-13 the page puts a picture's grids into the picture's own frame and says so on its key
    re_ = [k for k in keys if k.get("re") is not None]
    if re_:
        done = [k for k in re_ if k.get("re") == 1]
        line = f"  THE GRIDS PUT INTO THE PICTURE'S FRAME (keys that say): {len(done):,} of {len(re_):,} pictures (of {len(keys):,}); not done (the depth's frame not found): {len(re_) - len(done):,}."
        if done:
            dm = np.array([k.get("dms", np.nan) for k in done], np.float64); dt_ = np.array([k.get("dturn", np.nan) for k in done], np.float64)
            dm, dt_ = dm[np.isfinite(dm)], dt_[np.isfinite(dt_)]
            if len(dm) and len(dt_):
                line += (f" The depth's frame after the picture's: {np.percentile(dm, 50):.0f} ms in the middle ({np.percentile(dm, 5):.0f} to {np.percentile(dm, 95):.0f}); "
                         f"the turn between them, now taken out: {np.percentile(dt_, 50):.1f} degrees in the middle, {np.percentile(dt_, 80):.1f} on 80%, {np.percentile(dt_, 95):.1f} on 95%.")
        print(line)
    else:
        print("  No key says whether its grids were put into the picture's frame: a walk from before 2026-12-13.")
    if len(rel) < 20:
        print("  Too few pictures with a pose in the track beside them.")
        return 0
    # the picture's camera and the screen's pose differ by one fixed turn (the screen's rotation): the commonest one
    M = np.mean(rel, 0); U, _, Vt = np.linalg.svd(M); R0 = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt
    turn = np.array([ang(R0.T @ R) for R in rel]); step = np.array(step) * 39.37
    p = lambda a, q: float(np.percentile(a, q))
    print(f"  The pictures: {len(turn):,} with a pose in the track within a quarter second ({np.median(gap) * 1000:.0f} ms in the middle).")
    print(f"  HOW FAR THE PHONE HAD TURNED between the camera frame a picture came from and the moment the page kept it (and measured its depth from): "
          f"{p(turn, 50):.1f} degrees in the middle, {p(turn, 80):.1f} on 80%, {p(turn, 95):.1f} on 95%; over 1 degree in {100 * (turn > 1).mean():.0f}% of pictures, over 3 in {100 * (turn > 3).mean():.0f}%.")
    print(f"  HOW FAR IT HAD MOVED: {p(step, 50):.1f} in in the middle, {p(step, 80):.1f} on 80%, {p(step, 95):.1f} on 95%.")
    print(f"  HOW FAST THE PHONE TURNS AS IT IS CARRIED: {p(rate, 50):.0f} degrees a second in the middle, {p(rate, 80):.0f} on 80%, {p(rate, 95):.0f} on 95%. So a tenth of a second is {p(rate, 50) / 10:.1f} degrees in the middle and {p(rate, 80) / 10:.1f} on 80%; a degree is about 8 of a picture's 480 pixels across and 1.2 of the depth grid's 72 cells.")
    if p(rate, 50) > 0:
        print(f"  THE TURN SEEN, AS TIME AT THE MIDDLE TURNING SPEED: {1000 * p(turn, 50) / p(rate, 50):.0f} ms.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
