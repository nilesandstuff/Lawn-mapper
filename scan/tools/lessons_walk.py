"""
PUBLIC PICTURES AS A "WALK" FOR THE LABEL-CORRECTION PAGE (core session, 2026-12-04).

The owner went through the public sets' own labels (docs/SCAN-PLAN.md 170): "These labels aren't good, and the
segments aren't consistently good either... they all had issues." So the sources' labels are thrown away and the
pictures go through the page the owner already uses on their own walks (scan/public/label.html: the labeller's guess,
tap an object for Segment Anything's outline, a brush): "I liked the way that page was set up... I was able to tap in
different spots to get the segments just right." Every lesson is then one the owner made.

That page, the labeller and the teacher's prep all work on a walk's photos, which are a phone's portrait frames. So a
picture is CUT to that frame here (320 x 704, the labeller's input) rather than squashed into it: one cut from a
picture that is already tall, up to two side by side from a wide one. The cuts are written as key-NNNN.jpg with a
meta.json that keeps each one's source and licence, and put in the twin bucket as a walk named e.g. public-1 (not a
13-digit id, so no automatic step ever takes it for a real walk).

  python scan/tools/lessons_walk.py <lessons dir (index.json, img/, state.json if any)> <out dir> [seed=1] [only=openimages]

Left out: a picture the owner REJECTED on the first page (state.json), and a cut that would be under 200 px wide.
Prints counts only.
"""
import json
import os
import random
import sys

from PIL import Image

RATIO = 320 / 704      # the labeller's frame, width over height
MIN_W = 200
MAX_H = 1408


def cuts_of(w, h, rng):
    """-> [(left, top, right, bottom)] in the picture's pixels."""
    if w / h <= RATIO:                       # taller than the frame: the middle, by height
        ch = round(w / RATIO)
        top = (h - ch) // 2
        return [(0, top, w, top + ch)]
    cw = round(h * RATIO)
    n = min(2, w // cw)
    if n <= 1:
        x = rng.randint(0, w - cw)
        return [(x, 0, x + cw, h)]
    # two, side by side somewhere across the picture, never overlapping
    slack = w - 2 * cw
    a = rng.randint(0, slack)
    b = rng.randint(a + cw, w - cw)
    return [(a, 0, a + cw, h), (b, 0, b + cw, h)]


def main():
    src, out = sys.argv[1], sys.argv[2]
    arg = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    seed = int(arg.get("seed", 1))
    only = set(filter(None, arg.get("only", "").split(",")))   # the sources taken (none given: all)
    rng = random.Random(seed)
    index = json.load(open(os.path.join(src, "index.json")))
    state = {}
    if os.path.exists(os.path.join(src, "state.json")):
        state = json.load(open(os.path.join(src, "state.json"))).get("pics", {})
    os.makedirs(out, exist_ok=True)
    made, rejected, small, missing, by_set = [], 0, 0, 0, {}
    # a photograph already in an earlier set (the same source picture picked twice, by yard and by topic) is not cut
    # again: the owner has been through it once
    elsewhere = {it["src"] for it in index["items"] if only and it["set"] not in only}
    again = 0
    for it in index["items"]:
        if only and it["set"] not in only:
            continue
        if it["src"] in elsewhere:
            again += 1
            continue
        if state.get(it["id"], {}).get("ok") == 0:
            rejected += 1
            continue
        f = os.path.join(src, "img", it["id"] + ".jpg")
        if not os.path.exists(f):
            missing += 1
            continue
        im = Image.open(f).convert("RGB")
        for box in cuts_of(im.width, im.height, rng):
            if box[2] - box[0] < MIN_W:
                small += 1
                continue
            c = im.crop(box)
            if c.height > MAX_H:
                c = c.resize((round(c.width * MAX_H / c.height), MAX_H), Image.LANCZOS)
            s = index["sets"][it["set"]]
            made.append((c, {"set": it["set"], "source": s["name"], "src": it["src"], "licence": it.get("lic") or s["licence"], "by": it.get("by", ""), "author": it.get("author", ""), "tags": it.get("tags", []), "cite": s["cite"],
                             "approved": state.get(it["id"], {}).get("ok") == 1}))
    rng.shuffle(made)
    photos = {}
    for k, (c, info) in enumerate(made):
        name = f"key-{k + 1:04d}.jpg"
        c.save(os.path.join(out, name), quality=88)
        photos[name] = info
        by_set[info["source"]] = by_set.get(info["source"], 0) + 1
    json.dump({"v": 1, "kind": "public pictures", "title": "Public pictures", "photos": photos}, open(os.path.join(out, "meta.json"), "w"))
    print(f"lessons-walk: {len(made)} portrait cuts from the pictures taken ({rejected} rejected by the owner left out, {again} already in an earlier set left out, {small} cuts too narrow, {missing} not found): "
          + ", ".join(f"{k} {v}" for k, v in sorted(by_set.items())), flush=True)


if __name__ == "__main__":
    main()
