#!/usr/bin/env python3
"""
THE MADE-UP YARDS OF small-seen AND deck-level (docs/TWIN-TUNING.md 6.110 and 6.111).
  python -I scan/tools/small_level_yard.py             the two judges inside walls_split.py, against a twin whose arrays are shaped as the real one's; then a yard through surfaces.py: off, both words, a print of both, and one walk alone (about a minute and a half on two cores)
  python -I scan/tools/small_level_yard.py judges      the first part alone, seconds
  python -I scan/tools/small_level_yard.py full        and each word by itself, the rival and the null, no lidar, words turned back, no word given, no cells kept; and a ceiling beside a low wall (about five minutes)
  BESIDE=<another commit's scan/tools/surfaces.py>     (with full) and that one's files and log against this one's with the words off, to the byte
They prove the code, and no number of a lot.
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

FT, RISE, WALKS = .3048, .2, 4
B, TR = 0, 2
HOUSE, DECK = (-24, 62, 0, 14), (42, 56, -8, 0)
# east, east, north, north, ft tall: low walls that stand for good, two of them near one another beside the house; one that is tall enough for today's rule; a bush half of the pictures name a building, which never comes to be asked here (the rule's own fifth is tested in small_seen.py --selftest)
LOW = dict(low6=(-14, -8, -4.2, -3.5, 2.5), near1=(0, 5, -3, -2.3, 2.5), near2=(9, 14, -3, -2.3, 2.6)); WALL4 = (20, 25, -4, -3.4, 4.); BUSH = (31, 33.6, -5.6, -3, 3.); NAMED = .5
LEVEL = RISE * 13.8 + 1.3                                                  # the deck's floor, ft: 1.3 ft over the ground at the house


def land(n):
    return RISE * (np.asarray(n, float) + 14)


def yard(d, photos=100, smear=.5, ceiling=None):
    """The walks' folders: land rising 20 in 100 to a house, the things above, a level deck; depth smeared at half the edges, names wrong in blobs, an ARCore floor plane on the deck in two of the walks"""
    import square_looks_yard as YD
    g = lambda b: float(land((b[2] + b[3]) / 2)); things = [*LOW.values(), WALL4, BUSH]; boxes = [(*HOUSE, -4, 20, B), (*DECK, LEVEL - .25, LEVEL, B)] + [(*b[:4], -4, g(b) + b[4], B) for b in things] + [(-60, 100, n, n + .5, -9, float(land(n + .25)), B) for n in np.arange(-40, 16, .5)]; yk = ["other", "building", "turf", "tree", "sky"]  # noqa: E731
    G = YD.shoot(6110, boxes, walks=WALKS, photos=photos, apart=2.5, east=(-20, 60), off=(10, 15), pitch=(-42, -3), scale=.02, bump=.02, some=.55)
    for q, w in enumerate(G):
        r = np.random.default_rng(q); f = f"{d}/w{q}"; P = []
        if q < 2:
            a, b, c, e = (DECK[i] + r.normal(0, (1, 1, .7, .3)[i]) for i in range(4)); z = LEVEL + r.normal(0, .05); P = [(0, [(a, c, z), (b, c, z), (b, e, z), (a, e, z)])] + ([(1, [(x_, y_, float(land(0)) + 9) for x_, y_ in ceiling])] if ceiling else [])
        for k in w["ask"]:                             # a cell on an edge reads between the two
            z = k["r"]; z0 = z.copy()
            for s, ax in ((1, 0), (1, 1), (-1, 0), (-1, 1)):
                o = np.roll(z0, s, ax); m = (z0 > 0) & (o > 0) & (np.abs(o - z0) > .45) & (r.random(z.shape) < smear / 2); u = r.random(z.shape); z[m] = (z0 + u * (o - z0))[m]
        YD.files(f, w, P, yk); R = []
        for i, k in enumerate(w["ask"]):
            p = k["V"][:3, 3] + k["r"].reshape(-1, 1) * (YD.RAYS @ k["V"][:3, :3].T); e, n, h = p[:, 0] / FT, p[:, 1] / FT, p[:, 2] / FT - w["zero"]; hit = k["r"].ravel() > 0; up = h - land(n); nn = hit.size; blob = lambda share: (lambda z: (z > np.quantile(z, 1 - share)).ravel())(ndimage.gaussian_filter(r.normal(size=(YD.NY, YD.NX)), 3))  # noqa: E731
            near = lambda b, m=.35: (e > b[0] - m) & (e < b[1] + m) & (n > b[2] - m) & (n < b[3] + m); deck = near(DECK) & (abs(h - LEVEL) < .6) & (n < -.4); std = (up > .5) & ~deck | (n > -.1); a = np.where(~hit, 0, np.where(deck, 9, np.where(std, 8, 1))); a = np.where((a == 1) & blob(.05), 8, a); a = np.where((a == 8) & (up > .5) & blob(.1), 6, a); a = np.where((a == 9) & blob(.2), 8, a)  # noqa: E731
            m = np.where(~hit, 0, np.where(std | deck, 2, 6)); m = np.where(hit & (m == 2) & blob(.1), 6, m); x = near(BUSH) & (up > .35) & hit; named = r.random() < NAMED; a[x] = 8 if named else 6; m[x] = 2 if named or r.random() < .2 else 3; F = f"{f}/key-{i:04d}"
            A, Y, M = (np.fromfile(F + x_, np.uint8) for x_ in (".ade", ".yk", ".sem")); A[4:4 + nn] = a; Y[4:4 + nn] = np.where(hit, np.select([np.isin(a, (8, 9)), a == 6], [1, 3], 2), Y[4:4 + nn]); M[4:4 + nn] = m; [v.tofile(F + x_) for v, x_ in ((A, ".ade"), (Y, ".yk"), (M, ".sem"))]
            s = r.choice(np.flatnonzero(hit), min(900, int(hit.sum())), replace=False); z = np.zeros((len(s), 6), "<f4"); z[:, 0] = 1. + k["t"]; z[:, 2], z[:, 3], z[:, 4] = e[s] * FT, p[s, 2], -n[s] * FT; z[:, 5] = (np.floor((land((np.floor(n[s] * FT) + .5) / FT) + w["zero"]) * FT / .05) + .5) * .05 + r.normal(0, .03); lb = np.zeros((len(s), 4), np.uint8); lb[:, 0] = m[s] + 1; R.append((z, lb))
        np.concatenate([z for z, _ in R]).tofile(f"{f}/cloud-0.bin"); np.concatenate([b_ for _, b_ in R]).tofile(f"{f}/labels-0.bin")


def lidar(path):
    i0, j0, w, h = -60, -60, 170, 110; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > HOUSE[0] - 1) & (e < HOUSE[1] + 1))[None] & ((n > HOUSE[2] - 1) & (n < HOUSE[3] + 1))[:, None]; enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 60)), open(path, "w"))  # noqa: E731


def sheets(d):
    """structures.json as read: kinds, tops, seenTops, and each square's middle, ft"""
    import walls_split as WS
    J = json.load(open(f"{d}/structures.json")); E, N = np.meshgrid(np.arange(J["w"]) + J["i0"] + .5, np.arange(J["h"]) + J["j0"] + .5); return WS.un(J, "kinds"), WS.un(J, "tops"), WS.un(J, "seenTops"), E, N


def whole(say, full):
    import own_ground_judge as OJ
    import roof_open_yard as RO
    import small_seen as SS
    here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="small-level-")
    try:
        def make(a):
            nm, word, walks, lid, py, more, cloud = a; out = f"{d}/{nm}"; os.makedirs(out); env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", **more}; env.pop("SURF_STUDY", None)
            if word is not None:
                env["SURF_STUDY"] = "default asked-share tops" + word
            shutil.copy(f"{d}/l.json", f"{out}/lidar-built.json"); open(f"{out}/walks.txt", "w").write("\n".join(f"w{q}" for q in walks))
            p = subprocess.run([sys.executable, py, *[f"{d}/w{q}" for q in walks], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{out}/lidar-built.json"] if lid else []), "--keep", f"{out}/surfaces-map.json", *(["--cloud", f"{out}/mapcloud.bin"] if cloud else [])], capture_output=True, text=True, env=env); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (nm, (p.stdout + p.stderr)[-2500:]); return out, RO.plain(p.stdout + p.stderr, out)
        t = time.time(); yard(d); lidar(f"{d}/l.json"); say(f"  the yard drawn, {time.time() - t:.0f} s"); py = f"{here}/surfaces.py"; al = range(WALKS); W1 = " small-why deck-level=why"; W2 = " small-seen deck-level"
        jobs = [("off", "", al, 1, py, {}, 1), ("both", W2, al, 1, py, {}, 1), ("why", W1, al, 1, py, {}, 1), ("off1", "", [3], 1, py, {}, 1), ("seen1", " small-seen", [3], 1, py, {}, 1)]
        if full:
            jobs += [("seen", " small-seen", al, 1, py, {}, 1), ("level", " deck-level", al, 1, py, {}, 1), ("one", " deck-level=one", al, 1, py, {}, 1), ("against", " deck-level=against", al, 1, py, {}, 1), ("size8", " small-why", al, 1, py, dict(TUNE_NEW="walkonly=8"), 1), ("back", W2, al, 1, py, dict(TUNE_OLD="smallseen decklevel"), 1), ("back2", W1, al, 1, py, dict(TUNE_OLD="smallwhy decklevel"), 1),
                     ("off0", "", al, 0, py, {}, 1), ("both0", W2, al, 0, py, {}, 1), ("none", None, al, 1, py, {}, 1), ("none0", None, al, 0, py, {}, 1), ("bare", "", al, 1, py, {}, 0), ("barew", W2, al, 1, py, {}, 0), ("at26", " ground-under=at26" + W1, al, 1, py, {}, 1), ("nk", " ground-under=at26", al, 1, py, {}, 1)]
            if os.environ.get("BESIDE"):
                b = os.environ["BESIDE"]; jobs += [("w-off", "", al, 1, b, {}, 1), ("w-off0", "", al, 0, b, {}, 1), ("w-none", None, al, 1, b, {}, 1), ("w-none0", None, al, 0, b, {}, 1)]
        with ThreadPoolExecutor(2) as Q:
            R = {j[0]: r for j, r in zip(jobs, Q.map(make, jobs))}
        alike = lambda a, b: OJ.same(R[a][0], R[b][0]) == [] and R[a][1] == R[b][1]; mine = lambda s: [x for x in s.splitlines() if "6.110" in x or "6.111" in x or "deck-level" in x]; box = lambda b, E, N, m=0.: (E > b[0] - m) & (E < b[1] + m) & (N > b[2] - m) & (N < b[3] + m)  # noqa: E731
        beside = lambda a, b: (lambda q: q.stdout.splitlines()[-1].strip() if q.returncode == 0 else q.stderr)(subprocess.run([sys.executable, f"{here}/solids_beside.py", R[a][0], R[b][0]], capture_output=True, text=True))  # noqa: E731
        # THE PRINT moves nothing, and says itself so
        L = [x for x in R["why"][1].splitlines() if x not in R["off"][1].splitlines()]; assert mine("\n".join(L)) == L and len(L) >= 5 and max(map(len, L)) < 890 and all("OWN SMALL SOLIDS" in x or "built things for the fused model" in x for x in L) and not [x for x in R["off"][1].splitlines() if x not in R["why"][1].splitlines()], L; [say("    | " + x.strip()) for x in L]; s = beside("off", "why"); assert "the same to the byte" in s and "HOLDS" in s and SS.against(R["off"][0], R["off"][0]) is None, s; say("  " + s)
        # BOTH WORDS: nothing solid lost, no top moved, the low walls stand, the bush does not, nothing is filled between them and the house; the deck is level and as big as it was
        s = beside("off", "both"); say("  " + s); assert "HOLDS" in s and "NEW ON WHAT WAS A DECK 0" in s and len(s) < 890, s
        (k0, t0, s0, E, N), (k1, t1, s1, *_) = sheets(R["off"][0]), sheets(R["both"][0]); had = {q: (int((k0 == 4)[box(b, E, N, .7)].sum()), int((k1 == 4)[box(b, E, N, .7)].sum())) for q, b in {**LOW, "wall4": WALL4, "bush": BUSH}.items()}; say(f"  squares solid at each thing, today and with the word: {had}")
        assert all(had[q][0] == 0 and had[q][1] >= .6 * (b[1] - b[0]) for q, b in LOW.items()) and had["wall4"][0] == had["wall4"][1] >= 4 and had["bush"] == (0, 0), had; between = box((5.8, 8.2, -6, -1.2), E, N); assert not (k1 == 4)[between].any(), "open ground filled between two small walls"
        dk = box(DECK, E, N); m = dk & (k1 == 5) & (k0 == 5); true = LEVEL - land(N); off = lambda t_: np.percentile(np.abs(t_[m] / 10 / FT - true[m]) * 12, (50, 80, 95)); x, y, z = off(t0.astype(float)), off(t1.astype(float)), off(s1.astype(float)); sh = lambda v: "/".join(f"{q:.1f}" for q in v); say(f"  the deck, {int(m.sum())} squares, its height off the true one, in at 50/80/95: today {sh(x)}, with the word {sh(y)}, in seenTops {sh(z)}")  # noqa: E731
        assert m.sum() >= 80 and y[1] <= 4.5 and y[1] <= .75 * x[1] and z[1] <= 4.5 and ((k0 == 5) == (k1 == 5)).all() and t1[k1 == 5].min() >= 1, (x, y, z)
        # ONE WALK: no low wall stands on its word alone
        (a, *_), (b, *_) = sheets(R["off1"][0]), sheets(R["seen1"][0]); assert ((a == 4) == (b == 4)).all() and "0 more in 0 pieces" in "".join(mine(R["seen1"][1])), beside("off1", "seen1"); say("  one walk alone: the word adds nothing")
        # what each judge reads is in the dump, on the map's own squares
        D = np.load(f"{R['both'][0]}/square-tops.npz"); assert D["small_piece"].shape == k1.shape == D["lvl_up_level"].shape and str(D["lvl_arm"]) == "level" and bool(D["small_acts"]) and {q.split("_")[0] for q in set(D.files) - set(np.load(f"{R['off'][0]}/square-tops.npz").files)} == {"small", "lvl"}
        if full:
            for nm in ("seen", "level", "one", "against"):
                s = beside("off", nm); assert "HOLDS" in s, s; say(f"  {nm}: " + s)
            q = sheets(R["seen"][0]); r = sheets(R["level"][0]); assert (q[0] == k1).all() and (r[1][k0 == 5] == t1[k0 == 5]).all() and (r[0] == k0).all(), "each word alone does what both together do"; e = {nm: off(sheets(R[nm][0])[1].astype(float)) for nm in ("one", "against")}; say(f"  the rival {sh(e['one'])}, the null {sh(e['against'])}"); assert e["against"][1] > x[1] and y[1] < .85 * e["one"][1], e
            assert alike("off", "back") and alike("off", "back2"); say("  turned back by TUNE_OLD (smallseen, smallwhy, decklevel): the files and the log as if the words had not been given")
            s = sheets(R["size8"][0])[0]; say(f"  a bar of 8 in place of the words: {int(((s == 4) & (k0 != 4)).sum())} sq ft more solid, the words {int(((k1 == 4) & (k0 != 4)).sum())}; its dump says its bar: {float(np.load(R['size8'][0] + '/square-tops.npz')['small_bar']):.0f}"); assert float(np.load(R["size8"][0] + "/square-tops.npz")["small_bar"]) == 8
            s = beside("off0", "both0"); a, b = sheets(R["off0"][0]), sheets(R["both0"][0]); assert "HOLDS" in s and (a[0] == b[0]).all() and (a[1] != b[1]).any() and any("NOT DONE, no lidar file is read" in x for x in mine(R["both0"][1])), s; say("  no lidar: " + s)
            n = [x for x in mine(R["barew"][1]) if "NOT DONE" in x]; assert len(n) == 2 and all((p == q).all() for p, q in zip(sheets(R["bare"][0])[:2], sheets(R["barew"][0])[:2])), mine(R["barew"][1]); say("  no cells kept (--cloud): not done, said so, and the map as without the words")
            assert SS.against(R["off"][0], R["at26"][0]) is None and "HOLDS" in SS.against(R["nk"][0], R["at26"][0])[1] and "M0 (6.108" in beside("off", "at26"); say("  beside a map on another grid it has nothing to say, beside one on its own it has")
            if os.environ.get("BESIDE"):
                for a, b, nm in (("w-off", "off", "the bench's words"), ("w-off0", "off0", "the bench's words, no lidar"), ("w-none", "none", "no study word given"), ("w-none0", "none0", "no study word given, no lidar")):
                    assert alike(a, b), (nm, OJ.same(R[a][0], R[b][0])[:5]); say(f"  OFF, against the other commit's surfaces.py, {nm}: {OJ.held_files(R[a][0], R[b][0])}, and the log ({len(R[b][1].splitlines())} lines): the same to the byte")
            bad = subprocess.run([sys.executable, py, f"{d}/w0"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": "default deck-level=sheet"}); assert bad.returncode and "Error: deck-level=sheet" in bad.stderr, bad.stderr[-300:]
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


def beside_a_ceiling(say):
    """A ceiling two walks' ARCore found where nothing stands, 3 ft from a low wall and far from the house: today it is no roof, for no wall stands within 12 ft of it. The low wall small-seen adds may not make it one (as first built it did: 120 sq ft of solid)"""
    import small_seen as SS
    global HOUSE, DECK, WALL4
    was = HOUSE, DECK, WALL4; HOUSE, DECK, WALL4 = (40, 62, 0, 14), (52, 61, -8, 0), (46, 51, -4, -3.4, 4.); d = tempfile.mkdtemp(prefix="small-ceiling-"); py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces.py")
    try:
        yard(d, ceiling=((-3, -1), (8, -1), (8, 10), (-3, 10))); lidar(f"{d}/l.json")

        def make(w):
            o = f"{d}/m{w}"; os.makedirs(o); shutil.copy(f"{d}/l.json", f"{o}/lidar-built.json"); p = subprocess.run([sys.executable, py, *[f"{d}/w{q}" for q in range(WALKS)], "--reach", "12", "--ade", "--deck-label", "--lidar", f"{o}/lidar-built.json", "--keep", f"{o}/surfaces-map.json", "--cloud", f"{o}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "OPENBLAS_NUM_THREADS": "1", "SURF_STUDY": "default asked-share tops" + w}); assert p.returncode == 0, p.stderr[-900:]; return o
        with ThreadPoolExecutor(2) as Q:
            a, b = Q.map(make, ("", " small-seen"))
        k0, k1 = sheets(a)[0], sheets(b)[0]; w, s = SS.against(a, b); n = int(((k1 == 4) & (k0 != 4)).sum()); assert w == "HOLDS" and 10 <= n <= 40, s; say(f"  a ceiling beside a low wall the word adds: {n} sq ft new, all the walls' own, no roof with them")
    finally:
        HOUSE, DECK, WALL4 = was; shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- the judges, inside walls_split.py

def judges(say):
    """The clean twin's columns shaped as the real file's (its places TWO numbers a row), read by tune_shapes.Twin and called by walls_split.told: that each judge is reached, reads its keys, and says its words"""
    import deck_level as DL
    import small_seen as SS
    import tune_clean as TC
    import walls_split as WS
    import walls_split_yard as WY
    d = tempfile.mkdtemp(prefix="small-level-judge-")
    try:
        IDS = WY.IDS; b = WY.made(f"{d}/maps-was", True); J = json.load(open(f"{b}/structures.json")); K = json.load(open(f"{b}/surfaces-map.json")); s0, t0, g0 = WS.un(J, "kinds"), WS.un(J, "tops"), WS.un(K, "kinds"); D = dict(np.load(f"{b}/square-tops.npz")); H, W = s0.shape; free = s0 == 0
        strip = lambda u, v, w=5: WY.mask(u, v, u + w, v + 1.6) & free; keep = [strip(u, 24) for u in (-24, -14, -4, 6, 16)] + [strip(u, 27.5) for u in (-20, -10)]; add = [strip(u, 31) for u in (-24, -14, -4, 6, 16)] + [strip(u, -27.5) for u in (-20, -10, 0, 10)]; air = [strip(20, 27.5)]; Z = lambda a: np.any(a, 0)  # noqa: E731
        def stands(u, v):
            return ((v > 23) & (v < 34) & (u < 21.8) | (v > -28.5) & (v < -25)) & ~((u > 19) & (v > 26.5) & (v < 30))
        stands.layer = 1; T = WY.levels(d, "t-small", lambda u, v: 0 * u, stands); ground = lambda e, n: .22 * n + .05 * e  # noqa: E731

        def sloped(T, k):
            """The same twin, its own ground a tilted square foot; k 1: over land that leans, 0: level"""
            M = np.array(json.load(open(T[1]))["M"]).reshape(4, 4); I = np.linalg.inv(M); z = dict(np.load(T[0])); ix, iz = z["g_ix"], z["g_iz"]; m = np.c_[(ix + .5) * TC.SQ, 0 * ix, (iz + .5) * TC.SQ, np.ones(len(ix))] @ M.T; h = k * ground(*m[:, :2].T); y = (np.c_[m[:, :2], h, np.ones(len(ix))] @ I.T)[:, 1]
            z.update(g_y=y, g_gx=np.full(len(ix), k * (.05 * M[0, 0] + .22 * M[1, 0]) / M[2, 1]), g_gz=np.full(len(ix), k * (.05 * M[0, 2] + .22 * M[1, 2]) / M[2, 1]), g_e_rand=0. * h, g_e_shared=0. * h, g_step=np.zeros(len(ix), bool), g_lo=y, g_hi=y, g_judges=np.full(len(ix), TC.BIT["ground_height"] | TC.BIT["level_height"], np.uint32)); np.savez_compressed(T[0], **z); return T
        for t in (T, S := WY.levels(d, "t-level", lambda u, v: 0 * u)):      # (a place is TWO numbers a row in the real file)
            z = dict(np.load(t[0])); z["g_zone"] = TC.fold_of((z["g_ix"] + .5) * TC.SQ, (z["g_iz"] + .5) * TC.SQ)[0]; np.savez_compressed(t[0], **z); assert z["g_zone"].ndim == 2 and z["g_zone"].shape[1] == 2
        T, S = sloped(T, 0), sloped(S, 1); U, Kp, A = Z(keep + add + air), Z(keep), Z(add); lab, n = ndimage.label(U, np.ones((3, 3))); P = [WY.mask(u, v, u + 9, v + 5) & free for u, v in ((-24, 33.5), (-13, 33.5), (-2, 33.5), (9, 33), (-12, -36), (0, -36), (12, -36))]; E, N = np.meshgrid((np.arange(W) + .5) * FT, (np.arange(H) + .5) * FT); L = ground(E, N)

        def lay(nm, acts=None, arm=None, bar=16., more=None):
            os.makedirs(f"{d}/maps-{nm}"); [shutil.copy(f"{b}/{f}", f"{d}/maps-{nm}/{f}") for f in ("lidar-built.json", "walks.txt")]; solid = (s0 == 4) | (Kp if acts is not None else False) | (A if acts else False) | (more if more is not None else False); up = {k: np.full((H, W), np.nan, np.float32) for k in ("today", "level", "one", "against")}; pl = np.zeros((H, W), np.int32); told = []
            for i, m in enumerate(P):
                lev = L[m].max() + 1.2 * FT; hm = float(np.median(lev - L[m])); v = DL.heights(lev, L, hm, m); pl[m] = i + 1; up["today"][m] = hm; [up[k].__setitem__(m, v[k][m]) for k in v]; told.append([0, hm, hm, 22, 1, 30, 30, 30, 30])
            pl *= ~solid; deck = (pl > 0) & (arm is not None); high = np.where(np.isfinite(up["level" if arm == "level" else "today"]), up["level" if arm == "level" else "today"], 0); kinds, tops = np.where(solid, 4, np.where(deck, 5, s0)), np.where(deck, np.round(high * 10), np.where(solid & (s0 != 4), 8, t0)); json.dump(dict(J, kinds=WY.WY.pack(kinds), tops=WY.WY.pack(tops)), open(f"{d}/maps-{nm}/structures.json", "w")); json.dump(dict(K, kinds=WY.WY.pack(np.where(solid & (s0 != 4), 4, np.where(deck, 5, g0)))), open(f"{d}/maps-{nm}/surfaces-map.json", "w"))
            st = U * SS.ASKED + Kp * SS.KEEPS + (Kp | A) * SS.TAKES; Q = {} if acts is None else dict(small_acts=acts, small_bar=bar, small_piece=lab, small_state=st.astype(np.uint8), small_arms=np.where(Kp, 511, np.where(A, 3 << 6, 0)).astype(np.uint16), small_low=np.zeros((H, W), bool), small_t_top=np.full(n, 2.8 * FT), small_t_share=np.where(np.arange(n) % 2, .15, 0.)); V = {} if arm is None else dict(lvl_arm=arm, lvl_ok=pl > 0, lvl_wrote=(pl > 0) & (arm == "level"), lvl_plane=pl, lvl_today=np.where(pl > 0, up["today"], 0).astype(np.float32), lvl_other=np.full((H, W), np.nan), lvl_t=np.array(told), **{f"lvl_up_{k}": up[k] for k in ("level", "one", "against")}); E_ = dict(D, all_solid=solid); np.savez_compressed(f"{d}/maps-{nm}/square-tops.npz", **E_, **Q, **V); return f"{d}/maps-{nm}"

        def ask(a, m, T, lock=False):
            log = []; O = WS.told(m, a, T[:2], T[2:], None, None, None, list(IDS), log.append, lock); return O.get("small_solids"), O.get("deck_level"), WY.clean_log(log)
        a, w, x, r = lay("today", False, "why"), lay("rule", True, "level"), lay("small", True), lay("rival", False, None, 8., strip(-24, 34.5, 40)); s1, d1, log = ask(a, w, T); [say("    | " + q.strip()[:330]) for q in log.splitlines() if "ADDED BY" in q or "S1 AT" in q or "CALLED A PLANT, a" in q]; assert re.search(r"to 2% \d/0/\d; to 5 0/0/0; to 10 0/0/0; to 20 \d/0/\d; over, which the rule leaves out 0/0/0", log), log[:3000]
        assert (s1["known"], s1["S0"], s1["S1 here"]) == ("HOLDS",) * 3 and "SMALL-PAIR grid at00" in log and "still dropped" in log.lower(), (s1, log[-3500:]); s1, d1, log = ask(a, w, S); [say("    | " + q.strip()[:330]) for q in log.splitlines() if "   D1," in q]; assert (d1["D0"], d1["D1 here"], d1["D5"], d1["D4"]) == ("HOLDS",) * 3 + ("NOT TOLD",) and "LEVEL-PAIR grid at00" in log and max(map(len, log.splitlines())) < 890, (d1, log[-3500:])
        s1, d1, log = ask(r, x, T); assert s1["S4"] == "HOLDS" and s1["S0"] == "NOT TOLD" and d1 is None, (s1, log[-2500:]); s1, d1, log = ask(a, w, S, True); assert d1["D6"] in ("HOLDS", "NOT TOLD") and "THE LOCK BOX, opened, FRESH" in log and s1["S6"] in ("HOLDS", "NOT TOLD", "FAILS", "NOT OPENED"), (s1, d1); s1, d1, _ = ask(None, a, T); assert "S0" not in s1 and ask(a, b, T)[:2] == (None, None)
        import small_judge as SJ
        w = SJ.table([ask(a, w, S)[2]], lambda *_: None); assert "S1" not in w and "D1 pairs" not in w      # (one grid is not four)
        say("  the judges through walls_split.py and tune_shapes.Twin: reached, read, and each says its words; a map with neither word: nothing; the rival's fill told false")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main(what="", say=print):
    t0 = time.time(); judges(say)
    if what != "judges":
        whole(say, what == "full")
    if what == "full":
        beside_a_ceiling(say)
    say(f"small-level selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:2])
