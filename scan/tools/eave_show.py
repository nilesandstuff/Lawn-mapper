#!/usr/bin/env python3
"""
THE PHOTOS OF THE ROOF EDGES THE TOOL MISSED, DRAWN TO BE LOOKED AT (core session, 2026-12-29; docs/TWIN-TUNING.md 6.88 (17)).
Counts could not say why the names of these feet make no line. So the photos are looked at: the feet that are at stake and still
have no edge (eave_missed.py part_1) are joined into stretches, the best looks at each are picked, and each photo is drawn beside
itself with the held wall and every line the run has there.

    eave_missed.py run ... --show <folder> --most <n>        that run's own step: <folder>/photo-01.jpg .. and index.json
    python -I scan/tools/eave_show.py pack <tar> [<tar> <tar>] <cert.pem> <out file>      the kept tars locked into ONE file
    python -I scan/tools/eave_show.py --selftest [pack | whole] [folder]                  (folder: the made-up pictures are left there)

PRIVATE. The owner said yes to one batch of about 40 photos, locked, and taken away again. So: MOST photos in all, held here and
again when they are packed; each photo shrunk to the 288 x 640 the tools use; on it a photo's number, a stretch's number, feet and
inches, and nothing else. No place, bearing, photo name, walk or hour is on a picture, in index.json or in the log, and a failure
says its class and the lines of these tools it came through, and none of its words (they can hold a file's name).
IT READS AND CHANGES NOTHING: no kept result, no map, no word and no number of the frozen rules. The lidar has no part in it.
"""
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT = .3048
MOST = 40                          # photos in the whole batch, all runs together: what the owner said yes to
W_, H_, BIG = 288, 640, 1.5        # a photo as the tools have it, and how much larger it is drawn (from those same pixels)
GAP, BESIDE, ALIKE = 3.01, 1.5, 15 # one stretch: ft from foot to foot along the wall (so 2 may be missing), ft in or out, degrees
TALL, OVER, UNDER = 26, 5, 3       # ft: how high the wall is drawn; what a look should hold over the names' end, and under it
SHORT = 3                          # ft: a stretch from this on gets a photo of its own if there are enough
ON = 2.                            # ft either side of the wall's plane that is called "on it"
NEAR = 20.                         # ft: lines so near a stretch are drawn with it
HID = 3.                           # ft before what the deepest fifth of the photos have there: this photo looks at another thing, and not at that wall
TWIN, WORTH = (3, 15), .25         # ft and degrees: two photos so near one another say one thing; and what a photo has to add to be taken at all (ft of a full look)

RGB = dict(sky=(90, 170, 255), tree=(60, 200, 60), building=(255, 90, 70), outline=(255, 70, 50), wall=(255, 255, 255), end=(255, 0, 0),
           front=(255, 150, 0), on=(40, 90, 255), behind=(190, 255, 40), other=(190, 190, 190), top=(0, 0, 0), measured=(0, 230, 0), carried=(255, 230, 0), names=(0, 235, 235), one=(255, 0, 230), best=(255, 255, 255))
ink = lambda k: RGB[k][::-1]       # (opencv has blue first)  # noqa: E731


def say(s):
    print(s, flush=True)


def quietly(what, say=say):
    """Do it; a failure is told by its class, and by the lines of these tools it came through (they are public), for its words, and Python's own account of it, can hold a photo's name"""
    try:
        return what()
    except Exception as e:
        here = os.path.dirname(os.path.abspath(__file__)); at = [f"{os.path.basename(q.filename)} {q.lineno}" for q in traceback.extract_tb(e.__traceback__) if os.path.dirname(os.path.abspath(q.filename)) == here]
        say(f"IT FAILED: {type(e).__name__}" + (f", by lines {', '.join(at[-4:])}" if at else "") + ". Its words are not told here: they can hold what a public log may not."); raise SystemExit(1) from None


# ---------------------------------------------------------------- the stretches

def stretches(Q, T, N):
    """Feet of wall (their places, the way along, the way out) -> [feet of one stretch, in order along it], the longest first"""
    left, out = set(range(len(Q))), []
    while left:
        todo = [min(left)]; left.discard(todo[0]); mine = []
        while todo:
            i = todo.pop(); mine.append(i); d = (Q - Q[i]) / FT
            by = (np.abs(d @ T[i]) <= GAP) & (np.abs(d @ N[i]) <= BESIDE) & (N @ N[i] > math.cos(math.radians(ALIKE)))
            for j in sorted(left & set(np.flatnonzero(by).tolist())):
                left.discard(j); todo.append(j)
        mine = np.array(sorted(mine)); out.append(mine[np.argsort(Q[mine] @ T[mine[0]], kind="stable")])
    return sorted(out, key=lambda m: (-len(m), m.min()))


# ---------------------------------------------------------------- which photos

def looks(Q, N, low, end, C, R, l):  # noqa: E741
    """How good a look each photo has at each foot of wall (0 none, to 1), where `end` m over the ground the names end there -> (feet, photos).
    Asked: the wall under that place in the picture, and the 5 ft over it, the more the better; a look that climbs; not along the wall; near.
    Neither what stands before the wall nor whether a name ends there in this photo is asked here: clearer() weighs those"""
    def inside(up):
        X = np.c_[Q, low + end + up * FT][:, None] - C[None]; a = np.einsum("fpi,pij->fpj", X, R); z = np.maximum(a[..., 2], .01)
        u, v = a[..., 0] / z * l[:, 0] + l[:, 2], a[..., 1] / z * l[:, 1] + l[:, 3]
        return (a[..., 2] > .3) & (u > 4) & (u < W_ - 4) & (v > 4) & (v < H_ - 4)
    d = C[None, :, :2] - Q[:, None]; far = np.linalg.norm(d, axis=-1); out = (d * N[:, None]).sum(-1); rise = (low + end)[:, None] - C[None, :, 2]
    over = np.mean([inside(v) for v in range(1, OVER + 1)], 0); face = np.clip((out / np.maximum(far, .01) - .2) / .4, 0, 1)
    climbs = np.clip(rise / np.maximum(far, .01) / .5, .3, 1); near = np.clip(1.4 - far / FT / 60, .4, 1)
    return np.where(inside(0) & inside(-UNDER) & (out > 2 * FT), (.3 + .7 * over) * face * climbs * near, 0.)


def on_wall(p, q, T, N):
    """The photo's cells named building that hold the phone's own depth, seen on the upright plane of a wall through q -> how far along it (ft), how high (m), and how far before that plane (behind: -) what they show lies (ft)"""
    i, j = np.nonzero((p["f"] > 0) & (p["l"] == 1)); az, el, r = p["az"][i], p["els"][j], p["f"][i, j]; u = np.c_[np.sin(az), np.cos(az)]; d = -(u @ N); k = d > .05; u, el, r, d = u[k], el[k], r[k], d[k]; t = (p["C"][:2] - q) @ N / d
    return (p["C"][:2] + t[:, None] * u - q) @ T / FT, p["C"][2] + t * np.tan(el), (p["C"][:2] + (r * np.cos(el))[:, None] * u - q) @ N / FT


def told(ph, Q, T, N, low, end, M):
    """What the photos' own depth says of where the walls are held -> by stretch and photo, how far before the held wall the building lies (ft, the middle of its cells there, from 2 ft up to where the names end; nan: under 10 of them); by foot and photo, the same on that foot's own upright (nan: under 5).
    The smoothed depth is not asked. A wall held in the wrong place shows in this and hardly in a picture"""
    S, B = np.full((len(M), len(ph)), np.nan), np.full((len(Q), len(ph)), np.nan)
    for s, m in enumerate(M):
        q, t, n = Q[m].mean(0), T[m[0]], N[m].mean(0); at = (Q[m] - q) @ t / FT
        for p, f in enumerate(ph):
            d = f["C"][:2] - q; o = d @ n / FT
            if not f.get("deep", True) or f["smooth"] or not 2 < o < 45 or abs(d @ t) / FT > 45 + len(m) / 2:
                continue
            a, z, b = on_wall(f, q, t, n); k = (np.abs(a) < np.abs(at).max() + 1.5) & (z > low[m].min() + 2 * FT) & (z < (low[m] + end[m]).max()); a, z, b = a[k], z[k], b[k]; k = np.abs(a - (at.min() + at.max()) / 2) < (np.ptp(at) + 1) / 2
            if k.sum() > 9:
                S[s, p] = np.median(b[k])
            for i, x in zip(m, at):
                k = (np.abs(a - x) < 1.5) & (z < low[i] + max(end[i], 5 * FT))
                if k.sum() > 4:
                    B[i, p] = np.median(b[k])
    return S, B


def clearer(G, S, B, turn, M):
    """The looks weighed by what each photo has there; none is refused -> (the looks, which feet of which photo are hidden by another wall). A look at another wall that stands before this one counts a fifth; one where the building's name does not end, two fifths; one with no depth there, seven tenths.
    HIDDEN is said against what the deepest fifth of the photos have there, and not against the held wall: that may be held wrong, and is then to be seen"""
    hid = np.zeros(G.shape, bool)
    for s, m in enumerate(M):
        if np.isfinite(S[s]).any():
            hid[m] = np.nan_to_num(B[m], nan=-99.) > np.nanpercentile(S[s], 20) + HID
    return G * np.where(turn, 1, .4) * np.where(hid, .2, np.where(np.isfinite(B), 1, .7)), hid


seen_well = lambda G: (G > 0) & (G > G.max(1, initial=0, keepdims=True) / 3)     # by foot, the photos with a look at least a third as good as its best  # noqa: E731


def picks(M, G, C, Q, most, wall=None):
    """Which photos, each of one stretch -> [(photo, which stretch)], in the stretches' order. M: the stretches (feet), G: looks(), C: where each photo stands, wall: the held wall of each foot (none: all one).
    First every stretch of 3 ft and more its best look, the longest first; then, one by one, whatever shows most feet that have fewer than two looks from places well apart; a third look counts for little, a fourth for nothing, one from beside a photo that is taken for nothing: no more is taken of the owner's photos than says something. A photo counts for every foot of that held wall it shows well, whichever stretch it was taken for (of another wall it has the foot alone drawn)"""
    had = [[] for _ in Q]; got = []; well = seen_well(G); wall = np.zeros(len(Q), int) if wall is None else wall      # (had: by foot, the photos taken of it)

    def worth(s, p):
        w = 0.
        for i in M[s]:
            if well[i, p]:
                w += G[i, p] * (1., .6, .1, 0.)[min(3, len(had[i]))] * min([1., *(apart(i, p, o) for o in had[i])])
        return w

    def apart(i, p, o):
        """How far from one another two photos stand, by feet and by the angle at the wall: 8 ft or 30 degrees is well apart, 3 ft and 15 degrees one place"""
        a, b = C[p, :2] - Q[i], C[o, :2] - Q[i]; turn = math.degrees(abs(math.atan2(a[0] * b[1] - a[1] * b[0], a @ b))); far = np.linalg.norm(a - b) / FT; return 0. if far < TWIN[0] and turn < TWIN[1] else min(1., max(far / 8, turn / 30))

    def take(s, p):
        got.append((p, s)); [had[i].append(p) for i in np.flatnonzero(well[:, p] & np.isin(wall, wall[M[s]]))]
    free = lambda: [p for p in range(len(C)) if p not in {q for q, _ in got} and G[:, p].any()]  # noqa: E731
    for s, m in enumerate(M):
        if len(m) >= SHORT and len(got) < most:
            w = {p: worth(s, p) for p in free()}
            if w and max(w.values()) > 0:
                take(s, max(w, key=lambda p: (w[p], -p)))
    while len(got) < most:
        F = free(); w = {(s, p): worth(s, p) for s in range(len(M)) for p in F if G[M[s], p].any()}
        if not w or max(w.values()) < WORTH:
            break
        take(*max(w, key=lambda k: (w[k], -k[0], -k[1])))
    return sorted(got, key=lambda g: g[1])


# ---------------------------------------------------------------- the run's lines, as pieces

def in_a_row(f):
    """Feet in order -> [(first, last)] of each unbroken run"""
    f = sorted(int(v) for v in f); q = []
    for v in f:
        if q and v - q[-1][1] == 1:
            q[-1][1] = v
        else:
            q.append([v, v])
    return q


def lines_of(S, D):
    """What the run has -> [(kind, end, end, the way out)]: measured (6.84), carried on, by two walks' names, by one walk's"""
    O = []
    for w, x in S["others"]:
        O += [("measured", x["a"] + a * FT * x["d"], x["a"] + (b + 1) * FT * x["d"], x["n"][:2]) for a, b in in_a_row(x["feet"])]
    for (w, x), y in zip(S["K"], S["R"]):
        O += [("carried", x["a"] + a * FT * x["d"], x["a"] + (b + 1) * FT * x["d"], x["n"][:2]) for a, b in in_a_row(y["f"])]
    F = S.get("FB")
    for g in dict.fromkeys(zip(F["wall"].tolist(), F["line"].tolist())) if F is not None and len(F["Q"]) else ():
        k = np.flatnonzero((F["wall"] == g[0]) & (F["line"] == g[1]) & F["once"])
        O += [("names", *ends_of(np.c_[F["Q"][i], F["z"][i]]), F["N"][i[0]]) for i in split(k, F["foot"][k])]
    for v in D.values():
        O += [("one", *ends_of(q["P"][m][i]), q["N"]) for q, m in v for i in split(np.arange(m.sum()), q["foot"][m])]
    return O


def split(k, foot):
    """Those of k whose feet are in a row, together"""
    o = np.argsort(foot, kind="stable"); k, foot = np.asarray(k)[o], np.asarray(foot)[o]; return [q for q in np.split(k, np.flatnonzero(np.diff(foot) > 1) + 1) if len(q)]


def ends_of(P):
    """The middles of feet in a row -> the two ends of the piece, half a foot past the outer ones"""
    d = P[-1] - P[0]; n = np.linalg.norm(d); h = d / n * FT / 2 if n > 1e-6 else np.zeros(3); return P[0] - h, P[-1] + h


# ---------------------------------------------------------------- one photo on the page

class Sheet:
    """A photo shrunk to the tools' own size, the right way up, and that made larger to draw on. Places on the map are put on it by eave_look.py's own sum"""

    def __init__(s, p, raw=None):
        import cv2
        s.cam = [*p["C"], *np.ravel(p["R"]), *p["lens"], p["w"], p["h"]]; side = p["w"] > p["h"]; im = cv2.imdecode(np.frombuffer(open(p["path"], "rb").read() if raw is None else raw, np.uint8), cv2.IMREAD_COLOR)
        if im is None:
            raise ValueError("a photo that cannot be read")
        im = cv2.resize(im, (H_, W_) if side else (W_, H_), interpolation=cv2.INTER_AREA); s.turn = quarter(p["R"]); im = np.rot90(im, s.turn).copy(); s.photo = im; s.h, s.w = (int(v * BIG) for v in im.shape[:2])
        s.plain = cv2.resize(im, (s.w, s.h), interpolation=cv2.INTER_CUBIC); s.im = s.plain.copy(); s.L = np.rot90(p["L"], s.turn); s.p = p

    def lay(s, uv):
        """Places on the stored photo, 0 to 1 -> px of the drawing"""
        u, v = np.asarray(uv, float).T
        for _ in range(s.turn):                    # (np.rot90 turns to the left: what was at the right comes to the top)
            u, v = v, 1 - u
        return np.c_[u * s.w, v * s.h]

    def at(s, X):
        """Places on the map -> px of the drawing, and which are in it"""
        X = np.asarray(X, float).reshape(-1, 3); q = (X - s.p["C"]) @ s.p["R"]; z = np.maximum(q[:, 2], .01); l = s.p["lens"]  # noqa: E741
        uv = np.c_[(q[:, 0] / z * l[0] + l[2]) / s.p["w"], (q[:, 1] / z * l[1] + l[3]) / s.p["h"]]; return s.lay(uv), (q[:, 2] > .3) & ((uv > 0) & (uv < 1)).all(1)

    def stroke(s, a, b, c, wide=1, case=0, dash=0):
        """A straight piece on the map, drawn. case: so much black either side; dash: px"""
        import cv2
        import eave_look as EL
        q = EL.stroke(s.cam, a, b)
        if q is None:
            return False
        A, B = s.lay(q[0]); n = np.linalg.norm(B - A); cuts = np.arange(0, n, 2 * dash) if dash else [0.]; px = lambda v: tuple(int(round(t * 8)) for t in v)  # noqa: E731
        for w, col in ((wide + 2 * case, (0, 0, 0)), (wide, c)) if case else ((wide, c),):
            for t in cuts:
                u, v = (A + (B - A) * (t / n), A + (B - A) * (min(n, t + dash) / n)) if dash else (A, B); cv2.line(s.im, px(u), px(v), col, w, cv2.LINE_AA, 3)
        return True

    def faint(s, draw, much):
        """Whatever is drawn in here lies on the photo by so much of its strength"""
        import cv2
        was = s.im.copy(); draw(); s.im = cv2.addWeighted(s.im, much, was, 1 - much, 0)


def quarter(R):
    """How many quarter turns to the left bring up to the top of a photo. A phone held on its side keeps its picture as its screen had it, lying down; where up is not clearly at a side the photo stays as it is"""
    x, y = R[2, 0], R[2, 1]; return (1 if x > 0 else 3) if abs(x) > 1.5 * abs(y) and abs(x) > .3 else 0      # (the map's up along the picture's right and its down)


def write(im, text, at, size=.45, c=(255, 255, 255), case=True, wide=1):
    import cv2
    at = tuple(int(v) for v in at)
    if case:
        cv2.putText(im, text, at, cv2.FONT_HERSHEY_SIMPLEX, size, (0, 0, 0), wide + 2, cv2.LINE_AA)
    cv2.putText(im, text, at, cv2.FONT_HERSHEY_SIMPLEX, size, c, wide, cv2.LINE_AA)


def depth_by_plane(p, q, n):
    """The photo's cells that hold depth -> their places on the map, how many ft each lies out from the wall's plane, and the share of its cells that hold any"""
    i, j = np.nonzero(p["f"] > 0); az, el, r = p["az"][i], p["els"][j], p["f"][i, j]; X = p["C"] + r[:, None] * np.c_[np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)]
    return X, (X[:, :2] - q) @ n / FT, len(i) / max(1, int((p["f"] >= 0).sum()))


def drawn(p, W, m, rest, ends, lines, best, raw=None, number=1, also=(), other=()):
    """One photo with everything on it. m: the stretch's feet (rows of W), number: its own; rest: the held wall's other feet near it; ends: by foot of m, m over the ground where the name ends in this photo, nan none.
    also: [(number, its feet)] of the other missed stretches near; other: the feet of another held wall that faces the same way before or behind it"""
    import cv2
    s = Sheet(p, raw); T, N = W["T"][m[0]], W["N"][m].mean(0); mid = W["Q"][m].mean(0); near = lambda d: cv2.resize(d.astype(np.uint8), (s.w, s.h), interpolation=cv2.INTER_NEAREST) > 0  # noqa: E731
    for k, n in (("building", 1), ("tree", 2), ("sky", 4)):
        on = near(s.L == n); s.im[on] = (.86 * s.im[on] + .14 * np.array(ink(k))).astype(np.uint8)
    X, off, share = depth_by_plane(p, mid, N); xy, here = s.at(X)

    def dots():
        for (x, y), o in zip(xy[here], off[here]):
            x, y = int(x), int(y); s.im[y:y + 3, x:x + 3] = ink("front" if o > ON else "behind" if o < -ON else "on")
    dots()
    edge = near(s.L == 1).astype(np.uint8); c, _ = cv2.findContours(np.pad(edge, 1), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    rim = np.zeros((s.h + 2, s.w + 2), np.uint8); cv2.drawContours(rim, c, -1, 1, 1); rim[:2] = rim[-2:] = 0; rim[:, :2] = rim[:, -2:] = 0; s.im[rim[1:-1, 1:-1] > 0] = ink("outline")
    # the wall, upright by upright; its rungs
    foot = lambda i, up: np.r_[W["Q"][i], W["low"][i] + up * FT]; half = np.r_[T, 0.] * FT / 2  # noqa: E731
    along = lambda i: np.r_[W["T"][i], 0.] * FT / 2; same = [i for _, f in also for i in f if W["wall"][i] in W["wall"][m]]      # (a missed foot of another wall has its foot drawn alone: two grids in one place cannot be read)  # noqa: E731
    s.faint(lambda: [s.stroke(foot(i, 0), foot(i, TALL), ink("wall")) for i in rest], .3)
    s.faint(lambda: [s.stroke(foot(i, 0), foot(i, TALL), ink("wall"), 2) for i in (*m, *same)], .45)
    s.faint(lambda: [s.stroke(foot(i, h) - half, foot(i, h) + half, ink("wall")) for i in (*m, *same, *rest) for h in range(0, TALL, 5)], .6)
    [s.stroke(foot(i, 0) - along(i), foot(i, 0) + along(i), ink("other"), 2, 1, 4) for i in other]
    [s.stroke(foot(i, 0) - along(i), foot(i, 0) + along(i), ink("wall"), 3, 1) for i in (*m, *(i for _, f in also for i in f))]
    for wide, c in ((5, "wall"), (3, "top")):      # (how high the wall is known to stand)
        [s.stroke(foot(i, t) - .7 * half, foot(i, t) + .7 * half, ink(c), wide) for i in m for t in [(W["top"][i] - W["low"][i]) / FT] if t > 0]
    for h in range(5, TALL, 5):                    # (each height's number at an end of the stretch, or at its outermost foot that is in the picture)
        for i, way in ((m[-1], 1), (m[0], -1), *((j, 1) for j in m[-2::-1])):
            (q,), (ok,) = s.at(foot(i, h) + way * half)
            if ok:
                s.stroke(foot(i, h) + way * half, foot(i, h) + way * 2 * half, ink("wall"), 2, 1); write(s.im, str(h), (np.clip(q[0] + 4, 0, s.w - 26), np.clip(q[1] - 5, 14, s.h - 4)), .55); break
    for v, f in ((number, m), *also):              # (each missed stretch's number on it, at the foot nearest its middle that is in the picture)
        q = [(x, y) for h in ((2.5, 7.5, 12.5, 17.5) if W["wall"][f[0]] in W["wall"][m] else (1.,)) for i in sorted(f, key=lambda i: np.linalg.norm(W["Q"][i] - W["Q"][f].mean(0))) for ((x, y),), (ok,) in [s.at(foot(i, h))] if ok and 14 < x < s.w - 30 and 24 < y < s.h - 8]
        if q:
            write(s.im, f"S{v}", (q[0][0] - 10, q[0][1] + 6), .7, wide=2)
    for k, a, b, n in lines:
        c = np.clip(((mid - a[:2]) @ (b - a)[:2]) / max(1e-9, (b - a)[:2] @ (b - a)[:2]), 0, 1); q = a[:2] + c * (b - a)[:2]
        if np.linalg.norm(q - mid) < (NEAR + len(m) / 2) * FT and (p["C"][:2] - q) @ n > 0:
            s.stroke(a, b, ink(k), 2, 1)
    for q in best:
        s.stroke(*ends_of(q["P"]), ink("best"), 2, 1, 7)
    has = np.isfinite(ends); xy, ok = s.at(np.array([foot(i, e / FT) for i, e in zip(m[has], ends[has])]).reshape(-1, 3))
    for q in xy[ok]:
        cv2.circle(s.im, tuple(int(v) for v in q), 5, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(s.im, tuple(int(v) for v in q), 4, ink("end"), -1, cv2.LINE_AA)
    return s, share, off


LEGEND = [[("wall", "line", "the held wall, a line a foot; missed feet bold, S1 their stretch"), ("top", "bar", "known to stand so high"), ("other", "dash", "another held wall's foot")],
          [("end", "dot", "the building's name ends here in this photo"), ("outline", "line", "outline of what is named building")],
          [("sky", "box", "named sky"), ("tree", "box", "tree"), ("building", "box", "building"), ("front", "dot", "depth: over 2 ft before the held wall"), ("on", "dot", "on it"), ("behind", "dot", "over 2 ft behind it")],
          [("measured", "line", "edge measured"), ("carried", "line", "carried on"), ("names", "line", "two walks' names"), ("one", "line", "one walk's")],
          [("best", "dash", "the best line of names there, too weak or with nothing to lean on")]]


HEAD, FOOT = 28, 28 + 4 * 21 + 20 * len(LEGEND) + 8      # px under the pictures: the strip with the photo's number, and all of it


def headed(im, text):
    """The strip with the photo's number, written anew"""
    y = im.shape[0] - FOOT; im[y:y + HEAD] = 45; write(im, text, (8, y + 20), .6, case=False); return im


def sheet(s, head, says):
    """The plain photo and the drawn one beside it (one over the other when it lies on its side), what it is and what the depth says under them, and the legend"""
    import cv2
    side = s.w > s.h; pair = np.concatenate([s.plain, np.zeros((8, s.w, 3), np.uint8) if side else np.zeros((s.h, 8, 3), np.uint8), s.im], 0 if side else 1)
    foot = np.full((FOOT, pair.shape[1], 3), 70, np.uint8); [write(foot, t, (8, HEAD + 17 + 21 * i), min(.5, .5 * (pair.shape[1] - 16) / max(1, cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, .5, 1)[0][0])), case=False) for i, t in enumerate(says[:4])]
    for r, row in enumerate(LEGEND):
        x, y = 8, HEAD + 4 * 21 + 16 + 20 * r
        for k, how, text in row:
            if how == "box":
                cv2.rectangle(foot, (x, y - 9), (x + 14, y + 2), ink(k), -1)
            elif how == "dot":
                cv2.circle(foot, (x + 7, y - 4), 4, ink(k), -1, cv2.LINE_AA)
            elif how == "bar":
                cv2.rectangle(foot, (x, y - 8), (x + 14, y - 1), ink("wall"), -1); cv2.rectangle(foot, (x + 1, y - 6), (x + 13, y - 3), ink(k), -1)
            else:
                [cv2.line(foot, (x + a, y - 4), (x + b, y - 4), ink(k), 2, cv2.LINE_AA) for a, b in (((0, 6), (10, 16)) if how == "dash" else ((0, 16),))]
            write(foot, text, (x + 21, y), .43, case=False); x += 21 + cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, .43, 1)[0][0] + 16
    return headed(np.concatenate([pair, foot], 0), head)


def jpeg(im, q=90):
    """(each point its own colour: a dot of 3 px is lost in the usual halving)"""
    import cv2
    ok, b = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); assert ok; return b.tobytes()


# ---------------------------------------------------------------- a run's missed feet, shown

def another(W, on, m):
    """Another held wall that faces the way of these feet (rows of W) and stands before or behind half of them and more: the nearest -> (how far before them, ft, behind: -; its feet); none: (None, [])"""
    T, N, best = W["T"][m[0]], W["N"][m].mean(0), (None, [])
    for w in np.setdiff1d(W["wall"][on], W["wall"][m]):
        j = np.flatnonzero(on & (W["wall"] == w) & (W["N"] @ N > math.cos(math.radians(25)))); d = (W["Q"][j][None] - W["Q"][m][:, None]) / FT; by = np.abs(d @ T) < .75
        if by.any(1).sum() * 2 >= len(m):
            o = float(np.median((d @ N)[by]))
            if .5 < abs(o) < 40 and (best[0] is None or abs(o) < abs(best[0])):
                best = o, j[by.any(0)].tolist()
    return best


where = lambda v: "ON IT" if abs(v) < .5 else f"{abs(v):.1f} ft {'BEFORE' if v > 0 else 'BEHIND'} it"  # noqa: E731


def shown(S, D, seen, folder, most, cut):
    """The step of eave_missed.py's run. S: the run's own state; D: what each walk put down; seen: part_1's own numbers by foot (None: it had nothing to ask) -> index.json's word, and the photos in the folder"""
    import eave_edges as EE
    import eave_missed as MS
    if not 1 <= most <= MOST:
        raise SystemExit(f"--most is 1 to {MOST}: the whole batch has no more")
    shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder); J = dict(v=1, tool="show", stretches=[], photos=[]); W, V = S["W"], S["V"]
    miss = np.flatnonzero(seen["stake"] & ~seen["hits"]) if seen else np.zeros(0, int); k = seen["k"][miss] if seen else miss      # (miss: rows of part_1's tables; k: the same feet in W)
    M = stretches(W["Q"][k], W["T"][k], W["N"][k]) if len(k) else []; own = np.flatnonzero(seen["own"]) if seen else miss
    cut(f"THE PHOTOS TO BE LOOKED AT: {len(k)} ft at stake have no edge by this either, in {len(M)} stretches (the same way of wall, 2 ft missing at most), ft of each: " + (", ".join(f"{i + 1}: {len(m)}" for i, m in enumerate(M)) or "none") + ".")
    if M:
        turn = (seen["code"][miss] == 7)[:, own]; climbs = turn & (seen["climb"][miss][:, own] >= .5); ends = np.where(turn, seen["ends"][miss][:, own], np.nan); end = np.array([np.median(e[c]) for e, c in zip(ends, climbs)])      # (a foot at stake has four such looks and more)
        C, Q, T, N, low = V.C[own], *(W[q][k] for q in ("Q", "T", "N", "low")); G0 = looks(Q, N, low, end, C, V.R[own], V.l[own]); lies, foot = told(V.G, Q, T, N, low, end, M); G, hid = clearer(G0, lies, foot[:, own], turn, M); got = picks(M, G, C, Q, most, W["wall"][k]); L = lines_of(S, D); full = seen_well(G)[:, [p for p, _ in got]].sum(1)
        for m in M:
            c = {}; [c.setdefault(id(seen["best"][i]), [seen["best"][i], 0]) for i in miss[m] if i in seen["best"]]
            for i in miss[m]:
                if i in seen["best"]:
                    c[id(seen["best"][i])][1] += 1
            B = sorted(c.values(), key=lambda v: (-v[1], -MS.key(v[0]))); past = np.bincount(seen["name"][miss[m]][:, own][turn[m]], minlength=8); e = ends[m][climbs[m]] / FT; q = B[0][0] if B else None
            v = lies[len(J["stretches"])]; v = v[np.isfinite(v)]; asked = climbs[m] & np.isfinite(foot[m][:, own]); near = another(W, S["asked"], k[m])
            J["stretches"].append(dict(stretch=len(J["stretches"]) + 1, ft=len(m), building_before_the_held_wall_ft=dict(photos=len(v), **(dict(zip(("p20", "p50", "p80"), np.round(np.percentile(v, (20, 50, 80)), 1).tolist())) if len(v) else {})), looks_at_another_wall_before_it=dict(of=int(asked.sum()), looks=int((hid[m] & asked).sum())), another_held_wall_before_ft=near[0] and round(near[0], 1), wall_top_ft=round(float(np.median(W["top"][k[m]] - W["low"][k[m]])) / FT, 1), names_end_ft=dict(zip(("p10", "p50", "p90"), np.round(np.percentile(e, (10, 50, 90)), 1).tolist())), looks_a_foot=round(float(climbs[m].sum(1).mean()), 1),
                past_the_ends={EE.NAMES[i]: int(v) for i, v in enumerate(past) if v}, best_line=q and dict(points=float(MS.points(q)), witnesses=[MS.SAID[a] for a, v in MS.witness(q).items() if v], leans=bool(MS.leans(q)), over_ft=B[0][1], line_ft=int(q["ft"]), up_ft=round(float(q["h"]), 1), out_ft=round(float(q["o"]), 1), rises_in_12=round(12 * abs(float(q["sl"])), 1), photos=int(q["photos"]), stands=int(q["stands"])), lines=[v[0] for v in B], other=near[1]))
        for n, (p, s) in enumerate(got, 1):
            m = M[s]; f = V.G[own[p]]; here = G0[m, p] > 0; mid = Q[m[here]].mean(0); far = np.linalg.norm(f["C"][:2] - mid) / FT; up = float(np.mean((low[m[here]] + end[m[here]] - f["C"][2]))) / FT; t = J["stretches"][s]; round_ = lambda q: (np.linalg.norm(q - Q[m].mean(0), axis=1) < (len(m) / 2 + 12) * FT) & (((f["C"][:2] - q) * N[m[0]]).sum(1) > 0)  # noqa: E731
            also = [(i + 1, [int(k[j]) for j in o[round_(Q[o]) & (((f["C"][:2] - Q[o]) * N[o]).sum(1) > 0)]]) for i, o in enumerate(M) if i != s]; also = [(i, v) for i, v in also if v]; rest = np.setdiff1d(np.flatnonzero(S["asked"] & np.isin(W["wall"], W["wall"][k[m]]) & round_(W["Q"])), k); there = [i + 1 for i, o in enumerate(M) if i != s and (G0[o, p] > 0).any()]
            a, share, off = drawn(f, W, k[m], rest, ends[m, p], L, t["lines"], None, s + 1, also, t["other"]); how = f"looks up 1 in {far / up:.1f}" if up > .05 * far else "looks level" if up > -.05 * far else f"looks down 1 in {-far / up:.1f}"
            o, q = lies[s, own[p]], t["building_before_the_held_wall_ft"]; kind = "none" if not f.get("deep", True) or not (f["f"] > 0).any() else "smoothed" if f["smooth"] else "raw"; of = {"none": "NO DEPTH IN THIS PHOTO", "smoothed": "THIS PHOTO'S DEPTH IS THE SMOOTHED ONE, not asked", "raw": f"by this photo's depth the building stands {where(o)}" if np.isfinite(o) else "this photo has depth, and none that tells on these feet"}[kind]
            says = [f"{len(m)} ft long, {far:.0f} ft away, {how}, {int(here.sum())} of its feet here" + (f"; shows S{', S'.join(map(str, there))} too" if there else ""),
                    f"THE HELD WALL: {of}",
                    f"   by all walks' depth: {where(q['p20'])} in the deepest fifth of {q['photos']} photos, {where(q['p50'])} in the middle" if q["photos"] else "   by all walks' depth: no photo tells",      # (what hides a wall stands before it: the deepest say where the wall is)
                    f"   known to stand {t['wall_top_ft']:.0f} ft high; " + (f"another held wall that faces the same way stands {where(t['another_held_wall_before_ft'])}" if t["other"] else "no other held wall faces the same way before or behind it")]
            open(os.path.join(folder, f"photo-{n:02d}.jpg"), "wb").write(jpeg(sheet(a, f"photo {n}, stretch {s + 1}: S{s + 1} in the picture", says)))
            J["photos"].append(dict(photo=n, stretch=s + 1, stretch_ft=len(m), shows_too=there, away_ft=round(float(far), 1), climbs=round(up / float(far), 2), feet_here=int(here.sum()), name_ends_at_ft=int(np.isfinite(ends[m, p]).sum()), feet_hidden_by_another_wall=int((hid[m, p] & here).sum()), depth_is=kind, building_before_the_held_wall_ft=round(float(o), 1) if np.isfinite(o) else None, depth=round(share, 2), depth_before_on_behind=[round(float(v), 2) for v in ((off > ON).mean(), (np.abs(off) <= ON).mean(), (off < -ON).mean())] if len(off) else None, walk=int(V.walk[own[p]]) + 1))
        cut(f"PHOTOS DRAWN: {len(got)} of {int(G.any(0).sum())} that look at them, {sum(p['depth_is'] == 'raw' for p in J['photos'])} of them with raw depth; of the {len(k)} ft {int((full > 1).sum())} have two good looks and more, {int((full == 1).sum())} one, {int((full == 0).sum())} none; stretches with none of their own: {len(M) - len({s for _, s in got})}. Each photo 288 x 640; nothing of them is in this log.")
    for t in J["stretches"]:
        t.pop("lines"); t.pop("other")
    json.dump(J, open(os.path.join(folder, "index.json"), "w"), indent=1); return J


# ---------------------------------------------------------------- locked into one file

def opened(f):
    """One kept tar -> its index, its photos {number: bytes}. Anything in it that `shown` does not write is refused"""
    with tarfile.open(f) as t:
        F = {os.path.normpath(i.name): t.extractfile(i).read() for i in t.getmembers() if not i.isdir() and (i.isfile() or refuse("something that is no file"))}
    J = json.loads(F.pop("index.json", b"null")); P = {}
    if not J or J.get("tool") != "show":
        refuse("no index")
    for n, b in F.items():
        q = re.fullmatch(r"photo-(\d\d)\.jpg", n) or refuse("a file of another name"); P[int(q[1])] = b
        if b[:4] != b"\xff\xd8\xff\xe0" or b[6:11] != b"JFIF\0" or b"Exif\0" in b[:65536]:
            refuse("a picture that is not one of these")
    if sorted(P) != sorted(p["photo"] for p in J["photos"]) or any(not isinstance(p.get("stretch"), int) for p in J["photos"]):
        refuse("other photos than its index tells")
    return J, P


def renumbered(b, says):
    """A kept photo's page with the batch's own number and stretch in its strip (three runs each begin at 1), and nothing else of it touched"""
    import cv2
    im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
    if im is None or im.shape[0] <= FOOT:
        refuse("a picture that is not one of these")
    return jpeg(headed(im, says), 95)


def refuse(why):
    raise SystemExit(f"NOTHING IS LOCKED AND NOTHING WRITTEN: {why}")


def pack(files, cert, out, say=say):
    """The kept tars -> one tar, photos numbered 1 to 40 through all runs (a, b, c: the stretches of each), locked with the public half of a key (cms, AES-256-GCM). `out` is written last, and only when it is locked, whole and holds nothing in the clear"""
    if os.path.exists(out):
        os.remove(out)
    if not 1 <= len(files) <= 3 or len(set(files)) < len(files):
        refuse("one to three tars are asked for, each once")
    ssl = lambda *a: subprocess.run(["openssl", *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).returncode == 0  # noqa: E731
    if not os.path.isfile(cert) or b"PRIVATE" in open(cert, "rb").read() or not ssl("x509", "-in", cert, "-noout", "-checkend", "0"):
        refuse("the certificate is not there, is none, is out of date, or holds a private key")
    R = [opened(f) for f in files]; n = sum(len(P) for _, P in R)
    if not 1 <= n <= MOST:
        refuse(f"{n} photos, and the batch is 1 to {MOST}")
    d = tempfile.mkdtemp(prefix="eave-show-"); N = []
    for c, (J, P) in zip("abc", R):
        for p in sorted(J["photos"], key=lambda p: p["photo"]):
            i = p["photo"]; p["photo"], p["photo_of_its_run"] = len(N) + 1, i; N.append(renumbered(P[i], f"photo {len(N) + 1}, stretch {c}{p['stretch']}: S{p['stretch']} in the picture"))
    try:
        plain, locked = os.path.join(d, "batch.tar"), os.path.join(d, "batch.cms")
        with tarfile.open(plain, "w", format=tarfile.USTAR_FORMAT) as t:
            def add(name, b):
                i = tarfile.TarInfo(name); i.size = len(b); t.addfile(i, io.BytesIO(b))
            add("index.json", json.dumps({c: J for c, (J, _) in zip("abc", R)}, indent=1).encode())
            [add(f"photo-{i:02d}.jpg", b) for i, b in enumerate(N, 1)]
        if not ssl("cms", "-encrypt", "-binary", "-aes-256-gcm", "-in", plain, "-outform", "DER", "-out", locked, "-recip", cert):
            refuse("openssl did not lock it")
        size = os.path.getsize(plain); os.remove(plain); b = open(locked, "rb").read()
        if b[:1] != b"\x30" or len(b) < max(1024, size) or any(s in b for s in (b"JFIF\0", b"ustar", b"index.json", b"photo-")):      # (the file ends of tar and jpeg; two bytes of either would be met by chance)
            refuse("what openssl made is not a locked file")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); shutil.move(locked, out)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    say(f"LOCKED: {n} photos of {len(files)} runs ({', '.join(str(len(P)) for _, P in R)}), one file, {len(b) / 1e6:.1f} MB; only who has the other half of the key can open it.")


def main(a, say=say):
    if a[:1] == ["--selftest"]:
        import eave_show_yard
        return eave_show_yard.selftest(*a[1:], say=say)
    if a[:1] == ["pack"] and len(a) >= 4:
        return quietly(lambda: pack(a[1:-2], a[-2], a[-1], say), say)
    raise SystemExit("eave_show.py pack <tar> [<tar> <tar>] <cert.pem> <out file> | --selftest [pack | whole] [folder]")


if __name__ == "__main__":
    main(sys.argv[1:])
