"""
A WALK'S VIDEO SOLVED TOGETHER, ON MODAL (core session, 2026-12-16; docs/SCAN-PLAN.md 195; scan/tools/video_ref.py has
the why and how the result is laid on the walk). Run by workflow S10 with where=modal. PAID: the AR allotment
(CLAUDE.md), its running total kept in docs/SCAN-PLAN.md.

    modal run scan/tools/video_ref_modal.py --mp4 rec/recording.mp4 --out model --fps 4 --dense no --tag <walk>

Three steps, each on the machine it needs, sharing one private volume (lawn-scan-video/<tag>/):
  match   (GPU, minutes)   frames from the video; COLMAP's features; neighbours in time matched, and places come back
                           to found by a vocabulary of picture words and matched too (loop closure)
  solve   (processors)     every camera and point solved together (COLMAP's mapper); the largest piece kept
  dense   (GPU, optional)  each frame's depth from its neighbours (PatchMatch stereo), kept only where frames agree,
                           fused to one cloud

Out, in --out: images.txt (each frame's pose; COLMAP's own format, the 2D points left out), points.npz (the matched
points: xyz, rgb, err px, seen frames), cameras.txt, and with dense fused.ply (one point a 2 cm cube), plus run.json
(counts and seconds). The log carries counts and seconds only: no frame names, no pictures.
"""
import json
import os
import struct
import subprocess
import sys
import time

import modal

GPU = os.environ.get("MODAL_GPU", "L4")
app = modal.App("lawn-scan-video")
vol = modal.Volume.from_name("lawn-scan-video", create_if_missing=True)
image = (
    modal.Image.from_registry("colmap/colmap:latest", add_python="3.11")
    .entrypoint([])
    .apt_install("ffmpeg", "curl")
    .pip_install("numpy<2")
)
ROOT = "/v"


def sh(args, log, timeout=None, watch=None, tick=None):
    """A command, its output kept in a file on the volume (COLMAP names every frame as it goes). `watch` = (folder,
    what): how many files the folder holds is said every minute, so a long step shows it is alive. -> seconds."""
    import re
    t0 = time.time()
    what = args[1] if len(args) > 1 and args[0] == "colmap" else args[0]
    print(f"    {what}: begun", flush=True)
    with open(log, "ab") as f:
        f.write((" ".join(args) + "\n").encode())
        f.flush()
        p = subprocess.Popen(args, stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, QT_QPA_PLATFORM="offscreen"))
        said = time.time()
        while p.poll() is None:
            time.sleep(2)
            if timeout and time.time() - t0 > timeout:
                p.kill()
                raise RuntimeError(f"{what} stopped after {timeout / 60:.0f} min")
            if time.time() - said >= 60:
                said = time.time()
                if tick:
                    try:
                        tick()
                    except Exception:
                        pass
                n = ""
                if watch and os.path.isdir(watch[0]):
                    n = f", {sum(len(fs) for _, _, fs in os.walk(watch[0])):,} {watch[1]}"
                print(f"    {what}: {(time.time() - t0) / 60:.0f} min{n}", flush=True)
    if p.returncode != 0:
        tail = subprocess.run(["tail", "-n", "12", log], capture_output=True, text=True).stdout
        raise RuntimeError(f"{what} failed ({p.returncode}): " + re.sub(r"f\d{6}\.jpg", "a frame", tail)[-1200:])
    print(f"    {what}: {time.time() - t0:.0f} s", flush=True)
    return time.time() - t0


def colmap_help(cmd):
    r = subprocess.run(["colmap", cmd, "-h"], capture_output=True, text=True, env=dict(os.environ, QT_QPA_PLATFORM="offscreen"))
    return (r.stdout or "") + (r.stderr or "")


@app.function(image=image, gpu=GPU, volumes={ROOT: vol}, timeout=60 * 60, cpu=8.0, memory=16384)
def match(tag: str, fps: float, width: int, seconds: int, focal: float = 0.0, feats: int = 8192, frames_from: str = "") -> dict:
    d = f"{ROOT}/{tag}"
    fr, db, log = f"{d}/frames", f"{d}/db.db", f"{d}/log.txt"
    subprocess.run(["rm", "-rf", fr, db, f"{d}/sparse", f"{d}/snap", f"{d}/dense", log, f"{d}/out"])
    os.makedirs(fr, exist_ok=True)
    out = {}
    if frames_from:
        return match_again(tag, frames_from, feats, out)
    # the video's largest picture stream, as the camera took it
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f"{d}/recording.mp4"], capture_output=True, text=True).stdout or "{}")
    vids = [s for s in pr.get("streams", []) if s.get("codec_type") == "video"]
    if not vids:
        raise RuntimeError("no video in the recording")
    v = max(vids, key=lambda s: (s.get("width") or 0) * (s.get("height") or 0))
    vf = f"fps={fps}" + (f",scale={width}:-2" if width and width < (v.get("width") or 0) else "")
    t = sh(["ffmpeg", "-v", "error", "-noautorotate"] + (["-t", str(seconds)] if seconds else []) + ["-i", f"{d}/recording.mp4", "-map", f"0:{v['index']}", "-vf", vf, "-q:v", "2", f"{fr}/f%06d.jpg"], log)
    n = len(os.listdir(fr))
    out.update(frames=n, stream=[v.get("width"), v.get("height")], frames_s=round(t))
    # how many frames a second these are, kept with them: laid on a walk at another rate the frames' moments are
    # wrong and the fit goes somewhere else without a word (2026-12-17: the 5-a-second clip asked for at 4)
    open(f"{d}/fps.txt", "w").write(str(fps))
    ver = subprocess.run(["colmap", "help"], capture_output=True, text=True).stdout.split("\n")[0][:80]
    out["colmap"] = ver
    hx = colmap_help("feature_extractor")
    gpu_x = "--FeatureExtraction.use_gpu" if "FeatureExtraction.use_gpu" in hx else "--SiftExtraction.use_gpu"
    print(f"    {n:,} frames; {ver}", flush=True)
    # THE CAMERA: one for every frame; with the phone's own focal length to start from, a simple lens is steadier
    # than eight numbers found from nothing (the frames may have been shrunk: the focal length with them)
    fw = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", sorted(os.path.join(fr, x) for x in os.listdir(fr))[0]], capture_output=True, text=True).stdout.strip().split(",")[0] or 0)
    fh = round(fw * (v.get("height") or 0) / max(1, v.get("width") or 1))
    k = fw / max(1, v.get("width") or 1)
    cam = ["--ImageReader.camera_model", "SIMPLE_RADIAL", "--ImageReader.camera_params", f"{focal * k},{fw / 2},{fh / 2},0"] if focal > 0 and fw else ["--ImageReader.camera_model", "OPENCV"]
    out["camera"] = "the phone's focal length to start from" if focal > 0 and fw else "found from nothing"
    t = sh(["colmap", "feature_extractor", "--database_path", db, "--image_path", fr, "--ImageReader.single_camera", "1"] + cam + [gpu_x, "1", "--SiftExtraction.max_num_features", str(feats)], log)
    out["features_s"] = round(t)
    match_frames(d, db, log, out)
    vol.commit()
    return out


def match_frames(d, db, log, out):
    """Neighbours in time matched, and places come back to found by a vocabulary of picture words and matched too."""
    hm = colmap_help("sequential_matcher")
    gpu_m = "--FeatureMatching.use_gpu" if "FeatureMatching.use_gpu" in hm else "--SiftMatching.use_gpu"
    base = ["colmap", "sequential_matcher", "--database_path", db, gpu_m, "1", "--SequentialMatching.overlap", "15", "--SequentialMatching.quadratic_overlap", "1"]
    loop = ["--SequentialMatching.loop_detection", "1", "--SequentialMatching.loop_detection_period", "5", "--SequentialMatching.loop_detection_num_images", "40"]
    how = None
    # the vocabulary: this COLMAP's own (it fetches its default by itself), else the older file, else none
    for name, extra in (("its own vocabulary", []), ("the older vocabulary file", ["old"]), (None, None)):
        try:
            if name is None:
                t = sh(base, log); how = "NOT TIED: no vocabulary could be used (neighbours in time only)"
            elif extra == ["old"]:
                vt = f"{d}/vocab.bin"
                if not os.path.exists(vt):
                    subprocess.run(["curl", "-sS", "-L", "--max-time", "300", "-o", vt, "https://demuc.de/colmap/vocab_tree_flickr100K_words32K.bin"])
                t = sh(base + loop + ["--SequentialMatching.vocab_tree_path", vt], log); how = f"tied by {name}"
            else:
                t = sh(base + loop, log); how = f"tied by {name}"
            break
        except RuntimeError as e:
            out.setdefault("match_tries", []).append(str(e)[:200])
    out.update(match_s=round(t), places_come_back_to=how)


def match_again(tag, src, feats, out):
    """THE FRAMES OF ANOTHER NAME MATCHED AGAIN WITH WHAT CAN MOVE LEFT OUT (2026-12-19). The frames, their rate and
    the masks (video_dense_modal.things: masks/<frame>.png, black where no feature is to be taken) are copied from
    `src`; the camera starts from the lens `src`'s solve ended on. A car that moved between two passes then gives no
    point to tie the passes wrongly by."""
    a, d = f"{ROOT}/{src}", f"{ROOT}/{tag}"
    fr, db, log, mk = f"{d}/frames", f"{d}/db.db", f"{d}/log.txt", f"{d}/masks"
    vol.reload()
    if not os.path.isdir(f"{a}/frames"):
        raise RuntimeError("no frames under that name")
    subprocess.run(["rm", "-rf", fr, mk]); subprocess.run(["cp", "-r", f"{a}/frames", fr], check=True)
    if os.path.exists(f"{a}/fps.txt"):
        subprocess.run(["cp", f"{a}/fps.txt", f"{d}/fps.txt"], check=True)
    n = len(os.listdir(fr))
    out.update(frames=n, frames_from="another name's")
    cam = ["--ImageReader.camera_model", "OPENCV"]; out["camera"] = "found from nothing"
    try:
        c = [x.split() for x in open(f"{a}/out/cameras.txt") if not x.startswith("#") and x.strip()][0]
        if c[1] == "SIMPLE_RADIAL":
            cam = ["--ImageReader.camera_model", "SIMPLE_RADIAL", "--ImageReader.camera_params", ",".join(c[4:8])]
            out["camera"] = "the lens the earlier solve ended on"
    except Exception:
        pass
    masks = []
    if os.path.isdir(f"{a}/masks") and os.listdir(f"{a}/masks"):
        subprocess.run(["cp", "-r", f"{a}/masks", mk], check=True)
        masks = ["--ImageReader.mask_path", mk]
    out["frames_with_a_mask"] = len(os.listdir(mk)) if masks else 0
    hx = colmap_help("feature_extractor")
    gpu_x = "--FeatureExtraction.use_gpu" if "FeatureExtraction.use_gpu" in hx else "--SiftExtraction.use_gpu"
    print(f"    {n:,} frames from the other name; {out['frames_with_a_mask']:,} of them with a mask", flush=True)
    t = sh(["colmap", "feature_extractor", "--database_path", db, "--image_path", fr, "--ImageReader.single_camera", "1"] + cam + masks + [gpu_x, "1", "--SiftExtraction.max_num_features", str(feats)], log)
    out["features_s"] = round(t)
    match_frames(d, db, log, out)
    vol.commit()
    return out


@app.function(image=image, gpu=GPU, volumes={ROOT: vol}, timeout=4 * 60 * 60, cpu=8.0, memory=24576)
def register_match(tag: str, base: str, src: str = "", first: int = 0, count: int = 0, feats: int = 3000, fps: float = 4.0, width: int = 0) -> dict:
    """ANOTHER WALK'S FRAMES MATCHED TO A SOLVE THAT IS TO STAY AS IT IS (2026-12-21, the owner: "Could we get another
    walk that fills the gaps but doesn't write over what has been locked in?"). Under `tag`: the frames and the
    matches of `base` (the solve that stays) copied, and the new frames beside them in frames/new/, taken from
    another name's frames (`src`, `count` of them from the `first`: a walk already on the volume) or cut from
    <tag>/recording.mp4. The new frames get their own camera (starting from the lens their own solve, or the base's,
    ended on), their features found, and are matched (a) each to the 15 after it and to those 2, 4, ... 64 on, and
    (b) each to the 60 frames of ALL of them that the vocabulary of picture words says look most like it: that is
    what ties another day to this one. Nothing of the base's own matches is touched. -> counts, and how the new
    frames are tied to the old."""
    import re
    import sqlite3
    d, b = f"{ROOT}/{tag}", f"{ROOT}/{base}"
    vol.reload()
    if not os.path.exists(f"{b}/db.db") or not os.path.exists(f"{b}/best.txt"):
        raise RuntimeError("the solve to stay is not there")
    # ALREADY MATCHED UNDER THIS NAME TO THIS SOLVE: kept, so a placing that was cut off can be taken up from its
    # snapshots (matching again would wipe them). To match afresh, another name.
    done = f"{d}/matched.json"
    if os.path.exists(done):
        try:
            was = json.load(open(done))
            if was.get("base") == base:
                was["kept_from_an_earlier_try"] = True
                print("    matched before under this name to this solve: kept as it is", flush=True)
                return was
        except Exception:
            pass
    rec = f"{d}/recording.mp4"
    keep = None
    if os.path.exists(rec):
        keep = f"{ROOT}/{tag}.recording.mp4"; os.replace(rec, keep)
    subprocess.run(["rm", "-rf", d]); os.makedirs(d)
    if keep:
        os.replace(keep, rec)
    fr, db, log = f"{d}/frames", f"{d}/db.db", f"{d}/log.txt"
    t0 = time.time()
    subprocess.run(["cp", "-r", f"{b}/frames", fr], check=True)
    subprocess.run(["cp", f"{b}/db.db", db], check=True)
    os.makedirs(f"{fr}/new")
    out = {"old_frames": len([x for x in os.listdir(fr) if x.endswith(".jpg")])}
    cam_from = b
    if src:
        a = f"{ROOT}/{src}"
        names = sorted(x for x in os.listdir(f"{a}/frames") if x.endswith(".jpg"))[first:(first + count) if count else None]
        for x in names:
            subprocess.run(["cp", f"{a}/frames/{x}", f"{fr}/new/{x}"], check=True)
        cam_from = a
        out["new_from"] = "another name's frames"
    elif os.path.exists(rec):
        pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", rec], capture_output=True, text=True).stdout or "{}")
        v = max((s_ for s_ in pr.get("streams", []) if s_.get("codec_type") == "video"), key=lambda s_: (s_.get("width") or 0) * (s_.get("height") or 0))
        vf = f"fps={fps}" + (f",scale={width}:-2" if width and width < (v.get("width") or 0) else "")
        sh(["ffmpeg", "-v", "error", "-noautorotate"] + (["-t", str(count / fps)] if count else []) + ["-i", rec, "-map", f"0:{v['index']}", "-vf", vf, "-q:v", "2", f"{fr}/new/f%06d.jpg"], log)
        open(f"{d}/fps-new.txt", "w").write(str(fps))
        out["new_from"] = "its own recording"
    else:
        raise RuntimeError("no new frames: neither another name's nor a recording")
    new = sorted(x for x in os.listdir(f"{fr}/new") if x.endswith(".jpg"))
    out["new_frames"] = len(new)
    with open(f"{d}/new.txt", "w") as f:
        f.write("\n".join("new/" + x for x in new) + "\n")
    cam = ["--ImageReader.camera_model", "OPENCV"]; out["camera"] = "found from nothing"
    try:
        c = [x.split() for x in open(f"{cam_from}/out/cameras.txt") if not x.startswith("#") and x.strip()][0]
        if c[1] == "SIMPLE_RADIAL":
            cam = ["--ImageReader.camera_model", "SIMPLE_RADIAL", "--ImageReader.camera_params", ",".join(c[4:8])]
            out["camera"] = "the lens an earlier solve ended on"
    except Exception:
        pass
    hx = colmap_help("feature_extractor")
    gpu_x = "--FeatureExtraction.use_gpu" if "FeatureExtraction.use_gpu" in hx else "--SiftExtraction.use_gpu"
    lst = "--image_list_path" if "--image_list_path" in hx else "--ImageReader.image_list_path"
    print(f"    {len(new):,} new frames beside {out['old_frames']:,} that stay ({time.time() - t0:.0f} s to copy)", flush=True)
    out["features_s"] = round(sh(["colmap", "feature_extractor", "--database_path", db, "--image_path", fr, lst, f"{d}/new.txt", "--ImageReader.single_camera", "1"] + cam + [gpu_x, "1", "--SiftExtraction.max_num_features", str(feats)], log))
    # (a) the new frames among themselves, neighbours in time
    with open(f"{d}/pairs.txt", "w") as f:
        for i in range(len(new)):
            for j in list(range(1, 16)) + [32, 64]:
                if i + j < len(new):
                    f.write(f"new/{new[i]} new/{new[i + j]}\n")
    hm = colmap_help("matches_importer")
    gpu_m = "--FeatureMatching.use_gpu" if "FeatureMatching.use_gpu" in hm else "--SiftMatching.use_gpu"
    out["match_new_s"] = round(sh(["colmap", "matches_importer", "--database_path", db, "--match_list_path", f"{d}/pairs.txt", "--match_type", "pairs", gpu_m, "1"], log))
    # (b) each new frame to the frames of all that look most like it
    hv = colmap_help("vocab_tree_matcher")
    gpu_v = "--FeatureMatching.use_gpu" if "FeatureMatching.use_gpu" in hv else "--SiftMatching.use_gpu"
    basev = ["colmap", "vocab_tree_matcher", "--database_path", db, gpu_v, "1", "--VocabTreeMatching.num_images", "60", "--VocabTreeMatching.match_list_path", f"{d}/new.txt"]
    how = None
    for name in ("its own vocabulary", "the older vocabulary file"):
        try:
            if name == "its own vocabulary":
                t = sh(basev, log)
            else:
                vt = f"{d}/vocab.bin"
                subprocess.run(["curl", "-sS", "-L", "--max-time", "300", "-o", vt, "https://demuc.de/colmap/vocab_tree_flickr100K_words32K.bin"])
                t = sh(basev + ["--VocabTreeMatching.vocab_tree_path", vt], log)
            how = name; out["match_old_s"] = round(t)
            break
        except RuntimeError as e:
            out.setdefault("match_tries", []).append(str(e)[:200])
    out["tied_to_the_old_by"] = how or "NOTHING: no vocabulary could be used"
    # how the new frames are tied to the old: pairs of one new and one old frame that passed the two-view check
    con = sqlite3.connect(db)
    isnew = {int(i): nm.startswith("new/") for i, nm in con.execute("SELECT image_id, name FROM images")}
    M = 2147483647
    best_ = {}
    for pid, rows in con.execute("SELECT pair_id, rows FROM two_view_geometries"):
        i, j = int(pid) // M, int(pid) % M
        if isnew.get(i) != isnew.get(j) and rows:
            k = i if isnew.get(i) else j
            best_[k] = max(best_.get(k, 0), int(rows))
    con.close()
    nn = sum(1 for v_ in isnew.values() if v_)
    vals = sorted(best_.values())
    out["new_frames_tied_to_an_old_one"] = {"with_15_matches_or_more": sum(1 for v_ in vals if v_ >= 15), "with_50_or_more": sum(1 for v_ in vals if v_ >= 50), "of": nn,
                                             "best_tie_middle": vals[len(vals) // 2] if vals else 0}
    print(f"    HOW THE NEW FRAMES ARE TIED TO THE OLD (a pair of one new and one old frame that passed the two-view check): of {nn:,} new frames, {out['new_frames_tied_to_an_old_one']['with_15_matches_or_more']:,} have an old frame with 15 matched points or more, {out['new_frames_tied_to_an_old_one']['with_50_or_more']:,} with 50 or more; the best tie of a new frame holds {out['new_frames_tied_to_an_old_one']['best_tie_middle']} matched points in the middle. Tied by {out['tied_to_the_old_by']}.", flush=True)
    out["base"] = base
    with open(f"{d}/matched.json", "w") as f:
        json.dump(out, f)
    vol.commit()
    return out


@app.function(image=image, volumes={ROOT: vol}, timeout=6 * 60 * 60, cpu=16.0, memory=32768)
def register_solve(tag: str, base: str) -> dict:
    """THE NEW FRAMES PLACED, THE OLD ONES HELD STILL: COLMAP's mapper taken up from the base's solved model with its
    cameras fixed, adding the frames in frames/new/. The base's own folder is not written to. -> counts, and where
    the new cameras came to stand against the old path."""
    import numpy as np
    d, b = f"{ROOT}/{tag}", f"{ROOT}/{base}"
    vol.reload()
    fr, db, log, sp = f"{d}/frames", f"{d}/db.db", f"{d}/log.txt", f"{d}/sparse/0"
    best = open(f"{b}/best.txt").read().strip()
    snap = f"{d}/snap"
    begun = sorted(x for x in os.listdir(snap) if os.path.exists(os.path.join(snap, x, "images.bin"))) if os.path.isdir(snap) else []
    subprocess.run(["rm", "-rf", f"{d}/sparse"]); os.makedirs(sp); os.makedirs(snap, exist_ok=True)
    hm = colmap_help("mapper")
    has = lambda o: ("--" + o) in hm
    fix = next((o for o in ("Mapper.fix_existing_frames", "Mapper.fix_existing_images") if has(o)), None)
    if fix is None:
        raise RuntimeError("this COLMAP's mapper cannot hold the cameras it is given still")
    # taken up from what an earlier try of this placing kept, if it was cut off; else from the solve that stays
    args = ["colmap", "mapper", "--database_path", db, "--image_path", fr, "--input_path", os.path.join(snap, begun[-1]) if begun else best, "--output_path", sp, "--Mapper.num_threads", "16", "--" + fix, "1"]
    # THE WHOLE-MODEL ADJUSTMENT ONLY WHEN THE MODEL HAS TREBLED, which a walk added to one of 4,658 frames never
    # brings about (2026-12-21: 600 frames took 45 min at "each quarter grown", most of it adjusting 870,000 points
    # round cameras that are held still; the new frames are held by the old ones and by their own neighbours).
    for o, v in (("Mapper.ba_global_frames_ratio", "3"), ("Mapper.ba_global_images_ratio", "3"), ("Mapper.ba_global_points_ratio", "3"), ("Mapper.ba_global_max_refinements", "1"),
                 ("Mapper.ba_global_max_num_iterations", "15")):
        if has(o):
            args += ["--" + o, v]
    if has("Mapper.snapshot_path"):
        args += ["--Mapper.snapshot_path", snap]
        for o in ("Mapper.snapshot_frames_freq", "Mapper.snapshot_images_freq"):
            if has(o):
                args += ["--" + o, "400"]

    def prune():
        ks = sorted(x for x in os.listdir(snap) if os.path.exists(os.path.join(snap, x, "images.bin")))
        for x in ks[:-2]:
            subprocess.run(["rm", "-rf", os.path.join(snap, x)])
        if (ks[-1] if ks else "") != prune.last:
            prune.last = ks[-1] if ks else ""; vol.commit()
            if ks:
                # HOW FAR IT HAS COME, said each time a snapshot is kept: a placing that is cut off by the runner's
                # clock (2026-12-22: 5 h of mapper and not a word of how many frames stood) can be judged
                print(f"    mapper: kept so far, {count(os.path.join(snap, ks[-1])) - n_old:,} of the new frames with a camera", flush=True)
    count = lambda m_: struct.unpack_from("<Q", open(os.path.join(m_, "images.bin"), "rb").read(8), 0)[0]
    n_old = count(best)
    prune.last = begun[-1] if begun else ""
    if begun:
        print(f"    mapper: taken up from an earlier try of this placing, which had {count(os.path.join(snap, begun[-1])) - n_old:,} of the new frames with a camera", flush=True)
    out = {"held_still_by": fix, "taken_up_from_an_earlier_try": bool(begun), "solve_s": round(sh(args, log, tick=prune))}
    # where every camera came to stand
    bts = open(f"{sp}/images.bin", "rb").read()
    m = struct.unpack_from("<Q", bts, 0)[0]
    o = 8
    old, new = {}, {}
    for _ in range(m):
        q = struct.unpack_from("<I4d3dI", bts, o); o += 64
        e = bts.index(b"\0", o); name = bts[o:e].decode(); o = e + 1
        c = struct.unpack_from("<Q", bts, o)[0]; o += 8 + 24 * c
        w, x, y, z = q[1:5]
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        C = -R.T @ np.array(q[5:8])
        (new if name.startswith("new/") else old)[name] = C
    # the old cameras, as they were: did any move?
    b0 = open(f"{best}/images.bin", "rb").read()
    m0 = struct.unpack_from("<Q", b0, 0)[0]
    o = 8; moved = []
    for _ in range(m0):
        q = struct.unpack_from("<I4d3dI", b0, o); o += 64
        e = b0.index(b"\0", o); name = b0[o:e].decode(); o = e + 1
        c = struct.unpack_from("<Q", b0, o)[0]; o += 8 + 24 * c
        w, x, y, z = q[1:5]
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        if name in old:
            moved.append(float(np.linalg.norm(old[name] - (-R.T @ np.array(q[5:8])))))
    ks = sorted(old)
    Co = np.array([old[k] for k in ks])
    step = float(np.median(np.linalg.norm(np.diff(Co, axis=0), axis=1))) if len(Co) > 2 else 1.0
    nall = len([x for x in os.listdir(f"{fr}/new") if x.endswith(".jpg")])
    out.update(old_frames=len(old), old_frames_moved_most_steps=round(max(moved) / step, 4) if moved else None, new_frames=nall, new_frames_placed=len(new))
    say = f"    THE NEW FRAMES PLACED, THE OLD HELD STILL ({fix}): {len(new):,} of {nall:,} new frames given a camera; of the {len(old):,} old cameras the one that moved most moved {out['old_frames_moved_most_steps']} of a step of the old path (a step: the middle distance between two old frames that follow, about 8 in)."
    if len(new) >= 3:
        kn = sorted(new)
        Cn = np.array([new[k] for k in kn])
        far = np.array([float(np.min(np.linalg.norm(Co - c_, axis=1))) for c_ in Cn]) / step
        num = np.array([int("".join(ch for ch in k.split("/")[-1] if ch.isdigit())) for k in kn])
        g = np.diff(num)
        st = np.linalg.norm(np.diff(Cn, axis=0), axis=1)[g == 1] / step
        out.update(new_from_old_path_steps=[round(float(np.percentile(far, p_)), 1) for p_ in (50, 90, 100)], new_step_steps=[round(float(np.percentile(st, p_)), 2) for p_ in (50, 95, 100)] if len(st) else None)
        say += f" The new cameras stand, from the old path's nearest camera, {out['new_from_old_path_steps'][0]} steps in the middle, {out['new_from_old_path_steps'][1]} on 90%, the farthest {out['new_from_old_path_steps'][2]}. One new frame to the next: {out['new_step_steps']} steps (middle, 95%, longest): a walk moves a step or so a frame; a jump of ten is a frame put somewhere else."
    print(say, flush=True)
    with open(f"{d}/best.txt", "w") as f:
        f.write(sp)
    vol.commit()
    return out


@app.function(image=image, volumes={ROOT: vol}, timeout=60 * 60, cpu=4.0, memory=8192)
def clone(src: str, dst: str) -> dict:
    """What was matched under one name, copied to another (the frames and the matches; nothing solved), so the same
    matches can be solved a second way beside the first: two solves that agree are the check of a solve."""
    a, b = f"{ROOT}/{src}", f"{ROOT}/{dst}"
    if not os.path.exists(f"{a}/db.db"):
        raise RuntimeError("nothing matched under that name")
    subprocess.run(["rm", "-rf", b])
    os.makedirs(b)
    subprocess.run(["cp", "-r", f"{a}/frames", f"{b}/frames"], check=True)
    subprocess.run(["cp", f"{a}/db.db", f"{b}/db.db"], check=True)
    if os.path.exists(f"{a}/fps.txt"):
        subprocess.run(["cp", f"{a}/fps.txt", f"{b}/fps.txt"], check=True)
    vol.commit()
    return {"frames": len(os.listdir(f"{b}/frames")), "matches_mb": round(os.path.getsize(f"{b}/db.db") / 1e6)}


@app.function(image=image, volumes={ROOT: vol}, timeout=60 * 60, cpu=4.0, memory=16384)
def mend(tag: str, src: str, gone: list, apart: int = 64) -> dict:
    """THE FRAMES A SOLVE PUT SOMEWHERE ELSE, TAKEN OUT AND LEFT TO BE PLACED AGAIN FROM THEIR NEIGHBOURS IN TIME
    (2026-12-19, SCAN-PLAN 204-205: four stretches of the first whole capture sat 10 ft off, all the same way, each
    well tied to other passes: tied to the wrong place). Under `tag` (cloned from `src`: frames and matches):
      - `src`'s solved model with the frames numbered in `gone` deleted (COLMAP's image_deleter), kept as the solve
        to take up from (snap/, as a solve cut off leaves it);
      - in the matches, every tie between one of those frames and a frame more than `apart` frames away in time is
        deleted: what misplaced them was a tie to another pass, and from the video alone the good far ties of those
        frames cannot be told from the bad. Their neighbours in time still hold them at both ends.
    solve() then takes it up: the mapper places every frame not in the model. -> counts.
    `apart` 0: NO TIE IS CUT (the second mend, 2026-12-19: with the far ties cut, two stretches of three came back
    right and the third, held by its neighbours in time alone, drifted off the same 10 ft; so it is taken out again
    and placed with the matches whole, the passes it is tied to now standing where they should)."""
    import re
    import sqlite3
    a, d = f"{ROOT}/{src}", f"{ROOT}/{tag}"
    fr, db, log, snap = f"{d}/frames", f"{d}/db.db", f"{d}/log.txt", f"{d}/snap"
    vol.reload()
    best = open(f"{a}/best.txt").read().strip()
    names = sorted(x for x in os.listdir(fr) if x.endswith(".jpg"))
    num = lambda nm: int(re.search(r"(\d+)\.jpg$", nm).group(1))
    S = {int(g) for g in gone}
    out = {"frames": len(names), "taken_out": len(S)}
    if "image_deleter" not in subprocess.run(["colmap", "help"], capture_output=True, text=True).stdout:
        raise RuntimeError("this COLMAP has no image_deleter")
    with open(f"{d}/gone.txt", "w") as f:
        f.write("\n".join(nm for nm in names if num(nm) in S) + "\n")
    subprocess.run(["rm", "-rf", snap, f"{d}/sparse", f"{d}/out"])
    keep = f"{snap}/0000000000"
    os.makedirs(keep)
    sh(["colmap", "image_deleter", "--input_path", best, "--output_path", keep, "--image_names_path", f"{d}/gone.txt"], log)
    with open(os.path.join(keep, "images.bin"), "rb") as fh:
        out["left_in_the_model"] = struct.unpack("<Q", fh.read(8))[0]
    with open(f"{d}/snap-of.txt", "w") as f:
        f.write(f"{len(names)} of every 1")
    # the ties of those frames to frames far away in time
    con = sqlite3.connect(db)
    ids = {int(i): num(nm) for i, nm in con.execute("SELECT image_id, name FROM images") if re.search(r"(\d+)\.jpg$", nm)}
    M = 2147483647
    cut = {}
    for table in ("two_view_geometries", "matches"):
        pairs = [int(r[0]) for r in con.execute(f"SELECT pair_id FROM {table}")]
        bad = []
        for pid in (pairs if apart > 0 else []):
            i, j = pid // M, pid % M
            if i not in ids or j not in ids:
                continue
            if (ids[i] in S or ids[j] in S) and abs(ids[i] - ids[j]) > apart:
                bad.append((pid,))
        con.executemany(f"DELETE FROM {table} WHERE pair_id = ?", bad)
        cut[table] = [len(bad), len(pairs)]
    con.commit(); con.close()
    out["ties_cut"] = cut
    print(f"    MENDING: {len(S):,} frames taken out of the model ({out['left_in_the_model']:,} left in); of {cut['two_view_geometries'][1]:,} pairs of frames tied, " + (f"{cut['two_view_geometries'][0]:,} cut (one of the frames taken out, the other more than {apart} frames away)" if apart > 0 else "none cut (the matches whole: the frames are placed again with their ties to other passes)"), flush=True)
    vol.commit()
    return out


@app.function(image=image, volumes={ROOT: vol}, timeout=5 * 60 * 60, cpu=16.0, memory=32768)
def solve(tag: str, how: str = "mapper", every: int = 1, tol: float = 1.0) -> dict:
    """EVERY-SECOND-FRAME DID NOT HOLD on the wooded lot (S10 49960335232: 554 of 2,475 frames given a camera, then no
    frame more could be added; the same walk at every frame was adding them steadily). So `every` stays 1 there, and
    the saving is the rest of what is below.
    EVERY (2026-12-17): the second lot's 21 min walk at 4 frames a second is about 5,000 frames, and the solve had
    placed 2,040 of them after 100 min, each 250 slower than the last (S10 49939338113, stopped: it could not have
    ended inside five hours). So a long walk is solved on every `every`-th frame of what was matched (neighbours in
    time were matched 15 deep, so every second frame is still tied to seven after it and to the places it comes back
    to), the whole-model adjustment is run when the model has grown by a quarter and not by a tenth, and what is
    solved so far is KEPT every 400 frames (snap/), so a solve that is cut off is taken up from there and not begun
    again. A solve of fewer than 1,500 frames is run as before."""
    import numpy as np
    d = f"{ROOT}/{tag}"
    fr, db, log, sp, snap = f"{d}/frames", f"{d}/db.db", f"{d}/log.txt", f"{d}/sparse", f"{d}/snap"
    out = {"how": how}
    names = sorted(x for x in os.listdir(fr) if x.endswith(".jpg"))[::max(1, every)]
    out["frames_to_solve"] = len(names)
    mark = f"{len(names)} of every {max(1, every)}"
    begun = sorted(x for x in os.listdir(snap) if os.path.exists(os.path.join(snap, x, "images.bin"))) if os.path.isdir(snap) else []
    same = begun and os.path.exists(f"{d}/snap-of.txt") and open(f"{d}/snap-of.txt").read().strip() == mark
    if not same:
        subprocess.run(["rm", "-rf", sp, snap])
        begun = []
    os.makedirs(sp, exist_ok=True); os.makedirs(snap, exist_ok=True)
    with open(f"{d}/snap-of.txt", "w") as f:
        f.write(mark)
    if how == "global" and "global_mapper" in subprocess.run(["colmap", "help"], capture_output=True, text=True).stdout:
        t = sh(["colmap", "global_mapper", "--database_path", db, "--image_path", fr, "--output_path", sp], log, timeout=200 * 60)
    else:
        out["how"] = "mapper"
        hm = colmap_help("mapper")
        has = lambda o: ("--" + o) in hm
        args = ["colmap", "mapper", "--database_path", db, "--image_path", fr, "--output_path", sp, "--Mapper.num_threads", "16", "--Mapper.multiple_models", "0",
                "--Mapper.ba_global_function_tolerance", "0.000001"]
        # THE MAPPER'S LIMITS ARE IN PIXELS (4 px to keep a sighting, 12 to place a camera), whatever the frame's size:
        # a frame three times as wide holds the same blur and the same skew of a turning phone in three times the
        # pixels. `tol` multiplies them (2026-12-18: at 1920 across the test capture's model fell apart at each
        # adjustment, its sightings thrown out; at 960 it held).
        if tol and abs(tol - 1.0) > 1e-6:
            for o, v in (("Mapper.filter_max_reproj_error", 4.0), ("Mapper.abs_pose_max_error", 12.0), ("Mapper.init_max_error", 4.0),
                         ("Mapper.tri_merge_max_reproj_error", 4.0), ("Mapper.tri_complete_max_reproj_error", 4.0)):
                if has(o):
                    args += ["--" + o, f"{v * tol:g}"]
            out["limits_times"] = tol
        if every > 1:
            with open(f"{d}/solve-list.txt", "w") as f:
                f.write("\n".join(names) + "\n")
            o = next((x for x in ("image_list_path", "Mapper.image_list_path", "image_names_path") if has(x)), None)
            if o is None:
                raise RuntimeError("this COLMAP's mapper takes no list of frames to solve")
            args += ["--" + o, f"{d}/solve-list.txt"]
        if len(names) >= 1500:
            for o, v in (("Mapper.ba_global_frames_ratio", "1.25"), ("Mapper.ba_global_images_ratio", "1.25"), ("Mapper.ba_global_points_ratio", "1.25"), ("Mapper.ba_global_max_refinements", "2"),
                         ("Mapper.ba_global_max_num_iterations", "30")):
                if has(o):
                    args += ["--" + o, v]
            out["long"] = "the whole-model adjustment at each quarter grown"
        if has("Mapper.snapshot_path"):
            args += ["--Mapper.snapshot_path", snap]
            for o in ("Mapper.snapshot_frames_freq", "Mapper.snapshot_images_freq"):
                if has(o):
                    args += ["--" + o, "400"]
        if begun:
            args += ["--input_path", os.path.join(snap, begun[-1])]
            out["taken_up_from"] = f"what was kept at an earlier try ({len(begun)} kept)"
            print(f"    taken up from what an earlier try had solved ({len(begun)} kept)", flush=True)
        def prune():     # only the last two kept solves stay (each is hundreds of MB on a long walk); the volume is told
            ks = sorted(x for x in os.listdir(snap) if os.path.exists(os.path.join(snap, x, "images.bin")))
            for x in ks[:-2]:
                subprocess.run(["rm", "-rf", os.path.join(snap, x)])
            n = len(ks)
            if n != prune.n:
                prune.n = n
                print(f"    mapper: what is solved so far was kept ({n} time(s) this try)", flush=True)
                vol.commit()
        prune.n = 0
        t = sh(args, log, tick=prune)
        # STUCK AT ITS FIRST PAIR (2026-12-18, the first full-resolution capture, a minute indoors: 2 of 342 frames at
        # 1920 and at 1280 across, 287 at 960). Told to keep ONE model, the mapper keeps the pair it began from even
        # when no third frame will join it, and stops. So: under half the frames in a short solve, and it is run
        # again free to begin elsewhere and make several models; the largest is taken (below), as before.
        def placed():
            n = 0
            for m in os.listdir(sp):
                f = os.path.join(sp, m, "images.bin")
                if os.path.exists(f):
                    with open(f, "rb") as fh:
                        n = max(n, struct.unpack("<Q", fh.read(8))[0])
            return n
        # (a long walk too, when it is plainly stuck at the pair: under ten frames placed)
        if not begun and ((len(names) < 1500 and placed() < 0.5 * len(names)) or placed() < 10):
            first = placed()
            subprocess.run(["rm", "-rf", sp]); os.makedirs(sp, exist_ok=True)
            again = list(args); again[again.index("--Mapper.multiple_models") + 1] = "1"
            t += sh(again, log, tick=prune)
            out["begun_again"] = f"the first try placed {first} of {len(names)} frames from the pair it began with; tried again free to begin elsewhere: {placed()} in the largest model"
            print("    mapper: " + out["begun_again"], flush=True)
        if begun and os.path.exists(os.path.join(sp, "images.bin")):       # continued: written straight into the folder
            os.makedirs(f"{sp}/0", exist_ok=True)
            for x in os.listdir(sp):
                if x.endswith(".bin"):
                    os.replace(os.path.join(sp, x), os.path.join(sp, "0", x))
        if len(names) >= 3000:
            # 2026-12-19: on 4,656 frames and 924,192 points it did not end inside its 45 min (16 CPUs for nothing)
            out["last_adjustment"] = "not tried: too large a model for it to end in the time it is given"
        elif len(names) >= 1500:
            # ONE LAST ADJUSTMENT OF THE WHOLE MODEL at full strength (the ones on the way were cut short)
            try:
                best0 = max((os.path.join(sp, m) for m in os.listdir(sp) if os.path.exists(os.path.join(sp, m, "images.bin"))), key=lambda q: os.path.getsize(os.path.join(q, "images.bin")))
                hb = colmap_help("bundle_adjuster")
                extra = []
                for o, v in (("BundleAdjustment.max_num_iterations", "60"), ("BundleAdjustment.function_tolerance", "0.000001"), ("BundleAdjustmentCeres.max_num_iterations", "60"),
                             ("BundleAdjustmentCeres.function_tolerance", "0.000001")):
                    if ("--" + o) in hb:
                        extra += ["--" + o, v]
                out["last_adjustment_s"] = round(sh(["colmap", "bundle_adjuster", "--input_path", best0, "--output_path", best0] + extra, log, timeout=45 * 60))
            except Exception as ex:
                out["last_adjustment"] = f"not done: {str(ex)[:160]}"
    out["solve_s"] = round(t)
    pieces = []
    for m in sorted(os.listdir(sp)):
        f = os.path.join(sp, m, "images.bin")
        if os.path.exists(f):
            pieces.append((os.path.getsize(f), os.path.join(sp, m)))
    if not pieces:
        raise RuntimeError("COLMAP solved nothing")
    pieces.sort(reverse=True)
    best = pieces[0][1]
    with open(f"{d}/best.txt", "w") as f:
        f.write(best)
    n_img, n_pts = as_text(best, f"{d}/out", log)
    out.update(pieces=len(pieces), frames_solved=n_img, points=n_pts)
    vol.commit()
    return out


@app.function(image=image, gpu=GPU, volumes={ROOT: vol}, timeout=6 * 60 * 60, cpu=8.0, memory=32768)
def dense_cloud(tag: str, size: int = 640, every: int = 2, minutes: int = 240) -> dict:
    """Each frame's depth from its neighbours, kept where frames agree, fused. Every `every`-th solved frame is given a
    depth (the others still serve as neighbours' poses only through the solved model): a walk's frames a quarter of a
    second apart see nearly the same thing, and PatchMatch takes seconds a frame."""
    import numpy as np
    d = f"{ROOT}/{tag}"
    fr, log, dn = f"{d}/frames", f"{d}/log.txt", f"{d}/dense"
    best = open(f"{d}/best.txt").read().strip()
    out = {"every": every, "size": size}
    subprocess.run(["rm", "-rf", dn])
    names = sorted(ln.split()[9] for ln in open(f"{d}/out/images.txt") if len(ln.split()) >= 10)
    t = sh(["colmap", "image_undistorter", "--image_path", fr, "--input_path", best, "--output_path", dn, "--output_type", "COLMAP", "--max_image_size", str(size)], log)
    out["undistort_s"] = round(t)
    # WHICH FRAMES ARE GIVEN A DEPTH is said in COLMAP's own two lists (a frame's name, then where its neighbours come
    # from): every frame is undistorted, so any may serve as a neighbour. (Undistorting only the listed ones left the
    # others' pictures missing and the depth step fell over on the first it wanted, 2026-12-16.)
    pick = names[::max(1, every)]
    with open(f"{dn}/stereo/patch-match.cfg", "w") as f:
        f.write("".join(f"{n}\n__auto__, 12\n" for n in pick))
    with open(f"{dn}/stereo/fusion.cfg", "w") as f:
        f.write("".join(f"{n}\n" for n in pick))
    out["frames"] = len(pick)
    t = sh(["colmap", "patch_match_stereo", "--workspace_path", dn, "--workspace_format", "COLMAP", "--PatchMatchStereo.geom_consistency", "true", "--PatchMatchStereo.max_image_size", str(size),
            "--PatchMatchStereo.num_iterations", "3", "--PatchMatchStereo.window_radius", "4", "--PatchMatchStereo.num_samples", "10"], log, timeout=minutes * 60, watch=(f"{dn}/stereo/depth_maps", "depth pictures (two a frame when done)"))
    out["stereo_s"] = round(t)
    t = sh(["colmap", "stereo_fusion", "--workspace_path", dn, "--workspace_format", "COLMAP", "--input_type", "geometric", "--output_path", f"{dn}/fused.ply",
            "--StereoFusion.min_num_pixels", "4"], log)
    out["fusion_s"] = round(t)
    # one point a 2 cm cube (in the model's own unit this is a guess at a metre: the walk's size is fitted afterwards;
    # COLMAP's unit is about the first pair's baseline, so the cube is set from the cameras' spread instead)
    with open(f"{dn}/fused.ply", "rb") as f:
        head = b""
        while not head.endswith(b"end_header\n"):
            head += f.read(1)
        import re
        h = head.decode("ascii", "replace")
        n = int(re.search(r"element vertex (\d+)", h).group(1))
        props = re.findall(r"property (\w+) (\w+)", h.split("element vertex")[1].split("element")[0])
        tp = {"float": "<f4", "double": "<f8", "uchar": "u1"}
        a = np.frombuffer(f.read(n * np.dtype([(nm, tp[t_]) for t_, nm in props]).itemsize), dtype=np.dtype([(nm, tp[t_]) for t_, nm in props]), count=n)
    xyz = np.stack([a["x"], a["y"], a["z"]], 1).astype(np.float64)
    rgb = np.stack([a["red"], a["green"], a["blue"]], 1)
    out["fused_points"] = int(n)
    # the cameras' path length says roughly how big the unit is: a walk covers about 1.2 m a second
    span = np.percentile(xyz, 98, axis=0) - np.percentile(xyz, 2, axis=0)
    cell = float(max(span.max() / 4000.0, 1e-6))
    q = np.floor(xyz / cell).astype(np.int64); q -= q.min(0)
    key = (q[:, 0] * (q[:, 1].max() + 1) + q[:, 1]) * (q[:, 2].max() + 1) + q[:, 2]
    _, i = np.unique(key, return_index=True)
    i.sort()
    o = np.zeros(len(i), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1")])
    o["x"], o["y"], o["z"] = xyz[i, 0], xyz[i, 1], xyz[i, 2]
    o["red"], o["green"], o["blue"] = rgb[i, 0], rgb[i, 1], rgb[i, 2]
    with open(f"{d}/out/fused.ply", "wb") as f:
        f.write(("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n" % len(i)).encode())
        f.write(o.tobytes())
    out["kept_points"] = int(len(i))
    vol.commit()
    return out


def ties(best: str, far: int = 120):
    """HOW EACH FRAME IS TIED TO THE REST OF THE WALK, from the solve's own model: of the solved points a frame sees,
    how many are also seen by a frame more than `far` frames away in time (another pass, not its own neighbours). A
    stretch held only by its neighbours can slide off as one body and nothing in it says so; a frame tied to other
    passes cannot. -> (frame numbers, points seen, of them tied far), by frame number."""
    import re
    import struct
    import numpy as np
    b = open(os.path.join(best, "images.bin"), "rb").read()
    m = struct.unpack_from("<Q", b, 0)[0]
    o = 8
    two = np.dtype([("x", "<f8"), ("y", "<f8"), ("id", "<i8")])
    fr = []
    for _ in range(m):
        o += 64
        e = b.index(b"\0", o); name = b[o:e].decode(); o = e + 1
        c = struct.unpack_from("<Q", b, o)[0]; o += 8
        ids = np.frombuffer(b, two, count=c, offset=o)["id"]; o += 24 * c
        k = re.search(r"(\d+)\.jpg$", name)
        if k:
            fr.append((int(k.group(1)), np.unique(ids[ids >= 0])))
    fr.sort(key=lambda f: f[0])
    every = np.unique(np.concatenate([f[1] for f in fr])) if fr else np.zeros(0, np.int64)
    lo = np.full(len(every), 1 << 60, np.int64); hi = np.zeros(len(every), np.int64)
    for i, ids in fr:
        j = np.searchsorted(every, ids)
        lo[j] = np.minimum(lo[j], i); hi[j] = np.maximum(hi[j], i)
    idx = np.array([f[0] for f in fr], np.int32)
    n = np.array([len(f[1]) for f in fr], np.int32)
    t = np.zeros(len(fr), np.int32)
    for q, (i, ids) in enumerate(fr):
        j = np.searchsorted(every, ids)
        t[q] = int(((hi[j] - i > far) | (i - lo[j] > far)).sum())
    return idx, n, t


def as_text(best, txt, log):
    """A solved model as the files the walk's side reads: images.txt (the poses alone: the 2D points of every frame
    are most of COLMAP's file), cameras.txt, and the points as arrays (points.npz). -> (frames, points)."""
    import numpy as np
    os.makedirs(txt, exist_ok=True)
    sh(["colmap", "model_converter", "--input_path", best, "--output_path", txt, "--output_type", "TXT"], log)
    poses, n_img = [], 0
    with open(f"{txt}/images.txt") as f:
        lines = [x for x in f if not x.startswith("#")]
    for k in range(0, len(lines) - 1, 2):
        poses.append(lines[k].rstrip("\n") + "\n\n"); n_img += 1
    with open(f"{txt}/images.txt", "w") as f:
        f.write("".join(poses))
    xyz, rgb, err, seen = [], [], [], []
    with open(f"{txt}/points3D.txt") as f:
        for ln in f:
            if ln.startswith("#"):
                continue
            p = ln.split()
            if len(p) < 8:
                continue
            xyz.append((float(p[1]), float(p[2]), float(p[3]))); rgb.append((int(p[4]), int(p[5]), int(p[6]))); err.append(float(p[7])); seen.append((len(p) - 8) // 2)
    np.savez_compressed(f"{txt}/points.npz", xyz=np.array(xyz, np.float32).reshape(-1, 3), rgb=np.array(rgb, np.uint8).reshape(-1, 3), err=np.array(err, np.float32), seen=np.array(seen, np.uint16))
    os.remove(f"{txt}/points3D.txt")
    return n_img, len(xyz)


@app.function(image=image, volumes={ROOT: vol}, timeout=1800, memory=24576)
def fetch(tag: str) -> dict:
    import numpy as np
    d = f"{ROOT}/{tag}/out"
    vol.reload()
    try:                 # a placing (register_solve) leaves only COLMAP's own files: the walk's side's are made here, once
        best = open(f"{ROOT}/{tag}/best.txt").read().strip()
        if not os.path.exists(os.path.join(d, "images.txt")) or os.path.getmtime(os.path.join(d, "images.txt")) < os.path.getmtime(os.path.join(best, "images.bin")):
            as_text(best, d, f"{ROOT}/{tag}/log.txt")
            vol.commit()
    except Exception as ex:
        print(f"    (the solved model could not be written out for the walk's side: {type(ex).__name__}: {str(ex)[:200]})", flush=True)
    try:                 # made once for a solve, and again when the solve is newer
        best = open(f"{ROOT}/{tag}/best.txt").read().strip()
        tf = os.path.join(d, "ties.npz")
        if not os.path.exists(tf) or os.path.getmtime(tf) < os.path.getmtime(os.path.join(best, "images.bin")):
            idx, n, t = ties(best)
            np.savez_compressed(tf, idx=idx, n=n, far=t)
            vol.commit()
    except Exception as ex:
        print(f"    (how each frame is tied to other passes could not be read: {type(ex).__name__}: {str(ex)[:200]})", flush=True)
    got = {n: open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d)) if n in ("images.txt", "cameras.txt", "points.npz", "fused.ply", "ties.npz")}
    if os.path.exists(f"{ROOT}/{tag}/fps.txt"):
        got["fps.txt"] = open(f"{ROOT}/{tag}/fps.txt", "rb").read()
    if os.path.exists(f"{ROOT}/{tag}/gone.txt"):        # a solve mended: the frames taken out of the one it was mended from
        import re
        nums = [int(k.group(1)) for k in (re.search(r"(\d+)\.jpg$", x.strip()) for x in open(f"{ROOT}/{tag}/gone.txt")) if k]
        got["mended.json"] = json.dumps(nums).encode()
    return got


@app.local_entrypoint()
def main(mp4: str, out: str = "model", fps: float = 4.0, width: int = 0, seconds: int = 0, dense: str = "no", tag: str = "walk", how: str = "mapper", every: int = 2, minutes: int = 60, focal: float = 0.0, reuse: int = 0,
         solve_every: int = 1, from_tag: str = "", tol: float = 1.0, feats: int = 8192, gone: str = "", ties_from: str = ""):
    t0 = time.time()
    if reuse == 5:  # another walk's frames placed into a solve that stays as it is (from_tag); the new frames from the name `ties_from` (first `seconds` of them, at `fps` a second) or from the recording given
        if not from_tag or from_tag == tag:
            raise SystemExit("reuse register: solve_from = the name of the solve that stays, other than this one")
        if not ties_from and os.path.exists(mp4):
            with vol.batch_upload(force=True) as b_:
                b_.put_file(mp4, f"/{tag}/recording.mp4")
        run = {"match": register_match.remote(tag, from_tag, ties_from, 0, int(round(seconds * fps)) if seconds else 0, max(500, min(16384, feats)), fps, width)}
        print("  MATCHED: " + json.dumps(run["match"]))
        run["solve"] = register_solve.remote(tag, from_tag)
        print("  PLACED: " + json.dumps(run["solve"]))
        os.makedirs(out, exist_ok=True)
        for n, b in fetch.remote(from_tag).items():        # the later steps of the workflow are given the solve that stays, as it is
            with open(os.path.join(out, n), "wb") as f:
                f.write(b)
        print(f"  ALL OF IT: {round(time.time() - t0)} s.")
        return
    if reuse == 4:  # another name's solve mended: its misplaced frames taken out, their far ties cut, placed again
        if not from_tag or from_tag == tag or not gone:
            raise SystemExit("reuse mend: the name whose solve to mend (solve_from), other than this one, and the frames to take out")
        g = json.load(open(gone))
        if not g:
            raise SystemExit("nothing to mend: no frame is named as misplaced")
        # ties_from: the name whose matches are taken WHOLE (none cut), the model still being from_tag's
        print("  THE MATCHES COPIED from the other name: " + json.dumps(clone.remote(ties_from or from_tag, tag)))
        run = {"mend": mend.remote(tag, from_tag, g, 0 if ties_from else 64)}
        print("  MENDING: " + json.dumps(run["mend"]))
        run["solve"] = solve.remote(tag, how, 1, tol)
        print("  SOLVED: " + json.dumps(run["solve"]))
        os.makedirs(out, exist_ok=True)
        for n, b in fetch.remote(tag).items():
            with open(os.path.join(out, n), "wb") as f:
                f.write(b)
        print(f"  ALL OF IT: {round(time.time() - t0)} s.")
        return
    if reuse == 2:  # what was matched before under this tag, solved (again, or taken up where a solve was cut off)
        if from_tag and from_tag != tag:
            print("  THE MATCHES COPIED from the other name: " + json.dumps(clone.remote(from_tag, tag)))
        run = {"solve": solve.remote(tag, how, solve_every, tol)}
        print("  SOLVED: " + json.dumps(run["solve"]))
        os.makedirs(out, exist_ok=True)
        for n, b in fetch.remote(tag).items():
            with open(os.path.join(out, n), "wb") as f:
                f.write(b)
        print(f"  ALL OF IT: {round(time.time() - t0)} s.")
        return
    if reuse == 3:  # another name's frames matched again with its masks (what can move left out), and solved
        if not from_tag or from_tag == tag:
            raise SystemExit("reuse frames: the name whose frames and masks to take (solve_from), other than this one")
        run = {"match": match.remote(tag, fps, 0, 0, 0.0, max(500, min(16384, feats)), from_tag)}
        print("  MATCHED: " + json.dumps(run["match"]))
        run["solve"] = solve.remote(tag, how, solve_every, tol)
        print("  SOLVED: " + json.dumps(run["solve"]))
        os.makedirs(out, exist_ok=True)
        for n, b in fetch.remote(tag).items():
            with open(os.path.join(out, n), "wb") as f:
                f.write(b)
        print(f"  ALL OF IT: {round(time.time() - t0)} s.")
        return
    if reuse:      # the model solved before under this tag, fetched again (to lay it on another walk, a replay)
        os.makedirs(out, exist_ok=True)
        for n, b in fetch.remote(tag).items():
            with open(os.path.join(out, n), "wb") as f:
                f.write(b)
        print(f"  The model solved before, fetched: {sorted(os.listdir(out))}")
        return
    with vol.batch_upload(force=True) as b:
        b.put_file(mp4, f"/{tag}/recording.mp4")
    print(f"  The recording is on Modal's volume: {os.path.getsize(mp4) / 1e6:.0f} MB in {time.time() - t0:.0f} s.")
    run = {"match": match.remote(tag, fps, width, seconds, focal, max(500, min(16384, feats)))}
    print("  MATCHED: " + json.dumps(run["match"]))
    run["solve"] = solve.remote(tag, how, solve_every, tol)
    print("  SOLVED: " + json.dumps(run["solve"]))
    if dense == "colmap":
        run["dense"] = dense_cloud.remote(tag, 640, every, minutes)
        print("  DENSE: " + json.dumps(run["dense"]))
    os.makedirs(out, exist_ok=True)
    for n, b in fetch.remote(tag).items():
        with open(os.path.join(out, n), "wb") as f:
            f.write(b)
    run["seconds"] = round(time.time() - t0)
    json.dump(run, open(os.path.join(out, "run.json"), "w"))
    print(f"  ALL OF IT: {run['seconds']} s.")
