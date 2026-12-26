#!/usr/bin/env python3
"""THE WALKS' PICTURE FROM ABOVE LAID ON THE AERIAL PHOTO, WITHOUT A HAND (core session, 2026-12-26; docs/TWIN-TUNING.md 6.74). The bench only: no map and no live step reads it.

The owner, of a lot with old lidar or none: "I guess placing the references manually on aerial imagery is one path... I definitely don't know what to do if the aerial rgb imagery is also out of date".
So: what the walks saw of the ground, seen from above, and the aerial photo of the same lot. Do the two show the same things well enough that a tool finds ONE turn, ONE shift and ONE size that lays the first on the second?

  python -I scan/tools/on_photo.py run <out.json> <mapcloud.bin> <photos dir (on-photo-get.mjs)> [--starts 40] [--jobs 2] [--walk <id>] [--<knob> <v> ..]
  python -I scan/tools/on_photo.py --selftest [quick]
  python -I scan/tools/on_photo.py --table <yards a kind> [<first yard>]        how it does on every kind of made-up yard
      out.json is PRIVATE (it says how the lot lies). The log holds counts and distances: no place, no direction.

WHAT IS TAKEN OF THE WALKS: the dots of the 3D view (mapcloud.bin) that the walks themselves called ground (or a pool), their kind and their colour, a 1 ft square at a time; where tree dots hang over a square it counts less.
NOTHING OF THE LIDAR'S: the file's two grids of kinds (the lidar's, and the map's own, which has the lidar's walls in it) are not read, nor any dot that was placed on the lidar, nor a deck's boards (the map renames a deck's dots by its solids, and those are partly the lidar's).
(What the lidar did do is lay the walks, by the corners: that is the very thing this is judged by, and every start is moved off it before the tool sees it.)
WALLS ARE NOT USED: in a photo a roof leans out by a foot or three and hides the wall; what the walks saw of the ground needs no allowance for it.

WHAT IS MATCHED. Never a colour with a colour: season, light, camera and year differ. Three things, told apart to the end:
  KINDS    how much a square's kind tells about the photo's colour there, whatever that colour is (mutual information of the walks' kinds and the photo's own ten or so colours)
  COLOURS  the same of the walks' own colours in five heaps: blacktop from concrete, dark mulch from pale gravel, which one kind does not tell apart
  EDGES    the lines where the walks' kinds or colours change, against the photo's edges, by which way they run (a line is the same line when its two sides have swapped brightness)
Each is counted in its own spreads over all the places tried, so no weight is fitted; the three are added.
HOW: every shift up to 19 ft, turn up to 12 deg and size up to 5% on a coarse grid, the best twenty places followed down to an inch or two.
WHEN IT SAYS IT IS SURE (else it STANDS DOWN and says nothing), by its own numbers alone; all of them are needed:
  peak     the best place stands so many spreads over the common place
  lead     and so many over the best place elsewhere (a place 50 ft out lies over 5 ft differently): a fence or paving that repeats fails here.
           And that lead has to be a share of the peak itself, 0.15, or 0.35 where the runner-up is itself as good as a right place mostly is (over 14): a row of like houses, where the neighbour's
           may even fit better than one's own if one's own was made over since the photo
  chance   and so many over the best that can be had with the walks' picture turned over like a page, or turned half round: what a wrong picture gets by luck in the same search.
           (Let go where the lead is over 3, seven halves agree and all three cues do: a lot with its drive in the middle looks much the same turned over, and fits so too)
  halves   the lot cut in two, four ways: each half asked alone, over every shift the search had; at least so many of the eight put the picture within 4 ft of the same place
  cues     at least two of the three, each asked alone, within 4 ft of the same place
  edge     the place is well inside what was searched (19 ft, 11.5 deg, 5%). Where there is nothing right to find, the best of what is wrong is mostly at the very end of the search
SEVERAL PHOTOS: the one with the most in hand over its own bars, by the middle of all the starts, is taken for the lot; never by the judge. One whose place is only guessed from the map's save waits behind the others.

THE JUDGE (the rule of 6.74, written before this was built): 40 planted moves by a fixed seed (shift up to 16 ft, turn up to 10 deg, size up to 4%), one common shift taken out and said.
  MIND: all 40 starts look at one lot and one photo, and one wrong place found 40 times is swallowed by the one common shift. So a PASS is
  not said bare. Beside it stand the common shift (over 3 ft it is not to be believed until another photo puts the lot in the same place), how far apart the photos put the lot, the rule's word with the
  photo chosen start by start (as one use would have to), and how often it is sure of the SAME photo 75 ft away, where nothing is right. The rule's own word is never changed by them.

MADE-UP YARDS, one start each, not the ones the bars were set on (3001 to 3070, 4001 to 4060 for the last two): sure of all, sure and over 5 ft out, how far out 50 ft from the middle at 50 / 80 / worst, ft:
    a plain yard 20 of 20, 0, 0.4 / 0.8 / 1.0            leaf on, 0.6 m, near infrared 18 of 20, 0, 0.6 / 0.7 / 1.2      walks bent 1.5 ft 12 of 12, 0, 0.6 / 0.8 / 1.4 (*)
    half the garden made over 16 of 20, 0, 0.4 / 0.6 / 1.6    leaf on, 0.6 m, slid 2 ft, bent, made over 13 of 20, 0, 2.3 / 2.8 / 3.9 (the 2 ft slide in it)
    wooded, a third of the dots' names wrong, leaves lying 11 of 20, 0, 0.7 / 1.1 / 2.1      the same with the photo in leaf at 0.6 m 2 of 12, 0 (*)      narrow strips on one side 7 of 14, 0, 0.8 / 0.9 / 1.1 (*)
    (*: among the yards the lead's share was chosen on)
KNOWN TO FOOL IT:
    ANOTHER LOT'S PHOTO, about 1 in 100: sure at 3 of 220 such lots here and 1 of 119 of another hand's, with peak 9 to 14, 7 or 8 halves and all three cues. No bar here stops it without losing right answers. But it is not
    steady: such lots asked from all 40 starts answered 4, 9, 14 and 19 of them, where a plain right one answers 34 to 40. So in use: several starts, and two photos that agree
    A ROW OF LIKE HOUSES 21 to 28 ft wide, one's own garden made over since the photo: it was sure of the neighbour's at 7 of 80 starts before the lead had to be a share of the peak, 0 of 450 (118 sure) after. Wider houses than the search
    reaches cannot be told from it by anything here but "75 ft away" and the common shift
    It STANDS DOWN on a photo from before the house (0 of 90 sure), beds that repeat (0 of 20), much plain lawn, and where one's own drive is newer than the photo and the neighbour's lies beside it (0 of 30).
  A made-up yard is kinder than a real one."""
import gzip
import json
import math
import os
import sys

import numpy as np
from numba import njit

FT, SQ = .3048, .3048
KNOBS = dict(reach=19.0, turn=12.0, size=.05, step=2.0, dturn=2.0, dsize=.025, heaps=10, q=.15, tops=20, tree=.4,         # the search
             peak=6.0, lead=1.2, part=.15, rival=14.0, clean=.35, chance=1.2, clear=3.0, halves=6, cues=2, near=4.0, least=1500, on=.75, far=19.0, turned=11.5, sized=.05)                                   # when it is sure
KINDS = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 11: 5}        # turf, low plants, porous, paved, rock, pool (ground_labels.py KIND_NAMES). No deck: surfaces.py renames a deck's dots by the map's solids, partly the lidar's (built-on-map-apply)
NK, NC, EVERY = 6, 5, 50 * FT


# ---------------------------------------------------------------- the walks' picture
def read_cloud(path):
    """The dots of the 3D view (surfaces.py write_cloud), without its two grids: -> east, north, kind, used, rgb, height over the ground (m)"""
    b = gzip.decompress(open(path, "rb").read()); n = int.from_bytes(b[4:8], "little"); h = json.loads(b[8:8 + n]); at = [8 + n + -(8 + n) % 4]

    def part(count, kind="u1"):
        a = np.frombuffer(b, kind, count, at[0]); at[0] += a.nbytes + -a.nbytes % 4; return a
    N, g = h["n"], h["grid"]; pos = part(3 * N, "<i2").reshape(-1, 3); col = part(4 * N).reshape(-1, 4); used = part(N)
    part(g["w"] * g["h"]); part(g["w"] * g["h"]); over = part(N)          # (the map's kinds and the lidar's: passed over unread)
    return dict(e=pos[:, 0] / 100. + h["middle"][0], n=pos[:, 1] / 100. + h["middle"][1], kind=col[:, 3].copy(), used=used.copy(), rgb=col[:, :3].copy(), over=over.astype(np.float32) / 10)


def heaps(X, k, seed=0, rounds=25):
    """Rows of X in k heaps by likeness (k-means, its first middles spread out, always the same for the same rows). -> middles"""
    r = np.random.default_rng(seed); S = X[r.choice(len(X), min(len(X), 6000), replace=False)] if len(X) > 6000 else X; M = [S[0]]
    for _ in range(k - 1):
        d = np.min([((S - m) ** 2).sum(1) for m in M], 0); s = d.sum(); M.append(S[r.choice(len(S), p=d / s)] if s > 0 else S[0])
    M = np.array(M, float)
    for _ in range(rounds):
        i = ((S[:, None] - M[None]) ** 2).sum(2).argmin(1)
        for j in range(k):
            if (i == j).any():
                M[j] = S[i == j].mean(0)
    return M


def heap_of(X, M):
    out = np.zeros(len(X), np.int8)
    for a in range(0, len(X), 200000):
        out[a:a + 200000] = ((X[a:a + 200000, None] - M[None]) ** 2).sum(2).argmin(1)
    return out


def tints(C):
    """Colours as what is left when a camera's gain is out: brightness (its root), and red and blue against green; the photo's near infrared too. (n, 3|4) 0..255 -> (n, 3|4)"""
    C = np.maximum(np.asarray(C, float), 1.); L = C[:, :3].mean(1); out = [np.sqrt(L) * 1.2, 40 * np.log(C[:, 0] / C[:, 1]), 40 * np.log(C[:, 2] / C[:, 1])]
    return np.c_[tuple(out)] if C.shape[1] == 3 else np.c_[tuple(out) + (20 * np.log(C[:, 3] / C[:, 0]),)]


def lines(F, seen, sig, cell):
    """Which way the things in the layers F (h, w, k) change, and how much: the squares of their slopes added as numbers of twice the angle, so that both ways across a line are one. seen: where F is known. -> complex (h, w)"""
    from scipy.ndimage import gaussian_filter as G
    s = sig / cell; m = G(seen.astype(np.float32), s); z = np.zeros(seen.shape, np.complex64)
    for k in range(F.shape[2]):
        a = G(np.where(seen, F[..., k], 0).astype(np.float32), s) / np.maximum(m, 1e-3); gy, gx = np.gradient(a); z += (gx + 1j * gy) ** 2
    z = np.where(m > .72, z, 0); r = np.abs(z); return np.where(r > 0, z / np.maximum(np.sqrt(r), 1e-9), 0)      # (as long as the slope itself, not its square)


def asked(kind, used, over):
    """Which dots the picture reads at all: -> the ground, the trees over it"""
    return ((used == 1) & np.isin(kind, (1, 2, 3, 4, 5))) | ((used < 4) & (kind == 11) & (over < 2.5)), np.isin(kind, (6, 12)) & (over > 2.) & (used != 4)


def picture(e, n, kind, used, rgb, over, K):
    """The walks' picture: squares of ground with a kind, a colour heap and a weight, and its lines. All in the frame the dots came in."""
    ok, tr = asked(kind, used, over)
    if ok.sum() < 50:
        return None
    x0, y0 = np.floor(e[ok].min() / SQ) * SQ - 6 * SQ, np.floor(n[ok].min() / SQ) * SQ - 6 * SQ
    W, H = int((e[ok].max() - x0) / SQ) + 8, int((n[ok].max() - y0) / SQ) + 8
    if W * H > 4e6:
        return None
    at = lambda m: ((n[m] - y0) / SQ).astype(int) * W + ((e[m] - x0) / SQ).astype(int)      # noqa: E731
    i = at(ok); lut = np.zeros(256, int); lut[list(KINDS)] = list(KINDS.values()); V = np.zeros((H * W, NK), np.float32); np.add.at(V, (i, lut[kind[ok]]), 1.)
    num = V.sum(1); lit = rgb[ok].astype(int).sum(1) > 0; nl = np.bincount(i[lit], minlength=H * W)
    C = np.stack([np.bincount(i[lit], rgb[ok][lit][:, c].astype(float), H * W) for c in range(3)], 1) / np.maximum(nl, 1)[:, None]
    inside = tr & (e >= x0) & (n >= y0) & (e < x0 + W * SQ) & (n < y0 + H * SQ); T = np.bincount(at(inside), minlength=H * W) > 2
    V = V.reshape(H, W, NK); seen = (num > 0).reshape(H, W)
    from scipy.ndimage import uniform_filter
    Vs = uniform_filter(V / np.maximum(V.sum(2, keepdims=True), 1), (3, 3, 1)); k1 = Vs.argmax(2)                    # (a square by itself is often misnamed: with its neighbours)
    t = tints(C); got = (nl > 0)
    if got.sum() > 200:
        t = (t - np.median(t[got], 0)) / np.maximum(t[got].std(0), 1e-3); hc = np.where(got, heap_of(t, heaps(t[got], NC)), -1)
    else:
        hc = np.full(H * W, -1)
    P = Vs / np.maximum(Vs.sum(2, keepdims=True), 1e-6); tt = np.where(got[:, None], np.clip(t, -3, 3), 0).reshape(H, W, 3)
    out = dict(x=[], y=[])
    r, c = np.nonzero(seen); out.update(x=x0 + (c + .5) * SQ, y=y0 + (r + .5) * SQ, k=k1[r, c].astype(np.int8), c=hc.reshape(H, W)[r, c].astype(np.int8), w=np.where(T.reshape(H, W)[r, c], K["tree"], 1.).astype(np.float32))
    E = []
    for sig in (.75, .4):
        z = lines(P, seen, sig, SQ); a = np.abs(z); top = np.percentile(a[seen], 95) if seen.any() else 1.; zc = lines(tt, seen & got.reshape(H, W), sig, SQ); b = np.abs(zc); topc = np.percentile(b[seen], 95) or 1.
        z = z / max(top, 1e-6) + .5 * zc / max(topc, 1e-6); r, c = np.nonzero(np.abs(z) > .25); E.append((x0 + (c + .5) * SQ, y0 + (r + .5) * SQ, z[r, c].astype(np.complex64)))
    out["E"] = E; out["mid"] = np.array([out["x"].mean(), out["y"].mean()]); return out


# ---------------------------------------------------------------- the photo
def photo(im, A, box, K):
    """An aerial photo on squares of q metres over the box (x0, y0, x1, y1), rows south to north. im (h, w, 3|4), A (2, 3): the map's metres to its pixels. -> its colours in heaps, its lines"""
    from scipy.ndimage import gaussian_filter as G, map_coordinates
    q = K["q"]; x0, y0, x1, y1 = box; W, H = int((x1 - x0) / q), int((y1 - y0) / q); X, Y = np.meshgrid(x0 + (np.arange(W) + .5) * q, y0 + (np.arange(H) + .5) * q)
    u = A[0][0] * X + A[0][1] * Y + A[0][2] - .5; v = A[1][0] * X + A[1][1] * Y + A[1][2] - .5; px = 1 / math.sqrt(abs(A[0][0] * A[1][1] - A[0][1] * A[1][0])); h, w = im.shape[:2]
    s = max(0., .22 / px - .3); on = (u >= 0) & (v >= 0) & (u <= w - 1) & (v <= h - 1); black = map_coordinates((im.max(2) == 0).astype(np.float32), [v, u], order=0, mode="nearest") > 0
    F = np.stack([map_coordinates(G(im[..., c].astype(np.float32), s) if s > .2 else im[..., c].astype(np.float32), [v, u], order=1, mode="nearest") for c in range(im.shape[2])], 2); on &= ~black
    if on.sum() < 2000:
        return None
    t = tints(F.reshape(-1, F.shape[2])); o = on.ravel(); t = (t - np.median(t[o], 0)) / np.maximum(t[o].std(0), [1.2] + [2.] * (t.shape[1] - 1)); t = np.clip(t, -4, 4)
    L = np.where(o, heap_of(t, heaps(t[o], K["heaps"])), -1).reshape(H, W).astype(np.int8); g = []
    for sig in (.75, .4):
        z = lines(t.reshape(H, W, -1), on, max(sig, .7 * px), q); a = np.abs(z); m = G(a, 4 / q) + .5 * np.median(a[on]) + 1e-6; g.append((z / (a + m)).astype(np.complex64))   # (against its own surroundings: a hedge's hard shadow is not worth ten soft edges)
    return dict(x0=x0, y0=y0, q=q, L=L, g=g, px=px)


# ---------------------------------------------------------------- the score
@njit(cache=False)
def many(x, y, k, c, w, ex, ey, er, ei, L, gr, gi, x0, y0, q, P, nk, nc, nl):
    """For each place P (a cos, a sin, east, north): kinds and photo colours, walk colours and photo colours (mutual information), lines, and the share of the squares on the photo"""
    out = np.zeros((len(P), 4)); H, W = L.shape; a = np.zeros((nk, nl)); b = np.zeros((nc, nl)); tot = w.sum(); te = 1e-9
    for i in range(len(ex)):
        te += math.hypot(er[i], ei[i])
    for p in range(len(P)):
        co, si, tx, ty = P[p]; a[:] = 0; b[:] = 0; on = 0.
        for i in range(len(x)):
            u = int((co * x[i] - si * y[i] + tx - x0) / q); v = int((si * x[i] + co * y[i] + ty - y0) / q)
            if u < 0 or v < 0 or u >= W or v >= H:
                continue
            l = L[v, u]
            if l < 0:
                continue
            on += w[i]; a[k[i], l] += w[i]
            if c[i] >= 0:
                b[c[i], l] += w[i]
        for m, z in ((0, a), (1, b)):
            s = z.sum()
            if s > 0:
                r = z.sum(1); t = z.sum(0); f = 0.
                for i in range(z.shape[0]):
                    for j in range(nl):
                        if z[i, j] > 0:
                            f += z[i, j] * math.log(z[i, j] * s / (r[i] * t[j]))
                out[p, m] = f / s
        n2 = co * co + si * si; c2 = (co * co - si * si) / n2; s2 = 2 * co * si / n2; f = 0.
        for i in range(len(ex)):
            u = int((co * ex[i] - si * ey[i] + tx - x0) / q); v = int((si * ex[i] + co * ey[i] + ty - y0) / q)
            if u < 0 or v < 0 or u >= W or v >= H:
                continue
            f += (c2 * er[i] - s2 * ei[i]) * gr[v, u] + (s2 * er[i] + c2 * ei[i]) * gi[v, u]
        out[p, 2] = f / te; out[p, 3] = on / tot
    return out


def score(S, I, P, fine, pick=None):
    """The three cues at each place P (turn rad, ln size, east, north: about the picture's own middle)"""
    P = np.atleast_2d(P); s = np.exp(P[:, 1]); co, si = s * np.cos(P[:, 0]), s * np.sin(P[:, 0]); m = S["mid"]; Q = np.c_[co, si, P[:, 2] + m[0], P[:, 3] + m[1]]
    j = 1 if fine else 0; ex, ey, ez = S["E"][j]; g = I["g"][j]; sl = slice(0, None, 1 if fine else 3) if pick is None else pick(S["x"], S["y"]); se = slice(0, None, 1 if fine else 3) if pick is None else pick(ex, ey)          # (every third square on the coarse grid)
    return many(S["x"][sl] - m[0], S["y"][sl] - m[1], S["k"][sl], S["c"][sl], S["w"][sl], ex[se] - m[0], ey[se] - m[1], ez[se].real, ez[se].imag, I["L"], g.real, g.imag, I["x0"], I["y0"], I["q"], Q, NK, NC, int(I["L"].max()) + 1)


def spreads(R):
    """Each cue's common value and its spread over places tried"""
    o = R[R[:, 3] > .3] if (R[:, 3] > .3).sum() > 50 else R; m = np.median(o[:, :3], 0); return m, np.maximum(1.4826 * np.median(np.abs(o[:, :3] - m), 0), 1e-4)


def add(R, sp, K, only=None):
    z = (R[:, :3] - sp[0]) / sp[1]; z = z @ np.array([1., .7, 1.]) / 1.58 if only is None else z[:, only]; return np.where(R[:, 3] >= K["on"], z, -9.)


def apart(a, b):
    """How differently two places put a thing 50 ft from the middle, at worst (m)"""
    d = np.asarray(a) - np.asarray(b); return np.hypot(d[..., 2], d[..., 3]) + EVERY * np.hypot(d[..., 0], d[..., 1])


def grid(K):
    r, st = K["reach"] * FT, K["step"] * FT; a = np.arange(-math.floor(r / st), math.floor(r / st) + 1) * st; E, N = np.meshgrid(a, a); o = np.hypot(E, N) <= r + .01
    th = np.radians(np.arange(-K["turn"], K["turn"] + .01, K["dturn"])); sz = np.arange(-K["size"], K["size"] + 1e-6, K["dsize"]); E, N = E[o], N[o]
    return np.array([(t, s, e, n) for t in th for s in sz for e, n in zip(E, N)])


def follow(S, I, p, sp, K):
    """Down to the inch from a coarse place: a step each way in each of the four, halved when none is better"""
    d = np.array([math.radians(1.), .01, .35, .35]); p = np.array(p, float); f = add(score(S, I, p, True), sp, K)[0]; D = np.r_[np.eye(4), -np.eye(4)]
    lim = np.array([math.radians(K["turn"] + 2), K["size"] + .01])
    while d[2] > .035:
        Q = np.vstack([p + D * d, p + np.random.default_rng(1).normal(0, .8, (8, 4)) * d]); Q[:, 0] = np.clip(Q[:, 0], -lim[0], lim[0]); Q[:, 1] = np.clip(Q[:, 1], -lim[1], lim[1])
        g = add(score(S, I, Q, True), sp, K); j = g.argmax()
        if g[j] > f + 1e-6:
            p, f = Q[j], g[j]
        else:
            d = d / 2
    return p, f


def search(S, I, K, tops=None):
    """-> [(place, score)] best first, no two of them within 3 ft of one another; the spreads; and the best place that puts something 50 ft out over 5 ft differently from the best of all"""
    G = grid(K); z = add(score(S, I, G, False), spreads(score(S, I, G[::7], False)), K); G2 = np.random.default_rng(5).choice(len(G), 500, replace=False); sp = spreads(score(S, I, G[G2], True)); o = np.argsort(-z)[:4000]; pk = []
    for i in o:
        if z[i] > -9 and all(apart(G[i], G[j]) > 4 * FT for j in pk):
            pk.append(i)
            if len(pk) >= (tops or K["tops"]):
                break
    L = sorted((follow(S, I, G[i], sp, K) for i in pk), key=lambda t: -t[1]); out = []
    for p, f in L:
        if all(apart(p, a) > 3 * FT for a, _ in out):
            out.append((p, f))
    if tops or not out:
        return out, sp, 0.
    # THE RUNNER-UP is looked for by itself, since the best twenty may all run together into one: the best places over 8 ft away, followed down; what runs back into the best is none
    p0 = out[0][0]; two = [f for p, f in out if apart(p, p0) > 5 * FT]; far = []
    for i in o:
        if z[i] > -9 and apart(G[i], p0) > 8 * FT and all(apart(G[i], G[j]) > 4 * FT for j in far):
            far.append(i)
            if len(far) >= 6:
                break
    two += [f for p, f in (follow(S, I, G[i], sp, K) for i in far) if apart(p, p0) > 5 * FT] + [float(add(score(S, I, G[far], True), sp, K).max())] * bool(far)
    return out, sp, max(two, default=0.)


def turned_over(S, how):
    """The walks' picture turned over like a page (0), upside down (1) or half round (2): the same kinds, the same strips, the wrong picture"""
    a, b = ((-1, 1), (1, -1), (-1, -1))[how]; m = S["mid"]; f = lambda x, y: (m[0] + a * (x - m[0]), m[1] + b * (y - m[1])); x, y = f(S["x"], S["y"])      # noqa: E731
    return {**S, "x": x, "y": y, "E": [(*f(ex, ey), ez if a * b > 0 else np.conj(ez)) for ex, ey, ez in S["E"]]}


def lay(S, I, K):
    """THE ANSWER. S: the walks' picture; I: the photo. -> {place, sure, why, and its own numbers}; the place moves the picture as it came, about its own middle"""
    if S is None or I is None or len(S["x"]) < K["least"]:
        return dict(sure=False, why="too little ground", place=None, hand=-9.)
    L, sp, two = search(S, I, K)
    if not L:
        return dict(sure=False, why="off the photo", place=None, hand=-9.)
    p, f = L[0]; luck = max((search(turned_over(S, h), I, K, 8)[0] or [(0, 0.)])[0][1] for h in range(3))
    # (every shift the search could have found, about where it STARTED, not about the answer: a look-alike 24 ft from the answer is asked for too)
    r = K["reach"] * FT; a = np.arange(-r, r + .01, .4); E, N = np.meshgrid(a, a); o = np.hypot(E, N) <= r + .3; E, N = np.r_[p[2], E[o]], np.r_[p[3], N[o]]; Q = np.c_[np.full(len(E), p[0]), np.full(len(E), p[1]), E, N]; m = S["mid"]
    def off(R, only=None):          # (how far from the answer the best of all the shifts lies, by these squares or this cue alone)
        j = add(R, spreads(R), {**K, "on": K["on"] * .8}, only).argmax(); return math.hypot(E[j] - p[2], N[j] - p[3]) / FT
    whole = score(S, I, Q, True); cue = [off(whole, j) for j in range(3)]; half = []
    for w in range(4):
        c, s = math.cos(w * math.pi / 4), math.sin(w * math.pi / 4); cut = np.median(c * (S["x"] - m[0]) + s * (S["y"] - m[1]))
        half += [off(score(S, I, Q, True, lambda x, y, g=g: g * (c * (x - m[0]) + s * (y - m[1]) - cut) > 0)) for g in (1, -1)]
    R = dict(place=p, peak=f, lead=f - two, chance=f - luck, halves=int(sum(h <= K["near"] for h in half)), cues=int(sum(c <= K["near"] for c in cue)), half=half, cue=cue)
    # (a lot that looks much the same turned over fits turned over too: "chance" is let go where the lead is long, seven halves of eight agree and all three cues do)
    good = dict(peak=f - K["peak"], lead=R["lead"] - max(K["lead"], K["clean" if two > K["rival"] else "part"] * f), chance=max(R["chance"] - K["chance"], min(R["lead"] - K["clear"], (R["halves"] - 7) / 2., R["cues"] - 3.)), halves=(R["halves"] - K["halves"]) / 2., cues=float(R["cues"] - K["cues"])); no = [k for k, v in good.items() if v < 0]
    if abs(p[0]) > math.radians(K["turned"]) or abs(p[1]) > K["sized"] or math.hypot(p[2], p[3]) > K["far"] * FT:
        no.append("edge")
    R["sure"] = not no; R["why"] = ", ".join(no) or "sure"
    R["hand"] = float(min(good.values())) - 9. * ("edge" in no); return R


# ---------------------------------------------------------------- the judge: the rule of 6.74
def plants(n, seed=674):
    """The planted moves of the rule: shift up to 16 ft (evenly over the disc), turn up to 10 deg, size up to 4%"""
    r = np.random.default_rng(seed); d, a = 16 * FT * np.sqrt(r.random(n)), 2 * np.pi * r.random(n)
    return np.c_[np.radians(r.uniform(-10, 10, n)), np.log1p(r.uniform(-.04, .04, n)), d * np.cos(a), d * np.sin(a)]


def moved(p, mid, x, y):
    s = math.exp(p[1]); c, i = s * math.cos(p[0]), s * math.sin(p[0]); x, y = x - mid[0], y - mid[1]; return c * x - i * y + p[2] + mid[0], i * x + c * y + p[3] + mid[1]


def one(D, I, plant, mid, K):
    """One start: the DOTS moved (so that the squares are made afresh and tell nothing of the move), the tool asked, and where a ring 50 ft round the lot's middle comes to lie less where it was. -> its answer"""
    e, n = moved(plant, mid, D["e"], D["n"]); S = picture(e, n, D["kind"], D["used"], D["rgb"], D["over"], K); R = lay(S, I, K)
    if R["place"] is not None:
        t = np.arange(16) * np.pi / 8; ring = np.c_[np.r_[0, EVERY * np.cos(t)] + mid[0], np.r_[0, EVERY * np.sin(t)] + mid[1]]; x, y = moved(plant, mid, ring[:, 0], ring[:, 1]); x, y = moved(R["place"], S["mid"], x, y)
        R["off"] = np.c_[x, y] - ring; R["turn"] = math.degrees(R["place"][0] + plant[0]); R["size"] = float(R["place"][1] + plant[1])
    return R


def judged(Rs, say=print):
    """THE RULE, WORD FOR WORD: of 40 it answers at least 32; of those it answers 80 in 100 put a place 50 ft from the lot's middle within 2.5 ft; none it calls sure is over 5 ft out; one common shift taken out and said.
    An answer is one it is sure of: it has no other kind. A start's place 50 ft out is the WORST of 16 round the ring."""
    A = [r for r in Rs if r["sure"]]; n = len(Rs); need = math.ceil(.8 * n)
    if not A:
        say(f"    answers {0} of {n} (the rule asks {need}): it stands down.   NOT TOLD"); return "NOT TOLD", dict(answers=0, enough=False, half=False)
    c = np.median([r["off"][0] for r in A], 0); err = np.array([np.hypot(*(r["off"][1:] - c).T).max() for r in A]) / FT; near = (err <= 2.5).mean(); bad = int((err > 5).sum()); com = float(np.hypot(*c)) / FT
    v = "FAILS" if bad else "NOT TOLD" if len(A) < need else "PASS" if near >= .8 else "FAILS"
    say(f"    answers {len(A)} of {n} (the rule asks {need}); of those {100 * near:.0f} in 100 put a place 50 ft out within 2.5 ft (it asks 80); sure and over 5 ft out: {bad} (it asks 0).   {v}")
    say(f"    a place 50 ft out, the answers: {' / '.join(f'{x:.1f}' for x in np.percentile(err, (50, 80, 100)))} ft out (50 / 80 / worst); turn off {np.median(np.abs([r['turn'] for r in A])):.1f} deg, size off {100 * np.median(np.abs([r['size'] for r in A])):.1f}% in the middle")
    say(f"    the one common shift taken out: {com:.1f} ft." + (" MIND: photo and lidar stand 1 to 2 ft apart on most lots, so a shift this long may be ONE WRONG PLACE FOUND EVERY TIME, which the rule cannot see." if com > 3 else ""))
    return v, dict(answers=len(A), enough=len(A) >= need and not bad, half=2 * len(A) >= n and not bad, near=near, bad=bad, common=com, at=c, err=err)


def told(name, Rs, say=print):
    q = lambda k: " / ".join(f"{x:.1f}" for x in np.percentile([r[k] for r in Rs if r["place"] is not None] or [0.], (20, 50, 80))); why = {}      # noqa: E731
    for r in Rs:
        for w in ([] if r["sure"] else r["why"].split(", ")):
            why[w] = why.get(w, 0) + 1
    say(f"  {name}: by its own measure (20 / 50 / 80 in 100 of the starts): peak {q('peak')}, lead {q('lead')}, chance {q('chance')}, halves {q('halves')} of 8, cues {q('cues')} of 3" + (f"; stood down for: {', '.join(f'{k} {v}' for k, v in sorted(why.items(), key=lambda t: -t[1]))}" if why else ""))


G = {}          # what the workers read of their parent (the dots and the photos: handed over by the fork, not a copy a start)


def _go(a):
    return one(G["D"], G["I"][a[0]], a[1], G["mid"], G["K"])


def ask(D, Is, todo, mid, K, jobs):
    """The starts in todo [(which photo, plant)], several at once. (A worker killed for memory ends the run; it does not hang it.)"""
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    G.update(D=D, I=Is, mid=mid, K=K)
    with ProcessPoolExecutor(jobs, mp_context=get_context("fork")) as pool:
        return list(pool.map(_go, todo))


def nowhere(D, S0, load, box, Ps, mid, K, jobs, say):
    """WHERE NOTHING IS RIGHT: the same walks and starts asked of the same photo as it lies 75 ft away, in eight directions by turns, so that the right place is over 35 ft outside the search. How often is it sure there?
    That is the lot's own rate of being fooled, by its own street and its neighbours' gardens, which no made-up yard tells. -> (starts sure, starts, places that fooled it, places) or None"""
    Is = []
    for w in range(8):
        d = 75 * FT * np.array([math.cos(w * math.pi / 4), math.sin(w * math.pi / 4)]); I = load(d)
        if I is not None:
            u, v = ((S0["x"] - I["x0"]) / I["q"]).astype(int), ((S0["y"] - I["y0"]) / I["q"]).astype(int)
            if (I["L"][np.clip(v, 0, I["L"].shape[0] - 1), np.clip(u, 0, I["L"].shape[1] - 1)] >= 0).mean() > .95:
                Is.append(I)
    if len(Is) < 4:
        say(f"  WHERE NOTHING IS RIGHT, 75 ft away: not asked, the photo reaches that far in {len(Is)} of 8 directions only"); return None
    Rs = ask(D, Is, [(i % len(Is), p) for i, p in enumerate(Ps)], mid, K, jobs); told("WHERE NOTHING IS RIGHT, the same photo 75 ft away", Rs, say); fooled = {i % len(Is) for i, r in enumerate(Rs) if r["sure"]}
    say(f"    sure on {sum(r['sure'] for r in Rs)} of {len(Rs)} starts, at {len(fooled)} of {len(Is)} such places (none is right)"); return sum(r["sure"] for r in Rs), len(Rs), len(fooled), len(Is)


def beliefs(v, own, others, null, single):
    """WHAT THE RULE CANNOT SEE, said beside its word and never in place of it. own, others: judged()'s numbers; null: nowhere()'s; single: the rule's word with the photo chosen start by start. -> the reasons not to believe a PASS yet"""
    if v != "PASS":
        return []
    # (a photo speaks for the place when it passes the rule's count itself; against it from half its starts. One whose own place is guessed does neither)
    far = [(float(np.hypot(*(o["at"] - own["at"]))) / FT, o["enough"]) for o in others if o["answers"] and not o.get("guessed") and (o["enough"] or o["half"])]; no = []
    if own["common"] > 3 and not any(d <= 3 and full for d, full in far):
        no.append(f"its one common shift is {own['common']:.1f} ft and no other photo puts the lot in the same place")
    if any(d > 4 for d, _ in far):
        no.append(f"another photo puts the lot {max(far)[0]:.1f} ft elsewhere")
    if null is None or null[2]:
        no.append("not asked where nothing is right" if null is None else f"sure at {null[2]} of {null[3]} places where nothing is right")
    if single == "FAILS":
        no.append("the photo chosen start by start, as one use would, it FAILS")
    return no


def heap(Rs):
    """What the best places say whether sure or not: the most of the starts that agree on the middle within 2 ft of one of them -> how many, how far (ft) from the corners' laying, the size's 20 / 50 / 80 in 100"""
    B = [r for r in Rs if r["place"] is not None]
    if not B:
        return None
    a = np.array([r["off"][0] for r in B]); d = np.hypot(*(a[:, None] - a[None]).transpose(2, 0, 1)) <= 2 * FT; k = d[d.sum(1).argmax()]; z = np.expm1([r["size"] for r, o in zip(B, k) if o]); return dict(n=int(k.sum()), of=len(Rs), ft=float(np.hypot(*np.median(a[k], 0))) / FT, size=np.percentile(z, (20, 50, 80)).tolist())


def on_grid(folder, j, to):
    """A photo in grey (near infrared where it has it) on the grid of the lidar's picture, north up, for on-photo-check.mjs"""
    import cv2
    if not os.path.exists(f"{folder}/grid.json"):
        return
    G = json.load(open(f"{folder}/grid.json")); im = cv2.imdecode(np.fromfile(f"{folder}/{j['file']}", np.uint8), cv2.IMREAD_COLOR); A = np.array(j["A"], float)
    X, Y = np.meshgrid(G["e0"] + (np.arange(G["W"]) + .5) * G["cell"], G["n1"] - (np.arange(G["H"]) + .5) * G["cell"]); u, v = (A[i, 0] * X + A[i, 1] * Y + A[i, 2] - .5 for i in (0, 1))
    g = im[..., 2] if j.get("nir") else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); s = max(0., .5 * G["cell"] * math.sqrt(abs(np.linalg.det(A[:, :2]))) - .5); g = cv2.GaussianBlur(g, (0, 0), s) if s > .3 else g
    o = cv2.remap(g, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(to, np.dstack([o, o, o, np.full_like(o, 255)]))


def run(out, cloud, folder, K, starts=40, jobs=2, walk=None, say=print):
    import cv2
    with gzip.open(cloud) as fh:
        fh.read(4); ids = [str(w.get("id", "")) for w in json.loads(fh.read(int.from_bytes(fh.read(4), "little"))).get("walks", [])]
    if walk and ids and not any(walk in i for i in ids):
        say(f"  MIND: walk {walk}, whose map the photos are asked for, is none of the made map's walks. ANOTHER LOT? (pack= is to be a walk of the same lot as made=)")
    D = read_cloud(cloud); keep = np.logical_or(*asked(D["kind"], D["used"], D["over"])); D = {k: x[keep] for k, x in D.items()}; J = json.load(open(f"{folder}/photos.json")); S0 = picture(**D, K=K)
    if S0 is None or len(S0["x"]) < K["least"]:
        say(f"  TOO LITTLE GROUND in the walks' picture ({0 if S0 is None else len(S0['x']):,} sq ft; it asks {K['least']:,}): the lot is NOT TOLD"); return "NOT TOLD"
    mid = S0["mid"]; r = np.hypot(S0["x"] - mid[0], S0["y"] - mid[1]); names = ("turf", "low plants", "bare ground, mulch or gravel", "paving", "rock", "pool"); cnt = np.bincount(S0["k"], minlength=NK)
    say(f"  THE WALKS' PICTURE: {len(S0['x']):,} sq ft of ground ({', '.join(f'{names[i]} {cnt[i]:,}' for i in np.argsort(-cnt) if cnt[i])}), 80% of it within {np.percentile(r, 80) / FT:.0f} ft of its middle; {100 * np.mean(S0['w'] < 1):.0f}% under trees")
    pad = (16 + 19 + .16 * r.max() / FT) * FT; box = (S0["x"].min() - pad, S0["y"].min() - pad, S0["x"].max() + pad, S0["y"].max() + pad); Is = []

    def load(j, d=(0., 0.)):            # (d: the photo as it lies that far away, put where the lot's own should be)
        im = cv2.imdecode(np.fromfile(f"{folder}/{j['file']}", np.uint8), cv2.IMREAD_COLOR)
        if im is None:
            return None
        im = im[..., ::-1]; A = np.array(j["A"], float); A[:, 2] += A[:, :2] @ np.asarray(d)
        if j.get("nir"):            # (near infrared, red and green come as red, green and blue: no blue, so green stands in for it)
            im = np.dstack([im[..., 1], im[..., 2], im[..., 2], im[..., 0]])
        return photo(im, A, box, K)
    for j in J["photos"]:
        I = load(j)
        if I is None:
            say(f"  {j['name']}: could not be read, or does not cover the lot"); continue
        Is.append((j, I))
    # THE LIDAR'S OWN GROUND BRIGHTNESS asked as if it were one more photo (2026-12-26): never taken, never beside a PASS; the corners laid the walks on this very lidar, so what it answers is how far and how much too large that LAYING is
    if Is and os.path.exists(f"{folder}/grid.json"):
        G = json.load(open(f"{folder}/grid.json")); c = 1 / G["cell"]; j = dict(name="THE LIDAR'S OWN GROUND BRIGHTNESS", file="lidar.png", A=[[c, 0., -G["e0"] * c], [0., -c, G["n1"] * c]], lidar=True); I = load(j)
        Is += [(j, I)] if I is not None else []
    if not Is:
        say("  NO PHOTO to be had: the lot is NOT TOLD"); return "NOT TOLD"
    Ps = plants(starts); score(S0, Is[0][1], np.zeros((1, 4)), True); got = []          # (made ready once, before there are several of it)
    for j, I in Is:
        Rs = ask(D, [I], [(0, p) for p in Ps], mid, K, jobs); got.append(Rs); told(f"{j['name']}, {I['px']:.2f} m a pixel", Rs, say)
    # A PHOTO WHOSE PLACE IS ONLY WORKED OUT FROM THE MAP'S SAVE is taken only when no other answers half its starts
    hand = [float(np.median([r["hand"] for r in Rs])) for Rs in got]; true = [i for i, (j, _) in enumerate(Is) if not j.get("lidar")]; firm = [i for i in true if not Is[i][0].get("guessed")]; pool = firm if any(hand[i] >= 0 for i in firm) else true; best = max(pool, key=lambda i: hand[i])
    say(f"  THE PHOTO TAKEN, by its own measure: {Is[best][0]['name']}. JUDGED BY THE CORNERS' LAYING (not the truth):"); v, own = judged(got[best], say); others = []
    for i, (j, _) in enumerate(Is):
        if i != best:
            say(f"  beside it, not taken, {j['name']}:"); q = judged(got[i], say)[1]
            if not j.get("lidar"):
                others.append({**q, "guessed": j.get("guessed")})
            if q["answers"] and own["answers"]:
                say(f"    it puts the lot {np.hypot(*(q['at'] - own['at'])) / FT:.1f} ft from where the photo taken puts it")
    single = v
    if len(pool) > 1:
        say("  HAD THE PHOTO BEEN CHOSEN START BY START, as a single use has to:"); single = judged([max((got[i][n] for i in pool), key=lambda r: r["hand"]) for n in range(starts)], say)[0]
    null = nowhere(D, S0, lambda d: load(Is[best][0], d), box, Ps, mid, K, jobs, say) if v == "PASS" else None
    S = lay(S0, Is[best][1], K); no = beliefs(v, own, others, null, single); A = [r for r in got[best] if r["sure"]]
    each = []
    for i, ((j, _), Rs) in enumerate(zip(Is, got)):          # (for on-photo-check.mjs: each photo on the lidar picture's own grid, and what was answered on it. A size is signed: over 0, the photo has the lot larger than the corners' laying)
        A = [r for r in Rs if r["sure"]]; each.append(dict(name=j["name"], answers=len(A), at=np.median([r["off"][0] for r in A], 0).tolist() if A else None, turn=float(np.median([r["turn"] for r in A])) if A else 0., size=float(np.expm1(np.median([r["size"] for r in A]))) if A else 0., near=heap(Rs))); on_grid(folder, j, f"{folder}/on-{i}.png")
    json.dump(dict(v=3, each=each, what="the walks' picture on the photo: turn (rad), ln size, metres east and north, about mid", photo=Is[best][0]["name"], verdict=v, believed=v == "PASS" and not no, doubts=no, common_ft=own.get("common"), nothing_right=null, mid=mid.tolist(),
                   answers=None if not A else [math.radians(np.median([r["turn"] for r in A])), float(np.median([r["size"] for r in A])), *np.median([r["off"][0] for r in A], 0).tolist()],          # (the middle of the sure answers, each from its own start)
                   from_the_corners_laying_itself=dict(no_test="this search started at the judge's own place", sure=bool(S["sure"]), why=S["why"], place=None if S["place"] is None else np.asarray(S["place"]).tolist(), own={k: float(S[k]) for k in ("peak", "lead", "chance", "halves", "cues") if k in S})), open(out, "w"))
    say(f"  THE LOT: {v}" + (f" by the rule, common shift {own['common']:.1f} ft" if own["answers"] else "") + ("" if v != "PASS" else ", and no warning beside it" if not no else f". NOT TO BE BELIEVED YET: {'; '.join(no)}")); return v


# ---------------------------------------------------------------- made-up yards
TURF, PLANT, BARE, PAVE, STONE, DECK, POOL, ROOF, DARK, WILD = range(10)          # (DARK: blacktop, paving to the walks; WILD: meadow before the house)
CASES = {"plain": {}, "leaf on, walked in winter": dict(leaf=1, dorm=1), "0.6 m grain": dict(px=.6), "leaf on, 0.6 m, near infrared": dict(leaf=1, px=.6, nir=1, dorm=1), "photo slid 2 ft": dict(slide=2.), "dormant photo, drive and lawn alike": dict(dormphoto=1),
         "half the garden made over since": dict(change=1), "walks bent 1.5 ft": dict(bend=1.5), "narrow strips, one side of the house": dict(few=1), "all of it at once": dict(leaf=1, dorm=1, px=.6, slide=2., bend=1., change=1),
         "wooded, leaves on the ground, poor names": dict(woods=1, poor=1, dorm=1, bend=1.), "the same, photo in leaf, 0.6 m": dict(woods=1, poor=1, dorm=1, bend=1., leaf=1, px=.6),
         "PHOTO FROM BEFORE THE HOUSE": dict(before=1), "BEDS THAT REPEAT, little else": dict(repeat=1), "ONE STRAIGHT PATH, nothing else": dict(lawn=2), "NOTHING BUT LAWN": dict(lawn=1), "ANOTHER LOT'S PHOTO": dict(other=1),
         "TOWN HOUSES 24 ft wide, our patio newer": dict(row=1), "town houses, our patio and bed newer": dict(row=2), "own drive newer, a neighbour's beside it": dict(drive=1)}


def yard(seed, repeat=0, lawn=0, woods=0):
    """A lot from above on 0.15 m squares, 120 m a side. -> kinds (h, w), trees [(x, y, r)], the house's box and its height"""
    r = np.random.default_rng(seed); q, n = .15, 800; X, Y = np.meshgrid((np.arange(n) + .5) * q - 60, (np.arange(n) + .5) * q - 60); M = np.zeros((n, n), np.uint8); a, b = r.uniform(5, 8), r.uniform(4, 6); tilt = r.uniform(-.5, .5)
    U, V = math.cos(tilt) * X + math.sin(tilt) * Y, -math.sin(tilt) * X + math.cos(tilt) * Y; box = lambda x0, x1, y0, y1: (U > x0) & (U < x1) & (V > y0) & (V < y1)      # noqa: E731
    front = -b - r.uniform(8, 14); wob = lambda k, s: s * np.sin(U / r.uniform(1.5, 4) + r.uniform(0, 6)) + s * np.sin(V / r.uniform(1.5, 4) + k)      # noqa: E731
    if lawn:
        M[:] = TURF
        if lawn == 2:
            M[box(-60, 60, -b - 4, -b - 2.5)] = PAVE
    elif repeat:
        for i in range(-12, 13):            # (a fence's bays, or raised beds in a row, 8 ft on centre, the whole length of the strip)
            M[box(i * 2.44 - .5, i * 2.44 + .7, -b - 5, -b - 2.5) | box(i * 2.44 - .5, i * 2.44 + .7, b + 2.5, b + 5)] = BARE
    else:
        M[box(-60, 60, front - 7, front)] = DARK; M[box(-60, 60, front + 1.2, front + 2.7)] = PAVE            # street and pavement
        dx, dw = (a - 3) * r.choice([-1, 1]) + r.uniform(-.5, .5), r.uniform(1.4, 2.8); M[box(dx - dw, dx + dw, front - .1, -b)] = r.choice([PAVE, DARK])        # drive
        wx = -np.sign(dx) * r.uniform(0, 2.5); M[box(min(wx, dx), max(wx, dx), -b - 2.6, -b - 1.4) | box(wx - .6, wx + .6, -b - 2.6, -b)] = PAVE            # walk to the door
        M[box(-a + r.uniform(0, 3), a - r.uniform(2, 6), b, b + r.uniform(2.5, 5))] = r.choice([PAVE, DECK, PAVE])
        for _ in range(r.integers(3, 7)):       # beds round the house and in the lawn
            cx, cy = r.uniform(-a - 6, a + 6), r.choice([-1, 1]) * r.uniform(b, b + 9); sx, sy = r.uniform(1, 4), r.uniform(.7, 1.8); k = ((U - cx + wob(1, .3)) / sx) ** 2 + ((V - cy) / sy) ** 2 < 1; M[k & (M == TURF)] = r.choice([BARE, PLANT, BARE])
        if r.random() < .3:
            M[(U - r.uniform(-4, 4)) ** 2 + (V - b - 9) ** 2 < 7] = POOL
        for s in (-1, 1):
            M[box(s * (a + 12) - 5, s * (a + 12) + 5, -b, b)] = ROOF
    trees = [(r.uniform(-28, 28), r.uniform(-24, 24), r.uniform(1.5, 4.5)) for _ in range(r.integers(4, 11) * (4 if woods else 1))]; house = box(-a, a, -b, b); M[house] = ROOF; seen = M.copy()
    if woods:                    # (leaves lie on half the lawn, and some on the paving, the day it is walked: not in the photo, taken another year)
        from scipy.ndimage import gaussian_filter as G
        g = G(r.normal(size=(n, n)).astype(np.float32), 14); g /= g.std(); seen[(g > 0) & (M == TURF)] = BARE; seen[(g > .9) & (M != ROOF)] = BARE
    return dict(M=M, seen=seen, trees=[t for t in trees if not house[int((t[1] + 60) / q), int((t[0] + 60) / q)]], a=a, b=b, tilt=tilt, h=r.uniform(3, 7), q=q, house=house)


def look_alike(seed, row=0, drive=0, wide=7.3):
    """Yards made to fool it (6.74, the attack of 2026-12-26), as walked and as in the photo. row: houses 24 ft wide with the same patio, path and bed each, ours changed since. drive: ours is newer than the photo, the neighbour's lies beside it"""
    r = np.random.default_rng(seed); q, n = .15, 800; X, Y = np.meshgrid((np.arange(n) + .5) * q - 60, (np.arange(n) + .5) * q - 60); a, b, tilt = r.uniform(5, 8), r.uniform(4, 6), r.uniform(-.5, .5); U, V = math.cos(tilt) * X + math.sin(tilt) * Y, -math.sin(tilt) * X + math.cos(tilt) * Y
    box = lambda x0, x1, y0, y1: (U > x0) & (U < x1) & (V > y0) & (V < y1); W = np.full((n, n), TURF, np.uint8); T = []      # noqa: E731
    if row:
        a = wide / 2 - .05; house = box(-a, a, -b, b); roof = box(-60, 60, -b, b)
        for x in np.arange(-9, 10) * wide:
            for x0, x1, y0, y1, k in ((-2, .3, b, b + 3, PAVE), (-.4, .3, b + 3, b + 8, PAVE), (1, 2.2, b + 1, b + 4, BARE), (-.6, .6, -b - 7, -b, PAVE)):
                W[box(x + x0, x + x1, y0, y1)] = k
        W[roof] = ROOF; P = W.copy(); P[box(-2, .3, b, b + 3)] = TURF; P[box(1, 2.2, b + 1, b + 4) & (row > 1)] = TURF
    else:
        front = -b - r.uniform(5, 9); W[box(-60, 60, front - 7, front)] = DARK; W[box(-60, 60, front + 1.2, front + 2.7)] = PAVE; s = r.choice([-1, 1]); x, w, d, k = s * (a - 2.5), r.uniform(1.4, 2.4), r.uniform(3, 5.5), r.choice([PAVE, DARK]); house = roof = box(-a, a, -b, b)
        for _ in range(4):
            cx, cy = r.uniform(-a - 4, a + 4), r.choice([-1, 1]) * r.uniform(b, b + 7); W[(((U - cx) / r.uniform(1, 3)) ** 2 + ((V - cy) / r.uniform(.7, 1.8)) ** 2 < 1) & (W == TURF)] = r.choice([BARE, PLANT])
        P = W.copy(); W[box(x - w, x + w, front - .1, -b)] = k; P[box(x + s * d - w, x + s * d + w, front - .1, -b)] = k; W[house] = P[house] = ROOF; T = [(r.uniform(-28, 28), r.uniform(-24, 24), r.uniform(1.5, 4)) for _ in range(2)]
    y = lambda M, h: dict(M=M, seen=M, trees=T, a=a, b=b, tilt=tilt, h=4., q=q, house=h); return y(W, house), y(P, roof)      # noqa: E731


def from_above(Y, seed, px=.12, leaf=0, dormphoto=0, slide=0., nir=0, before=0, change=0):
    """The aerial photo of a yard: its own season, sun and camera; roofs lean, crowns and shadows hide the ground. -> picture, the map's metres to its pixels"""
    from scipy.ndimage import gaussian_filter as G, shift as SH, zoom
    r = np.random.default_rng(seed + 9000); q, M = Y["q"], Y["M"].copy(); n = len(M); X, Z = np.meshgrid((np.arange(n) + .5) * q - 60, (np.arange(n) + .5) * q - 60); blot = lambda s: (lambda g: g / g.std())(G(r.normal(size=(n, n)).astype(np.float32), s / q))      # noqa: E731
    if before:
        M[:] = WILD; M[blot(5.) > .8] = BARE; M[blot(3.) > 1.2] = PLANT; w = r.uniform(0, 3); M[np.abs(math.cos(w) * X + math.sin(w) * Z - 6) < 1.5] = BARE           # (a field with a track through it)
    if change:
        side = r.choice([-1, 1]); k = (side * X > 2) & ~np.isin(M, (ROOF, DARK)) & (Z > -8); N = np.where(blot(2.) > .9, BARE, TURF).astype(np.uint8); M[k] = N[k]
    green = (72, 100, 52, 165) if not dormphoto else (150, 138, 104, 135)
    C = np.array([green, (60, 82, 48, 150), (118, 96, 76, 100), (172, 166, 156, 150), (130, 128, 124, 120), (128, 104, 84, 110), (70, 140, 170, 30), (112, 106, 104, 95), (88, 88, 92, 75), (120, 118, 72, 140)], float); C *= r.uniform(.85, 1.15, (10, 1)) * r.uniform(.94, 1.06, (10, 4))
    F = C[M] * (1 + .07 * blot(2.) + .05 * blot(.3))[..., None]; ang = r.uniform(0, 2 * np.pi); sun = r.uniform(.5, 1.6)
    if not before:                           # the roof leans out over the ground on one side
        la, ll = r.uniform(0, 2 * np.pi), r.uniform(0, .13) * Y["h"]; roof = SH(Y["house"].astype(np.float32), (ll * math.sin(la) / q, ll * math.cos(la) / q), order=0) > .5; F[Y["house"] & ~roof] = C[ROOF] * .6; F[roof] = C[ROOF] * (1 + .15 * blot(1.)[roof][:, None])
    dark = np.zeros((n, n), bool)
    for x, y, rad in Y["trees"] if not before else [(r.uniform(-30, 30), r.uniform(-30, 30), 3.) for _ in range(6)]:
        rad = rad * (1.15 if leaf else 1.); e = rad * (1 + .18 * np.sin(5 * np.arctan2(Z - y, X - x) + x)); k = np.hypot(X - x, Z - y) < e; h = 2.2 * rad * sun
        kd = np.hypot(X - x - h * math.cos(ang), Z - y - h * math.sin(ang)) < e; dark |= kd if leaf else kd & (blot(.25) > .6)
        if leaf:
            F[k] = (np.array([48, 74, 38, 185.]) * r.uniform(.85, 1.2))[None] * (1 + .28 * blot(.35)[k][:, None])
        else:
            F[k] *= np.where(blot(.2)[k] > .7, .62, .97)[:, None]
    if not before:
        for t in np.linspace(.1, 1, 12):
            dark |= SH(Y["house"].astype(np.float32), (t * Y["h"] * sun * math.sin(ang) / q, t * Y["h"] * sun * math.cos(ang) / q), order=0) > .5
        dark &= ~Y["house"]
    F *= np.where(dark, .42, 1.)[..., None]; F = np.stack([G(F[..., c], .45 * px / q) for c in range(4)], 2) * r.uniform(.8, 1.2); f = q / px; F = np.stack([zoom(F[..., c], f, order=1, grid_mode=True, mode="nearest") for c in range(4)], 2)
    F += r.normal(0, 4, F.shape); d = r.uniform(0, 2 * np.pi); sh = slide * FT * np.array([math.cos(d), math.sin(d)]); im = np.clip(F, 1, 255).astype(np.uint8); k = len(im) / 120.
    return (im if nir else im[..., :3]), np.array([[k, 0, (60 + sh[0]) * k], [0, k, (60 + sh[1]) * k]])


def walked(Y, seed, dorm=0, bend=.5, few=0, poor=0):
    """What the walks' dots of that yard look like: strips round the house and down the front, kinds misnamed in patches, the phone's own exposure drifting, and the whole of it bent by a slow wander (feet at 80 in 100)"""
    from scipy.ndimage import gaussian_filter1d as G1, gaussian_filter as G
    r = np.random.default_rng(seed + 5000); a, b, q, M = Y["a"], Y["b"], Y["q"], Y["seen"]; n = len(M); ct, st = math.cos(Y["tilt"]), math.sin(Y["tilt"]); walks = []
    for _ in range(1 if few else 3):
        g = r.uniform(1.5, 6.5); t = np.linspace(0, 1, 500); s = np.array([(-a - g, -b - g), (a + g, -b - g), (a + g, b + g), (-a - g, b + g), (-a - g, -b - g)]); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]; t = t * cum[-1] * (.45 if few else r.uniform(.7, 1)) + (r.uniform(0, .3) * cum[-1])
        u = np.interp(t % cum[-1], cum, s[:, 0]) + G1(r.normal(0, 12, 500), 14); v = np.interp(t % cum[-1], cum, s[:, 1]) + G1(r.normal(0, 12, 500), 14); walks.append(np.c_[u, v])
    if not few:
        v = np.linspace(-b - 2, -b - 11, 120); walks.append(np.c_[r.uniform(-a, a) + G1(r.normal(0, 8, 120), 12), v])
    out = []
    for w in walks:
        far = r.uniform(2.2, 4.2); m = len(w) * 90; i = r.integers(0, len(w), m); d, h = far * np.sqrt(r.random(m)), r.uniform(0, 2 * np.pi, m); u, v = w[i, 0] + d * np.cos(h), w[i, 1] + d * np.sin(h)
        ok = ~((np.abs(u) < a + .1) & (np.abs(v) < b + .1)); c0 = w[i]; ok &= ~((np.abs(c0[:, 0]) < a) & (np.abs(c0[:, 1]) < b)); u, v, i = u[ok], v[ok], i[ok]; x, y = ct * u - st * v, st * u + ct * v
        gain = np.exp(np.stack([G1(r.normal(0, 1.2, len(w)), 25) for _ in range(1)], 1) + .12 * np.stack([G1(r.normal(0, 1, len(w)), 25) for _ in range(3)], 1)); wx, wy = (G1(r.normal(0, 1, len(w) + 400), 60)[200:-200] for _ in range(2)); k = bend * FT / 1.4 / max(np.percentile(np.hypot(wx, wy), 80), 1e-6)
        out.append((x, y, gain[i], k * wx[i] + r.normal(0, .05, len(i)), k * wy[i] + r.normal(0, .05, len(i))))
    x, y, gn, bx, by = (np.concatenate([o[j] for o in out]) for j in range(5)); c, ro = ((x + 60) / q).astype(int), ((y + 60) / q).astype(int); ok = (c >= 0) & (ro >= 0) & (c < n) & (ro < n); x, y, gn, bx, by, c, ro = (z[ok] for z in (x, y, gn, bx, by, c, ro)); T = M[ro, c]; T = np.where(T == ROOF, TURF, T)
    lut = np.array([1, 2, 3, 4, 5, 9, 11, 8, 4, 1]); kind = lut[T]; ns = G(r.normal(size=(n, n)).astype(np.float32), 5); ns /= ns.std(); nw = G(r.normal(size=(n, n)).astype(np.float32), 9); nw /= nw.std()
    swap = np.array([0, 2, 3, 2, 1, 3, 4, 7, 8, 4, 6, 11]); bad = ns[ro, c] > (.75 if poor else 1.35); kind = np.where(bad, swap[kind], kind); one_ = r.random(len(kind)) < (.25 if poor else .08); kind = np.where(one_, r.integers(1, 5, len(kind)), kind)
    C = np.array([(148, 136, 100) if dorm else (90, 120, 62), (110, 104, 74), (104, 82, 62), (170, 166, 160), (128, 126, 122), (140, 116, 92), (90, 150, 180), (0, 0, 0), (84, 84, 88), (120, 118, 72)], float)
    rgb = np.clip(C[T] * gn * (1 + .1 * nw[ro, c] + .1 * r.normal(size=len(T)))[:, None], 1, 255).astype(np.uint8); used = np.where(kind == 9, 2, 1).astype(np.uint8); E = [[x + bx, y + by, kind, used, rgb, np.zeros(len(x))]]
    for tx, ty, rad in Y["trees"]:              # (what of the crowns the walks saw: dots overhead)
        k = np.hypot(x - tx, y - ty) < rad * r.uniform(.5, 1); k &= r.random(len(k)) < .5; E.append([(x + bx)[k], (y + by)[k], np.full(k.sum(), 6), np.zeros(k.sum(), np.uint8), rgb[k], np.full(k.sum(), 4.)])
    j = [np.concatenate([o[i] for o in E]) for i in range(6)]; return dict(e=j[0], n=j[1], kind=j[2].astype(np.uint8), used=j[3], rgb=j[4], over=j[5].astype(np.float32))


def made(seed, case, K):
    """-> the dots, the photo made ready, the lot's middle"""
    o = dict(CASES[case]); w, d = o.pop("row", 0), o.pop("drive", 0); Y, Z = look_alike(seed, w, d) if w or d else (yard(seed, o.pop("repeat", 0), o.pop("lawn", 0), o.pop("woods", 0)),) * 2; D = walked(Y, seed, o.pop("dorm", 0), o.pop("bend", .5), o.pop("few", 0), o.pop("poor", 0)); im, A = from_above(yard(seed + 777) if o.pop("other", 0) else Z, seed, **o)
    S = picture(**D, K=K); m = S["mid"]; p = 21.; return D, photo(im, A, (S["x"].min() - p, S["y"].min() - p, S["x"].max() + p, S["y"].max() + p), K), m


def table(n, first, K, starts=3, say=print, cases=None, jobs=1):
    """Every kind of yard, n of each, some starts of each (every start's true place is known: no common shift is taken out but the photo's own slide). -> rows"""
    import time
    rows = []
    for case in cases or CASES:
        t = time.time(); Rs = []
        for s in range(first, first + n):
            D, I, m = made(s, case, K); Rs += [one(D, I, p, m, K) for p in plants(starts, 100 + s)]
        slack = 2. if "slide" in CASES[case] else 0.; err = np.array([np.hypot(*r["off"][1:].T).max() / FT if r["place"] is not None else 99. for r in Rs]); ok = np.array([r["sure"] for r in Rs]); rows.append((case, Rs, err, ok))
        good = err <= 5 + slack; say(f"  {case:40s} sure {ok.sum():3d} of {len(Rs)}, of those over 5 ft out {int((ok & ~good).sum())}, {' / '.join(f'{x:.1f}' for x in (np.percentile(err[ok], (50, 80, 100)) if ok.any() else []))} ft; the best place right, sure or not: {int(good.sum())}   "
                                    + " ".join(f"{k} {np.median([r[k] for r in Rs if r['place'] is not None]):.1f}" for k in ("peak", "lead", "chance", "halves", "cues")) + f"   {time.time() - t:.0f} s")
    return rows


def selftest(quick=False):
    import tempfile
    import cv2
    K = dict(KNOBS)
    # the moves undo one another, and stay inside what the rule says
    P = plants(40); assert np.hypot(P[:, 2], P[:, 3]).max() <= 16 * FT and np.degrees(np.abs(P[:, 0])).max() <= 10 and np.abs(np.expm1(P[:, 1])).max() <= .04 and (plants(40) == P).all()
    # the rule's own words, on answers made up
    ring = np.c_[np.zeros(17), np.zeros(17)]; ans = lambda d, sure=True: dict(sure=sure, why="", place=1, off=ring + d, turn=0., size=0.)      # noqa: E731
    out = np.zeros((17, 2)); out[1] = (3 * FT, 0); far = np.zeros((17, 2)); far[1] = (6 * FT, 0); q = lambda s: None      # noqa: E731
    assert judged([ans((.6, 0))] * 32 + [ans(0, False)] * 8, q)[0] == "PASS" and judged([ans(0)] * 31 + [ans(0, False)] * 9, q)[0] == "NOT TOLD" and judged([ans(0, False)] * 40, q)[0] == "NOT TOLD"
    assert judged([ans(0)] * 39 + [ans(far)], q)[0] == "FAILS" and judged([ans(0)] * 31 + [ans(out)] * 9, q)[0] == "FAILS" and judged([ans(0)] * 32 + [ans(out)] * 8, q)[0] == "PASS" and judged([ans(far), ans(0, False), ans(0, False)], q)[0] == "FAILS"
    said = []; judged([ans((3., 0))] * 40, said.append); assert any("MIND" in s for s in said)
    # a PASS is not said bare: a long common shift, a photo that disagrees, a place where it is sure of what is not there
    N = lambda x, enough=True, half=True: dict(answers=40, enough=enough, half=half, common=abs(x), at=np.array([x * FT, 0.]))      # noqa: E731
    assert not beliefs("PASS", N(1.), [], (0, 40, 0, 8), "PASS") and len(beliefs("PASS", N(8.), [], (0, 40, 0, 8), "PASS")) == 1 and not beliefs("PASS", N(8.), [N(7.)], (0, 40, 0, 8), "PASS") and not beliefs("FAILS", N(8.), [], None, "FAILS")
    assert len(beliefs("PASS", N(1.), [N(9.)], (0, 40, 0, 8), "PASS")) == 1 and not beliefs("PASS", N(1.), [N(9., False, False)], (0, 40, 0, 8), "PASS") and not beliefs("PASS", N(1.), [{**N(9.), "guessed": True}], (0, 40, 0, 8), "PASS") and len(beliefs("PASS", N(1.), [], (5, 40, 1, 8), "FAILS")) == 2 and len(beliefs("PASS", N(1.), [], None, "PASS")) == 1
    # nothing of the lidar's gets in: a file whose two grids of kinds, and whose dots placed on the lidar, and deck dots, are nonsense gives the very same picture
    D, I, mid = made(3, "plain", K); n = len(D["e"]); r = np.random.default_rng(0); m0 = [round(float(v), 2) for v in mid]; pics = []

    def cloud(path, junk):
        k = np.r_[D["kind"], np.where(np.arange(junk) % 2, 9, 4).astype(np.uint8)]; N = len(k); pos = np.c_[np.r_[D["e"], r.uniform(-9, 9, junk)] - m0[0], np.r_[D["n"], r.uniform(-9, 9, junk)] - m0[1], np.zeros(N)]; g = dict(i0=0, j0=0, w=31, h=17, cellM=.3048); pad = lambda b: b + b"\0" * (-len(b) % 4)      # noqa: E731
        h = json.dumps(dict(v=3, middle=m0, n=N, grid=g, walks=[dict(id="1796000000001", n=N)])).encode(); a = lambda x: pad(np.asarray(x).tobytes())      # noqa: E731
        b = pad(b"MCL1" + np.uint32(len(h)).tobytes() + h) + a(np.round(pos * 100).astype("<i2")) + a(np.c_[np.r_[D["rgb"], np.zeros((junk, 3), np.uint8)], k].astype(np.uint8)) + a(np.r_[D["used"], np.where(np.arange(junk) % 2, 2, 4)].astype(np.uint8)) \
            + a(r.integers(0, 9, 31 * 17, np.uint8)) + a(r.integers(0, 9, 31 * 17, np.uint8)) + a(np.r_[np.round(D["over"] * 10), np.zeros(junk)].astype(np.uint8)) + a(np.ones(N, np.uint8))
        with gzip.open(path, "wb") as f:
            f.write(b)
    with tempfile.TemporaryDirectory() as d:
        for i, junk in enumerate((0, 5000)):
            cloud(f"{d}/{i}.bin", junk); pics.append(picture(**read_cloud(f"{d}/{i}.bin"), K=K))
        assert all(np.array_equal(pics[0][k], pics[1][k]) for k in "xykcw"), "something placed on the lidar got into the picture"
        # the whole of it from files, two photos: the good one is taken, by the tool's own measure, over one from before the house
        for i, c in enumerate(("PHOTO FROM BEFORE THE HOUSE", "leaf on, 0.6 m, near infrared")):
            o = {k: v for k, v in CASES[c].items() if k != "dorm"}; im, A = from_above(yard(3), 3, **o); cv2.imwrite(f"{d}/p{i}.png", (im[..., [3, 0, 1]] if o.get("nir") else im)[..., ::-1]); o["A"] = A.tolist(); pics.append(dict(name=f"photo {i}", file=f"p{i}.png", A=A.tolist(), nir=bool(o.get("nir"))))
        json.dump(dict(photos=pics[2:]), open(f"{d}/photos.json", "w")); said = []; v = run(f"{d}/o.json", f"{d}/0.bin", d, K, starts=4, jobs=1, walk="1796000000002", say=said.append); o = json.load(open(f"{d}/o.json"))
        assert v != "FAILS" and o["photo"] == "photo 1" and np.hypot(*o["answers"][2:]) < 2 * FT and any("ANOTHER LOT?" in s for s in said) and said[-1].startswith(f"  THE LOT: {v} by the rule, common shift "), (v, o, said)
        assert v != "PASS" or o["nothing_right"][1] == 4 and o["believed"] == (o["nothing_right"][0] == 0), (o, said)
    # a row of like houses 24 ft wide: two starts that were sure of the neighbour's (the attack of 2026-12-26)
    for s, i in ((1, 0), (6, 3)):
        D, I, m = made(s, "TOWN HOUSES 24 ft wide, our patio newer", K); R = one(D, I, plants(5, 700 + s)[i], m, K); assert not (R["sure"] and np.hypot(*R["off"][0]) > 5 * FT), "sure of the house next door"
    # yards: right where there is something to go by, silent where there is not
    n = 1 if quick else 4; T = {c: (err, ok) for c, _, err, ok in table(n, 41, K, starts=1, cases=["leaf on, walked in winter", "all of it at once", "PHOTO FROM BEFORE THE HOUSE", "BEDS THAT REPEAT, little else", "ANOTHER LOT'S PHOTO", "NOTHING BUT LAWN"] if quick else None)}
    for c, (err, ok) in T.items():
        assert not (ok & (err > (7 if "slide" in CASES[c] else 5))).any(), f"sure and wrong: {c}"
    print("on_photo: the self-test passed.")


if __name__ == "__main__":
    a = sys.argv[1:]; K = dict(KNOBS); rest, kw, i = [], {}, 1
    if a[:1] == ["--selftest"]:
        selftest(a[1:] == ["quick"]); sys.exit(0)
    if a[:1] == ["--table"]:
        table(int(a[1]), int(a[2]) if len(a) > 2 else 1, K); sys.exit(0)
    while i < len(a):
        if a[i] in ("--starts", "--jobs"):
            kw[a[i][2:]] = int(a[i + 1]); i += 2
        elif a[i] == "--walk":
            kw["walk"] = a[i + 1]; i += 2
        elif a[i].startswith("--") and a[i][2:] in KNOBS and i + 1 < len(a):
            K[a[i][2:]] = type(KNOBS[a[i][2:]])(float(a[i + 1])); i += 2
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["run"] and len(rest) == 3 and not any(r.startswith("--") for r in rest):
        run(*rest, K, **kw); sys.exit(0)
    print("on_photo: run <out.json> <mapcloud.bin> <photos dir> [--starts n] [--jobs n] [--walk <id>] [--<knob> <v>] | --selftest [quick] | --table <n> [<first>]"); sys.exit(1)
