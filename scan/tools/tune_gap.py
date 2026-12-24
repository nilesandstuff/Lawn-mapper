#!/usr/bin/env python3
"""
HOW MUCH LIGHT COMES THROUGH THE BARE TREES: WHAT THE MODEL SAYS AND WHAT THE PICTURES SHOW (core session, 2026-12-24; docs/TWIN-TUNING.md).

The maps exist to say how much light reaches the lawn. The scorecard (tune-score.mjs) judges that by single cells, and of those the twin can speak for about one in a hundred. But every
picture that looks up through trees MEASURES the light: the share of sky seen along a line of sight is the share of light the crown lets pass along it (the "gap fraction" of forest ecology).
Every picture there is was taken in December, the trees bare. So: along the same lines, how much light does the fused model let through in its bare state, and how much sky does the picture show?

  python -I scan/tools/tune_gap.py judge <skyframes.npz | photos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--map ...]
         [--twin-map <json>] [--tune <photos.npz>] [--lockbox | --lockbox-only] [--anyway] [--<knob> <v>]
  python -I scan/tools/tune_gap.py dense <skyframes.npz | photos.npz> <grid dir> <evidence dir, or -> <out.json> <light dir> [--twin-map <json>] [--lockbox | --lockbox-only] [--anyway] [--<knob> <v>]
  python -I scan/tools/tune_gap.py photos <out.npz> <grid dir> --walk <raw walk dir> <photos dir> [--walk ...]
  python -I scan/tools/tune_gap.py --selftest

  skyframes.npz  tune_sky_modal.py's: THE JUDGE. The twin's own video frames, two captures on two days, cameras by the video solver, laid on the map by --twin-map. Nothing of the AR walks is in it.
  photos.npz     what `photos` makes of the AR walks' own photos through sky_open.py (its cameras, its labels' colours, its refusals): what a live map would have. For tuning (--tune), not for judging.
  light dir      `tune-score.mjs light`'s: the cells of a made map, and of the lidar alone, as the light a metre of path loses in them (mu: d metres pass exp(-mu d)), and what each cell holds.
  grid dir, evidence dir   the scorecard's (evidence-<run>.tar): the grid's metres; which 8 m tile and fold a square lies in.

THE PICTURE'S SIDE is tune_sky_modal.py's `shares`: blocks of about a degree, each with the share of sky by TWO readings and a word on whether it may be asked (its own notes say how that was decided).
  by its LIGHT (lit): each pixel's light between the picture's own dark and its sky, so twigs thinner than a pixel count for what they stop. THE ONE EVERY NUMBER IS GIVEN BY. On made-up woods it is right to under a point on the
      whole and to 2 or 3 at any one density. It reads too much sky where what stands is pale (snow on a limb, white bark), and it leans on how the phone turns light into colour, which nobody has measured: given
      other curves and hard sharpening the made-up crowns read 0.87 to 1.10 times as dense as they are (squeezed as a hard jpeg or a video of 11 Mbit a second: no change).
  by sky_of's PIXELS (px): a pixel a twig darkens is gone whole and a gap must be joined to the open sky, so in a bare crown it reads next to no sky (made-up wood: 4 parts in 10 where there are 7). It is told once, and decides nothing.
  HOW WRONG THE READING MAY BE is therefore asked another way: everything that decides is asked again with every crown in the pictures a quarter thinner, and a quarter denser, than it was read (their light to the power 0.8 and 1.25).
  A map is called nearer or farther only when all three say so.
  Read again by a second reader's own wood and camera (2026-12-24: every pixel 16 samples, a lens bent, bloom, sharpening, jpeg; open 47 to 95%): a patch's light right to 0.1 to 0.3 of a point in the middle, 1.6 on 95%, blue sky, grey or
      broken by cloud; what is not asked is a point or three darker than what is, in the picture and in the model alike.
THE MODEL'S SIDE. From the camera along each block's middle, cell by cell and by the length in each: exp(-sum of mu x metres), as the scorecard's light. From 1 m off the camera on (the phone's own bush of points
stands there). What is built stops all. Only lines whose end is known: a line must leave the grid higher than the lidar's tallest thing (and 5 ft of growth) would stand at the grid's edge, for there are trees
beyond it that no cell has; the rest are dropped by where they go, not by what they show, and counted. Whether a line runs into the ground is not asked. A line that meets something built in ANY of the maps, or in the twin
itself (the evidence's word), is set apart and told by itself: this is about plants. So a wall drawn in open air moves no number: it is said in a line of its own (BUILT IN ONE MAP ALONE), and beside the map's name.
THE COMPARISON is never pixel by pixel, for a twig is not where the model has it. Both sides are averaged over PATCHES: 7.5 degrees of the sky (5 and 10 are told beside it) as seen from one place (a metre). A patch counts
when three quarters of it could be asked; what would change were everything not told in it sky, or none of it, is said. HOW SURE: tune_common.sure draws, both at once, camera places (3 m tiles of one capture) and the 8 m tiles
the patches' plant stands in, for one crown a foot out of place is wrong from every place that sees it; and the bounds are made wider for few of these (bound), or they would hold the truth 79 to 89 times in 100, not 95.
THE LOCK BOX (fold 3) goes by WHERE THE PLANT ALONG THE PATCH STANDS, not by the camera: section 5 gives a thing to the tile it stands in, and a crown kept out of the tuning must not come back in through a camera
that looks at it from outside. The place is that of the LIDAR ALONE's plant, weighed by what it stops, so that the same patches are in the box whichever maps are set side by side; with none of the lidar's
along it that of the maps' plant; with nothing at all the camera's. Its patches are in no number unless --lockbox.
SEVERAL MAPS are asked along the very same lines, each beside the first; the lidar alone is always the last. What decides is OF THE LIGHT THE ONE MOVES, HOW MUCH GOES THE PICTURES' WAY (a half: none the nearer). A phantom crown taken away scores
over 90 in 100, a true crown put where there was none 85, one 3 ft out of its place 60 to 65; and halving every crown of a wood whose crowns stand 5 ft out of place scores 60, wrong as that is: patch by patch a crown out of place is wrong twice and
one that is not there once. So it is asked again in the large (over 30 degrees) and as a whole, and where these say the other thing with sureness the answer is DIVIDED, never "nearer". A share near 60 is to be read so too.
What no line crosses is not judged: of the cells two maps differ in, the share the lines asked cross is said beside.
A POWER ON THE CELLS' LIGHT: were every plant cell's bare share raised to a power a (under 1 thinner, over 1 denser), which would fit best, for the lidar's plant and for the walks' own apart? Fitted on one capture (or on the
walks' photos) and judged on the other. NO SINGLE WAY OF ASKING IS FREE OF WHERE THE CROWNS STAND: on woods whose cells were right but stood 3 ft out of place, the least error a patch asked for 0.71 to 0.78, and so did the light made right over the
patches the plant itself is seen in (0.71 to 0.73); made right over what stands ABOUT each patch (30 degrees) it asked for 0.78 to 0.97, but is pulled up by whatever is missing there, the walks' own to 1.3 and more. The two last are both told ("by
balance" is the wide one), and a density is called wrong only when both, in both captures, are past the quarter the pictures' reading may be off by. "One power for all plant, the light right as a whole" is the one that keeps the light on the lawn: 0.91 to 1.08 there. A LESSER
ERROR ON THE OTHER CAPTURE PROVES NO POWER: it is the same crowns in the same wrong places; look at whether its light comes nearer. And right cells may ask for 0.8 to 0.95: twigs stand in bunches within half a metre, which lets more light by than a cell evenly filled. Nothing is changed by it.

WHAT IT CANNOT SAY
  - anything of trees in leaf: every picture is from December;
  - anything under 25 degrees up: there the low sun of winter comes from, and the lot's edge, the ground and walls are in the way;
  - which trees are evergreen: the pictures' green is not read. The first map's patches are told apart by the map's own rule (its summer copy denser: broadleaf; the same: evergreen, or not told), and are no better than that rule;
  - how much snow lay on limbs (one capture has it): it makes a limb stop more light than bark alone and, being pale, look more like sky than it is. On the made-up wood, limbs white with snow read half as dense as they are under a
    grey sky and three quarters before a blue one, so a capture that comes out much thinner than the other is to be suspected of it first;
  - what the sky's own brightness does across a picture past what a smooth sheet follows (cloud edges, the sun's glow): those places are left out as far as they are recognized, and are counted;
  - the camera's own curve from light to colour: the usual one is taken off; a phone that lifts its shadows shows twigs lighter than they are, and the light's reading then has too much sky;
  - views with no sky in them at all: a frame is in the file only when a sky was found, so what stands so dense that no sky shows is asked only where the picture has a sky elsewhere (beside one it is asked, dark as it is: made-up evergreens, 94% of their blocks). How many frames
    were lost so, and what EACH map says of the light there, is told: a map with open air where nothing like a sky was seen lacks something, and no other number says so;
  - the edges of what is built: a roof drawn in metre blocks leaves a rim where the picture is dark and the model clear. On a made-up lot with a house that was a tenth of a point of MISSING SHADE, the same for every map;
  - a table split by what the MODEL says leans the model's way by itself (where it says "nothing", it can only be too light), and one split by what the PICTURE shows leans the other. Only the whole, and the
    table by height, are free of that; the split tables are for setting two maps side by side.
The files are PRIVATE. The log holds counts, shares, inches, degrees and seconds only.
"""
import json
import math
import os
import sys
import time

# (before numpy: tune_sky_modal.py says why one thread for its sums)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ.setdefault("NUMBA_NUM_THREADS", str(min(3, os.cpu_count() or 1)))
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sky_open as SO  # noqa: E402
import tune_common as CO  # noqa: E402
import tune_sky_modal as SM  # noqa: E402

FT, IN = 3.28084, 39.3701
KNOBS = dict(
    up=25.0,                    # degrees over level: lower lines are not asked
    start=1.0,                  # m from the camera the line begins
    grown=1.5,                  # m added to the lidar's tallest thing at the grid's edge
    size=7.5,                   # degrees across a patch of sky (the two others told: 5 and 10)
    place=1.0,                  # m: cameras of one capture nearer than this to a place's first are at that place
    tile=3.0,                   # m: camera places drawn together when the bounds are
    whole=.75, least=.3,        # a patch counts when this share of what was in the picture of it could be asked, and that is so much of the patch
    clear=.95, stops=1 / 3,     # PHANTOM shade: the picture shows over `clear` sky and the model stops over `stops`
    dark=.50, passes=.90,       # MISSING shade: the picture shows under `dark` and the model lets over `passes` through
    differ=.02,                 # two maps differ on a patch when their light does by this much
    wide=30.0,                  # degrees: the patches in which two maps are asked once more, and round a patch in which "by balance" takes a kind of plant to stand
    doubt=1.25,                 # how much denser or thinner than they were read the pictures' crowns may be
    blown=0,                    # 1: the frames whose sky is burnt out to white too
    draws=300, jobs=3)
SIZES = (5.0, 7.5, 10.0)
LIDAR = "the lidar alone"
NOTHING, OURS, WALKS, BUILT, PART, UNDER = range(6)      # tune-score.mjs HOLDS: nothing, the lidar's plant, the walks' own, built, built in part, under the ground
LOG_A = np.arange(-3, 2.01, .25)                         # the powers tried, as doublings
pc = lambda x, d=1: f"{100 * x:.{d}f}"  # noqa: E731


# ---------------------------------------------------------------- the pictures

def read_looks(path, twin_map=None, K=KNOBS, say=print, anyway=False):
    """The pictures' blocks -> dict: C (n,3) and R (n,3,3) on the MAP (metres e n h; x right, y down, z ahead), f, cx, cy (in blocks), h, w, off, px, lit, ask, set, names; lost: the same cameras of the frames with no sky, and why"""
    z = np.load(path); has = set(z.files)
    if "gap_px" not in has:
        raise SystemExit("these frames were made before the sky was kept block by block (tune_sky_modal.py `shares`): run skyframes again")
    twin = "frame" not in has; M, s = np.eye(4), 1.
    if twin:
        if not twin_map:
            raise SystemExit("the twin's frames want --twin-map: where the twin lies on the map")
        on = json.load(open(twin_map)); M = np.array(on["M"], float).reshape(4, 4); s = float(np.cbrt(np.linalg.det(M[:3, :3])))
        if on.get("ok") is False and not anyway:
            say("THE PLACING OF THE TWIN ON THE MAP SAYS OF ITSELF THAT IT IS NOT TO BE TRUSTED; stopped (--anyway goes on)."); raise SystemExit(1)
        assert .5 < s < 2 and M[2, 1] > .9 * s, "twin-map.json mirrors the yard, or its up is not up"
        sd = on.get("sd") or {}; say(f"The twin's own place on the map: give or take {(sd.get('shift_m') or 0) * IN:.1f} in level, {(sd.get('height_m') or 0) * IN:.1f} in up, {math.hypot(sd.get('turn_deg') or 0, sd.get('tilt_deg') or 0):.2f} degrees, by its own word." if sd else "The twin's place on the map says nothing of its own sureness.")
    at = lambda C: C @ M[:3, :3].T + M[:3, 3]; turn = lambda R: np.einsum("ij,njk->nik", M[:3, :3] / s, R)  # noqa: E731
    keep = np.flatnonzero((z["blown"] == 0) | bool(K["blown"])); names = ["the locked walk", "the second capture"] if twin else [f"walk {i + 1}" for i in range(int(z["set"].max(initial=0)) + 1)]
    L = dict(C=at(z["C"][keep]), R=turn(z["R"][keep]), **{a: z[f"gap_{a}"][keep] for a in ("f", "cx", "cy", "h", "w")}, off=z["gap_off"][:-1][keep], px=z["gap_px"], lit=z["gap_lit"], ask=z["gap_ask"], set=z["set"][keep].astype(int), names=names, twin=twin, burnt=int((z["blown"] > 0).sum()), M=M, dark=z["gap_dark"][keep])
    L["lost"] = dict(C=at(z["gap_no_C"].reshape(-1, 3)), R=turn(z["gap_no_R"].reshape(-1, 3, 3)), **{a: z[f"gap_no_{a}"] for a in ("f", "cx", "cy", "h", "w", "why")}) if "gap_no_C" in has and len(z["gap_no_C"]) else None; return L


def lines_of(C, R, f, cx, cy, h, w, up):
    """The line of sight through the middle of each block of one picture that looks `up` degrees or more over level -> which blocks, ways (n,3), the share of the sphere each covers"""
    x, y = np.meshgrid((np.arange(w) + .5 - cx) / f, (np.arange(h) + .5 - cy) / f); n = 1 / np.sqrt(x * x + y * y + 1); D = np.stack([x * n, y * n, n], -1).reshape(-1, 3) @ R.T; k = np.flatnonzero(D[:, 2] > math.sin(math.radians(up))); return k, D[k], (n.ravel()[k] ** 3) / f ** 2


# ---------------------------------------------------------------- the model

def read_light(d, G):
    """tune-score.mjs light's folder -> dict(bare: mu, bare_lidar, kind, kind_lidar, leafs, info)"""
    j = json.load(open(os.path.join(d, "light.json"))); n = G["h"] * G["w"] * G["nz"]; rd = lambda a, t: np.fromfile(os.path.join(d, f"light-{a}"), t)  # noqa: E731
    if (j["w"], j["h"], j["nz"]) != (G["w"], G["h"], G["nz"]) or abs(j["z0"] - G["z0"]) > 1e-3 or abs(j["dz"] - G["dz"]) > 1e-6:
        raise SystemExit("the cells as light were made on another grid")
    o = dict(bare=rd("fused-bare.f32", "<f4"), bare_lidar=rd("lidar-bare.f32", "<f4"), kind=rd("fused-kind.u8", np.uint8), kind_lidar=rd("lidar-kind.u8", np.uint8), leafs=rd("leafs.u8", np.uint8), info=j)
    assert all(len(o[a]) == n for a in ("bare", "bare_lidar", "kind", "kind_lidar")) and len(o["leafs"]) == G["h"] * G["w"], "the cells as light are not the size of the grid"; return o


_K = {}


def kernels():
    if _K:
        return _K
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def walk(C, fr, D, mu, kind, x0, n1, de, dn, z0, dz, h, w, nz, start, ground, tall, tau, hit, ok, where):
        """Each line through the grid's cells. tau (n, maps, 3): of the lidar's plant, the walks' own, what is built in part; hit (n, maps): it met something built; ok: it leaves the grid over everything;
        where (n, 6): of the last map (the lidar alone), then of the others together: what the plant stops, and that times where it stands (e, n)"""
        maps = mu.shape[1]
        for a in prange(len(D)):
            c = fr[a]; gx, gy, gz = (C[c, 0] - x0) / de, (n1 - C[c, 1]) / dn, (C[c, 2] - z0) / dz; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2] / dz
            if not (0 <= gx < w and 0 <= gy < h) or vz <= 0:
                continue
            tx = (w - gx) / vx if vx > 0 else (-gx / vx if vx < 0 else np.inf); ty = (h - gy) / vy if vy > 0 else (-gy / vy if vy < 0 else np.inf); te = min(tx, ty)
            if te < np.inf and tall < 1e8:
                ex, ey = min(max(int(gx + vx * te), 0), w - 1), min(max(int(gy + vy * te), 0), h - 1)
                if C[c, 2] + te * D[a, 2] < ground[ey, ex] + tall:
                    continue
            ok[a] = 1; t = start; px, py, pz = gx + vx * t, gy + vy * t, gz + vz * t; i, j, k = int(math.floor(px)), int(math.floor(py)), int(math.floor(pz))
            sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1
            nx = t + ((i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf); ny = t + ((j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf); nk = t + (k + 1 - pz) / vz
            while 0 <= i < w and 0 <= j < h and k < nz:
                e = min(nx, ny, nk)
                if k >= 0:
                    q = (j * w + i) * nz + k; ln = e - t
                    for m in range(maps):
                        v = mu[q, m]
                        if v > 0:
                            u = kind[q, m]
                            if u == 3:
                                hit[a, m] = 1
                            else:
                                b = 0 if u == 1 else 1 if u == 2 else 2; tau[a, m, b] += v * ln
                                if b < 2:
                                    o = 0 if m == maps - 1 else 3; where[a, o] += v * ln; where[a, o + 1] += v * ln * (C[c, 0] + D[a, 0] * (t + e) / 2); where[a, o + 2] += v * ln * (C[c, 1] + D[a, 1] * (t + e) / 2)
                t = e
                if nx <= ny and nx <= nk:
                    i += sx; nx += 1 / abs(vx)
                elif ny <= nk:
                    j += sy; ny += 1 / abs(vy)
                else:
                    k += 1; nk += 1 / vz

    @njit(cache=False)
    def mark(C, D, x0, n1, de, dn, z0, dz, h, w, nz, start, seen):
        """Which cells the lines cross (the same steps as walk's)"""
        for a in range(len(D)):
            vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2] / dz; px, py, pz = (C[a, 0] - x0) / de + vx * start, (n1 - C[a, 1]) / dn + vy * start, (C[a, 2] - z0) / dz + vz * start; i, j, k = int(math.floor(px)), int(math.floor(py)), int(math.floor(pz)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1
            nx = (i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf; ny = (j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf; nk = (k + 1 - pz) / vz
            while 0 <= i < w and 0 <= j < h and k < nz:
                if k >= 0:
                    seen[(j * w + i) * nz + k] = 1
                if nx <= ny and nx <= nk:
                    i += sx; nx += 1 / abs(vx)
                elif ny <= nk:
                    j += sy; ny += 1 / abs(vy)
                else:
                    k += 1; nk += 1 / vz

    @njit(parallel=True, cache=False)
    def powers(tl, tw, tp, v, at, n, al, aw):
        """The patches' mean light were the lidar's plant thickened al times and the walks' own aw times (as a power on each cell's light) -> (n, al, aw), before dividing by the patches' weights"""
        out = np.zeros((len(al), len(aw), n), np.float32)
        for i in prange(len(al)):
            for j in range(len(aw)):
                o = np.zeros(n)
                for a in range(len(tl)):
                    o[at[a]] += v[a] * math.exp(-al[i] * tl[a] - aw[j] * tw[a] - tp[a])
                out[i, j] = o
        return out
    _K.update(walk=walk, mark=mark, powers=powers); return _K


def lay_out(maps, G):
    """The maps side by side as the kernel reads them, the lidar alone (the first one's) last. maps: [(name, read_light's)] -> names, mu (cells, maps), kind"""
    names = [n for n, _ in maps] + [LIDAR]; mu = np.stack([m["bare"] for _, m in maps] + [maps[0][1]["bare_lidar"]], 1); kind = np.stack([m["kind"] for _, m in maps] + [maps[0][1]["kind_lidar"]], 1); return names, np.ascontiguousarray(mu), np.ascontiguousarray(kind)


def trace(L, G, mu, kind, K, tall=None, only=None):
    """Every block's line through every map -> dict of arrays, one a line that leaves the grid high enough; and how many did not"""
    fr, D, v, blk = [], [], [], []
    for i in range(len(L["C"])):
        k, d, s = lines_of(L["C"][i], L["R"][i], L["f"][i], L["cx"][i], L["cy"][i], int(L["h"][i]), int(L["w"][i]), K["up"]); fr.append(np.full(len(k), i, np.int32)); D.append(d); v.append(s); blk.append(k)
    fr, D, v, blk = np.concatenate(fr), np.concatenate(D), np.concatenate(v), np.concatenate(blk); de, dn = (G["east"][-1] - G["east"][0]) / (G["w"] - 1), (G["north"][0] - G["north"][-1]) / (G["h"] - 1); g = G["ground"]; g = np.where(np.isfinite(g), g, np.nanmedian(g))
    if tall is None:                                              # the lidar's tallest thing over its own ground, whichever maps are set side by side
        has = (mu[:, -1] > 0).reshape(G["h"] * G["w"], G["nz"]); top = np.where(has.any(1), G["nz"] - has[:, ::-1].argmax(1), 0); tall = float(np.max(np.where(top > 0, G["z0"] + top * G["dz"] - g.ravel(), 0))) + K["grown"]
    n, m = len(D), mu.shape[1]; tau, hit, ok, where = np.zeros((n, m, 3), np.float32), np.zeros((n, m), np.uint8), np.zeros(n, np.uint8), np.zeros((n, 6)); kernels()["walk"](np.ascontiguousarray(L["C"]), fr, np.ascontiguousarray(D), mu, kind, G["east"][0] - de / 2, G["north"][0] + dn / 2, de, dn, G["z0"], G["dz"], G["h"], G["w"], G["nz"], K["start"], np.ascontiguousarray(g), tall, tau, hit, ok, where)
    k = ok > 0; o = dict(fr=fr[k], v=v[k], tau=tau[k], hit=hit[k] > 0, where=where[k], el=np.degrees(np.arcsin(np.clip(D[k, 2], -1, 1))), az=np.degrees(np.arctan2(D[k, 0], D[k, 1])) % 360, lines=n, low=n - int(k.sum()), tall=tall)
    if "ask" in L:
        b = L["off"][fr] + blk; o.update(ask=L["ask"][b][k], lit=L["lit"][b][k] / 250, px=L["px"][b][k] / 250, asked_all=int((L["ask"][b] == 0).sum()))
    return o


def by_leaf(L, G, one_, K, tall):
    """The first map's plant along the same lines by the map's own word on its leaves -> tau (n, 2): of broadleaf crowns, and of what is the same in leaf (evergreens, and what the rule left untold); None where the map says nothing of it"""
    f = np.repeat(one_["leafs"], G["nz"]); k = one_["kind"]
    if not (one_["leafs"] == 2).any() or not (one_["leafs"] == 1).any():
        return None
    k = np.where((k == OURS) | (k == WALKS), np.where(f == 1, OURS, WALKS), k).astype(np.uint8); two = lambda a: np.ascontiguousarray(np.stack([a, np.zeros_like(a)], 1)); return trace({a: v for a, v in L.items() if a not in ("ask", "lost")}, G, two(one_["bare"]), two(k), K, tall=tall)["tau"][:, 0, :2]  # noqa: E731


def stood_in(L, G, stood, K, tall):
    """Which of the same lines meet a cell the twin itself has as built (tune_evidence.py's BUILT), whatever the maps have there"""
    b = stood.ravel(); two = lambda a, t: np.ascontiguousarray(np.stack([a, np.zeros_like(a)], 1).astype(t)); return trace({a: v for a, v in L.items() if a not in ("ask", "lost")}, G, two(b * 4.6, np.float32), two(b * BUILT, np.uint8), K, tall=tall)["hit"][:, 0]  # noqa: E731


def set_apart(R):
    """The lines that meet something built, in some map or in the twin"""
    b = R["hit"].any(1); return b if R.get("stood") is None else b | R["stood"]


def crossed(L, G, R, k, K):
    """The cells the lines k of a trace cross -> (cells,) u8"""
    el, az = np.radians(R["el"][k]), np.radians(R["az"][k]); D = np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1); de, dn = (G["east"][-1] - G["east"][0]) / (G["w"] - 1), (G["north"][0] - G["north"][-1]) / (G["h"] - 1); seen = np.zeros(G["h"] * G["w"] * G["nz"], np.uint8)
    kernels()["mark"](L["C"][R["fr"][k]], D, G["east"][0] - de / 2, G["north"][0] + dn / 2, de, dn, G["z0"], G["dz"], G["h"], G["w"], G["nz"], K["start"], seen); return seen


def light_of(tau, hit, al=1., aw=1.):
    return np.where(hit, 0, np.exp(-al * tau[..., 0] - aw * tau[..., 1] - tau[..., 2]))


# ---------------------------------------------------------------- the patches

def tiles_of(G, L, evidence, say=print, anyway=False):
    """Which 8 m tile and which fold each square of the grid lies in -> zone (h, w), fold (h, w). With no evidence (a lot with no twin): the map's own tiles, and no lock box"""
    if evidence in (None, "-"):
        e, n = np.meshgrid(np.floor(G["east"] / 8), np.floor(G["north"] / 8)); return ((e - e.min()) * 1000 + n - n.min()).astype(np.int64), np.zeros(e.shape, np.uint8)
    zone, fold = np.fromfile(os.path.join(evidence, "ev-zone.u16"), "<u2").astype(np.int64), np.fromfile(os.path.join(evidence, "ev-fold.u8"), np.uint8); assert len(zone) == len(fold) == G["h"] * G["w"], "the evidence is not the size of the grid"
    if L["twin"]:                                                 # was the evidence made by this very placing of the twin (tune_sky_modal.cells asks the same)
        import tune_evidence as TE
        e, n = np.meshgrid(G["east"], G["north"]); x = np.stack([e, n, np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])), np.ones_like(e)], -1).reshape(-1, 4) @ np.linalg.inv(L["M"]).T; same = float(np.mean(TE.fold_of(x[:, 0], x[:, 2])[1] == fold))
        if same < .9995:
            say(f"THE EVIDENCE WAS MADE WITH ANOTHER PLACING OF THE TWIN than this twin-map.json ({100 * (1 - same):.1f}% of the squares fall in another fold){'' if anyway else '; stopped (--anyway goes on)'}.")
            if not anyway:
                raise SystemExit(1)
    return zone.reshape(G["h"], G["w"]), fold.reshape(G["h"], G["w"])


def stands(w, c, of, others, G):
    """WHERE THE PLANT ALONG SOME LINES STANDS -> the square of the grid (row, column). w: the kernel's `where`, summed over them; of: what their weights come to; others: how many maps besides the lidar alone; c: the camera (n, 3). The lidar's
    plant, by what it stops; with none of it (under 2% a line) the maps'; with none at all the camera"""
    with np.errstate(invalid="ignore", divide="ignore"):
        a = np.where(w[:, 0] > .02 * of, 0, np.where(w[:, 3] > .02 * of * max(1, others), 3, -1)); e, n = (np.nan_to_num(np.where(a == 0, w[:, 1 + i] / w[:, 0], np.where(a == 3, w[:, 4 + i] / w[:, 3], c[:, i]))) for i in (0, 1))
    return np.clip(np.round((G["north"][0] - n) / .5).astype(int), 0, G["h"] - 1), np.clip(np.round((e - G["east"][0]) / .5).astype(int), 0, G["w"] - 1)


def patches(R, L, G, zone, fold, K, size, lockbox=False):
    """THE UNIT: `size` degrees of sky seen from one place. -> dict of arrays, one a patch that counts: pic (n), px, light (n, maps), low and high (the picture were all that was not told a thing, or sky) with full (the
    model over the same), el, stretch (camera tile and capture), zone, shade (n, maps, 2: what the lidar's plant and the walks' own stop), set; line: which patch each line is in (-1 none); and counts"""
    m = R["tau"].shape[1]; use = ~set_apart(R); bands = np.floor((R["el"] - K["up"]) / size).astype(np.int64); mid = K["up"] + (bands + .5) * size; around = np.maximum(1, np.round(360 * np.cos(np.radians(np.minimum(mid, 89))) / size)).astype(np.int64); az = np.minimum((R["az"] / 360 * around).astype(np.int64), around - 1)
    key = np.where(use, (L["place"][R["fr"]] * 100 + bands) * 1000 + az, -1); u, first, at = np.unique(key, return_index=True, return_inverse=True); at = at.ravel(); n = len(u); add = lambda x: np.bincount(at, x, n)  # noqa: E731
    v, asked, dim = R["v"], R["ask"] == 0, np.isin(R["ask"], (2, 3, 4)); T = light_of(R["tau"], R["hit"]); A, U, W = add(v * asked), add(v * dim), add(v); lo, hi = np.radians(K["up"] + bands[first] * size), np.radians(np.minimum(90, K["up"] + (bands[first] + 1) * size)); full = (np.sin(hi) - np.sin(lo)) * 2 * np.pi / around[first]
    with np.errstate(invalid="ignore", divide="ignore"):
        big = (W >= K["least"] * full) & (u >= 0); keep = big & (A >= K["whole"] * W) & (A >= K["least"] * full); c = L["C"][R["fr"][first]]
        r, q = stands(np.stack([add(v * asked * R["where"][:, i]) for i in range(6)], 1), c, A, m - 1, G); locked = fold[r, q] == CO.LOCK_BOX; k = keep & (locked if lockbox == "only" else ~locked | bool(lockbox))
        mean = lambda x, of=asked, by=A: (add(v * of * x) / by)[k]  # noqa: E731
        new = np.full(n, -1); new[k] = np.arange(k.sum()); all_, B = asked | dim, A + U; s = L["set"][R["fr"][first]]
        out = dict(pic=mean(R["lit"]), px=mean(R["px"]), light=np.stack([mean(T[:, i]) for i in range(m)], 1), low=(add(v * asked * R["lit"]) / B)[k], high=((add(v * asked * R["lit"]) + U) / B)[k], full=np.stack([(add(v * all_ * T[:, i]) / B)[k] for i in range(m)], 1), el=mean(R["el"]), set=s[k],
                   shade=np.stack([np.stack([mean(1 - np.exp(-R["tau"][:, i, b])) for b in (0, 1)], 1) for i in range(m)], 1), stretch=((s * 1000 + np.floor(c[:, 0] / K["tile"]) % 1000) * 1000 + np.floor(c[:, 1] / K["tile"]) % 1000).astype(np.int64)[k], zone=zone[r, q][k], weight=A[k], place=L["place"][R["fr"][first]][k], way=np.stack([mean(np.cos(np.radians(R["el"])) * np.sin(np.radians(R["az"]))), mean(np.cos(np.radians(R["el"])) * np.cos(np.radians(R["az"]))), mean(np.sin(np.radians(R["el"])))], 1),
                   leaf=np.stack([mean(R["leaf"][:, b]) for b in (0, 1)], 1) if R.get("leaf") is not None else None, line=np.where(asked, new[at], -1), counts=dict(patches=int(big.sum()), few=int((big & ~keep).sum()), locked=int((keep & locked).sum()), used=int(k.sum())), dropped=np.array([(add(v * T[:, i])[big & ~keep].sum() / max(1e-12, W[big & ~keep].sum()), add(v * T[:, i])[k].sum() / max(1e-12, W[k].sum())) for i in range(m)]))
    return out


def lockbox_(R, C, G, fold, others):
    """Which lines belong to the lock box, by the same rule a line at a time (for what is said of what was left out)"""
    r, q = stands(R["where"], C[R["fr"]], 1., others, G); return fold[r, q] == CO.LOCK_BOX


def placed(L, K):
    """Which place each picture was taken at (tune_sky_modal.places_of, within a capture)"""
    L["place"] = np.zeros(len(L["C"]), np.int64); base = 0
    for s in np.unique(L["set"]):
        i = np.flatnonzero(L["set"] == s); p = SM.places_of(L["C"][i], K["place"]); L["place"][i] = base + p; base += int(p.max()) + 1
    return L


# ---------------------------------------------------------------- the numbers

def bound(stat, P, K, k=None, n=None):
    """tune_common.sure over camera tiles and the tiles the plant stands in, MADE WIDER FOR FEW OF THESE. A lot has a dozen or two of them, a few with most of the shade, and drawn again from so few the bounds held the truth 79 to 89
    times in 100 on made-up woods (2026-12-24) where they say 95, and told two maps apart that were as good as each other 17 times in 100. So they are stretched as Student's t is wider than the bell, for as many tiles as there would
    be were all alike in shade: 93 to 96 times, and 4 to 7 (0 to 1 by beside's own verdict, which asks more)"""
    k = slice(None) if k is None else k; s = CO.sure(stat, P["stretch"][k], P["zone"][k], n=int(n or K["draws"])); f = wider(P["zone"][k], P["shade"][k].sum(2).mean(1) + .02)
    return {**s, "lo": s["at"] - f * np.maximum(0, s["at"] - s["lo"]), "hi": s["at"] + f * np.maximum(0, s["hi"] - s["at"])}


def wider(zone, shade):
    from scipy import stats
    n = np.bincount(np.unique(zone, return_inverse=True)[1], shade); m = max(2., n.sum() ** 2 / np.sum(n * n)); return float(stats.t.ppf(.975, m - 1) / 1.96 * math.sqrt(m / (m - 1)))


def three(s, i=None, d=1, unit=100):
    a, lo, hi = (float(np.asarray(s[x]).ravel()[i or 0]) * unit for x in ("at", "lo", "hi")); return f"{a:+.{d}f} ({lo:+.{d}f} to {hi:+.{d}f}){' THIN' if s['thin'] else ''}"


def follow(m, p, w=None):
    """How much of what the picture's light varies by the model follows: 1 all of it, 0 no better than one number for every patch, under 0 worse; and the square of how they go together, whatever the size"""
    w = np.ones(len(p)) if w is None else w; c = lambda a, b: np.sum(w * (a - np.sum(w * a) / w.sum()) * (b - np.sum(w * b) / w.sum()))  # noqa: E731
    return 1 - np.sum(w * (m - p) ** 2) / max(1e-12, c(p, p)), c(m, p) ** 2 / max(1e-12, c(m, m) * c(p, p))


def seen(P, q=1.):
    """The pictures' light by patch, were their crowns q times as dense as they were read; q "px": by sky_of's pixels"""
    return P["px"] if q == "px" else P["pic"] ** q


def one(P, i, K, k=None, q=1.):
    """One map on some patches -> dict"""
    k = np.arange(len(P["pic"])) if k is None else np.flatnonzero(k); p, m = seen(P, q)[k], P["light"][k, i]
    if len(k) < 5:
        return dict(n=len(k))
    e = np.abs(m - p); b = bound(lambda w: np.sum(w * (m - p)) / w.sum(), P, K, k); s, r = follow(m, p); return dict(n=len(k), places=len(np.unique(P["stretch"][k])), pic=float(p.mean()), light=float(m.mean()), bias=b, err=[float(x) for x in np.percentile(e, (50, 80))], mean_err=float(e.mean()), follows=float(s), together=float(r))


def shades(P, i, K):
    """The patches where map i puts shade the picture has not, and where it lacks shade the picture has"""
    t = P["light"][:, i]; return (P["pic"] > K["clear"]) & (t < 1 - K["stops"]), (P["pic"] < K["dark"]) & (t > K["passes"])


def few(o):
    """A row of a table"""
    return f"{o['n']:,}: too few" if "bias" not in o else f"{o['n']:,}: {pc(o['pic'], 0)} | {pc(o['light'], 0)}, {three(o['bias'])}, {pc(o['err'][0])} / {pc(o['err'][1])}"


def beside(P, i, K, base=0, wide=None):
    """Map i beside the first, on the same patches -> dict(right: OF THE LIGHT IT MOVES, THE SHARE THAT GOES THE PICTURES' WAY, with bounds, as they were read (a half: neither is the nearer; the same question as whether its error is less, but one that
    a lot of few crowns can answer); thin, dense: the same were their crowns thinner or denser than that; diff: mean |error| less the first's; large: the same over patches K.wide degrees across (wide: patches()'s of that size); whole: how far off its
    light is on the average, less how far the first's is; shift; n: patches the two differ on; says).
    WHY THE LARGE AND THE WHOLE ARE ASKED TOO: patch by patch a crown a few feet out of its place is wrong twice, where it stands and where it should, and one that is not there once. So every crown made thinner than it is comes out nearer, the
    more the worse they are placed, and a true crown added a little out of its place comes out no better than none (made-up woods: crowns 5 ft out and halved, 1 point nearer a patch, and their light 7 points farther off as a whole)"""
    a, b = P["light"][:, i], P["light"][:, base]; m = np.abs(a - b); far = m > K["differ"]; o = {}; word = {-1: "nearer", 1: "farther"}; sign = lambda x, z=0.: 0 if x["thin"] else -1 if x["hi"] < z else 1 if x["lo"] > z else 0  # noqa: E731
    for nm, q in (("right", 1.), ("thin", 1 / K["doubt"]), ("dense", K["doubt"])):
        p = seen(P, q); d = np.abs(a - p) - np.abs(b - p); o[nm] = bound(lambda w: .5 - .5 * np.sum(w * d) / max(1e-9, np.sum(w * m)), P, K); o[nm].update(lo=np.clip(o[nm]["lo"], 0, 1), hi=np.clip(o[nm]["hi"], 0, 1))
        if q == 1:
            o.update(n=int(far.sum()), diff=bound(lambda w: np.sum(w * d) / w.sum(), P, K))
    p = P["pic"]; o["whole"] = bound(lambda w: abs(np.sum(w * (a - p)) / w.sum()) - abs(np.sum(w * (b - p)) / w.sum()), P, K); big = [o["whole"]]; o["shift"] = bound(lambda w: np.sum(w * (a - b)) / w.sum(), P, K)
    if wide is not None and len(wide["pic"]) >= 20:
        d2 = np.abs(wide["light"][:, i] - wide["pic"]) - np.abs(wide["light"][:, base] - wide["pic"]); o["large"] = bound(lambda w: np.sum(w * d2) / w.sum(), wide, K); big.append(o["large"])
    way = [-sign(o[x], .5) for x in ("right", "thin", "dense")]; big = [sign(x) for x in big]; all_ = way[0] if abs(sum(way)) == 3 else 0
    if not far.any():
        o["says"] = "THE SAME LIGHT as the first"
    elif all_ and -all_ in big:
        o["says"] = f"DIVIDED: {word[all_]} patch by patch, {word[-all_]} in the large, " + ("as it is with crowns made thinner that stand out of their place, and with something taken away that stood in for what is missing" if all_ < 0 else "as it is with a crown put a little out of its place where there was none")
    elif all_:
        o["says"] = "NEARER the pictures" if all_ < 0 else "FARTHER from the pictures"
    else:
        o["says"] = (f"{word[way[0]]} as the pictures were read, but not were they read a quarter off: " if way[0] else "") + "NOT TOLD APART"
    return o


# ---- a power on the cells' light

def table(R, P, i):
    """Each patch's light by map i were its cells' light raised to each pair of LOG_A -> (patches, len, len)"""
    k = P["line"] >= 0; o = kernels()["powers"](R["tau"][k, i, 0].astype(np.float64), R["tau"][k, i, 1].astype(np.float64), R["tau"][k, i, 2].astype(np.float64), R["v"][k], P["line"][k].astype(np.int64), len(P["pic"]), 2. ** LOG_A, 2. ** LOG_A); return np.moveaxis(o, 2, 0) / P["weight"][:, None, None]


FINE = 5                                                 # steps the table's own are cut into (so that no power at all, 0 doublings, is one of them)


def about(P, K):
    """What each kind of plant stops in a patch, taken over the patches of the same place, those K.wide degrees off for six tenths -> (n, maps, 2)"""
    z = P["shade"]; o = np.zeros_like(z)
    for p in np.unique(P["place"]):
        i = np.flatnonzero(P["place"] == p); u = P["way"][i] / np.linalg.norm(P["way"][i], axis=1, keepdims=True); k = np.exp(-.5 * (np.degrees(np.arccos(np.clip(u @ u.T, -1, 1))) / K["wide"]) ** 2); o[i] = np.einsum("ij,jmb->imb", k, z[i]) / k.sum(1)[:, None, None]
    return o


def best(T, one_=False, walks=True):
    """Where a table over LOG_A x LOG_A is least -> the two powers as doublings. one_: one power for both kinds; walks False: the walks' own left as it is"""
    from scipy import ndimage
    Z = ndimage.zoom(T, ((T.shape[0] - 1) * FINE + 1) / T.shape[0], order=1 if T.shape[0] < 4 else 3, mode="nearest", grid_mode=False); x = np.linspace(LOG_A[0], LOG_A[-1], Z.shape[0])
    if one_:
        j = int(np.argmin(np.diagonal(Z))); return np.array([x[j], x[j]])
    if not walks:
        c = int(np.argmin(np.abs(x))); j = int(np.argmin(Z[:, c])); return np.array([x[j], 0.])
    a, b = np.unravel_index(int(np.argmin(Z)), Z.shape); return np.array([x[a], x[b]])


def fitters(M, P, i, K, k=None):
    """The ways of choosing the powers -> {name: stat(w) -> two doublings}. By error: the least squares. By balance: the light right on the average, over the patches weighed by how much of each kind of plant stands about them (about);
    where it stands: the same over the patches weighed by what each kind stops in the patch itself; all alike: one power, the light right over all the patches"""
    k = np.arange(len(M)) if k is None else np.flatnonzero(k); D = M[k] - P["pic"][k][:, None, None]; sq = (D * D).reshape(len(k), -1); D = D.reshape(len(k), -1); z, zz = P["shade"][k, i], about(P, K)[k, i]; walks = bool(z[:, 1].mean() > .003 and (z[:, 1] > .02).sum() >= 30); sh = M.shape[1:]

    def balance(w, z):
        o = 0
        for b in (0, 1) if walks else (0,):
            q = w * z[:, b]; o = o + ((q @ D) / max(1e-9, q.sum())) ** 2
        return best(np.sqrt(o.reshape(sh)), walks=walks)

    def alike(w):
        d = np.diagonal((w @ D).reshape(sh)) / w.sum(); x = float(np.interp(0, -d, LOG_A)); return np.array([x, x])
    return {"by error": lambda w: best((w @ sq).reshape(sh), walks=walks), "by balance": lambda w: balance(w, zz), "where it stands": lambda w: balance(w, z), "all alike": alike}, walks


def at_power(M, a):
    """The patches' light at two powers (doublings), between the table's own"""
    x = np.clip((np.asarray(a) - LOG_A[0]) / (LOG_A[1] - LOG_A[0]), 0, len(LOG_A) - 1 - 1e-9); i, f = x.astype(int), x - x.astype(int); return sum(M[:, i[0] + p, i[1] + q] * (f[0] if p else 1 - f[0]) * (f[1] if q else 1 - f[1]) for p in (0, 1) for q in (0, 1))


def power_lines(R, P, i, K, name, halves, tune=None, say=print):
    """Fitted on one part and judged on the other. halves: [(name, mask)]; tune: (its lines, its patches) of the walks' photos"""
    M = table(R, P, i); out = {}; told = {}; row = []; sets = [(n, M, P, k) for n, k in halves] + ([("the walks' photos", table(tune[0], tune[1], i), tune[1], None)] if tune else [])
    for n, m, p, k in sets:
        F, out[n] = fitters(m, p, i, K, k=k); told[n] = {f: bound(s, p, K, k, n=K["draws"] / 3) for f, s in F.items()}
        [x.update(lo=np.clip(x["lo"], LOG_A[0], LOG_A[-1]), hi=np.clip(x["hi"], LOG_A[0], LOG_A[-1])) for x in told[n].values()]      # (nothing past them was tried)
    p2 = lambda s, j=0: f"{2 ** float(s['at'][j]):.2f} ({2 ** float(s['lo'][j]):.2f} to {2 ** float(s['hi'][j]):.2f})"  # noqa: E731
    say(f"  WERE EACH PLANT CELL'S BARE LIGHT RAISED TO A POWER (under 1 thinner, over 1 denser; {2 ** LOG_A[0]:.2f} and {2 ** LOG_A[-1]:.0f} are the ends of what was tried), {name}. The light made right over the patches weighed by the plant about them / by the plant in them (crowns out of place pull the second down, crowns missing the first up) / by least error a patch (pulled down too):")
    for n, t in told.items():
        two = lambda j: " / ".join(p2(t[f], j) for f in ("by balance", "where it stands", "by error")); say(f"    fitted on {n}: the lidar's plant {two(0)}; the walks' own {two(1) if out[n] else 'cannot say (hardly any of it in view)'}. One power for all plant, the light right as a whole: {p2(t['all alike'])}.")  # noqa: E731
    res = {n: {f: dict(power=[2 ** float(x) for x in s["at"]], lo=[2 ** float(x) for x in s["lo"]], hi=[2 ** float(x) for x in s["hi"]], thin=s["thin"]) for f, s in t.items()} for n, t in told.items()}; res["judged"] = {}
    tests = [(na, nb, kb) for na, _ in halves for nb, kb in halves if nb != na] + ([("the walks' photos", "every picture of the judge", np.ones(len(P["pic"]), bool))] if tune else [])
    for na, nb, kb in tests:
        k = np.flatnonzero(kb); p, m0 = P["pic"][k], M[k][:, list(LOG_A).index(0), list(LOG_A).index(0)]
        if len(k) < 20:
            continue
        for f in ("by balance", "by error"):
            m1 = at_power(M[k], told[na][f]["at"]); d = np.abs(m1 - p) - np.abs(m0 - p); b = bound(lambda w: np.sum(w * d) / w.sum(), P, K, k); res["judged"][f"{na} -> {nb}, {f}"] = dict(before=float(np.abs(m0 - p).mean()), after=float(np.abs(m1 - p).mean()), bias_before=float((m0 - p).mean()), bias_after=float((m1 - p).mean()), diff=[float(b[x]) for x in ("at", "lo", "hi")], thin=b["thin"])
            row.append(f"fitted on {na}, asked of {nb}, {f}: error a patch {pc(np.abs(m0 - p).mean())} -> {pc(np.abs(m1 - p).mean())} ({three(b)}), too light by {100 * (m0 - p).mean():+.1f} -> {100 * (m1 - p).mean():+.1f}")
    for a in range(0, len(row), 2):
        say("    " + ("JUDGED WHERE IT WAS NOT FITTED (other pictures, but the same crowns in the same wrong places: a power is no better for a lesser error if it leaves the light farther off): " if a == 0 else "") + "; ".join(row[a:a + 2]) + ".")
    if len(halves) == 2 and all(n in told for n, _ in halves):
        s = [told[n]["by balance"] for n, _ in halves]; same = [bool(s[0]["lo"][j] <= s[1]["hi"][j] and s[1]["lo"][j] <= s[0]["hi"][j]) for j in (0, 1)]; res["same"] = same; w = ["yes, as far as the bounds tell" if x else "NO" for x in same]; both = all(out[n] for n, _ in halves); D = math.log2(K["doubt"]); word = []
        for j in (0, 1) if both else (0,):                        # told only when both weighings and both captures say so, past what the pictures' reading itself may be off by
            q = [told[n][f] for n, _ in halves for f in ("by balance", "where it stands")]; word.append("TOO DENSE" if all(x["hi"][j] < -D for x in q) else "TOO THIN" if all(x["lo"][j] > D for x in q) else "not told to be off")
        res["says"] = word; say(f"    THE SAME IN BOTH? By balance, the lidar's plant: {w[0]}" + (f"; the walks' own: {w[1]}" if both else "") + f". SO, past a quarter that the pictures' reading may be off by, both weighings and both captures agreeing: the lidar's plant {word[0]}" + (f", the walks' own {word[1]}" if both else "") + ".")
    return res


# ---------------------------------------------------------------- how dense the walks' own plant is

GRID_B = np.concatenate([[0], np.geomspace(.03, 5, 45)])      # densities tried: the light a metre of a cell wholly filled stops


def density(L, G, zone, fold, one_, fill, verdict, K, lockbox=False, say=print, tell=True):
    """HOW MUCH LIGHT DOES A CELL OF THE WALKS' OWN PLANT STOP, a metre of it wholly filled, the trees bare? The lidar's plant kept as it is (and, asked apart, at the power that suits it); in place of the density the fusing gave the walks' own cells, one number for all of them, times how
    much of the cell the walks filled. Found three ways, as the powers are: the light right on the average over the patches weighed by the plant about them, by the plant in them, and the least error a patch. Then the same number asked apart of the cells the twin's evidence says hold
    plant, are empty, and has no word on (each with the others at what they were found to be), and by how high over the ground they stand. -> dict"""
    names, mu, kind = lay_out([("map", one_)], G); R = trace(L, G, mu, kind, K); own = (one_["kind"] == WALKS) & (fill > 0); n = G["nz"]; bare_ = {a: v for a, v in L.items() if a not in ("ask", "lost")}
    if own.sum() < 100:
        say("  Too little plant that only the walks have."); return dict(ok=False)
    def through(masks):                                       # metres of filled cell along each line, for each of the masks
        o = []
        for i in range(0, len(masks), 4):
            m = np.stack([np.where(q & own, fill, 0).astype(np.float32) for q in masks[i:i + 4]] + [np.zeros_like(fill, np.float32)], 1); o.append(trace(bare_, G, np.ascontiguousarray(m), np.ascontiguousarray(np.where(m > 0, OURS, 0).astype(np.uint8)), K, tall=R["tall"])["tau"][:, :-1, 0])
        return np.concatenate(o, 1).astype(np.float64)[g]
    if verdict is not None:
        R["stood"] = stood_in(L, G, verdict == 2, K, R["tall"])
    P = patches(R, L, G, zone, fold, K, float(K["size"]), lockbox); g = P["line"] >= 0; at, v, W = P["line"][g], R["v"][g], P["weight"]; N = len(W)
    if N < 40:
        say(f"  Too few patches: {N}."); return dict(ok=False)
    tl, tp = R["tau"][g, 0, 0].astype(np.float64), R["tau"][g, 0, 2].astype(np.float64); pic = P["pic"]; mean = lambda x: np.bincount(at, v * x, N) / W  # noqa: E731
    up = np.repeat(np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])).ravel(), n); hi = (G["z0"] + (np.tile(np.arange(n), G["h"] * G["w"]) + .5) * G["dz"] - up) * FT
    split = {"all of it": [np.ones(len(own), bool)], "by the twin's word": [verdict == j for j in (1, 3, 0)] if verdict is not None else [], "by height": [hi < 15, (hi >= 15) & (hi < 30), hi >= 30], "by how much of the cell they filled": [fill < .2, (fill >= .2) & (fill < .6), fill >= .6], "by the density it was given": [np.abs(one_["bare"] / np.maximum(fill, 1e-6) - 2.3) > .02, np.abs(one_["bare"] / np.maximum(fill, 1e-6) - 2.3) <= .02]}; label = {"by the twin's word": ["plant there", "empty air there", "nothing said"], "by height": ["under 15 ft", "15-30 ft", "over 30 ft"], "all of it": ["all"], "by how much of the cell they filled": ["under a fifth", "to three fifths", "more"], "by the density it was given": ["a lidar crown's near it", "a dense shrub's"]}
    span = lambda s, j: f"{float(np.ravel(s['at'])[j]):.2f} ({max(0, float(np.ravel(s['lo'])[j])):.2f} to {float(np.ravel(s['hi'])[j]):.2f})"; O = dict(ok=True, cells=int(own.sum()), patches=N)  # noqa: E731
    def fit(T, w, weigh, al):                                 # one kind of plant at a time, the others held, round after round
        b = np.full(T.shape[1], .5)
        for _ in range(6 if T.shape[1] > 1 else 1):
            for j in range(T.shape[1]):
                rest = al * tl + tp + sum(b[i] * T[:, i] for i in range(T.shape[1]) if i != j); D = np.stack([mean(np.exp(-rest - x * T[:, j])) for x in GRID_B], 1) - pic[:, None]; b[j] = weigh(D, w, j)
        return b
    # (the table of every density, once, so that the bounds' draws cost nothing)
    A = through(split["all of it"])[:, 0]; tab = {al: np.stack([mean(np.exp(-al * tl - tp - x * A)) for x in GRID_B], 1) - pic[:, None] for al in (1., .85, .7)}; has = mean(1 - np.exp(-.5 * A)); wide = dict(P); wide["shade"] = np.stack([has, has], 1)[:, None, :]; far = about(wide, K)[:, 0, 0]
    def zero(q, D):                                           # the density at which the light is right over these patches (0: too dark with none at all)
        f = q @ D; return 0. if f[0] <= 0 else float(np.interp(0, -f, GRID_B))
    ways = {"the light right, weighed by the plant about": lambda w, D: zero(w * far, D), "by the plant in the patch": lambda w, D: zero(w * has, D), "least error a patch": lambda w, D: float(GRID_B[int(np.argmin(w @ (D * D)))])}; O["one"] = {}
    say(f"  HOW DENSE THE WALKS' OWN PLANT IS, BARE: {own.sum():,} cells, {N:,} patches ({(has > .02).sum():,} with 2% or more of their light in question). The light a metre of a cell wholly filled stops, as the lidar's mu (0.3 passes 74%, 1 passes 37%, 2.3 passes 10%):")
    for al, D in tab.items():
        r = {}
        for nm, f in ways.items():
            r[nm] = bound(lambda w: [f(w, D)], P, K)
        O["one"][str(al)] = {nm: [float(np.ravel(x[a])[0]) for a in ("at", "lo", "hi")] for nm, x in r.items()}; say(f"    with the lidar's plant {'as it is' if al == 1 else f'at a power of {al:g}'}: " + "; ".join(f"{nm} {span(x, 0)}" for nm, x in r.items()) + ".")
    if tell:                                                  # what each density would do, on every patch and where it matters
        D = tab[1.]; q = has > .02; now = P["light"][:, 0] - pic; row = [f"as the map has it {100 * now.mean():+.1f}, {pc(np.abs(now).mean())} | {100 * now[q].mean():+.1f}, {pc(np.abs(now[q]).mean())}"]
        for x in (0, .15, .3, .5, .8, 1.2, 2.3):
            j = np.interp(x, GRID_B, np.arange(len(GRID_B))); i = min(int(j), len(GRID_B) - 2); d = D[:, i] * (1 - j + i) + D[:, i + 1] * (j - i); row.append(f"{x:g}: {100 * d.mean():+.1f}, {pc(np.abs(d).mean())} | {100 * d[q].mean():+.1f}, {pc(np.abs(d[q]).mean())}")
        say("    The light less the pictures', and the error a patch, over all the patches | over those with 2% or more in question: " + "; ".join(row) + ".")
    for what in list(split)[1:]:
        if not split[what]:
            continue
        T = through(split[what]); hs = np.stack([mean(1 - np.exp(-.5 * T[:, j])) for j in range(T.shape[1])], 1); parts = []; al = 1.
        for nm, weigh in (("by the plant in the patch", lambda D, w, j: zero(w * hs[:, j], D)), ("least error", lambda D, w, j: float(GRID_B[int(np.argmin(w @ (D * D)))]))):
            b = fit(T, np.ones(N), weigh, al); O.setdefault(what, {})[nm] = b.tolist(); parts.append(f"{nm}: " + ", ".join(f"{l} {x:.2f}" for l, x in zip(label[what], b)))
        cnt = [int((q & own).sum()) for q in split[what]]; say(f"    {what} (cells " + ", ".join(f"{l} {c:,}" for l, c in zip(label[what], cnt)) + "), each with the others at theirs: " + "; ".join(parts) + ".")
    return O


def dense(frames, grid, evidence, out, light, twin_map=None, K=None, lockbox=False, anyway=False, say=print):
    """density() on the twin's frames (each capture by itself too) or on the walks' photos"""
    import tune_evidence as TE
    K = dict(KNOBS, **(K or {})); G = TE.read_grid(grid); L = placed(read_looks(frames, twin_map, K, say, anyway), K); zone, fold = tiles_of(G, L, evidence, say, anyway); m = read_light(light, G); fill = np.fromfile(os.path.join(light, "light-fused-fill.f32"), "<f4"); v = os.path.join(evidence or "-", "ev-verdict.u8"); verdict = np.fromfile(v, np.uint8) if os.path.exists(v) else None
    O = dict(all=density(L, G, zone, fold, m, fill, verdict, K, lockbox, say))
    for s in sorted(set(L["set"].tolist())) if len(set(L["set"].tolist())) > 1 else []:
        k = np.flatnonzero(L["set"] == s); say(f"  -- {L['names'][s]} alone, {len(k):,} pictures"); O[L["names"][s]] = density(some_of(L, k), G, zone, fold, m, fill, verdict, K, lockbox, say, tell=False)
    if out:
        write(out, O)
    return O


def some_of(L, k):
    """The looks of some of the pictures alone"""
    o = {a: (v[k] if isinstance(v, np.ndarray) and len(v) == len(L["C"]) and a not in ("px", "lit", "ask") else v) for a, v in L.items() if a != "lost"}; n = L["h"].astype(int) * L["w"].astype(int); o["off"] = L["off"][k]; assert (n[k] > 0).all(); return o


# ---------------------------------------------------------------- the judging

def judge(frames, grid, evidence, out, maps, twin_map=None, tune=None, K=None, lockbox=False, anyway=False, say=print):
    """maps: [(name, light dir)]. -> dict of everything printed, written to out as json"""
    import tune_evidence as TE
    K = dict(KNOBS, **(K or {})); t0 = time.time(); G = TE.read_grid(grid); L = placed(read_looks(frames, twin_map, K, say, anyway), K); zone, fold = tiles_of(G, L, evidence, say, anyway); Q = [(n, read_light(d, G)) for n, d in maps]; v = os.path.join(evidence or "-", "ev-verdict.u8"); stood = np.fromfile(v, np.uint8) == 2 if os.path.exists(v) else None
    assert stood is None or len(stood) == G["h"] * G["w"] * G["nz"], "the evidence is not the size of the grid"; return ask(L, G, zone, fold, Q, K, placed(read_looks(tune, None, K, say), K) if tune else None, lockbox, out, say, t0, stood)


def ask(L, G, zone, fold, Q, K, tune=None, lockbox=False, out=None, say=print, t0=None, stood=None):
    t0 = t0 or time.time(); names, mu, kind = lay_out(Q, G); R = trace(L, G, mu, kind, K); R["leaf"] = by_leaf(L, G, Q[0][1], K, R["tall"]); R["stood"] = stood_in(L, G, stood, K, R["tall"]) if stood is not None else None; n = max(1, R["lines"]); sets = sorted(set(L["set"].tolist())); O = dict(v=1, maps=names, knobs=dict(K), lockbox=lockbox)
    a, built = R["ask"], set_apart(R); whose = "; ".join(L["names"][s] + f" {int((L['set'] == s).sum()):,}" for s in sets); burnt = f", {L['burnt']} burnt out to white " + ("too" if K["blown"] else "not heard") if L["burnt"] else ""
    say(f"[{time.time() - t0:4.0f} s] THE LIGHT THROUGH BARE TREES{', THE LOCK BOX ALONE' if lockbox == 'only' else ', THE LOCK BOX OPEN' if lockbox else ', fold 3 left out'}: {len(L['C']):,} pictures with a sky ({whose}) from {len(np.unique(L['place'])):,} places{burnt}; {R['lines']:,} lines of sight {K['up']:.0f} degrees up and more, a block of about a degree each.")
    m = len(a) or 1; only = f" or in the twin ({pc((built & ~R['hit'].any(1)).mean())}% there alone)" if stood is not None else ""; say(f"  LEFT OUT by where they go: {pc(R['low'] / n, 0)}% leave the grid lower than {R['tall'] * FT:.0f} ft over its edge (the lidar's tallest and {K['grown'] * FT:.0f} ft); {pc(built.mean(), 0)}% of the rest meet something built in some map{only}. By the picture, of those that end well: past its edge {pc((a == 1).sum() / m, 0)}%, too far from any believed sky {pc((a == 2).sum() / m, 0)}%, beside a piece refused or not told {pc((a == 4).sum() / m, 0)}%, neither sky nor a thing before it {pc((a == 3).sum() / m, 0)}%; asked {pc((a == 0).sum() / m, 0)}%.")
    O["lines"] = dict(all=R["lines"], low=R["low"], built=int(built.sum()), codes=[int((a == c).sum()) for c in range(5)], tall_m=R["tall"])
    out_ = lambda X, C: lockbox_(X, C, G, fold, len(names) - 1) if lockbox == "only" else ~lockbox_(X, C, G, fold, len(names) - 1) | bool(lockbox); T0 = light_of(R["tau"][:, 0], R["hit"][:, 0]); mine = out_(R, L["C"]); vv = R["v"] * mine; by = lambda k: float(np.sum(T0[k] * vv[k]) / max(1e-12, vv[k].sum())); u = ~built & mine; O["unasked"] = {str(c): by(u & (a == c)) if (u & (a == c)).any() else None for c in range(5)}  # noqa: E731
    say(f"    What the first map ({names[0]}) says of the light there, so that one can see whether what was left out is unlike the rest: asked {pc(O['unasked']['0'] or 0, 0)}%" + "".join(f", {w} {pc(O['unasked'][c], 0)}%" for c, w in (("1", "past the edge"), ("2", "far from sky"), ("4", "not told"), ("3", "neither")) if O["unasked"][c] is not None) + ".")
    if (built & mine & (a == 0)).sum() > 50:
        k = built & mine & (a == 0); say(f"    Along the lines that meet something built in some map the pictures show {pc(np.sum(R['lit'][k] * vv[k]) / vv[k].sum(), 0)}% sky (they end at a wall or roof, or pass its edge); in no number below."); O["built_sky"] = float(np.sum(R["lit"][k] * vv[k]) / vv[k].sum())
    # what one map has built and another has not is in no patch at all: a wall drawn in open air would go unsaid
    O["built_by"] = {}; row = []; st = np.zeros(len(a), bool) if stood is None else R["stood"]
    for i, nm in enumerate(names):
        if i:
            for x, y, u_ in ((i, 0, f"{nm} and not {names[0]}"), (0, i, f"{names[0]} and not {nm}")):
                k = R["hit"][:, x] & ~R["hit"][:, y] & ~st & mine & (a == 0); f = float(np.sum(R["lit"][k] * vv[k]) / vv[k].sum()) if k.sum() >= 50 else None; O["built_by"][u_] = dict(lines=int(k.sum()), sky=f)
                if f is not None:
                    row.append(f"{u_} {int(k.sum()):,}, {pc(f, 0)}% sky")
    if row:
        say("    BUILT IN ONE MAP ALONE" + (" (what the twin has as built itself left out)" if stood is not None else "") + ", lines that meet it, and how much sky the pictures show along them (much sky: it stands in open air, and no other line of this says so): " + "; ".join(row) + ".")
    if L.get("lost"):
        X = trace(L["lost"], G, mu, kind, K, tall=R["tall"]); X["v"] = X["v"] * out_(X, L["lost"]["C"]); j = X["fr"]; looks = np.unique(j); T = light_of(X["tau"], X["hit"]); w = np.bincount(L["lost"]["why"][looks], minlength=6); no = L["lost"]["why"][j] == 2; m2 = lambda q, k: float(np.sum(q[k] * X["v"][k]) / max(1e-12, X["v"][k].sum())) if k.any() else float("nan"); T1 = light_of(R["tau"], R["hit"]); by_ = lambda i: float(np.sum(T1[:, i] * vv) / max(1e-12, vv.sum())); all_ = np.ones(len(j), bool)  # noqa: E731
        O["lost"] = dict(frames=len(L["lost"]["C"]), up=len(looks), nothing=int(w[2]), maps={nm: dict(light=m2(T[:, i], all_), kept=by_(i), nothing=m2(T[:, i], no), open=m2((T[:, i] > K["passes"]).astype(float), no)) for i, nm in enumerate(names)}); g = lambda x: "-" if x != x else pc(x, 0)  # noqa: E731
        say(f"    THE FRAMES WITH NO SKY BELIEVED cannot be asked: {len(L['lost']['C']):,} of them, {len(looks):,} look up past the grid's trees at all ({w[2]:,} with nothing like a sky, {w[3] + w[5]:,} refused by their own points, {w[4]:,} too few points). The light the maps let through where they look, where those with NOTHING LIKE A SKY do (and over {pc(K['passes'], 0)}% of it on so much of that), and where the kept ones do: "
            + "; ".join(f"{nm} {g(x['light'])}%, {g(x['nothing'])}% ({g(x['open'])}%), {g(x['kept'])}%" for nm, x in O["lost"]["maps"].items()) + ". No number below holds any of it: a map with open air where nothing like a sky was seen lacks something there (or the picture was of a wall, or burnt).")
    main = {}
    for s in sorted({*SIZES, float(K["size"]), float(K["wide"])}):
        main[s] = patches(R, L, G, zone, fold, K, s, lockbox)
    P = main[float(K["size"])]; c = P["counts"]; O["counts"] = {str(s): p["counts"] for s, p in main.items()}
    if c["used"] < 20:
        say(f"  TOO FEW PATCHES: {c['used']} of {c['patches']}. Nothing can be said."); O["ok"] = False; write(out, O); return O
    say(f"  THE PATCHES, {K['size']:g} degrees of sky from one place: {c['patches']:,}; {c['few']:,} less than three quarters asked (the first map lets {pc(P['dropped'][0, 0], 0)}% through in those, {pc(P['dropped'][0, 1], 0)}% in the used), {c['locked']:,} in the lock box, {c['used']:,} used, from {len(np.unique(P['stretch'])):,} camera tiles of {K['tile'] * FT:.0f} ft, their plant in {len(np.unique(P['zone'])):,} tiles of 26 ft. The pictures show {pc(P['pic'].mean())}% sky by its light ({pc(P['px'].mean())}% by sky_of's pixels, which decide nothing).")
    # ---- the whole
    O["whole"] = {}; say("  THE MODEL'S LIGHT LESS THE PICTURES', in points of light (over 0: the model is too LIGHT; bounds 95%); the error a patch (half / four in five under); how much of what the pictures vary by it follows:")
    for i, nm in enumerate(names):
        o, th, de, x = one(P, i, K), one(P, i, K, q=1 / K["doubt"]), one(P, i, K, q=K["doubt"]), one(P, i, K, q="px"); lo, hi = (float((P["full"][:, i] - P[a]).mean()) for a in ("high", "low")); O["whole"][nm] = dict(lit=o, thin=th, dense=de, px=x, were_sky=lo, were_things=hi)
        say(f"    {nm}: light {pc(o['light'])}%, {three(o['bias'])}. Were the pictures' crowns a quarter thinner than read {100 * float(th['bias']['at']):+.1f}, denser {100 * float(de['bias']['at']):+.1f}; were all that was not told in the patches sky {100 * lo:+.1f}, were it all things {100 * hi:+.1f}. Error {pc(o['err'][0])} / {pc(o['err'][1])}, {pc(o['mean_err'])} on the average; follows {pc(o['follows'], 0)}% (goes with it {pc(o['together'], 0)}%).")
    if O["whole"][names[0]]["lit"]["together"] < .1 and O["whole"][LIDAR]["lit"]["together"] < .1:
        say("    MIND: WHERE THE MODEL HAS SHADE AND WHERE THE PICTURES SHOW IT HAVE NEXT TO NOTHING TO DO WITH EACH OTHER, the lidar's own no more than the walks': the pictures may not be laid where they were taken (tie, evidence, graph). Nothing below is to be believed before that is looked into."); O["astray"] = True
    say("    BY THE SIZE OF A PATCH (patches; the first map's light less the pictures'; error half / four in five; follows): " + "; ".join(f"{s:g} degrees {p['counts']['used']:,}, {three(q['bias'])}, {pc(q['err'][0])} / {pc(q['err'][1])}, {pc(q['follows'], 0)}%" if "bias" in (q := one(p, 0, K)) else f"{s:g} degrees: too few" for s, p in main.items()) + "."); O["sizes"] = {str(s): one(p, 0, K) for s, p in main.items()}
    # ---- by capture, height, plant, share, source
    cuts = lambda x, e, nm: [(nm[j], (x >= e[j]) & (x < e[j + 1])) for j in range(len(nm))]; O["tables"] = {}  # noqa: E731
    for i, nm in enumerate(names):
        z = P["shade"][:, i]; stop = 1 - P["light"][:, i]; share = z[:, 1] / np.maximum(z.sum(1), 1e-9); any_ = z.sum(1) > .02
        rows = [("by capture", [(L["names"][s], P["set"] == s) for s in sets]), ("by height", cuts(P["el"], (0, 40, 55, 91), ("25-40 degrees", "40-55", "over 55"))), ("by what the model's plant stops", cuts(stop, (-1, .03, .33, 2), ("under 3%", "3-33%", "over 33%"))),
                ("by what the picture shows", cuts(P["pic"], (-1, .33, .67, .95, 2), ("under 33% sky", "33-67%", "67-95%", "over 95%"))), ("by whose plant it is", [("the lidar's alone", any_ & (share < .05)), ("some the walks' own", any_ & (share >= .05) & (share < .5)), ("mostly the walks' own", any_ & (share >= .5))])]
        if not i and P["leaf"] is not None:
            e = P["leaf"][:, 1] / np.maximum(P["leaf"].sum(1), 1e-9); rows.append(("by its leaves, by the map's own rule", [("broadleaf", any_ & (e < .2)), ("both", any_ & (e >= .2) & (e < .8)), ("the same in leaf (evergreen, or not told)", any_ & (e >= .8))]))
        O["tables"][nm] = {}
        if i in (0, len(names) - 1) or len(names) <= 4:
            say(f"  {nm.upper()}, patches: the picture's sky | the model's light, the one less the other, error half / four in five:")
        for what, part in rows:
            got = [(q, one(P, i, K, k)) for q, k in part]; O["tables"][nm][what] = dict(got)
            if i in (0, len(names) - 1) or len(names) <= 4:
                say(f"    {what}: " + "; ".join(f"{q} {few(o)}" for q, o in got if o["n"]) + ".")
    # ---- phantom and missing shade
    O["shade"] = {}; row = []
    for i, nm in enumerate(names):
        ph, ms = shades(P, i, K); b = bound(lambda w: [np.sum(w * ph) / w.sum(), np.sum(w * ms) / w.sum()], P, K); b.update(lo=np.clip(b["lo"], 0, 1), hi=np.clip(b["hi"], 0, 1)); O["shade"][nm] = dict(phantom=float(ph.mean()), missing=float(ms.mean()), clear=int((P["pic"] > K["clear"]).sum()), dark=int((P["pic"] < K["dark"]).sum()), bounds=[b["lo"].tolist(), b["hi"].tolist()])
        row.append(f"{nm} {pc(ph.mean(), 2)}% ({100 * b['lo'][0]:.2f} to {100 * b['hi'][0]:.2f}) and {pc(ms.mean(), 2)}% ({100 * b['lo'][1]:.2f} to {100 * b['hi'][1]:.2f})")
    say(f"  PHANTOM SHADE (the picture shows over {pc(K['clear'], 0)}% sky, {(P['pic'] > K['clear']).sum():,} patches, and the model stops over a third) and MISSING SHADE (the picture shows under half, {(P['pic'] < K['dark']).sum():,}, and the model lets over {pc(K['passes'], 0)}% through), of all patches: " + "; ".join(row) + ".")
    # ---- each beside the first
    O["beside"] = {}; seen_ = crossed(L, G, R, mine & ~built & (a == 0), K); free = np.repeat((fold == CO.LOCK_BOX).ravel() if lockbox == "only" else (fold != CO.LOCK_BOX).ravel() | bool(lockbox), G["nz"])
    for i, nm in enumerate(names):
        if i:
            o = beside(P, i, K, wide=main[float(K["wide"])]); O["beside"][nm] = o
            d = (np.abs(np.exp(-mu[:, i]) - np.exp(-mu[:, 0])) > K["differ"]) & free; o["cells"], o["crossed"] = int(d.sum()), float(seen_[d].mean()) if d.any() else 0.
            q = [O["built_by"][u_] for u_ in (f"{nm} and not {names[0]}", f"{names[0]} and not {nm}")]; o["built"] = [bool(x["sky"] is not None and x["sky"] > .5) for x in q]; air = "".join(t for t, on in zip((" BUT IT HAS SOMETHING BUILT IN OPEN AIR that the other has not (above; in no patch).", " And it is rid of something the other has BUILT IN OPEN AIR (above; in no patch)."), o["built"]) if on)
            if not o["n"]:
                say(f"  {nm.upper()} BESIDE {names[0].upper()}: {o['says']}, on every patch. They differ in {o['cells']:,} cells, of which the lines asked cross {pc(o['crossed'], 0)}%.{air}"); continue
            r = [three(o[x], d=0).replace("+", "") for x in ("right", "thin", "dense")]; say(f"  {nm.upper()} BESIDE {names[0].upper()}, on the same patches: {o['says']}. OF THE LIGHT IT MOVES {r[0]}% GOES THE PICTURES' WAY; were their crowns a quarter thinner than read {r[1]}, denser {r[2]} (a half: neither is the nearer). They differ by {pc(K['differ'], 0)} points or more on {o['n']:,} patches; the cells they differ in are {o['cells']:,}, of which the lines asked cross {pc(o['crossed'], 0)}% (of the rest this says nothing); it is lighter by {three(o['shift'], d=2)}; its error a patch less the other's {three(o['diff'], d=2)}. IN THE LARGE, over {K['wide']:g} degrees, {three(o['large'], d=2) if 'large' in o else 'too few'}; how far off its light is as a whole, less the other's, {three(o['whole'], d=2)} (under 0: it is the nearer).{air}")
    # ---- a power
    if len(sets) == 2:
        halves = [(L["names"][s], P["set"] == s) for s in sets]
    else:                                                        # the walks' photos as the judge: every other walk
        halves = [("every other walk", P["set"] % 2 == 0), ("the others", P["set"] % 2 == 1)] if len(sets) > 2 else [("all of it", np.ones(len(P["pic"]), bool))]
    halves = [(n_, k) for n_, k in halves if k.sum() >= 20]; T = None
    if tune:
        Rt = trace(tune, G, mu, kind, K, tall=R["tall"]); Rt["stood"] = stood_in(tune, G, stood, K, R["tall"]) if stood is not None else None; Pt = patches(Rt, tune, G, zone, fold, K, float(K["size"]), lockbox); T = (Rt, Pt) if Pt["counts"]["used"] >= 20 else None; O["tune"] = {nm: one(Pt, i, K) for i, nm in enumerate(names)}
        say(f"  THE WALKS' OWN PHOTOS, asked the same way (what a live map would have; the twin is the judge): {len(tune['C']):,} photos, {Pt['counts']['used']:,} patches. " + ("; ".join(f"{nm} {three(O['tune'][nm]['bias'])}, error {pc(O['tune'][nm]['err'][0])} / {pc(O['tune'][nm]['err'][1])}" for nm in names) + "." if T else "Too few to say."))
    O["power"] = {names[i]: power_lines(R, P, i, K, names[i], halves, T, say) for i in (range(len(names)) if len(names) <= 3 else (0, len(names) - 1))} if halves else {}
    # ---- in short
    way_ = lambda x: f" ({pc(x['right']['at'], 0)}% of the light it moves goes their way, its light as a whole {abs(100 * float(x['whole']['at'])):.1f} points {'farther off' if x['whole']['at'] > 0 else 'nearer'})" if x["n"] else ""  # noqa: E731
    o = O["whole"][names[0]]; say(f"  IN SHORT, {names[0]}: bare, it lets {three(o['lit']['bias'])} points of light more through than the pictures show; a patch is off by {pc(o['lit']['err'][0])} in the middle. Of trees in leaf, of what is lower than {K['up']:.0f} degrees, and of views with no sky in them it says nothing. ({time.time() - t0:.0f} s)")
    for nm, x in O["beside"].items():
        say(f"    {nm} beside it: {x['says']}{way_(x)}{' BUT WITH SOMETHING BUILT IN OPEN AIR' if x['built'][0] else ''}.")
    O["ok"] = True; write(out, O); return O


def write(out, O):
    if out:
        json.dump(O, open(out, "w"), default=lambda x: x.tolist() if hasattr(x, "tolist") else float(x))


# ---------------------------------------------------------------- the walks' own photos

def pack(looks, frame=None):
    """The npz's arrays as tune_sky_modal.look names them. looks: [dict(C, R, B: blocks_of's, set, t, blocks: shares's, blown)]"""
    n = np.array([x["blocks"]["px"].size for x in looks], np.int64); B = [x["B"] for x in looks]
    A = dict(C=np.array([x["C"] for x in looks]), R=np.array([x["R"] for x in looks]), set=np.array([x["set"] for x in looks], np.uint8), t=np.array([x["t"] for x in looks], np.float32), blown=np.array([x.get("blown", 0) for x in looks], np.uint8), gap_off=np.r_[0, np.cumsum(n)], gap_h=np.array([b["shape"][0] for b in B]), gap_w=np.array([b["shape"][1] for b in B]),
             gap_dark=np.array([x["blocks"]["dark"] for x in looks], np.float32), **{f"gap_{a}": np.array([b[a] for b in B], float) for a in ("f", "cx", "cy")}, **{f"gap_{a}": np.concatenate([x["blocks"][a] for x in looks]) for a in ("px", "lit", "ask")})
    return A | (dict(frame=frame) if frame else {})


def one_photo(a):
    """One photo that sky_open.gather kept: its sky as sky_open reads it, block by block (tune_sky_modal.shares)"""
    import cv2
    cv2.setNumThreads(1); path, yk, R, F, WH, hole, K, S = a; img = cv2.imread(path); seed = SO.label_sky(path.rsplit(".", 1)[0], yk) if img is not None else None; m = SO.sky_of(img, seed, K) if seed is not None else None
    if m is None:
        return None
    m = SO.low_sky(m, R, F, WH, K); h, w = m.shape
    if hole.shape != m.shape:
        return None
    f, cx, cy = F[0] * w / WH[0], F[2] * w / WH[0], F[3] * h / WH[1]; side = max(3, int(round(f * math.tan(math.radians(1))))); ny, nx = h // side, w // side; j, i = np.mgrid[0:h, 0:w]; ok = (i < nx * side) & (j < ny * side)
    B = dict(at=np.where(ok, j // side * nx + i // side, -1), shape=(ny, nx), whole=np.ones((ny, nx), bool), f=f / side, cx=cx / side, cy=cy / side); H0 = SO.hole(m); deep = max(2, round(f / 330)); core = hole >= deep
    if not core.any():
        return None
    return dict(R=R, B=dict(shape=B["shape"], f=B["f"], cx=B["cx"], cy=B["cy"]), blocks=SM.shares(img, [(m, core)], (H0 >= deep) & (hole == 0), B, f, S))


def photos(out, grid, walks, K=None, jobs=3, say=print):
    """The walks' photos through sky_open.gather, unchanged: its cameras on the map, the photos it leaves out and the pieces of sky it takes away -> the npz"""
    from concurrent.futures import ProcessPoolExecutor

    import tune_evidence as TE
    t0 = time.time(); S = dict(SO.KNOBS, jobs=jobs, **(K or {})); G = TE.read_grid(grid); e0, n0 = G["east"][0], G["north"][0]; de, dn = (G["east"][-1] - e0) / (G["w"] - 1), (G["north"][-1] - n0) / (G["h"] - 1); seen, real = [], SO.cameras

    def ground(e, n):
        c, r = np.round((e - e0) / de).astype(int), np.round((n - n0) / dn).astype(int); ok = (c >= 0) & (r >= 0) & (c < G["w"]) & (r < G["h"]); v = np.full(len(e), np.nan); v[ok] = G["ground"][r[ok], c[ok]]; return v

    def cameras(*a):                                              # (gather says neither which photo a sky is of nor whose: the cameras it was given say both)
        W = real(*a); seen.append((a, W)); return W
    SO.cameras = cameras
    try:
        P = SO.gather(walks, ground, S, say, t0)
    finally:
        SO.cameras = real
    work, who = [], {}
    for w, ((raw, pics, _), W) in enumerate(seen):
        yk = None
        for d in (pics, raw):
            f = os.path.join(d, "yard-kinds.json")
            if os.path.exists(f):
                kinds = json.load(open(f)); kinds = kinds.get("kinds", kinds) if isinstance(kinds, dict) else kinds; yk = list(kinds).index("sky") if "sky" in list(kinds) else None
        for i in range(W["n"]):
            who[W["C"][i].tobytes() + W["R"][i].tobytes()] = (w, W["files"][i], yk, float(W["t"][i]))
    for p in P:
        x = who.get(np.asarray(p[0]).tobytes() + np.asarray(p[1]).tobytes())
        if x is not None:
            work.append((x, p))
    if len(work) < len(P):
        say(f"  MIND: {len(P) - len(work)} photos' cameras could not be found again.")
    say(f"[{time.time() - t0:4.0f} s] {len(work):,} photos with a sky, to be read block by block")
    # (fresh processes, not copies of this one: on the real photos (2026-12-24) the copies stood still for 45 minutes, gather had used the picture library, whose threads a copy does not have)
    with ProcessPoolExecutor(int(jobs), mp_context=__import__("multiprocessing").get_context("spawn")) as ex:
        got = list(ex.map(one_photo, [(x[1], x[2], p[1], p[2], p[3], p[5], S, dict(SM.SHARE)) for x, p in work], chunksize=4))
    looks = [dict(g, C=p[0], set=x[0], t=x[3]) for (x, p), g in zip(work, got) if g is not None]
    if not looks:
        say("NO PHOTO HAS A SKY THAT CAN BE READ: nothing made."); return None
    np.savez_compressed(out, **pack(looks, "map")); a = np.concatenate([g["blocks"]["ask"] for g in looks]); say(f"[{time.time() - t0:4.0f} s] THE WALKS' PHOTOS BLOCK BY BLOCK: {len(looks):,} photos of {len({x['set'] for x in looks})} walks, {len(a):,} blocks, {100 * np.mean(a == 0):.0f}% of them to be asked."); return looks


# ---------------------------------------------------------------- a made-up wood

BARK = dict(plain=[.030, .031, .036], sun=[.10, .16, .22], snow=[.30, .31, .32])      # how much light the limbs give, blue first (a sky gives .2 to .7)
GROUND, TALL, TURN, BIG = 50., 14., math.radians(33), 1.04      # the ground on the map and the tallest tree (m); how the twin lies on the map


def wood(seed=3):
    """Bare trees in the twin's frame (y up, the ground at 0), as rods [x0 y0 z0 x1 y1 z1 radius tree]: a trunk, limbs, twigs a third of an inch thick; 16 within the grid (trees 0-15) and a row of 26 past its edges (100 on), as tall as the lot's tallest"""
    g = np.random.default_rng(seed); rods = []

    def tree(x, z, H, wide, limbs, no, twigs=15, limb=.02):
        rods.append((x, 0, z, x, .8 * H, z, .14, no))
        for _ in range(limbs):
            y = g.uniform(.3, .8) * H; a, q = g.uniform(0, 2 * math.pi), g.uniform(.4, 1) * wide; e = np.array([x + q * math.cos(a), min(H, y + q * g.uniform(.3, .9)), z + q * math.sin(a)]); rods.append((x, y, z, *e, limb, no))
            for _ in range(twigs):
                t = g.uniform(.2, 1); p = np.array([x, y, z]) * (1 - t) + e * t; d = g.normal(size=3); d[1] = abs(d[1]); d *= g.uniform(.5, 1.3) / np.linalg.norm(d); p2 = p + d; p2[1] = min(p2[1], H); rods.append((*p, *p2, .0045, no))
    for i in range(16):
        a = 2 * math.pi * (i + g.uniform(0, .6)) / 16; r = (g.uniform(5, 10), g.uniform(12, 18))[i % 2]; tree(r * math.cos(a), r * math.sin(a), g.uniform(9, TALL), g.uniform(3, 5), int(g.uniform(70, 150)), i)
    for i in range(26):
        t = (i + .5) / 26 * 4; side, u = int(t), (t % 1 - .5) * 2; e, n = ((u * 25, 28.5), (28.5, u * 25), (u * 25, -28.5), (-28.5, u * 25))[side]; tree((e * math.cos(TURN) + n * math.sin(TURN)) / BIG, (e * math.sin(TURN) - n * math.cos(TURN)) / BIG, TALL, 3, 110, 100 + i, 6, .04)
    return np.array(rods)


def _tools():
    """The made-up pictures' own light, and the light along single fine lines: two roads that have nothing in common"""
    from numba import njit, prange

    @njit(cache=False)
    def draw(p, q, r, f, cx, cy, clear):
        """Each rod, in the camera's own metres, takes from each pixel the share of it that it covers (column by column or row by row, the exact area of a straight band)"""
        h, w = clear.shape
        for a in range(len(p)):
            A, B = p[a].copy(), q[a].copy()
            if A[2] < .3 and B[2] < .3:
                continue
            if A[2] < .3 or B[2] < .3:
                t = (.3 - A[2]) / (B[2] - A[2]); m = A + (B - A) * t
                if A[2] < .3:
                    A = m
                else:
                    B = m
            u0, v0, u1, v1 = f * A[0] / A[2] + cx, f * A[1] / A[2] + cy, f * B[0] / B[2] + cx, f * B[1] / B[2] + cy; h0, h1 = f * r[a] / A[2], f * r[a] / B[2]; flat = abs(u1 - u0) >= abs(v1 - v0)
            if not flat:
                u0, v0, u1, v1 = v0, u0, v1, u1
            if u1 < u0:
                u0, v0, u1, v1, h0, h1 = u1, v1, u0, v0, h1, h0
            if u1 - u0 < 1e-6:
                continue
            slope = (v1 - v0) / (u1 - u0); stretch = math.sqrt(1 + slope * slope); W, H = (w, h) if flat else (h, w)
            for i in range(max(0, int(math.floor(u0))), min(W, int(math.floor(u1)) + 1)):
                a0, a1 = max(u0, i), min(u1, i + 1.)
                if a1 <= a0:
                    continue
                t = ((a0 + a1) / 2 - u0) / (u1 - u0); v = v0 + slope * ((a0 + a1) / 2 - u0); b = (h0 + (h1 - h0) * t) * stretch
                for j in range(max(0, int(math.floor(v - b))), min(H, int(math.floor(v + b)) + 1)):
                    c = (min(v + b, j + 1.) - max(v - b, float(j))) * (a1 - a0)
                    if c > 0:
                        if flat:
                            clear[j, i] *= 1 - min(c, 1.)
                        else:
                            clear[i, j] *= 1 - min(c, 1.)

    @njit(parallel=True, cache=False)
    def free(C, D, p, q, r):
        """Does each line (from C along D, 1 m on) pass every rod? -> 0 or 1"""
        out = np.ones(len(D), np.uint8)
        for a in prange(len(D)):
            d = D[a]
            for b in range(len(p)):
                e = q[b] - p[b]; m = p[b] - C[a]; dd = 1.; de = d[0] * e[0] + d[1] * e[1] + d[2] * e[2]; ee = e[0] * e[0] + e[1] * e[1] + e[2] * e[2]; dm = d[0] * m[0] + d[1] * m[1] + d[2] * m[2]; em = e[0] * m[0] + e[1] * m[1] + e[2] * m[2]; k = dd * ee - de * de
                s = min(1., max(0., (de * dm - dd * em) / k)) if k > 1e-12 else 0.; t = dm + s * de
                if t < 1.:
                    continue
                x, y, z = m[0] + s * e[0] - t * d[0], m[1] + s * e[1] - t * d[1], m[2] + s * e[2] - t * d[2]
                if x * x + y * y + z * z < r[b] * r[b]:
                    out[a] = 0; break
        return out
    return draw, free


def shoot(rods, C, R, f, w, h, g, draw, sky, bark="plain"):
    """One picture of the wood, made in LIGHT and then given a camera's curve: blur, grain, jpeg -> (picture, what share of each pixel nothing stands before)"""
    import cv2
    p, q = (rods[:, :3] - C) @ R, (rods[:, 3:6] - C) @ R; clear = np.ones((h, w)); draw(p, q, rods[:, 6], f, w / 2, h / 2, clear); x, y = np.meshgrid((np.arange(w) + .5 - w / 2) / f, (np.arange(h) + .5 - h / 2) / f); D = np.stack([x, y, np.ones_like(x)], -1) @ R.T; el = np.arcsin(D[..., 1] / np.linalg.norm(D, axis=-1)); up = np.sin(np.clip(el, 0, 2))[..., None]
    top = {"clear": np.array([196, 160, 130.]) - np.array([40, 52, 62.]) * up, "grey": np.array([214, 211, 208.]) + np.array([9, 9, 9.]) * up}[sky]; S = SM.light(top) * np.where(el > 0, 1., .12)[..., None]; clear = clear * (el > 0); c = clear[..., None]; I = S * c + (1 - c) * np.array(BARK[bark]); I = np.where((el > 0)[..., None], I, S); I = cv2.GaussianBlur(I.astype(np.float32), (0, 0), .8)
    V = np.where(I <= .0031308, I * 12.92, 1.055 * np.maximum(I, 1e-9) ** (1 / 2.4) - .055) * 255; V = V + g.normal(size=V.shape) * 2; return cv2.imdecode(cv2.imencode(".jpg", np.clip(np.round(V), 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])[1], 1), clear


def cells_of(rods, M, G):
    """The wood as cells: the light each stops a metre, from the rods' own shade (length x width x how broadside they lie, on the average over ways 25 to 75 degrees up) in it. -> (h, w, nz)"""
    s = np.cbrt(np.linalg.det(M[:3, :3])); A, B = (rods[:, i:i + 3] @ M[:3, :3].T + M[:3, 3] for i in (0, 3)); ln = np.linalg.norm(B - A, axis=1); g = np.random.default_rng(1); el, az = np.arcsin(g.uniform(math.sin(math.radians(25)), math.sin(math.radians(75)), 400)), g.uniform(0, 2 * np.pi, 400); W = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], 1); side = np.sqrt(np.maximum(0, 1 - (((B - A) / ln[:, None]) @ W.T) ** 2)).mean(1)
    n = np.maximum(1, np.ceil(ln / .04)).astype(int); i = np.repeat(np.arange(len(rods)), n); t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + .5) / n[i]; P = A[i] + (B - A)[i] * t[:, None]; a = ln[i] / n[i] * 2 * rods[i, 6] * s * side[i]
    c, r, l = np.floor((P[:, 0] - G["east"][0]) / .5 + .5).astype(int), np.floor((G["north"][0] - P[:, 1]) / .5 + .5).astype(int), np.floor((P[:, 2] - G["z0"]) / G["dz"]).astype(int); k = (c >= 0) & (r >= 0) & (l >= 0) & (c < G["w"]) & (r < G["h"]) & (l < G["nz"]); o = np.zeros(G["h"] * G["w"] * G["nz"]); np.add.at(o, (r[k] * G["w"] + c[k]) * G["nz"] + l[k], a[k]); return (o / (.25 * G["dz"])).reshape(G["h"], G["w"], G["nz"])


def made(say, t0, frames=52):
    """The wood photographed on two days and read by tune_sky_modal.look_at, its cells, and the grid -> dict"""
    from concurrent.futures import ThreadPoolExecutor

    import cv2
    cv2.setNumThreads(1); rods = wood(); g = np.random.default_rng(11); f, w, h = 600., 960, 540; draw, free = _tools(); U = np.array([[math.cos(TURN), -math.sin(TURN), 0], [math.sin(TURN), math.cos(TURN), 0], [0, 0, 1]]) @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) * BIG; M = np.eye(4); M[:3, :3], M[:3, 3] = U, [121., 301., GROUND]
    G = dict(w=100, h=96, nz=18, z0=GROUND - 1, dz=1.); G["east"], G["north"] = 121. + (np.arange(100) - 49.5) * .5, 301. - (np.arange(96) - 47.5) * .5; G["ground"] = np.full((96, 100), GROUND)
    # points a solve would have: on trunks and limbs, few on twigs, on the ground
    ln = np.linalg.norm(rods[:, 3:6] - rods[:, :3], axis=1); n = g.poisson(ln * np.where(rods[:, 6] > .1, 25, np.where(rods[:, 6] > .01, 1.6, .15))); i = np.repeat(np.arange(len(rods)), n); P = rods[i, :3] + (rods[i, 3:6] - rods[i, :3]) * g.random((len(i), 1)); x = g.uniform(-22, 22, (1500, 2)); P = np.concatenate([P, np.c_[x[:, 0], 0 * x[:, 0], x[:, 1]]]); K = dict(SM.LOOK); lens = SM.Lens(w, h, f, w / 2, h / 2, 0.); cams = []
    for s in (0, 1):
        for i in range(frames):
            a = i / frames * 2 * math.pi * 1.4 + 2 * s; c = np.array([(3 + 3 * s) * math.cos(a) + 8 * s + g.normal() * .5, 1.55, (4 + 2 * s) * math.sin(a) + g.normal() * .5]); yaw, pit = a * 2.3 + g.normal() * .4, math.radians(g.uniform(22, 62)); d = np.array([math.cos(yaw) * math.cos(pit), math.sin(pit), math.sin(yaw) * math.cos(pit)]); r = np.cross(d, [0, 1, 0]); r /= np.linalg.norm(r); cams.append((c, np.stack([np.cross(d, r), -r, d], 1), s))
    often = float(np.median([(SM.in_view(P, c, R, lens, K)[5] > .09).sum() for c, R, _ in cams])); SM.blocks_of(lens, SM.SHARE["side"]); gs = [np.random.default_rng([5, i]) for i in range(len(cams))]; ends = rods[:, 7]

    def shot(i):
        c, R, s = cams[i]; im, clear = shoot(rods, c, R, f, w, h, gs[i], draw, ("clear", "grey")[s], "sun" if not s and i % 3 == 1 else "plain"); got, said = SM.look_at(im, lens, c, R, P, often, K); return got, said, clear, im
    with ThreadPoolExecutor(3) as ex:
        got = list(ex.map(shot, range(len(cams))))
    B = SM.blocks_of(lens, 8); looks = [dict(C=cams[i][0], R=cams[i][1], B=B, set=cams[i][2], t=i, blocks=x[1]["blocks"], blown=x[0][1]) for i, x in enumerate(got) if not isinstance(x[0], str)]; lost = [i for i, x in enumerate(got) if isinstance(x[0], str)]; A = pack(looks)
    A.update({f"gap_no_{a}": np.array([v[i] for i in lost], t).reshape((len(lost), *z)) for a, v, t, z in (("C", [c[0] for c in cams], float, (3,)), ("R", [c[1] for c in cams], float, (3, 3)), ("why", [2] * len(cams), np.uint8, ()), *((q, [B[q]] * len(cams), float, ()) for q in ("f", "cx", "cy")), ("h", [B["shape"][0]] * len(cams), np.int64, ()), ("w", [B["shape"][1]] * len(cams), np.int64, ()))})
    mine = ends < 100; ours = mine & (ends % 3 != 1); say(f"[{time.time() - t0:3.0f} s] a made-up wood: {int(ends[mine].max()) + 1} bare trees in the grid and 26 past its edge, {len(rods):,} rods, twigs a third of an inch thick; {len(cams)} pictures on two days (blue, a third of them with the sun on the bark; grey), {len(looks)} with a sky")
    return dict(rods=rods, M=M, G=G, A=A, looks=looks, clear=[x[2] for x in got if not isinstance(x[0], str)], lens=lens, free=free, lidar=cells_of(rods[ours], M, G), walks=cells_of(rods[mine & ~ours], M, G), got=got, cams=cams, often=often, P=P, draw=draw)


def _light(lidar, walks):
    """read_light's, from two blocks of cells"""
    both = lidar + walks; return dict(bare=both.ravel().astype(np.float32), bare_lidar=lidar.ravel().astype(np.float32), kind=np.where(lidar > 0, OURS, np.where(walks > 0, WALKS, 0)).ravel().astype(np.uint8), kind_lidar=(lidar > 0).ravel().astype(np.uint8), leafs=np.where((lidar > 0).any(2), 1, np.where((walks > 0).any(2), 2, 0)).ravel().astype(np.uint8), info={})


def _on_disk(d, Y, maps, zone, fold):
    """The grid, the evidence's tiles, the frames, the twin's place and the maps' light, as the other tools write them -> judge's words"""
    G = Y["G"]; [os.makedirs(f"{d}/{x}") for x in ("grid", "ev")]; json.dump(dict(w=G["w"], h=G["h"], nz=G["nz"], z0=G["z0"], dz=G["dz"]), open(f"{d}/grid/grid.json", "w")); [G[a].astype("<f4").tofile(f"{d}/grid/grid-{a}.f32") for a in ("east", "north", "ground")]
    zone.astype("<u2").tofile(f"{d}/ev/ev-zone.u16"); fold.astype(np.uint8).tofile(f"{d}/ev/ev-fold.u8"); np.savez_compressed(f"{d}/frames.npz", **Y["A"]); json.dump(dict(M=Y["M"].ravel().tolist(), ok=True, sd=dict(shift_m=.03, turn_deg=.1, height_m=.02, tilt_deg=.05)), open(f"{d}/map.json", "w"))
    for n, L in maps:
        os.makedirs(f"{d}/{n}"); json.dump(dict(w=G["w"], h=G["h"], nz=G["nz"], z0=G["z0"], dz=G["dz"]), open(f"{d}/{n}/light.json", "w")); [L[k].tofile(f"{d}/{n}/light-{f}") for k, f in (("bare", "fused-bare.f32"), ("bare_lidar", "lidar-bare.f32"), ("kind", "fused-kind.u8"), ("kind_lidar", "lidar-kind.u8"), ("leafs", "leafs.u8"))]
    return f"{d}/frames.npz", f"{d}/grid", f"{d}/ev", f"{d}/out.json", [(n, f"{d}/{n}") for n, _ in maps]


def _walk_on_disk(d, Y, g, shots=30):
    """A walk of the same wood as a phone sends it (keys, track, points, the labels' grids, where the map has it), for sky_open.gather: its frame is the map's own -> raw folder, what share of each photo's pixels nothing stands before"""
    import photo_ties as PT
    import cv2
    raw = f"{d}/raw-1"; os.makedirs(raw); M, s = Y["M"], np.cbrt(np.linalg.det(Y["M"][:3, :3])); f, w, h = 520., 480, 640; keys, tr, cl, clear = [], [], [], {}; P = Y["P"] @ M[:3, :3].T + M[:3, 3]
    for i in range(shots):
        a = i / shots * 2 * math.pi; c = np.array([5 * math.cos(a), 1.5, 5 * math.sin(a)]); yaw, pit = a * 2.3 + 1, math.radians(25 + 30 * g.random()); e = np.array([math.cos(yaw) * math.cos(pit), math.sin(pit), math.sin(yaw) * math.cos(pit)]); r = np.cross(e, [0, 1, 0]); r /= np.linalg.norm(r); R = np.stack([r, np.cross(e, r), e], 1)
        im, t = shoot(Y["rods"], c, R, f, w, h, g, Y["draw"], "clear"); name = f"key-{i:04d}"; cv2.imwrite(f"{raw}/{name}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92]); x = cv2.resize(t.astype(np.float32), (72, 96), interpolation=cv2.INTER_AREA) > .85; np.r_[np.array([72, 0, 96, 0], np.uint8), x.astype(np.uint8).ravel()].tofile(f"{raw}/{name}.sem")
        C, Q = M[:3, :3] @ c + M[:3, 3], M[:3, :3] @ R / s; clear[tuple(np.round(C, 2))] = t; c2w = np.eye(4); c2w[:3, :3] = PT.AX.T @ Q @ np.diag([1, -1, -1.]); c2w[:3, 3] = PT.AX.T @ C; T = 1. + i; z = SO.KNOBS["lens"]; Pr = np.zeros((4, 4)); Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2 * f / w / z, 2 * f / h / z, -1, -.1, -1
        keys.append(dict(name=f"{name}.jpg", t=T, re=1, odo=1.2 * i, w=w, h=h, view=np.linalg.inv(c2w).T.ravel().tolist(), proj=Pr.T.ravel().tolist())); tr += [[T + .2 * k, 1.2 * i + .24 * k, *(PT.AX.T @ C), 0, 0, 0, 1, 0] for k in range(5)]
        near = P[np.linalg.norm(P - C, axis=1) < 12][::3]; q = near @ PT.AX; cl.append(np.c_[np.full(len(q), T), np.full(len(q), 1.2 * i), q, np.full(len(q), GROUND)])
    json.dump(keys, open(f"{raw}/keys-0000.json", "w")); np.array(tr, "<f4").tofile(f"{raw}/track-0000.bin"); np.concatenate(cl).astype("<f4").tofile(f"{raw}/cloud-0000.bin"); json.dump(dict(windows=[dict(c=float(c), t=float(c) / 1.2 + 1, sd=.05, M=dict(theta=0., tx=0., ty=0., s=1.)) for c in np.arange(0, 1.2 * shots, 5.)]), open(f"{raw}/onref.json", "w")); return raw, clear


def selftest(say=print):
    import shutil
    import tempfile

    import tune_evidence as TE
    t0 = time.time(); Y = made(say, t0); G, M = Y["G"], Y["M"]; K = dict(KNOBS, draws=150); g = np.random.default_rng(4); clock = lambda: f"[{time.time() - t0:3.0f} s]"  # noqa: E731
    e, n = np.meshgrid(G["east"], G["north"]); x = np.stack([e, n, G["ground"], np.ones_like(e)], -1).reshape(-1, 4) @ np.linalg.inv(M).T; zone, fold, _ = TE.fold_of(x[:, 0], x[:, 2]); zone, fold = zone.reshape(e.shape).astype(np.int64), fold.reshape(e.shape); d = tempfile.mkdtemp(prefix="tune-gap-")
    lots = lambda lid, wal: lay_out([("a", _light(lid, wal))], G)[1:]; true = _light(Y["lidar"], Y["walks"])  # noqa: E731
    try:
        # ---- THE KERNEL against small steps, by cells drawn at random: the length in each cell, the kinds, what is built, which lines leave too low
        c = g.random((G["h"], G["w"], G["nz"])); mu = np.where(c < .2, g.random(c.shape), 0); kind = np.where(mu > 0, g.choice([OURS, WALKS, PART], c.shape), 0); block = np.zeros(c.shape, bool); block[20:24, 10:90, :9] = True; mu[block], kind[block] = 4.6, BUILT; C = np.stack([g.uniform(105, 137, 40), g.uniform(287, 315, 40), g.uniform(50.5, 53, 40)], 1); C[::9, 0] += 60
        el, az = np.radians(g.uniform(8, 89, 2000)), g.uniform(0, 2 * np.pi, 2000); D = np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1); fr = g.integers(0, 40, 2000).astype(np.int32); two = lambda a, b, t: np.ascontiguousarray(np.stack([a.ravel(), b.ravel()], 1).astype(t)); tau, hit, ok, where = np.zeros((2000, 2, 3), np.float32), np.zeros((2000, 2), np.uint8), np.zeros(2000, np.uint8), np.zeros((2000, 6))  # noqa: E731
        kernels()["walk"](C, fr, D, two(mu, 0 * mu, np.float32), two(kind, 0 * kind, np.uint8), G["east"][0] - .25, G["north"][0] + .25, .5, .5, G["z0"], G["dz"], G["h"], G["w"], G["nz"], 1., G["ground"], 15., tau, hit, ok, where); bad = wall = 0; inside = (C[fr, 0] > G["east"][0] - .25) & (C[fr, 0] < G["east"][-1] + .25)
        for i in range(2000):
            t = 1 + (np.arange(24000) + .5) * .004; X = C[fr[i]] + D[i] * t[:, None]; cc, r, l = np.floor((X[:, 0] - G["east"][0]) / .5 + .5).astype(int), np.floor((G["north"][0] - X[:, 1]) / .5 + .5).astype(int), np.floor(X[:, 2] - G["z0"]).astype(int); k = (cc >= 0) & (r >= 0) & (cc < G["w"]) & (r < G["h"]); out = int(np.argmin(k)) if not k.all() else len(k) - 1; high = X[out, 2] >= GROUND + 15
            if not inside[i]:
                assert not ok[i]; continue
            if abs(X[out, 2] - GROUND - 15) > .1:
                bad += bool(ok[i]) != bool(high)
            if ok[i]:
                k[out:] = False; k &= l < G["nz"]; m, u = mu[r[k], cc[k], l[k]], kind[r[k], cc[k], l[k]]; s = np.array([(m * (u == b)).sum() * .004 for b in (OURS, WALKS, PART)]); bad += np.abs(s - tau[i, 0]).max() > .06; b = (u == BUILT).sum(); bad += bool(hit[i, 0]) != bool(b) and (b > 8 or b == 0); wall += b > 8
        assert bad <= 4 and .3 < ok.mean() < .95 and wall > 40, (bad, ok.mean(), wall); say(f"{clock()} the walk through the cells against steps of a sixth of an inch: {int(ok.sum()):,} of 2,000 lines leave high enough, {bad} do not agree")
        # ---- THE PICTURE'S READING against single fine lines through the rods, which know nothing of how the pictures were drawn; and the made-up cells' light against the same
        L = placed(dict(C=Y["A"]["C"], R=Y["A"]["R"], set=Y["A"]["set"].astype(int)), K); json.dump(dict(M=M.ravel().tolist(), ok=True), open(f"{d}/m.json", "w")); np.savez(f"{d}/f.npz", **Y["A"]); L = placed(read_looks(f"{d}/f.npz", f"{d}/m.json", K, lambda s: None), K); R = trace(L, G, *lots(Y["lidar"], Y["walks"]), K); pick = g.permutation(np.flatnonzero(R["ask"] == 0))[:1500]; eye, way = [], []
        for i in pick:                                            # (nine lines a block, anywhere in it)
            j = R["fr"][i]; ways = Y["A"]["R"][j]; a_, e_ = math.radians(R["az"][i]), math.radians(R["el"][i]); v = np.array([math.sin(a_) * math.cos(e_), math.cos(a_) * math.cos(e_), math.sin(e_)]); q = (M[:3, :3].T @ v) / np.cbrt(np.linalg.det(M[:3, :3])) @ ways; q = q / q[2]; u = g.uniform(-.5, .5, (9, 2)) / Y["A"]["gap_f"][j]; way.append(np.c_[q[0] + u[:, 0], q[1] + u[:, 1], np.ones(9)] @ ways.T); eye.append(np.repeat(Y["A"]["C"][j][None], 9, 0))
        eye, way = np.concatenate(eye), np.concatenate(way); way /= np.linalg.norm(way, axis=1, keepdims=True); rods = Y["rods"]; free = Y["free"](eye, way, rods[:, :3].copy(), rods[:, 3:6].copy(), rods[:, 6].copy()).reshape(-1, 9).mean(1); lit, px, mod = R["lit"][pick], R["px"][pick], light_of(R["tau"][pick, 0], R["hit"][pick, 0]); o = [free.mean(), lit.mean(), mod.mean()]; thin = [(free[k].mean(), lit[k].mean()) for k in (mod < .4, (mod >= .4) & (mod < .8), mod >= .8)]
        say(f"{clock()} THE READING against {len(way):,} single lines through the rods, in {len(pick):,} blocks: open {pc(o[0])}%, the pictures' light says {pc(o[1])}%, sky_of's pixels {pc(px.mean())}%, the cells' own light {pc(o[2])}%; where the cells stop much, some, little: " + ", ".join(f"{pc(a)} / {pc(b)}" for a, b in thin))
        assert abs(o[1] - o[0]) < .02 and all(abs(a - b) < .035 for a, b in thin) and abs(o[2] - o[0]) < .025 and px.mean() < o[0] - .2, (o, thin)
        # AND WITH ITS PARTS TAKEN AWAY, on a dozen pictures: the camera's curve left on, and the sky's colour not followed in between the twigs
        few_ = list(range(0, len(Y["cams"]), len(Y["cams"]) // 8)); say_ = {}; B = SM.blocks_of(Y["lens"], 8); at = B["at"].ravel(); inb = at >= 0; nb = np.maximum(np.bincount(at[inb], minlength=len(Y["A"]["gap_px"]) // len(Y["looks"])), 1)
        for nm, sh in (("as it is", {}), ("the curve left on", dict(curve=0)), ("the colour not followed", dict(grow=0))):
            t, p, a = [], [], []
            for i in few_:
                got, said, clear, im = Y["got"][i]
                if isinstance(got, str):
                    continue
                c, Q, _ = Y["cams"][i]; b = SM.look_at(im, Y["lens"], c, Q, Y["P"], Y["often"], dict(SM.LOOK), sh)[1]["blocks"]; up = SM.over_(B, Q, 25); t.append((np.bincount(at[inb], clear.ravel()[inb], len(nb)) / nb)[up]); p.append(b["lit"][up] / 250); a.append(b["ask"][up] == 0)
            t, p, a = map(np.concatenate, (t, p, a)); say_[nm] = (float((p - t)[a].mean()), float(a.mean()), float(t.mean() - t[a].mean()))
        say(f"{clock()} its parts, on {len(few_)} pictures (too much sky by, points; asked; the asked blocks darker than all by): " + "; ".join(f"{k} {100 * v[0]:+.1f}, {pc(v[1], 0)}%, {100 * v[2]:+.1f}" for k, v in say_.items())); assert abs(say_["as it is"][0]) < .015 and say_["the curve left on"][0] > .05 and say_["as it is"][1] > .85 and say_["the colour not followed"][1] < .7 and say_["the colour not followed"][2] < -.05, say_
        # snow on the limbs before a blue sky, which by its blue alone would be nearly sky
        t, p = [], []
        for i in range(0, 12, 3):
            c, Q, _ = Y["cams"][i]; im, clear = shoot(rods, c, Q, 600., 960, 540, np.random.default_rng(i), Y["draw"], "clear", "snow"); b = SM.look_at(im, Y["lens"], c, Q, Y["P"], Y["often"], dict(SM.LOOK))[1].get("blocks")
            if b:
                up = SM.over_(B, Q, 25) & (b["ask"] == 0); t.append((np.bincount(at[inb], clear.ravel()[inb], len(nb)) / nb)[up]); p.append(b["lit"][up] / 250)
        t, p = np.concatenate(t), np.concatenate(p); k = (t > .1) & (t < .9); dense = math.log(p[k].mean()) / math.log(t[k].mean()); say(f"{clock()} limbs white with snow before a blue sky read {dense:.2f} times as dense as they are ({len(t):,} blocks asked)"); assert .5 < dense < 1.2 and k.sum() > 200, (dense, k.sum())
        # ---- (1) THE TRUE CELLS, end to end from the files; (2) every cell twice as dense beside them
        P = patches(R, L, G, zone, fold, K, 7.5); o = one(P, 0, K); lines = []; words = _on_disk(d, Y, [("true", true), ("twice", _light(2 * Y["lidar"], 2 * Y["walks"]))], zone, fold); O = judge(*words, twin_map=f"{d}/map.json", K=dict(draws=150), say=lines.append); [say("    " + x) for x in lines]; w, t2 = O["whole"]["true"]["lit"], O["whole"]["twice"]["lit"]
        assert abs(float(w["bias"]["at"]) - float(o["bias"]["at"])) < 1e-3 and abs(float(w["bias"]["at"])) < .02 and w["follows"] > .85 and w["err"][0] < .03 and w["bias"]["lo"] < .01 and w["bias"]["hi"] > -.01, ("the true cells", w)
        assert t2["bias"]["hi"] < -.04 and all(O["beside"][m]["says"].startswith("FARTHER") and O["beside"][m]["right"]["hi"] < .25 and .3 < O["beside"][m]["crossed"] < .95 for m in ("twice", LIDAR)), O["beside"]
        for f in ("the locked walk", "the second capture"):
            q, z = (O["power"][m][f]["by balance"] for m in ("twice", "true")); assert .43 < q["power"][0] < .57 and .35 < q["power"][1] < .65 and .88 < z["power"][0] < 1.12 and z["lo"][1] < 1.03 and z["hi"][1] > .97, (f, q, z)
        assert O["power"]["twice"]["says"][0] == "TOO DENSE" and O["power"]["true"]["says"] == ["not told to be off"] * 2 and abs(best(np.abs(LOG_A[:, None]) + np.abs(LOG_A[None])) @ [1, 1]) < 1e-9, O["power"]["twice"]["says"]
        j = [v for a, v in O["power"]["twice"]["judged"].items()]; assert len(j) == 4 and all(v["after"] < .5 * v["before"] and abs(v["bias_after"]) < .03 for v in j) and all(O["power"]["twice"]["same"]), j
        assert all(len(x) < 890 for x in lines), max(map(len, lines))
        q, z = (O["tables"]["true"][a] for a in ("by whose plant it is", "by its leaves, by the map's own rule")); assert z["broadleaf"]["n"] > 100 and z["the same in leaf (evergreen, or not told)"]["n"] > 50 and abs(z["broadleaf"]["pic"] - q["the lidar's alone"]["pic"]) < .06, z
        # the other way about: the true cells beside the twice as dense are the NEARER; and one tenth denser is not told apart from them
        mu2, kd = lay_out([("twice", _light(2 * Y["lidar"], 2 * Y["walks"])), ("true", true), ("a tenth", _light(1.1 * Y["lidar"], 1.1 * Y["walks"]))], G)[1:]; Q = patches(trace(L, G, mu2, kd, K), L, G, zone, fold, K, 7.5); a, b = beside(Q, 1, K), beside(Q, 2, K, base=1); assert a["says"].startswith("NEARER") and "NOT TOLD APART" in b["says"], (a["says"], b["says"])
        # ---- (3) A PHANTOM CROWN in the clearest air there is, and a crown that is missing: each on its own side
        lone, hole = Y["lidar"].copy(), Y["lidar"].copy(); full = (Y["lidar"] + Y["walks"]).sum(2); from_ = np.stack([L["C"][:, 0], L["C"][:, 1]], 1); best_ = min(((full[max(0, r - 5):r + 6, max(0, q - 5):q + 6] > 0).mean() + .3 * (fold[r, q] == 3) + .02 * np.linalg.norm(from_ - [G["east"][q], G["north"][r]], axis=1).min(), r, q) for r in range(8, G["h"] - 8, 3) for q in range(8, G["w"] - 8, 3)); r, q = best_[1:]; near = np.hypot(np.arange(G["w"])[None] - q, np.arange(G["h"])[:, None] - r) < 6; lone[near, 6:12] = np.maximum(lone[near, 6:12], .5)
        tree = int(np.argmax([(np.hypot(e - (M[:3, :3] @ t[:3] + M[:3, 3])[0], n - (M[:3, :3] @ t[:3] + M[:3, 3])[1]) < 1.5)[fold != 3].sum() * (int(t[7]) % 3 != 1) * t[4] for t in rods[(rods[:, 6] > .1) & (rods[:, 7] < 100)]])); t = rods[(rods[:, 6] > .1) & (rods[:, 7] == tree)][0]; at_ = M[:3, :3] @ t[:3] + M[:3, 3]; gone = np.hypot(e - at_[0], n - at_[1]) < 5; hole[gone] = 0; sh = {}
        for nm, lid in (("true", Y["lidar"]), ("phantom", lone), ("missing", hole)):
            Q = patches(trace(L, G, *lots(lid, Y["walks"] * (1 if nm != "missing" else ~gone[..., None])), K, tall=R["tall"]), L, G, zone, fold, K, 7.5); sh[nm] = [float(x.mean()) for x in shades(Q, 0, K)] + [float((Q["light"][:, 0] - Q["pic"]).mean())]
        say(f"{clock()} (3) phantom shade / missing shade, % of the patches: the true cells {pc(sh['true'][0], 2)} / {pc(sh['true'][1], 2)}, a crown where there is none {pc(sh['phantom'][0], 2)} / {pc(sh['phantom'][1], 2)}, a crown taken away {pc(sh['missing'][0], 2)} / {pc(sh['missing'][1], 2)}")
        assert sh["phantom"][0] > sh["true"][0] + .004 and abs(sh["phantom"][1] - sh["true"][1]) < .002 and sh["missing"][1] > sh["true"][1] + .004 and abs(sh["missing"][0] - sh["true"][0]) < .002 and sh["phantom"][2] < sh["true"][2] < sh["missing"][2], sh
        # ---- (3b) CROWNS OUT OF THEIR PLACE. Each patch by itself is then best served by crowns too thin; that must not be told as a better map, nor as crowns too dense; and what puts them back, or takes a phantom away, must be
        far_ = rods.copy(); [far_.__setitem__((rods[:, 7] == t, j), rods[rods[:, 7] == t, j] + 1.4 * v) for t in range(16) for a_ in [t * 2.4] for j, v in ((0, math.cos(a_)), (3, math.cos(a_)), (2, math.sin(a_)), (5, math.sin(a_)))]; own = far_[:, 7] % 3 == 1; inn = far_[:, 7] < 100; a, b = cells_of(far_[inn & ~own], M, G), cells_of(far_[inn & own], M, G)
        mu3, kd = lay_out([("out", _light(a, b)), ("halved", _light(.5 * a, .5 * b)), ("true", true), ("phantom", _light(lone, Y["walks"]))], G)[1:]; X = trace(L, G, mu3, kd, K, tall=R["tall"]); Q, W = (patches(X, L, G, zone, fold, K, q) for q in (7.5, 30.)); h, r_, u = beside(Q, 1, K, wide=W), beside(Q, 2, K, wide=W), beside(Q, 2, K, base=3, wide=W); F, _ = fitters(table(X, Q, 0), Q, 0, K); w = {f: 2 ** float(v(np.ones(len(Q["pic"])))[0]) for f, v in F.items()}
        say(f"{clock()} (3b) every crown 5 ft out of its place: halved as well, {three(h['right'], d=0)}% of the light so moved goes the pictures' way, its light as a whole {100 * float(h['whole']['at']):+.1f} points farther off: {h['says'][:15]}; put back {three(r_['right'], d=0)}%: {r_['says'][:6]}; one phantom crown taken away {three(u['right'], d=0)}% (one tile's word: {u['says'][:14].lower()}). The power for the lidar's plant (1 is right): by the plant about each patch {w['by balance']:.2f}, by the plant in it {w['where it stands']:.2f}, by least error {w['by error']:.2f}, all plant alike {w['all alike']:.2f}")
        assert not h["says"].startswith("NEARER") and h["whole"]["at"] > .03 and r_["says"].startswith("NEARER") and not u["says"].startswith("FARTHER") and h["right"]["at"] < .75 < .85 < min(r_["right"]["at"], u["right"]["at"]) and w["where it stands"] < w["by balance"] - .08 and w["by error"] < .92 and .8 < w["by balance"] and .8 < w["all alike"] < 1.25, (h["says"], r_["says"], u["says"], w)
        # ---- (3b2) HOW DENSE THE WALKS' OWN PLANT IS: found, whatever the map gives it, and apart where the twin saw plant and where it saw air
        ghost = (lone > 0) & (Y["lidar"] == 0) & (Y["walks"] == 0); fill = (Y["walks"] + np.where(ghost, .8, 0)).astype(np.float32); word = np.where(ghost, 3, np.where(Y["walks"] > 0, 1, 0)).astype(np.uint8).ravel(); lines = []; q = density(L, G, zone, fold, _light(Y["lidar"], 2.3 * fill), fill.ravel(), word, dict(K, draws=40), say=lines.append); [say("    " + x) for x in lines]; z = density(L, G, zone, fold, _light(Y["lidar"], .4 * Y["walks"]), Y["walks"].astype(np.float32).ravel(), None, dict(K, draws=10), say=lambda s: None, tell=False); a = [v[0] for v in z["one"]["1.0"].values()]
        say(f"{clock()} (3b2) the density of the walks' own plant, 1 in truth: " + ", ".join(f"{x:.2f}" for x in a) + " with none of it false; with a phantom crown, where the twin saw plant and air: " + ", ".join(f"{b[0]:.2f} and {b[1]:.2f}" for b in q["by the twin's word"].values())); assert all(.8 < x < 1.25 for x in a) and all(.7 < b[0] < 1.3 and b[1] < .2 for b in q["by the twin's word"].values()), (a, q)
        # ---- (3c) WHAT IS BUILT is in no patch: a wall drawn in open air, and a house the twin knows and no map has, are said by themselves
        shed = true["bare"].reshape(G["h"], G["w"], -1).copy(); solid = np.zeros(shed.shape, bool); solid[near, 2:12] = True; shed[solid] = 4.6; mad = dict(true, bare=shed.ravel(), kind=np.where(solid, BUILT, true["kind"].reshape(shed.shape)).ravel().astype(np.uint8)); w2 = _on_disk(f"{d}/b", Y, [("true", true), ("shed", mad)], zone, fold); at_ = M[:3, :3] @ rods[0, :3] + M[:3, 3]; house = np.zeros(shed.shape, np.uint8); house[(np.abs(e - at_[0]) < 2) & (np.abs(n - at_[1]) < 2), :9] = 2
        O = judge(*w2, twin_map=f"{d}/map.json", K=dict(draws=30), say=lambda s: None); house.tofile(f"{d}/b/ev/ev-verdict.u8"); lines = []; O2 = judge(*w2, twin_map=f"{d}/map.json", K=dict(draws=30), say=lines.append); x, y = O["built_by"]["shed and not true"], O2["lines"]["built"] - O["lines"]["built"]; say(f"{clock()} (3c) a shed drawn in open air: {x['lines']:,} lines meet it, the pictures show {pc(x['sky'], 0)}% sky along them; a house only the twin knows sets {y:,} lines more apart")
        g4 = crossed(L, G, R, R["ask"] == 0, K); X = trace(L, G, np.ascontiguousarray(np.stack([g4 == 0, g4 == 0], 1).astype(np.float32)), np.ones((len(g4), 2), np.uint8), K, tall=R["tall"]); g4 = g4.reshape(G["h"], G["w"], -1); assert g4[1:4, :, 1:3].mean() < .05 and .3 < g4[20:80, 20:80, 6:14].mean() and X["tau"][X["ask"] == 0].max() < 1e-3, (g4[1:4, :, 1:3].mean(), g4[20:80, 20:80, 6:14].mean())      # (no line asked meets a cell that was not marked; what lies low by the edge is met by none)
        assert x["lines"] > 300 and x["sky"] > .8 and O["beside"]["shed"]["built"] == [True, False] and O["beside"]["shed"]["n"] == 0 and abs(float(O["whole"]["shed"]["lit"]["bias"]["at"])) < .02 and any("BUT WITH SOMETHING BUILT" in q and "beside it:" in q for q in lines) and y > 300, (x, y, O["beside"]["shed"])
        # ---- (3d) HOW OFTEN THE BOUNDS HOLD where a few tiles have most of the shade
        q = np.random.default_rng(6); hold = np.zeros(2)
        for j in range(160):
            m = np.r_[q.integers(60, 160, 4), q.integers(5, 40, 12)]; z = np.repeat(np.arange(16), m); st = q.integers(0, 30, len(z)); v = q.normal(size=16)[z] + .4 * q.normal(size=30)[st] + q.normal(size=len(z)); F = dict(stretch=st, zone=z, shade=np.full((len(z), 1, 2), .2)); f = lambda w: np.sum(w * v) / w.sum(); a, b = bound(f, F, K, n=100), CO.sure(f, st, z, n=100); hold += [a["lo"] <= 0 <= a["hi"], b["lo"] <= 0 <= b["hi"]]  # noqa: B023
        say(f"{clock()} (3d) the bounds, few tiles and unlike: they hold {100 * hold[0] / 160:.0f} times in 100 ({100 * hold[1] / 160:.0f} not widened)"); assert hold[0] >= .92 * 160 > hold[1], hold
        # ---- (3e) nearer patch by patch and farther as a whole is told as neither: phantoms taken away that stood in for as much that is missing; and the other way about
        z = np.repeat(np.arange(24), 40); u = np.arange(960) % 10; pic = np.where((u >= 3) & (u < 6), .6, 1.); was = np.where(u < 3, .6, 1.); F = dict(pic=pic, light=np.stack([was, np.ones(960)], 1), stretch=np.arange(960) % 40, zone=z, shade=np.full((960, 2, 2), .2)); a, b = beside(F, 1, K)["says"], beside(dict(F, light=F["light"][:, ::-1]), 1, K)["says"]; assert a.startswith("DIVIDED: nearer") and b.startswith("DIVIDED: farther"), (a, b)
        # ---- (4) THE CAMERAS a degree and a foot out: the averages hardly move, the patches do
        off = dict(L, C=L["C"] + g.normal(size=L["C"].shape) * .3 / math.sqrt(3), R=np.array([SM._lean(g, 1 / math.sqrt(3)) @ r for r in L["R"]])); Q = patches(trace(off, G, *lots(Y["lidar"], Y["walks"]), K, tall=R["tall"]), off, G, zone, fold, K, 7.5); z = one(Q, 0, K); say(f"{clock()} (4) the cameras a degree and a foot out: too light by {three(z['bias'])} where it was {three(o['bias'])}; error a patch {pc(z['err'][0])} / {pc(z['err'][1])} where it was {pc(o['err'][0])} / {pc(o['err'][1])}"); assert abs(float(z["bias"]["at"]) - float(o["bias"]["at"])) < .015 and z["mean_err"] > 1.15 * o["mean_err"], (z, o)
        # ---- (5) LINES THAT LEAVE LOW are dropped: what stands past the edge is in the picture and in no cell
        X = trace(L, G, *lots(Y["lidar"], Y["walks"]), K, tall=1e9); T = light_of(X["tau"][:, 0], X["hit"][:, 0]); k = X["ask"] == 0; C = L["C"][X["fr"]]; el, az = np.radians(X["el"]), np.radians(X["az"]); te = np.minimum(np.where(np.sin(az) > 0, G["east"][-1] + .25 - C[:, 0], C[:, 0] - G["east"][0] + .25) / np.maximum(1e-9, np.abs(np.sin(az) * np.cos(el))), np.where(np.cos(az) > 0, G["north"][0] + .25 - C[:, 1], C[:, 1] - G["north"][-1] + .25) / np.maximum(1e-9, np.abs(np.cos(az) * np.cos(el)))); leaves = C[:, 2] + te * np.sin(el) - GROUND; low, among = leaves < R["tall"], leaves < TALL * BIG - 2
        a, b, c = (float((T - X["lit"])[k & q].mean()) for q in (among, low, ~low)); say(f"{clock()} (5) lines that would leave under {R['tall'] * FT:.0f} ft: {int(low.sum()):,}, dropped {R['low']:,}; along them the cells are {100 * b:+.1f} points too light ({100 * a:+.1f} along those that pass among the crowns past the edge), along the rest {100 * c:+.1f}"); assert R["low"] > 500 and abs(R["low"] - int(low.sum())) < .01 * R["low"] and a > c + .03 and b > c + .01, (R["low"], int(low.sum()), a, b, c)
        # ---- THE LOCK BOX: a crown altered only there changes next to nothing, and the box opened has more
        alt = Y["lidar"].copy(); alt[fold == 3] *= 4; u = patches(R, L, G, zone, fold, K, 7.5, lockbox="only"); v = patches(R, L, G, zone, fold, K, 7.5, lockbox=True); assert len(u["pic"]) + len(P["pic"]) == len(v["pic"]) and len(u["pic"]) > 20, "the box alone and the rest are all of it"; a, b = (patches(trace(L, G, *lots(alt, Y["walks"]), K, tall=R["tall"]), L, G, zone, fold, K, 7.5, lockbox=q) for q in (False, True)); z = [float((q["light"][:, 0] - q["pic"]).mean()) for q in (a, b)]; say(f"{clock()} the lock box: its crowns four times as dense move what is printed from {100 * float(o['bias']['at']):+.1f} to {100 * z[0]:+.1f}, with the box open to {100 * z[1]:+.1f}; {P['counts']['locked']:,} patches in it"); assert abs(z[0] - float(o["bias"]["at"])) < .4 * abs(z[1] - float(o["bias"]["at"])) and P["counts"]["locked"] > 100, z
        # ---- pictures laid somewhere else: it says so
        X = M.copy(); X[:2, 3] += [9., -7.]; json.dump(dict(M=X.ravel().tolist(), ok=True), open(f"{d}/map4.json", "w")); lines = []; O = judge(words[0], words[1], "-", f"{d}/o4.json", words[4][:1], twin_map=f"{d}/map4.json", K=dict(draws=30), say=lines.append); assert O.get("astray") and any("MIND: WHERE" in x for x in lines), O["whole"]["true"]["lit"]["together"]
        # ---- refused: frames made before there were blocks; evidence made with the twin placed otherwise; a placing that does not trust itself
        np.savez(f"{d}/old.npz", **{a: v for a, v in Y["A"].items() if not a.startswith("gap_")}); X = M.copy(); X[0, 3] += .4; json.dump(dict(M=X.ravel().tolist(), ok=True), open(f"{d}/map2.json", "w")); json.dump(dict(M=M.ravel().tolist(), ok=False), open(f"{d}/map3.json", "w"))
        for f, m in ((f"{d}/old.npz", "map"), (words[0], "map2"), (words[0], "map3")):
            try:
                judge(f, *words[1:], twin_map=f"{d}/{m}.json", say=lambda s: None)
            except SystemExit:
                continue
            raise AssertionError(f"not refused: {m}")
        # ---- THE WALKS' OWN PHOTOS: a walk as a phone sends it, through sky_open.gather; read as the drawing says; and the powers fitted on them
        raw, clear = _walk_on_disk(d, Y, np.random.default_rng(9)); lines = []; got = photos(f"{d}/ph.npz", words[1], [(raw, raw)], say=lines.append); [say("    " + x) for x in lines]; t, p = [], []
        for q in got:
            c = clear[tuple(np.round(q["C"] - [0, 0, 0], 2))] if tuple(np.round(q["C"], 2)) in clear else clear[min(clear, key=lambda v: np.linalg.norm(np.array(v) - q["C"]))]; side = round(480 / q["B"]["shape"][1]); ny, nx = q["B"]["shape"]; t.append(c[:ny * side, :nx * side].reshape(ny, side, nx, side).mean((1, 3)).ravel()[q["blocks"]["ask"] == 0]); p.append(q["blocks"]["lit"][q["blocks"]["ask"] == 0] / 250)
        t, p = np.concatenate(t), np.concatenate(p); say(f"{clock()} the photos of a walk: {len(got)} read, open {pc(t.mean())}%, by their light {pc(p.mean())}%"); assert len(got) >= 20 and abs(t.mean() - p.mean()) < .02, (len(got), t.mean(), p.mean())
        lines = []; O = judge(*words, twin_map=f"{d}/map.json", tune=f"{d}/ph.npz", K=dict(draws=60, size=10.), say=lines.append); q = O["power"]["twice"]; z = O["tune"]["true"]; assert abs(float(z["bias"]["at"])) < .03 and z["follows"] > .8, z; assert abs(q["the walks' photos"]["by balance"]["power"][0] - .5) < .1 and any("every picture of the judge" in a and v["after"] < .5 * v["before"] for a, v in q["judged"].items()) and all(len(x) < 890 for x in lines), q; [say("    " + x) for x in lines if "OWN PHOTOS" in x or ("twice" in x and "Fitted on" in x)]
        say(f"tune_gap: ok ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- called by hand or by a workflow

USAGE = "tune_gap: judge <skyframes.npz | photos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--map ...] [--twin-map <json>] [--tune <photos.npz>] [--lockbox | --lockbox-only] [--anyway] [--<knob> <v>] | photos <out.npz> <grid dir> --walk <raw> <photos> [--walk ...] | --selftest"


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    rest, maps, walks, K, kv, i = [], [], [], {}, {}, 1
    while i < len(a):
        if a[i] in ("--map", "--walk") and i + 2 < len(a):
            (maps if a[i] == "--map" else walks).append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--lockbox", "--anyway"):
            kv[a[i][2:]] = True; i += 1
        elif a[i] == "--lockbox-only":                            # (the one opening: nothing but fold 3)
            kv["lockbox"] = "only"; i += 1
        elif a[i] in ("--twin-map", "--tune") and i + 1 < len(a):
            kv[a[i][2:].replace("-", "_")] = a[i + 1]; i += 2
        elif a[i].startswith("--") and a[i][2:] in KNOBS and i + 1 < len(a):
            K[a[i][2:]] = type(KNOBS[a[i][2:]])(float(a[i + 1])); i += 2
        elif a[i].startswith("--"):
            print(f"not a word this knows: {a[i]}\n{USAGE}"); sys.exit(1)
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["judge"] and len(rest) == 4 and maps:
        O = judge(*rest, maps, K=K, **kv); sys.exit(0 if O["ok"] else 1)
    if a[:1] == ["dense"] and len(rest) == 5:
        O = dense(*rest, twin_map=kv.get("twin_map"), K=K, lockbox=kv.get("lockbox", False), anyway=kv.get("anyway", False)); sys.exit(0 if O["all"].get("ok") else 1)
    if a[:1] == ["photos"] and len(rest) == 2 and walks:
        sys.exit(0 if photos(*rest, walks, jobs=int(K.get("jobs", KNOBS["jobs"]))) else 1)
    print(USAGE); sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
