"""
PUBLIC PICTURES OF YARDS, PICKED FOR THE OWNER TO GO THROUGH (core session, 2026-12-04).

The owner, 2026-12-03, of teaching the yard labeller only on their own walks: "it limits the training to only things
seen on my walks... I think a curated dataset that includes samples from residential areas would help us solve
labelling on a more widespread scale. So, maybe datasets meant for robot mowers... Not autonomous cars or drones."
And 2026-12-04, the licences read: "let's cherry pick what we need, display it to me on a web page so I can flip
through and approve them one by one... So don't go overboard in terms of total numbers. Get a variety of the different
sources in, and randomize them."

This picks a modest, shuffled set from each source the owner cleared, and writes for each picture a JPEG, its
source's labels as a grey PNG (a pixel's value is the place of its class in the set's own list), and one index. The
owner's page (scan/public/lessons.html) shows them; what each source's class MEANS in our kinds is the owner's to say
there, not decided here (`suggest` is a first guess the page shows as a guess).

  python scan/tools/lessons_fetch.py <out dir> [rugd=50 goose=50 coco=50 trimbot=30] [seed=1]

THE SOURCES (each free to use with its citation; the owner read the licences):
  rugd     RUGD, Wigness et al. 2019 (rugd.vision): a small robot, parks, trails and a village; 24 classes
  goose    GOOSE, Mortimer et al. 2024 (goose-dataset.de), CC BY-SA 4.0: a vehicle off road in Germany; 64 classes
  coco     COCO-Stuff, Caesar et al. 2018: everyday photographs; labels CC BY 4.0. A photograph is taken only when its
           OWN licence allows any use with credit (CC BY, CC BY-SA, no known restrictions, US government work): the
           owner is "not sure I'm ready to close the door fully on the AR aspect being commercial"
  trimbot  TrimBot2020 3DRMS 2017 (University of Edinburgh): a garden robot's cameras in a real garden; 10 classes.
           "We thank the TrimBot2020 project, which was funded by the European Commission under Horizon 2020 project
           IST 688007."

Archives are read a few files at a time over HTTP ranges (remotezip); nothing is downloaded or unpacked whole
(RUGD's 61 MB of labels aside). Prints counts only.
"""
import hashlib
import io
import json
import os
import random
import sys
import time
import zipfile

import numpy as np
from PIL import Image

# one host answers 406 to a bare client name
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) lessons-fetch"}
MAX_SIDE = 1600   # large enough to cut a phone-shaped frame out of (lessons_walk.py); the first batch was kept at 800
MIN_SHARE = 0.02          # a class counts as in a picture from this share of it

RUGD_FRAMES = "http://rugd.vision/data/RUGD_frames-with-annotations.zip"
RUGD_LABELS = "http://rugd.vision/data/RUGD_annotations.zip"
GOOSE_ZIP = "https://goose-dataset.de/storage/goose_2d_val.zip"
TRIMBOT_ZIP = "https://homepages.inf.ed.ac.uk/rbf/TrimBot2020git/public/Challenge2017_training.zip"
COCO_MAPS = "https://calvin-vision.net/wp-content/uploads/data/cocostuffdataset/stuffthingmaps_trainval2017.zip"
COCO_ANN = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
COCO_LABELS = "https://raw.githubusercontent.com/nightrome/cocostuff/master/labels.txt"
COCO_IMG = "http://images.cocodataset.org/val2017/%012d.jpg"
# a photograph's own licence (COCO's list): 4 CC BY, 5 CC BY-SA, 7 no known restrictions, 8 US government work.
# Left out: 1-3 (non-commercial) and 6 (no derivatives: a resized, relabelled copy is one)
COCO_FREE = {4: "CC BY 2.0", 5: "CC BY-SA 2.0", 7: "no known copyright restrictions", 8: "US government work"}

# OPEN IMAGES V7 (2026-12-04): the pictures only. The owner threw the sources' own labels away ("they all had issues")
# and asked for photographs "taken at smartphone height... of lawns, and at various geographies"; no such set was found,
# and this is the nearest: handheld Flickr photographs from around the world, each listed CC BY 2.0 with its author,
# with people's own checks of what is in each ("Backyard", "Yard", "Lawn"). Its validation part is used: the checks
# there were made by people. Google gives no warranty of a photograph's licence, so each keeps its author and page.
OI = "https://storage.googleapis.com/openimages/"
OI_CLASSES = OI + "v7/oidv7-class-descriptions.csv"
OI_LABELS = OI + "v7/oidv7-val-annotations-human-imagelabels.csv"
OI_IMAGES = OI + "2018_04/validation/validation-images-with-rotation.csv"
OI_IMG = "https://open-images-dataset.s3.amazonaws.com/validation/%s.jpg"
OI_WANT = {"Backyard": 3, "Yard": 3, "Lawn": 1.5}
OI_HOME = {"House": 1.5, "Home": 1, "Shed": 2, "Fence": 2, "Home fencing": 2.5, "Picket fence": 2.5, "Residential area": 1.5, "Mulch": 2.5, "Driveway": 2, "Patio": 1.5, "Porch": 1, "Landscaping": 1,
           "Cottage": 1, "Walkway": 1, "Shrub (Plant)": 1, "Gravel": 2, "Flagstone": 2, "Property": 0.5, "Real estate": 0.5, "Hedge": 1.5, "Deck": 2, "Garden": 0.5}
OI_NOT = {"Person", "Man", "Woman", "Girl", "Boy", "Child", "Sports", "Sports venue", "Ball game", "Play", "Mammal", "Dog", "Cat", "Artificial turf", "Botanical garden", "Park", "Cemetery",
          "Golf course", "Stadium", "Human body", "Clothing", "Crowd", "Wedding", "Team sport", "Meadow", "Pasture", "Farm", "Vehicle", "Land vehicle", "Castle", "Public space", "Plaza", "Bird", "Toy"}

# TrimBot's label numbers, read off its pictures (2026-12-04: 1, 3, 4, 7, 8 and 9 checked by eye against one frame);
# 10 and 11 are in the files and in no list found
TRIMBOT_CLASSES = ["unknown", "grass", "ground", "pavement", "hedge", "topiary", "rose", "obstacle", "tree", "background", "class 10", "class 11"]

SETS = {
    "rugd": {"name": "RUGD", "licence": "free to use with citation", "link": "http://rugd.vision/",
             "cite": "Wigness, Eum, Rogers, Han, Kwon: A RUGD Dataset for Autonomous Navigation and Visual Perception in Unstructured Outdoor Environments, IROS 2019"},
    "goose": {"name": "GOOSE", "licence": "CC BY-SA 4.0", "link": "https://goose-dataset.de/",
              "cite": "Mortimer et al.: The GOOSE Dataset for Perception in Unstructured Environments, ICRA 2024"},
    "coco": {"name": "COCO-Stuff", "licence": "labels CC BY 4.0; each photograph its own (only CC BY, CC BY-SA, no known restrictions and US government work are taken)",
             "link": "https://github.com/nightrome/cocostuff", "cite": "Caesar, Uijlings, Ferrari: COCO-Stuff: Thing and Stuff Classes in Context, CVPR 2018; Lin et al.: Microsoft COCO, ECCV 2014"},
    "openimages": {"name": "Open Images", "licence": "each photograph CC BY 2.0 (as listed; its author and page kept)", "link": "https://storage.googleapis.com/openimages/web/index.html",
                   "cite": "Kuznetsova et al.: The Open Images Dataset V4, IJCV 2020; the photographs are their authors', CC BY 2.0"},
    "oitopics": {"name": "Open Images (by topic)", "licence": "each photograph CC BY 2.0 (as listed; its author and page kept)", "link": "https://storage.googleapis.com/openimages/web/index.html",
                 "cite": "Kuznetsova et al.: The Open Images Dataset V4, IJCV 2020; the photographs are their authors', CC BY 2.0"},
    "trimbot": {"name": "TrimBot2020 garden", "licence": "free to use with acknowledgement", "link": "https://homepages.inf.ed.ac.uk/rbf/TrimBot2020git/public/",
                "cite": "We thank the TrimBot2020 project, which was funded by the European Commission under Horizon 2020 project IST 688007."},
}

# WHAT IS WANTED MOST (a class's weight when pictures are picked): the kinds the yard labeller has had few or no
# lessons in (fence above all, 2026-12-03), then the ground covers the other maps need told apart
WANT = {
    "rugd": {"fence": 4, "mulch": 3, "gravel": 3, "concrete": 2, "asphalt": 1.5, "building": 2, "bush": 2, "rock-bed": 2, "rock": 1, "grass": 1, "dirt": 1, "picnic-table": 1, "tree": 0.5},
    "goose": {"fence": 4, "hedge": 3, "gravel": 2, "cobble": 3, "building": 2, "wall": 2, "bush": 2, "low_grass": 1.5, "soil": 1.5, "leaves": 1.5, "rock": 1.5, "sidewalk": 1.5,
              "asphalt": 1, "tree_trunk": 1, "tree_crown": 0.5, "high_grass": 0.5},
    "coco": {"fence": 4, "grass": 2, "bush": 2.5, "house": 3, "gravel": 3, "pavement": 2, "dirt": 1.5, "mud": 1, "stone": 2, "rock": 1.5, "wall-brick": 1.5, "wall-stone": 2, "wall-wood": 1.5,
             "flower": 2, "plant-other": 2, "tree": 1, "roof": 2, "stairs": 1, "railing": 1.5, "leaves": 1.5, "potted plant": 1.5, "bench": 1},
    "trimbot": {"hedge": 2, "topiary": 2, "rose": 2, "pavement": 2, "ground": 2, "grass": 1, "tree": 1, "obstacle": 1},
}
# COCO is everything from kitchens to ski slopes: a photograph is a candidate only with this much grass and a yard's
# other things in it, and without much of what says "not a yard"
COCO_NEED_GRASS = 0.06
COCO_YARD = {"fence", "bush", "house", "gravel", "pavement", "wall-brick", "wall-stone", "wall-wood", "flower", "plant-other", "roof", "railing", "potted plant", "stone", "dirt"}
COCO_NOT = {"playingfield": 0.03, "person": 0.12, "snow": 0.03, "sea": 0.03, "sand": 0.1, "cow": 0.03, "sheep": 0.03, "horse": 0.03, "giraffe": 0.02, "zebra": 0.02, "elephant": 0.02,
            "airplane": 0.03, "train": 0.03, "bus": 0.03, "truck": 0.05, "road": 0.25, "floor-wood": 0.03, "floor-tile": 0.03, "ceiling-other": 0.02, "bear": 0.02}

# FIRST GUESSES at what a source's class is in our kinds (scan/public/label-tools.js KINDS). The page shows each as a
# guess until the owner sets it ("I'll determine those translations"); a class not here starts unset
SUGGEST = {
    "rugd": {"grass": "grass", "mulch": "mulch", "gravel": "gravel", "asphalt": "blacktop", "concrete": "concrete", "fence": "fence", "sky": "sky", "dirt": "bare ground",
             "building": "house", "bush": "shrub", "rock": "rock", "vehicle": "movable", "person": "movable", "bicycle": "movable", "picnic-table": "movable"},
    "goose": {"low_grass": "grass", "fence": "fence", "sky": "sky", "gravel": "gravel", "asphalt": "blacktop", "building": "house", "hedge": "shrub", "bush": "shrub", "soil": "bare ground",
              "rock": "rock", "cobble": "pavers", "car": "movable", "person": "movable", "bicycle": "movable", "truck": "movable"},
    "coco": {"grass": "grass", "fence": "fence", "sky-other": "sky", "clouds": "sky", "gravel": "gravel", "house": "house", "bush": "shrub", "dirt": "bare ground", "rock": "rock",
             "person": "movable", "car": "movable", "bicycle": "movable", "dog": "movable", "cat": "movable", "bench": "movable", "chair": "movable"},
    "trimbot": {"grass": "grass", "hedge": "shrub", "topiary": "shrub", "obstacle": "movable"},
}


def say(*a):
    print(*a, flush=True)


def remote(url):
    from remotezip import RemoteZip
    for t in range(4):
        try:
            return RemoteZip(url, headers=UA)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 * (t + 1))
    raise RuntimeError(f"an archive could not be opened: {type(err).__name__}")


def read(z, name):
    for t in range(4):
        try:
            return z.read(name)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (t + 1))
    raise RuntimeError(f"a file could not be read from an archive: {type(err).__name__}")


def get(url, tries=4):
    import requests
    for t in range(tries):
        try:
            r = requests.get(url, timeout=600, headers=UA)
            if r.ok:
                return r.content
            err = RuntimeError(f"HTTP {r.status_code}")
        except Exception as e:  # noqa: BLE001
            err = e
        time.sleep(3 * (t + 1))
    raise RuntimeError(f"a download failed: {err}")


def shares(lab, n):
    c = np.bincount(lab.ravel(), minlength=n)[:n]
    return c / max(1, lab.size)


def pick(cands, classes, want, k, rng):
    """cands: [(key, shares)] -> k of them, greedily: a picture is worth the weights of the wanted classes in it, each
    weight less the more pictures already hold that class (so the set is spread over the classes, not all fences),
    and a little chance so two runs differ."""
    idx = {c: i for i, c in enumerate(classes)}
    w = np.zeros(len(classes))
    for c, v in want.items():
        if c in idx:
            w[idx[c]] = v
    held = np.zeros(len(classes))
    left = list(cands)
    out = []
    while left and len(out) < k:
        best, bi = -1, 0
        for i, (_, s) in enumerate(left):
            has = s >= MIN_SHARE
            v = float((w * has / (1 + held)).sum()) + rng.random() * 0.6
            if v > best:
                best, bi = v, i
        key, s = left.pop(bi)
        held += s >= MIN_SHARE
        out.append((key, s))
    return out, {classes[i]: int(held[i]) for i in np.argsort(-held) if held[i] > 0}


def keep(out_dir, items, set_key, src, img, lab, classes, extra=None):
    """One picture and its labels, written small; the item for the index."""
    img = img.convert("RGB")
    lab = Image.fromarray(lab.astype(np.uint8), "L")
    if lab.size != img.size:
        lab = lab.resize(img.size, Image.NEAREST)
    s = MAX_SIDE / max(img.size)
    if s < 1:
        size = (round(img.width * s), round(img.height * s))
        img = img.resize(size, Image.LANCZOS)
        lab = lab.resize(size, Image.NEAREST)
    pid = f"{set_key}-{hashlib.sha1(src.encode()).hexdigest()[:10]}"
    img.save(os.path.join(out_dir, "img", pid + ".jpg"), quality=86)
    lab.save(os.path.join(out_dir, "mask", pid + ".png"), optimize=True)
    sh = shares(np.asarray(lab), len(classes))
    item = {"id": pid, "set": set_key, "src": src, "w": img.width, "h": img.height,
            "has": [[int(i), round(float(sh[i]) * 100, 1)] for i in np.argsort(-sh) if sh[i] >= 0.003]}
    if extra:
        item.update(extra)
    items.append(item)


def rugd(out_dir, items, n, rng):
    z = zipfile.ZipFile(io.BytesIO(get(RUGD_LABELS)))
    cm = [ln.split() for ln in z.read("RUGD_annotations/RUGD_annotation-colormap.txt").decode().splitlines() if ln.strip()]
    classes = [c[1] for c in cm]
    lut = {(int(c[2]) << 16) | (int(c[3]) << 8) | int(c[4]): i for i, c in enumerate(cm)}

    def index_of(png):
        a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.uint32)
        v = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
        u, inv = np.unique(v, return_inverse=True)
        return np.array([lut.get(int(x), 0) for x in u], np.uint8)[inv].reshape(v.shape)

    names = [x for x in z.namelist() if x.endswith(".png")]
    # a robot's video: frames near each other are one picture. One in so many of each drive, then by what they hold
    rng.shuffle(names)
    cands = []
    for x in names[: max(8 * n, 200)]:
        cands.append((x, shares(index_of(z.read(x)), len(classes))))
    got, held = pick(cands, classes, WANT["rugd"], n, rng)
    fz = remote(RUGD_FRAMES)
    have = set(fz.namelist())
    for x, _ in got:
        f = x.replace("RUGD_annotations/", "RUGD_frames-with-annotations/")
        if f not in have:
            continue
        keep(out_dir, items, "rugd", x.split("/")[-1], Image.open(io.BytesIO(read(fz, f))), index_of(z.read(x)), classes)
    return classes, len(cands), held


def goose(out_dir, items, n, rng):
    z = remote(GOOSE_ZIP)
    rows = [ln.split(",") for ln in read(z, "goose_label_mapping.csv").decode().splitlines()[1:] if ln.strip()]
    classes = [""] * (max(int(r[1]) for r in rows) + 1)
    for r in rows:
        classes[int(r[1])] = r[0]
    names = set(z.namelist())
    labs = [x for x in names if x.endswith("_labelids.png")]
    rng.shuffle(labs)
    cands = []
    for x in labs[: max(5 * n, 120)]:
        a = np.asarray(Image.open(io.BytesIO(read(z, x))))
        a = a if a.ndim == 2 else a[..., 0]
        cands.append((x, shares(np.minimum(a, len(classes) - 1).astype(np.uint8), len(classes))))
    got, held = pick(cands, classes, WANT["goose"], n, rng)
    for x, _ in got:
        f = x.replace("labels/", "images/", 1).replace("_labelids.png", "_windshield_vis.png")
        if f not in names:
            continue
        a = np.asarray(Image.open(io.BytesIO(read(z, x))))
        a = a if a.ndim == 2 else a[..., 0]
        keep(out_dir, items, "goose", x.split("/")[-1].replace("_labelids.png", ""), Image.open(io.BytesIO(read(z, f))), np.minimum(a, len(classes) - 1), classes)
    return classes, len(cands), held


def coco(out_dir, items, n, rng):
    classes = [""] * 183
    for ln in get(COCO_LABELS).decode().splitlines():
        if ":" in ln:
            i, nm = ln.split(":", 1)
            classes[int(i)] = nm.strip()
    z = remote(COCO_MAPS)
    ann = json.loads(read(remote(COCO_ANN), "annotations/instances_val2017.json"))
    free = {im["id"]: im for im in ann["images"] if im.get("license") in COCO_FREE}
    idx = {c: i for i, c in enumerate(classes)}
    names = [x for x in z.namelist() if "val2017/" in x and x.endswith(".png") and int(os.path.basename(x)[:-4]) in free]
    rng.shuffle(names)

    def index_of(x):
        a = np.asarray(Image.open(io.BytesIO(read(z, x)))).astype(np.int32)
        return np.where(a >= 182, 0, a + 1).astype(np.uint8)   # the file's 0-181 are labels 1-182; 255 is unlabeled

    cands = []
    for x in names:   # about one in sixty passes what follows (measured 2026-12-04: 5 of 300)
        s = shares(index_of(x), len(classes))
        if s[idx["grass"]] < COCO_NEED_GRASS or not any(s[idx[c]] >= MIN_SHARE for c in COCO_YARD):
            continue
        if any(s[idx[c]] >= v for c, v in COCO_NOT.items() if c in idx):
            continue
        cands.append((x, s))
    got, held = pick(cands, classes, WANT["coco"], n, rng)
    for x, _ in got:
        iid = int(os.path.basename(x)[:-4])
        im = free[iid]
        keep(out_dir, items, "coco", f"{iid:012d}", Image.open(io.BytesIO(get(COCO_IMG % iid))), index_of(x), classes,
             {"lic": COCO_FREE[im["license"]], "by": im.get("flickr_url") or ""})
    return classes, len(cands), held


def trimbot(out_dir, items, n, rng):
    z = remote(TRIMBOT_ZIP)
    names = set(z.namelist())
    labs = [x for x in names if x.endswith("_gtr.png") and x.replace("_gtr.png", "_undist.png") in names]
    rng.shuffle(labs)
    classes = TRIMBOT_CLASSES
    cands = []
    for x in labs[: max(3 * n, 60)]:
        a = np.minimum(np.asarray(Image.open(io.BytesIO(read(z, x)))), len(classes) - 1).astype(np.uint8)
        cands.append((x, shares(a, len(classes))))
    got, held = pick(cands, classes, WANT["trimbot"], n, rng)
    for x, _ in got:
        a = np.minimum(np.asarray(Image.open(io.BytesIO(read(z, x)))), len(classes) - 1)
        keep(out_dir, items, "trimbot", "/".join(x.split("/")[-3::2]).replace("_gtr.png", ""), Image.open(io.BytesIO(read(z, x.replace("_gtr.png", "_undist.png")))), a, classes)
    return classes, len(cands), held


def openimages(out_dir, items, n, rng):
    import csv
    names = {r[0]: r[1] for r in csv.reader(io.StringIO(get(OI_CLASSES).decode()))}
    said = {}
    for r in csv.DictReader(io.StringIO(get(OI_LABELS).decode())):
        if float(r["Confidence"]) >= 1:
            said.setdefault(r["ImageID"], set()).add(names.get(r["LabelName"], ""))
    cands = []
    for iid, has in said.items():
        if not (has & set(OI_WANT)) or (has & OI_NOT):
            continue
        cands.append((sum(v for k, v in {**OI_WANT, **OI_HOME}.items() if k in has) + rng.random() * 2, iid))
    cands.sort(reverse=True)
    take = {iid for _, iid in cands[:n]}
    meta = {r["ImageID"]: r for r in csv.DictReader(io.StringIO(get(OI_IMAGES).decode("utf-8", "replace"))) if r["ImageID"] in take}
    classes, held, kept = ["not labelled"], {}, 0
    for _, iid in cands[:n]:
        m = meta.get(iid)
        if not m or "creativecommons.org/licenses/by/2.0" not in m.get("License", ""):
            continue
        try:
            im = Image.open(io.BytesIO(get(OI_IMG % iid, tries=2)))
        except Exception:  # noqa: BLE001 -- a photograph gone from the bucket is one fewer
            continue
        rot = int(float(m.get("Rotation") or 0))
        if rot:
            im = im.rotate(rot, expand=True)
        keep(out_dir, items, "openimages", iid, im, np.zeros((im.height, im.width), np.uint8), classes,
             {"lic": "CC BY 2.0", "by": m.get("OriginalLandingURL", ""), "author": m.get("Author", "")[:80], "said": sorted(x for x in said[iid] if x in OI_WANT or x in OI_HOME)})
        kept += 1
        for x in said[iid]:
            if x in OI_WANT or x in OI_HOME:
                held[x] = held.get(x, 0) + 1
    return classes, len(cands), dict(sorted(held.items(), key=lambda kv: -kv[1]))


# MORE OF WHAT THE LABELLER IS SHORT OF, BY TOPIC (2026-12-07). The owner, of fences: "there's a pretty big variety in how
# fences can look (various wood fence designs, age of wood/color of stain, vinyl, etc)... possibly find more public
# photos of fences and let me filter by fences in the public pics queue. (Same for pools and hot tubs)". Open Images'
# validation AND test parts (both checked by people): a picture is taken for a topic when people marked one of the
# topic's labels on it and none of OI_NOT; those that also look like a home (OI_HOME, OI_WANT) come first. Each keeps
# its topics as tags, which the corrections page can filter by. How many of each: TOPICS, scaled by the number asked.
OI_SPLITS = {"validation": ("v7/oidv7-val-annotations-human-imagelabels.csv", "2018_04/validation/validation-images-with-rotation.csv"),
             "test": ("v7/oidv7-test-annotations-human-imagelabels.csv", "2018_04/test/test-images-with-rotation.csv")}
TOPICS = {"fence": (140, {"Fence", "Home fencing", "Picket fence", "Split-rail fence", "Chain-link fencing", "Wire fencing"}),
          "pool": (60, {"Swimming pool"}), "hot tub": (60, {"Jacuzzi", "Jacuzzi (Brand)"}), "gravel": (25, {"Gravel"}),
          "deck": (30, {"Deck (Building)", "Pergola", "Gazebo"}), "shed": (20, {"Shed"}), "trampoline": (15, {"Trampoline"})}
OI_NOT_TOPIC = OI_NOT - {"Vehicle", "Land vehicle", "Toy"} | {"Fencing weapon", "Sabre (Fencing)", "Horse", "Cattle", "Sheep", "Livestock", "Swimmer", "Swimming", "Water park", "Resort", "Hotel", "Zoo"}


def oitopics(out_dir, items, n, rng):
    import csv
    names = {r[0]: r[1] for r in csv.reader(io.StringIO(get(OI + "v7/oidv7-class-descriptions.csv").decode()))}
    said, where = {}, {}
    for split, (lab, _meta) in OI_SPLITS.items():
        for r in csv.DictReader(io.StringIO(get(OI + lab).decode())):
            if float(r["Confidence"]) >= 1:
                said.setdefault(r["ImageID"], set()).add(names.get(r["LabelName"], "")); where[r["ImageID"]] = split
    home = {**OI_WANT, **OI_HOME}
    total = sum(q for q, _ in TOPICS.values())
    taken, picks = set(), []
    for topic, (quota, labels) in TOPICS.items():
        c = [(sum(v for k, v in home.items() if k in has) + rng.random() * 2, iid) for iid, has in said.items() if (has & labels) and not (has & OI_NOT_TOPIC) and iid not in taken]
        c.sort(reverse=True)
        for _, iid in c[: max(1, round(quota * n / total))]:
            taken.add(iid); picks.append(iid)
    meta = {}
    for split, (_lab, mfile) in OI_SPLITS.items():
        need = {i for i in picks if where[i] == split}
        if need:
            for r in csv.DictReader(io.StringIO(get(OI + mfile).decode("utf-8", "replace"))):
                if r["ImageID"] in need:
                    meta[r["ImageID"]] = r
    classes, held = ["not labelled"], {}
    for iid in picks:
        m = meta.get(iid)
        if not m or "creativecommons.org/licenses/by/2.0" not in m.get("License", ""):
            continue
        try:
            im = Image.open(io.BytesIO(get(f"https://open-images-dataset.s3.amazonaws.com/{where[iid]}/{iid}.jpg", tries=2)))
        except Exception:  # noqa: BLE001
            continue
        rot = int(float(m.get("Rotation") or 0))
        if rot:
            im = im.rotate(rot, expand=True)
        tags = [t for t, (_q, labels) in TOPICS.items() if said[iid] & labels]
        keep(out_dir, items, "oitopics", iid, im, np.zeros((im.height, im.width), np.uint8), classes,
             {"lic": "CC BY 2.0", "by": m.get("OriginalLandingURL", ""), "author": m.get("Author", "")[:80], "tags": tags, "said": sorted(x for x in said[iid] if x in home)})
        for t in tags:
            held[t] = held.get(t, 0) + 1
    return classes, len(said), dict(sorted(held.items(), key=lambda kv: -kv[1]))


def main():
    out_dir = sys.argv[1]
    arg = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    seed = int(arg.get("seed", 1))
    for d in ("img", "mask"):
        os.makedirs(os.path.join(out_dir, d), exist_ok=True)
    items, sets = [], {}
    fns = {"rugd": rugd, "goose": goose, "coco": coco, "trimbot": trimbot, "openimages": openimages, "oitopics": oitopics}
    default = {"rugd": 0, "goose": 0, "coco": 0, "trimbot": 0, "openimages": 150, "oitopics": 0}   # the first four: tried 2026-12-04, their labels thrown away
    for key, fn in fns.items():
        n = int(arg.get(key, default[key]))
        if n <= 0:
            continue
        t0, before = time.time(), len(items)
        try:
            classes, seen, held = fn(out_dir, items, n, random.Random(f"{seed}-{key}"))
        except Exception as e:  # noqa: BLE001 -- one source down is not the others lost
            say(f"lessons: {SETS[key]['name']}: NOT FETCHED ({type(e).__name__}: {str(e)[:120]})")
            continue
        sets[key] = {**SETS[key], "classes": classes, "suggest": SUGGEST.get(key, {})}
        say(f"lessons: {SETS[key]['name']}: {len(items) - before} pictures kept of {seen} looked at, {time.time() - t0:.0f} s; pictures holding each class: "
            + ", ".join(f"{c} {v}" for c, v in list(held.items())[:16]))
    random.Random(seed).shuffle(items)   # the owner: "randomize them"
    json.dump({"v": 1, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seed": seed, "sets": sets, "items": items},
              open(os.path.join(out_dir, "index.json"), "w"))
    size = sum(os.path.getsize(os.path.join(out_dir, d, f)) for d in ("img", "mask") for f in os.listdir(os.path.join(out_dir, d)))
    say(f"lessons: {len(items)} pictures from {len(sets)} sources, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
