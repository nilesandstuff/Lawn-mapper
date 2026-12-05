"""
ONE WALK'S GROUND NEAR THE FEET, STUDIED BY ITSELF (core session, 2026-12-04; docs/SCAN-PLAN.md 173). The near looks
(bridge 13, near-NNNN.json) are in the walk's own frame, so what they say of themselves needs no map: a walk the map
could not place (its fix lost in the dusk, 2026-12-04) can still be asked. Prints counts and inches only.

    python scan/tools/near_study.py <a walk's folder holding near-*.json>
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloud_study as CS  # noqa: E402

d = sys.argv[1]
looks = []
files = sorted(x for x in os.listdir(d) if re.fullmatch(r"near-\d{4}\.json", x))
for f in files:
    looks += (json.load(open(os.path.join(d, f))).get("looks") or [])
print(f"near-study: {len(files)} files, {len(looks):,} looks", flush=True)
# when the looks came and how much each held (seconds from the first; squares; depth pixels), and the feet records beside them
if looks:
    t0 = min(float(r[0]) for r in looks)
    print("near-study: looks at s " + ", ".join(f"{(float(r[0]) - t0) / 1000:.0f} ({len(r[4]) // 4} sq, {sum(r[4][3::4])} px)" for r in looks[:60]))
ft = []
for f in sorted(x for x in os.listdir(d) if re.fullmatch(r"feet-\d{4}\.json", x)):
    ft += (json.load(open(os.path.join(d, f))).get("feet") or [])
if ft:
    tf = sorted(float(r[0]) for r in ft)
    print(f"near-study: the feet records beside them (bridge 11, asked every second): {len(ft):,} over {(tf[-1] - tf[0]) / 60000:.1f} minutes" + (f"; the first near look came {(min(float(r[0]) for r in looks) - tf[0]) / 1000:.0f} s after the first feet record" if looks else ""))
if looks:
    ts = sorted(float(r[0]) for r in looks)
    span = (ts[-1] - ts[0]) / 60000.0
    print("STUDY " + (CS.near_said(looks) or "too few looks with a fitted ground to say anything."))
    # the walk in thirds by time: a walk that wanders (its fix lost late) shows it in the last third
    for k in range(3):
        lo, hi = ts[0] + k * (ts[-1] - ts[0]) / 3, ts[0] + (k + 1) * (ts[-1] - ts[0]) / 3
        part = [r for r in looks if lo <= float(r[0]) <= hi]
        s = CS.near_said(part)
        print(f"STUDY THE SAME, minutes {k * span / 3:.0f} to {(k + 1) * span / 3:.0f} of the walk only: " + (s.split("ONE WALK'S LOOKS IN TWO HALVES", 1)[-1] if s else "too few."))
else:
    print("near-study: this walk has no near looks (an app before 1.31, or none were sent)")

# WHAT THE WALK'S OWN PICTURES SAY THE APP SHOULD HAVE FOUND (2026-12-04): the app sent 13 looks in the first 6 s of a
# 24 minute walk and then none. Each kept picture has its raw depth on a grid; the app's own rule (sure a half or more,
# 0.4-2.6 m under the camera, within `reach` of its foot) is put to those grids here. Many pictures with plenty of
# such cells: the app stopped looking. Next to none: the rule's reach is short of where this phone sees ground.
try:
    import numpy as np
    import segment_study as SS
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    if keys:
        SS.pose_keys(keys, SS.read_track(d))
        rows = []
        DEPTHS = []
        for k in keys:
            fr = os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
            if not os.path.exists(fr) or k.get("c2w") is None:
                continue
            r = np.fromfile(fr, dtype="<u2")
            nx, ny = int(r[0]), int(r[1])
            if len(r) < 2 + 2 * nx * ny:
                continue
            dist = r[2:2 + nx * ny] / 1000.0
            conf = r[2 + nx * ny:2 + 2 * nx * ny] / 255.0
            V = np.asarray(k["c2w"], np.float64)
            Pi = np.linalg.inv(np.asarray(k["proj"], np.float64).reshape(4, 4).T)
            m = dist > 0.4
            jj, ii = np.divmod(np.flatnonzero(m), nx)
            u, v = 2 * (ii + 0.5) / nx - 1, 1 - 2 * (jj + 0.5) / ny
            a4 = np.stack([u, v, -np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
            b4 = np.stack([u, v, np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
            dw = (b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]) @ V[:3, :3].T
            dw /= np.linalg.norm(dw, axis=1, keepdims=True)
            P = V[:3, 3][None, :] + dw * dist[m][:, None]
            hd = np.hypot(P[:, 0] - V[0, 3], P[:, 2] - V[2, 3]); dr = V[1, 3] - P[:, 1]
            band = (dr > 0.4) & (dr < 2.6)
            c = conf[m]
            fwd = -V[:3, 2]   # the camera looks down its own -Z
            DEPTHS.append((float(k.get('t', 0)), float((dist > 0.4).mean()), float(np.median(dist[dist > 0.4])) if (dist > 0.4).any() else float('nan'), float((conf[dist > 0.4] >= 0.5).mean()) if (dist > 0.4).any() else 0.0,
                           float(band.sum()) / max(1, int(m.sum())), float(np.median(dr[hd <= 2.5])) if (hd <= 2.5).any() else float('nan')))
            rows.append((float(k.get("t", 0)), int((band & (hd <= 2.5) & (c >= 0.5)).sum()), int((band & (hd <= 2.5)).sum()), int((band & (hd <= 3.5) & (c >= 0.5)).sum()),
                         int((band & (hd <= 4.5) & (c >= 0.5)).sum()), float(hd[band & (c >= 0.5)].min()) if (band & (c >= 0.5)).any() else float("nan"),
                         float(np.degrees(np.arcsin(np.clip(fwd[1], -1, 1)))), nx * ny))
        if rows:
            a = np.array(rows)
            n = len(a)
            print(f"STUDY THE APP'S RULE PUT TO THE WALK'S OWN {n:,} PICTURES (their raw depth, a grid of {int(a[0, 7]):,} cells; the app reads every other pixel of the whole depth picture, far more): "
                  f"pictures with 10 or more cells sure a half or more, 0.4-2.6 m under the camera, within 2.5 m of its foot: {int((a[:, 1] >= 10).sum()):,} ({100 * (a[:, 1] >= 10).mean():.0f}%); "
                  f"the same at any sureness: {int((a[:, 2] >= 10).sum()):,}; sure, within 3.5 m: {int((a[:, 3] >= 10).sum()):,}; within 4.5 m: {int((a[:, 4] >= 10).sum()):,}. "
                  f"The nearest such sure cell, from the foot: {np.nanmedian(a[:, 5]) * 3.281:.1f} ft in the middle picture, 10th-90th {np.nanpercentile(a[:, 5], 10) * 3.281:.1f} to {np.nanpercentile(a[:, 5], 90) * 3.281:.1f}. "
                  f"The camera looks {np.median(a[:, 6]):+.0f} degrees from level in the middle picture (down is minus), 10th-90th {np.percentile(a[:, 6], 10):+.0f} to {np.percentile(a[:, 6], 90):+.0f}.")
            t0 = a[:, 0].min(); un = 1000.0 if np.median(np.diff(np.sort(a[:, 0]))) > 50 else 1.0
            mn = np.floor((a[:, 0] - t0) / un / 60.0).astype(int)
            print("STUDY THE SAME, minute by minute (pictures; of them with 10 such cells within 2.5 m): " + ", ".join(f"{int((mn == q).sum())}/{int(((mn == q) & (a[:, 1] >= 10)).sum())}" for q in range(int(mn.max()) + 1)))
        if DEPTHS:
            D = np.array(DEPTHS); t0 = D[:, 0].min(); un = 1000.0 if np.median(np.diff(np.sort(D[:, 0]))) > 50 else 1.0
            mn = np.floor((D[:, 0] - t0) / un / 60.0).astype(int)
            print("STUDY THE PICTURES' RAW DEPTH ITSELF, minute by minute (the share of the grid with any depth %; the middle distance ft; of the cells with depth, sure a half or more %; of them, 0.4-2.6 m under the camera %; the cells within 2.5 m of the foot lie this far under the camera, ft): "
                  + "; ".join(f"{100 * np.median(D[mn == q, 1]):.0f}, {np.nanmedian(D[mn == q, 2]) * 3.281:.0f}, {100 * np.median(D[mn == q, 3]):.0f}, {100 * np.median(D[mn == q, 4]):.0f}, {np.nanmedian(D[mn == q, 5]) * 3.281:.1f}" for q in range(int(mn.max()) + 1) if (mn == q).any()))
except Exception as e:  # noqa: BLE001
    print(f"near-study: the pictures could not be put to the rule ({type(e).__name__}: {str(e)[:120]})")

# DID ARCORE ITSELF HAVE DEPTH? The feet records (bridge 11) carry, beside each plane hit, the depth ARCore's own hit
# test found on the same line (its smoothed depth, not read through this app's grid): none there too means ARCore had
# no depth, not that the app stopped reading it.
try:
    if ft:
        tf0 = min(float(r[0]) for r in ft)
        per = {}
        for r in ft:
            q = int((float(r[0]) - tf0) / 60000.0)
            a = per.setdefault(q, [0, 0])
            for h in r[4]:
                a[0] += 1; a[1] += 1 if (len(h) > 7 and h[7] is not None) else 0
        print("STUDY ARCORE'S OWN DEPTH ON THE FEET'S LINES, minute by minute (plane hits / of them with a depth on the same line): " + ", ".join(f"{v[0]}/{v[1]}" for _, v in sorted(per.items())))
    lv = os.path.join(d, "live.json")
    if os.path.exists(lv):
        j = json.load(open(lv))
        keep = {k: j[k] for k in ("depthType", "depthFill", "app", "bridge", "engine", "spikes", "counts") if k in j}
        print("near-study: the walk's own record says " + json.dumps(keep)[:900] + "; its fields: " + ", ".join(sorted(j.keys()))[:500])
except Exception as e:  # noqa: BLE001
    print(f"near-study: the feet's depth could not be read ({type(e).__name__})")

# THE SMOOTHED DEPTH BESIDE THE RAW (2026-12-05; the owner, of the dusk walk: "it had just no good depth at all? That's...
# Weird. To me that seems like a separate issue rather than lighting. Because the hit test cursor being displayed was
# working"). Each kept picture also has ARCore's SMOOTHED depth (key-NNNN.sdepth, the one its hit test reads): is that
# empty too, or only the raw one?
try:
    import numpy as np
    S_ = []
    for k in (keys if "keys" in dir() else []):
        fsd, fr = os.path.join(d, k["name"].replace(".jpg", ".sdepth")), os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
        if not (os.path.exists(fsd) and os.path.exists(fr)):
            continue
        sd, r = np.fromfile(fsd, dtype="<u2"), np.fromfile(fr, dtype="<u2")
        nx, ny = int(sd[0]), int(sd[1])
        if len(sd) < 2 + nx * ny or len(r) < 2 + nx * ny:
            continue
        a, b = sd[2:2 + nx * ny] / 1000.0, r[2:2 + nx * ny] / 1000.0
        both = (a > 0.4) & (b > 0.4)
        S_.append((float(k.get("t", 0)), float((a > 0.4).mean()), float((b > 0.4).mean()), float(np.median(a[a > 0.4])) if (a > 0.4).any() else float("nan"),
                   float(np.median(np.abs(a[both] - b[both]))) if both.sum() > 50 else float("nan"), float(np.std(a[a > 0.4])) if (a > 0.4).any() else float("nan")))
    if S_:
        A = np.array(S_); t0 = A[:, 0].min(); un = 1000.0 if np.median(np.diff(np.sort(A[:, 0]))) > 50 else 1.0
        mn = np.floor((A[:, 0] - t0) / un / 60.0).astype(int)
        print(f"STUDY THE SMOOTHED DEPTH BESIDE THE RAW, {len(A):,} pictures, minute by minute (the smoothed grid filled %; the raw grid filled %; the smoothed's middle distance ft; how far its distances spread within a picture, ft): "
              + "; ".join(f"{100 * np.median(A[mn == q, 1]):.0f}, {100 * np.median(A[mn == q, 2]):.0f}, {np.nanmedian(A[mn == q, 3]) * 3.281:.0f}, {np.nanmedian(A[mn == q, 5]) * 3.281:.0f}" for q in range(int(mn.max()) + 1) if (mn == q).any()))
        # does the smoothed depth CHANGE from picture to picture (alive), or is it one picture held (dead)?
        ch = [float(np.mean(np.abs(np.fromfile(os.path.join(d, x1["name"].replace(".jpg", ".sdepth")), dtype="<u2")[2:].astype(np.float64) - np.fromfile(os.path.join(d, x0["name"].replace(".jpg", ".sdepth")), dtype="<u2")[2:].astype(np.float64))) / 1000.0)
              for x0, x1 in zip(keys[100:400:10], keys[101:401:10]) if os.path.exists(os.path.join(d, x0["name"].replace(".jpg", ".sdepth"))) and os.path.exists(os.path.join(d, x1["name"].replace(".jpg", ".sdepth")))
              and os.path.getsize(os.path.join(d, x0["name"].replace(".jpg", ".sdepth"))) == os.path.getsize(os.path.join(d, x1["name"].replace(".jpg", ".sdepth")))]
        if ch:
            print(f"STUDY THE SMOOTHED DEPTH FROM ONE PICTURE TO THE NEXT ({len(ch)} pairs through the walk): its cells change by {np.median(ch) * 3.281:.2f} ft in the middle pair, {np.percentile(ch, 10) * 3.281:.2f} at the stillest tenth (0.00 would be one picture held)")
except Exception as e:  # noqa: BLE001
    print(f"near-study: the smoothed depth could not be read ({type(e).__name__}: {str(e)[:100]})")
