#!/usr/bin/env python3
"""ANOTHER MATCHER BETWEEN THE PHOTOS OF TWO WALKS, TRIED ON PAIRS WHOSE ANSWER IS KNOWN (core session, 2026-12-27; docs/TWIN-TUNING.md 6.78, the rule, written before this was built; the bench alone: it places nothing, and nothing live reads it).

Of a lost walk's untied spots nearly nine in ten had their photos compared, and SIFT made nothing of them (6.75). Here the very same pairs are put to matchers that were taught. WHAT IS CHANGED AND NOTHING ELSE: which marks a photo has and which of them match. The depth at a mark, the
turn and shift, the bars on a tie, its doubt, the depths' word and the jury are photo_ties.py's and photo_place.py's own.

  match_trial.py trial <plan> <work> --walk <raw> <photos> <grids | -> ... [--other <raw> <photos> <grids | -> ...] --weights <dir> [--arms aliked,xfeat,disk] [--minutes <n>]
                 one lot: <plan>/<walk>/onref.json is where the control's laying has each walk, as photo_place.py later has it. --other: walks of another lot, for pairs that cannot be of one place. SIFT is always asked, first
  match_trial.py fetch <dir>         the weights, each from its own fixed address and held to its sum
  match_trial.py --selftest [--weights <dir>]

THE PAIRS: U: each walk is looked for as if it were lost (photo_place.py ask, one way, as its word notie does), and its spots without a tie are told by no_tie's own way; of each that is not ALONE the 12 nearest pairs of photos, the lost walk lying where the control has it. NEAREST is by the usual laying's own measure: how far apart the two stood and how far apart they looked
(photo_ties.py pairs_of). T: 300 by lot of the ties SIFT has between the walks that stand (photo_place.py hold), which photos were near one another and which passed every sieve. X: 1,500 of this lot's photos in U and T against 300 by lot of the other lot's; and 1,500 of this lot's own, of two walks, whose cameras the control has 100 ft or more apart.
A TIE here is what photo_ties.py makes AND what the look then lets by: its own doubt, the two depths (second_look.py compare); in U the jury too, asked together with the look's own SIFT ties, for beside SIFT is where a matcher would work. A pair the arm ties has the arm's tie and not SIFT's as well. WITHIN 4 ft OF THE CONTROL'S PLACE is as 6.75 counted it: within 7 degrees too.
A tie found in both walks' turns at being lost is one tie. AGREE WITH ONE ANOTHER: of those that are not, such as have another by them, within 30 s in the same stretch, of another bunch, that says the same place within 3 ft and 7 degrees.
BAR 1 counts the pairs that were compared: one with a photo the arm finds no marks in tells nothing of its being fooled. More than one in ten so of either kind, or more of them failed than the bar has room for, and it is NOT TOLD.
BAR 4 AND SIFT: SIFT asked the very same pairs gains some spots too, by the asking and not by the matching. The bar is as it was written; beside it stand what SIFT gains, and how many of the arm's spots SIFT does not.
BAR 5, READ SO BEFORE ANY RUN: a lot's own pairs by 6.75's count, that is each from both its ends, and that decides; what it comes to with each pair asked once, as a bench that remembers its answers would, is said beside. Where SIFT gave nothing: all the pairs of the untied spots, counted the same way (the pairs SIFT made no tie of are nearly all of them, which is the first
count). Hours are wall time on this machine with all its processes, marks and pairs together.
THE PHOTOS go to a matcher in colour and otherwise as they are; nothing on the disk is touched. In memory two things are done, both counted in the log: a photo longer than 640 px is made that long, and one taken sideways is turned by quarters until down is down (each of these matchers finds nothing in a photo turned by 90 degrees, and the walk knows its down); the marks are carried back.
OUT OF TIME, or a walk that could not be looked for: what was not asked is said, and a bar that lacks any of it is NOT TOLD; only bar 1 can be missed on a part, for ties are never taken away by asking more.

THE MATCHERS: one package, kornia 0.9.2 (Apache-2.0), nothing of theirs run from elsewhere, no torch.hub; weights opened as tensors only.
  aliked  ALIKED's marks (code and weights BSD-3-Clause, Shiaoming/ALIKED: an app that ships them must carry its notice) matched by LightGlue (code and weights Apache-2.0, cvg/LightGlue)
  disk    DISK's marks (Apache-2.0, cvlab-epfl/disk) matched by LightGlue
  xfeat   XFeat's marks and its own small LightGlue (Apache-2.0, verlab/accelerated_features)
1,024 marks a photo. A match counts from a score of 0.3 for ALIKED and 0.5 for the other two, set before any run on public pictures: at the makers' own 0.1 two windows of ONE brick wall with nothing in common were tied by DISK in 4 of 12 and by XFeat in 6 to 8, at these in none. THAT IS THE DANGER BAR 1 CANNOT SEE: X holds no such pairs. What they were taught on, and its licences: read, docs/TWIN-TUNING.md 6.79; not settled for an app.

The log: counts, shares, inches, feet, minutes, days between walks, walk ids. Kept, private: <work>/match.npz and match.json: every pair, its set and what each arm said of it. No picture is kept.

BESIDE SIFT IN THE LOOK FOR A LOST WALK (docs/TWIN-TUNING.md 6.79; photo_place.py's bench, its word xfeat): Beside, below, puts pairs to one of these matchers by the very code of the trial.
"""
import copy
import hashlib
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo_place as PP  # noqa: E402  (first: it holds numpy, and whatever is loaded after it, to one thread a process)
import numpy as np  # noqa: E402

PL, PT, SL, TS, FT, IN = PP.PL, PP.PT, PP.SL, PP.TS, PP.FT, PP.IN
MARKS, LONG = 1024, 640                         # marks a photo; its longer side, px, at the most
CUTS = (.1, .3, .5)                             # how many match at each is told; an arm is judged at its own
HOW = dict(spot=12, T=300, X=1500, others=300)  # pairs a spot; pairs SIFT ties; pairs that cannot be of one place, of each of two kinds; photos of the other lot drawn for them
APART = 100 / FT                                # m
LACK = .1                                       # of the pairs of one kind of X: more than this without marks to compare, and bar 1 is not told
BAR = dict(fooled=3, true=.9, ties=30, tied=.8, off=2., gained=.25, reach=75., hours=2.)      # docs/TWIN-TUNING.md 6.78
SETS = ("U", "T", "X1", "X2")
_A, _D, _G, _X = "https://raw.githubusercontent.com/Shiaoming/ALIKED/683d7c65197395c0b3f01ebe76e1084a27e73a65/models/", "https://raw.githubusercontent.com/cvlab-epfl/disk/8dc6d4d65b47210f629e21ad1fbfb56944b11696/", "https://github.com/cvg/LightGlue/releases/download/v0.1_arxiv/", "https://raw.githubusercontent.com/verlab/accelerated_features/e92685f57f8318b18725c5c8c0bd28c7fe188d9a/weights/"
WEIGHTS = {"aliked-n16.pth": (_A, 2738091, "5be8704840ed662d9d8c561bf7279c222092674e7eb05fd0feab94899e9d82f2"), "aliked_lightglue.pth": (_G, 47632827, "d975e965b105311a6143194852297dff4f02aea5cc2e10cecfed966ca0e22503"),
           "depth-save.pth": (_D, 4375832, "9c2ee4ded238892dfa51569941372601e35e4a74aa6f84ea80053d2ab1c07abe"), "disk_lightglue.pth": (_G, 47631405, "b5b21d47ea24f2c5e501aec9c91b9716e4c8c3429a4dc1e615c133c4c9378335"),
           "xfeat.pt": (_X, 6247949, "0f5187fd7bedd26c7fe6acc9685444493a165a35ecc087b33c2db3627f3ea10b"), "xfeat-lighterglue.pt": (_X, 10820795, "766102df37f11189efe5b0811d1f47c72b22629b79bfabfcfff9d2a2f84654b8")}


def say(s):
    print(s[:880], flush=True)


# ---------------------------------------------------------------- the weights and the matchers

def whole(f, name):
    """Is this file the one meant, to the bit?"""
    return os.path.isfile(f) and os.path.getsize(f) == WEIGHTS[name][1] and hashlib.sha256(open(f, "rb").read()).hexdigest() == WEIGHTS[name][2]


def fetch(d, say=say):
    import urllib.request
    os.makedirs(d, exist_ok=True); new = 0
    for name, (at, size, _) in WEIGHTS.items():
        f = os.path.join(d, name)
        for go in range(5):
            if whole(f, name):
                break
            try:
                time.sleep(4 * go)
                with urllib.request.urlopen(at + name, timeout=90) as r, open(f + ".part", "wb") as o:
                    o.write(r.read(size + 1))
                if not whole(f + ".part", name):
                    raise ValueError("not the file that was meant")
                os.replace(f + ".part", f); new += 1
            except Exception as e:
                why = str(e) if isinstance(e, ValueError) else type(e).__name__
        else:
            raise SystemExit(f"weights: {name} could not be had: {why}")
    say(f"weights: {len(WEIGHTS)} files, {sum(v[1] for v in WEIGHTS.values()) / 1e6:.0f} MB, {new} of them fetched now, each held to its sum.")


def tensors(d, name):
    import torch
    f = os.path.join(d, name)
    if not whole(f, name):
        raise SystemExit(f"weights: {name} is not there, or not the file that was meant")
    return torch.load(f, map_location="cpu", weights_only=True)


def glue(d, name, **conf):
    """LightGlue with these weights. The makers' names of its parts are not the package's: renamed; not one of its own numbers may be left unset"""
    from kornia.feature import LightGlue
    m = LightGlue(None, filter_threshold=CUTS[0], **conf); T = {k[8:] if k.startswith("matcher.") else k: v for k, v in tensors(d, name).items() if not k.startswith("extractor.")}
    for i in range(m.conf.n_layers):
        T = {k.replace(f"self_attn.{i}", f"transformers.{i}.self_attn").replace(f"cross_attn.{i}", f"transformers.{i}.cross_attn"): v for k, v in T.items()}
    lack = set(m.load_state_dict(T, strict=False).missing_keys) & set(dict(m.named_parameters()))
    if lack:
        raise SystemExit(f"weights: {name}: {len(lack)} of its numbers are missing")
    return m.eval()


def quarters(R):
    """How many quarter turns (against the clock) stand a photo up: down is known (R: the camera's right, down, ahead in a frame whose third axis is up). One looking straight up or down: none"""
    x, y = -R[2, 0], -R[2, 1]; return 0 if math.hypot(x, y) < .17 else (0 if y > 0 else 2) if abs(y) >= abs(x) else 1 if x < 0 else 3


def back(uv, k, wh):
    """Marks of a picture turned k quarters against the clock, put back on it as it was, wh its size then"""
    for q in range(k, 0, -1):
        w = wh[(q - 1) % 2]; uv = np.stack([w - 1 - uv[:, 1], uv[:, 0]], 1)
    return uv


LAST = {}                                       # (what the last match in this process said by score: PT.one gives back the marks alone)


class Sift:
    """photo_ties.py as it stands"""
    key, name, match = "sift", "SIFT", None

    def see(s, job, R):
        return PT.look(job)


class Net:
    ALL = dict(aliked=("ALIKED + LIGHTGLUE", .3), disk=("DISK + LIGHTGLUE", .5), xfeat=("XFEAT + ITS SMALL LIGHTGLUE", .5))

    def __init__(s, key, d):
        import cv2
        import torch
        from kornia.feature import ALIKED, DISK, XFeat
        cv2.setNumThreads(1); torch.set_num_threads(1); s.key, (s.name, s.cut) = key, s.ALL[key]
        if key == "aliked":
            s.m = ALIKED("aliked-n16", max_num_keypoints=MARKS, detection_threshold=0.); s.m.load_state_dict(tensors(d, "aliked-n16.pth")); s.g = glue(d, "aliked_lightglue.pth", input_dim=128)
        elif key == "disk":
            s.m = DISK(); s.m.load_state_dict(tensors(d, "depth-save.pth")["extractor"]); s.g = glue(d, "disk_lightglue.pth", input_dim=128)
        else:
            s.m = XFeat(top_k=MARKS, detection_threshold=.05); s.m.net.load_state_dict(tensors(d, "xfeat.pt")); s.g = glue(d, "xfeat-lighterglue.pt", input_dim=64, descriptor_dim=96, n_layers=6, num_heads=1, depth_confidence=-1, width_confidence=.95)
        s.m.eval()

    def see(s, job, R):
        """One photo's marks, as photo_ties.py look has them: uv px of its key, what they look like, range, the depth's sure cells; and for the match where they lie in the picture it was shown, its size, and what was done to it: quarters, made smaller"""
        import cv2
        import torch
        path, stem, left, w, h, _ = job; g = cv2.imread(path, cv2.IMREAD_COLOR)
        if g is None or abs(math.log(g.shape[1] / g.shape[0] * h / w)) > .05:
            return None
        big = g.shape[1::-1]; z = min(1., LONG / max(big)); g = cv2.resize(g, (round(big[0] * z), round(big[1] * z)), interpolation=cv2.INTER_AREA) if z < 1 else g; wh, k = g.shape[1::-1], quarters(R); g = np.rot90(g, k)
        with torch.inference_mode():
            x = torch.from_numpy(g[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
            if s.key == "xfeat":
                f = s.m.detectAndCompute(x)[0]; p, d = f["keypoints"], f["descriptors"]
            else:
                f = (s.m(x) if s.key == "aliked" else s.m(x, MARKS, window_size=5, score_threshold=0., pad_if_not_divisible=True))[0]; p, d = f.keypoints, f.descriptors
        if len(p) < 30:
            return None
        p = p.numpy().astype(np.float32); uv = (back(p, k, wh) + .5) * [w / wh[0], h / wh[1]] - .5; r, raw = PT.depth_at(stem, left, uv, w, h) if stem else (np.full(len(uv), np.nan), None)
        return uv.astype(np.float32), d.numpy().astype(np.float16), r.astype(np.float32), raw, p, g.shape[1::-1], k, z < 1

    def match(s, x, y):
        """-> rows of the one, rows of the other"""
        import torch
        with torch.inference_mode():
            o = s.g({f"image{i}": dict(keypoints=torch.from_numpy(v[4])[None], descriptors=torch.from_numpy(v[1].astype(np.float32))[None], image_size=torch.tensor([v[5]])) for i, v in enumerate((x, y))}); m, c = o["matches"][0].numpy(), o["scores"][0].numpy()
        LAST["n"] = [int((c > v).sum()) for v in CUTS]; m = m[c > s.cut]; return m[:, 0], m[:, 1]


# ---------------------------------------------------------------- the asking, against the clock

NOW = {}


def saw(job):
    a, i = job; w = NOW["W"][a]
    try:
        return NOW["arm"].see(w["jobs"][i], w["R"][i])
    except Exception:                                       # (counted: an arm that fails must not pass for one that is not fooled)
        return "failed"


def answer(job):
    """What photo_ties.py makes of a pair -> (matched, tie or None or "failed"), matched at each of CUTS; None: a photo without marks"""
    LAST.clear()
    try:
        g = PT.one(job)
    except Exception:
        g = (0, "failed")
    return g and (*g, LAST.get("n"))


def shared(f, jobs, n, chunk=8):
    """photo_ties.py shared, but that one of its processes killed (a machine out of memory) ends it at once, where that one would wait for ever"""
    if n <= 1:
        return [f(j) for j in jobs]
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    from concurrent.futures.process import BrokenProcessPool
    try:
        with ProcessPoolExecutor(n, mp_context=mp.get_context("fork")) as pool:
            return list(pool.map(f, jobs, chunksize=chunk))
    except BrokenProcessPool:
        raise SystemExit("ONE OF ITS PROCESSES WAS KILLED (out of memory?). Ended here; the matchers judged above are kept. Ask the rest by themselves (arms=): the pairs are the same.") from None


def batches(f, jobs, size, chunk, n, left, whole=False):
    """All of it, or as much as there is time for; whole: a part is of no use, so none more once it is plain that it cannot be done -> answers, s"""
    out, t0 = [], time.time()
    while len(out) < len(jobs) and left() > 0 and not (whole and out and (time.time() - t0) / len(out) * (len(jobs) - len(out)) > left()):
        out += shared(f, jobs[len(out):len(out) + size], n, chunk)
    return out, time.time() - t0


def stands(g, K):
    """Is it a tie the look would let by (second_look.py compare)?"""
    t = g[1] if g else None; return isinstance(t, dict) and bool(t["sd"][0] * IN < K["loose"] and not (t["cells"] >= 60 and t["fit"] < K["fit"]))


class Beside:
    """ONE OF THESE MATCHERS ASKED BESIDE SIFT by photo_place.py's bench (core session, 2026-12-27; its word xfeat, docs/TWIN-TUNING.md 6.79): the pairs it is given and no others, by the trial's own reading, matching, score, processes and clock. A photo's marks are read once, when the first of its pairs is asked. W: the walks as the phone has them.
    left: seconds there still are. WHAT CANNOT BE ASKED IN TIME ENDS THE LOOK (second_look.py OutOfTime): a place found with some of its pairs unasked would be judged as if they had said nothing"""
    STEP, TELL = 4096, 600.                                 # (pairs between two looks at the clock for the log; s between two lines of how far it is)

    def __init__(s, arm, W, K, left=lambda: math.inf, say=say):
        s.arm, s.key, s.W, s.K, s.left, s.say, s.L = arm, arm.key, W, K, left, say, [{} for _ in W]; s.photos = s.pairs = s.lost = s.bare = s.failed = 0; s.read = s.matched = 0.; s.last = time.time()

    def _all(s, f, jobs, size, chunk):
        try:
            out, took = batches(f, jobs, size, chunk, int(s.K["jobs"]), s.left)
        except SystemExit:                                  # (its own word there speaks of the trial's matchers)
            raise SystemExit("ONE OF ITS PROCESSES WAS KILLED (out of memory?). Ended here: what is above stands for the walks it names, and the rule is not told.") from None
        return out, took

    def ask(s, todo):
        """-> what photo_ties.py makes of each pair with this matcher's marks and matches: (matched, tie or None or "failed"), or None: a photo without marks"""
        new = sorted({y[k:k + 2] for y in todo for k in (0, 2) if y[k + 1] not in s.L[y[k]]}); NOW.update(W=s.W, arm=s.arm); see, took = s._all(saw, new, 128, 4); s.read += took; s.photos += len(see)
        for (a, i), m in zip(new, see):
            s.L[a][i] = None if isinstance(m, str) else m; s.failed += isinstance(m, str); s.bare += m is None
        if len(see) < len(new):
            raise SL.OutOfTime
        was, got = dict(PT.NOW), []; PT.NOW.update(W=s.W, L=s.L, K=s.K, match=s.arm.match)
        try:
            for a in range(0, len(todo), s.STEP):
                v, took = s._all(answer, todo[a:a + s.STEP], 256, 4); s.matched += took; s.pairs += len(v); s.lost += sum(g is None for g in v); got += [g and g[:2] for g in v]; s.failed += sum(bool(g) and g[1] == "failed" for g in v)
                if len(got) < min(a + s.STEP, len(todo)):
                    raise SL.OutOfTime
                if time.time() - s.last > s.TELL:
                    s.last = time.time(); s.say(f"      {s.arm.name}: {len(got):,} of the {len(todo):,} pairs of one place; {s.pairs:,} in all, {s.matched / 60:.0f} min of matching" + (f", {s.left() / 60:.0f} min left." if s.left() < 1e6 else "."))
        finally:                                            # (or the usual matching would go by it)
            PT.NOW.clear(); PT.NOW.update(was)
        return got

    def ill(s):
        """WHY WHAT IT SAID CANNOT BE JUDGED, or nothing. More than one asking in a hundred failed; or more than LACK of the pairs, or of the photos of ONE walk (over three: fewer may be chance), had no marks to compare, as the trial's own bar 1 asks: pairs that were never compared speak for SIFT alone, and
        a whole walk whose photos fail is one failure a photo, too few among all the pairs to be seen"""
        why = ["MORE THAN ONE IN A HUNDRED FAILED"] * (100 * s.failed > s.photos + s.pairs) + [f"MORE THAN ONE PAIR IN {1 / LACK:.0f} HAD A PHOTO WITHOUT MARKS"] * (s.lost > LACK * s.pairs); bad = [(w["id"], sum(m is None for m in x.values()), len(x)) for w, x in zip(s.W, s.L)]
        return "; ".join(why + [f"walk {i}: {n:,} OF ITS {of:,} PHOTOS WITHOUT MARKS" for i, n, of in bad if n > max(3, LACK * of)])


# ---------------------------------------------------------------- the pairs

def nearest(H, g, was, most):
    """The nearest pairs of each untied spot that has any, the lost walk lying where the control has it (above) -> {pairs}, {all the pairs of those spots}"""
    i, shots = H["lost"], H["shots"]; W, w = H["P"][i], shots.raw[i]; Q = list(g["pairs"])
    if not Q:
        return set(), set()
    C, R = PP.lie(w, *PP.placed(was, np.interp(w["t"], W["t"], W["odo"])), H["size"]); ends = [(y[1], y[2], y[3]) if y[0] == i else (y[3], y[0], y[1]) for y in Q]; j = np.array([e[0] for e in ends]); far = [np.linalg.norm(C[a, :2] - shots.W[b]["place"][u, :2]) / 1.5 + math.degrees(math.acos(np.clip(R[a][:, 2] @ shots.W[b]["way"][u], -1, 1))) / 20 for a, b, u in ends]
    order = np.argsort(far, kind="stable"); out, all_ = set(), set()
    for s in np.flatnonzero(g["none"] & ~g["alone"]):
        k = order[g["near"][s][j[order]]]; out |= {Q[x] for x in k[:most]}; all_ |= {Q[x] for x in k}
    return out, all_


def shown(pairs):
    """How many photos these pairs are of"""
    return len({y[k:k + 2] for y in pairs for k in (0, 2)})


def tied_by(H):
    """The pairs of photos SIFT ties between two of the walks that stand"""
    walk, T, W = TS.numbered(H["P"])[1], H["T1"], H["shots"].raw; out = set()
    for p, q, t, u in zip(T["pa"], T["pb"], T["ta"], T["tb"]):
        a, b = walk[int(p)], walk[int(q)]
        if a != b:
            x, y = ((c, int(np.abs(W[c]["t"] - v).argmin())) for c, v in ((a, t), (b, u))); out.add((*min(x, y), *max(x, y)))
    return out


def by_lot(pool, n, r):
    return [pool[k] for k in np.sort(r.choice(len(pool), min(n, len(pool)), replace=False))] if len(pool) else []


def cannot(W, mine, others, plan, P, ids, how, r):
    """Pairs that cannot be of one place: these photos of the lot against the other lot's; and against one another where the control has the cameras APART, two walks"""
    k = by_lot(range(len(mine) * len(others)), how["X"], r); one = [(*mine[x // len(others)], *others[x % len(others)]) for x in k]; C = np.full((len(mine), 2), np.nan); w = np.array([a for a, _ in mine], int)
    for a in np.unique(w):
        d = os.path.join(plan, ids[a])
        if PP.stands(d):
            m = w == a; t = W[a]["t"][[i for b, i in mine if b == a]]; C[m] = PP.lie({n: v[[i for b, i in mine if b == a]] for n, v in W[a].items() if n in ("C", "R")}, *PP.placed(d, np.interp(t, P[a]["t"], P[a]["odo"])), 1.)[0][:, :2]
    far = np.argwhere(np.triu((np.linalg.norm(C[:, None] - C, axis=2) >= APART) & (w[:, None] != w))) if len(mine) else []
    return one, [(*min(mine[a], mine[b]), *max(mine[a], mine[b])) for a, b in by_lot(far, how["X"], r)]


# ---------------------------------------------------------------- the judging

def untied(looks, got, K):
    """An arm's answers of the pairs of U, in each walk's turn at being lost: put beside what that look had, the same sieves and jury over them (photo_place.py Held). got: {pair: answer}
    -> {walk: spots n, untied (not ALONE), gained, of these with one by SIFT already, near a tie before and after, which gained}, {tie: right, agrees with another that is not, the control left the other walk as the corners had it}"""
    rows, ties, turn = {}, {}, math.radians(TS.TURN)
    for x, H, g, pairs, _ in looks:
        shots = copy.copy(H["shots"]); mine = [y for y in pairs if y in got]; made = {(y[0], shots.raw[y[0]]["t"][y[1]], y[2], shots.raw[y[2]]["t"][y[3]]) for y in mine if stands(got[y], K)}
        shots.known, shots.done, shots.saw, shots.left = {y: got[y] for y in mine}, set(), set(), len(mine) + 1
        if shots.Z is not None:                             # (a pair this arm ties is not counted twice)
            k = np.array([y not in made for y in zip(shots.Z["wa"], shots.Z["ta"], shots.Z["wb"], shots.Z["tb"])], bool); shots.Z = {n: v[k] for n, v in shots.Z.items()}
        len(mine) and shots.compare(mine, 2, len(mine)); Z = g["ties"](TS.ties_of([shots.ties()], H["P"])); new = Z[Z[:, 5] == 2]; his = new[:, 4] > 0; ask = g["none"] & ~g["alone"]; gain = ask & g["tied"](new[his]); old = g["old"][g["old"][:, 4] > 0]
        rows[x] = dict(n=g["n"], none=int(g["none"].sum()), ask=int(ask.sum()), gained=int(gain.sum()), had=int((gain & g["tied"](old)).sum()), before=int(g["within"](old).sum()), after=int(g["within"](Z[Z[:, 4] > 0]).sum()), which=gain)
        walk = TS.numbered(H["P"])[1]
        for k, v in enumerate(new):
            same = not his[k] and bool((~his & (new[:, 0] == v[0]) & (new[:, 11] != v[11]) & (np.abs(new[:, 1] - v[1]) <= 2 * PP.NEAR_S) & (np.hypot(*(new[:, 8:10] - v[8:10]).T) < PP.MIND) & (np.abs(PP.wrap(new[:, 10] - v[10])) < turn)).any())
            b = walk[int(v[6])]; left = not his[k] and bool(PL.left_at(H["where"][b], np.interp([v[7]], H["P"][b]["t"], H["P"][b]["odo"]))[0]); a = tuple(sorted(((H["lost"], v[1]), (b, v[7])))); r = ties.setdefault(a, [True, False, False]); r[0] &= bool(his[k]); r[1] |= same; r[2] |= left
    return rows, ties


def rule(c, say=say):
    """6.78 BAR BY BAR. c: x (ties of each kind of X), nx (pairs of each that were compared), lack (with a photo without marks, failed), xfull, sift (its own count there, None: not known), u (ties, right), ufull, t (asked, tied, in off), tfull, spots (not ALONE, gained), reach (% before, after), own (SIFT's gained and its % after, on the same pairs; the spots gained that SIFT does not; None), looks (every walk looked for),
    hours (all pairs, those of untied spots, each counted from both ends and once; None),
    sound (under one asking in a hundred failed) -> [(bar, True | False | None: not told)]"""
    out, ok = [], c["sound"]; word = lambda v: "NOT TOLD" if v is None else "pass" if v else "NO"  # noqa: E731

    def bar(n, v, what):
        out.append((n, v)); say(f"    {n}. {what}: {word(v)}")
    more = f" ({c['lack'][0]:,} more had a photo without marks, {c['lack'][1]:,} failed)" if sum(c["lack"]) else ""        # (apart: Python 3.11, S4's, takes no quotes within the same quotes)
    x, most = sum(c["x"]), None if c["sift"] is None else max(BAR["fooled"], c["sift"]); bar(1, False if most is not None and x > most else None if most is None or not c["xfull"] or not ok or x + c["lack"][1] > most else True, f"NOT FOOLED: ties in pairs that cannot be of one place: {c['x'][0]} of {c['nx'][0]:,} compared with the other lot, {c['x'][1]} of {c['nx'][1]:,} of this lot 100 ft or more apart{more}; asked: {'not known, SIFT was not asked them all' if most is None else f'{most} at most in all'}")
    n, r = c["u"]; bar(2, None if not c["ufull"] or not c["looks"] or not ok or n < BAR["ties"] else r >= BAR["true"] * n, f"TRUE: {r} of its {n} ties of the untied spots within {TS.TOL * FT:.0f} ft of the control's place{f' ({100 * r / n:.0f}%)' if n else ''}; asked: 90%, of {BAR['ties']} ties or more")
    n, r, off = c["t"]; bar(3, None if not c["tfull"] or not ok else bool(r >= BAR["tied"] * n and off <= BAR["off"]), f"NOT WORSE WHERE SIFT WORKS: {r} of {n} tied{f' ({100 * r / n:.0f}%)' if n else ''}, asked: 80%; the middle one {'none' if not math.isfinite(off) else format(off, '.1f') + ' in'} from SIFT's place, asked: {BAR['off']:.0f} at most")
    n, r = c["spots"]; bar(4, None if not c["ufull"] or not c["looks"] or not ok or not n else bool(r >= BAR["gained"] * n and c["reach"][1] >= BAR["reach"]), f"WORTH IT: {r} of {n} untied spots that are not ALONE get a tie{f' ({100 * r / n:.0f}%)' if n else ''}, asked: 25%; within {PP.REACH * FT:.0f} ft walked of a tie {c['reach'][0]:.0f}% of the walking before and {c['reach'][1]:.0f}% after, asked: {BAR['reach']:.0f}{'' if not c['own'] else ' (SIFT itself, asked the same pairs: {} spots and {:.0f}%; {} of these it does not gain)'.format(*c['own'])}")
    h = c["hours"]; bar(5, None if not h or not c["looks"] or not ok else min(q[0] for q in h) <= BAR["hours"], "CAN BE PAID FOR: " + (f"all the lot's pairs in {h[0][0]:.1f} hours by 6.75's count, from both ends ({h[0][1]:.1f} with each asked once); those of the untied spots alone {h[1][0]:.1f} ({h[1][1]:.1f}); asked: {BAR['hours']:.0f} by that count, the one or the other; "
        + ("it is met by all of them" if h[0][0] <= BAR["hours"] else "it is met by the untied spots' alone" if h[1][0] <= BAR["hours"] else "met by neither" + (", but it would be with each asked once" if min(q[1] for q in h) <= BAR["hours"] else "")) if h else "not timed")); return out


def verdict(bars):
    no = [n for n, v in bars if v is False]; lack = [n for n, v in bars if v is None]; f = lambda q: ("bar " if len(q) == 1 else "bars ") + ", ".join(map(str, q))  # noqa: E731
    return ("CLOSED (" if {1, 2} & set(no) else "DOES NOT GO IN (") + f"{f(no)} missed" + (f", {f(lack)} not told)" if lack else ")") if no else f"NOT TOLD ({f(lack)})" if lack else "PASSES ON THIS LOT"


def days(a, b):
    """Whole days between two walks, by their ids"""
    return int(abs(int(a) - int(b)) / 864e5) if min(len(a), len(b)) == 13 else 0


def by_days(ids, rows):
    """rows: (walk, walk, counts..) -> "days: counts", summed, the nearest first"""
    out = {}
    for a, b, *v in rows:
        d = days(ids[a], ids[b]); out[d] = np.add(out.get(d, 0), v)
    return "; ".join(f"{d}: " + " of ".join(f"{int(x):,}" for x in v) for d, v in sorted(out.items())) or "none"


# ---------------------------------------------------------------- the trial

def others_(walks, K, say):
    out = []
    for w in walks:
        try:
            x = PT.read_walk(*w, K); out += [x] if len(x["t"]) else []
        except Exception as e:                              # (one walk that cannot be read does not lose the others)
            say(f"  walk {TS.name(w[0])}, of the other lot: its photos cannot be read ({type(e).__name__}).")
    return out


def trial(plan, work, walks, others, arms, minutes=1e9, say=say):
    """One lot. arms: the matchers, SIFT first -> {arm: (its bars, its verdict)}"""
    t0 = time.time(); left = lambda: minutes * 60 - (time.time() - t0); K = dict(PT.KNOBS); os.makedirs(work, exist_ok=True); seen = (*PP.read(walks, K, say), others_(others, K, say))  # noqa: E731
    say(f"ANOTHER MATCHER BETWEEN TWO WALKS' PHOTOS (docs/TWIN-TUNING.md 6.78; nothing is placed). Asked: {', '.join(a.name for a in arms)}. Read in {(time.time() - t0) / 60:.0f} min."); out = asked(gather(plan, work, walks, seen, arms[0], K, left, say), arms, work, K, left, say)
    say(f"{(time.time() - t0) / 60:.0f} min. SIFT is the yardstick and is not on trial."); say("THE RULE ON THIS LOT (6.78; a matcher goes in only if it passes on both): " + "; ".join(f"{a.name}: {out[a.key][1]}{out[a.key][2]}" for a in arms[1:]) + "."); return out


def gather(plan, work, walks, seen, sift, K, left, say=say, how=HOW):
    """The pairs every arm is asked, and what they are judged by. seen: P, W, L of the lot's walks, the other lot's W -> dict"""
    t0 = time.time(); quiet = lambda s: None; J = int(K["jobs"]); os.makedirs(work, exist_ok=True); r = np.random.default_rng([int(K["seed"]), 678])  # noqa: E731
    P, W, L, O = seen; S = PP.trails(P, work); ids = [x["id"] for x in P]; every = [*W, *O]; names = [x["id"] for x in every]; raw = {TS.name(w[0]): w[0] for w in walks}; where = {i: os.path.join(plan, x) for i, x in enumerate(ids) if PP.stands(os.path.join(plan, x))}
    say(f"EACH WALK LOOKED FOR AS IF IT WERE LOST: {len(ids)} walks of this lot, {len(where)} with a place by the control; {len(O)} walks of another lot to draw from. {sum(len(x['t']) for x in every):,} photos.")
    known, looks, T, missed = {}, [], set(), [TS.name(w[0]) for w in walks if TS.name(w[0]) not in ids]
    for i, x in enumerate(ids):                             # (which spots have no tie, and which photos should have given one)
        there = {k: d for k, d in where.items() if k != i}
        if left() <= 0 or len(there) < PP.LEAST:
            missed.append(x); continue
        try:
            H = PP.hold(P, W, L, S, there, i, K, known, quiet); got = PP.ask(H, H["S"][i] is not None, quiet); g = PP.no_tie(H, got[0], got[2], raw[x], os.path.join(plan, x), quiet, sets=True); T |= tied_by(H)
            pairs = g and nearest(H, g, os.path.join(plan, x), how["spot"])
        except Exception as e:
            missed.append(x); say(f"  {x}: NOT LOOKED FOR: it failed ({type(e).__name__})."); continue
        H["shots"].alike = {}                               # (large, and of no more use)
        if g is None:
            say(f"  {x}: the control moved nothing of it: no spot to judge."); continue
        looks.append((x, H, g, *pairs)); say(f"  {x}: {int(g['none'].sum())} of its {g['n']} spots untied, {int(g['alone'].sum())} of them ALONE; {len(g['pairs']):,} pairs of its own, {len(pairs[1]):,} of the untied spots, {len(pairs[0]):,} asked here. {(time.time() - t0) / 60:.0f} min.")
    U, pool = sorted(set().union(*(q[3] for q in looks))), sorted(T); T = by_lot(pool, how["T"], r); mine = sorted({y[k:k + 2] for y in U + T for k in (0, 2)}); lot2 = by_lot([(len(W) + a, i) for a, x in enumerate(O) for i in range(len(x["t"]))], how["others"], r)
    NOW.update(W=every, arm=sift); them, s2 = batches(saw, lot2, 128, 4, J, left); blank = [[None] * len(x["t"]) for x in every]; marks0 = [list(m) for m in L] + [list(m) for m in blank[len(W):]]
    for (a, i), m in zip(lot2, them):
        marks0[a][i] = None if isinstance(m, str) else m
    X1, X2 = cannot(W, mine, [y for y in lot2 if marks0[y[0]][y[1]] is not None], plan, P, ids, how, r); sets = dict(zip(SETS, (U, T, X1, X2))); photos = sorted({y[k:k + 2] for q in sets.values() for y in q for k in (0, 2)})
    lots, some = set().union(*(set(q[2]["pairs"]) for q in looks)), set().union(*(q[4] for q in looks)); ends = [sum(len(q[2]["pairs"]) for q in looks), sum(len(q[4]) for q in looks)]
    none, alone, n = (sum(int(q[2][k].sum()) if k != "n" else q[2][k] for q in looks) for k in ("none", "alone", "n"))
    say(f"THE LOT: {none} of {n} spots untied, {alone} of them ALONE. Its own pairs: {len(lots):,} different ones of {shown(lots):,} photos ({ends[0]:,} counted from both ends), {len(some):,} of them of untied spots, {shown(some):,} photos ({ends[1]:,} from both ends)." + (f" NOT LOOKED FOR: {', '.join(missed)}: the bars that lack them are not told." if missed else ""))
    say(f"THE PAIRS EVERY ARM IS ASKED, {len(photos):,} photos: U {len(U):,}, {how['spot']} a spot at most; T {len(T)} by lot of the {len(pool):,} SIFT ties between walks that stand; X {len(X1):,} with the other lot and {len(X2):,} of this lot 100 ft or more apart. {(time.time() - t0) / 60:.0f} min so far." + "".join(f" TOO FEW OF {k} TO BE HAD: {len(sets[k])} of {how[k[0]]}." for k in SETS[1:] if len(sets[k]) < how[k[0]]))
    return dict(looks=looks, sets=sets, photos=photos, every=every, names=names, marks=marks0, lot2=lot2, them=them, s2=s2, lots=lots, some=some, ends=ends, missed=missed, how=how)


def asked(G, arms, work, K, left, say=say):
    """The same pairs put to one matcher after another, each judged by the rule, and kept -> {arm: (its bars, its verdict, its spots beside SIFT's in a word)}"""
    looks, sets, photos, every, names, marks0, lot2, them, s2, lots, some, ends, missed, how = (G[k] for k in ("looks", "sets", "photos", "every", "names", "marks", "lot2", "them", "s2", "lots", "some", "ends", "missed", "how")); J = int(K["jobs"])
    os.makedirs(work, exist_ok=True); blank = [[None] * len(x["t"]) for x in every]; said, keep, base = {}, dict(walks=np.array(names, str), sets=np.array([(k, *y) for k, s in enumerate(SETS) for y in sets[s]], int).reshape(-1, 5)), {}; first = {}
    for arm in arms:
        t1 = time.time(); own = arm is arms[0]; see = L2 = None; PT.NOW.pop("L", None); L2 = [list(m) for m in (marks0 if own else blank)]; todo = lot2 if own else photos; NOW.update(arm=arm); see, s1 = (them, s2) if own else batches(saw, todo, 128, 4, J, left, True); bad = sum(isinstance(m, str) for m in see); got, sec = {k: {} for k in SETS}, dict.fromkeys(SETS, 0.)
        for (a, i), m in zip(todo, see):
            L2[a][i] = None if isinstance(m, str) else m
        if own or len(see) == len(todo):
            PT.NOW.update(W=every, L=L2, K=K); arm.match and PT.NOW.update(match=arm.match)
            try:
                for k in SETS:
                    v, sec[k] = batches(answer, sets[k], 512 if own else 256, 16 if own else 4, J, left); got[k] = dict(zip(sets[k], v))
            finally:
                PT.NOW.pop("match", None)
        else:
            say(f" {arm.name}: NOT BEGUN: {len(see):,} of {len(todo):,} photos in {s1 / 60:.0f} min, and the rest would not be done in time.")
        full = {k: len(got[k]) == len(sets[k]) and (k == "U" or len(sets[k]) == how[k[0]]) for k in SETS}; v = [g for q in got.values() for g in q.values()]; fail = sum(bool(g) and g[1] == "failed" for g in v); lone = sum(g is None for g in v); tie = {k: [y for y, g in q.items() if stands(g, K)] for k, q in got.items()}; rows, ties = untied(looks, got["U"], K)
        base = base or got; first = first or rows; off = []; ill = {y for y, m in zip(todo, see) if isinstance(m, str)}; none = {k: sum(g is None and not ill & {y[:2], y[2:]} for y, g in got[k].items()) for k in ("X1", "X2")}; lost = sum(g[1] == "failed" if g else bool(ill & {y[:2], y[2:]}) for k in none for y, g in got[k].items())      # (of X: without marks; failed)
        for y in tie["T"]:                                  # (how far apart the two put the middle of SIFT's marks)
            a, b = base["T"].get(y), got["T"][y]
            if stands(a, K):
                a, b = a[1], b[1]; off.append(float(np.hypot(*(PT.carry(a["mid"][None], a["q"], a["d"]) - PT.carry(a["mid"][None], b["q"], b["d"]))[0, :2])) * IN)
        done = [m for m in see if m is not None and not isinstance(m, str)]; each = [s1 / max(1, len(see)), sec["U"] / max(1, len(got["U"]))]; right = sum(q[0] for q in ties.values()); wrong = [q for q in ties.values() if not q[0]]; mid = lambda q: "/".join(f"{np.median(z):.0f}" for z in zip(*(g[2] or [g[0]] for g in got[q].values() if g))) or "none"  # noqa: E731
        say(f" {arm.name}: {len(done):,} of {len(todo):,} photos with marks, {np.median([len(m[0]) for m in done]) if done else 0:.0f} in the middle one" + (" (the other lot's; this one's were read before)" if own else f"; {sum(m[6] > 0 for m in done):,} were turned to stand upright, {sum(m[7] for m in done):,} made smaller") + f". {1000 * each[0]:.0f} ms a photo, {1000 * each[1]:.0f} ms a pair of U on {J} processes. Matched in the middle pair{'' if own else ' at a score of ' + '/'.join(map(str, CUTS)) + f', judged at {arm.cut}'}: U {mid('U')}, T {mid('T')}, X {mid('X1')} and {mid('X2')}. {lone:,} pairs with a photo without marks"
            + (f", {bad} photos and {fail} pairs FAILED" if bad + fail else "") + f". {(time.time() - t1) / 60:.0f} min.")
        if any(len(got[k]) < len(sets[k]) for k in SETS):
            say("    OUT OF TIME: asked " + ", ".join(f"{len(got[k]):,} of {len(sets[k]):,} of {k}" for k in SETS) + ": what lacks any of it is not told.")
        say(f"    U: {sum(isinstance(g and g[1], dict) for g in got['U'].values())} pairs tied, {len(tie['U'])} of them past their own doubt and the depths, {len(ties)} past the jury: {right} where the control has it, {len(wrong)} not. Of those {sum(q[1] for q in wrong)} agree with one another, and {sum(q[2] for q in wrong)} are with a walk the control left there as the corners had it.")
        say(f"    By days between the two walks, U, right of standing of asked: {by_days(names, [(a, b, 0, 0, 1) for a, _, b, _ in got['U']] + [(a[0], b[0], q[0], 1, 0) for (a, b), q in ties.items()])}.")
        say(f"    T, tied of asked, by days: {by_days(names, [(y[0], y[2], y in set(tie['T']), 1) for y in got['T']])}.")
        for x, q in rows.items() if got["U"] else ():       # (one never asked has gained nothing, and lost nothing either)
            say(f"    {x}: {q['gained']} of its {q['ask']} untied spots that are not ALONE get a tie ({q['had']} had one by the control's place before); within {PP.REACH * FT:.0f} ft walked of one: {100 * q['before'] / q['n']:.0f}% of its walking before, {100 * q['after'] / q['n']:.0f}% after.")
        all_ = lambda k: sum(q[k] for q in rows.values()); hours = [[(shown(q) * each[0] + n * each[1]) / 3600 for n in (e, len(q))] for q, e in zip((lots, some), ends)] if see and got["U"] else None  # noqa: E731
        c = dict(x=[len(tie["X1"]), len(tie["X2"])], nx=[sum(g is not None and g[1] != "failed" for g in got[k].values()) for k in none], lack=[sum(none.values()), lost], xfull=all(full[k] and none[k] <= LACK * len(sets[k]) for k in none), sift=len([y for k in ("X1", "X2") for y, g in base[k].items() if stands(g, K)]) if own and all(len(got[k]) == len(sets[k]) for k in ("X1", "X2")) else said[arms[0].key][2]["sift"] if not own else None, u=(len(ties), right), ufull=full["U"] and bool(looks), t=(len(got["T"]), len(tie["T"]), float(np.median(off)) if off else math.nan), tfull=full["T"],
                 spots=(all_("ask"), all_("gained")), reach=[100 * all_(k) / max(1, all_("n")) for k in ("before", "after")], own=None if own or not said[arms[0].key][2]["ufull"] or not full["U"] else [sum(q["gained"] for q in first.values()), said[arms[0].key][2]["reach"][1], sum(int((q["which"] & ~first[x]["which"]).sum()) for x, q in rows.items())], looks=not missed, hours=hours, sound=100 * (bad + fail) <= len(see) + len(v))
        bars = rule(c, say); said[arm.key] = (bars, verdict(bars), c); num = lambda f, *sh: np.array([f(g) for k in SETS for g in (got[k].get(y) for y in sets[k])], np.float32).reshape(-1, *sh); t = lambda n, k, w=1: num(lambda g: g[1][n] if g and isinstance(g[1], dict) else np.full(k, np.nan) if k else np.nan, *([k] if k else []))  # noqa: E731
        keep |= {f"{arm.key}_matched": num(lambda g: (g[2] or [g[0]] * 3) if g else [-1] * 3, 3), f"{arm.key}_stands": num(lambda g: stands(g, K)), **{f"{arm.key}_{n}": t(n, k) for n, k in (("q", 0), ("d", 3), ("mid", 3), ("sd", 3), ("marks", 0), ("share", 0), ("miss", 0), ("fit", 0), ("cells", 0))}, **{f"{arm.key}_gained_{x}": q["which"] for x, q in rows.items()}}
        np.savez_compressed(os.path.join(work, "match.npz"), **keep, **{f"spots_{q[0]}": np.c_[q[2]["at"], q[2]["none"], q[2]["alone"]] for q in looks}); json.dump({k: dict(verdict=q[1], bars=q[0], numbers=q[2]) for k, q in said.items()}, open(os.path.join(work, "match.json"), "w"))
    return {k: (*q[:2], "" if not q[2]["own"] else " ({} untied spots gained, {} of them not by SIFT on the same pairs)".format(q[2]["spots"][1], q[2]["own"][2])) for k, q in said.items()}


# ---------------------------------------------------------------- the self-test

def selftest(weights=None):
    import tempfile
    t0 = time.time()
    # 1. THE RULE, on numbers put down by hand
    fine = dict(x=(1, 2), nx=(1500, 1500), lack=(0, 0), own=(20, 65., 90), xfull=True, sift=0, u=(40, 36), ufull=True, t=(300, 240, 1.9), tfull=True, spots=(400, 100), reach=(60, 75.), looks=True, hours=((9., 2.5), (1.9, 1.)), sound=True); quiet = lambda s: None  # noqa: E731
    got = [verdict(rule(dict(fine, **k), quiet)) for k in ({}, dict(x=(4, 0)), dict(x=(4, 0), sift=4), dict(x=(4, 0), xfull=False), dict(xfull=False), dict(sift=None), dict(u=(40, 35)), dict(u=(29, 29)), dict(u=(40, 20), ufull=False), dict(t=(300, 239, 1.)), dict(t=(300, 300, 2.1)), dict(t=(300, 0, math.nan)), dict(spots=(400, 99)), dict(reach=(60, 74.9)),
                                                          dict(looks=False), dict(hours=((2.1, 1.5), (2.1, 1.))), dict(hours=None), dict(lack=(900, 0)), dict(lack=(0, 1)), dict(lack=(0, 1), x=(1, 1)), dict(lack=(0, 9), sift=12), dict(sound=False), dict(sound=False, x=(9, 9)), dict(tfull=False, spots=(400, 0)))]
    assert got == ["PASSES ON THIS LOT", "CLOSED (bar 1 missed)", "PASSES ON THIS LOT", "CLOSED (bar 1 missed)", "NOT TOLD (bar 1)", "NOT TOLD (bar 1)", "CLOSED (bar 2 missed)", "NOT TOLD (bar 2)", "NOT TOLD (bars 2, 4)", *["DOES NOT GO IN (bar 3 missed)"] * 3, *["DOES NOT GO IN (bar 4 missed)"] * 2, "NOT TOLD (bars 2, 4, 5)", "DOES NOT GO IN (bar 5 missed)", "NOT TOLD (bar 5)", "PASSES ON THIS LOT", "NOT TOLD (bar 1)", "PASSES ON THIS LOT", "PASSES ON THIS LOT", "NOT TOLD (bars 1, 2, 3, 4, 5)", "CLOSED (bar 1 missed, bars 2, 3, 4, 5 not told)",
                   "DOES NOT GO IN (bar 4 missed, bar 3 not told)"], got
    # a photo turned by its down, its marks put back
    im = np.arange(12).reshape(3, 4)
    for k in range(4):
        q = np.rot90(im, k); v, u = np.mgrid[:q.shape[0], :q.shape[1]]; p = back(np.c_[u.ravel(), v.ravel()].astype(float), k, (4, 3)).astype(int); assert (im[p[:, 1], p[:, 0]] == q.ravel()).all()
        a = k * math.pi / 2; level = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); assert quarters(level @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])) == -k % 4, k      # (the camera turned so with the clock: the picture then lies against it)
    assert days("1796674435810", "1796247961444") == 4 and days("1", "2") == 0; print(f"  1. the rule on {len(got)} rows put down by hand; a photo stood up by its down and its marks put back; {time.time() - t0:.0f} s", flush=True)
    _plumbing(t0); _pictures(weights, t0); print("match_trial: ok"); return 0


class _Stand:
    """A matcher that is none, for made-up marks (second_look.py _shots): see: what it has of each photo; ratio: how it matches"""
    def __init__(s, key, L, ratio=None, cut=.3):
        s.key, s.name, s.L, s.cut = key, key.upper(), L, cut; s.match = None if ratio is None else lambda x, y: s.of(x, y, ratio)

    def see(s, job, R):
        m = s.L(*job); return m and (*m, None, None, 0, False)

    def of(s, x, y, ratio):
        r, j = PT.alike(PT.root(x[1]), PT.root(y[1]), ratio); LAST["n"] = [len(r)] * 3; return r, j


def _dies(j):
    os.kill(os.getpid(), 9)


def _plumbing(t0):
    """2. THE WHOLE OF IT ON MADE-UP MARKS: four walks of a lot and two of another. For 90 s and more of three of them SIFT's marks are spoiled: what sees them truly must gain spots just there, and have them where the control has; one that matches nothing gains none; one shown the same photo everywhere is fooled; one that fails, or finds no marks on the other lot, is not told; and a process killed ends the run"""
    import tempfile
    how, K = dict(spot=12, T=60, X=120, others=40), dict(PT.KNOBS)
    with tempfile.TemporaryDirectory() as D:
        Y = TS._yard(D); sh = SL._shots(Y, lot={4: (0., 0.), 5: (0., 0.)}); true = sh.L; r = np.random.default_rng(5); W = [{**w, "jobs": [(a, i) for i in range(len(w["t"]))]} for a, w in enumerate(sh.W)]; L = [list(m) for m in true]; six = Y.six; spoilt = {1: (60., 150.), 2: (60., 150.), 3: (100., 200.)}
        for a, (b, e) in spoilt.items():
            for i in np.flatnonzero((W[a]["t"] >= b) & (W[a]["t"] <= e)):
                L[a][i] = (L[a][i][0], np.clip(r.gamma(.5, 40, L[a][i][1].shape), 0, 255).astype(np.uint8), *L[a][i][2:])
        sift = lambda a, i: L[a][i]; one = next(m for m in true[0] if m and np.isfinite(m[2]).sum() > 60)  # noqa: E731

        def broken(a, i):
            raise RuntimeError
        try:
            shared(_dies, range(4), 2, 1); raise AssertionError("a process was killed and nothing was said")
        except SystemExit:
            pass
        arms = [_Stand("sift", sift), _Stand("same", sift, K["ratio"]), _Stand("better", lambda a, i: true[a][i], K["ratio"]), _Stand("blind", sift, 0.), _Stand("fooled", lambda a, i: one, 1.01), _Stand("fails", broken, K["ratio"]), _Stand("bare", lambda a, i: None if a > 3 else L[a][i], K["ratio"])]; walks = [(f"{D}/raw-{x}",) * 2 + ("-",) for x in six[:4]]; said = []; seen = Y.T[:4], W[:4], L[:4], W[4:]; far = lambda: 1e9  # noqa: E731
        keep = PT.NOW.get("L"); G = gather(f"{D}/plan-was", f"{D}/work-1", walks, seen, arms[0], K, far, said.append, how); out = asked(G, arms, f"{D}/work-1", K, far, said.append); assert "match" not in PT.NOW, "the usual laying would match by it"
        F = dict(np.load(f"{D}/work-1/match.npz")); J = json.load(open(f"{D}/work-1/match.json")); n = {k: v["numbers"] for k, v in J.items()}; text = "\n".join(said)
        assert set(F["sets"][:, 0]) == {0, 1, 2, 3} and (F["sets"][F["sets"][:, 0] == 2][:, 3] >= 4).all() and (F["sets"][F["sets"][:, 0] == 3][:, 3] < 4).all() and [int((F["sets"][:, 0] == k).sum()) for k in (1, 2, 3)] == [60, 120, 120], text
        for k in ("matched", "stands", "q", "d", "marks", "fit"):      # (through the door for another matcher SIFT is SIFT, to the bit)
            assert np.array_equal(F[f"sift_{k}"], F[f"same_{k}"], equal_nan=True), k
        assert n["same"]["u"] == n["sift"]["u"] and n["same"]["reach"] == n["sift"]["reach"] and n["sift"]["t"][:2] == [60, 60] and n["sift"]["t"][2] == 0, n["sift"]
        for x, (b, e) in ((six[a], v) for a, v in spoilt.items()):
            s = F[f"spots_{x}"]; mid = (s[:, 0] > b + PP.NEAR_S) & (s[:, 0] < e - PP.NEAR_S); assert mid.sum() > 2 and s[mid, 1].all() and F[f"better_gained_{x}"][mid].mean() > .3 and not F[f"sift_gained_{x}"][mid].any(), (x, s[mid], text)
        q = n["better"]; assert 10 < q["u"][0] < BAR["ties"] and q["u"][1] == q["u"][0] and q["spots"][1] > max(5, 2 * n["sift"]["spots"][1]) and q["reach"][1] >= q["reach"][0] and [v for _, v in out["better"][0]] == [True, None, True, True, True] and out["better"][1] == "NOT TOLD (bar 2)", text
        assert n["blind"]["u"] == [0, 0] and n["blind"]["spots"][1] == 0 and dict(out["blind"][0])[3] is False and dict(out["blind"][0])[2] is None and n["blind"]["reach"][0] == n["blind"]["reach"][1], n["blind"]
        assert sum(n["fooled"]["x"]) > 30 and dict(out["fooled"][0])[1] is False and out["fooled"][1].startswith("CLOSED (bar") and dict(out["fails"][0])[1] is None and out["fails"][1].startswith("NOT TOLD") and "FAILED" in text, text
        assert n["fails"]["lack"] == [0, 240] and n["bare"]["lack"] == [120, 0] and n["bare"]["nx"] == [0, 120] and dict(out["bare"][0])[1] is None and n["same"]["own"][::2] == [n["sift"]["spots"][1], 0] and n["better"]["own"][2] == q["spots"][1] - n["sift"]["spots"][1] and n["sift"]["own"] is None, {k: (v["lack"], v["nx"], v["own"]) for k, v in n.items()}
        assert all(len(s) <= 880 for s in said) and not any(k in text for k in ("theta", "tx", "lng", ".jpg", "key-", D)), max(map(len, said))
        # out of time: nothing passes on a part
        clock, tick = time.time, [0.]
        try:                                                # (a clock that jumps once the better one's first pairs are done)
            real = shared; count = [0]

            def late(f, jobs, n, chunk=8):
                if f is answer and PT.NOW.get("match"):
                    count[0] += 1; tick[0] += 1e6 * (count[0] > 1)
                return real(f, jobs, n, chunk)
            globals()["shared"] = late; time.time = lambda: clock() + tick[0]; said, t1 = [], clock(); cut = asked(G, [arms[0], arms[2], arms[1]], f"{D}/work-2", K, lambda: 6e4 - (time.time() - t1), said.append)
        finally:
            globals()["shared"] = real; time.time = clock
        assert "OUT OF TIME" in "\n".join(said) and "NOT BEGUN" in "\n".join(said) and all(v is not True for n, v in cut["better"][0] if n in (1, 3, 5)) and cut["same"][1].startswith("NOT TOLD") and all(v is None for _, v in cut["same"][0]), said
        said = []; none = asked(gather(f"{D}/plan-was", f"{D}/work-3", walks, seen, arms[0], K, lambda: 0, said.append, how), arms[:3], f"{D}/work-3", K, lambda: 0, said.append); assert all(q[1].startswith("NOT TOLD") for q in none.values()) and "NOT LOOKED FOR" in "\n".join(said), said
        print("  2. made-up marks, whole: " + next(s for s in text.split("\n") if s.startswith("THE PAIRS"))[:330] + f"\n     better than SIFT: {q['u'][1]} of {q['u'][0]} ties right, {q['spots'][1]} of {q['spots'][0]} spots gained (SIFT itself {n['sift']['spots'][1]}), walking near a tie {q['reach'][0]:.0f} to {q['reach'][1]:.0f}%, X {sum(q['x'])}; SIFT through the new door: the same to the bit; one shown the same everywhere: {sum(n['fooled']['x'])} of 240 tied, {out['fooled'][1]}; one that fails: {out['fails'][1]}; one without marks on the other lot: {out['bare'][1]}; a process killed: ended with a word; out of time: nothing passes on a part; {time.time() - t0:.0f} s", flush=True)
        for s in text.split("\n") if "--loud" in sys.argv else ():
            print("     | " + s)
        PT.NOW.update(L=keep)


def _pictures(weights, t0):
    """3. THE MATCHERS THEMSELVES on pictures drawn here: one room from two places, its depth known, the walks' frames turned and moved on one another; the second photo sideways as well; and another room, which must not tie"""
    import tempfile
    try:
        import kornia.feature  # noqa: F401
        import torch  # noqa: F401
        ok = weights and all(whole(os.path.join(weights, f), f) for f in WEIGHTS)
    except ImportError:
        ok = None
    if not ok:
        print("  3. THE MATCHERS THEMSELVES: NOT RUN: " + ("the weights are not here (--weights <dir>, match_trial.py fetch <dir>)." if ok is not None else "torch and kornia are not on this machine."), flush=True)
    import cv2
    cv2.setNumThreads(1); r = np.random.default_rng(3); lens = np.array([450., 450, 240, 320]); K = dict(PT.KNOBS); q, d = 1.1, np.array([3., -2., .4]); B = 5.

    def walls():                                            # (each wall strewn with patches of every size and shade)
        out = []
        for _ in range(5):
            a = np.full((1600, 1600, 3), 120, np.uint8)
            for s in np.sort(r.uniform(6, 160, 1400))[::-1]:
                x, c = r.integers(0, 1600, 2), tuple(int(v) for v in r.integers(0, 256, 3)); cv2.fillPoly(a, [np.int32(x + s * r.normal(0, .5, (r.integers(3, 7), 2)))], c)
            out.append(cv2.GaussianBlur(a, (0, 0), 1.))
        return out

    def cam(c, yaw, pitch, roll=0.):
        f = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)]); x = np.array([math.sin(yaw), -math.cos(yaw), 0]); y = np.cross(f, x); return np.asarray(c, float), np.stack([math.cos(roll) * x + math.sin(roll) * y, math.cos(roll) * y - math.sin(roll) * x, f], 1)

    def shot(tex, C, R, f):
        """A photo of the room, and its depth beside it"""
        w, h = 480, 640; D_ = PT.rays(np.stack(np.meshgrid(np.arange(w) + 0., np.arange(h) + 0.), -1), lens) @ R.T; far = np.full((h, w), np.inf); im = np.zeros((h, w, 3), np.uint8)
        for k, (ax, at) in enumerate(((0, B), (0, -B), (1, B), (1, -B), (2, 0.))):
            with np.errstate(all="ignore"):
                t = (at - C[ax]) / D_[..., ax]
            X = C + D_ * t[..., None]; o = [a for a in range(3) if a != ax]; m = (t > 0) & (t < far); p = np.clip((X[..., o] + [B, B if ax == 2 else 0]) / (2 * B) * 1599, 0, 1599).astype(np.float32); im[m] = cv2.remap(tex[k], p[..., 0], p[..., 1], cv2.INTER_LINEAR)[m]; far = np.where(m, t, far)
        cv2.imwrite(f + ".jpg", im); g = far[2::5, 3::6][:PT.NY, :PT.NX]; np.r_[[PT.NX, PT.NY], np.round(np.pad(g, ((0, PT.NY - g.shape[0]), (0, PT.NX - g.shape[1])), "edge").ravel() * 1000), np.full(PT.NX * PT.NY, 255)].astype("<u2").tofile(f + ".rdepth")
    with tempfile.TemporaryDirectory() as D:
        room, other = walls(), walls(); A, Bs = cam([0, 0, 1.5], .3, -.12), [cam([.5, -.9, 1.7], .55, -.05), cam([.5, -.9, 1.7], .55, -.05, math.pi / 2), cam([.4, .3, 1.6], .2, -.1)]; W = [dict(R=A[1][None], C=A[0][None])]; shot(room, *A, f"{D}/a")
        for k, (C, R) in enumerate(Bs):
            shot(other if k == 2 else room, C, R, f"{D}/b{k}")
        W.append(dict(C=PT.carry(np.array([b[0] for b in Bs]), q, d), R=np.array([np.r_[PT.spin(b[1][:2].T, q).T, b[1][2:]] for b in Bs]))); at = lambda n: (f"{D}/{n}.jpg", f"{D}/{n}", set(), 480, 640, K)  # noqa: E731
        W = [{**w, "lens": np.tile(lens, (3, 1)), "wh": np.tile([480., 640.], (3, 1)), "jobs": j} for w, j in zip(W, ([at("a")], [at(f"b{k}") for k in range(3)]))]; NOW.update(W=W); was = {k: PT.NOW[k] for k in ("W", "L", "K") if k in PT.NOW}
        for arm in [Sift(), *((Net(k, weights) for k in Net.ALL) if ok else ())]:
            NOW.update(arm=arm); L = [[saw((a, i)) for i in range(n)] for a, n in ((0, 1), (1, 3))]; PT.NOW.update(W=W, L=L, K=K); arm.match and PT.NOW.update(match=arm.match); g = [answer((0, 0, 1, i)) for i in range(3)]; PT.NOW.pop("match", None); e = []
            for t in g[:2]:
                assert stands(t, K), (arm.name, t); p = t[1]["mid"][None]; e.append((float(np.hypot(*(PT.carry(p, t[1]["q"], t[1]["d"]) - PT.carry(p, q, d))[0, :2])) * IN, abs(math.degrees(PP.wrap(t[1]["q"] - q)))))
            assert max(v[0] for v in e) < 2.5 and max(v[1] for v in e) < 1.5 and not stands(g[2], K) and (arm.match is None or [m[6] for m in L[1]] == [0, 1, 0] or [m[6] for m in L[1]] == [0, 3, 0]), (arm.name, e, g[2])
            print(f"  3. {arm.name}, a room drawn from two places 3 ft apart: {g[0][1]['marks']} marks agree, {e[0][0]:.1f} in and {e[0][1]:.1f} degrees off; the second photo sideways: {g[1][1]['marks']}, {e[1][0]:.1f} in; another room: {g[2][0]} matched, no tie; {time.time() - t0:.0f} s", flush=True)
        PT.NOW.update(was)


def main():
    a = sys.argv[1:]; three = lambda n: [tuple(a[i + 1:i + 4]) for i in range(len(a)) if a[i] == n and i + 3 < len(a)]; word = lambda n, d: a[a.index(n) + 1] if n in a[:-1] else d  # noqa: E731
    if "--selftest" in a:
        return selftest(word("--weights", None))
    if len(a) == 2 and a[0] == "fetch":
        fetch(a[1]); return 0
    keys = [k for k in word("--arms", ",".join(("aliked", "xfeat", "disk"))).split(",") if k]
    if len(a) > 6 and a[0] == "trial" and three("--walk") and keys and not set(keys) - set(Net.ALL) and word("--weights", ""):
        import cv2
        cv2.setNumThreads(1); trial(a[1], a[2], three("--walk"), three("--other"), [Sift(), *(Net(k, word("--weights", "")) for k in dict.fromkeys(keys))], minutes=float(word("--minutes", 1e9))); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
