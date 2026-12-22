"""ONE SMALL FILE KEPT BESIDE A SOLVE on the videos' volume (Modal; the same volume as video_ref_modal.py and
video_dense_modal.py).

What it is for (docs/SCAN-PLAN.md 212, the owner 2026-12-22): a walk placed into another walk's solve has the APP'S OWN
poses of its frames worked out on the runner (video_ref.py align, from the walk's track), and the filling, which runs
under the other walk's name, reads them from the volume to carry frames across the stretches the video solver got
wrong ("we should find way to use the best info from arcore"). The volume is private; the poses are in the app's own
session frame (metres from where the walk began), no coordinates.

    modal run scan/tools/video_keep_modal.py --tag <walk>-<name> --name app-poses.json --path out/app-poses.json
"""
import os

import modal

app = modal.App("lawn-scan-video-keep")
vol = modal.Volume.from_name("lawn-scan-video", create_if_missing=True)
ROOT = "/v"
NAMES = ("app-poses.json",)


@app.function(image=modal.Image.debian_slim(), volumes={ROOT: vol}, timeout=300)
def put(tag: str, name: str, data: bytes) -> int:
    import re
    if not re.fullmatch(r"[0-9]{13}-[a-z0-9-]{1,49}", tag) or name not in NAMES:
        raise RuntimeError("not a solve's name, or not a file kept this way")
    vol.reload()
    d = f"{ROOT}/{tag}"
    if not os.path.isdir(d):
        raise RuntimeError("no solve of that name on the volume")
    with open(f"{d}/{name}", "wb") as f:
        f.write(data)
    vol.commit()
    return len(data)


@app.local_entrypoint()
def main(tag: str, name: str, path: str):
    n = put.remote(tag, name, open(path, "rb").read())
    print(f"  Kept beside the solve: {name}, {n / 1e6:.2f} MB.")
