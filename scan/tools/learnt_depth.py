"""
HOW FAR DO A WALK'S WALLS STAND, BY A TAUGHT NET THAT SEES FOUR OF ITS PHOTOS AND THEIR CAMERAS AT ONCE? THE TRIAL'S OWN DEPTH (core session, 2027-01-01; docs/TWIN-TUNING.md 6.118 (5); bench task `edges`, the words marks=yes learnt=yes). No map reads it.

    python -I scan/tools/learnt_depth.py run <out folder> --walk <raw walk dir> <photos dir> <grids dir> --weights <da3-base.safetensors> [--jobs n]
    python -I scan/tools/learnt_depth.py run <out folder> --walk .. .. .. --dry phone | <folder of key-*.mtrue>      the phone's own filled depth, or a made-up truth, in the net's place: all the rest, without weights
    python -I scan/tools/learnt_depth.py run <out folder> ... --five   docs/TWIN-TUNING.md 6.119 (6): one of the five older walks. Only photos within 20 s of a cell may bear it out, for the net and its rivals alike, so .mdepth, .msheet, .mone, .mstretch and the marks' rows are of such cells; of the early stop the seconds a window alone; what each rule left is kept and not printed
    python -I scan/tools/learnt_depth.py --sum <weights>               is it the very file? Asked before a photo is fetched
    python -I scan/tools/learnt_depth.py --selftest [weights]          G0: true depth in, true depth out, and four ways of writing it wrong that must fail; with the weights also the nine looks, and GO or not (leaves 3 if not)
    python -I scan/tools/learnt_depth.py --selftest <weights> --others n      the same looks of OTHER seeds, for work on the tool: never G0

WHAT IT DOES. Windows of 4 photos, a new one begun every second photo (wall_marks.windows4). The net paints each photo's depth; the marks the walk's photos share (wall_marks.py, no depth in them) give each window ONE number, its
scale, by one half of the marks; a cell is TRUSTED where a window that shares no photo and no mark with its own has it at the same place. Three rivals go the same way from the same marks: an upright sheet a window,
one distance a window, one stretch a photo of the phone's depth. No scale comes from the phone's depth, the lidar or the twin; the lidar is not read here at all. No number of KNOBS moves after the run.

WHAT IT WRITES, private, one folder:
  key-NNNN.mdepth              the trusted net depth; .msheet, .mone, .mstretch: the rivals'. Told only: .mall, the net's before the rule of trust, wherever a window has a scale; .mnear, the net's where photos taken within 20 s of it alone bear it out. Each as the phone's grids are:
                               two u2 (72, 128), then 72 x 128 u2, little-endian, MILLIMETRES ALONG THE SIGHT LINE at each cell's middle as the bent lens has it, 0: not trusted, or none. A photo in no window has no file
  learnt.json                  every window: its number, its half, its photos (rows by time; `photos` names them), its scale, the scale the net's own guess of the cameras asks (`alone`, told only), the marks used, why it is silent, its seconds; the totals rule by rule; the sum of the weights and the commit
  learnt-left.npz              for K3, which is asked window by window and so cannot be read out of the grids (there two windows are one): every told mark a window was NOT given, and what that window has at its cell
Stopped early it writes learnt.json alone and leaves 4. Feet inside, metres to the net, millimetres on the files. The log holds counts, shares, seconds and inches alone.
"""
import json
import math
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wall_marks as WM  # noqa: E402  (it says one thread a process before numpy is read)

import numpy as np  # noqa: E402
from numba import njit  # noqa: E402

FT, NX, NY, M = WM.FT, WM.NX, WM.NY, .3048
KNOBS = dict(                                       # docs/TWIN-TUNING.md 6.118 (5); windows, and the marks and photos a scale wants: WM.COULD, as step 0 had them
    size=(294, 644), wide=288,                      # px the net is given; px wide a photo 640 tall must be (2% to spare)
    astray=.35, half=.5, off=.10,                   # a mark so far off the scale is left out; so many of them, or the rest farther off than this at 80: the window is silent
    like=.05,                                       # 2. the 3 x 3 px round a cell lie within this of each other
    agree=(.04, .5), past=2.,                       # 3. the witness has it within this share of its distance or so many ft, whichever is larger; one that sees past it by over twice that speaks against
    close=False,                                    # --five (6.119 (6)): only a witness photo taken within `near` s counts
    near=20.,                                       # else told only, in no rule: a witness photo taken within so many s. (K2 sets looks of 10 s beside each other, 40 s apart or more: their photos are never under 20 s apart, so such a witness is never the other look)
    building=1, reach=30.,                          # 4. the name; ft
    sheet=(400, 2., .5),                            # the upright sheet: draws of two marks, ft apart at least, ft off it a mark may stand
    need=WM.KNOBS["need"],                          # one stretch a photo wants so many marks
    early=dict(windows=80, seconds=30., share=.4, wall=200))      # the early stop: after so many windows; s a window; the share of those that see a wall (so many cells of a photo named a building) that must have a scale
WAYS = dict(net="mdepth", sheet="msheet", one="mone", stretch="mstretch")
SAID = dict(net="the net", sheet="an upright sheet a window", one="one distance a window", stretch="one stretch a photo of the phone's depth")
WHY = ("few marks", "marks in one photo", "marks astray", "marks apart", "another shape", "failed")      # why a window is silent; the last two: it is not written at all
say, _G = WM.say, {}
pc, r1, cuts = WM.pc, WM.r1, WM.cuts


# ---------------------------------------------------------------- a photo, the net's picture of it, and its cells

CELLS = np.stack(np.meshgrid((np.arange(NX) + .5) / NX, (np.arange(NY) + .5) / NY), -1).reshape(-1, 2)


def sight(uv, L):
    """px of a photo 640 tall -> where the camera looks there, one foot ahead (its own axes, the bend taken out), and how long that is"""
    d = WM.rays(np.asarray(uv, float), np.broadcast_to(L, (len(uv), 5))); return d / d[:, 2:], 1 / d[:, 2]


def cells_of(L, wide):
    """A photo's 72 x 128 cells, by the bent lens with its real middle -> sight"""
    return sight(CELLS * [wide, WM.KNOBS["tall"]], L)


def in_net(d, L, wide):
    """A way a camera looks (one foot ahead) -> the place in the net's picture of it, px whose middles are whole numbers"""
    W, H = KNOBS["size"]; return (d[..., 0] * L[0] + L[2]) * W / wide - .5, (d[..., 1] * L[1] + L[3]) * H / WM.KNOBS["tall"] - .5


def from_net(u, v, L, wide):
    """The other way round"""
    W, H = KNOBS["size"]; return ((u + .5) * wide / W - L[2]) / L[0], ((v + .5) * WM.KNOBS["tall"] / H - L[3]) / L[1]


def picture(im, L, wide):
    """A photo (file, or a picture 640 tall) -> 644 x 294 red green blue as a straight lens with the same middle has it; or None"""
    import cv2
    im = cv2.imread(im, cv2.IMREAD_COLOR) if isinstance(im, str) else im
    if im is None:
        return None
    T = WM.KNOBS["tall"]; im = im[..., ::-1] if im.ndim == 3 else np.repeat(im[..., None], 3, 2); im = np.ascontiguousarray(im); im = cv2.resize(im, (int(wide), T), interpolation=cv2.INTER_AREA) if im.shape[:2] != (T, wide) else im
    x, y = np.meshgrid((np.arange(wide) + .5 - L[2]) / L[0], (np.arange(T) + .5 - L[3]) / L[1]); q = 1 + L[4] * (x * x + y * y); im = cv2.remap(im, (x * q * L[0] + L[2] - .5).astype(np.float32), (y * q * L[1] + L[3] - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.resize(im, KNOBS["size"])


def nine(f, u, v):
    """f: the net's px -> how far ahead. The middle of the 3 x 3 px round a place, and how far apart they lie, a share of it"""
    u, v = np.floor(u + .5), np.floor(v + .5); z = np.stack([f(u + a, v + b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    with np.errstate(all="ignore"):
        m = np.median(z, 0); return m, (z.max(0) - z.min(0)) / m


def painted(Z):
    """The net's picture of how far ahead each px stands, to be asked by nine()"""
    h, w = Z.shape; return lambda u, v: Z[np.clip(v, 0, h - 1).astype(int), np.clip(u, 0, w - 1).astype(int)].astype(float)


def from_grid(G, L, wide):
    """A grid of ft along the sight lines -> the picture the net would have painted of it, the nearest cell's word for each px (nan: none)"""
    W, H = KNOBS["size"]; x, y = from_net(*np.meshgrid(np.arange(W), np.arange(H)), L, wide); q = 1 + L[4] * (x * x + y * y); i, j = ((x * q * L[0] + L[2]) / wide * NX).astype(int), ((y * q * L[1] + L[3]) / WM.KNOBS["tall"] * NY).astype(int); g = np.asarray(G, float).reshape(NY, NX)[np.clip(j, 0, NY - 1), np.clip(i, 0, NX - 1)]; return np.where(g > 0, g, np.nan) / np.sqrt(1 + x * x + y * y)


# ---------------------------------------------------------------- one window: its scale, and the same for the rivals

def scale(L, own=False):
    """L: for each photo log(a mark's distance over the depth under it) -> (one number for the window (log), why not). own: each photo has had its own number taken out already"""
    K, C = KNOBS, WM.COULD; L = [np.where(np.isfinite(v), v, np.inf) for v in L]; n = sum(map(len, L))
    if n < C["marks"]:
        return math.nan, WHY[0]
    if sum(len(v) > 0 for v in L) < C["photos"]:
        return math.nan, WHY[1]
    L = np.concatenate(L); k = 0. if own else float(np.median(L))
    if not np.isfinite(k):
        return math.nan, WHY[2]
    off = np.expm1(np.abs(L - k)); far = off > K["astray"]      # (a window's mirror puts marks truly behind the wall: they are left out before the rest are asked how well they agree)
    return (math.nan, WHY[2]) if far.mean() >= K["half"] else (math.nan, WHY[3]) if np.percentile(off[~far], 80) > K["off"] else (k, "")


def upright(X, seed):
    """Marks (n, 3) -> the upright sheet most of them stand on: its line on the ground (which way it faces, how far from 0), or None"""
    n, apart, near = KNOBS["sheet"]; r = np.random.default_rng(seed); X = X[:, :2]; best = (0, None)
    for a, b in r.integers(len(X), size=(n, 2)) if len(X) else ():
        t = X[b] - X[a]; l = math.hypot(*t)
        if l >= apart:
            N = np.array([-t[1], t[0]]) / l; c = int((np.abs((X - X[a]) @ N) < near).sum()); best = (c, (N, float(X[a] @ N))) if c > best[0] else best
    return best[1]


def given(i, h):
    """The told marks of photo i in half h (0 or 1; WM.scaled's way: window half 0 takes the marks marked True) -> their px and how far"""
    m = _G["by"].get(i)
    if m is None:
        return np.zeros((0, 2)), np.zeros(0)
    k = np.isfinite(m["far"]) & (m["half"] == (h == 0)); return m["uv"][k], m["far"][k]


def window(w, I, h, Z):
    """One window's answers. Z: how far ahead each px stands, ft by the phone's own path, a photo each (None: the net was not run) -> by way: (its scale or why not, ft along the sight line at every cell with the scale on it (nan: the 3 x 3 px differ), the same before that is asked (the net alone))"""
    S = _G["S"]; G = [given(i, h) for i in I]; look = [cells_of(S["L"][i], S["wide"][i]) for i in I]; out = {}; n = NX * NY; ms = [sight(uv, S["L"][i]) for (uv, _), i in zip(G, I)]
    def asked(way, f):      # f: photo -> what gives z at the net's px  # noqa: E306
        L = []
        for e, i in enumerate(I):
            d, s = ms[e]; z = nine(f(e), *in_net(d, S["L"][i], S["wide"][i]))[0] * s if len(d) else np.zeros(0)
            with np.errstate(all="ignore"):
                L.append(np.log(G[e][1] / z))
        k, why = scale(L); V, A = np.full((2, len(I), n), np.nan, np.float32)
        if not why:
            for e, i in enumerate(I):
                d, s = look[e]; z, apart = nine(f(e), *in_net(d, S["L"][i], S["wide"][i])); A[e] = z * s * math.exp(k); V[e] = np.where(apart < KNOBS["like"], A[e], np.nan)
        out[way] = dict(k=k, why=why, V=V, A=A if way == "net" else None)
    if Z is not None:
        asked("net", lambda e: painted(Z[e]))
    # the sheet: through the same marks, set down by the phone's own cameras
    X = [S["C"][i] + (d / s[:, None] * far[:, None]) @ S["R"][i] for (d, s), (_, far), i in zip(ms, G, I)]; P = upright(np.concatenate(X), w)
    def plane(e):  # noqa: E306
        i = I[e]; a, N = P[1] - P[0] @ S["C"][i][:2], S["R"][i][:, :2] @ P[0]
        def f(u, v):  # noqa: E306
            x, y = from_net(u, v, S["L"][i], S["wide"][i])
            with np.errstate(all="ignore"):
                z = a / (x * N[0] + y * N[1] + N[2]); return np.where((z > 0) & (z < 2 * KNOBS["reach"]), z, np.nan)
        return f
    if P is None:
        out["sheet"] = dict(k=math.nan, why=scale([g[1] for g in G])[1] or WHY[2], V=np.full((len(I), n), np.nan, np.float32))
    else:
        asked("sheet", plane)
    # one distance; and one stretch a photo of the phone's own filled depth, a cell one number, so there is no 3 x 3 px to ask
    k, why = scale([np.log(far) for _, far in G]); out["one"] = dict(k=k, why=why, V=np.full((len(I), n), math.exp(k) if not why else np.nan, np.float32)); L, K = [], []; c = [cell_of(uv, S["wide"][i]) for (uv, _), i in zip(G, I)]
    for e, i in enumerate(I):
        sm = _G["sm"][i]; z = np.full(len(c[e]), np.nan) if sm is None else sm.ravel()[c[e]].astype(float)
        with np.errstate(all="ignore"):
            l = np.log(G[e][1] / np.where(z > 0, z, np.nan))
        l = l[np.isfinite(l)]; ok = len(l) >= KNOBS["need"]; K.append(float(np.median(l)) if ok else math.nan); L.append(l - K[-1] if ok else np.zeros(0))
    _, why = scale(L, own=True); out["stretch"] = dict(k=math.nan, why=why, V=np.stack([np.full(n, np.nan, np.float32) if why or not np.isfinite(q) else np.where(_G["sm"][i].ravel() > 0, _G["sm"][i].ravel() * math.exp(q), np.nan).astype(np.float32) for i, q in zip(I, K)])); return out, sum(len(g[1]) for g in G), sum(len(g[1]) > 0 for g in G)


def cell_of(uv, wide):
    """px -> which of the 72 x 128 cells, in one row (as wall_marks.speaks has it)"""
    return np.clip((uv[:, 1] / WM.KNOBS["tall"] * NY).astype(int), 0, NY - 1) * NX + np.clip((uv[:, 0] / wide * NX).astype(int), 0, NX - 1)


# ---------------------------------------------------------------- the rule of trust

@njit(cache=False)
def told(X, C, R, L, wide, V, yes, no, any_, agree, past):
    """Cells set down at X, each asked of one witness photo: what has it there, ft along its own sight line? (wall_marks.project and cell_of, a cell at a time.) Nearer than the cell by more than the spare is no "no": something may stand before it"""
    tall = 640.
    for n in range(len(X)):
        a, b, c = X[n, 0] - C[0], X[n, 1] - C[1], X[n, 2] - C[2]; z = R[2, 0] * a + R[2, 1] * b + R[2, 2] * c
        if z <= 1:
            continue
        x, y = (R[0, 0] * a + R[0, 1] * b + R[0, 2] * c) / z, (R[1, 0] * a + R[1, 1] * b + R[1, 2] * c) / z; q = 1 + L[4] * (x * x + y * y); u, v = L[2] + L[0] * x * q, L[3] + L[1] * y * q
        if u <= 0 or u >= wide or v <= 0 or v >= tall:
            continue
        o = V[min(int(v / tall * 128), 127) * 72 + min(int(u / wide * 72), 71)]
        if o != o:
            continue
        any_[n] += 1; far = math.sqrt(a * a + b * b + c * c); t = max(agree[0] * far, agree[1]); yes[n] += abs(o - far) <= t; no[n] += o > far + past * t


def borne(a):
    """One window by one way -> which of its cells are trusted (4, cells), which of those asked had a witness that has anything at all there, and, told only and of the net's alone, how many photos agree on each trusted cell, and which would be trusted by the photos taken within 20 s of this one alone. A witness: a photo of a window of the other half of the marks, with a scale of its own, in the same stretch of tracking, that shares no photo with this one"""
    way, w = a; S, W, half, D, K = (_G[k] for k in ("S", "W", "half", "D", "K")); I = W[w]; kept, seen, near = np.zeros((3, len(I), NX * NY), bool); many = np.zeros(near.shape, np.uint16); V = D[way][w]; back = lambda: (kept, seen, many, near) if way == "net" else (kept, seen)      # noqa: E731
    if V is None:
        return back()
    who = [(u, e, j) for u in range(len(W)) if half[u] != half[w] and D[way][u] is not None and S["part"][W[u][0]] == S["part"][I[0]] and not set(W[u].tolist()) & set(I.tolist()) for e, j in enumerate(W[u].tolist())]; J = np.array([j for *_, j in who], int)
    for e, i in enumerate(I):
        with np.errstate(all="ignore"):
            c = np.flatnonzero(_G["may"][i] & (V[e] < K["reach"]))
        if not len(c) or not who:
            continue
        d, s = cells_of(S["L"][i], S["wide"][i]); X = S["C"][i] + (d[c] / s[c, None] * V[e][c, None].astype(float)) @ S["R"][i]; mid = (X.min(0) + X.max(0)) / 2; wide = float(np.linalg.norm(X - mid, axis=1).max()); yes, no = np.zeros((2, 2, len(c)), np.int64); any_ = np.zeros(len(c), np.int64); late = (np.abs(S["t"][J] - S["t"][i]) >= K["near"]).astype(int)
        q = mid - S["C"][J]; r = np.maximum(np.linalg.norm(q, axis=1), 1e-9); out = (r > wide) & (np.arccos(np.clip((q * S["R"][J, 2]).sum(1) / r, -1, 1)) - np.arcsin(np.minimum(wide / r, 1)) > _G["open"][J])
        for (u, f, j), o, b in zip(who, out, late):
            if o or b and K["close"]:      # (o: none of them is in that photo: a ball round them all lies outside its cone of sight)
                continue
            told(X, S["C"][j], S["R"][j], S["L"][j], float(S["wide"][j]), D[way][u][f], yes[b], no[b], any_, K["agree"], K["past"])
        near[e, c] = (yes[0] >= 1) & (no[0] <= yes[0]); yes, no = yes.sum(0), no.sum(0); kept[e, c] = k = (yes >= 1) & (no <= yes); many[e, c] = np.where(k, yes, 0); seen[e, c] = any_ > 0
    return back()


def trusted(jobs=1):
    """Every window by every way -> {way: (which cells of each window are trusted, which were seen by a witness)}"""
    J = [(y, w) for y in _G["D"] for w in range(len(_G["W"]))]; told(np.zeros((0, 3)), np.zeros(3), np.eye(3), np.zeros(5), 1., np.zeros(0, np.float32), *np.zeros((3, 0), np.int64), KNOBS["agree"], KNOBS["past"])      # (made before the processes are, once)
    if jobs > 1:
        with mp.get_context("fork").Pool(jobs) as X:
            R = X.map(borne, J, chunksize=4)
    else:
        R = [borne(j) for j in J]
    n = len(_G["W"]); return {y: R[i * n:(i + 1) * n] for i, y in enumerate(_G["D"])}


# ---------------------------------------------------------------- a whole walk

def halves(S, by):
    """The windows and the half of the marks each takes: two the one, the next two the other; a mark's half is its whole real mark's (WM.whole), over every 20 s window it was mended in"""
    n = WM.whole(by); W = WM.windows4(S); return W, WM.scaled(W, by)[0], n


def all_of(S, by, names, sm, ahead, jobs=1, clock=lambda: "", say=say, early=True):
    """S: every photo and its camera; by: their told marks, their halves as halves() leaves them; names: a photo -> which cells are named a building under no sky (None: it has no names); sm: a photo -> its filled depth, ft (None); ahead: photos -> (how far ahead each px stands, ft by the phone's path but for the net's own size, its sureness, the unit the cameras were told in, the scale the net's own guess of them asks); an error: cannot be
    -> (what every photo's grids hold, ft; the numbers)"""
    K, C = KNOBS, WM.COULD; W, half, n = halves(S, by); may = [None if v is None else np.asarray(v, bool).ravel() for v in names]; T = WM.KNOBS["tall"]
    _G.update(S=S, by=by, W=W, half=half, K=K, sm=sm, may=[np.zeros(NX * NY, bool) if v is None else v for v in may], open=np.array([max(math.acos(d[2]) for d in WM.rays(np.array([[0., 0], [w, 0], [0, T], [w, T]]), np.broadcast_to(L, (4, 5)))) + 1e-6 for w, L in zip(S["wide"], S["L"])])); D = {y: [None] * len(W) for y in WAYS}; A = [None] * len(W); J = []; stop = None; told = [np.isfinite(by[i]["far"]).sum() if i in by else 0 for i in range(len(S["t"]))]; sure = [None] * len(W)
    say(f"{clock()} {n[0] + n[1]:,} real marks told, {n[0]:,} in one half and {n[1]:,} in the other, each whole; told marks a photo {cuts(told, d=0)} (20 / 50 / 80%). {len(W)} windows of {C['window']} photos begun every second one; {sum(v is None for v in may)} of {len(may)} photos have no names.")
    for w, I in enumerate(W):
        t = time.time(); h = int(half[w]); q = dict(window=w, half=h, photos=I.tolist(), scale=None, alone=None, unit=None, marks=0, why="", wall=bool(max((_G["may"][i].sum() for i in I)) >= K["early"]["wall"])); J.append(q); m = [given(i, h)[1] for i in I]; q["marks"], q["marked"] = int(sum(map(len, m))), int(sum(len(v) > 0 for v in m)); q["why"] = scale([np.zeros(len(v)) for v in m])[1]; Z = None
        if (np.abs(np.asarray(S["wide"])[I] / K["wide"] - 1) > .02).any():
            q["why"] = WHY[4]
        elif not q["why"]:      # (too few marks: it can have no scale whatever the net says, and the net is not asked)
            try:
                Z, sure_, q["unit"], q["alone"] = ahead(I)
            except (ValueError, RuntimeError, OSError, ArithmeticError) as e:
                q["why"], q["error"] = WHY[5], type(e).__name__
        if q["why"] != WHY[4]:
            O, _, _ = window(w, I, h, Z)
            for y, o in O.items():
                D[y][w] = None if o["why"] else o["V"]; q[f"why_{y}"] = o["why"]
            if "net" in O:
                q["why"] = O["net"]["why"]; A[w] = None if q["why"] else O["net"]["A"]
                if not q["why"]:
                    q["scale"] = math.exp(O["net"]["k"]); sure[w] = np.stack([nine(painted(sure_[e]), *in_net(cells_of(S["L"][i], S["wide"][i])[0], S["L"][i], S["wide"][i]))[0] for e, i in enumerate(I)]).astype(np.float32) if sure_ is not None else None
            q["scale_one"], q["scale_sheet"] = (math.exp(O[y]["k"]) if not O[y]["why"] else None for y in ("one", "sheet"))
        q["asked"] = Z is not None; q["s"] = time.time() - t
        if (w + 1) % 100 == 0:
            say(f"{clock()} {w + 1} of {len(W)} windows")
        if early and w + 1 == K["early"]["windows"]:
            ran = [v["s"] for v in J if v["asked"]]; wall = [v for v in J if v["wall"]]; s, x = float(np.mean(ran)) if ran else 0., WM.ratio(sum(v["scale"] is not None for v in wall), len(wall)); low = K["early"]["share"]; stop = f"{s:.0f} s a window, over {K['early']['seconds']:.0f}" if s > K["early"]["seconds"] else f"{100 * x:.0f}% of the {len(wall)} windows that see a wall have a scale, under 40%" if low is not None and x < low else None
            part = f", {WM.to(100 * x, 100 * low, 0, '%')} of the {len(wall)} that see a wall have a scale" if low is not None else ""
            say(f"{clock()} AFTER {w + 1} WINDOWS (the early stop, no twin opened): {WM.to(s, K['early']['seconds'], 1)} s a window{part} (must: 30 s or less{', 40% or more' if low is not None else '; 6.119 (6) asks no more'}). {'STOPPED: ' + stop if stop else 'It goes on'}.")
            if stop:
                break
    B = dict(windows=J, whole=len(W), stop=stop, photos_out=int(len(S["t"]) - len(set(np.concatenate(W).tolist() if W else []))), halves=list(n)); B["unwritten"] = sum(v["why"] in WHY[4:] for v in J); ran = [v["s"] for v in J if v["asked"]]; B["seconds"] = float(np.mean(ran)) if ran else None
    said = {y: [("" if v.get(f"why_{y}", v["why"]) == "" else v.get(f"why_{y}") or v["why"]) for v in J] if y != "net" else [v["why"] for v in J] for y in WAYS}; B["silent"] = {y: {r: v.count(r) for r in WHY if v.count(r)} for y, v in said.items()}; k = [v["scale"] for v in J if v["scale"]]; c = [v["scale"] / v["alone"] for v in J if v["scale"] and v["alone"] and np.isfinite(v["alone"])]
    tell = say if not K["close"] else lambda *_: None      # (6.119 (6), no peeping: how many have a scale and how much is trusted is the judge's to say)
    K["close"] and say(f"{clock()} THE WINDOWS: {len(J)} of {len(W)} done, {len(ran)} by the net, {r1(B['seconds'])} s each; not written {B['unwritten']} ({pc(B['unwritten'], len(J))}; over 5% is VOID).")
    tell(f"{clock()} THE WINDOWS: {len(J)} of {len(W)} done, {len(ran)} by the net, {r1(B['seconds'])} s each; {len(k)} have a scale ({pc(len(k), len(J))}); silent: {', '.join(f'{r} {c}' for r, c in B['silent']['net'].items()) or 'none'}; not written {B['unwritten']} ({pc(B['unwritten'], len(J))}; over 5% is VOID). Silent by the rivals: " + "; ".join(f"{SAID[y]} {sum(B['silent'][y].values())}" for y in list(WAYS)[1:]) + f". In no rule: the scale the marks ask over the one the cameras alone give, by how far apart the net itself would have them stand (1: no mark was needed) {cuts(c, (5, 20, 50, 80, 95), 2)} (5 / 20 / 50 / 80 / 95%).")
    if stop:
        return None, B
    _G["D"] = D; R = trusted(jobs); n = len(S["t"]); out = {y: np.zeros((n, NX * NY), np.float32) for y in (*WAYS, "all", "near")}; B["rules"] = {}; inw = np.zeros(n, bool); inw[np.concatenate(W)] = True if W else False; left = []; split = []; sured = [[], []]

    def middle(rows, V):      # two values of one cell: their middle
        s, c = np.zeros((n, NX * NY)), np.zeros((n, NX * NY), np.uint8)
        for i, v in zip(rows, V):
            k = np.isfinite(v); s[i, k] += v[k]; c[i] += k
        assert c.max(initial=0) <= 2, "a photo in more than two windows"; return np.where(c > 0, s / np.maximum(c, 1), 0).astype(np.float32)
    for y in WAYS:
        g = [w for w in range(len(W)) if D[y][w] is not None]; rows = [int(i) for w in g for i in W[w]]; a = np.zeros((5, n, NX * NY), bool); V = []
        for w in g:
            for e, i in enumerate(W[w]):
                with np.errstate(all="ignore"):
                    v, m = D[y][w][e], _G["may"][i]; near = m & (v < K["reach"]); a[0, i] |= m; a[1, i] |= m & np.isfinite(v); a[2, i] |= near; a[3, i] |= near & R[y][w][1][e]; a[4, i] |= R[y][w][0][e]; V.append(np.where(R[y][w][0][e], v, np.nan))
                if y == "net" and sure[w] is not None:
                    sured[0].append(sure[w][e][R[y][w][0][e]][::7]); sured[1].append(sure[w][e][near & ~R[y][w][0][e]][::7])
        out[y] = middle(rows, V); out["seen"] = a[3] if y == "net" else out["seen"]; c = [int(v.sum()) for v in a]; named_ = int(sum(_G["may"][i].sum() for i in np.flatnonzero(inw))); B["rules"][y] = dict(named=named_, scale=c[0], alike=c[1], near=c[2], seen=c[3], borne=c[4], twice=int(len(V) and sum(np.isfinite(v).sum() for v in V) - c[4]))
        split += [f"{SAID[y]}: {c[0]:,} of {named_:,} cells named a building under no sky have a scale (1), {c[1]:,} are one surface there (2), {c[2]:,} nearer than 30 ft (4), {c[3]:,} a witness has something at, {c[4]:,} are borne out (3): {pc(c[4], named_)} trusted; rule 3 took out {pc(c[2] - c[4], c[2])}, {pc(c[3] - c[4], c[2])} against what a witness has there"]
    for v in split:
        tell("  " + v + ".")
    g = [w for w in range(len(W)) if D["net"][w] is not None]; out["near"] = middle([int(i) for w in g for i in W[w]], [np.where(R["net"][w][3][e], v, np.nan) for w in g for e, v in enumerate(D["net"][w])])
    if B["rules"]["net"]["borne"]:
        a = np.concatenate([R["net"][w][2][R["net"][w][0]] for w in g]); b = int(sum(R["net"][w][3].sum() for w in g)); B["witness"] = dict(many=[WM.pct(a, q) for q in (20, 50, 80)], one=float((a == 1).mean()), near=b); tell(f"  WHO BEARS A TRUSTED CELL OF THE NET'S OUT, in no rule: {cuts(a, d=0)} photos (20 / 50 / 80%), one alone {100 * B['witness']['one']:.0f}% of them; photos within {K['near']:.0f} s of it alone would trust {b:,} where all trust {len(a):,} (a cell once for each window that has it). (One that agrees is enough by the rule, so where a wall was passed many times rule 3 is a weak gate; whether the depth is right K2, K3 and K4 say.)")
    g = [w for w in range(len(W)) if A[w] is not None]; out["all"] = middle([int(i) for w in g for i in W[w]], [np.where(v > 0, v, np.nan) for w in g for v in A[w]])
    if sured[0]:
        a, b = (np.concatenate(v) for v in sured); B["sure"] = [WM.pct(a, 50), WM.pct(b, 50)]; tell(f"  The net's own sureness, used in nothing: {cuts(a, d=2)} on the cells trusted, {cuts(b, d=2)} on those of a building and near that are not (20 / 50 / 80%).")
    # K3's own rows: what each window has where a mark stands that it was not given
    for w, I in enumerate(W):
        for e, i in enumerate(I):
            m = by.get(int(i))
            if m is None:
                continue
            k = np.flatnonzero(np.isfinite(m["far"]) & (m["half"] != (half[w] == 0)))
            if len(k):
                c = cell_of(m["uv"][k], S["wide"][i]); left.append(np.c_[np.full(len(k), w), np.full(len(k), i), m.get("track", m["who"])[k], c % NX, c // NX, m["far"][k], *(np.full(len(k), np.nan) if D[y][w] is None else np.where(R[y][w][0][e][c], D[y][w][e][c], np.nan) for y in WAYS)])
    B["left"] = np.concatenate(left) if left else np.zeros((0, 6 + len(WAYS))); out["in"] = inw; return out, B


# ---------------------------------------------------------------- the files

def kept_as(far):
    """ft along the sight lines (0, or not a number: none) -> as the phone keeps a grid: u2, mm"""
    return np.where(np.isfinite(far) & (far > 0), np.clip(np.round(np.nan_to_num(far) / FT * 1000), 1, 65000), 0).astype("<u2")


def write(folder, out, names):
    """A grid a photo and way, as the .sdepth grids are"""
    head = np.array([NX, NY], "<u2")
    for i in np.flatnonzero(out["in"]):
        for y, x in (*WAYS.items(), ("all", "mall"), ("near", "mnear")):
            np.r_[head, kept_as(out[y][i])].astype("<u2").tofile(os.path.join(folder, f"{names[i]}.{x}"))


def named(W, photos, raw):
    """Each photo's cells named a building where the phone itself sees no sky (None: no names), and its filled depth in the picture's own frame, ft (None): as wall_marks.load has them, but a photo without a sound depth grid keeps its names"""
    import eave_edges as EE
    import eaves as EV
    kinds = next((json.load(open(f)) for f in (os.path.join(d, "yard-kinds.json") for d in (photos, raw)) if os.path.exists(f)), None); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds; may, sm = [], []
    for path, stem, left, *_ in W["jobs"]:
        L = EV.names_in(path.rsplit(".", 1)[0], kinds, EE.group_of(kinds), None) if kinds else None; sky = np.ones((NY, NX), bool)
        if stem and "sem" not in left and os.path.exists(f"{stem}.sem"):
            q = np.fromfile(f"{stem}.sem", np.uint8); m = NX * NY
            if len(q) >= 4 + m and q[0] == NX and q[2] == NY:
                sky = q[4:4 + m].reshape(NY, NX) < 12; sky &= q[4 + m:4 + 2 * m].reshape(NY, NX) >= 128 if len(q) >= 4 + 2 * m else True
        may.append(None if L is None else (L[((np.arange(NY) + .5) / NY * L.shape[0]).astype(int)][:, ((np.arange(NX) + .5) / NX * L.shape[1]).astype(int)] == KNOBS["building"]) & sky); b = WM.grid(f"{stem}.sdepth") if stem and "sdepth" not in left else None; sm.append(None if b is None else np.where(b[0] / 1000 > WM.KNOBS["least"], b[0] / 1000 * FT, 0).astype(np.float32))
    return may, sm


def by_net(N, S):
    """-> what all_of asks a window's photos with: pictures in, ft by the phone's own path out, but for the net's own size"""
    import learnt_net as LN
    W, H = KNOBS["size"]

    def ahead(I):
        P = [picture(S["files"][i], S["L"][i], int(S["wide"][i])) for i in I]
        if any(p is None for p in P):
            raise ValueError("a photo cannot be read")
        f = np.stack([S["L"][I, 0] * W / S["wide"][I], S["L"][I, 1] * H / WM.KNOBS["tall"]], 1); z, sure, alone = N(np.stack([LN.picture(p) for p in P]), S["R"][I], S["C"][I] * M, f)
        if not (np.isfinite(z).all() and (z > 0).all()):
            raise ValueError("the net's answer is no depth")
        return z / M, sure, LN.cameras(S["R"][I], S["C"][I] * M, f, KNOBS["size"])[1] / M, alone
    return ahead


def by_grids(G, S):
    """The same from grids of ft along the sight lines: a dry run"""
    def ahead(I):
        if any(G[i] is None for i in I):
            raise ValueError("a photo has no grid")
        return np.stack([from_grid(G[i], S["L"][i], S["wide"][i]) for i in I]), None, None, None
    return ahead


def run(folder, walk, weights=None, dry=None, jobs=0, again=False, say=say, five=False):
    import eaves as EV
    import learnt_net as LN
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; jobs = jobs or os.cpu_count() or 1; raw, photos, grids = walk; walk_ = os.path.basename(os.path.normpath(raw)).replace("raw-", ""); EV.STANDS.add(walk_)      # (as wall_marks.run has it: else a walk placed by the reference is said to be laid nowhere)  # noqa: E731
    if walk_ == WM.COULD["kept"] and not again:
        say("that walk is kept unread (docs/TWIN-TUNING.md 6.118 (8)): REFUSED without --again"); raise SystemExit(1)
    if five:
        if walk_ not in WM.OLDER:
            say("--five is for the five older walks of 6.119 (6) alone: REFUSED"); raise SystemExit(1)
        KNOBS.update(close=True, early=dict(KNOBS["early"], share=None)); say("6.119 (6): A CELL IS TRUSTED ONLY WHERE PHOTOS WITHIN 20 s OF IT BEAR IT OUT, by the net and its rivals alike; what that leaves is told by the judge alone.")
    sum_ = None if dry else LN.summed(weights); say("A WALK'S WALLS BY A LEARNED DEPTH FROM FOUR PHOTOS AT A TIME (docs/TWIN-TUNING.md 6.118 (5)). " + (f"A DRY RUN: {'the filled depth of the phone' if dry == 'phone' else 'a made-up truth'} in the net's place. " if dry else f"{LN.NUM['name']}; the sum of its weights is as it must be. ") + "No lidar, no twin, nothing of a map.")
    S, P, s = WM.load(raw, photos, grids, 0.); W = S.pop("W"); say(f"{clock()} {s}."); WM._G["S"] = S; by, count = WM.crossed(S, jobs, clock, say); S["what"] = None; may, sm = named(W, photos, raw); stems = [os.path.basename(f).rsplit(".", 1)[0] for f in S["files"]]
    if dry:
        g = sm if dry == "phone" else [None if v is None else v[0] / 1000 * FT for v in (WM.grid(os.path.join(dry, f"{n}.mtrue")) for n in stems)]; ahead = by_grids(g, S)
    else:
        ahead = by_net(LN.Net(weights, jobs), S)
    out, B = all_of(S, by, may, sm, ahead, jobs, clock, say); os.makedirs(folder, exist_ok=True); left = B.pop("left", None)
    if out is not None:
        write(folder, out, stems); np.savez_compressed(os.path.join(folder, "learnt-left.npz"), rows=left.astype(np.float32), track=left[:, 2].astype(np.int64), columns=np.array(["window", "photo", "track", "i", "j", "far", *WAYS]))
    J = dict(v=1, walk=walk_, dry=dry and ("phone" if dry == "phone" else "truth"), sum=sum_, commit=LN.NUM["commit"], net=LN.NUM["name"], photos=stems, knobs=KNOBS, could={k: WM.COULD[k] for k in ("window", "every", "marks", "photos")}, took=time.time() - t0, **B); json.dump(WM.plain(J), open(os.path.join(folder, "learnt.json"), "w"), sort_keys=True); import resource
    say(f"{clock()} {'done: ' + format(int(out['in'].sum()), ',') + ' photos written' if out is not None else 'STOPPED EARLY: nothing is written but the numbers of the windows done'}; the largest of its processes held {max(resource.getrusage(w).ru_maxrss for w in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)) / 1e6:.1f} GB."); return J


# ---------------------------------------------------------------- G0, on made-up yards (wall_marks_yard.py): nothing of a real walk in it

# THE NINE LOOKS OF 6.118 (5). Their seeds were fixed when the tool was written, 2027-01-01, and were used for nothing before; the tool was worked on with others (--others). What, ft off, degrees aslant, seed
NINE = (("siding", 9, 0, 611801), ("windows", 9, 0, 611802), ("brick", 9, 0, 611803), ("siding", 15, 0, 611804), ("windows", 15, 0, 611805), ("windows", 15, 40, 611806), ("glass", 16, 0, 611807), ("hedge", 17, 0, 611808), ("siding", 24, 20, 611809))
BESIDE = (("trim", 9, 0, 611810), ("door", 12, 0, 611811), ("toward windows", 9, 0, 611812))      # told, in no rule
G0 = dict(off=5., looks=7, must="hedge", kept=.55, apart=2.45, span=46.6, ends=3)      # % off at 80, on so many looks, this one among them; the share of wall cells kept, the looks' average; ft between photos; ft walked (20 photos); photos at either end of a look left out, as every number of (1) has it


def yard(looks, jobs, span=G0["span"]):
    """Looks, each a stretch of tracking of its own, through the finding, matching, mending and telling of marks -> photos, the pieces each look is made of, S, the marks, and what the rest is asked with"""
    import edges_yard as Y
    import wall_marks_yard as WY
    with mp.get_context("fork").Pool(jobs) as X:
        G = X.map(WY.taken, [(k, z, yaw, seed, 1., G0["apart"], 1000. * i, span) for i, (k, z, yaw, seed) in enumerate(looks)], chunksize=1)
    P = [(p, i) for i, g in enumerate(G) for p in g[0]]; n = len(P); S = dict(t=np.array([p["t"] for p, _ in P]), C=np.array([p["C"] for p, _ in P]), R=np.array([p["R"] for p, _ in P]), L=np.tile(WY.LENS, (n, 1)), wide=np.full(n, Y.W), part=np.array([i for _, i in P]), files=[p["im"] for p, _ in P]); WM._G["S"] = S; by, _ = WM.crossed(S, jobs, lambda: "", lambda *_: None)
    may = [(p["who"] >= 0) & np.array([q.cls == 1 for q in G[i][1]] + [False])[p["who"]] for p, i in P]; return P, [g[1] for g in G], S, by, may, [p["sm"] for p, _ in P]


def looked_at(looks, P, Q, S, out, say):
    """Each look: of its wall cells nearer than 30 ft, its ends left out, how many each way keeps, and how far off those are, % of their distance at 50 and 80"""
    R = []; f = lambda e: f"{100 * WM.pct(np.abs(e), 50):.1f} / {100 * WM.pct(np.abs(e), 80):.1f}" if len(e) >= 30 else "-"      # noqa: E731
    for l, (kind, z, yaw, _) in enumerate(looks):
        I = np.flatnonzero(S["part"] == l); I = I[G0["ends"]:len(I) - G0["ends"]]; T = np.stack([P[i][0]["true"] for i in I]).ravel(); sm = np.stack([P[i][0]["sm"] for i in I]).ravel(); who = np.array([q.name for q in Q[l]] + [""])[np.stack([P[i][0]["who"] for i in I]).ravel()]; A = (who == "wall") & (T < KNOBS["reach"]); g = {y: out[y][I].ravel() for y in (*WAYS, "all")}; k = {y: A & (v > 0) for y, v in g.items()}; e = {y: (g[y] / T - 1)[v] for y, v in k.items()}
        R.append(dict(look=kind, kept={y: float(v.sum() / max(A.sum(), 1)) for y, v in k.items()}, off={y: 100 * WM.pct(np.abs(v), 80) if len(v) >= 30 else math.nan for y, v in e.items()})); more = ""
        for name in ("trim", "door", "jamb", "mirror"):
            B = (who == name) & (T < KNOBS["reach"])
            if B.sum() >= 30:
                b = B & (g["net"] > 0); v = 12 * (g["net"] - (T if name != "mirror" else pane(P, Q[l], I)))[b]; more += f"; its {name}: {100 * b.sum() / B.sum():.0f}% of {int(B.sum())} cells kept, {cuts(v) if len(v) >= 10 else '-'} in behind {'the pane' if name == 'mirror' else 'its true place'} (20 / 50 / 80%)"
        say(f"  {kind}, {z} ft{f', {yaw} degrees aslant' if yaw else ''}: kept {100 * R[-1]['kept']['net']:.0f}%, off {f(e['net'])}% at 50 / 80 (the phone there {f((sm / T - 1)[k['net']])}; before the rule of trust {f(e['all'])} on {100 * R[-1]['kept']['all']:.0f}%); sheet {100 * R[-1]['kept']['sheet']:.0f}%, {f(e['sheet'])}; one distance {100 * R[-1]['kept']['one']:.0f}%, {f(e['one'])}; a stretch a photo {100 * R[-1]['kept']['stretch']:.0f}%, {f(e['stretch'])}{more}.")
    return R


def pane(P, Q, I):
    """How far the wall's own plane stands at every cell of these photos: where a window that shows something else truly is"""
    import wall_marks_yard as WY
    q = next(q for q in Q if q.name == "wall"); out = []
    for i in I:
        d = WM.rays(CELLS * [288., 640.], np.tile(WY.LENS, (len(CELLS), 1))) @ P[i][0]["R0"]
        with np.errstate(all="ignore"):
            out.append((np.asarray(q.o) - P[i][0]["C0"]) @ q.n / (d @ q.n))
    return np.concatenate(out)


def word(R):
    """6.118 (5)'s bar for the nine -> GO or not, and why"""
    good = [r["look"] for r in R if r["off"]["net"] <= G0["off"]]; kept = float(np.mean([r["kept"]["net"] for r in R])); return len(good) >= G0["looks"] and G0["must"] in good and kept >= G0["kept"], f"{len(good)} of {len(R)} looks are {G0['off']:.0f}% off or less at 80 (must: {G0['looks']}, the hedge among them: {'yes' if G0['must'] in good else 'no'}), {100 * kept:.0f}% of their wall cells are kept on average (must: {100 * G0['kept']:.0f})"


def exact(say):
    """TRUE DEPTH IN, TRUE DEPTH OUT. What a perfect net would paint, px by px, of made-up looks with their true cameras and marks at their true distances, through the windows, the scale, the rule of trust, the files and a reader of its own. Then the same written wrong in four ways: each must fail"""
    import tempfile

    import edges_yard as Y
    import wall_marks_yard as WY
    me = globals(); P, Z, Qs = [], [], []; W, H = KNOBS["size"]; u, v = np.meshgrid(np.arange(W), np.arange(H)); r = np.random.default_rng(5); by = {}; L = WY.LENS + [0, 0, 5., -7., 0]      # (a lens whose middle is 5 px to one side and 7 up: the net is not told, the cells must know)
    for l, (kind, z, yaw, seed) in enumerate((("windows", 12, 30, 71), ("hedge", 17, 0, 72))):
        Q, _ = WY.scene(kind, seed); Qs.append(Q); yr = math.radians(yaw); x = np.arange(-11.1, 11.2, 2.45) - z * math.tan(yr)
        for i, a in enumerate(x):
            C, R = np.array([a, z + .1 * i, 5.]), Y.cam(yr + .03 * (i % 3 - 1), .02 * (i % 2), .02 * (i % 3)); far = lambda uv, C=C, R=R, Q=Q: seen_far(Q, C, R, uv, L)  # noqa: E731
            true, who = far(CELLS * [Y.W, Y.H]); d = np.stack(from_net(u.ravel(), v.ravel(), L, Y.W), 1); d = np.c_[d, np.ones(len(d))]; f, _ = far(WM.project(d, np.broadcast_to(L, (len(d), 5)))); Z.append((f / np.linalg.norm(d, axis=1)).reshape(H, W).astype(np.float32)); uv = np.stack([r.uniform(2, Y.W - 2, 80), r.uniform(2, Y.H - 2, 80)], 1); m, w = far(uv); ok = (w >= 0) & (m < 30); n = len(P); by[n] = dict(uv=uv[ok], far=m[ok], who=np.arange(ok.sum()) + 100 * n, half=r.random(ok.sum()) < .5); P.append(dict(C=C, R=R, true=true, who=who, part=l, t=1000. * l + 8 * i))
    n = len(P); S = dict(t=np.array([p["t"] for p in P]), C=np.array([p["C"] for p in P]), R=np.array([p["R"] for p in P]), L=np.tile(L, (n, 1)), wide=np.full(n, Y.W), part=np.array([p["part"] for p in P]), seen=np.ones(n, bool), files=[None] * n); may = [(p["who"] >= 0).reshape(NY, NX) for p in P]; sm = [p["true"].reshape(NY, NX).astype(np.float32) for p in P]; T = np.stack([p["true"] for p in P]); g = np.pad(T.reshape(n, NY, NX), ((0, 0), (1, 1), (1, 1)), mode="edge"); near = np.stack([g[:, 1 + a:1 + a + NY, 1 + b:1 + b + NX] for a in (-1, 0, 1) for b in (-1, 0, 1)]); flat = ((near.max(0) - near.min(0)) < .25 * near.min(0)).reshape(n, -1); mid = np.array([2 <= i % (n // 2) < n // 2 - 2 for i in range(n)]); A = np.stack([m.ravel() for m in may]) & (T < 29) & flat & mid[:, None]; names = [f"key-{i:04d}" for i in range(n)]; ahead = lambda I: (np.stack([Z[i] for i in I]), None, None, None)  # noqa: E731

    def once(way="", bad=None, A=A):
        was = {k: me[k] for k in bad or {}}; me.update(bad or {})
        try:
            out, B = all_of(S, {i: dict(m) for i, m in by.items()}, may, sm, ahead, 1, say=lambda *_: None)
            with tempfile.TemporaryDirectory() as d:
                write(d, out, names); got = {x: np.stack([WM.grid(os.path.join(d, f"{k}.{x}"))[0].ravel() for k in names]) / 1000 * FT for x in (*WAYS.values(), "mall")}
        finally:
            me.update(was)
        A = A & (seen if seen is not None else out["seen"]); e = {x: np.abs(v / T - 1)[A & (v > 0)] for x, v in got.items()}; k = {x: (v > 0)[A].mean() for x, v in got.items()}; o = 100 * WM.pct(e["mdepth"], 80); say(f"  {way or 'as it is written'}: {100 * k['mdepth']:.0f}% of those cells kept, off {100 * WM.pct(e['mdepth'], 50):.2f} / {o:.2f}% at 50 / 80."); return out, B, e, k, o <= .5 and k["mdepth"] >= .9
    seen = None; out, B, e, k, ok = once(); seen = out["seen"]; assert ok, "true depth does not come out true"; assert all(abs(q["scale"] - 1) < .01 for q in B["windows"]) and k["mstretch"] > .9 and 100 * WM.pct(e["mstretch"], 80) < .1 and B["rules"]["net"]["twice"] > .1 * B["rules"]["net"]["borne"], (B["windows"][0], k, e["mstretch"][:3]); D, K, one = dict(_G["D"]), dict(_G), [w for w in range(len(_G["W"])) if _G["D"]["net"][w] is not None]
    # the rule of trust against the same said a cell, a window and a photo at a time
    c = np.random.default_rng(2); D["net"] = _G["D"]["net"] = [None if v is None else v * np.exp(c.normal(0, .035, v.shape) + .04 * c.normal(size=(4, 1))).astype(np.float32) for v in _G["D"]["net"]]; yes = no = late = 0
    for _ in range(300):
        w, e_, q = one[c.integers(len(one))], c.integers(4), c.integers(NX * NY); o = borne(("net", w)); got = o[0][e_][q], o[2][e_][q], o[3][e_][q]; want = slowly(w, e_, q); assert got == want, (w, e_, q, got, want); yes += want[0]; no += not want[0]; late += want[0] != want[2]; _G["K"] = dict(KNOBS, close=True); o = borne(("net", w)); _G["K"] = KNOBS; assert o[0][e_][q] == o[3][e_][q] == want[2], "--five trusts what no photo within 20 s bears out"
    assert yes > 40 and no > 40 and late, (yes, no, late); _G.update(K)
    # the four wrong ways
    real = dict(sight=sight, kept_as=kept_as, cells_of=cells_of)
    wrong = {"as z, not along the sight line": dict(sight=lambda uv, L: (real["sight"](uv, L)[0], np.ones(len(uv)))), "at the straight lens' cells, the bend forgotten": dict(cells_of=lambda L, w: (lambda d: (d, np.linalg.norm(d, axis=1)))(np.c_[(CELLS * [w, WM.KNOBS["tall"]] - L[2:4]) / L[:2], np.ones(len(CELLS))])), "turned left for right": dict(kept_as=lambda far: real["kept_as"](far.reshape(NY, NX)[:, ::-1].ravel())), "in feet": dict(kept_as=lambda far: np.clip(np.round(far * 1000), 0, 65000).astype("<u2"))}
    for way, bad in wrong.items():
        assert not once("written " + way, bad)[-1], f"written {way} it passes"
    # one sheet, one distance: what they are is what they say. A wall alone, no hedge: the sheet is the wall
    X = np.c_[c.uniform(-20, 20, 60), np.zeros(60) + c.normal(0, .05, 60), c.uniform(0, 9, 60)]; X[:20, 1] = c.uniform(-9, 9, 20); N, a = upright(X, 3); assert abs(abs(N[1]) - 1) < .002 and abs(a) < .2 and upright(X[:1], 3) is None and upright(X[:0], 3) is None


def seen_far(Q, C, R, uv, L):
    """wall_marks_yard.far_at with another lens"""
    import wall_marks_yard as WY
    was = WY.LENS; WY.LENS = L
    try:
        return tuple(np.concatenate(v) for v in zip(*(WY.far_at(Q, C, R, uv[k:k + 30000]) for k in range(0, len(uv), 30000))))      # (cv2 takes no more rows than that)
    finally:
        WY.LENS = was


def slowly(w, e, c):
    """6.118 (5)'s rule of trust for one cell, word by word -> is it trusted, by how many photos, and would it be by those within 20 s of it"""
    S, W, D = _G["S"], _G["W"], _G["D"]["net"]; i = W[w][e]; v = float(D[w][e][c])
    if not (_G["may"][i][c] and v < 30):
        return False, 0, False
    X = S["C"][i] + WM.rays(CELLS[c] * [S["wide"][i], 640], S["L"][i]) @ S["R"][i] * v; yes, no = [0, 0], [0, 0]
    for u in range(len(W)):
        if D[u] is None or u // 2 % 2 == w // 2 % 2 or S["part"][W[u][0]] != S["part"][i] or set(W[u]) & set(W[w]):
            continue
        for f, j in enumerate(W[u]):
            q = S["R"][j] @ (X - S["C"][j]); x, y = WM.project(q[None], S["L"][j][None])[0]
            if q[2] > 1 and 0 < x < S["wide"][j] and 0 < y < 640:
                o, r = float(D[u][f][int(y / 5) * 72 + int(x / S["wide"][j] * 72)]), float(np.linalg.norm(q)); t = max(.04 * r, .5); k = int(abs(S["t"][j] - S["t"][i]) >= 20); yes[k] += abs(o - r) <= t; no[k] += o > r + 2 * t
    ok = sum(yes) >= 1 and sum(no) <= sum(yes); return ok, sum(yes) if ok else 0, yes[0] >= 1 and no[0] <= yes[0]


def small():
    """The small pieces, each with what must be refused"""
    import tempfile

    import learnt_net as LN
    # a window's scale and its silence
    r = np.random.default_rng(1); s = lambda *v: scale([np.asarray(x, float) for x in v]); n = lambda k, m=.3, sd=.02: m + r.normal(0, sd, k); k, why = s(n(20), n(20), [], n(5)); assert not why and abs(k - .3) < .01; assert s(n(5), n(4))[1] == WHY[0] and not s(n(5), n(5))[1] and s(n(30), [], [], [])[1] == WHY[1]; assert not s(np.r_[n(30), n(18, .9)], n(5))[1] and s(np.r_[n(9), n(10, -.5)], n(10, 1.))[1] == WHY[2] and s(n(20, sd=.15), n(20, sd=.15))[1] == WHY[3] and s(np.r_[n(5), [np.nan] * 9], n(5))[1] == "" and s([np.nan] * 9, n(5))[1] == WHY[2]
    # the turn as four numbers; what the net is told of a camera; the names of its weights
    from scipy.spatial.transform import Rotation as Ro
    for v in (*r.normal(0, 1.2, (20, 3)), np.zeros(3), [3.1, 0, 0]):
        R = Ro.from_rotvec(v).as_matrix(); q = Ro.from_matrix(R).as_quat(); assert np.abs(LN.four(R) - (q if q[3] >= 0 else -q)).max() < 1e-7
    R = Ro.from_rotvec(r.normal(0, 1, (4, 3))).as_matrix(); C = r.normal(0, 1, (4, 3)) + 50; c, unit = LN.cameras(R, C, np.full((4, 2), 400.)); assert np.allclose(c[0], [0, 0, 0, 0, 0, 0, 1, 2 * math.atan(322 / 400), 2 * math.atan(147 / 400)], atol=1e-7); X = np.array([.3, .2, 5]); assert all(np.allclose(Ro.from_quat(a[3:7]).as_matrix() @ (R[i] @ (X - C[i])) + a[:3] * unit, R[0] @ (X - C[0]), atol=1e-6) for i, a in enumerate(c)) and LN.cameras(R, C * 0, np.full((4, 2), 400.))[1] == .1; assert abs(LN.sized(2.5 * C @ R[0] + 7, C) - 2.5) < 1e-9 and math.isnan(LN.sized(C, C * 0))
    w = LN.wanted(); g = {k: v for k, v in w.items() if k not in LN.SIX}; LN.named(g)
    for bad in (w, {k: v for k, v in g.items() if not k.endswith("cls_token")}, g | {"head.more": (1,)}, g | {"head.norm.weight": (7,)}):
        try:
            LN.named(bad)
        except ValueError:
            continue
        raise AssertionError("other weights are let in")
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "x"), "wb").write(b"1234")
        try:
            LN.summed(os.path.join(d, "x")); raise AssertionError("another file is let in")
        except ValueError:
            pass
    # a picture: nothing of it is moved but by the bend; red stays red
    im = np.zeros((1067, 480, 3), np.uint8); im[..., 2] = 200; p = picture(im, np.array([443., 443, 144, 320, .05]), 288); assert p.shape == (644, 294, 3) and (p[..., 0] == 200).all() and not p[..., 1:].any()
    # a grid painted and read back where it was; the numbers on the files
    L = np.array([440., 445, 140, 325, .05]); G = np.random.default_rng(3).uniform(5, 30, (NY, NX)); d, s = cells_of(L, 288); z, apart = nine(painted(from_grid(G, L, 288)), *in_net(d, L, 288)); assert np.abs(z * s / G.ravel() - 1).max() < .02 and np.median(np.abs(z * s / G.ravel() - 1)) < .002; assert kept_as(np.array([0, np.nan, 3.28084, 1e-9, 500.])).tolist() == [0, 0, 1000, 1, 65000]
    # the words of G0
    a = [dict(look=k, off=dict(net=4.), kept=dict(net=.6)) for k in "abcdefgh"] + [dict(look="hedge", off=dict(net=4.), kept=dict(net=.6))]; f = lambda **e: word([dict(x, **(e.get(x["look"]) or {})) for x in a])[0]; bad = dict(off=dict(net=6.)); nan = dict(off=dict(net=math.nan)); low = dict(kept=dict(net=.1)); assert f() and f(a=bad, b=nan) and not f(a=bad, b=bad, c=bad) and not f(hedge=bad) and not f(a=low, b=low)      # noqa: E731


def on_disk(say, jobs):
    """One made-up walk on files, through `run` itself, dry: with the phone's depth, then with the truth, in the net's place; what it writes, and what its log may not hold"""
    import re
    import shutil
    import subprocess
    import tempfile

    import wall_marks_yard as WY
    d = tempfile.mkdtemp(prefix="learnt-")
    try:
        with mp.get_context("fork").Pool(jobs) as X:
            G = X.map(WY.taken, [("windows", z, yaw, 1, 1., 2.45, t, 20) for z, yaw, t in ((14, 0, 0.), (10, 25, 60.))], chunksize=1)
        ph = [p for g in G for p in g[0]]; raw, _, _ = WY.on_files(d, [g[0] for g in G]); true = os.path.join(d, "true"); os.makedirs(true); far = np.stack([p["true"] / .96 for p in ph]).reshape(len(ph), -1); [np.r_[np.array([NX, NY], "<u2"), kept_as(far[i])].astype("<u2").tofile(os.path.join(true, f"key-{i:04d}.mtrue")) for i in range(len(ph))]      # (the walk's own frame is 4% larger than the yard's)
        wall = np.stack([p["who"] == 0 for p in ph]).reshape(len(ph), -1) & (far < 29); ask = lambda o, *m, raw=raw: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "run", os.path.join(d, o), "--walk", raw, raw, raw, "--jobs", str(jobs), *m], capture_output=True, text=True); off = {}  # noqa: E731
        for o, m in (("phone", "phone"), ("truth", true)):
            q = ask(o, "--dry", m); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:]); [say("    " + v) for v in q.stdout.splitlines()] if o == "truth" else None; assert all(len(v) < 890 for v in q.stdout.splitlines()) and not re.search(r"raw-|key-|/tmp|\d\.\d{4}", q.stdout), "a line too long, or with what the log may not hold"; J = json.load(open(os.path.join(d, o, "learnt.json"))); n = len(ph); inw = {i for w in J["windows"] for i in w["photos"]}; assert sorted(os.listdir(os.path.join(d, o))) == sorted([f"key-{i:04d}.{x}" for i in inw for x in (*WAYS.values(), "mall", "mnear")] + ["learnt-left.npz", "learnt.json"]) and J["photos"] == [f"key-{i:04d}" for i in range(n)] and all(q["half"] == q["window"] // 2 % 2 and len(q["photos"]) == 4 and (q["scale"] is None) == bool(q["why"]) for q in J["windows"])
            g = {x: np.stack([WM.grid(os.path.join(d, o, f"key-{i:04d}.{x}"))[0].ravel() / 1000 * FT if i in inw else np.zeros(NX * NY) for i in range(n)]) for x in (*WAYS.values(), "mall")}; off[o] = {x: (float((v > 0)[wall].mean()), 100 * WM.pct(np.abs(v / far - 1)[wall & (v > 0)], 80)) for x, v in g.items()}; z = np.load(os.path.join(d, o, "learnt-left.npz")); assert list(z["columns"][:6]) == ["window", "photo", "track", "i", "j", "far"] and len(z["rows"]) > 50; w = z["rows"]; k = np.isfinite(w[:, 6]) & (w[:, 5] < 29); off[o]["left"] = 100 * WM.pct(np.abs(w[k, 6] / w[k, 5] - 1), 80); assert all(not (g["mdepth"][int(a[1])] > 0).any() or g["mdepth"][int(a[1])][int(a[4]) * NX + int(a[3])] > 0 for a in w[k][:50])
        say("  the net's place taken by " + "; ".join(f"{'its own filled depth' if o == 'phone' else 'the truth'}: " + ", ".join(f"{x} {100 * v[0]:.0f}% kept, off {v[1]:.1f}% at 80" for x, v in q.items() if x != "left") + f"; at the marks a window was not given, {q['left']:.1f}%" for o, q in off.items()) + "."); t = off["truth"]; assert t["mdepth"][0] > .5 and t["mdepth"][1] < 3 and t["left"] < 6 and off["phone"]["mdepth"][0] < t["mdepth"][0], off
        # --five: one of the five; the same files, but that a cell is trusted by photos within 20 s alone, the rivals' too; and how much that leaves is not printed
        k = os.path.join(d, f"raw-{WM.OLDER[0]}"); os.symlink(raw, k); q = ask("five", "--dry", true, "--five", raw=k); assert q.returncode == 0 and not any(v in q.stdout for v in ("trusted;", "WHO BEARS", "have a scale", "Silent")) and "THE WINDOWS" in q.stdout, (q.stdout[-1500:], q.stderr[-1500:]); at = lambda o, i, x: np.fromfile(os.path.join(d, o, f"key-{i:04d}.{x}"), "<u2"); assert all(np.array_equal(at("five", i, "mdepth"), at("truth", i, "mnear")) and np.array_equal(at("five", i, "mdepth"), at("five", i, "mnear")) and np.array_equal(at("five", i, "mall"), at("truth", i, "mall")) for i in inw) and any((at("five", i, "msheet") != at("truth", i, "msheet")).any() for i in inw); J = json.load(open(os.path.join(d, "five", "learnt.json"))); assert J["knobs"]["close"] and J["knobs"]["early"]["share"] is None and J["witness"]["near"] >= J["rules"]["net"]["borne"] > 0  # noqa: E731
        q = ask("no", "--dry", "phone", "--five"); assert q.returncode == 1 and "REFUSED" in q.stdout and not os.path.exists(os.path.join(d, "no")), "--five is given another walk"
        k = os.path.join(d, f"raw-{WM.COULD['kept']}"); os.symlink(raw, k); q = ask("no", "--dry", "phone", raw=k); assert q.returncode == 1 and "REFUSED" in q.stdout and not os.path.exists(os.path.join(d, "no")); q = ask("no", "--weights", os.path.join(true, "key-0000.mtrue")); assert q.returncode == 1 and "IT FAILED: ValueError" in q.stdout and "photos;" not in q.stdout and not os.path.exists(os.path.join(d, "no")), "other weights are let in, or asked after the photos"
    finally:
        shutil.rmtree(d, ignore_errors=True)


def stops(P, S, by, may, sm):
    """The early stop: too slow, too few with a scale, neither; and a window the net could not do is counted as not written"""
    was = dict(KNOBS["early"]); far = [p["true"] for p, _ in P]; good = by_grids(far, S); q = lambda *_: None; cp = lambda: {i: dict(m) for i, m in by.items()}  # noqa: E731

    def bad(I):
        raise RuntimeError("no")
    try:
        KNOBS["early"].update(windows=4); out, B = all_of(S, cp(), may, sm, good, 1, say=q); assert out is not None and B["stop"] is None and B["unwritten"] == 0; out, B = all_of(S, {}, may, sm, good, 1, say=q); assert out is None and "under 40%" in B["stop"] and len(B["windows"]) == 4; out, B = all_of(S, cp(), may, sm, good, 1, say=q, early=False); assert out is not None; KNOBS["early"].update(seconds=0.); out, B = all_of(S, cp(), may, sm, good, 1, say=q); assert out is None and "s a window" in B["stop"]; KNOBS["early"].update(share=None, seconds=30.); out, B = all_of(S, {}, may, sm, good, 1, say=q); assert out is not None and B["stop"] is None; KNOBS["early"].update(seconds=30., share=0.); out, B = all_of(S, cp(), may, sm, bad, 1, say=q); assert out is not None and B["unwritten"] == sum(w["why"] not in WHY[:2] for w in B["windows"]) > 0 and not out["net"].any() and out["sheet"].any()
    finally:
        KNOBS["early"].update(was)


def selftest(weights=None, others=0, say=say, jobs=None, five=False):
    """G0 -> whether it may go on (the free checks raise; the nine looks say GO or not)"""
    import cv2
    cv2.setNumThreads(1); t0 = time.time(); jobs = jobs or min(4, os.cpu_count() or 1)      # (its threads, once begun here, would leave the processes made after them waiting for ever)
    small(); say("TRUE DEPTH IN, TRUE DEPTH OUT (marks at their true distances, true cameras, a lens whose middle is off): off half a per cent at 80, and 90% kept of what a witness window looks at, or it fails. Written wrong it must fail:"); exact(say)
    say(f"[{time.time() - t0:3.0f} s] The truth in the net's place, by the marks the photos themselves give and the phone's own cameras: what the marks and the rule of trust let through at best"); L = (("windows", 15, 0, 81), ("siding", 9, 0, 82), ("hedge", 17, 0, 83), ("toward windows", 9, 0, 84)); P, Q, S, by, may, sm = yard(L, jobs, 34.3); stops(P, S, by, may, sm); out, B = all_of(S, by, may, sm, by_grids([p["true"] for p, _ in P], S), jobs, say=lambda *_: None); R = looked_at(L, P, Q, S, out, say); assert R[0]["kept"]["net"] > .7 and R[0]["off"]["net"] < 3 and R[2]["off"]["net"] < 4, R
    k = np.array([p["who"] for p, l in P if l == 0]).ravel() == 0; assert np.abs(pane(P, Q[0], np.flatnonzero(S["part"] == 0))[k] - np.array([p["true"] for p, l in P if l == 0]).ravel()[k]).max() < 1e-3
    t = {}; [t.setdefault(int(k), set()).add(bool(h)) for m in by.values() for k, h in zip(m["track"], m["half"])]; assert len(t) > 50 and all(len(v) == 1 for v in t.values()), "one real mark is of both halves"
    say(f"[{time.time() - t0:3.0f} s] One walk on files, dry:"); on_disk(say, jobs)
    if five:      # (the nine looks by 6.119 (6)'s rule of trust: each look's photos are within 20 s of each other, so the same cells)
        KNOBS.update(close=True)
    if weights is None:
        say(f"learnt_depth selftest OK ({time.time() - t0:.0f} s). THE NINE LOOKS WERE NOT ASKED: no weights were named."); return True
    import learnt_net as LN
    looks = [(k, z, y, s + 1000 * others) for k, z, y, s in (*NINE, *BESIDE)]; say(f"[{time.time() - t0:3.0f} s] " + (f"OTHER SEEDS ({others}): THIS IS NOT G0." if others else "G0, THE NINE LOOKS, of seeds fixed before the net saw any.") + f" Photos {G0['apart']} ft apart; the {G0['ends']} photos at either end of a look are left out; then three more looks, in no rule:"); P, Q, S, by, may, sm = yard(looks, jobs); N = LN.Net(weights, jobs); out, B = all_of(S, by, may, sm, by_net(N, S), jobs, lambda: f"[{time.time() - t0:3.0f} s]", say, early=False); R = looked_at(looks, P, Q, S, out, say); ok, why = word(R[:len(NINE)]); k = lambda y: 100 * np.mean([r["kept"][y] for r in R[:len(NINE)]])  # noqa: E731
    say(f"The nine: kept on average by the net {k('net'):.0f}%, a sheet {k('sheet'):.0f}%, one distance {k('one'):.0f}%, a stretch a photo {k('stretch'):.0f}%."); say(f"[{time.time() - t0:3.0f} s] {'THE WORD ON THESE OTHER SEEDS (not G0)' if others else 'G0'}: {'GO' if ok else 'NO: the tool is mended or the trial stops, and no photo is touched'}. {why}."); return ok


def main(a):
    import argparse
    p = argparse.ArgumentParser(prog="learnt_depth.py", description="see the head of this file"); p.add_argument("--selftest", nargs="?", const="-", metavar="weights"); p.add_argument("--others", type=int, default=0); p.add_argument("--near", action="store_true"); p.add_argument("--sum", metavar="weights"); b = p.add_subparsers(dest="do"); r = b.add_parser("run"); r.add_argument("out"); r.add_argument("--walk", nargs=3, required=True); r.add_argument("--weights"); r.add_argument("--dry"); r.add_argument("--jobs", type=int, default=0); r.add_argument("--again", action="store_true"); r.add_argument("--five", action="store_true"); o = p.parse_args(a)
    import eave_show
    if o.sum:
        import learnt_net as LN
        return eave_show.quietly(lambda: say(f"the weights are the ones of 6.118 ({LN.summed(o.sum)[:12]})"), say)
    if o.selftest:
        ok = selftest(None if o.selftest == "-" else o.selftest, o.others, say, five=o.near)
        raise SystemExit(0 if ok else 3)
    if o.do != "run" or bool(o.weights) == bool(o.dry):
        p.error("run, with --weights or --dry")
    J = eave_show.quietly(lambda: run(o.out, o.walk, o.weights, o.dry, o.jobs, o.again, say, o.five), say)      # (a failure says its class and its lines)
    if J and J["stop"]:
        raise SystemExit(4)


if __name__ == "__main__":
    main(sys.argv[1:])
