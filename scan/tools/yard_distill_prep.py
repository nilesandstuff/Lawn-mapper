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
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names_score as N  # noqa: E402

# THE KINDS (the owner, 2026-11-28: "I do want to add concrete, blacktop, gravel, and paving (brick and stone) labels.
# And evergreen, and plant. And we don't need stairs"; the same list as scan/public/label-tools.js KINDS). "pavers" is
# brick and stone; "tree" a tree that is not an evergreen. A GROUP (200 + n) is a lesson that says only "one of these":
# the owner's earlier "paving" and "tree", named before the list could tell them apart.
KINDS = ["other", "grass", "mulch", "bare ground", "gravel", "concrete", "blacktop", "pavers", "rock", "plant", "shrub",
         "tree", "evergreen", "building", "wall", "deck", "pergola", "fence", "pool", "hot tub", "sky", "movable", "snow", "other solid", "other open", "water body", "window"]   # "wall": low freestanding masonry (the owner, 2026-12-04)
# ONE KIND FOR A HOUSE AND A SHED (the owner, 2026-12-04: "fold 'house' and 'shed' into building. They're the same for our
# purposes. That also helps lump in more vague things like playsets"); and "tree" is any tree that is not a segment of
# evergreens only. Lists saved before that, and the words below, still say house and shed: both are building.
ALIAS = {"house": "building", "shed": "building"}
GROUPS = {201: ["concrete", "blacktop", "pavers"], 202: ["tree", "evergreen"], 203: ["shrub", "evergreen"]}
# 203, A SHRUB THAT MAY BE AN EVERGREEN (2026-12-05, docs/SCAN-PLAN.md 175-176): taught with the public pictures, the
# labeller found the owner's own evergreens 13-20% of the time against 56-72% without them, taking them for shrubs. The
# owner: "I wasn't very consistent with hedges like boxwoods, i think they might have been sometimes called shrub on
# the public photos. I was very consistent with arborvitaes and evergreen trees". So a public picture's "shrub" says
# only "a shrub or an evergreen": it no longer teaches that dense dark green is NOT evergreen. Study word in the
# environment YARD_PUBLIC_SHRUB=asis puts it back as named.


def code_of(name, saved=KINDS):
    """A kind's name as a list saved it -> ours: its index, a group's code, or 255 (no longer a kind: stairs)."""
    if name == "paving" and "concrete" not in saved:
        return 201
    if name == "tree" and "evergreen" not in saved:
        return 202
    name = ALIAS.get(name, name)
    return KINDS.index(name) if name in KINDS else 255


# names_score's fine kinds (the owner's earlier names, and the labellers') -> ours
TO = {"grass": "grass", "mulch": "mulch", "bare ground": "bare ground", "paving": "paving", "rock": "rock",
      "shrub": "shrub", "tree": "tree", "house": "house", "deck": "deck", "fence": "fence",
      "pool": "pool", "hot tub": "hot tub", "shed": "shed", "sky": "sky", "planter": "house", "retaining wall": "wall",
      "pergola": "deck", "equipment": "movable", "vehicle": "movable", "furniture": "movable", "person": "movable",
      "water": "pool"}
OLD = ["paving", "tree"]     # names_score's list cannot split these: as the groups
# THE OWNER'S OWN WORDS, AS THEY ARE (2026-11-28; the owner: they had already been naming "concrete", "gravel",
# "paving" for brick and stone, "evergreen" and "plant" on the naming page): a word that is one of our kinds is that
# kind, not names_score's broader one. "paving" is pavers on a walk where the owner also named concrete (so paving was
# not concrete), else the paved group; "tree" is a tree that is not an evergreen on a walk where they also named
# evergreens, else the group. Stairs and a garden bed (soil, mulch and plants together) are not taught.
OWN_WORD = {"concrete": "concrete", "cement": "concrete", "concrete slab": "concrete", "blacktop": "blacktop",
            "asphalt": "blacktop", "gravel": "gravel", "pea gravel": "gravel", "crushed stone": "gravel",
            "paver": "pavers", "pavers": "pavers", "brick paver": "pavers", "stone paver": "pavers", "flagstone": "pavers",
            "brick and stone": "pavers", "evergreen": "evergreen", "evergreen tree": "evergreen", "pine": "evergreen",
            "spruce": "evergreen", "fir": "evergreen", "arborvitae": "evergreen", "plant": "plant", "flower": "plant",
            "ground cover": "plant", "groundcover": "plant", "hosta": "plant"}
NOT_TAUGHT = {"stairs", "stair", "step", "steps", "garden bed", "chain link", "chain-link"}


def plain_word(nm):
    w = re.sub(r"[-_]+", " ", (nm or "").strip().lower())
    w = re.sub(r"\s+", " ", re.sub(r"[()]", " ", w)).strip()
    return w


def word_code(nm, has_concrete, has_evergreen):
    """One of the owner's names -> our code (an index, a group, or 255)."""
    w = plain_word(nm)
    for c in (w, w[:-1] if w.endswith("s") else w, re.sub(r"^(a|an|the) ", "", w)):
        if c in NOT_TAUGHT:
            return 255
        if c in OWN_WORD:
            return code_of(OWN_WORD[c])
        if c.startswith("paving"):
            return KINDS.index("pavers") if has_concrete else 201
        if c in ("tree", "deciduous tree"):
            return KINDS.index("tree") if (has_evergreen or c == "deciduous tree") else 202
    k = N.kind_of(nm)
    return code_of(TO[k], OLD) if k in TO else 255


def owner_codes(d, seg, names):
    """Each picture's shape map -> our code per pixel (255 not named), from the owner's words as they are. -> (maps,
    shapes named, words seen {word: (code, shapes)})."""
    from PIL import Image
    th, sh = names.get("names", {}), names.get("shapes", {})
    allw = {plain_word(v) for v in list(th.values()) + list(sh.values()) if v}
    has_c = any(w in ("concrete", "cement") for w in allw)
    has_e = any(w.startswith("evergreen") or w in ("pine", "spruce", "fir", "arborvitae") for w in allw)
    maps, n_named, seen = [], 0, {}
    for p, pic in enumerate(seg["pictures"]):
        f = os.path.join(d, f"seg-{p:04d}.png")
        if not os.path.exists(f):
            maps.append(None)
            continue
        rg = np.asarray(Image.open(f).convert("RGB"))
        m = (rg[..., 0].astype(np.int32) << 8) | rg[..., 1]
        lut = np.full(int(m.max()) + 1, 255, np.uint8)
        for sid, (thing, _px, _cells) in pic["shapes"].items():
            own = sh.get(f"{p}:{sid}")
            nm = own if own is not None else th.get(str(thing), "")
            if not nm:
                continue
            c = word_code(nm, has_c, has_e)
            w = plain_word(nm); seen.setdefault(w, [c, 0]); seen[w][1] += 1
            if c != 255 and int(sid) < len(lut):
                lut[int(sid)] = c; n_named += 1
        maps.append(lut[m])
    return maps, n_named, seen, has_c, has_e


CLIPSEG_GOOD = {code_of(k, OLD) for k in ("grass", "paving", "bare ground", "house", "sky")}
PANOPTIC_GOOD = {code_of(k, OLD) for k in ("rock", "shrub", "tree", "house", "movable")}
TTW, TTH = 80, 176
HOLD = 0.25


def to_ours(m):
    """A names_score fine-kind map (0 nothing, 1 + FINE index) -> ours (255 nothing)."""
    lut = np.full(len(N.FINE) + 1, 255, np.uint8)
    for i, k in enumerate(N.FINE):
        if k in TO:
            lut[i + 1] = code_of(TO[k], OLD)
    return lut[m]


def teacher(cs, pn):
    """CLIPSeg and the panoptic model, each trusted only on its own good kinds; where both speak and differ, nothing."""
    good_c = np.isin(cs, list(CLIPSEG_GOOD))
    good_p = np.isin(pn, list(PANOPTIC_GOOD))
    t = np.full(cs.shape, 255, np.uint8)
    t[good_c] = cs[good_c]
    t[good_p & ~good_c] = pn[good_p & ~good_c]
    t[good_c & good_p & (cs != pn)] = 255
    return t


def keys_times(d):
    """The walk's photos' times (keys-*.json), by name."""
    t = {}
    for n in sorted(os.listdir(d)):
        if re.fullmatch(r"keys-\d+\.json", n):
            for k in json.load(open(os.path.join(d, n))):
                t[k["name"]] = k.get("t", 0)
    return t


def fix_lessons(d):
    """THE OWNER'S CORRECTIONS (scan/public/label.html, 2026-11-28; the format in label-tools.js): fix.json and
    fix-NNNN.png -> { photo: lessons on the teaching grid (ours, 255 none) }. Taught: what the owner drew (green 1), and
    on a photo they marked done the labeller's guess they accepted (green 2); never "unsure", never an unaccepted guess.
    The label grid is twice the teaching grid: a teaching cell takes a kind when two or more of its four cells are
    taught and all of those agree (an edge between two kinds is left untaught)."""
    f = os.path.join(d, "fix.json")
    if not os.path.exists(f):
        return {}
    from PIL import Image
    fx = json.load(open(f))
    fk = fx.get("kinds") or KINDS
    lut = np.full(256, 255, np.uint8)
    for i, k in enumerate(fk):
        lut[i + 1] = code_of(k, fk)
    for g in GROUPS:
        lut[g] = g
    out = {}
    for name, meta in (fx.get("photos") or {}).items():
        m = re.fullmatch(r"key-(\d{4})\.jpg", name)
        png = os.path.join(d, f"fix-{m.group(1)}.png") if m else ""
        if not (m and os.path.exists(png)):
            continue
        a = np.asarray(Image.open(png).convert("RGBA"))
        r, g = a[..., 0], a[..., 1]
        teach = (r > 0) & ((g == 1) | (bool(meta.get("done")) & (g == 2)))
        t = np.where(teach, lut[r], 255).astype(np.int16)
        H2, W2 = t.shape
        if (H2, W2) != (2 * TTH, 2 * TTW):
            t = N.resize_nearest(t.astype(np.uint8), (2 * TTH, 2 * TTW)).astype(np.int16)
        b = t.reshape(TTH, 2, TTW, 2).transpose(0, 2, 1, 3).reshape(TTH, TTW, 4)
        ok = b != 255
        lo, hi = np.where(ok, b, 999).min(-1), np.where(ok, b, -1).max(-1)
        out[name] = np.where((ok.sum(-1) >= 2) & (lo == hi), lo, 255).astype(np.uint8)
    return out


def prep_walk(d, wi, owner_only, torch):
    """One walk -> its pictures, lessons, owner cells, held-out run, and the yardstick counts. Its lessons: the owner's
    names on the shapes (seg-names.json), and their corrections of the labeller (fix.json), the corrections first
    where both speak."""
    grid = (TTH, TTW)
    small = lambda m: N.resize_nearest(m, grid)
    times, own, pan_of, n_named, from_names = keys_times(d), {}, {}, 0, []
    if os.path.exists(os.path.join(d, "seg.json")) and os.path.exists(os.path.join(d, "seg-names.json")):
        seg, names = json.load(open(os.path.join(d, "seg.json"))), json.load(open(os.path.join(d, "seg-names.json")))
        truth, n_named, seen, has_c, has_e = owner_codes(d, seg, names)
        nm_ = lambda c: KINDS[c] if c < len(KINDS) else (" or ".join(GROUPS[c]) if c in GROUPS else "not taught")
        # the owner's words are plain letters (allowed in the log); counts of shapes
        print(f"  walk {wi + 1}: the owner's words -> kinds (paving as pavers: {'yes, concrete named too' if has_c else 'no'}; tree as not evergreen: {'yes, evergreens named too' if has_e else 'no'}): "
              + ", ".join(f"{w} -> {nm_(c)} {n}" for w, (c, n) in sorted(seen.items(), key=lambda x: -x[1][1])) + ".")
        pics = seg["pictures"]
        mf = os.path.join(d, "segments-masks.npz")
        pan = N.panoptic_maps(np.load(mf, allow_pickle=False), len(pics)) if os.path.exists(mf) else None
        for p, pic in enumerate(pics):
            if truth[p] is None or not (truth[p] != 255).any() or not os.path.exists(os.path.join(d, pic["photo"])):
                continue
            own[pic["photo"]] = small(truth[p]); from_names.append(pic["photo"])
            times.setdefault(pic["photo"], pic["t"])
            if pan is not None:
                pan_of[pic["photo"]] = to_ours(small(pan[p]))
    fixes = fix_lessons(d)
    try:
        public_ = json.load(open(os.path.join(d, "meta.json"))).get("kind") == "public pictures"
    except Exception:
        public_ = False
    if public_ and os.environ.get("YARD_PUBLIC_SHRUB") != "asis":
        sh_ = KINDS.index("shrub"); moved_ = 0
        for nm in fixes:
            moved_ += int((fixes[nm] == sh_).sum())
            fixes[nm] = np.where(fixes[nm] == sh_, 203, fixes[nm]).astype(np.uint8)
        print(f"  walk {wi + 1}: PUBLIC PICTURES, {moved_:,} cells named shrub taught as 'a shrub or an evergreen'.")
    n_fixed = 0
    for nm, t in fixes.items():
        if not (t != 255).any() or not os.path.exists(os.path.join(d, nm)):
            continue
        n_fixed += 1
        own[nm] = np.where(t != 255, t, own[nm]) if nm in own else t
    use = sorted(own, key=lambda nm: times.get(nm, 0))
    yard = {"clipseg": [0, 0], "panoptic": [0, 0], "teacher": [0, 0]}
    if not use:
        print(f"  walk {wi + 1}: nothing named or corrected.")
        return [], [], [], np.zeros(0, np.uint8), yard
    # CLIPSeg for the yardstick (and the teacher, when not the owner's lessons only), on the named walks' photos only
    named_use = [nm for nm in use if nm in set(from_names)]
    cs = dict(zip(named_use, N.clipseg_maps(d, named_use, [grid] * len(named_use), torch, print))) if named_use else {}
    # the held-out run: the quarter of the pictures, by time, whose share of the owner's cells is closest to a quarter
    named_px = np.array([(own[nm] != 255).sum() for nm in use], np.float64)
    k = max(1, int(round(HOLD * len(use))))
    best, s0 = 0, None
    for s in range(0, len(use) - k + 1):
        share = named_px[s:s + k].sum() / max(1, named_px.sum())
        if s0 is None or abs(share - HOLD) < s0:
            best, s0 = s, abs(share - HOLD)
    hold = np.zeros(len(use), np.uint8)
    hold[best:best + k] = 1
    # PUBLIC PICTURES ARE NEVER HELD OUT (2026-12-05; scan/tools/lessons_walk.py; docs/SCAN-PLAN.md 171): a "walk" of
    # public pictures cut to the phone's frame teaches only. The test stays the owner's own held-out photos, so a
    # labeller taught with the public pictures and one taught without them are judged on the same pictures.
    try:
        public = json.load(open(os.path.join(d, "meta.json"))).get("kind") == "public pictures"
    except Exception:
        public = False
    if public:
        hold[:] = 0
        print(f"  walk {wi + 1}: PUBLIC PICTURES, none held out.")
    blobs, target, owner = [], [], []
    for i, nm in enumerate(use):
        o_ = own[nm]
        c = to_ours(cs[nm]) if nm in cs else np.full(grid, 255, np.uint8)
        pn = pan_of.get(nm, np.full(grid, 255, np.uint8))
        # THE OWNER'S LESSONS ONLY (the owner, 2026-11-28: "only do training on labels that I made... I avoided labeling
        # things with ambiguous segments"): what they did not name or correct is not taught at all
        t = o_ if owner_only else np.where(o_ != 255, o_, teacher(c, pn))
        blobs.append(open(os.path.join(d, nm), "rb").read())
        target.append(t); owner.append(o_)
        if hold[i] and nm in cs:
            on = o_ != 255
            for nm_, m in (("clipseg", c), ("panoptic", pn), ("teacher", teacher(c, pn))):
                yard[nm_][0] += int((m[on] == o_[on]).sum()); yard[nm_][1] += int(on.sum())
    print(f"  walk {wi + 1}: {len(use)} pictures with the owner's lessons ({n_named:,} shapes named; {n_fixed} photos corrected), {int(hold.sum())} held out, a run of the walk by time holding {100 * named_px[hold == 1].sum() / max(1, named_px.sum()):.0f}% of its owner cells"
          + ("; the yardstick there: " + ", ".join(f"{nm} {100 * a / max(1, b):.0f}%" for nm, (a, b) in yard.items() if b) if any(b for _, b in yard.values()) else "") + ".")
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
        if not (os.path.exists(os.path.join(d, "seg-names.json")) or os.path.exists(os.path.join(d, "fix.json"))):
            print(f"  walk {wi + 1}: no names and no corrections; left out.")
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
             groups=json.dumps({str(g): [KINDS.index(k) for k in m] for g, m in GROUPS.items()}),
             yardstick=json.dumps({nm: round(a / max(1, b), 3) for nm, (a, b) in yard.items()}))
    lab = T != 255
    nm = lambda j: KINDS[j] if j < len(KINDS) else " or ".join(GROUPS[j])
    codes = list(range(len(KINDS))) + list(GROUPS)
    share = ", ".join(f"{nm(j)} {100 * (T == j).sum() / max(1, lab.sum()):.1f}%" for j in codes if (T == j).any())
    held = ", ".join(f"{nm(j)} {int((O[H == 1] == j).sum()):,}" for j in codes if (O[H == 1] == j).any())
    print(f"Ready: {len(blobs)} pictures of {len(set(walk))} walks ({int(H.sum())} held out), {cuts[-1] / 1e6:.0f} MB of JPEG; {100 * lab.mean():.0f}% of the cells taught ({'the owner' + chr(39) + 's names only' if owner_only else 'the owner' + chr(39) + 's names, and the teacher elsewhere'}).")
    print(f"  The lessons by kind: {share}.")
    print(f"  The held-out owner cells by kind: {held}.")
    print(f"  THE YARDSTICK, every held-out owner cell: " + ", ".join(f"{nm} {100 * a / max(1, b):.0f}%" for nm, (a, b) in yard.items() if b) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
