"""
A WALK'S VIDEO SOLVED TOGETHER, AS A REFERENCE TO HOLD THE APP'S POINTS AGAINST (core session, 2026-12-16;
docs/SCAN-PLAN.md 194, 195). The owner, 2026-12-16: "some model or program... that we could feed in the collective
accumulation of walk videos for a property... Then it kicks out a steady 3D environment with better depth (since it
will have the context of viewing every single image and camera position all in one go)... it could give us some
ground truth to compare against", and: "put careful consideration into how the videos are stitched or whatever, and
how we're comparing the AR points with the output from these models... the most important thing is global
consistency/accuracy of shapes... Not necessarily in a geolocation sense."

HOW THE TWO ARE PUT SIDE BY SIDE (and why this way):

  1. THE VIDEO GIVES A SHAPE WITH NO SIZE AND NO PLACE. Photogrammetry (COLMAP) finds the same points in many frames
     and solves every camera of the video together; passing a place again ties the two passes to each other (loop
     closure), which is what makes the shape hold over the whole walk. It has no idea how big a metre is.
  2. ONE FIT FOR THE WHOLE WALK, BY THE CAMERA ITSELF. The same camera took the video and carried the app, so at each
     moment the video's camera and the app's camera are one thing. The video's cameras are laid on the app's track by
     ONE turn, one shift and one size for the whole walk (a similarity; the size comes from the phone's own motion
     sensing). The clocks differ (the video's starts when recording did), so the offset between them is searched for
     to a hundredth of a second: the one at which the two paths lie closest. Nothing is fitted to the lidar, the map
     or GPS: only shapes are compared.
  3. WHAT IS LEFT AFTER THAT ONE FIT IS THE APP'S WANDER: where the app says the camera was, against where the video's
     solved-together cameras say it was. Said over the whole walk (does the shape hold?) and over short stretches
     (is it steady from moment to moment?).
  4. THE APP'S POINTS ARE THEN LOOKED AT TWICE: as the app placed them, and with the app's camera pose at each moment
     swapped for the video's (the depth is the phone's own either way). The first minus the second is what the pose
     costs; the second against the reference's own points is what the depth itself costs.

    python scan/tools/video_ref.py probe  <recording.mp4>
    python scan/tools/video_ref.py frames <recording.mp4> <frames dir> [fps=4] [width=0]
    python scan/tools/video_ref.py sfm    <frames dir> <work dir>            COLMAP on this machine's processor (small jobs)
    python scan/tools/video_ref.py align  <model dir (TXT)> <twin dir> <out dir> fps=4 [dense=fused.ply] [name=colmap]

Prints counts, sizes, angles and distances only: no places, no pictures.
"""
import gzip
import json
import os
import re
import struct
import subprocess
import sys

import numpy as np

FT, IN = 3.28084, 39.3701


# ------------------------------------------------------------------ the video

def probe(mp4):
    """The video's streams: [{index, codec, w, h, fps, frames, seconds, rotation}] for the pictures; others counted."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    vids, other = [], {}
    for s in j.get("streams", []):
        if s.get("codec_type") != "video":
            other[s.get("codec_type") or "?"] = other.get(s.get("codec_type") or "?", 0) + 1
            continue
        a, b = (s.get("avg_frame_rate") or "0/1").split("/")
        rot = 0
        for sd in s.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(sd["rotation"])
        rot = int((s.get("tags") or {}).get("rotate", rot))
        vids.append({"index": s["index"], "codec": s.get("codec_name"), "w": s.get("width"), "h": s.get("height"), "fps": (float(a) / float(b)) if float(b) else 0.0,
                     "frames": int(s.get("nb_frames") or 0), "seconds": float(s.get("duration") or 0), "rotation": rot, "start": float(s.get("start_time") or 0)})
    return {"video": vids, "other": other, "seconds": float((j.get("format") or {}).get("duration") or 0), "bytes": int((j.get("format") or {}).get("size") or 0)}


def best_stream(P):
    return max(P["video"], key=lambda v: (v["w"] or 0) * (v["h"] or 0)) if P["video"] else None


def frames(mp4, out, fps=4.0, width=0):
    """Frames at a steady rate, as the camera took them (no turning): f000001.jpg is the video's first moment."""
    P = probe(mp4)
    v = best_stream(P)
    if not v:
        raise SystemExit("no video in the recording")
    os.makedirs(out, exist_ok=True)
    vf = f"fps={fps}" + (f",scale={int(width)}:-2" if width and v["w"] and width < v["w"] else "")
    subprocess.run(["ffmpeg", "-v", "error", "-noautorotate", "-i", mp4, "-map", f"0:{v['index']}", "-vf", vf, "-q:v", "2", os.path.join(out, "f%06d.jpg")], check=True)
    n = len([x for x in os.listdir(out) if x.endswith(".jpg")])
    return P, v, n


# ------------------------------------------------------------------ COLMAP's model, read

def quat_R(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def read_model(d):
    """COLMAP's TXT model -> frames [(index, centre (3,), camera-to-world R (3,3))] by index, points (n,3), colours
    (n,3), each point's error (px) and how many frames hold it."""
    cams = []
    with open(os.path.join(d, "images.txt")) as f:
        lines = [x for x in f if not x.startswith("#")]
    # A MODEL THAT HOLDS ANOTHER WALK'S FRAMES PLACED INTO A SOLVE THAT STAYED (frames/new/, video_ref_modal's
    # register_*) is read as THAT walk's: the frames named new/ only (the old ones carry the same numbers and are
    # another walk's moments). So the placing can be laid on its own walk's track.
    only_new = any(len(x.split()) >= 10 and x.split()[9].startswith("new/") for x in lines[0::2])
    read_model.only_new = only_new
    for k in range(0, len(lines) - 1, 2):
        p = lines[k].split()
        if len(p) < 10 or (only_new and not p[9].startswith("new/")):
            continue
        m = re.search(r"(\d+)\.jpg$", p[9])
        if not m:
            continue
        R = quat_R([float(x) for x in p[1:5]])                 # world to camera
        t = np.array([float(x) for x in p[5:8]])
        cams.append((int(m.group(1)), -R.T @ t, R.T))
    cams.sort(key=lambda c: c[0])
    xyz, rgb, err, seen = [], [], [], []
    pf = os.path.join(d, "points3D.txt")
    if os.path.exists(os.path.join(d, "points.npz")):          # the points as arrays (video_ref_modal.py)
        z = np.load(os.path.join(d, "points.npz"))
        return cams, z["xyz"].astype(np.float64), z["rgb"], z["err"].astype(np.float64), z["seen"].astype(np.int64)
    if os.path.exists(pf):
        with open(pf) as f:
            for ln in f:
                if ln.startswith("#"):
                    continue
                p = ln.split()
                if len(p) < 8:
                    continue
                xyz.append([float(p[1]), float(p[2]), float(p[3])]); rgb.append([int(p[4]), int(p[5]), int(p[6])]); err.append(float(p[7])); seen.append((len(p) - 8) // 2)
    return cams, np.array(xyz, np.float64).reshape(-1, 3), np.array(rgb, np.uint8).reshape(-1, 3), np.array(err), np.array(seen)


def erased_cm(j):
    """WHAT THE OWNER RUBBED OUT OF A VIEW, as the page keeps it (scan/public/reference-erased.js) -> the points as bytes,
    three little-endian Int32 a point, cm in the walk's frame. v 1: {"cm": base64 of those}. v 2 (2026-12-23, since
    468,000 points filled a part the old way): {"z": base64 of gzip of each triplet less the one before it}."""
    import base64
    import gzip
    if isinstance(j, dict) and isinstance(j.get("z"), str):
        d = np.frombuffer(gzip.decompress(base64.b64decode(j["z"])), "<i4")
        d = d[: len(d) // 3 * 3].reshape(-1, 3).astype(np.int64)
        return np.cumsum(d, axis=0).astype("<i4").tobytes()
    if isinstance(j, dict) and isinstance(j.get("cm"), str):
        return base64.b64decode(j["cm"])
    return b""


def read_ply(path):
    """A binary little-endian PLY of points (COLMAP's fused.ply): xyz (n,3) float64, rgb (n,3) uint8."""
    with open(path, "rb") as f:
        head = b""
        while not head.endswith(b"end_header\n"):
            c = f.read(1)
            if not c:
                raise ValueError("not a PLY")
            head += c
        h = head.decode("ascii", "replace")
        n = int(re.search(r"element vertex (\d+)", h).group(1))
        props = re.findall(r"property (\w+) (\w+)", h.split("element vertex")[1].split("element")[0])
        tp = {"float": "<f4", "float32": "<f4", "double": "<f8", "uchar": "u1", "uint8": "u1", "int": "<i4", "uint": "<u4", "short": "<i2", "ushort": "<u2", "char": "i1"}
        dt = np.dtype([(nm, tp[t]) for t, nm in props])
        a = np.frombuffer(f.read(n * dt.itemsize), dtype=dt, count=n)
    xyz = np.stack([a["x"], a["y"], a["z"]], 1).astype(np.float64)
    rgb = np.stack([a["red"], a["green"], a["blue"]], 1).astype(np.uint8) if "red" in a.dtype.names else np.full((n, 3), 200, np.uint8)
    # how well each point is seen, where the cloud says (video_dense_modal.refuse): kept beside, not returned
    read_ply.more = {k: np.array(a[k]) for k in ("seen", "open", "frames", "passes", "spread", "marked", "bridged", "through", "tpasses", "confirm", "cpasses") if k in a.dtype.names}
    return xyz, rgb


# ------------------------------------------------------------------ the app's track, read

def read_track_full(d):
    """-> (M, 8) [t, x, y, z, qx, qy, qz, qw] by time, the tracked poses only (five a second)."""
    tr = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"track-\d+\.bin", x)):
        a = np.fromfile(os.path.join(d, n), dtype="<f4")
        tr.append(a[: len(a) // 10 * 10].reshape(-1, 10))
    if not tr:
        return np.zeros((0, 8))
    tr = np.concatenate(tr).astype(np.float64)
    tr = tr[np.argsort(tr[:, 0])]
    ok = tr[:, 9] == 0
    tr = tr[ok] if ok.sum() > 10 else tr
    keep = np.concatenate([[True], np.diff(tr[:, 0]) > 1e-4])
    return tr[keep][:, [0, 2, 3, 4, 5, 6, 7, 8]]


def quat_xyzw_R(q):
    x, y, z, w = q
    return quat_R([w, x, y, z])


def track_at(tr, t):
    """The app's camera at times t: place (n,3), camera-to-session R (n,3,3), and whether t is inside the track with a
    pose within 0.5 s either side."""
    i = np.clip(np.searchsorted(tr[:, 0], t), 1, len(tr) - 1)
    t0, t1 = tr[i - 1, 0], tr[i, 0]
    w = np.clip((t - t0) / np.maximum(t1 - t0, 1e-6), 0, 1)
    ok = (t >= tr[0, 0]) & (t <= tr[-1, 0]) & (t1 - t0 < 1.0)
    P = tr[i - 1, 1:4] * (1 - w)[:, None] + tr[i, 1:4] * w[:, None]
    qa, qb = tr[i - 1, 4:8], tr[i, 4:8].copy()
    flip = (qa * qb).sum(1) < 0
    qb[flip] *= -1
    q = qa * (1 - w)[:, None] + qb * w[:, None]
    q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    return P, np.array([quat_xyzw_R(x) for x in q]), ok


# ------------------------------------------------------------------ the fit

def umeyama(X, Y, scale=True):
    """The turn R, size s and shift T that lay X on Y best (least squares): Y ~ s R X + T."""
    mx, my = X.mean(0), Y.mean(0)
    A, B = X - mx, Y - my
    U, S, Vt = np.linalg.svd(B.T @ A / len(X))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = float((S * np.diag(D)).sum() / (A * A).sum() * len(X)) if scale else 1.0
    return s, R, my - s * R @ mx


def fit_walk(ft, C, tr, span=120.0):
    """The clocks' offset and the one similarity. ft: the frames' times in the video (s), C: their centres as solved.
    -> dict(delta, s, R, T, res (n,), ok (n,)); None when the paths cannot be laid together."""
    need = 20

    def at(delta, scale=True):
        P, _, ok = track_at(tr, ft + delta)
        if ok.sum() < need:
            return None
        s, R, T = umeyama(C[ok], P[ok])
        r = np.linalg.norm(P[ok] - (s * (C[ok] @ R.T) + T), axis=1)
        return float(np.sqrt(np.mean(np.sort(r)[: max(10, int(0.9 * len(r)))] ** 2))), s, R, T, ok, P
    best = None
    lo = tr[0, 0] - ft[-1] if len(ft) else 0
    # THE TWO MUST OVERLAP NEARLY AS MUCH AS THEY CAN: a walk that passes the same loop twice fits itself half a loop
    # out, over half its frames, as well as it fits itself whole
    both = min(ft[-1] - ft[0], tr[-1, 0] - tr[0, 0]) / max(ft[-1] - ft[0], 1e-6)
    need = max(20, 0.85 * both * len(ft))
    for delta in np.arange(max(-span, lo), span + 1e-9, 0.25):
        g = at(delta)
        if g and (best is None or g[0] < best[1][0]):
            best = (delta, g)
    if best is None:
        return None
    for step, half in ((0.05, 0.4), (0.01, 0.08)):
        d0 = best[0]
        for delta in np.arange(d0 - half, d0 + half + 1e-9, step):
            g = at(delta)
            if g and g[0] < best[1][0]:
                best = (delta, g)
    delta, (rms, s, R, T, ok, P) = best
    res = np.full(len(ft), np.nan)
    res[ok] = np.linalg.norm(P[ok] - (s * (C[ok] @ R.T) + T), axis=1)
    return {"delta": float(delta), "s": s, "R": R, "T": T, "res": res, "ok": ok, "rms": rms}


def mean_rot(Rs):
    U, _, Vt = np.linalg.svd(np.mean(Rs, 0))
    return U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt


def rot_deg(R):
    return np.degrees(np.arccos(np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1)))


def pct(a, q):
    a = np.asarray(a, np.float64)
    a = a[np.isfinite(a)]
    return float(np.percentile(a, q)) if len(a) else float("nan")


def said(a, unit="in"):
    k = IN if unit == "in" else FT
    return f"{pct(a, 50) * k:.1f} {unit} in the middle, {pct(a, 80) * k:.1f} on 80%, {pct(a, 95) * k:.1f} on 95%"


def own_path(cams):
    """THE SOLVE AGAINST ITSELF, the app's track not asked: a phone carried at a walk moves a like step and turns a
    little between one frame and the next. From the frames that follow one another: each step in units of the middle
    step, and each turn (degrees). A solve that came apart shows steps many times the middle one and turns of tens of
    degrees. -> (steps / the middle step, turns), or None."""
    idx = np.array([c[0] for c in cams]); C = np.array([c[1] for c in cams]); R = np.array([c[2] for c in cams])
    m = np.diff(idx) == 1
    if m.sum() < 20:
        return None
    st = np.linalg.norm(np.diff(C, axis=0), axis=1)[m]
    tn = rot_deg(np.einsum("nji,njk->nik", R[:-1], R[1:]))[m]
    return st / max(np.median(st), 1e-12), tn


def path_breaks(idx, C, least=1.0, times=5.0, longest=240, gap=3, before=None):
    """WHERE THE VIDEO'S OWN PATH BREAKS, the app's track not asked. A phone at a walk does not move ten feet in a
    quarter second, so a step between two frames that follow one another of over `least` m and `times` the middle
    step is a break in the solve: the frames on one side of it were put somewhere else. Which side cannot be read
    off the jump, and a misplaced stretch need not jump back (the first whole capture, 2026-12-19: of five breaks one
    pair added up to nothing; the others came back through frames the solve could not place, or turned). So:
      - the path is cut into pieces at its breaks, and at each break THE SMALL SIDE IS TAKEN AS THE WRONG ONE, when it
        runs no longer than `longest` frames and no more than half the other side;
      - where both sides are long, the misplaced stretch may end at a HOLE (`gap` frames or more the solve could not
        place): the shorter run from the break to a hole within `longest` frames is taken; failing a hole, the run
        to a single frame not placed or to a step of 2.5 times the middle one;
      - failing those, nothing in the path bounds the stretch. If the stretches already told all sit ONE WAY (the
        first whole capture: four of them, each 10 ft the same way), the break's own jump says which side: a jump
        that way goes into a misplaced stretch, a jump back comes out of one, and `longest` frames on that side are
        left out. Failing that, in a solve MENDED from another (`before`: the frames that solve's own path had
        shown as misplaced, taken out and placed again): the side that was among them, when the other side was not,
        has slid again (the first whole capture's mend, 2026-12-19: two stretches of three came back right, the
        third drifted off the same 10 ft over 40 s and snapped back at the same frame). Otherwise `longest` frames
        EITHER SIDE, and the break is said as a tear. (TRIED AND DROPPED,
        2026-12-19: "the side less tied to other passes is the one that slid", by the share of a frame's solved
        points also seen from more than 30 s away. The stretches the path shows as misplaced were tied 16%, 33% and
        37-55% where the walk's middle is 13%: a misplaced stretch is tied to other passes as well as a good one,
        to the wrong place.)
      - then the path without those frames is looked at again (a stretch may hide behind a single stray frame);
      - a break still with a long piece on both sides is a TEAR, and is only said.
    Leaving out a good stretch costs a little cover; keeping a misplaced one costs a second copy of the yard ten feet
    off. idx (n,) frame numbers in order; C (n, 3) centres in metres.
    -> (out (n,) bool, left [(first, last, how, jump m)], tears [(i, m)], holes (count of `gap`+))."""
    n = len(idx)
    out = np.zeros(n, bool)
    if n < 20:
        return out, [], [], 0
    g0 = np.diff(idx); s0 = np.linalg.norm(np.diff(C, axis=0), axis=1)
    med = float(np.median(s0[g0 == 1])) if (g0 == 1).sum() else float(np.median(s0 / g0))
    left, tears = [], []

    def arrow(found):        # the jump into each stretch of 5 frames or more already told, and the jump out of it turned round
        v, k = [], 0
        for a, b, _, _ in found:
            if b - a + 1 < 5:
                continue
            k += 1
            if a > 0 and idx[a] - idx[a - 1] == 1:
                v.append(C[a] - C[a - 1])
            if b < n - 1 and idx[b + 1] - idx[b] == 1:
                v.append(C[b] - C[b + 1])
        if k < 2 or len(v) < 2:         # two stretches at least: one alone has no "all"
            return None
        v = np.array(v); m = v.mean(0)
        # one way only if they agree among themselves
        return m if np.linalg.norm(m) > 0.7 * float(np.mean(np.linalg.norm(v, axis=1))) else None
    for _ in range(8):
        al = np.flatnonzero(~out)
        if len(al) < 3:
            break
        g = np.diff(idx[al]).astype(float); st = np.linalg.norm(np.diff(C[al], axis=0), axis=1)
        brk = st > np.where(g == 1, max(least, times * med), least + 2.5 * med * g)
        hole = np.flatnonzero(g >= gap)
        soft = np.flatnonzero(((g >= 2) | (st > 2.5 * med * g)) & ~brk)       # a frame not placed, or a step of 2.5 times the middle one
        bi = np.flatnonzero(brk)
        if not len(bi):
            break
        starts = np.r_[0, bi + 1]; ends = np.r_[bi, len(al) - 1]
        span = idx[al[ends]] - idx[al[starts]] + 1
        new, last = [], []            # `last`: only when nothing else in this pass could be told
        for k, i in enumerate(bi):
            small, big = (k, k + 1) if span[k] <= span[k + 1] else (k + 1, k)
            if span[small] <= longest and span[small] * 2 <= span[big]:
                new.append((starts[small], ends[small], "the small side", st[i]))
                continue
            for marks, how in ((hole, "to a hole"), (soft, "to a missing frame or a long step")):
                cand = []
                h = marks[(marks < i) & (marks >= starts[k])]
                if len(h) and idx[al[i]] - idx[al[h[-1] + 1]] + 1 <= longest:
                    cand.append((h[-1] + 1, i))
                h = marks[(marks > i) & (marks < ends[k + 1])]
                if len(h) and idx[al[h[0]]] - idx[al[i + 1]] + 1 <= longest:
                    cand.append((i + 1, h[0]))
                if cand:
                    a, b = min(cand, key=lambda c: c[1] - c[0])
                    new.append((a, b, how, st[i]))
                    break
            else:
                # nothing bounds it and the video alone does not say which side slid: a minute either side goes
                a = i
                while a - 1 >= starts[k] and idx[al[i]] - idx[al[a - 1]] < longest:
                    a -= 1
                b = i + 1
                while b + 1 <= ends[k + 1] and idx[al[b + 1]] - idx[al[i + 1]] < longest:
                    b += 1
                # ... unless the stretches already told all sit ONE WAY (one look-alike place, one thing moved): a jump
                # that way goes INTO a misplaced stretch (the side after it), a jump back comes out of one (before it)
                J = C[al[i + 1]] - C[al[i]]
                way = arrow(left)
                cs = float(J @ way / (np.linalg.norm(J) * np.linalg.norm(way))) if way is not None else 0.0
                if cs > 0.7:
                    last.append((i + 1, b, "the minute after it: the jump goes the way the other stretches sit", st[i], int(al[i])))
                elif cs < -0.7:
                    last.append((a, i, "the minute before it: the jump comes back the way the other stretches sit", st[i], int(al[i])))
                else:
                    was = lambda lo, hi: float(np.mean([int(q) in before for q in idx[al[lo:hi + 1]]])) if before else 0.0
                    wb, wa = was(a, i), was(i + 1, b)
                    if wb >= 0.8 and wa <= 0.2:
                        last.append((a, i, "the minute before it: the side the solve this was mended from had shown as misplaced", st[i], int(al[i])))
                    elif wa >= 0.8 and wb <= 0.2:
                        last.append((i + 1, b, "the minute after it: the side the solve this was mended from had shown as misplaced", st[i], int(al[i])))
                    else:
                        last.append((a, b, "a minute either side, which side slid not being told", st[i], int(al[i])))
        if not new:
            new = [x[:4] for x in last]
            tears += [(x[4], float(x[3])) for x in last]
        if not new:
            break
        for a, b, how, m in new:
            if not out[al[a]:al[b] + 1].all():
                left.append((int(al[a]), int(al[b]), how, float(m)))
            out[al[a]:al[b] + 1] = True
    return out, sorted(left), tears, int((g0 >= gap).sum())


def compare(cams, fps, tr):
    """Steps 2 and 3. -> the fit, the reference's cameras in the walk's frame, the per-frame swap G (session to
    reference, as R and the two centres), and the numbers."""
    idx = np.array([c[0] for c in cams])
    ft = (idx - 1) / fps
    C = np.array([c[1] for c in cams])
    Rc = np.array([c[2] for c in cams])
    F = fit_walk(ft, C, tr)
    if F is None:
        return None
    s, R, T, ok = F["s"], F["R"], F["T"], F["ok"]
    Cw = s * (C @ R.T) + T                                    # the reference's cameras in the walk's frame
    Bw = np.einsum("ij,njk->nik", R, Rc)                      # their camera-to-session turn
    P, A, _ = track_at(tr, ft + F["delta"])
    # the app keeps the SCREEN'S pose and COLMAP the camera's own axes: one fixed turn between them, the commonest
    Kk = np.einsum("nji,njk->nik", A[ok], Bw[ok])
    K = mean_rot(Kk)
    rot_off = rot_deg(np.einsum("ij,njk->nik", K.T, Kk))      # how far each moment's pointing is from the one fixed turn
    Rg = np.einsum("nij,kj,nlk->nil", Bw, K, A)               # session -> reference: Bw K^T A^T
    num = {"frames": int(len(cams)), "laid": int(ok.sum()), "delta": F["delta"], "scale": s,
           "res": F["res"], "rot": rot_off, "ft": ft, "ok": ok}
    # SHORT STRETCHES: each 15 s of the walk laid on the reference by its own turn and shift (the size kept): what is
    # left is the unsteadiness from moment to moment, the wander between stretches taken out
    loc = np.full(len(ft), np.nan)
    tt = ft[ok]
    for a in np.arange(tt.min(), tt.max(), 15.0):
        m = ok & (ft >= a) & (ft < a + 15.0)
        if m.sum() < 12:
            continue
        _, R2, T2 = umeyama(Cw[m], P[m], scale=False)
        loc[m] = np.linalg.norm(P[m] - (Cw[m] @ R2.T + T2), axis=1)
    num["local"] = loc
    return {"F": F, "Cw": Cw, "Bw": Bw, "P": P, "A": A, "Rg": Rg, "ft": ft, "ok": ok, "num": num, "K": K}


def swap_poses(recs, Cmp, half=1.5):
    """Step 4: the app's points with the app's camera pose at their moment swapped for the reference's. A point p kept
    at time t goes to the mean, over the frames within `half` seconds, of Cref + Rg (p - Capp): the app's own drift
    changes slowly, so a point's exact moment does not matter. -> (n,3), and which points had frames near."""
    ft, ok = Cmp["ft"] + Cmp["F"]["delta"], Cmp["ok"]
    fi = np.flatnonzero(ok)
    tf = ft[fi]
    t = recs[:, 0].astype(np.float64)
    p = recs[:, 2:5].astype(np.float64)
    out = np.zeros_like(p)
    wsum = np.zeros(len(p))
    lo = np.searchsorted(tf, t - half)
    hi = np.searchsorted(tf, t + half)
    maxk = int((hi - lo).max()) if len(p) else 0
    for k in range(maxk):
        j = lo + k
        m = j < hi
        if not m.any():
            continue
        f = fi[j[m]]
        q = Cmp["Cw"][f] + np.einsum("nij,nj->ni", Cmp["Rg"][f], p[m] - Cmp["P"][f])
        out[m] += q
        wsum[m] += 1
    got = wsum > 0
    out[got] /= wsum[got][:, None]
    return out, got


def nearest(A, B, cap=3.0):
    """Each point of A: how far the nearest point of B is (m; `cap` where none is within it)."""
    from scipy.spatial import cKDTree
    if not len(A) or not len(B):
        return np.full(len(A), cap)
    d, _ = cKDTree(B).query(A, k=1, distance_upper_bound=cap, workers=-1)
    return np.minimum(d, cap)


# ------------------------------------------------------------------ the file the page shows

PHONE_COL = np.array([[148, 163, 184], [125, 211, 252], [203, 213, 225], [34, 197, 94], [100, 116, 139], [226, 232, 240], [132, 204, 22], [251, 146, 60], [244, 114, 182], [250, 204, 21], [248, 113, 113], [56, 189, 248]], np.uint8)


def thickness(P, block=0.5, least=40, where=False):
    """HOW THICK THE SURFACES ARE (2026-12-17, the owner's look: "multiple distinct layers of wall, layered about a foot
    thick"). The points are cut into `block`-metre cubes; in each cube with `least` points or more that is spread two
    ways (a face, not a pole or a twig), the flattest direction is found and the points' spread ALONG it measured, from
    the 5th to the 95th in a hundred. One clean wall reads about an inch (the points are one a 1.6 in cube); the same
    wall in two layers reads the gap between them. A bush reads thick too: it is every face, plants included.
    -> thickness per face (m)."""
    if len(P) < least:
        return (np.zeros(0), np.zeros((0, 3))) if where else np.zeros(0)
    q = np.floor(P / block).astype(np.int64)
    q -= q.min(0)
    key = (q[:, 0] * (q[:, 1].max() + 1) + q[:, 1]) * (q[:, 2].max() + 1) + q[:, 2]
    o = np.argsort(key, kind="stable")
    key, P = key[o], P[o]
    cut = np.flatnonzero(np.diff(key)) + 1
    a = np.concatenate([[0], cut]); b = np.concatenate([cut, [len(key)]])
    out, at = [], []
    for i, j in zip(a, b):
        if j - i < least:
            continue
        c = P[i:j].mean(0)
        X = P[i:j] - c
        w, V = np.linalg.eigh(X.T @ X / (j - i))
        if w[1] < (block / 6) ** 2:
            continue
        t = X @ V[:, 0]
        out.append(np.percentile(t, 95) - np.percentile(t, 5)); at.append(c)
    return (np.array(out), np.array(at).reshape(-1, 3)) if where else np.array(out)


def pass_against_pass(P, t, apart=60.0, cap=1.0, chunk=60.0):
    """THE WALK AGAINST ITSELF: each point's distance to the nearest point kept a minute or more before or after it
    (another pass by the same place). Points that were laid down twice land on each other when the camera's place was
    right both times; a camera that wandered between the passes leaves them apart. Asked of the SAME points placed
    two ways (as the app placed them; with the video's camera poses), it says which set of poses is the steadier
    over the whole walk, and neither is graded against the other.
    -> distances (m) for the points with another pass within `cap` metres, and the share that had one."""
    from scipy.spatial import cKDTree
    if len(P) < 100:
        return np.zeros(0), 0.0
    d = np.full(len(P), np.inf)
    for a in np.arange(t.min(), t.max() + 1e-6, chunk):
        m = (t >= a) & (t < a + chunk)
        o = (t < a - apart) | (t >= a + chunk + apart)
        if m.sum() and o.sum() > 10:
            q, _ = cKDTree(P[o]).query(P[m], k=1, distance_upper_bound=cap, workers=-1)
            d[m] = q
    ok = np.isfinite(d)
    return d[ok], float(ok.mean())


def thin(P, cell):
    """One point a cube of `cell` metres: the index of the first in each."""
    if not len(P):
        return np.zeros(0, np.int64)
    q = np.floor(P / cell).astype(np.int64)
    q -= q.min(0)
    key = (q[:, 0] * (q[:, 1].max() + 1) + q[:, 1]) * (q[:, 2].max() + 1) + q[:, 2]
    _, i = np.unique(key, return_index=True)
    return np.sort(i)


def strays(P, k=16, times=2.0):
    """STATISTICAL OUTLIERS (the owner, 2026-12-20: "We should filter out statistical outliers"): the usual rule of
    point-cloud tools. Each point's mean distance to its `k` nearest; a point whose mean is more than `times` standard
    deviations over the cloud's mean stands apart from any surface. The points given are already one a cube, so a
    surface has one density everywhere and a far wall is not thrown out for being far. -> (n,) bool, True = a stray."""
    from scipy.spatial import cKDTree
    if len(P) < 10 * k:
        return np.zeros(len(P), bool)
    d, _ = cKDTree(P).query(P, k=k + 1, workers=-1)
    m = d[:, 1:].mean(1)
    return m > m.mean() + times * m.std()


def lonely(P, r=0.1524):
    """HOW MANY OTHER POINTS STAND WITHIN `r` OF EACH (the owner, 2026-12-20: "i think we'd get a lot of the noise out
    with just a simple statistical outlier thing... Like, hide a point if there's only 5 other points within 6 inches
    or something like that (random guess on those numbers, don't take that as gospel)"). The points are one a 1.2 in
    cube: a point on a sheet has about 75 others within 6 in, one on a line (a wire, a thin branch) about 10, one
    hung in the air a few. -> (n,) int, the others within r."""
    from scipy.spatial import cKDTree
    if len(P) < 2:
        return np.zeros(len(P), np.int64)
    t = cKDTree(P)
    return np.asarray(t.query_ball_point(P, r, return_length=True, workers=-1)) - 1


def off_plane(P, cell=0.3, near=0.025, off=0.04, share=0.88, least=40, flats=False):
    """POINTS HUNG OFF A FLAT SURFACE (2026-12-20, the owner's screenshot of a sided wall with squares floating a few
    inches before it; and the count of neighbours within 6 in took 0.2% of the points, because such a point's
    neighbours ARE the wall's). Space is cut into `cell` m boxes, four times over with the boxes shifted half a box;
    in each box that holds `least` points or more a flat sheet is fitted (and fitted again to the points within
    `near` of the first). Where `share` of the box's points lie within `near` of the sheet and the sheet has breadth
    both ways, the box IS a flat surface, and its points more than `off` from the sheet are the ones hung off it. A
    real thing against a wall (a pipe, a bush) makes more than an eighth of its box's points, so the box is not flat
    and nothing in it is touched; so is a corner. -> (n,) bool, True = hung off a flat surface."""
    n = len(P)
    flag = np.zeros(n, bool); inflat = np.zeros(n, bool)
    if n < least:
        return (flag, inflat) if flats else flag
    h = cell / 2
    for sh in ((0, 0, 0), (h, h, 0), (h, 0, h), (0, h, h)):
        q = np.floor((P + np.array(sh)) / cell).astype(np.int64)
        q -= q.min(0)
        key = (q[:, 0] * (q[:, 1].max() + 1) + q[:, 1]) * (q[:, 2].max() + 1) + q[:, 2]
        o = np.argsort(key, kind="stable")
        ks, Ps = key[o], P[o]
        st = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1]])
        cnt = np.diff(np.r_[st, n])
        cid = np.repeat(np.arange(len(st)), cnt)

        def fit(w):
            m = np.maximum(1.0, np.add.reduceat(w, st))
            mean = np.add.reduceat(Ps * w[:, None], st) / m[:, None]
            X = (Ps - mean[cid]) * w[:, None]
            cov = np.add.reduceat((X[:, :, None] * X[:, None, :]).reshape(-1, 9), st).reshape(-1, 3, 3) / m[:, None, None]
            ev, V = np.linalg.eigh(cov)
            return mean, V[:, :, 0], ev
        mean, nrm, ev = fit(np.ones(n))
        d = np.abs(((Ps - mean[cid]) * nrm[cid]).sum(1))
        for wide in (3 * near, 2 * near, near, near):       # the sheet found a little at a time: what stands off it pulls the first fit
            mean, nrm, ev = fit((d < wide).astype(np.float64))
            d = np.abs(((Ps - mean[cid]) * nrm[cid]).sum(1))
        inl = np.add.reduceat((d < near).astype(np.float64), st)
        flat = (cnt >= least) & (inl >= share * cnt) & (ev[:, 1] >= 0.05 ** 2)
        flag[o] |= flat[cid] & (d > off)
        inflat[o] |= flat[cid] & (d <= near)
    return (flag, inflat) if flats else flag


def pieces(P, cell=0.15):
    """Which piece each point is of: `cell` m boxes that touch (corners count) are one piece. -> (n,) labels."""
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    if len(P) < 2:
        return np.zeros(len(P), np.int64)
    q = np.floor(P / cell).astype(np.int64)
    u, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    pr = cKDTree(u.astype(np.float64)).query_pairs(1.75, output_type="ndarray")
    g = coo_matrix((np.ones(len(pr), np.int8), (pr[:, 0], pr[:, 1])), shape=(len(u), len(u)))
    return connected_components(g, directed=False)[1][inv]


def lying(P, origin, cell=0.06, reach=2, need=18, edge=8):
    """WHICH POINTS LIE ON A SHEET THAT LIES DOWN (ground, a deck's floor, a low roof): space cut into `cell` m boxes
    from `origin`; a box lies on such a sheet when, of the (2 `reach` + 1) squared columns round it, `need` or more
    hold a box at its own level or one level up or down. A wall crosses that neighbourhood as one line of columns
    (5 to 15 of 25, as it is one to three boxes thick; 13 was asked at first and 79% of the second capture's points
    "lay down"), a limb or brush as a scatter; ground at up to about 30 degrees passes. No angle is asked of
    anything. -> ((n,) bool, the boxes (n,3) int64)."""
    q = np.floor(P / cell).astype(np.int64) - origin
    B = 1 << 20
    pack = lambda a, b, c: (a * B + b) * B + c
    u, inv = np.unique(pack(q[:, 0], q[:, 1], q[:, 2]), return_inverse=True)
    ux, uy, uz = u // (B * B), (u // B) % B, u % B
    lev = np.unique(np.concatenate([pack(ux, uy + d, uz) for d in (-1, 0, 1)]))
    cnt = np.zeros(len(u), np.int32)
    for dx in range(-reach, reach + 1):
        for dz in range(-reach, reach + 1):
            k = pack(ux + dx, uy, uz + dz)
            cnt += lev[np.minimum(np.searchsorted(lev, k), len(lev) - 1)] == k
    # ... AND ITS EDGE: a box at a sheet's edge has half its neighbourhood empty. A box with `edge` columns or more
    # filled round it that has a box of the sheet's middle among them (at its level or one up or down) is of the
    # sheet too. (A wall's foot standing on the ground is taken with it, one box high: an inch or two of wall.)
    core = cnt >= need
    ck = u[core]
    cx, cy, cz = ck // (B * B), (ck // B) % B, ck % B
    clev = np.unique(np.concatenate([pack(cx, cy + d, cz) for d in (-1, 0, 1)])) if len(ck) else np.zeros(0, np.int64)
    by = np.zeros(len(u), bool)
    if len(clev):
        for dx in range(-reach, reach + 1):
            for dz in range(-reach, reach + 1):
                k = pack(ux + dx, uy, uz + dz)
                by |= clev[np.minimum(np.searchsorted(clev, k), len(clev) - 1)] == k
    return (core | ((cnt >= edge) & by))[inv.ravel()], q


def one_ground(Fp, Fseen, Fc, extras, L, cell=0.06, gap=0.25, near=0.08, sub=0.03, thin=0.30):
    """THE GROUND IN ONE LAYER (the owner, 2026-12-22, of the second capture's filling: "there's some pretty big issues
    with ground height across the board. The shape is overwhelmingly right, but there's a lot of layers. That's
    definitely the most important thing to fix. Ground accuracy should be the easiest thing, and it's one of the more
    important things to get right in this model"). Frames of another walk put the same ground an inch or six apart
    (each frame's depth has its own size, a carried camera its own inches), and a field cut off 2 in either side of
    a surface keeps two sheets that far apart as two. A sheet that LIES DOWN (lying) is one height at each spot, so:
      - the lying boxes of the new points and of the locked ones are gathered column by column (`cell` m columns),
        and boxes of a column within `gap` m of height of one another are one STACK;
      - a stack that holds a LOCKED lying box: the locked ground stands, and every new point of that column from
        the stack's bottom to its top (one box either side) is left out. The locked twin is not written to;
      - a stack of new points only: one sheet. Its height at each spot is a small tilted plane fitted (by weight) to
        the stack and the stacks of the columns within two of it whose own mean height is within `near` m (so a
        stair's treads are not one ramp), and every lying new point of the stack is MOVED to that height; then one
        point is kept a `sub` m square of it, carrying the weight of all the layers that were there, the frames
        added, the passes and spread the most any had. New points of that column and height that do not lie down
        (scraps of the other layers) are left out.
    ONLY A THIN STACK IS GROUND (2026-12-22, the first run on the second capture: 85% of the points "lay down" by the
    test, a wall an inch or two thick and brush among them; a fifth of the stacks stood over 9.5 in tall, one in
    twenty over 2 ft, and were being pressed into one sheet). A stack taller than `thin` m from its lowest box to
    its highest (a wall, a trunk, a bush) is left exactly as it was: nothing of it moved, nothing left out for it.
    Fp (n,3) y up, Fseen (n,), Fc (n,3), extras {name: (n,)}; L (m,3) the locked points.
    -> (points, weights, colours, extras, a mask of the kept points that are of a new sheet, counts)."""
    n = len(Fp)
    said = {"offered": int(n)}
    if n < 100 or len(L) < 100:
        return Fp, Fseen, Fc, extras, np.zeros(n, bool), said
    origin = np.floor(np.minimum(Fp.min(0), L.min(0)) / cell).astype(np.int64) - 8
    lyF, qF = lying(Fp, origin, cell)
    lyL, qL = lying(L, origin, cell)
    M = 1 << 22
    colF = qF[:, 0] * M + qF[:, 2]
    iF = np.flatnonzero(lyF)
    c = np.concatenate([colF[iF], qL[lyL, 0] * M + qL[lyL, 2]])
    y = np.concatenate([Fp[iF, 1], L[lyL, 1]]).astype(np.float64)
    isL = np.concatenate([np.zeros(len(iF), bool), np.ones(int(lyL.sum()), bool)])
    who = np.concatenate([iF, np.full(int(lyL.sum()), -1)])
    o = np.lexsort((y, c))
    c, y, isL, who = c[o], y[o], isL[o], who[o]
    if not len(c):
        return Fp, Fseen, Fc, extras, np.zeros(n, bool), said
    start = np.r_[True, (c[1:] != c[:-1]) | (y[1:] - y[:-1] > gap)]
    sid = np.cumsum(start) - 1
    ns = int(sid[-1]) + 1
    st = np.flatnonzero(start)
    scol = c[st]
    ymin, ymax = np.minimum.reduceat(y, st), np.maximum.reduceat(y, st)
    locked = np.bincount(sid, isL, ns) > 0
    tall = (ymax - ymin) > thin
    w = np.where(isL, 0.0, np.maximum(Fseen[np.maximum(who, 0)], 1e-3))
    x_, z_ = np.where(isL, 0.0, Fp[np.maximum(who, 0), 0]), np.where(isL, 0.0, Fp[np.maximum(who, 0), 2])
    x0, z0 = (scol // M + origin[0] + 0.5) * cell, (scol % M + origin[2] + 0.5) * cell      # each stack's own column's middle
    # THE SHEET IS THE STACK'S HEAVIEST HEIGHT, NOT THE MEAN OF ITS LAYERS (2026-12-22, measured on the second capture:
    # in the middle stack 79% of the weight lies within an inch of one height and the rest is scraps at others; over
    # only the points with a weight of 1 or more the span off the plane is 0.9 in, over all of them 1.8. A mean of
    # the layers stands between them, where no look put the ground.) Each stack's points in half-inch steps of
    # height from its lowest: the step that, with the two beside it, holds most weight; only the points of those
    # three steps say where the sheet is. The others are still drawn onto it.
    NB_ = 40
    bn_ = np.clip(np.floor((y - ymin[sid]) / 0.0127).astype(np.int64), 0, NB_ - 1)
    Hh_ = np.bincount(sid * NB_ + bn_, w, ns * NB_).reshape(ns, NB_)
    Hw_ = Hh_.copy(); Hw_[:, 1:] += Hh_[:, :-1]; Hw_[:, :-1] += Hh_[:, 1:]
    best_ = Hw_.argmax(1)
    w_all = w
    w = np.where(np.abs(bn_ - best_[sid]) <= 1, w, 0.0)
    said["main_share"] = [round(float(np.percentile((Hw_.max(1) / np.maximum(Hh_.sum(1), 1e-9))[~locked & ~tall & (Hh_.sum(1) > 0)], p_)), 2) for p_ in (20, 50, 80)] if (~locked & ~tall & (Hh_.sum(1) > 0)).any() else [0, 0, 0]
    del Hh_, Hw_
    mom = lambda v: np.bincount(sid, w * v, ns)
    S = {"1": mom(1.0), "x": mom(x_), "z": mom(z_), "y": mom(y), "xx": mom(x_ * x_), "xz": mom(x_ * z_), "zz": mom(z_ * z_), "xy": mom(x_ * y), "zy": mom(z_ * y)}
    Ym = S["y"] / np.maximum(S["1"], 1e-9)
    A = {k: np.zeros(ns) for k in S}
    cnt = np.zeros(ns, np.int32)
    for dx in (-2, -1, 0, 1, 2):
        for dz in (-2, -1, 0, 1, 2):
            lo = np.searchsorted(scol, scol + dx * M + dz)
            for k in range(3):
                j = np.minimum(lo + k, ns - 1)
                ok = (lo + k < ns) & (scol[j] == scol + dx * M + dz) & ~locked[j] & ~tall[j] & (np.abs(Ym[j] - Ym) < near) & (S["1"][j] > 0)
                for q in A:
                    A[q] += np.where(ok, S[q][j], 0.0)
                cnt += ok
    # the plane y = a + b (x - x0) + c (z - z0), by weight, about each stack's own column's middle
    n1 = np.maximum(A["1"], 1e-9)
    sx, sz = A["x"] - x0 * A["1"], A["z"] - z0 * A["1"]
    sxx = A["xx"] - 2 * x0 * A["x"] + x0 * x0 * A["1"]; szz = A["zz"] - 2 * z0 * A["z"] + z0 * z0 * A["1"]
    sxz = A["xz"] - x0 * A["z"] - z0 * A["x"] + x0 * z0 * A["1"]
    sxy, szy = A["xy"] - x0 * A["y"], A["zy"] - z0 * A["y"]
    Mx = np.stack([np.stack([A["1"], sx, sz], -1), np.stack([sx, sxx, sxz], -1), np.stack([sz, sxz, szz], -1)], -2) / n1[:, None, None]
    rhs = np.stack([A["y"], sxy, szy], -1) / n1[:, None]
    Mx = Mx + np.eye(3) * np.array([0.0, 1e-5, 1e-5])          # (a sheet seen along one line only: no slope across it is read)
    try:
        co = np.linalg.solve(Mx, rhs[..., None])[..., 0]
    except np.linalg.LinAlgError:
        co = np.stack([Ym, np.zeros(ns), np.zeros(ns)], -1)
    flat = (cnt < 6) | ~np.isfinite(co).all(1) | (np.abs(co[:, 1:]) > 1.0).any(1) | (np.abs(co[:, 0] - Ym) > near)
    co[flat] = np.stack([Ym[flat], np.zeros(int(flat.sum())), np.zeros(int(flat.sum()))], -1)
    # every new point against the stacks of its own column
    drop = np.zeros(n, bool); scrap = np.zeros(n, bool); mine = np.full(n, -1, np.int64)
    mine[who[~isL]] = sid[~isL]
    lo = np.searchsorted(scol, colF)
    yF = Fp[:, 1]
    for k in range(4):
        j = np.minimum(lo + k, ns - 1)
        inside = (lo + k < ns) & (scol[j] == colF) & (yF >= ymin[j] - cell) & (yF <= ymax[j] + cell) & ~tall[j]
        drop |= inside & locked[j]
        scrap |= inside & ~locked[j] & (mine != j)
    # A SHEET THAT FLOATS OVER OR UNDER LOCKED GROUND (2026-12-22, the owner, of the ground drawn as one: "There's still
    # a few floating patches of ground both above and below locked ground. So the new ground seems to have done poorly
    # in areas that were already well seen"; and of how the second capture was walked there: "I angled the camera much
    # higher on average... The ground genuinely did get less looks overall"). A thin stack of new points whose own
    # height stands off the locked lying boxes within a foot of it across the ground, by more than 4 in and half the
    # distance to them (so ground that carries a locked lawn ON, up a slope or down, is kept), and by under 40 in (a
    # roof over a lawn is another thing): left out. The locked walk saw the ground there and the new one did not see
    # it well.
    floaty = np.zeros(ns, bool)
    try:
        from scipy.spatial import cKDTree as _KT
        Lg = L[lyL]
        if len(Lg) > 50:
            qg = np.floor(Lg / cell).astype(np.int64)
            _, fi_ = np.unique(qg, axis=0, return_index=True)
            Lg = Lg[fi_]
            cand = np.flatnonzero(~locked & ~tall & (S["1"] > 0))
            if len(cand):
                dd_, ii_ = _KT(Lg[:, [0, 2]]).query(np.stack([x0[cand], z0[cand]], 1), k=min(12, len(Lg)), distance_upper_bound=0.30, workers=-1)
                okn = np.isfinite(dd_)
                dH = np.abs(Ym[cand][:, None] - Lg[np.minimum(ii_, len(Lg) - 1), 1])
                by_ = okn & (dH < 1.0)
                on_ = by_ & (dH <= 0.10 + 0.5 * np.where(okn, dd_, 0.0))
                floaty[cand] = by_.any(1) & ~on_.any(1)
    except Exception:
        pass
    fl = (mine >= 0) & floaty[np.maximum(mine, 0)]
    sheet = (mine >= 0) & ~locked[np.maximum(mine, 0)] & ~tall[np.maximum(mine, 0)] & ~drop & ~fl
    scrap &= ~sheet & ~drop & ~fl
    keep = ~drop & ~scrap & ~sheet & ~fl
    said["floating"] = int(fl.sum()); said["floating_stacks"] = int(floaty.sum())
    said["gone"] = (Fp[drop | fl], Fc[drop | fl])
    # the sheets' points moved to the plane, one kept a `sub` square of a stack
    ish = np.flatnonzero(sheet)
    sI = mine[ish]
    ynew = co[sI, 0] + co[sI, 1] * (Fp[ish, 0] - x0[sI]) + co[sI, 2] * (Fp[ish, 2] - z0[sI])
    # HOW MUCH OF IT IS LAYERS (a stack's thickness bottom to top holds the ground's own slope across a 2.4 in column and
    # the boxes' own size: one clean sheet reads an inch or more; so, each stack's points measured from the plane
    # fitted there, the span of what is left: one sheet reads next to nothing, two layers read the gap between them)
    said["off_plane_in"] = [0, 0, 0]; said["layered"] = 0.0
    if len(ish):
        res_ = Fp[ish, 1] - ynew
        o3 = np.argsort(sI, kind="stable"); s3, r3 = sI[o3], res_[o3]
        st3 = np.flatnonzero(np.r_[True, s3[1:] != s3[:-1]])
        cnt3 = np.diff(np.r_[st3, len(s3)])
        span = (np.maximum.reduceat(r3, st3) - np.minimum.reduceat(r3, st3))[cnt3 >= 3]
        if len(span):
            said["off_plane_in"] = [round(float(np.percentile(span, p_)) * 39.37, 1) for p_ in (50, 80, 95)]
            said["layered"] = round(float((span > 0.05).mean()), 3)
            # WHAT THE LAYERS ARE MADE OF: the same span over only the points with a weight of 1 or more (what the
            # locked twin's own fuse asked of a surface), and over only those of 0.6 or more; and, of each stack's
            # whole weight, the share that lies within an inch of its heaviest height (one sheet: nearly all).
            w3 = Fseen[ish][o3]
            for nm_, lim_ in (("w10", 1.0), ("w06", 0.6)):
                hv = w3 >= lim_
                r_hi = np.where(hv, r3, -np.inf); r_lo = np.where(hv, r3, np.inf)
                n_h = np.add.reduceat(hv.astype(np.int64), st3)
                sp_ = (np.maximum.reduceat(r_hi, st3) - np.minimum.reduceat(r_lo, st3))[n_h >= 3]
                said[nm_] = [int((n_h >= 3).sum())] + ([round(float(np.percentile(sp_, p_)) * 39.37, 1) for p_ in (50, 80, 95)] + [round(float((sp_ > 0.05).mean()), 3)] if len(sp_) >= 20 else [0, 0, 0, 0])
            # (the heaviest height: each stack's points in half-inch steps of height off the plane, the step and the two beside it that hold most weight)
            bn = np.clip(np.floor((r3 + 0.30) / 0.0127).astype(np.int64), 0, 47)
            sidx = np.repeat(np.arange(len(st3)), cnt3)
            Hh = np.zeros((len(st3), 48)); np.add.at(Hh, (sidx, bn), w3)
            Hw = Hh.copy(); Hw[:, 1:] += Hh[:, :-1]; Hw[:, :-1] += Hh[:, 1:]
            shr = (Hw.max(1) / np.maximum(Hh.sum(1), 1e-9))[cnt3 >= 3]
            said["one_height_share"] = [round(float(np.percentile(shr, p_)), 2) for p_ in (20, 50, 80)]
            if "bridged" in extras:          # the same, apart: stacks drawn mostly by frames whose camera the app's motion carried, and the rest
                br3 = (np.add.reduceat(np.asarray(extras["bridged"], np.float64)[ish][o3], st3) / cnt3)[cnt3 >= 3] >= 50
                for nm_, m_ in (("carried", br3), ("not_carried", ~br3)):
                    said[nm_] = [int(m_.sum())] + ([round(float(np.percentile(span[m_], p_)) * 39.37, 1) for p_ in (50, 80, 95)] + [round(float((span[m_] > 0.05).mean()), 3)] if m_.sum() >= 20 else [0, 0, 0, 0])
    thick = (ymax - ymin)[~locked & ~tall & (S["1"] > 0)]
    said["tall_stacks"] = int((tall & (S["1"] > 0)).sum()); said["tall_points"] = int(((mine >= 0) & tall[np.maximum(mine, 0)]).sum())
    qs = np.floor(Fp[ish][:, [0, 2]] / sub).astype(np.int64); qs -= qs.min(0) if len(qs) else 0
    key = (sI * (1 << 20) + qs[:, 0]) * (1 << 20) + qs[:, 1] if len(ish) else np.zeros(0, np.int64)
    ws = Fseen[ish]
    o2 = np.lexsort((-ws, key))
    key, ish, ynew, ws = key[o2], ish[o2], ynew[o2], ws[o2]
    first = np.r_[True, key[1:] != key[:-1]] if len(key) else np.zeros(0, bool)
    g = np.flatnonzero(first)
    P2 = Fp[ish[g]].copy()
    if len(g):
        P2[:, 1] = np.add.reduceat(ynew * ws, g) / np.maximum(np.add.reduceat(ws, g), 1e-9)
    seen2 = np.add.reduceat(ws, g) if len(g) else np.zeros(0)
    ex2 = {}
    for name, v in extras.items():
        vv = np.asarray(v)[ish]
        if name == "frames":
            ex2[name] = np.minimum(np.add.reduceat(vv.astype(np.float64), g), 255.0) if len(g) else np.zeros(0)
        elif name in ("passes", "spread"):
            ex2[name] = np.maximum.reduceat(vv.astype(np.float64), g) if len(g) else np.zeros(0)
        else:
            ex2[name] = vv[g].astype(np.float64)
    ik = np.flatnonzero(keep)
    said.update(lying=int(lyF.sum()), on_locked=int(drop.sum()), scraps=int(scrap.sum()), sheets_from=int(sheet.sum()), sheets_to=int(len(g)), kept_as_they_were=int(len(ik)),
                thick_in=[round(float(np.percentile(thick, p_)) * 39.37, 1) for p_ in (50, 80, 95)] if len(thick) else [0, 0, 0],
                stacks=int((~locked & ~tall & (S["1"] > 0)).sum()), locked_lying=int(lyL.sum()), of_locked=int(len(L)))
    return (np.concatenate([Fp[ik], P2]), np.concatenate([Fseen[ik], seen2]), np.concatenate([Fc[ik], Fc[ish[g]]]) if len(g) else Fc[ik],
            {name: np.concatenate([np.asarray(v)[ik].astype(np.float64), ex2[name]]) for name, v in extras.items()},
            np.concatenate([np.zeros(len(ik), bool), np.ones(len(g), bool)]), said)


def good_look(frames, passes, spread=None):
    """A VERY GOOD LOOK (the owner, 2026-12-21, of what lets a new walk put a surface before one the locked walk saw
    well, or write over it; first "maybe 4 matched looks", then: "maybe that should be 2 passes, and some number of
    frames... Because 4 passes is a really high bar to clear. So maybe it needs a mix of viewing angles on one pass
    (as in, walk past, then look backwards again at it. Which I did quite a few times), 2 passes, and a certain frame
    count. So basically several weak signals, one or 2 really strong signals, or some blend of the two."). Three
    signals a point, added up, and 1.5 asked:
      - PASSES (frames more than 30 s apart): a second pass 1.0, a third 0.5 more;
      - THE SPREAD OF THE ANGLES it was seen from: nothing under 15 deg, 0.75 at 50 deg and over (a look back);
      - FRAMES that drew it: 0.75 at 24 and over, in proportion under.
    So: two passes and 16 frames; two passes and a spread of 40 deg; one pass with a look back and 24 frames; three
    passes. Not one pass straight by, however many frames. The numbers are first guesses, to be set by the owner's
    look. frames, passes, spread (deg; None: not known, counted as 0) (n,). -> (n,) bool, and good_look.score."""
    fr, pa = np.asarray(frames, np.float64), np.asarray(passes, np.float64)
    sp = np.zeros(len(fr)) if spread is None else np.asarray(spread, np.float64)
    sc = 1.0 * (pa >= 2) + 0.5 * (pa >= 3) + 0.75 * np.clip((sp - 15.0) / 35.0, 0, 1) + 0.75 * np.clip(fr / 24.0, 0, 1)
    good_look.score = sc
    return sc >= 1.5


def fill_bars(Fp, Fseen, L, Fc=None, near=0.3, tree=1.0, bars=(3.0, 1.0, 0.5), least=300, looks=None, fair=0.6, small=40, sure=None, far=2.0, far_least=100, take_before=False):
    """WHICH OF THE POINTS ANOTHER WALK WOULD ADD ARE TAKEN, BY WHAT STANDS THERE (docs/SCAN-PLAN.md 212; the owner,
    2026-12-21: "a higher bar for number of new points seen in different frames for areas that were seen well... But
    still keep the bar lower for trees, but match shapes that were previously seen"). Fp (n,3) the new points, Fseen
    (n,) the weight of frames that called each a surface, Fc (n,3) their colours; L (m,3) the locked points.
      - within `near` of a locked point that lies on a FLAT surface (a wall, the ground, a roof): the HIGH bar,
        `bars[0]` (a little wrongness there is a second layer on a good wall);
      - within `tree` (3 ft) of a locked point that does NOT (a trunk, a limb, brush, a piece of canopy): the LOW bar,
        `bars[2]`, and nothing more is asked. THE OWNER, 2026-12-21, of the first rule (a new tree point had to
        join a locked shape): "The existing views of trees could only be described as scattershots. Trunks are
        relatively solid, but the canopy is basically just floating pieces (none of which connect to the trunks,
        but some do connect to each other). So basically, we have mostly only floating tree pieces and we need
        more floating tree pieces to hopefully make whole trees... Or atleast get a better vague view of trees
        with more accumulated floating pieces." So a new piece need only stand among the pieces seen before;
      - farther from everything: the usual bar, `bars[1]`, and only as part of a piece of `least` points or more. (A
        small piece that merely reaches a locked WALL is not taken for that: the owner's look found "floating noise
        that hangs off the wall".)
      - and nothing the colour of a clear sky (blue well over red and green, and bright): "Some of it is blue, so
        presumably sky noise".
      - `looks` ({"frames", "passes", "spread", "marked"} a point, from the fusing): a point drawn mostly from cells
        BEFORE A SURFACE THE LOCKED WALK SAW WELL and not standing 2 ft clear of it (`marked` 50 or more of 100) is
        kind 3, and is taken only on a very good look (good_look), whatever else stands there: a deck's boards
        before a wall, yes; a second copy of the wall drawn by one stretch of frames, no.
      - THE BARS WERE BARS OF DISTANCE (2026-12-22, the owner's look at the second capture's filling: "there's a lot
        more that should've been seen. And the 'taken out by bars' is a very mixed bag, it removes some stuff
        correctly, but also removes a ton of good detail. There was also quite a bit of stuff, especially in new
        areas and trees, that I'm certain should've gotten really good looks but are soarse or totally absent...
        P.s. perhaps distance requirements are too strict."). They were: the weight asked for is a sum of one over
        each frame's distance in metres, so a limb 30 ft off needed ten frames for the weight two frames give a
        wall 6 ft off, and of 2,222,727 points in the open 808,875 were taken. With `looks`, a point passes its
        bar by its weight OR by its look, which no distance is in (good_look's sum of passes, angles and frames):
        `fair` (0.6: two passes; or 20 frames; or angles 43 deg apart; or some of each) where the usual or the
        low bar is asked, a very good look (1.5) where the high one is. And a piece in the open too small to be
        taken (`least`) is taken all the same where it is `small` points or more and the point's look is 1.0 or
        better: "we need more floating tree pieces". All first guesses.
      - WHERE THE LOCKED WALK SAW NOTHING (2026-12-22, the owner, of the part of the lot only the second capture
        walked: "everything in every layer covering that area looks good", the layer taken out by the bars
        included; "it also still includes a lot of stuff, especially most of that new area"): a point over `far`
        m from every locked point has nothing locked to be a second copy of, and is taken whatever its weight or
        look, as part of a piece of `far_least` points or more (what floats alone the owner can rub out: "I can
        really only erase things that are isolated floating chunks").
      - `sure` (a yes or no a point): the points of a sheet that lies down drawn as one (one_ground): they pass
        their bar as they are, in pieces of `far_least` or more.
    -> (take (n,) bool, kind (n,) 0 by a flat locked surface / 1 among shapes that are not flat / 2 in the open /
    3 before a surface seen well). fill_bars.sheets: the locked points gathered one a 4 in box, and which lie on a
    flat sheet."""
    from scipy.spatial import cKDTree
    n = len(Fp)
    fill_bars.sheets = None
    if not n or not len(L):
        return np.zeros(n, bool), np.full(n, 2, np.int8)
    # FLAT: the locked points gathered one a 4 in box, and round each its 32 nearest (about a foot each way on a
    # sheet): a sheet if they lie within an inch and a half of one plane AND spread 3 in or more both ways along it.
    # (Tried first, off_plane's boxes: a trunk a foot through is flat a patch at a time, in 1 ft boxes and in 2 ft
    # ones cut across it, and a limb off it was held to the wall's bar.)
    q = np.floor(L / 0.1).astype(np.int64)
    _, first = np.unique(q, axis=0, return_index=True)
    Lc = L[first]
    k = min(32, len(Lc))
    _, nbi = cKDTree(Lc).query(Lc, k=k, workers=-1)
    X = Lc[nbi] - Lc[nbi].mean(1, keepdims=True)
    ev, Vv = np.linalg.eigh(np.einsum("nki,nkj->nij", X, X) / k)
    flatC = (np.sqrt(np.maximum(ev[:, 0], 0)) < 0.035) & (np.sqrt(np.maximum(ev[:, 1], 0)) >= 0.08)        # (0.08: a sheet's own edge spreads 4 in the short way)
    fill_bars.sheets = (Lc, flatC)
    if flatC.any():
        dF, iF = cKDTree(Lc[flatC]).query(Fp, k=1, workers=-1)
        nF, cF = Vv[flatC][iF][:, :, 0], Lc[nbi[flatC][iF]].mean(1)
        perp = np.abs(np.einsum("ij,ij->i", Fp - cF, nF))                 # how far off the locked sheet's own plane
        along = np.sqrt(np.maximum(0.0, dF ** 2 - perp ** 2))
        wall = np.abs(nF[:, 1]) < 0.25                                    # the sheet stands upright (y is up)
    else:
        dF = np.full(n, np.inf); perp = along = np.zeros(n); wall = np.zeros(n, bool)
    dT = cKDTree(Lc[~flatC]).query(Fp, k=1, workers=-1)[0] if (~flatC).any() else np.full(n, np.inf)
    kind = np.where(dF < near, 0, np.where(dT < tree, 1, 2)).astype(np.int8)
    # BY A FLAT LOCKED SURFACE: IN ITS PLANE (within 2.4 in of it: a hole in a wall, ground between two seen strips)
    # the usual bar; OFF its plane the high one. (2026-12-21, the owner's look at the second filling: "too much was
    # taken out... There's very little good fill remaining". At the high bar for everything by a flat surface, 2,382
    # of 16,915 such points were taken, and the holes in walls are exactly those. A second layer on a good wall is
    # now kept out before this, where the frames may add (video_dense_modal.fill_frames), and here by being off
    # the plane.)
    inplane = (kind == 0) & (perp < 0.06)
    bar = np.array([bars[0], bars[2], bars[1]])[kind]                      # by kind: flat, among shapes not flat, the open
    bar[inplane] = bars[1]
    ok = Fseen >= bar
    by_weight = int(ok.sum())
    dAny = cKDTree(Lc).query(Fp, k=1, distance_upper_bound=far, workers=-1)[0]
    alone = ~np.isfinite(dAny)
    sure_ = np.asarray(sure, bool) if sure is not None and len(sure) == n else np.zeros(n, bool)
    ok |= alone | sure_
    sc_ = None
    if looks is not None and all(k_ in looks and len(looks[k_]) == n for k_ in ("frames", "passes", "spread")):
        good_look(looks["frames"], looks["passes"], looks["spread"])
        sc_ = good_look.score
        ok |= sc_ >= np.where(bar >= bars[0], 1.5, fair)
    if Fc is not None and len(Fc) == n:
        c = Fc.astype(np.int32)
        ok &= ~((c[:, 2] > c[:, 0] + 25) & (c[:, 2] > c[:, 1] + 8) & (c[:, 2] > 120))
    # (TRIED AND TAKEN OUT, 2026-12-21: "a wall carried on must stay in the wall's plane", a new point 4 to 17 degrees
    # off a locked upright sheet not taken. It did not take the leaning piece it was written for, and the owner: "I
    # would urge caution regarding the the strict angle rule, one of these buildings does have a legitimate angled
    # section of wall that's only got a very slight angle. Strict rules like that can create lots of edge case
    # problems.")
    leaning = np.zeros(n, bool)
    lab = pieces(Fp[ok])
    size = np.bincount(lab) if len(lab) else np.zeros(0, int)
    joined = np.zeros(len(size), bool)
    if len(lab):
        np.logical_or.at(joined, lab, (inplane | (kind == 1))[ok])          # a piece that carries on a locked sheet in its plane, or stands among tree pieces
    take = np.zeros(n, bool)
    take[np.flatnonzero(ok)] = ((kind[ok] != 2) & ~sure_[ok]) | (size[lab] >= least) | joined[lab] | ((alone | sure_)[ok] & (size[lab] >= far_least)) | ((size[lab] >= small) & (sc_[ok] >= 1.0) if sc_ is not None else False) if len(lab) else False
    fill_bars.said = {"in_plane": int(inplane.sum()), "leaning": int(leaning.sum()), "by_weight": by_weight, "by_weight_or_look": int(ok.sum()), "alone": int(alone.sum()), "alone_taken": int((alone & take).sum()), "sure": int(sure_.sum()), "sure_taken": int((sure_ & take).sum()),
                      "open_small": int((ok & (kind == 2) & ~take).sum()), "open_under": int((~ok & (kind == 2)).sum())}
    if looks is not None and all(k_ in looks and len(looks[k_]) == n for k_ in ("frames", "passes", "spread", "marked")):
        mk = np.asarray(looks["marked"]) >= 50
        gl = good_look(looks["frames"], looks["passes"], looks["spread"])
        notsky = np.ones(n, bool)
        if Fc is not None and len(Fc) == n:
            c = Fc.astype(np.int32)
            notsky = ~((c[:, 2] > c[:, 0] + 25) & (c[:, 2] > c[:, 1] + 8) & (c[:, 2] > 120))
        kind = np.where(mk, 3, kind).astype(np.int8)
        # (`take_before` OFF, 2026-12-22: what stands a little before a surface the locked walk saw well was taken on a very
        # good look, for a deck's boards before a wall. The owner, of the boards: "No significant change... which is
        # fine"; of what was seen already: "phantoms/noise on buildings and trees", "the new ground seems to have done
        # poorly in areas that were already well seen". At the owner's tape points the other walk's points lay 1 to
        # 4.5 in off well-seen locked surfaces, by the hundred. So where the locked walk saw a thing well, another
        # walk adds nothing just before it; the points are in the layer taken out, to be looked at.)
        take = np.where(mk, gl & notsky & (Fseen >= bars[1]) & bool(take_before), take)
        fill_bars.said.update(before=int(mk.sum()), before_taken=int((mk & take).sum()))
    return take, kind


def floating(P, cell=0.15, least=4000):
    """PIECES THAT TOUCH NOTHING (the owner, 2026-12-20: two small planes by a tree, "fully floating, not even
    touching the tree"). The points are gathered into `cell` m boxes; boxes that touch (corners count) are one piece.
    The largest piece is the yard: the ground joins what stands on it. Any other piece of fewer than `least` points
    hangs in the air by itself. A real thing seen with no ground under it (a far roof) is a piece too, which is why
    the pieces are shown as a layer of their own and not thrown away. -> (n,) bool, True = of a floating piece."""
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    if len(P) < 100:
        return np.zeros(len(P), bool)
    q = np.floor(P / cell).astype(np.int64)
    u, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    pr = cKDTree(u.astype(np.float64)).query_pairs(1.75, output_type="ndarray")
    g = coo_matrix((np.ones(len(pr), np.int8), (pr[:, 0], pr[:, 1])), shape=(len(u), len(u)))
    _, lab = connected_components(g, directed=False)
    size = np.bincount(lab[inv])
    return (size[lab[inv]] < least) & (lab[inv] != int(size.argmax()))


def write_view(path, hdr, layers):
    """'RFV1', the header's length, the header (JSON), then every layer's points in the header's order: Int16 x, y, z
    in cm from the header's middle (y up), then Uint8 r, g, b and one more byte (a layer says what it is); each part on
    a 4-byte boundary; the whole file zipped. layers: [(name, kind, say, xyz (n,3) m, rgb (n,3), extra (n,) | None)]."""
    allp = np.concatenate([l[3] for l in layers if len(l[3])]) if any(len(l[3]) for l in layers) else np.zeros((1, 3))
    mid = np.round(np.median(allp, 0), 2)
    pos, col, L = [], [], []
    for name, kind, say, xyz, rgb, extra in layers:
        c = np.round((xyz - mid) * 100)
        keep = (np.abs(c) < 32767).all(1) if len(c) else np.zeros(0, bool)
        pos.append(c[keep].astype("<i2"))
        e = (extra[keep] if extra is not None else np.zeros(int(keep.sum()))).astype(np.uint8)
        col.append(np.concatenate([rgb[keep].astype(np.uint8), e[:, None]], 1) if len(c) else np.zeros((0, 4), np.uint8))
        L.append({"name": name, "kind": kind, "say": say, "n": int(keep.sum())})
    h = dict(hdr, v=1, middle=[float(x) for x in mid], layers=L, n=int(sum(l["n"] for l in L)))
    hb = json.dumps(h).encode()
    pad = lambda b: b + b"\0" * ((4 - len(b) % 4) % 4)
    body = pad(b"RFV1" + struct.pack("<I", len(hb)) + hb) + pad(np.concatenate(pos).tobytes()) + pad(np.concatenate(col).tobytes())
    with gzip.open(path, "wb", compresslevel=6) as f:
        f.write(body)
    return h


# ------------------------------------------------------------------ the tasks

def do_probe(mp4):
    P = probe(mp4)
    print(f"  THE RECORDING: {P['bytes'] / 1e6:.0f} MB, {P['seconds'] / 60:.1f} minutes; pictures in {len(P['video'])} stream(s); other streams: {P['other'] or 'none'}.")
    for v in P["video"]:
        print(f"    stream {v['index']}: {v['codec']} {v['w']} x {v['h']}, {v['fps']:.1f} frames a second, {v['frames']:,} frames, {v['seconds'] / 60:.1f} min, turned {v['rotation']} degrees, begins at {v['start']:.2f} s.")
    return P


def do_sfm(frames_dir, work, overlap=12, vocab=None, feats=4096, focal=0.0, size=(640, 480)):
    """COLMAP on this machine's processor: one camera for every frame, neighbours in time matched and places come back
    to matched too (a vocabulary of picture words finds them), every camera solved together. The option names differ
    between COLMAP's versions, so they are read from its own help."""
    os.makedirs(work, exist_ok=True)
    db, sp = os.path.join(work, "db.db"), os.path.join(work, "sparse")
    os.makedirs(sp, exist_ok=True)
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    logf = os.path.join(work, "colmap.log")

    def run(a):
        with open(logf, "ab") as f:
            r = subprocess.run(["colmap"] + a, env=env, stdout=f, stderr=subprocess.STDOUT)
        if r.returncode != 0:
            tail = subprocess.run(["tail", "-n", "8", logf], capture_output=True, text=True).stdout
            raise RuntimeError(f"colmap {a[0]} failed: " + re.sub(r"f\d{6}\.jpg", "a frame", tail)[-900:])

    helped = lambda c: (lambda r: (r.stdout or "") + (r.stderr or ""))(subprocess.run(["colmap", c, "-h"], capture_output=True, text=True, env=env))
    gx = "--FeatureExtraction.use_gpu" if "FeatureExtraction.use_gpu" in helped("feature_extractor") else "--SiftExtraction.use_gpu"
    gm = "--FeatureMatching.use_gpu" if "FeatureMatching.use_gpu" in helped("sequential_matcher") else "--SiftMatching.use_gpu"
    # THE CAMERA: one for every frame; with the phone's own focal length to start from, a simple lens (one number for
    # its bend) is steadier than eight numbers found from nothing
    cam = ["--ImageReader.camera_model", "SIMPLE_RADIAL", "--ImageReader.camera_params", f"{focal},{size[0] / 2},{size[1] / 2},0"] if focal > 0 else ["--ImageReader.camera_model", "OPENCV"]
    run(["feature_extractor", "--database_path", db, "--image_path", frames_dir, "--ImageReader.single_camera", "1"] + cam + [gx, "0", "--SiftExtraction.max_num_features", str(feats)])
    base = ["sequential_matcher", "--database_path", db, gm, "0", "--SequentialMatching.overlap", str(overlap), "--SequentialMatching.quadratic_overlap", "1"]
    loop = ["--SequentialMatching.loop_detection", "1", "--SequentialMatching.loop_detection_period", "5", "--SequentialMatching.loop_detection_num_images", "30"]
    tied = None
    for how, extra in (("its own vocabulary", []), ("the older vocabulary file", ["--SequentialMatching.vocab_tree_path", vocab] if vocab and os.path.exists(vocab) else None), (None, [])):
        if extra is None:
            continue
        try:
            run(base + (loop + extra if how else []))
            tied = how
            break
        except RuntimeError as e:
            print(f"  (matching with {how or 'no vocabulary'}: {str(e)[:160]})")
    print("  Places come back to: " + (f"tied by {tied}." if tied else "NOT TIED (neighbours in time only)."))
    run(["mapper", "--database_path", db, "--image_path", frames_dir, "--output_path", sp, "--Mapper.multiple_models", "0"])
    best, bn = None, -1
    for d in sorted(os.listdir(sp)):
        f = os.path.join(sp, d, "images.bin")
        if os.path.exists(f) and os.path.getsize(f) > bn:
            best, bn = os.path.join(sp, d), os.path.getsize(f)
    if best is None:
        raise SystemExit("COLMAP solved nothing")
    txt = os.path.join(work, "model")
    os.makedirs(txt, exist_ok=True)
    run(["model_converter", "--input_path", best, "--output_path", txt, "--output_type", "TXT"])
    print(f"  COLMAP: {len(os.listdir(sp))} piece(s) solved; the largest kept.")
    return txt


def do_align(model, twin, out, fps, dense=None, name="colmap", walk="", dense_in_walk=False, dense_say=None, own=True, cameras="video", erased=None, fill=None, over=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import trunks as TR
    os.makedirs(out, exist_ok=True)
    cams, xyz, rgb, err, seen = read_model(model)
    tr = read_track_full(twin)
    print(f"  THE VIDEO SOLVED TOGETHER: {len(cams):,} frames given a camera; {len(xyz):,} points, {int(((err <= 1.5) & (seen >= 3)).sum()):,} of them seen in 3 frames or more and within 1.5 px. The app's track: {len(tr):,} poses over {(tr[-1, 0] - tr[0, 0]) / 60 if len(tr) else 0:.1f} min.")
    op = own_path(cams)
    if op is not None:
        print(f"  THE SOLVE AGAINST ITSELF (one frame to the next, {len(op[0]):,} pairs; the app's track not asked): a step more than 5 times the middle step {100 * (op[0] > 5).mean():.1f}% of them, the longest {op[0].max():.0f} times; "
              f"the turn {pct(op[1], 50):.1f} degrees in the middle, {pct(op[1], 95):.1f} on 95%, more than 30 degrees {100 * (op[1] > 30).mean():.1f}%.")
    if len(cams) < 30 or len(tr) < 30:
        print("  Too little to lay the two together.")
        return 1
    # THE FRAMES' RATE MUST BE THE ONE THEY WERE CUT AT (2026-12-17: the 5-a-second clip laid on its walk at 4 gave a
    # fit 18 in off and a page nobody should have seen). The frames cannot run longer than the walk they were filmed on
    # (own; laid on ANOTHER walk, a replay that stopped half way, they may).
    span_v, span_w = (cams[-1][0] - cams[0][0]) / fps, float(tr[-1, 0] - tr[0, 0])
    if own and span_v > 1.12 * span_w + 5.0:
        print(f"  THE FRAME RATE GIVEN ({fps:g} a second) IS NOT THE FRAMES': at that rate they run {span_v:.0f} s and the walk ran {span_w:.0f} s. Nothing laid together.")
        return 1
    Cmp = compare(cams, fps, tr)
    if Cmp is None:
        print("  The two paths could not be laid together (the clocks' offset not found).")
        return 1
    # THE FRAMES THE SOLVE PUT SOMEWHERE ELSE (2026-12-19: the first whole capture-only walk, 4,656 frames in one
    # piece, had five moments of a 9-13 ft step in a quarter second). Found from the video's own path alone; they are
    # left out of poses.json, so no depth is drawn from them. The app's camera is asked only as a second witness of
    # each break (did the gap between the two cameras change across it?), and decides nothing.
    idx_all = np.array([c[0] for c in cams])
    tie = None
    try:                 # how each frame is tied to other passes of the walk (the solve's own model; video_ref_modal.ties)
        tz = np.load(os.path.join(model, "ties.npz"))
        share = dict(zip(tz["idx"].tolist(), (tz["far"] / np.maximum(1, tz["n"])).tolist()))
        if all(int(i) in share for i in idx_all):
            tie = np.array([share[int(i)] for i in idx_all])
            print(f"  HOW THE FRAMES ARE TIED TO OTHER PASSES (of the solved points a frame sees, the share also seen by a frame more than 30 s away): {100 * pct(tie, 50):.0f}% in the middle; the least tied tenth of the frames under {100 * pct(tie, 10):.0f}%, the most tied tenth over {100 * pct(tie, 90):.0f}%.")
    except Exception as e:
        print(f"  (how the frames are tied to other passes was not read: {type(e).__name__})")
    was = None
    try:                 # a solve mended from another: the frames that one's path had shown as misplaced (video_ref_modal.mend)
        was = {int(x) for x in json.load(open(os.path.join(model, "mended.json")))}
        print(f"  THIS SOLVE WAS MENDED from another: {len(was):,} frames that one's own path showed as misplaced were taken out and placed again.")
    except Exception:
        pass
    gone, left, tears, holes = path_breaks(idx_all, Cmp["Cw"], before=was)
    # THE APP'S OWN POSE OF EVERY FRAME OF A WALK PLACED INTO ANOTHER SOLVE (the owner, 2026-12-22: where the video
    # solver fails, "we should find way to use the best info from arcore"): for every frame the recording holds,
    # placed or not, where the app had the camera and how it was turned at that frame's moment, in the app's own
    # session frame, the turn given in the VIDEO'S camera axes (the one fixed turn between the screen's pose and
    # the camera's, found above). The filling carries frames across the solver's bad stretches with them, between
    # frames it has reason to believe (video_dense_modal.bridge_by_app). No coordinates: metres from the walk's start.
    if getattr(read_model, "only_new", False) and len(tr) > 10:
        try:
            n_all = int((tr[-1, 0] - tr[0, 0]) * fps) + 40
            ia_ = np.arange(1, n_all + 1)
            Pa_, Aa_, oka_ = track_at(tr, (ia_ - 1) / fps + Cmp["F"]["delta"])
            Ra_ = np.einsum("nij,jk->nik", Aa_, Cmp["K"])
            with open(os.path.join(out, "app-poses.json"), "w") as f:
                json.dump({"fps": fps, "frames": {f"new/f{int(i):06d}.jpg": [round(float(v), 5) for v in Pa_[k]] + [round(float(v), 6) for v in Ra_[k].ravel()] for k, i in enumerate(ia_) if oka_[k]}}, f)
            print(f"  THE APP'S OWN POSES OF THE WALK'S FRAMES, for a bridge across the solver's bad stretches: {int(oka_.sum()):,} frames ({len(cams):,} of them given a camera by the solver); the pointing of the two agrees to {pct(Cmp['num']['rot'], 50):.1f} deg in the middle after the one fixed turn, {pct(Cmp['num']['rot'], 90):.1f} on nine in ten.")
        except Exception as e:
            print(f"  (the app's own poses not written: {type(e).__name__}: {str(e)[:160]})")
    try:                 # where the holes are (the video's own clock), for a bridge across them
        g_ = np.diff(idx_all)
        hs_ = [(idx_all[i] / fps, (g_[i] - 1) / fps) for i in np.flatnonzero(g_ > 3)]
        if hs_:
            ln_ = np.array([h[1] for h in hs_])
            print(f"  THE HOLES IN THE SOLVE (frames in a row given no camera{', of the walk placed' if getattr(read_model, 'only_new', False) else ''}): {len(hs_)}, {ln_.sum():.0f} s in all; under 2 s {int((ln_ < 2).sum())}, 2 to 5 s {int(((ln_ >= 2) & (ln_ < 5)).sum())}, 5 to 10 s {int(((ln_ >= 5) & (ln_ < 10)).sum())}, 10 to 20 s {int(((ln_ >= 10) & (ln_ < 20)).sum())}, longer {int((ln_ >= 20).sum())}. "
                  "The longest (at, seconds): " + "; ".join(f"{int(t_ // 60)}:{int(t_ % 60):02d} {l_:.1f}" for t_, l_ in sorted(hs_, key=lambda h: -h[1])[:25]) + ".")
    except Exception as e:
        print(f"  (the holes not said: {type(e).__name__})")
    try:
        ft_, D = Cmp["ft"], Cmp["Cw"] - Cmp["P"]
        when = lambda i: f"{int(ft_[i] // 60)}:{int(ft_[i] % 60):02d}"
        tied = (lambda a, b: f", tied {100 * float(np.median(tie[a:b + 1])):.0f}%") if tie is not None else (lambda a, b: "")

        def witness(a, b):       # how far this stretch's (video - app) sits from that of the kept frames round it
            s_ = np.zeros(len(ft_), bool); s_[a:b + 1] = True; s_ &= Cmp["ok"]
            for w in (30, 120, 1e9):
                o = Cmp["ok"] & ~gone & ~s_ & (ft_ >= ft_[a] - w) & (ft_ <= ft_[b] + w)
                if o.sum() >= 8:
                    break
            return float(np.linalg.norm(np.median(D[s_], axis=0) - np.median(D[o], axis=0))) if s_.sum() >= 1 and o.sum() >= 8 else float("nan")

        def which_way(a, b):     # the same as an arrow, in the walk's own axes (ft): stretches moved by ONE thing show one arrow
            s_ = np.zeros(len(ft_), bool); s_[a:b + 1] = True; s_ &= Cmp["ok"]
            for w in (30, 120, 1e9):
                o = Cmp["ok"] & ~gone & ~s_ & (ft_ >= ft_[a] - w) & (ft_ <= ft_[b] + w)
                if o.sum() >= 8:
                    break
            if s_.sum() < 1 or o.sum() < 8:
                return ""
            v = (np.median(D[s_], axis=0) - np.median(D[o], axis=0)) * FT
            return f" [{v[0]:+.1f}, {v[1]:+.1f}, {v[2]:+.1f}]"
        head = "  WHERE THE VIDEO'S OWN PATH BREAKS (two frames a quarter second apart over 3.3 ft and 5 times the middle step apart; the app's track not asked): "
        if not left and not tears:
            print(head + f"nowhere. Holes of 3 frames or more that the solve could not place: {holes}.")
        else:
            print(head + f"{len(left)} stretch(es), {int(gone.sum()):,} frames in all, are taken as put somewhere else and LEFT OUT of the cameras a depth is drawn from; {len(tears)} of them at a break nothing bounds (a minute either side). Holes of 3 frames or more that the solve could not place: {holes}.")
            if left:
                print("    Left out (from-to, frames, how it was told, the jump; then, by the app's camera as a second witness that decides nothing, how far the stretch sits from the kept path round it): "
                      + "; ".join(f"{when(a)}-{when(b)} {b - a + 1} fr, {how}, {m * FT:.1f} ft, {witness(a, b) * FT:.1f} ft{which_way(a, b)}{tied(a, b)}" for a, b, how, m in left[:40]) + ".")
                # the minute either side of a break nothing bounds, ten seconds at a time (which part of it is the one off, and which way)
                for a, b, how, m in left:
                    if how.startswith("a minute"):
                        bits = []
                        for t0 in np.arange(ft_[a], ft_[b], 10.0):
                            q = np.flatnonzero((ft_ >= t0) & (ft_ < t0 + 10) & (np.arange(len(ft_)) >= a) & (np.arange(len(ft_)) <= b))
                            if len(q) >= 5:
                                bits.append(f"{int(t0 // 60)}:{int(t0 % 60):02d} {witness(q[0], q[-1]) * FT:.1f}{which_way(q[0], q[-1])}")
                        print("      That minute either side, ten seconds at a time (ft from the kept path, and the arrow): " + "; ".join(bits) + ".")
            if tears:
                def across(i):
                    a = Cmp["ok"] & ~gone & (ft_ >= ft_[i] - 5) & (ft_ <= ft_[i]); b = Cmp["ok"] & ~gone & (ft_ > ft_[i]) & (ft_ <= ft_[i] + 5)
                    return float(np.linalg.norm(np.median(D[b], axis=0) - np.median(D[a], axis=0))) if a.sum() >= 3 and b.sum() >= 3 else float("nan")
                print("    Breaks nothing bounds (at, the jump; then, by the app's camera, how far the gap between the two cameras moves across it): " + "; ".join(f"{when(i)} {m * FT:.1f} ft, {across(i) * FT:.1f} ft" + (f", tied {100 * float(np.median(tie[max(0, i - 19):i + 1])):.0f}% before and {100 * float(np.median(tie[i + 1:i + 21])):.0f}% after" if tie is not None else "") for i, m in tears[:40]) + ".")
            # the kept path, a minute at a time, where the app's camera says it sits far from the path round it: what the rule did not catch
            far = []
            kept = Cmp["ok"] & ~gone
            for t0 in np.arange(ft_[0], ft_[-1], 10.0):
                s_ = kept & (ft_ >= t0) & (ft_ < t0 + 10)
                o = kept & ~s_ & (ft_ >= t0 - 60) & (ft_ < t0 + 70)
                if s_.sum() >= 5 and o.sum() >= 20:
                    w = float(np.linalg.norm(np.median(D[s_], axis=0) - np.median(D[o], axis=0)))
                    if w > 0.9:
                        far.append(f"{int(t0 // 60)}:{int(t0 % 60):02d} {w * FT:.1f} ft" + (f" (tied {100 * float(np.median(tie[s_])):.0f}%)" if tie is not None else ""))
            print("    Of the kept path, ten seconds at a time, by the app's camera (a second witness; over 3 ft from the minute either side): " + ("; ".join(far[:40]) if far else "none") + ".")
        # WHERE THE TWO PATHS SIT APART (the owner, 2026-12-20: "most of the time they're a couple inches apart...
        # there's one set, by that remaining phantom wall, where they're atleast a foot apart"): half a minute at
        # a time, the middle distance between the two cameras after the one fit, and how those frames are tied
        kept = Cmp["ok"] & ~gone
        dn = np.linalg.norm(D, axis=1)
        row = []
        for t0 in np.arange(ft_[0], ft_[-1], 30.0):
            s_ = kept & (ft_ >= t0) & (ft_ < t0 + 30)
            if s_.sum() >= 10:
                row.append(f"{int(t0 // 60)}:{int(t0 % 60):02d} {float(np.median(dn[s_])) * IN:.0f}" + (f"/{100 * float(np.median(tie[s_])):.0f}%" if tie is not None else ""))
        print("    The two cameras, half a minute at a time (from; the middle distance between them in inches after the one fit" + ("; the share of those frames' points also seen from another pass" if tie is not None else "") + "): " + "; ".join(row) + ".")
        # A BRIDGE BY THE APP'S MOTION, TRIED WHERE THE ANSWER IS KNOWN (the owner, 2026-12-22: where the video solver
        # fails, "we should find way to use the best info from arcore"; and of the trial of 206, "it was arcore's
        # path within COLMAP's reality, which is bound to be out of sync"). The fair way round: the video's cameras at
        # the two ends of a span, the APP'S motion between them. For every kept frame with a kept frame half a span
        # before and after it: where the app's camera would put it, carried by the two ends (the gap between the two
        # cameras, video less app, taken as the mean of the ends'), against where the video put it; and beside it a
        # bridge with no app in it (the middle of the two ends). Positions only: the app's turn is not tried.
        try:
            tk_ = ft_[kept]; Dk_ = D[kept]; Ck_ = np.asarray(Cmp["Cw"])[kept]
            said_ = []
            for T_ in (2.0, 5.0, 10.0, 20.0, 40.0):
                ia = np.clip(np.searchsorted(tk_, tk_ - T_ / 2), 0, len(tk_) - 1); ib = np.clip(np.searchsorted(tk_, tk_ + T_ / 2), 0, len(tk_) - 1)
                okb = (np.abs(tk_[ia] - (tk_ - T_ / 2)) < 0.3) & (np.abs(tk_[ib] - (tk_ + T_ / 2)) < 0.3)
                if okb.sum() < 50:
                    continue
                eb = np.linalg.norm(Dk_ - (Dk_[ia] + Dk_[ib]) / 2, axis=1)[okb]
                e0 = np.linalg.norm(Ck_ - (Ck_[ia] + Ck_[ib]) / 2, axis=1)[okb]
                said_.append(f"{T_:.0f} s: by the app's motion {np.median(eb) * IN:.1f} in in the middle, {np.percentile(eb, 90) * IN:.1f} on nine in ten, {np.percentile(eb, 99) * IN:.1f} at the worst hundredth; by the two ends alone {np.median(e0) * IN:.1f}, {np.percentile(e0, 90) * IN:.1f}, {np.percentile(e0, 99) * IN:.1f} ({int(okb.sum()):,} frames)")
            if said_:
                print("    A HOLE BRIDGED BY THE APP'S MOTION, tried where the video's own camera is known (the frame in the middle of a span, placed from the video's cameras at its two ends; how far from where the video put it): " + "; ".join(said_) + ".")
        except Exception as e:
            print(f"    (the bridge by the app's motion not tried: {type(e).__name__}: {str(e)[:120]})")
    except Exception as e:
        print(f"  (the path's breaks not said: {e})")
    # THE OWNER'S TAPE (twins part tapes.json, entered on the reference page, 2026-12-20): each a distance by a real
    # tape between two points tapped in a view, and what the view made of it. Lengths only are said here: never the
    # points, never the owner's notes. The owner's own allowances, the same day: the tape sags, "if I had to make a
    # complete guess, it might be 1 inch every 20 feet of tape"; tapping the two points "can add plus or minus up to
    # 3 inches in the TOTAL measurement".
    try:
        tp_ = json.load(open(os.path.join(twin, "tapes.json"))).get("tapes") or []
        tp_ = [t for t in tp_ if float(t.get("tape", 0)) > 0.05 and float(t.get("here", 0)) > 0.05]
        if tp_:
            T_ = np.array([float(t["tape"]) for t in tp_]); H_ = np.array([float(t["here"]) for t in tp_])
            fi = lambda m_: f"{int(m_ * FT)} ft {(m_ * FT - int(m_ * FT)) * 12:.1f} in"
            o_ = np.argsort(T_)
            print(f"  THE OWNER'S TAPE AGAINST THE VIEW ({len(tp_)} measurements; the tape, the view, the view less the tape, the view it was measured in): "
                  + "; ".join(f"{fi(T_[k])}, {fi(H_[k])}, {(H_[k] - T_[k]) * IN:+.1f} in, {str(tp_[k].get('made') or '?')[:12]}" for k in o_) + ".")
            df_ = (H_ - T_) * IN
            print(f"    The view less the tape: {np.median(df_):+.1f} in in the middle, from {df_.min():+.1f} to {df_.max():+.1f}; the largest either way {np.abs(df_).max():.1f} in. As a share of the length: {100 * np.median((H_ - T_) / T_):+.2f}% in the middle.")
            for word, Tt in (("the tape as read", T_), ("the tape less its sag, 1 in in 20 ft", T_ * (1 - 1 / 240.0))):
                s1 = float((Tt * H_).sum() / (H_ * H_).sum())
                left = (H_ * s1 - Tt) * IN
                print(f"    ONE SIZE FOR THE WHOLE VIEW, by {word}: the view is {abs(1 / s1 - 1) * 100:.2f}% too {'big' if s1 < 1 else 'small'} (to be multiplied by {s1:.4f}); with that put right the differences run from {left.min():+.1f} to {left.max():+.1f} in, {np.sqrt((left ** 2).mean()):.1f} in as a root mean square (before: {np.sqrt((((H_ - Tt) * IN) ** 2).mean()):.1f}).")
            if len(tp_) >= 3:
                A_ = np.stack([T_, np.ones(len(T_))], 1); co = np.linalg.lstsq(A_, H_ - T_, rcond=None)[0]
                print(f"    A straight line through the differences: {co[0] * 100:+.2f}% of the length and {co[1] * IN:+.1f} in whatever the length (a share is a size; an amount is the tapping, or surfaces that stand a little off).")
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"  (the owner's tape not read: {type(e).__name__}: {str(e)[:120]})")
    # EVERY SOLVED FRAME'S CAMERA IN THE WALK'S OWN FRAME AND METRES (poses.json): what a dense-depth model is given,
    # so that its depth comes out in the walk's frame with nothing more to fit (scan/tools/video_dense_modal.py)
    try:
        cam = [x.split() for x in open(os.path.join(model, "cameras.txt")) if not x.startswith("#") and x.strip()][0]
        pr = [float(x) for x in cam[4:]]
        K = {"w": int(cam[2]), "h": int(cam[3]), "fx": pr[0], "fy": pr[0] if cam[1] in ("SIMPLE_PINHOLE", "SIMPLE_RADIAL", "RADIAL") else pr[1],
             "cx": pr[1] if cam[1] in ("SIMPLE_PINHOLE", "SIMPLE_RADIAL", "RADIAL") else pr[2], "cy": pr[2] if cam[1] in ("SIMPLE_PINHOLE", "SIMPLE_RADIAL", "RADIAL") else pr[3], "model": cam[1]}
        fr = []
        Cgive = Cmp["Cw"]
        if cameras == "app-path":
            # A TRIAL, NOT THE REFERENCE (the owner, 2026-12-20, of a wall 8-10 in thick where the two paths sit a
            # foot apart: "I have a feeling that ARcore's path is better... atleast in some respects"). The video's
            # cameras keep their own turn and their own shape from moment to moment, and are SHIFTED onto the app's
            # path: each by the mean, over the 15 s round it, of (the app's camera - the video's). The depth fused
            # with these says which path lays one pass on another the better: thinner surfaces, more cells agreed.
            ft_c, D_c, okc = Cmp["ft"], Cmp["P"] - Cmp["Cw"], Cmp["ok"] & ~gone
            Cgive = Cmp["Cw"].copy()
            lo = np.searchsorted(ft_c, ft_c - 7.5); hi = np.searchsorted(ft_c, ft_c + 7.5)
            cs = np.vstack([np.zeros(3), np.cumsum(np.where(okc[:, None], D_c, 0.0), axis=0)]); cn = np.r_[0, np.cumsum(okc)]
            nn = cn[hi] - cn[lo]
            sh = (cs[hi] - cs[lo]) / np.maximum(1, nn)[:, None]
            Cgive[nn >= 5] += sh[nn >= 5]
            mv = np.linalg.norm(sh[nn >= 5], axis=1)
            print(f"  THE CAMERAS GIVEN TO THE DEPTH MODEL ARE SHIFTED ONTO THE APP'S PATH (a trial, not the reference; each by the mean shift of the 15 s round it; its turn left as the video has it): moved {pct(mv, 50) * IN:.1f} in in the middle, {pct(mv, 80) * IN:.1f} on 80%, {pct(mv, 95) * IN:.1f} on 95%; {int((nn < 5).sum())} frames left where they were.")
        for i, c in enumerate(cams):
            if gone[i]:
                continue
            M = np.eye(4); M[:3, :3] = Cmp["Bw"][i]; M[:3, 3] = Cgive[i]
            fr.append({"name": f"f{c[0]:06d}.jpg", "c2w": [round(float(v), 6) for v in M.ravel()]})
        json.dump({"camera": K, "frames": fr, "unitM": Cmp["F"]["s"]}, open(os.path.join(out, "poses.json"), "w"))
        json.dump([int(c[0]) for i, c in enumerate(cams) if gone[i]], open(os.path.join(out, "gone.json"), "w"))     # frame numbers, for a mending (video_ref_modal.mend)
        print(f"  The camera as solved: {K['model']}, focal length {K['fx']:.1f} px of {K['w']} across.")
        # HOW WELL THE POINTS SIT IN THE PICTURES THEY WERE SOLVED FROM, AS AN ANGLE (2026-12-18, the owner: is the
        # extra resolution of a 1920 recording usable?). A pixel of a wider frame is a smaller angle; if the miss in
        # pixels grows as the frame widens, the miss is in the footage (blur, a turning phone's skew), not the pixel.
        g3 = seen >= 3
        if g3.sum() > 100 and K["fx"] > 0:
            e = err[g3]
            am = lambda px: float(np.degrees(np.arctan(px / K["fx"])) * 60)
            print(f"  HOW FAR THE SOLVED POINTS MISS THEIR OWN PICTURES (points seen in 3 frames or more, {int(g3.sum()):,}): {pct(e, 50):.2f} px in the middle, {pct(e, 90):.2f} on 90%; as an angle {am(pct(e, 50)):.2f} minutes of arc in the middle, {am(pct(e, 90)):.2f} on 90%. (One pixel of this frame is {am(1):.2f} minutes.)")
    except Exception as e:
        print(f"  (poses.json not written: {e})")
    N, F = Cmp["num"], Cmp["F"]
    ok = Cmp["ok"]
    # THE VIDEO'S LONGEST STEPS, AND THE APP'S AT THE SAME MOMENTS (2026-12-18: a solve of two outdoor minutes showed
    # three steps of up to 17 times the middle one). A step the app did not take is the solve's own slip; one both
    # took is the walker's.
    try:
        idx_ = np.array([c[0] for c in cams])
        pair = np.flatnonzero((np.diff(idx_) == 1) & ok[:-1] & ok[1:])
        if len(pair) > 20:
            sv = np.linalg.norm(Cmp["Cw"][pair + 1] - Cmp["Cw"][pair], axis=1)
            sa = np.linalg.norm(Cmp["P"][pair + 1] - Cmp["P"][pair], axis=1)
            top = np.argsort(-sv)[:6]
            print(f"  THE VIDEO'S CAMERA, ONE FRAME TO THE NEXT: {pct(sv, 50) * IN:.1f} in in the middle (the app's {pct(sa, 50) * IN:.1f}). Its six longest steps (at min:s, the video's in, the app's in at the same moment): "
                  + "; ".join(f"{int(Cmp['ft'][pair[k]] // 60)}:{int(Cmp['ft'][pair[k]] % 60):02d} {sv[k] * IN:.0f} / {sa[k] * IN:.0f}" for k in sorted(top, key=lambda k: pair[k])) + ".")
    except Exception as e:
        print(f"  (the longest steps not listed: {e})")
    total = (cams[-1][0] - cams[0][0]) / fps
    path_m = float(np.linalg.norm(np.diff(Cmp["Cw"][ok], axis=0), axis=1).sum())
    print(f"  LAID TOGETHER BY ONE TURN, ONE SHIFT AND ONE SIZE: {N['laid']:,} of {N['frames']:,} frames over {total / 60:.1f} min and {path_m * FT:,.0f} ft of path; the video's clock begins {F['delta']:+.2f} s from the walk's; the video's unit is {F['s']:.4f} m.")
    print(f"  THE APP'S CAMERA AGAINST THE VIDEO'S, THE WHOLE WALK AT ONCE (the app's wander): {said(N['res'])}; the worst {np.nanmax(N['res']) * FT:.1f} ft. Its pointing: {pct(N['rot'], 50):.2f} degrees in the middle, {pct(N['rot'], 80):.2f} on 80%, {pct(N['rot'], 95):.2f} on 95%.")
    print(f"  THE SAME, 15 SECONDS AT A TIME (each stretch laid on by itself: the unsteadiness from moment to moment): {said(N['local'])}.")
    # by tenths of the walk: where it wanders
    ft = Cmp["ft"]
    tenth = np.linspace(ft[ok].min(), ft[ok].max() + 1e-6, 11)
    print("  BY TENTHS OF THE WALK (the middle distance between the two cameras, in): " + ", ".join(f"{pct(N['res'][ok & (ft >= a) & (ft < b)], 50) * IN:.0f}" for a, b in zip(tenth[:-1], tenth[1:])) + ".")

    # the reference's points in the walk's frame
    good = (err <= 1.5) & (seen >= 3) if len(xyz) else np.zeros(0, bool)
    ref = F["s"] * (xyz[good] @ F["R"].T) + F["T"]
    refc = rgb[good]
    dref, drefc = np.zeros((0, 3)), np.zeros((0, 3), np.uint8)
    if dense and os.path.exists(dense):
        dx, dc = read_ply(dense)
        dmore = dict(getattr(read_ply, "more", {}))
        dref = dx if dense_in_walk else F["s"] * (dx @ F["R"].T) + F["T"]
        th, th_at = thickness(dref, where=True)
        try:
            # THE SAME, ONLY NEAR WHERE THE TWO PATHS SIT APART (the owner, 2026-12-20: a wall 8-10 in thick by the
            # stretch where the two paths are a foot apart): the faces within 20 ft of the video's camera in the
            # half minutes where the two cameras are 15 in or more apart in the middle, and the faces elsewhere
            from scipy.spatial import cKDTree as _T
            ftq, dq, okq = Cmp["ft"], np.linalg.norm(Cmp["Cw"] - Cmp["P"], axis=1), Cmp["ok"] & ~gone
            apart_ = np.zeros(len(ftq), bool)
            for t0 in np.arange(ftq[0], ftq[-1], 30.0):
                s_ = okq & (ftq >= t0) & (ftq < t0 + 30)
                if s_.sum() >= 10 and float(np.median(dq[s_])) >= 0.381:
                    apart_ |= s_
            if apart_.sum() >= 20 and len(th) >= 40:
                nearq = _T(Cmp["Cw"][apart_]).query(th_at, k=1, workers=-1)[0] < 6.0
                sayq = lambda t: f"half thinner than {pct(t, 50) * IN:.1f} in, 80% than {pct(t, 80) * IN:.1f} in, thicker than 6 in {100 * (t > 0.1524).mean():.0f}% ({len(t):,} faces)"
                if nearq.sum() >= 20 and (~nearq).sum() >= 20:
                    print(f"  THE SAME, NEAR WHERE THE TWO PATHS SIT APART (within 20 ft of the video's camera in the half minutes where the two cameras are 15 in or more apart, {int(apart_.sum()):,} frames): {sayq(th[nearq])}; elsewhere: {sayq(th[~nearq])}.")
        except Exception as e:
            print(f"  (thickness near where the paths sit apart not said: {type(e).__name__}: {str(e)[:120]})")
        if len(th) >= 20:
            print(f"  HOW THICK ITS SURFACES ARE (every 20 in cube of it that holds a face, {len(th):,}; one clean wall reads about an inch, a wall in two layers reads the gap; plants read thick too): "
                  f"half are thinner than {pct(th, 50) * IN:.1f} in, 80% than {pct(th, 80) * IN:.1f} in; thinner than 2 in {100 * (th < 0.0508).mean():.0f}%, thicker than 6 in {100 * (th > 0.1524).mean():.0f}%.")
        # one a 1.2 in cube; a whole walk's would be millions on a phone's screen, so the cube grows until 3.2 million fit
        # (2026-12-19: 2.5 million, and steps of 0.4 in, had turned 2.8 million points into 1.6 million 2 in cubes:
        # coarser than the drawing before it, on the day the owner asked for finer branches)
        cell = 0.03
        k = thin(dref, cell)
        while len(k) > 4_600_000 and cell < 0.12:        # (4.6 million since 2026-12-20: the field with its far ground back holds 4.4)
            cell += 0.0025
            k = thin(dref, cell)
        dref, drefc = dref[k], dc[k]
        dmore = {q: v[k] for q, v in dmore.items()}
        print(f"  THE DENSE POINTS: {len(dx):,} in the file, {len(dref):,} kept (one a {cell * 39.37:.1f} in cube).")
    # only what stands within 100 ft of the path (a far hill solved from two frames is not the yard)
    from scipy.spatial import cKDTree
    pt = cKDTree(Cmp["Cw"][ok])
    near = lambda X: pt.query(X, k=1, workers=-1)[0] < 30.0 if len(X) else np.zeros(0, bool)
    m1 = near(ref); ref, refc = ref[m1], refc[m1]
    if len(dref):
        m2 = near(dref); dref, drefc = dref[m2], drefc[m2]
        dmore = {q: v[m2] for q, v in (dmore if dense and os.path.exists(dense) else {}).items()}
        # THE VIDEO'S OWN MATCHED POINTS AGAINST THE DENSE POINTS (2026-12-20). The matched points are the surest
        # thing the video gives (each found in three frames or more and solved with the cameras, half a pixel off);
        # the dense points are a depth model's. How far a matched point is from the nearest dense one, and on which
        # side: toward the nearest camera of the path (the dense surface stands IN FRONT of it) or away (BEHIND: the
        # dense surface sits deep).
        try:
            dd_, jj_ = cKDTree(dref).query(ref, k=1, distance_upper_bound=0.3048, workers=-1)
            hit = np.isfinite(dd_)
            if hit.sum() > 1000:
                cam_ = Cmp["Cw"][ok][pt.query(ref[hit], k=1, workers=-1)[1]]
                ray = ref[hit] - cam_
                ray /= np.maximum(1e-9, np.linalg.norm(ray, axis=1))[:, None]
                sg = np.einsum("ij,ij->i", dref[jj_[hit]] - ref[hit], ray)
                print(f"  THE VIDEO'S MATCHED POINTS AGAINST THE DENSE POINTS ({len(ref):,} matched; {100 * hit.mean():.0f}% have a dense point within 1 ft): to the nearest, {pct(dd_[hit], 50) * IN:.1f} in in the middle, {pct(dd_[hit], 80) * IN:.1f} on 80%, {pct(dd_[hit], 95) * IN:.1f} on 95%. "
                      f"Along the line from the path's nearest camera, the dense point stands {pct(sg, 50) * IN:+.1f} in from the matched one in the middle ({pct(sg, 20) * IN:+.1f} to {pct(sg, 80) * IN:+.1f} for six in ten; + is behind it, the dense surface deep; - in front); more than 2 in behind {100 * (sg > 0.0508).mean():.0f}%, more than 2 in in front {100 * (sg < -0.0508).mean():.0f}%.")
        except Exception as e:
            print(f"  (the matched points against the dense not said: {type(e).__name__}: {str(e)[:120]})")
    # WHAT IS TAKEN OUT OF THE DENSE POINTS, each kind a layer of its own on the page (off until ticked), so the
    # owner sees what went: strays (statistical outliers), then pieces that touch nothing
    # ONE LAYER OF DENSE POINTS AND ONE OF MATCHED, NOTHING TAKEN OUT (the owner, 2026-12-21: "let's get rid of the
    # other taken out boxes entirely and call tsdf7 the best version. Then just give me a manual eraser tool with a
    # depth limit slider so i can remove the phantom points myself"). The rules below are still counted and said,
    # for the record of what each would take; no layer is made of any, and the page's rubber does the taking out.
    out_layers = []
    dref_all, drefc_all = dref, drefc
    if len(dref) > 1000:
        try:
            # THE OWNER'S RULE (2026-12-20), in place of the one on how far a point's 16 nearest are ("Very few of the
            # legitimate noise points were removed by any checkbox... But they do remove some legitimate details";
            # the layers by how many frames saw a point likewise, and they are gone): a point with under 6 others
            # within 6 in is TAKEN OUT (a layer still, unticked); one with 6 to 14 is drawn and may be unticked.
            # The pieces that touch nothing stay a layer, drawn: with the strays they held the wall hung off a wall.
            nb = lonely(dref)
            st = nb < 6
            hung = ~st & off_plane(dref)
            thin_ = ~st & ~hung & (nb < 15)
            fl = np.zeros(len(dref), bool)
            fl[~st & ~hung] = floating(dref[~st & ~hung])
            thin_ &= ~fl
            print(f"  AMONG THE DENSE POINTS ({len(dref):,}), by how many others stand within 6 in of each (lowest tenth/middle/highest tenth {pct(nb, 10):.0f}/{pct(nb, 50):.0f}/{pct(nb, 90):.0f}): under 6: {int(st.sum()):,} ({100 * st.mean():.1f}%); "
                  f"6 to 14: {int(thin_.sum()):,} ({100 * thin_.mean():.1f}%); pieces that touch nothing (boxes of 6 in that touch are one piece; any but the largest, under 4,000 points): {int(fl.sum()):,} ({100 * fl.mean():.1f}%). "
                  f"HUNG OFF A FLAT SURFACE (in a 1 ft box where seven points in eight lie within 1 in of one flat sheet, the points more than 1.6 in off it): {int(hung.sum()):,} ({100 * hung.mean():.1f}%). (All counted only: no layer is made of any.)")
            out_layers = [("The video, dense: taken out, hung off a flat surface", dref[hung], drefc[hung]),
                          ("The video, dense: taken out, under 6 other points within 6 in", dref[st], drefc[st]),
                          ("The video, dense: 6 to 14 other points within 6 in (untick to hide)", dref[thin_], drefc[thin_]),
                          ("The video, dense: floating pieces (untick to hide)", dref[fl], drefc[fl])]
            if "seen" in dmore and "open" in dmore:
                sn, op = dmore["seen"].astype(np.float64) / 10.0, dmore["open"].astype(np.float64)
                print(f"  HOW WELL THE DENSE POINTS ARE SEEN (no layer made of it): the weight of frames that called it a surface, lowest tenth/middle/highest tenth {pct(sn, 10):.1f}/{pct(sn, 50):.1f}/{pct(sn, 90):.1f}; the share that said open air there {pct(op, 10):.0f}%/{pct(op, 50):.0f}%/{pct(op, 90):.0f}%. Of the points taken out as alone: {pct(sn[st], 50) if st.any() else 0:.1f} and {pct(op[st], 50) if st.any() else 0:.0f}% in the middle.")
            keep_ = ~st & ~fl & ~thin_ & ~hung
            dref, drefc = dref[keep_], drefc[keep_]
            dmore = {q: v[keep_] for q, v in dmore.items()}
        except Exception as e:
            print(f"  (the lone points were not taken out: {type(e).__name__}: {str(e)[:160]})")
        # THE COLOUR OF WHAT STANDS UP HIGH (the owner, 2026-12-20: "almost none of the dots that are clustered in
        # canopies are actually tree colored... Even the pine trees show up as gray/white dots (which was the color
        # of the sky at the time)"): a dot the colour of the sky where a branch should be was drawn from a pixel of
        # SKY, given the branch's distance by the depth model. Counted here, and shown as a layer of its own (on).
        try:
            up = dref[:, 1] - Cmp["Cw"][ok][pt.query(dref, k=1, workers=-1)[1], 1]
            mx, mn = drefc.max(1).astype(np.float64), drefc.min(1).astype(np.float64)
            pale = ((mx - mn) / np.maximum(1.0, mx) < 0.15) & (mx > 140)
            hi = up > 1.0
            if hi.sum() > 100 and (~hi).sum() > 100:
                print(f"  THE COLOUR OF THE DENSE POINTS: of those more than 3 ft above the camera's own height ({int(hi.sum()):,}), grey or white (little colour, bright) {100 * pale[hi].mean():.0f}%; of those lower ({int((~hi).sum()):,}) {100 * pale[~hi].mean():.0f}%. "
                      "(Snow is grey or white too: a roof under snow counts with the sky seen between branches.)")
                q_ = lambda x: "/".join(f"{v:.0f}" for v in np.percentile(x, [10, 50, 90]))
                sat = 100 * (mx - mn) / np.maximum(1.0, mx)
                print(f"    How bright (0-255) and how coloured (0-100) they are, as the lowest tenth/the middle/the highest tenth: up high, bright {q_(mx[hi])}, coloured {q_(sat[hi])}; lower, bright {q_(mx[~hi])}, coloured {q_(sat[~hi])}. "
                      f"By height above the camera (3-10 ft, 10-20, over 20): points {int(((up > 1) & (up <= 3)).sum()):,}, {int(((up > 3) & (up <= 6)).sum()):,}, {int((up > 6).sum()):,}; bright in the middle "
                      + ", ".join(f"{np.median(mx[m_]):.0f}" if m_.sum() else "-" for m_ in ((up > 1) & (up <= 3), (up > 3) & (up <= 6), up > 6)) + ".")
                # (the layer of high bright grey points is no longer cut out: it took 12% of the high points and told nothing)
        except Exception as e:
            print(f"  (the colour of the high points not counted: {type(e).__name__}: {str(e)[:160]})")
    # THE MATCHED POINTS HUNG OFF A FLAT SURFACE (2026-12-21: the owner still sees points floating off the wall with
    # the dense ones hung off it taken out). A matched point is placed where the lines of sight of three frames or
    # more cross; frames taken a step apart cross at a narrow angle, and along the sight such a point can be inches
    # off. Counted by the same rule as the dense (the flat sheets being the dense points'), and taken out as a
    # layer of their own, unticked.
    out_layers, dref, drefc = [], dref_all, drefc_all
    ref_hung = np.zeros(len(ref), bool)
    if len(dref) > 1000 and len(ref):
        try:
            ref_hung = off_plane(np.concatenate([dref, ref]))[len(dref):]
            print(f"  THE MATCHED POINTS HUNG OFF A FLAT SURFACE (by the same rule, the flat sheets being the dense points'): {int(ref_hung.sum()):,} of {len(ref):,} ({100 * ref_hung.mean():.1f}%) (counted; left in their layer).")
            ref_hung[:] = False
        except Exception as e:
            print(f"  (the matched points hung off a flat surface not counted: {type(e).__name__}: {str(e)[:120]})")
    # A VIEW LOCKED (the owner, 2026-12-21, of tsdf7 after rubbing out on the page: "I'm happy with this being the final
    # version of this walk"; "We're good to lock it in so far"). `erased`: what the owner rubbed out of that view (the
    # twin part erased-reference-<made>.json: the points themselves, cm in the walk's frame). Every point of the
    # dense and the matched layers that IS one of them (within half an inch: the page keeps whole centimetres) is
    # left out, and the page made here under another name is that view with the rubbing out done for good.
    if erased and os.path.exists(erased):
        try:
            import base64
            ej = json.load(open(erased))
            E = np.frombuffer(erased_cm(ej), "<i4").reshape(-1, 3) / 100.0
            if len(E):
                et = cKDTree(E)
                gd = np.isfinite(et.query(dref, k=1, distance_upper_bound=0.012, workers=-1)[0]) if len(dref) else np.zeros(0, bool)
                gr = np.isfinite(et.query(ref, k=1, distance_upper_bound=0.012, workers=-1)[0]) if len(ref) else np.zeros(0, bool)
                found = np.isfinite(cKDTree(np.concatenate([dref, ref])).query(E, k=1, distance_upper_bound=0.012, workers=-1)[0])
                print(f"  LOCKED: of {len(E):,} points the owner rubbed out of that view, {int(found.sum()):,} are found here; left out for good: {int(gd.sum()):,} dense points and {int(gr.sum()):,} matched. Dense {len(dref):,} -> {int((~gd).sum()):,}; matched {len(ref):,} -> {int((~gr).sum()):,}.")
                dref, drefc = dref[~gd], drefc[~gd]
                ref, refc = ref[~gr], refc[~gr]
                ref_hung = np.zeros(len(ref), bool)
        except Exception as e:
            print(f"  (THE RUBBING OUT COULD NOT BE READ, so nothing is locked: {type(e).__name__}: {str(e)[:160]})")
            return 1
    # WHAT ANOTHER WALK WOULD ADD (`fill`: video_dense_modal.fill's points, in the walk's frame): taken by the bars
    # (fill_bars) and shown as a layer of its own beside the locked one, which is not written to.
    fill_layers = []
    if fill and os.path.exists(fill) and len(dref):
        try:
            fx_, fc_ = read_ply(fill)
            fs_ = getattr(read_ply, "more", {}).get("seen")
            fs_ = fs_.astype(np.float64) / 10.0 if fs_ is not None else np.ones(len(fx_))
            ex_ = {k_: v_.astype(np.float64) for k_, v_ in getattr(read_ply, "more", {}).items() if k_ in ("frames", "passes", "spread", "marked", "bridged") and len(v_) == len(fx_)}
            # THE GROUND IN ONE LAYER (one_ground), before any bar is set
            fx_, fs_, fc_, ex_, sure_, og_ = one_ground(fx_, fs_, fc_, ex_, dref)
            if "lying" in og_:
                print(f"  THE GROUND IN ONE LAYER (sheets that lie down: ground, a deck's floor, a low roof; no angle asked, a box lies down when 18 of the 25 columns round it hold one at its level): of {og_['offered']:,} points offered, {og_['lying']:,} lie on such a sheet (of the locked twin's {og_['of_locked']:,}, {og_['locked_lying']:,}). "
                      f"Where a locked sheet lies in the same column within 10 in of height, the locked one stands and the new points there are left out: {og_['on_locked']:,}. The rest, {og_['sheets_from']:,} points in {og_['stacks']:,} stacks (a stack's thickness, bottom layer to top: {og_['thick_in'][0]} in in the middle, {og_['thick_in'][1]} on 80%, {og_['thick_in'][2]} on 95%), "
                      f"are drawn as ONE sheet at the height a small tilted plane fitted to the stack and its neighbours gives: {og_['sheets_to']:,} points. HOW MUCH OF THAT WAS LAYERS (a stack's points measured from the plane fitted there, the span left; one clean sheet reads next to nothing): {og_.get('off_plane_in', [0, 0, 0])[0]} in in the middle, {og_.get('off_plane_in', [0, 0, 0])[1]} on 80%, {og_.get('off_plane_in', [0, 0, 0])[2]} on 95%; over 2 in for {100 * og_.get('layered', 0):.0f}% of the stacks" + (f" (stacks drawn mostly from cameras the app's motion carried, {og_['carried'][0]:,}: {og_['carried'][1]} / {og_['carried'][2]} / {og_['carried'][3]}, over 2 in {100 * og_['carried'][4]:.0f}%; the rest, {og_['not_carried'][0]:,}: {og_['not_carried'][1]} / {og_['not_carried'][2]} / {og_['not_carried'][3]}, over 2 in {100 * og_['not_carried'][4]:.0f}%)" if "carried" in og_ else "") + (f". WHAT THE LAYERS ARE MADE OF: over only the points with a weight of 1 or more ({og_['w10'][0]:,} stacks hold three): {og_['w10'][1]} / {og_['w10'][2]} / {og_['w10'][3]}, over 2 in {100 * og_['w10'][4]:.0f}%; of 0.6 or more ({og_['w06'][0]:,}): {og_['w06'][1]} / {og_['w06'][2]} / {og_['w06'][3]}, over 2 in {100 * og_['w06'][4]:.0f}%. Of a stack's whole weight, the share within an inch of its heaviest height: {og_['one_height_share'][1]} in the middle stack, {og_['one_height_share'][0]} for the worse fifth, {og_['one_height_share'][2]} for the better fifth" if "w10" in og_ else "") + f"; scraps of other layers in those columns left out: {og_['scraps']:,}. SHEETS THAT FLOAT OVER OR UNDER LOCKED GROUND (off the locked lying boxes within a foot of them by over 4 in and half the distance, and under 40 in) left out: {og_.get('floating', 0):,} points in {og_.get('floating_stacks', 0):,} stacks. A stack over 12 in tall (a wall, a trunk, a bush) is no ground and is left as it was: {og_.get('tall_stacks', 0):,} stacks, {og_.get('tall_points', 0):,} points. Not touched in all: {og_['kept_as_they_were']:,}.")
            # THE SAME MEASURE ON THE LOCKED TWIN'S OWN GROUND (one walk, fused once, which the owner locked as good):
            # what a stack's span off its fitted plane reads where there are no layers from another walk at all
            # (rough ground, low plants, snow, the boxes' own size). The new walk's is to be read against it.
            try:
                far_ = dref.min(0) - 1000.0 + np.random.default_rng(0).uniform(0, 1, (200, 3))
                sub_ = dref if len(dref) <= 4_000_000 else dref[:: max(1, len(dref) // 4_000_000)]
                _, _, _, _, _, lg_ = one_ground(sub_, np.ones(len(sub_)), np.zeros((len(sub_), 3), np.uint8), {}, far_)
                print(f"  THE SAME MEASURE ON THE LOCKED TWIN'S OWN GROUND (no other walk in it): {lg_.get('stacks', 0):,} thin stacks; thickness bottom to top {lg_['thick_in'][0]} in in the middle, {lg_['thick_in'][1]} on 80%, {lg_['thick_in'][2]} on 95%; the span off the fitted plane {lg_.get('off_plane_in', [0, 0, 0])[0]} / {lg_.get('off_plane_in', [0, 0, 0])[1]} / {lg_.get('off_plane_in', [0, 0, 0])[2]}; over 2 in for {100 * lg_.get('layered', 0):.0f}% of the stacks.")
            except Exception as e:
                print(f"  (the same measure on the locked twin's ground could not be made: {type(e).__name__}: {str(e)[:120]})")
            lk_ = {k_: v_ for k_, v_ in ex_.items() if k_ in ("frames", "passes", "spread", "marked")}
            take, kind = fill_bars(fx_, fs_, dref, fc_, looks=lk_ if len(lk_) == 4 else None, sure=sure_)
            sd0_ = getattr(fill_bars, "said", {})
            print(f"  WHERE THE LOCKED WALK SAW NOTHING (over 6.6 ft from every locked point): {sd0_.get('alone', 0):,} points, taken whatever their weight in pieces of 100 or more: {sd0_.get('alone_taken', 0):,}. Of the sheets drawn as one: {sd0_.get('sure_taken', 0):,} of {sd0_.get('sure', 0):,} taken.")
            cnt = lambda k_: f"{int((take & (kind == k_)).sum()):,} of {int((kind == k_).sum()):,}"
            print(f"  WHAT ANOTHER WALK WOULD ADD TO THE LOCKED TWIN: {len(fx_):,} points offered; taken {int(take.sum()):,}: by a flat locked surface (a weight of 3 or more asked) {cnt(0)}; within 3 ft of locked shapes that are not flat, a trunk, a limb, a piece of canopy, brush (0.5 asked) {cnt(1)}; "
                  f"in the open (1 asked, and a piece of 300 points or more, or one joined to a locked sheet in its plane or to tree pieces) {cnt(2)}. Nothing the colour of a clear sky. By a flat locked surface and IN ITS PLANE (1 asked, not 3): {getattr(fill_bars, 'said', {}).get('in_plane', 0):,} of those offered. "
                  f"A BAR IS PASSED BY WEIGHT OR BY LOOK (two passes, or 20 frames, or angles 43 deg apart, or some of each; a very good look where the high bar is asked): by weight alone {getattr(fill_bars, 'said', {}).get('by_weight', 0):,} pass, by either {getattr(fill_bars, 'said', {}).get('by_weight_or_look', 0):,}. In the open, left out: under the bar both ways {getattr(fill_bars, 'said', {}).get('open_under', 0):,}; over it but of a piece too small {getattr(fill_bars, 'said', {}).get('open_small', 0):,}. The locked twin: {len(dref):,} points, not written to.")
            # (the points drawn mostly by frames whose cameras the APP'S MOTION carried, not the video solver: the
            # walk's own track is in their place, so the reference cannot check the AR by them; a layer of their own)
            br_ = ex_.get("bridged")
            br_ = (br_ >= 50) if br_ is not None and len(br_) == len(fx_) else np.zeros(len(fx_), bool)
            fill_layers = [("Added by another walk (not locked)", fx_[take & (kind != 3) & ~br_], fc_[take & (kind != 3) & ~br_])]
            if br_.any():
                print(f"  ADDED FROM FRAMES THE APP'S MOTION CARRIED (half or more of the frames that drew the point had their camera placed by the app's own motion between frames the solver placed and the twin agreed with): {int(br_.sum()):,} of {len(fx_):,} points offered, {int((take & br_).sum()):,} taken by the bars. A layer of their own: the walk's own track is in their place.")
                fill_layers.append(("Added by another walk, its cameras carried by the app's motion where the video solver went wrong (not locked)", fx_[take & (kind != 3) & br_], fc_[take & (kind != 3) & br_]))
            if (kind == 3).any():
                sd_ = getattr(fill_bars, "said", {})
                gl_ = good_look(lk_["frames"], lk_["passes"], lk_["spread"]); b3 = kind == 3
                print(f"  BEFORE A SURFACE THE LOCKED WALK SAW WELL (nearer than it by 6 in or 6%, and not 2 ft clear: a deck's boards, or a second copy of a wall): {sd_.get('before', 0):,} points offered; taken on a VERY GOOD LOOK {sd_.get('before_taken', 0):,}. "
                      f"Of those offered: seen on 2 passes or more {100 * (lk_['passes'][b3] >= 2).mean():.0f}%, from angles spread 40 deg or more {100 * (lk_['spread'][b3] >= 40).mean():.0f}%, drawn by 24 frames or more {100 * (lk_['frames'][b3] >= 24).mean():.0f}%; a very good look (two passes and 16 frames, or one with a look back and 24, or the like) {100 * gl_[b3].mean():.0f}%.")
                fill_layers.append(("Added by another walk before things the locked walk saw well, on a very good look", fx_[take & b3], fc_[take & b3]))
            gone_ = og_.get("gone")
            fill_layers.append(("Offered by another walk, taken out by the bars", np.concatenate([fx_[~take], gone_[0]]) if gone_ is not None and len(gone_[0]) else fx_[~take], np.concatenate([fc_[~take], gone_[1]]) if gone_ is not None and len(gone_[0]) else fc_[~take]))
        except Exception as e:
            print(f"  (what another walk would add could not be read: {type(e).__name__}: {str(e)[:160]})")
    # WHAT OF THE LOCKED TWIN ANOTHER WALK WOULD WRITE OVER (`over`: the locked points its frames saw through, with
    # how many frames and passes did, and how many confirmed the point instead). ONLY ON A VERY GOOD LOOK (the
    # owner), only where few frames confirm the point (a quarter of those that see through it at most), and only
    # points on a FLAT piece of the locked twin: a limb or a twig is seen through by any frame of a depth model
    # this coarse, and the owner of full-weight open-air votes: "takes too much from the trees". Nothing is taken
    # out of the locked twin: the points are shown as a layer of their own.
    over_mask = np.zeros(len(dref), bool)
    over_soft = np.zeros(len(dref), bool)      # the same look, NOT on a flat piece (a shrub, a limb): shown to be judged, never counted as written over
    if over and os.path.exists(over) and len(dref):
        try:
            ox_, _ = read_ply(over)
            om_ = {k_: v_.astype(np.float64) for k_, v_ in getattr(read_ply, "more", {}).items()}
            if len(ox_) and all(k_ in om_ for k_ in ("through", "tpasses", "confirm")):
                from scipy.spatial import cKDTree as _T
                gl_ = good_look(om_["through"], om_["tpasses"]) & (om_["confirm"] <= om_["through"] / 4.0)
                sh_ = getattr(fill_bars, "sheets", None)
                if sh_ is None:
                    fill_bars(dref[:1], np.ones(1), dref); sh_ = fill_bars.sheets
                Lc_, flat_ = sh_
                dn_, in_ = _T(Lc_).query(ox_, k=1, workers=-1)
                isflat = flat_[in_] & (dn_ < 0.15)
                pick = gl_ & isflat
                if pick.any():
                    dd_, ii_ = _T(dref).query(ox_[pick], k=1, workers=-1)
                    over_mask[ii_[dd_ < 0.005]] = True
                # THE OWNER, 2026-12-21, of why they asked for writing over at all: "there's a spot or 2 that I probably
                # should've erased... One ground spot and one wall/shrub intersection". A shrub is not a flat piece, so
                # the points seen through on the same look that are NOT flat are shown too, in a layer of their own, for
                # the owner to judge; whether they may be written over is not decided here.
                soft = gl_ & ~isflat
                if soft.any():
                    dd_, ii_ = _T(dref).query(ox_[soft], k=1, workers=-1)
                    over_soft[ii_[dd_ < 0.005]] = True
                    over_soft &= ~over_mask
                print(f"  WHAT OF THE LOCKED TWIN ANOTHER WALK SAW THROUGH: {len(ox_):,} locked points had 3 frames or more see past them (everything round where the point falls 10 in or 6% farther); a VERY GOOD LOOK through (two passes and 16 frames, or three passes) and few frames landing on the point: {int(gl_.sum()):,}; "
                      f"of those on a flat piece of the locked twin (a sheet hung in the air, a second face of a wall; not a limb, which any frame sees through): {int(pick.sum()):,}, found among the locked points {int(over_mask.sum()):,}; NOT on a flat piece (a shrub, a limb; shown in a second layer to be judged, not counted as written over): {int(over_soft.sum()):,}. Shown as layers of their own; the locked twin is not written to.")
        except Exception as e:
            print(f"  (what another walk saw through could not be read: {type(e).__name__}: {str(e)[:160]})")
    # THE OWNER'S TAPE POINTS AS LANDMARKS (2026-12-22, the owner's look at the second capture's filling: "there's 2 poles
    # that were seen from atleast 3 sides, but they're placed up to a foot away from the poles from the locked walk...
    # Those are the same poles that were used in tape measurements"). Each end of a tape kept in the walk's own frame
    # is a place the owner tapped ON the locked twin. Round each: is the locked thing there a thin upright (a pole:
    # its points within 16 in lie within 4 in of one upright line) or a surface; and how far from it the other walk
    # drew the same thing: for a pole, the middle of the other walk's densest clump within 2.5 ft, across the ground;
    # for a surface, the other walk's points within a foot, along the surface's own upright. Distances only are said.
    try:
        tpl_ = [t for t in (json.load(open(os.path.join(twin, "tapes.json"))).get("tapes") or []) if t.get("w") == 1 and t.get("a") and t.get("b")]
        newp_ = np.concatenate([P_ for nm_, P_, c_ in fill_layers if nm_.startswith("Added by another walk") and len(P_)]) if any(nm_.startswith("Added by another walk") and len(P_) for nm_, P_, c_ in fill_layers) else np.zeros((0, 3))
        outp_ = np.concatenate([P_ for nm_, P_, c_ in fill_layers if "taken out" in nm_ and len(P_)]) if any("taken out" in nm_ and len(P_) for nm_, P_, c_ in fill_layers) else np.zeros((0, 3))
        if tpl_ and len(newp_) and len(dref):
            from scipy.spatial import cKDTree as _TT
            ends_ = np.unique(np.round(np.array([e_ for t in tpl_ for e_ in (t["a"], t["b"])], np.float64), 2), axis=0)
            tL_, tN_ = _TT(dref), _TT(newp_[:, [0, 2]])
            out_ = []
            for E_ in ends_:
                li_ = tL_.query_ball_point(E_, 0.40)
                if len(li_) < 40:
                    continue
                Lp_ = dref[li_]
                c2_ = np.median(Lp_[:, [0, 2]], axis=0)
                sp_ = np.sqrt(np.linalg.eigvalsh(np.cov((Lp_[:, [0, 2]] - c2_).T)).clip(min=0))
                band_ = (E_[1] - 0.5, E_[1] + 0.5)
                ni_ = np.array(tN_.query_ball_point(c2_, 0.76), dtype=np.int64)
                ni_ = ni_[(newp_[ni_, 1] > band_[0]) & (newp_[ni_, 1] < band_[1])] if len(ni_) else ni_
                if sp_.max() < 0.10 and np.ptp(Lp_[:, 1]) > 0.35:                      # a thin upright
                    if len(ni_) < 30:
                        out_.append("a pole: the other walk drew nothing within 2.5 ft at its height"); continue
                    d_ = newp_[ni_][:, [0, 2]] - c2_
                    hb_ = np.floor((d_ + 0.8) / 0.05).astype(int)
                    u_, cn_ = np.unique(hb_[:, 0] * 100 + hb_[:, 1], return_counts=True)
                    pk_ = np.array([u_[cn_.argmax()] // 100, u_[cn_.argmax()] % 100]) * 0.05 - 0.8 + 0.025
                    for _ in range(4):
                        m_ = np.linalg.norm(d_ - pk_, axis=1) < 0.15
                        if m_.sum() < 5:
                            break
                        pk_ = d_[m_].mean(0)
                    out_.append(f"a pole: {np.linalg.norm(pk_) * IN:.0f} in off ({int((np.linalg.norm(d_ - pk_, axis=1) < 0.15).sum()):,} of the other walk's points in the clump)")
                else:
                    ev_, Ev_ = np.linalg.eigh(np.cov((Lp_ - Lp_.mean(0)).T))
                    nrm_ = Ev_[:, 0]
                    n3_ = newp_[ni_] if len(ni_) else np.zeros((0, 3))
                    n3_ = n3_[np.linalg.norm(n3_ - Lp_.mean(0), axis=1) < 0.30] if len(n3_) else n3_
                    if len(n3_) < 30:
                        out_.append("a surface: the other walk drew nothing within a foot"); continue
                    sd_ = (n3_ - Lp_.mean(0)) @ nrm_
                    out_.append(f"a surface ({'lying' if abs(nrm_[1]) > 0.8 else 'upright' if abs(nrm_[1]) < 0.35 else 'sloping'}): {abs(np.median(sd_)) * IN:.1f} in off in the middle, its points spread {(np.percentile(sd_, 90) - np.percentile(sd_, 10)) * IN:.1f} ({len(n3_):,} points)")
            # (and how many points of the other walk stand within a foot of each place, taken and taken out: a second copy
            # of a thing shows as hundreds where a clean filling shows next to none, since what the locked walk saw
            # well there is not drawn again)
            tO_ = _TT(outp_) if len(outp_) else None
            t3_ = _TT(newp_)
            near_n = [len(t3_.query_ball_point(E_, 0.30)) for E_ in ends_]
            near_o = [len(tO_.query_ball_point(E_, 0.30)) if tO_ is not None else 0 for E_ in ends_]
            if out_:
                print(f"  THE OWNER'S TAPE POINTS AS LANDMARKS ({len(ends_)} places tapped on the locked twin; what the other walk drew there, from the locked thing): " + "; ".join(out_) + f". The other walk's points within a foot of each place, taken: {near_n} (in all {sum(near_n):,}); taken out by the bars: {near_o} (in all {sum(near_o):,}).")
    except Exception as e:
        print(f"  (the tape points could not be used as landmarks: {type(e).__name__}: {str(e)[:160]})")
    R_all = np.concatenate([ref, dref]) if len(dref) else ref

    # the app's points, as placed and with the poses swapped
    recs, _kind, _flags = TR.read_walk(twin)
    lab = []
    for n in sorted(x for x in os.listdir(twin) if re.fullmatch(r"cloud-\d+\.bin", x)):
        m_ = os.path.getsize(os.path.join(twin, n)) // 24
        lp = os.path.join(twin, n.replace("cloud-", "labels-"))
        lb = np.fromfile(lp, dtype=np.uint8) if os.path.exists(lp) else np.zeros(0, np.uint8)
        lab.append(lb.reshape(-1, 4)[:, 0] if len(lb) == 4 * m_ else np.zeros(m_, np.uint8))
    lab = np.concatenate(lab) if lab else np.zeros(len(recs), np.uint8)
    if len(lab) != len(recs):
        lab = np.zeros(len(recs), np.uint8)
    app = recs[:, 2:5].astype(np.float64)
    sw, got = swap_poses(recs, Cmp)
    print(f"  THE APP'S OWN POINTS: {len(app):,}; with a solved frame within 1.5 s of their moment {int(got.sum()):,}.")
    moved = np.linalg.norm(sw[got] - app[got], axis=1)
    # A CAPTURE-ONLY WALK KEEPS NO POINTS OF ITS OWN (scan/public/app.js captureFrame): nothing of the app's to hold
    # against the reference here; the lines about its points are left out, not printed as "nan"
    none = not got.any()
    if none:
        print("  No points of the app's own to compare (a capture-only walk keeps its track and no more).")
    if not none:
        print(f"  WHAT SWAPPING THE APP'S CAMERA POSE FOR THE VIDEO'S MOVES THEM (the pose's share of where a point lands): {said(moved)}.")
    d_app = nearest(app[got], R_all) if len(R_all) else np.zeros(0)
    d_sw = nearest(sw[got], R_all) if len(R_all) else np.zeros(0)
    if len(R_all) and not none:
        which = "the video's dense and matched points" if len(dref) else "the video's matched points (sparse: a point's nearest one may be feet away where the video matched little)"
        print(f"  THE APP'S POINTS AGAINST {which.upper()} ({len(R_all):,}): as the app placed them {said(d_app)}; with the video's poses {said(d_sw)}.")
        # the other way: the reference's points that lie where the app looked (within 13 ft of its path), to the app's nearest
        rm = pt.query(R_all, k=1, workers=-1)[0] < 4.0
        if rm.sum() > 100:
            back_app, back_sw = nearest(R_all[rm], app[got]), nearest(R_all[rm], sw[got])
            print(f"  THE VIDEO'S POINTS WITHIN 13 FT OF THE PATH ({int(rm.sum()):,}) AGAINST THE APP'S NEAREST: as placed {said(back_app)}; with the video's poses {said(back_sw)}; with none of the app's within 1 ft: {100 * (back_sw > 0.3048).mean():.0f}%.")

    # the file for the page
    k_app = np.flatnonzero(got)[thin(app[got], 0.05)]
    # THE WALK AGAINST ITSELF, placed both ways (the same points, one a 2 in cube as the app placed them)
    tk = recs[k_app, 0].astype(np.float64)
    if len(k_app) > 1000 and tk.max() - tk.min() > 180:
        # a minute apart is mostly ONE long look at a thing from a little farther on (the depth's own scatter); five
        # minutes apart is a coming back, which is what a wandered camera shows in (199: at a minute the two were a tie)
        for apart, word in ((60.0, "a minute"), (300.0, "five minutes")):
            if tk.max() - tk.min() < 3 * apart:
                continue
            pa, sa = pass_against_pass(app[k_app], tk, apart)
            pv, sv = pass_against_pass(sw[k_app], tk, apart)
            if len(pa) > 200 and len(pv) > 200:
                print(f"  THE APP'S POINTS, ONE PASS AGAINST ANOTHER (each point to the nearest point kept {word} or more apart from it, where one lies within 3 ft; {len(k_app):,} points): "
                      f"as the app placed them {said(pa)}, {100 * sa:.0f}% had one; with the video's camera poses {said(pv)}, {100 * sv:.0f}% had one. (The lower is the steadier set of camera poses over the whole walk; neither is graded against the other.)")
        # AMONG BRANCHES AND BRUSH ANY POINT HAS ANOTHER WITHIN INCHES, wherever the camera was put (199: a tie at one
        # minute and at five, the two sets of poses 32 in apart). A wall is a sheet: a second pass that is off stands
        # off it by that much. So the same again on the points the app's labeller calls built, five minutes apart.
        # AND HOW THICK THE APP'S OWN SURFACES COME OUT, PLACED EACH WAY (the same 600,000 points, not thinned: the
        # ground and every wall are sheets laid down again at each pass; passes that are off make the sheet thick)
        gi = np.flatnonzero(got)
        if len(gi) > 600_000:
            gi = np.sort(np.random.default_rng(7).choice(gi, 600_000, replace=False))
        ta, tv = thickness(app[gi]), thickness(sw[gi])
        if len(ta) >= 50 and len(tv) >= 50:
            say = lambda th: f"half thinner than {pct(th, 50) * IN:.1f} in, 80% than {pct(th, 80) * IN:.1f} in, thicker than 6 in {100 * (th > 0.1524).mean():.0f}% (of {len(th):,} faces)"
            print(f"  HOW THICK THE APP'S OWN SURFACES ARE, PLACED EACH WAY ({len(gi):,} of its points, the same ones): as the app placed them: {say(ta)}; with the video's camera poses: {say(tv)}. (Thinner is the steadier set of poses.)")
        bk = lab[k_app] == TR.KINDS.index("built")
        print(f"  (Points the app's labeller calls built, among those: {int(bk.sum()):,}.)")
        if bk.sum() > 2000 and tk.max() - tk.min() >= 900:
            pa, sa = pass_against_pass(app[k_app][bk], tk[bk], 300.0)
            pv, sv = pass_against_pass(sw[k_app][bk], tk[bk], 300.0)
            if len(pa) > 200 and len(pv) > 200:
                print(f"  THE SAME, ONLY THE POINTS LABELLED BUILT (walls: a sheet, so a pass that is off stands off it; {int(bk.sum()):,} points, five minutes or more apart): "
                      f"as the app placed them {said(pa)}, {100 * sa:.0f}% had one; with the video's camera poses {said(pv)}, {100 * sv:.0f}% had one.")
    col_app = PHONE_COL[np.minimum(lab[k_app], len(PHONE_COL) - 1)]
    ex = lambda d: np.clip(np.round(d * 100 / 2), 0, 255)
    da = nearest(app[k_app], R_all) if len(R_all) else np.zeros(len(k_app))
    ds = nearest(sw[k_app], R_all) if len(R_all) else np.zeros(len(k_app))
    layers = []
    if len(dref):
        layers.append((dense_say or "The video, dense", "ref", "every frame's depth worked out from many frames at once", dref[~(over_mask | over_soft)], drefc[~(over_mask | over_soft)], None))
        if over_mask.any():
            layers.append(("Locked points another walk saw through on a very good look (it would write over these)", "ref", "", dref[over_mask], drefc[over_mask], None))
        if over_soft.any():
            layers.append(("Locked points another walk saw through on a very good look, not on a flat piece (shrubs and limbs; to be judged)", "ref", "", dref[over_soft], drefc[over_soft], None))
        for nm_, P_, c_ in out_layers + fill_layers:
            if len(P_):
                layers.append((nm_, "ref", "", P_, c_, None))
    layers.append(("The video, matched points", "ref", "points found in three frames or more and solved with the cameras", ref[~ref_hung], refc[~ref_hung], None))
    if ref_hung.any():
        layers.append(("The video, matched points: taken out, hung off a flat surface", "ref", "", ref[ref_hung], refc[ref_hung], None))
    layers.append(("The app's points, as it placed them", "app", "the walk's own points; the extra byte is the distance to the video's nearest point, 2 cm a step", app[k_app], col_app, ex(da)))
    layers.append(("The app's points, with the video's camera poses", "app", "the same points, the app's camera pose at each moment swapped for the video's", sw[k_app], col_app, ex(ds)))
    layers.append(("The camera's path by the video", "path", "", Cmp["Cw"][ok], np.tile(np.array([[250, 204, 21]], np.uint8), (int(ok.sum()), 1)), None))
    layers.append(("The camera's path by the app", "path", "", Cmp["P"][ok], np.tile(np.array([[248, 113, 113]], np.uint8), (int(ok.sum()), 1)), None))
    fin = lambda v: None if not np.isfinite(v) else v            # a number the page can read (NaN is not JSON)
    numbers = {"frames": N["frames"], "laid": N["laid"], "clockOffsetS": round(F["delta"], 2), "unitM": round(F["s"], 5), "pathFt": round(path_m * FT),
               "wanderIn": [round(pct(N["res"], q) * IN, 1) for q in (50, 80, 95)], "steadyIn": [round(pct(N["local"], q) * IN, 1) for q in (50, 80, 95)],
               "pointingDeg": [round(pct(N["rot"], q), 2) for q in (50, 80, 95)], "movedIn": [fin(round(pct(moved, q) * IN, 1)) for q in (50, 80, 95)]}
    h = write_view(os.path.join(out, f"reference-{name}.bin"), {"walk": str(walk), "made": name, "at": __import__("datetime").datetime.utcnow().isoformat() + "Z", "numbers": numbers}, layers)
    json.dump({"walk": str(walk), "made": name, "numbers": numbers, "layers": h["layers"], "middle": h["middle"]}, open(os.path.join(out, f"reference-{name}.json"), "w"))
    print(f"  FOR THE PAGE: reference-{name}.bin, {os.path.getsize(os.path.join(out, f'reference-{name}.bin')) / 1e6:.1f} MB, " + "; ".join(f"{l['name']} {l['n']:,}" for l in h["layers"]) + ".")
    return 0


def focal_of(twin, W, H):
    """The camera's focal length in the video's own pixels, from the pictures' projections (ARCore's, for the screen):
    a picture is the screen's view of the camera's frame, filling the screen's height, so the frame's long side is the
    picture's height. -> pixels, or 0 when the keys do not say."""
    fs = []
    for n in sorted(x for x in os.listdir(twin) if re.fullmatch(r"keys-\d+\.json", x)):
        for k in json.load(open(os.path.join(twin, n))):
            try:
                P = np.asarray(k["proj"], np.float64).reshape(4, 4).T
                fs.append(P[1, 1] * k["h"] / 2 * max(W, H) / k["h"])
            except Exception:
                pass
    return float(np.median(fs)) if fs else 0.0


def main():
    a = sys.argv[1:]
    kv = {x.split("=", 1)[0]: x.split("=", 1)[1] for x in a if "=" in x}
    pos = [x for x in a if "=" not in x]
    if len(pos) >= 2 and pos[0] == "probe":
        do_probe(pos[1]); return 0
    if len(pos) >= 3 and pos[0] == "frames":
        P, v, n = frames(pos[1], pos[2], float(kv.get("fps", 4)), int(kv.get("width", 0)))
        print(f"  FRAMES: {n:,} at {float(kv.get('fps', 4)):g} a second from the {v['w']} x {v['h']} stream.")
        return 0
    if len(pos) >= 2 and pos[0] == "size":      # the largest picture stream's size, "W H" (the one the frames are cut from)
        v = best_stream(probe(pos[1]))
        print(f"{v['w']} {v['h']}" if v else "0 0")
        return 0
    if len(pos) >= 4 and pos[0] == "focal":
        print(f"{focal_of(pos[1], int(pos[2]), int(pos[3])):.1f}")
        return 0
    if len(pos) >= 3 and pos[0] == "sfm":
        do_sfm(pos[1], pos[2], vocab=kv.get("vocab"), focal=float(kv.get("focal", 0))); return 0
    if len(pos) >= 4 and pos[0] == "align":
        return do_align(pos[1], pos[2], pos[3], float(kv.get("fps", 4)), kv.get("dense"), kv.get("name", "colmap"), kv.get("walk", ""), kv.get("dense_frame") == "walk", kv.get("dense_say"), kv.get("own", "1") != "0", kv.get("cameras", "video"), kv.get("erased"), kv.get("fill"), kv.get("over"))
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
