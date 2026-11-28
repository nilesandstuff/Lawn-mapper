"""
THE YARD LABELLER'S LESSONS: THE OWNER'S NAMES, AND THE BEST LABELLER BY KIND WHERE THEY GAVE NONE (core session,
2026-11-28). After every labeller was scored against the owner's names (docs/SCAN-PLAN.md 104): no labeller gets a deck,
a pool, a shed or a hot tub (all call them house), mulch only OWLv2 half the time, and the best labeller differs kind by
kind. The owner: "Sounds good, keep going" -- to a phone-sized labeller taught on their names.

For each picture of a named walk, a target on distill_modal.py's grid (TTW x TTH):
    where the owner named the shape   their kind (also kept apart as `owner`, the answer key for the judging)
    elsewhere                         THE TEACHER: CLIPSeg where it says a kind it is good at (grass, paving, bare ground,
                                      house, sky: 73-97% on the owner's pixels), the panoptic model where it says one IT is
                                      good at (rock, stairs, shrub, tree, house, equipment, vehicle); the two disagreeing,
                                      nothing (255). The teacher never says deck, pool, shed or hot tub: those come from the
                                      owner's names only, and a pixel the teacher would call house inside a shape the owner
                                      called deck is the owner's.
    `hold`                            a quarter of the walk's pictures in one run by time, never taught on, judged on
                                      (neighbouring pictures see the same things: a random quarter would flatter it).
Also the teachers' own score on the held-out owner pixels, at the same grid, for the yardstick.

    python scan/tools/yard_distill_prep.py data.npz <named walk dir> [<named walk dir>...] [--owner-only]
Counts and shares only.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names_score as N  # noqa: E402

KINDS = ["other", "grass", "mulch", "bare ground", "paving", "rock", "shrub", "tree", "house", "deck", "stairs", "fence",
         "pool", "hot tub", "shed", "sky", "movable"]
# names_score's fine kinds -> ours
TO = {"grass": "grass", "mulch": "mulch", "bare ground": "bare ground", "paving": "paving", "rock": "rock",
      "shrub": "shrub", "tree": "tree", "house": "house", "deck": "deck", "stairs": "stairs", "fence": "fence",
      "pool": "pool", "hot tub": "hot tub", "shed": "shed", "sky": "sky", "planter": "house", "retaining wall": "house",
      "pergola": "deck", "equipment": "movable", "vehicle": "movable", "furniture": "movable", "person": "movable",
      "water": "pool"}
CLIPSEG_GOOD = {"grass", "paving", "bare ground", "house", "sky"}
PANOPTIC_GOOD = {"rock", "stairs", "shrub", "tree", "house", "movable"}
TTW, TTH = 80, 176
HOLD = 0.25


def to_ours(m):
    """A names_score fine-kind map (0 nothing, 1 + FINE index) -> ours (255 nothing)."""
    lut = np.full(len(N.FINE) + 1, 255, np.uint8)
    for i, k in enumerate(N.FINE):
        if k in TO:
            lut[i + 1] = KINDS.index(TO[k])
    return lut[m]


def teacher(cs, pn):
    """CLIPSeg and the panoptic model, each trusted only on its own good kinds; where both speak and differ, nothing."""
    good_c = np.isin(cs, [KINDS.index(k) for k in CLIPSEG_GOOD])
    good_p = np.isin(pn, [KINDS.index(k) for k in PANOPTIC_GOOD])
    t = np.full(cs.shape, 255, np.uint8)
    t[good_c] = cs[good_c]
    t[good_p & ~good_c] = pn[good_p & ~good_c]
    t[good_c & good_p & (cs != pn)] = 255
    return t


def prep_walk(d, wi, owner_only, torch):
    """One named walk -> its pictures, lessons, owner cells, held-out run, and the yardstick counts."""
    seg, names = json.load(open(os.path.join(d, "seg.json"))), json.load(open(os.path.join(d, "seg-names.json")))
    truth, shape_maps, _, _, n_named, _ = N.owner_maps(d, seg, names)
    pics = seg["pictures"]
    order = sorted(range(len(pics)), key=lambda p: pics[p]["t"])
    use = [p for p in order if shape_maps[p] is not None and truth[p] is not None and (truth[p] > 0).any()
           and os.path.exists(os.path.join(d, pics[p]["photo"]))]
    grid = (TTH, TTW)
    small = lambda m: N.resize_nearest(m, grid)
    mf = os.path.join(d, "segments-masks.npz")
    pan = N.panoptic_maps(np.load(mf, allow_pickle=False), len(pics)) if os.path.exists(mf) else None
    cs = N.clipseg_maps(d, [pics[p]["photo"] for p in use], [grid] * len(use), torch, print)
    # the held-out run: the quarter of the pictures, by time, whose share of the owner's cells is closest to a quarter
    named_px = np.array([(small(truth[p]) > 0).sum() for p in use], np.float64)
    k = max(1, int(round(HOLD * len(use))))
    best, s0 = 0, None
    for s in range(0, len(use) - k + 1):
        share = named_px[s:s + k].sum() / max(1, named_px.sum())
        if s0 is None or abs(share - HOLD) < s0:
            best, s0 = s, abs(share - HOLD)
    hold = np.zeros(len(use), np.uint8)
    hold[best:best + k] = 1
    blobs, target, owner = [], [], []
    yard = {"clipseg": [0, 0], "panoptic": [0, 0], "teacher": [0, 0]}
    for i, p in enumerate(use):
        own = to_ours(small(truth[p]))
        c = to_ours(cs[i])
        pn = to_ours(small(pan[p])) if pan is not None else np.full(grid, 255, np.uint8)
        # THE OWNER'S NAMES ONLY (the owner, 2026-11-28: "only do training on labels that I made... I avoided labeling
        # things with ambiguous segments"): what they did not name is not taught at all
        t = own if owner_only else np.where(own != 255, own, teacher(c, pn))
        blobs.append(open(os.path.join(d, pics[p]["photo"]), "rb").read())
        target.append(t); owner.append(own)
        if hold[i]:
            on = own != 255
            for nm, m in (("clipseg", c), ("panoptic", pn), ("teacher", teacher(c, pn))) if pan is not None else (("clipseg", c),):
                yard[nm][0] += int((m[on] == own[on]).sum()); yard[nm][1] += int(on.sum())
    print(f"  walk {wi + 1}: {len(use)} pictures with the owner's names ({n_named:,} shapes named), {int(hold.sum())} held out, a run of the walk by time holding {100 * named_px[hold == 1].sum() / max(1, named_px.sum()):.0f}% of its owner cells; the yardstick there: "
          + ", ".join(f"{nm} {100 * a / max(1, b):.0f}%" for nm, (a, b) in yard.items() if b and (nm != "panoptic" or pan is not None)) + ".")
    return blobs, target, owner, hold, yard


def main():
    args = sys.argv[1:]
    owner_only = "--owner-only" in args
    args = [a for a in args if a != "--owner-only"]
    out, dirs = args[0], [d for d in args[1:] if os.path.isdir(d)]
    import torch
    torch.set_num_threads(os.cpu_count() or 2)
    blobs, target, owner, hold, walk = [], [], [], [], []
    yard = {}
    for wi, d in enumerate(dirs):
        if not os.path.exists(os.path.join(d, "seg-names.json")):
            print(f"  walk {wi + 1}: no names; left out.")
            continue
        b, t, o, h, y = prep_walk(d, wi, owner_only, torch)
        blobs += b; target += t; owner += o; hold += list(h); walk += [wi] * len(b)
        for nm, (a, c) in y.items():
            yard.setdefault(nm, [0, 0]); yard[nm][0] += a; yard[nm][1] += c
    if not blobs:
        print("Nothing to teach from."); return 1
    T, O, H = np.stack(target), np.stack(owner), np.array(hold, np.uint8)
    cuts = np.cumsum([0] + [len(b) for b in blobs]).astype(np.int64)
    np.savez(out, jpeg=np.frombuffer(b"".join(blobs), np.uint8), cuts=cuts, target=T, owner=O, hold=H,
             walk=np.array(walk, np.int64), kinds=json.dumps(KINDS), base_map=json.dumps({}),
             yardstick=json.dumps({nm: round(a / max(1, b), 3) for nm, (a, b) in yard.items()}))
    lab = T != 255
    share = ", ".join(f"{KINDS[j]} {100 * (T == j).sum() / max(1, lab.sum()):.1f}%" for j in range(len(KINDS)) if (T == j).any())
    held = ", ".join(f"{KINDS[j]} {int((O[H == 1] == j).sum()):,}" for j in range(len(KINDS)) if (O[H == 1] == j).any())
    print(f"Ready: {len(blobs)} pictures of {len(set(walk))} walks ({int(H.sum())} held out), {cuts[-1] / 1e6:.0f} MB of JPEG; {100 * lab.mean():.0f}% of the cells taught ({'the owner' + chr(39) + 's names only' if owner_only else 'the owner' + chr(39) + 's names, and the teacher elsewhere'}).")
    print(f"  The lessons by kind: {share}.")
    print(f"  The held-out owner cells by kind: {held}.")
    print(f"  THE YARDSTICK, every held-out owner cell: " + ", ".join(f"{nm} {100 * a / max(1, b):.0f}%" for nm, (a, b) in yard.items() if b) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
