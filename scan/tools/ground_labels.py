"""
A SECOND LABELLER FOR THE PHONE'S "TERRAIN" (core session, 2026-11-26; a STUDY). The owner: "I wonder if there's any
substitute for the native arcore scene semantics that can run live on the user's phone and get more granular labels...
While still being lightweight? Possibly in conjunction with scene semantics, as in scene semantics gives broad labels
like terrain, and another labeler breaks up that terrain label into grass, paving, bare, etc?... maybe that 'substitute'
labeler could run on the user's phone after a walk?" -- and colour fails on dormant turf, leaves of every colour, and low
green ground cover that is not turf.

SegFormer-B0 (ADE20K, 3.7 M weights: small enough for a phone after a walk, the model studies here already use) on each
picture the walk kept; for every cell of the picture's 72 x 128 depth grid, the class at its middle, mapped to a few kinds
(KIND below), written beside the picture as key-NNNN.ade (Uint8 [nx lo, nx hi, ny lo, ny hi, kinds]) in the runner's
folder only. surfaces.py --ade reads them for the cells the phone called terrain.

    python scan/tools/ground_labels.py <twin dir> [more twin dirs...]
Counts only.
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SEG_MODEL = "nvidia/segformer-b0-finetuned-ade-512-512"
# our kinds: 0 none, 1 turf, 2 low plants (beds, ground cover), 3 porous (earth, sand, dirt), 4 paved, 5 rock, 6 tree, 7 other,
# and since 2026-11-27 (the owner: "add structures to the colors... Solid structures, and structures like decks, that water
# can pass through"): 8 built solid (walls, a house, pillars, doors), 9 a floor off the ground (a deck's or a porch's
# boards, steps, railings), 10 a roof seen from under it (a porch's ceiling, an awning): surfaces.py reads them at any height
# and since 2026-11-28: 11 a pool (the yard labeller only; its water and its edge, read by surfaces.py at or below the ground)
KIND_OF = {"grass": 1, "field": 1, "plant": 2, "flower": 2, "earth": 3, "sand": 3, "dirt track": 3, "land": 3,
           "road": 4, "sidewalk": 4, "path": 4, "runway": 4, "rock": 5, "stone": 5, "tree": 6, "palm": 6,
           "wall": 8, "building": 8, "house": 8, "column": 8, "door": 8, "windowpane": 8, "skyscraper": 8, "hovel": 8,
           "tower": 8, "double door": 8, "screen door": 8,
           "floor": 9, "stairs": 9, "step": 9, "stairway": 9, "pier": 9, "stage": 9, "railing": 9, "bannister": 9,
           "ceiling": 10, "awning": 10}
# THE YARD LABELLER (2026-11-28, distill_modal.py on the owner's names; docs/SCAN-PLAN.md 105): its kinds -> these.
# A POOL IS ITS OWN KIND (11; the owner, 2026-11-28: "Hot tub and shed can count for building honestly, in terms of our
# purposes they're really identical. Pool is a bit different though, that needs its own class"): a hot tub and a shed
# stand as built (SOLID); a deck's boards and steps are a floor off the ground (OPEN).
YARD_TO = {"other": 7, "grass": 1, "mulch": 3, "bare ground": 3, "paving": 4, "rock": 5, "shrub": 2, "tree": 6, "house": 8, "building": 8, "wall": 8,
           "deck": 9, "pergola": 9, "other open": 9, "other solid": 8, "snow": 7, "water body": 11, "window": 8, "stairs": 9, "fence": 7, "pool": 11, "hot tub": 8, "shed": 8, "sky": 0, "movable": 7,
           # the owner's kinds of 2026-11-28 (label-tools.js KINDS): gravel drains, so porous; the three paved kinds paved;
           # a low plant a bed's; an evergreen a tree
           "gravel": 3, "concrete": 4, "blacktop": 4, "pavers": 4, "plant": 2, "evergreen": 6}
YARD_W, YARD_H = 320, 704
KIND_NAMES = ["none", "turf", "low plants", "porous", "paved", "rock", "tree", "other", "built", "floor", "roof from under", "pool"]
NK = len(KIND_NAMES)


def main():
    dirs = [x for x in sys.argv[1:] if os.path.isdir(x)]
    import torch
    from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor
    torch.set_num_threads(os.cpu_count() or 2)
    proc = SegformerImageProcessor.from_pretrained(SEG_MODEL)
    model = SegformerForSemanticSegmentation.from_pretrained(SEG_MODEL).eval()
    names = {int(k): v.lower().split(",")[0].strip() for k, v in model.config.id2label.items()}
    lut = np.full(max(names) + 1, 7, np.uint8)
    for k, v in names.items():
        lut[k] = KIND_OF.get(v, 7)
    # THE YARD LABELLER FIRST, where it is given (YARD_MODEL: its ONNX file; YARD_KINDS: its .json with "kinds"); on the
    # owner's names it gave their kind to 84% of the cells of pictures it never saw, the large labeller 59%
    yard = None
    if os.environ.get("YARD_MODEL") and os.path.exists(os.environ["YARD_MODEL"]):
        try:
            import onnxruntime as ort
            ykinds = json.load(open(os.environ["YARD_KINDS"]))["kinds"]
            ylut = np.array([YARD_TO.get(k, 7) for k in ykinds], np.uint8)
            yard = (ort.InferenceSession(os.environ["YARD_MODEL"], providers=["CPUExecutionProvider"]), ylut)
        except Exception as e:
            print(f"  The yard labeller could not be loaded ({str(e)[:100]}); the others alone.")
    for d in dirs:
        keys = []
        for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
            keys += json.load(open(os.path.join(d, n)))
        done, tally = 0, np.zeros(NK, np.int64)
        names_seen = {}
        # THE LARGE LABELLER FIRST (2026-11-26): where the walk has the panoptic model's classes (segments-masks.npz:
        # Mask2Former, ADE20K, measured on the owner's own names at 97% / 89%; classes_cpu.py on the free runner),
        # its class at each cell; SegFormer-B0 only for the pictures it did not label
        big = {}
        mf = os.path.join(d, "segments-masks.npz")
        if os.path.exists(mf):
            try:
                import segment_study as SS
                z = np.load(mf, allow_pickle=False)
                _, _, tkeys = SS.read_twin(d)
                for pi, m, nm in zip(z["pics"], z["pan"], json.loads(str(z["names"]))):
                    if int(pi) < len(tkeys):
                        lt = np.full(int(m.max()) + 1, 7, np.uint8)
                        for i, name in nm.items():
                            if int(i) < len(lt):
                                lt[int(i)] = KIND_OF.get(str(name).lower().split(",")[0].strip(), 7)
                        lt[0] = 0
                        big[tkeys[int(pi)]["name"]] = lt[m]
                        for nm_ in set(str(x).lower().split(",")[0].strip() for x in nm.values()):
                            names_seen[nm_] = names_seen.get(nm_, 0) + 1
            except Exception as e:
                print(f"  The large labeller's classes could not be read ({e}); the small one alone.")
        n_big = n_yard = 0
        for k in keys:
            fj, fr = os.path.join(d, k["name"]), os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
            if not (os.path.exists(fj) and os.path.exists(fr)):
                continue
            r = np.fromfile(fr, dtype="<u2", count=2)
            nx, ny = int(r[0]), int(r[1])
            jj, ii = np.mgrid[0:ny, 0:nx]
            if yard is not None:
                img = np.asarray(Image.open(fj).convert("RGB").resize((YARD_W, YARD_H), Image.BILINEAR), np.float32) / 255.0
                x = ((img - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
                lab = yard[0].run(None, {"pixels": x})[0][0].argmax(0)
                h, w = lab.shape
                yk = lab[np.clip(((jj + 0.5) / ny * h).astype(int), 0, h - 1), np.clip(((ii + 0.5) / nx * w).astype(int), 0, w - 1)]
                cls = yard[1][yk]
                # THE YARD LABELLER'S OWN KINDS, SKY AMONG THEM (2026-11-30; the owner: "use the improved sky labels to get a
                # better view of roof peaks and trees"): beside the .ade, key-NNNN.yk, the same layout, its kinds' numbers
                # in YARD_KINDS' order (the .ade calls sky "none")
                np.concatenate([np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8), yk.ravel().astype(np.uint8)]).tofile(fj.replace(".jpg", ".yk"))
                n_yard += 1
            elif k["name"] in big:
                km = big[k["name"]]; h, w = km.shape
                cls = km[np.clip(((jj + 0.5) / ny * h).astype(int), 0, h - 1), np.clip(((ii + 0.5) / nx * w).astype(int), 0, w - 1)]
                n_big += 1
            else:
                img = Image.open(fj).convert("RGB")
                with torch.no_grad():
                    lab = model(**proc(images=img, return_tensors="pt")).logits.argmax(1)[0].numpy()
                h, w = lab.shape
                cls = lut[lab[np.clip(((jj + 0.5) / ny * h).astype(int), 0, h - 1), np.clip(((ii + 0.5) / nx * w).astype(int), 0, w - 1)]]
            out = np.concatenate([np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8), cls.ravel().astype(np.uint8)])
            out.tofile(fj.replace(".jpg", ".ade"))
            tally += np.bincount(cls.ravel(), minlength=NK)[:NK]
            done += 1
        tot = max(1, int(tally.sum()))
        print(f"  The second labeller on {os.path.basename(os.path.normpath(d))}: {done} pictures ({n_yard} by the yard labeller, {n_big} by the large panoptic model, {done - n_big - n_yard} by SegFormer-B0); their cells "
              + ", ".join(f"{KIND_NAMES[i]} {100 * tally[i] / tot:.0f}%" for i in range(1, NK)) + ".")
        if names_seen:
            # which of the large labeller's classes the pictures hold, most first (names and counts only): what a
            # structure is called by it on this lot
            top = sorted(names_seen.items(), key=lambda x: -x[1])[:25]
            print("    its classes, by pictures that hold them: " + ", ".join(f"{k} {v}" for k, v in top) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
