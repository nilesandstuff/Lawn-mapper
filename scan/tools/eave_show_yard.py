#!/usr/bin/env python3
"""The self-test of eave_show.py, on made-up yards where the true wall and the true roof edge are known (eave_edges.py's house, eave_carry_yard.py's pictures of it).
    python -I scan/tools/eave_show.py --selftest [pack | whole] [folder]
pack: the locking alone, some seconds, with a key made here and thrown away. whole: besides all, eave_missed.py's own run on files, with --show and without, minutes. folder: the made-up pictures are left there."""
import json
import math
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import eave_show as SH  # noqa: E402

FT, IN = .3048, .0254
SAY_NOT = r"key-|raw-|\d\.\d{4}|/|\\"      # no name, no path, no place in a log or an index


def fails(what, *kinds):
    try:
        what()
    except kinds or SystemExit as e:
        return str(e)
    raise AssertionError("what must be refused was let through")


# ---------------------------------------------------------------- stretches and picks, by hand

def test_picks():
    row = lambda xs, y=0., n=(0., -1.): (np.c_[xs, np.full(len(xs), y)] * FT, np.repeat([[n[1] * -1, n[0]]], len(xs), 0), np.repeat([n], len(xs), 0))  # noqa: E731
    join = lambda *w: [np.concatenate(v) for v in zip(*w)]  # noqa: E731
    # 12 ft with 2 missing in it; 3 missing before the next 5; 2 ft of it 4 ft farther out; another that faces the other way at the same place
    Q, T, N = join(row([*range(0, 7), *range(9, 14)]), row(range(17, 22)), row([3, 4], -4.), row(range(0, 4), 0., (0., 1.))); M = SH.stretches(Q, T, N)
    assert [len(m) for m in M] == [12, 5, 4, 2] and M[0].tolist() == list(range(12)), M
    g = np.random.default_rng(1); o = g.permutation(len(Q)); again = SH.stretches(Q[o], T[o], N[o]); assert [sorted(o[m].tolist()) for m in again] == [sorted(m.tolist()) for m in M], "another order of the feet gives other stretches"
    # photos: 0 to 3 stand close together before the long one, 0 the best; 4 stands 15 ft off and sees it less well; 5 sees the 5 ft; 6 nothing; 7 the 2 ft
    C = np.array([[6, -15, 5], [6.5, -15, 5], [7, -15, 5], [7.5, -15, 5], [21, -15, 5], [19, -12, 5], [0, -40, 5], [3, -20, 5]], float) * FT; G = np.zeros((len(Q), 8)); G[M[0], 0] = .9; G[M[0], 1:4] = .85; G[M[0], 4] = .5; G[M[1], 5] = .4; G[M[3], 7] = .3
    assert SH.picks(M, G, C, Q, 1) == [(0, 0)] and SH.picks(M, G, C, Q, 2) == [(0, 0), (5, 1)], "the longest first, and one of each before a second of any"
    assert SH.picks(M, G, C, Q, 3) == [(0, 0), (4, 0), (5, 1)], "the second look is not the one from elsewhere"
    p = SH.picks(M, G, C, Q, 40); assert p == SH.picks(M, G, C, Q, 40) and sorted(q for q, _ in p) == [0, 4, 5, 7], p      # (each once, what sees nothing never, and none from beside one that is taken: 1 to 3)
    G2 = G.copy(); G2[M[1], 0] = .8; assert SH.picks(M, G2, C, Q, 3) == [(0, 0), (4, 0), (5, 1)] and SH.picks(M, G2, C, Q, 2) == [(0, 0), (5, 1)]; G2[M[1], 4] = .8; p = SH.picks(M, G2, C, Q, 40); assert p == [(0, 0), (4, 1), (7, 3)], p      # (two photos that show both stretches well count for both, and no more are taken of either)
    p = SH.picks(M, G2, C, Q, 40, np.repeat([0, 1, 2, 3], [12, 5, 2, 4])); assert p == [(0, 0), (4, 1), (5, 1), (7, 3)], p      # (not so of another wall)
    # looks weighed: a wall that stands before this one in some photos is told from one held in the wrong place, which stands before it in all
    S, B = np.array([[0, .1, 9, np.nan], [8, 8, 8, np.nan]]), np.array([[0, .1, 9, np.nan], [8, 8, 8, np.nan]]); g, hid = SH.clearer(np.ones((2, 4)), S, B, np.array([[1, 1, 1, 1], [1, 0, 1, 1]], bool), [np.array([0]), np.array([1])]); assert np.allclose(g, [[1, 1, .2, .7], [1, .4, 1, .7]]) and hid.tolist() == [[False, False, True, False], [False] * 4], g
    # a look: up beats level, straight beats along the wall, and what has the space over the names' end beats what ends there
    q, n, low, end = np.zeros((1, 2)), np.array([[0., -1.]]), np.zeros(1), np.array([9 * FT]); L = np.array([[443., 443., 144., 320.]])

    def one(x, y, z, to):
        f = np.array(to, float) - (x, y, z); f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); return SH.looks(q, n, low, end, np.array([[x, y, z]]) * FT, np.stack([r, np.cross(f, r), f], 1)[None], L)[0, 0]
    a = one(0, -12, 5, (0, 0, 9)); assert a > .6 and a > one(0, -40, 5, (0, 0, 9)) > 0 and a > one(20, -8, 5, (0, 0, 9)) and a > one(0, -12, 5, (0, 0, 2.5)) and one(0, 12, 5, (0, 0, 9)) == 0 and one(0, -12, 5, (0, -30, 5)) == 0, "which looks are good"


# ---------------------------------------------------------------- the drawing

def shot(sc, x, y, z, yaw, pit, g, i, d):
    """One photo from here (ft), so many degrees round from north and up, its picture on the disk as the store keeps one, its names a little ragged, its depth on what is within 20 ft"""
    import cv2
    from scipy.ndimage import gaussian_filter as gf

    import eave_edges as EE
    a, p = math.radians(yaw), math.radians(pit); f = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)]); r = np.array([math.cos(a), -math.sin(a), 0]); R = np.stack([r, np.cross(f, r), f], 1); C = np.array([x, y, z]) * FT; _, (t, q, _, _) = sc.cast(C, R, 72, 128)
    L = np.full(q.shape, 4, np.uint8); L[q == -2] = 5; L[q <= -10] = 2; L[q >= 0] = sc.lab[q[q >= 0]]; F = np.where((t < 20 * FT) & (g.uniform(size=t.shape) > .4), t * (1 + g.normal(0, .01, t.shape)), 0); w = gf(g.normal(0, 1, L.shape), 5) * 12; j, k = np.mgrid[:128, :72]; L = L[np.clip(np.round(j + w), 0, 127).astype(int), k]
    path = f"{d}/key-{i:04d}.jpg"; im = cv2.resize(sc.grey(C, R, g), (480, 1067), interpolation=cv2.INTER_CUBIC); cv2.imwrite(path, cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)); G = EE.photo(C, R, EE.LENS, EE.PW, EE.PH, F.astype(np.float32), L, float(i), os.path.basename(path)); G.update(L=L, S=np.zeros((0, 4)), path=path); return G


def scene(d):
    """A house of 40 by 28 ft with two of its walls held; 14 photos before the south one and 8 before the east; a measured piece of its true eave, what is carried on, two walks' and one walk's lines; the rest of the south wall missed, and a piece of the east"""
    import eave_carry as EC
    import eave_carry_yard as CY
    import eave_edges as EE
    import eave_why as WY
    import eave_why_yard as WYY
    Y = EE.yard(5, trees=14); sc = CY.Scene(Y); g = np.random.default_rng(4); G = [shot(sc, -17 + 2.6 * i, -9 - 3 * (i % 4), 4.8, g.uniform(-22, 22), 20 + 4 * (i % 4 == 0) - 26 * (i % 5 == 4), g, i, d) for i in range(14)] + [shot(sc, 31 + 2 * (i % 3), 2 + 3.4 * i, 4.8, -90 + g.uniform(-15, 15), 20, g, 14 + i, d) for i in range(8)]
    W = WYY.both(WYY.wall_at((1, 0), (0, -1), (-20, 0), np.arange(40) + .5, 8.), WYY.wall_at((0, 1), (1, 0), (20, 0), np.arange(28) + .5, 8.)); V = EC.Eyes(G, np.array([0] * 14 + [1] * 8)); a, b, _, n = Y["E"][0]; line = lambda f, a=a, b=b, n=n: WYY.line_of(a / FT, b / FT, n, f)  # noqa: E731
    K = [(0, line(range(2, 8)))]; R = [dict(f=list(range(8, 13)))]; k = np.arange(len(W["Q"])); q = (len(k), len(G)); code, name, climb, ends = np.zeros(q, np.int8), np.zeros(q, np.int8), np.zeros(q), np.zeros(q); WY._looks(W["Q"], W["N"], W["low"], V.C, V.R, V.l, V.L, code, name, climb, ends)
    x = W["Q"] / FT; stake = ((code == 7) & (climb >= .5)).sum(1) >= 2; stake &= np.where(W["wall"] == 0, (x[:, 0] > 0) & ~((x[:, 0] > 8) & (x[:, 0] < 12)), (x[:, 1] > 6) & (x[:, 1] < 15)); hits = (W["wall"] == 0) & (x[:, 0] > 15)
    P = np.c_[x[(x[:, 0] > 1) & (x[:, 0] < 7) & (W["wall"] == 0)], np.full(6, 8.2)] * FT - [0, .8 * FT, 0]; best = dict(P=P, d=np.r_[1., 0, 0], T=np.r_[1., 0], N=np.r_[0., -1], ft=6, o=.8, h=8.2, sl=0., dp=1, inl=False, cor=False, lev=False, climb=.3, stands=4, spells=1, piece=0., photos=5, against=.5, low=.5, worth=3., past=4)
    e = Y["E"][2]; one = dict(best, P=EC.points(line(range(9, 14), *e[:2], e[3]), range(9, 14)), foot=np.arange(9, 14), T=np.r_[0., 1], N=np.r_[1., 0]); m = EC.points(line([0]), range(16, 20)); FB = dict(Q=m[:, :2], z=m[:, 2], N=np.repeat([n], 4, 0).astype(float), wall=np.zeros(4, int), line=np.ones(4, int), foot=np.arange(16, 20), once=np.ones(4, bool))
    S = dict(W=W, V=V, K=K, R=R, others=K, FB=FB, asked=np.ones(len(k), bool), all_=[(0, G[:14]), (1, G[14:])]); return Y, sc, S, {1: [(one, np.ones(5, bool))]}, dict(k=k, stake=stake, hits=hits, own=np.ones(len(G), bool), best={i: best for i in range(21, 27)}, code=code, name=name, climb=climb, ends=ends)


def test_drawing(d, say):
    """On the drawn half the measured line lies on the picture's own gutter, the held wall's foot where its siding meets the grass, the dots of depth on its siding; a photo that lies on its side comes out the same; the page and the index hold what they may and no more"""
    import cv2

    import eave_edges as EE
    t0 = time.time(); os.makedirs(f"{d}/kept", exist_ok=True); Y, sc, S, D, seen = scene(f"{d}/kept"); log = []; J = SH.shown(S, D, seen, f"{d}/show", 8, log.append); files = sorted(os.listdir(f"{d}/show")); text = "\n".join(log) + json.dumps(J)
    assert files == ["index.json"] + [f"photo-{i:02d}.jpg" for i in range(1, len(files))] and 5 <= len(files) - 1 <= 8 and not re.search(SAY_NOT, text) and "1: 9" in log[0] and all(len(v) < 890 for v in log) and json.load(open(f"{d}/show/index.json")) == J, (files, log)
    A = [s["ft"] for s in J["stretches"]]; assert A == sorted(A, reverse=True) and sum(A) == int((seen["stake"] & ~seen["hits"]).sum()) and {p["stretch"] for p in J["photos"]} >= {i + 1 for i, v in enumerate(A) if v >= 3}, (A, J["photos"])
    t = next(s for s in J["stretches"] if s["best_line"]); assert t["best_line"]["points"] == 0 and t["best_line"]["over_ft"] >= 4 and set(t["past_the_ends"]) <= set(EE.NAMES.values()) and 6.5 < t["names_end_ft"]["p50"] < 16, t      # (one point for its looks of differing steepness, one off for those against it)
    for f in files[1:]:
        b = open(f"{d}/show/{f}", "rb").read(); assert b"Exif" not in b and b[6:11] == b"JFIF\0" and max(cv2.imdecode(np.frombuffer(b, np.uint8), 1).shape) <= 1200
    # px of 288 x 640 off the truth
    W = S["W"]; m = np.arange(20, 28); L = [v for v in SH.lines_of(S, D) if v[0] == "measured"]; off, base, on = [], [], []
    for p in S["V"].G[:14]:
        s, _, _ = SH.drawn(p, W, m, [], np.full(len(m), np.nan), L, []); _, (_, q, _, _) = sc.cast(p["C"], p["R"], 288, 640); kind = np.where(q >= 0, sc.kind[np.maximum(q, 0)], 0); v, u = np.nonzero((s.im == SH.ink("measured")).all(-1))
        for a, b in zip((u / SH.BIG).astype(int), v / SH.BIG):
            c = np.flatnonzero((kind[1:, a] == 3) & (kind[:-1, a] != 3)); off += [np.abs(c + 1 - b).min()] if len(c) else []
        xy, ok = s.at(np.c_[W["Q"][:40], W["low"][:40]])
        for a, b in (xy[ok] / SH.BIG).astype(int):
            c = np.flatnonzero((kind[:-1, a] == 1) & (q[1:, a] == -2)); base += [np.abs(c - b).min()] if len(c) else []
        X, o, _ = SH.depth_by_plane(p, W["Q"][m].mean(0), np.r_[0., -1.]); xy, ok = s.at(X); xy = (xy[ok] / SH.BIG).astype(int); south = np.zeros(len(sc.kind), bool); south[0] = True; on += o[ok][south[np.maximum(q, 0)][np.clip(xy[:, 1], 0, 639), np.clip(xy[:, 0], 0, 287)] & (q[np.clip(xy[:, 1], 0, 639), np.clip(xy[:, 0], 0, 287)] >= 0)].tolist()
    say(f"  drawn: the measured line {np.median(off):.1f} px off the picture's own gutter (90% {np.percentile(off, 90):.1f}, {len(off)} px asked), the wall's foot {np.median(base):.1f} ({len(base)}), {100 * np.mean(np.abs(on) < 2):.0f}% of the depth on that wall called on it ({time.time() - t0:.0f} s)")
    assert len(off) > 500 and np.percentile(off, 90) < 3 and len(base) > 20 and np.median(base) < 3 and np.mean(np.abs(on) < 2) > .9, "what is drawn does not lie on the picture"
    # what the depth says of where the wall is held: right, 3 ft too far out, 8 ft inside; the smoothed depth is not asked; and a dot over 2 ft behind it is told from one on it by its colour, as the page is kept
    X = S["V"].G[:14]; end = np.full(len(m), 9 * FT); at = lambda o, ph=X: SH.told(ph, W["Q"][m] + W["N"][m] * o * FT, W["T"][m], W["N"][m], W["low"][m], end, [np.arange(len(m))])  # noqa: E731
    v = [at(o) for o in (0, 3, -8)]; q = [np.nanmedian(a) for a, _ in v]; assert np.abs(np.array(q) - (0, -3, 8)).max() < .4 and np.isfinite(v[0][0]).sum() >= 5 and np.nanmax(np.abs(np.nanmedian(v[1][1], 1) + 3)) < .5, (q, np.isfinite(v[0][0]).sum()); assert not np.isfinite(at(0, [dict(p, smooth=True) for p in X])[0]).any() and not np.isfinite(at(0, [dict(p, deep=False) for p in X])[0]).any()
    i = int(np.nanargmax([np.isfinite(b).sum() for b in v[0][1].T])); two = []; W3 = dict(W, Q=W["Q"] + W["N"] * 3 * FT)
    for w in (W, W3):
        s, _, o = SH.drawn(X[i], w, m, [], np.full(len(m), np.nan), [], []); im = cv2.imdecode(np.frombuffer(SH.jpeg(s.im), np.uint8), 1).astype(float); P, o, _ = SH.depth_by_plane(X[i], w["Q"][m].mean(0), np.r_[0., -1.]); xy, ok = s.at(P); xy, o = xy[ok].astype(int), o[ok]; k = (np.abs(o - (0 if w is W else -3)) < 1) & (xy[:, 1] < s.h - 3) & (xy[:, 0] < s.w - 3); two.append(np.median([im[y + 1, x + 1] for x, y in xy[k]], 0))
    say(f"  the wall held right, 3 ft too far out, 8 ft inside: by the depth the building lies {q[0]:+.1f}, {q[1]:+.1f}, {q[2]:+.1f} ft before it; a dot on it and one behind it are {np.abs(two[0] - two[1]).max():.0f} of 255 apart in one colour"); assert np.abs(two[0] - two[1]).max() > 120
    w = {k_: np.concatenate([W[k_], W[k_][m]]) for k_ in ("Q", "T", "N", "top", "low", "wall")}; w["Q"][-len(m):] += [0, 6 * FT]; w["wall"][-len(m):] = 9; on = np.ones(len(w["Q"]), bool); a, b = SH.another(w, on, m); assert abs(a + 6) < .01 and len(b) == len(m) and abs(SH.another(w, on, np.arange(len(on))[-len(m):])[0] - 6) < .01 and SH.another(W, on[:-len(m)], m) == (None, []), a
    q = SH.drawn(X[5], w, m[:3], [], np.full(3, np.nan), [], [], None, 1, [(2, list(m[4:]))], b)[0].im; assert (q != SH.drawn(X[5], w, m[:3], [], np.full(3, np.nan), [], [])[0].im).any(), "another missed stretch is not drawn"
    # the same photo kept lying on its side, either way round, and one whose picture is the phone's though the phone lay
    p = S["V"].G[3]; im = cv2.imread(p["path"]); R, l = p["R"], p["lens"]; was, _, _ = SH.drawn(p, W, m, [30], np.full(len(m), 9 * FT), SH.lines_of(S, D), [])  # noqa: E741
    for turn, R2, l2 in ((1, np.c_[-R[:, 1], R[:, 0], R[:, 2]], (l[1], l[0], p["h"] - l[3], l[2])), (3, np.c_[R[:, 1], -R[:, 0], R[:, 2]], (l[1], l[0], l[3], p["w"] - l[2]))):
        f = f"{d}/kept/side-{turn}.jpg"; cv2.imwrite(f, np.rot90(im, 4 - turn)); q = EE.photo(p["C"], R2, np.array(l2, float), p["h"], p["w"], np.zeros((128, 72), np.float32), cv2.resize(np.rot90(p["L"], 4 - turn), (72, 128), interpolation=cv2.INTER_NEAREST)); q.update(L=cv2.resize(np.rot90(p["L"], 4 - turn), (72, 128), interpolation=cv2.INTER_NEAREST), path=f, f=p["f"], az=p["az"], els=p["els"])
        s, _, _ = SH.drawn(q, W, m, [30], np.full(len(m), 9 * FT), SH.lines_of(S, D), []); assert s.turn == turn and s.im.shape == was.im.shape and np.abs(s.plain.astype(int) - was.plain).mean() < 3 and np.abs(s.im.astype(int) - was.im).mean() < 9, f"a photo lying on its side is not drawn as one that stands ({turn}: {s.turn}, {np.abs(s.plain.astype(int) - was.plain).mean():.1f}, {np.abs(s.im.astype(int) - was.im).mean():.1f})"
    assert [SH.quarter(np.array([[1, 0, 0], [0, 0, 1], v], float)) for v in ((0, -1, 0), (.5, -.6, .6), (.95, -.2, .2), (-.95, -.2, .2), (.2, -.1, .97), (0, 1, 0))] == [0, 0, 1, 3, 0, 0]
    # nothing to show; more than the batch; a failure's words
    log = []; assert SH.shown(S, D, None, f"{d}/none", 5, log.append)["photos"] == [] and os.listdir(f"{d}/none") == ["index.json"] and "0 ft" in log[0]; fails(lambda: SH.shown(S, D, seen, f"{d}/none", 41, log.append))
    os.rename(p["path"], p["path"] + ".x"); log = []; assert fails(lambda: SH.quietly(lambda: open(p["path"]), log.append)) == "1" and re.search(r"FileNotFoundError, by lines (eave_show_yard|eave_show)\.py \d+", log[0]) and not re.search(SAY_NOT, log[0]), log; os.rename(p["path"] + ".x", p["path"])
    return J


# ---------------------------------------------------------------- the locking

def made_tar(f, n, bad=None):
    """A tar as the bench keeps one: n small pages and their index"""
    import io

    import cv2
    g = np.random.default_rng(n); t = tarfile.open(f, "w"); J = dict(v=1, tool="show", stretches=[], photos=[dict(photo=i + 1, stretch=i // 2 + 1) for i in range(n)]); F = {f"./photo-{i + 1:02d}.jpg": SH.jpeg(cv2.resize(g.integers(0, 255, (24, 30, 3), np.uint8), (480, SH.FOOT + 60))) for i in range(n)} | {"./index.json": json.dumps(J).encode()} | (bad or {})
    for k, b in F.items():
        i = tarfile.TarInfo(k); i.size = len(b); t.addfile(i, io.BytesIO(b))
    t.close(); return F


def test_pack(d, say):
    t0 = time.time(); ssl = lambda *a: subprocess.run(["openssl", *a], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout; key, cert, out = f"{d}/throw.key", f"{d}/throw.pem", f"{d}/locked/batch.cms"; ssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", key, "-out", cert, "-subj", "/CN=made-up", "-days", "2")  # noqa: E731
    F = {c: made_tar(f"{d}/{c}.tar", n) for c, n in zip("xyz", (20, 15, 5))}; T = [f"{d}/{c}.tar" for c in "xyz"]; log = []; SH.main(["pack", *T, cert, out], log.append); assert os.listdir(f"{d}/locked") == ["batch.cms"] and "40 photos of 3 runs (20, 15, 5)" in log[0] and not re.search(SAY_NOT, log[0]), log
    b = open(out, "rb").read(); assert b[0] == 0x30 and len(b) > 1024 and b"JFIF\0" not in b and b"ustar" not in b
    ssl("cms", "-decrypt", "-binary", "-inform", "DER", "-in", out, "-recip", cert, "-inkey", key, "-out", f"{d}/open.tar"); t = tarfile.open(f"{d}/open.tar"); N = t.getnames(); J = json.load(t.extractfile("index.json")); assert N == ["index.json"] + [f"photo-{i:02d}.jpg" for i in range(1, 41)] and [p["photo"] for c in "abc" for p in J[c]["photos"]] == list(range(1, 41)) and [p["photo_of_its_run"] for p in J["b"]["photos"]] == list(range(1, 16)), "the photos are not numbered through"
    import cv2
    see = lambda b: cv2.imdecode(np.frombuffer(b, np.uint8), 1).astype(int); y = 60; was = [F[c][f"./photo-{i:02d}.jpg"] for c, n in zip("xyz", (20, 15, 5)) for i in range(1, n + 1)]; now = [t.extractfile(v).read() for v in N[1:]]  # noqa: E731
    for a, b in zip(was, now):                     # (the picture and its words as they were, but for the strip with its number)
        a, b = see(a), see(b); assert a.shape == b.shape and np.abs(np.delete(a - b, np.s_[y - 8:y + SH.HEAD + 8], 0)).mean() < 2 and b[y + 2:y + SH.HEAD - 2, -6:].std() < 6, "what is opened again is not what was locked"
    assert len({see(b)[y:y + SH.HEAD].tobytes() for b in now}) == 40, "two photos of the batch bear one number"

    def not_so(files, cert=cert, word=""):
        """Refused, and nothing is left where the upload looks"""
        open(out, "w").write("old"); said = fails(lambda: SH.main(["pack", *files, cert, out], log.append)); assert word in said and not os.path.exists(out) and not re.search(r"key-|photo-|\.jpg", said), said
    made_tar(f"{d}/w.tar", 6); not_so([T[0], T[1], f"{d}/w.tar"], word="41 photos"); not_so([T[0], T[0]], word="each once"); open(f"{d}/bad.pem", "w").write(open(cert).read().replace("A", "B", 40)); not_so(T, f"{d}/bad.pem", "certificate"); not_so(T, f"{d}/no.pem", "certificate"); open(f"{d}/both.pem", "w").write(open(cert).read() + open(key).read()); not_so(T, f"{d}/both.pem", "certificate")
    open(f"{d}/empty.pem", "w").close(); not_so(T, f"{d}/empty.pem", "certificate"); made_tar(f"{d}/v.tar", 0); not_so([f"{d}/v.tar"], word="0 photos"); made_tar(f"{d}/u.tar", 2, {"./key-0001.jpg": b"x"}); not_so([f"{d}/u.tar"], word="another name"); made_tar(f"{d}/u.tar", 2, {"./photo-02.jpg": b"no jpeg at all"}); not_so([f"{d}/u.tar"], word="not one of these"); made_tar(f"{d}/u.tar", 2, {"./photo-03.jpg": F["x"]["./photo-01.jpg"]}); not_so([f"{d}/u.tar"], word="other photos"); open(f"{d}/t.tar", "w").write("torn"); not_so([f"{d}/t.tar"])
    was = os.environ["PATH"]                       # an openssl that makes an empty file, one that hands back what it was given, one that is not there
    try:
        for i, script in enumerate(('#!/bin/sh\n[ "$1" = x509 ] || : > "${10}"\n', '#!/bin/sh\n[ "$1" = x509 ] || cp "$6" "${10}"\n', None)):
            os.makedirs(f"{d}/bin{i}"); os.environ["PATH"] = f"{d}/bin{i}" + (":" + was if script else "")
            if script:
                open(f"{d}/bin{i}/openssl", "w").write(script); os.chmod(f"{d}/bin{i}/openssl", 0o755)
            not_so(T)
    finally:
        os.environ["PATH"] = was
    say(f"  locked and opened again, 40 photos numbered through and else as they were; 41, a broken certificate, other files and a lock that fails: refused, and nothing left to upload ({time.time() - t0:.0f} s)")


# ---------------------------------------------------------------- the whole run on files

def test_whole(d, say):
    """eave_missed.py's run on the folder its own test makes, without --show and with it: the same file and the same words, but for the pictures' own two lines"""
    import eave_carry as EC
    import eave_edges as EE
    import eave_missed as MS
    import eave_why_yard as WYY
    import eaves as EV
    t0 = time.time(); kept, was = [], EE.main

    def catch(a, _):
        kept.append(a); raise WYY._Found
    EE.main = catch
    try:
        EE.on_files(d, lambda s: None)
    except WYY._Found:
        pass
    finally:
        EE.main = was
    a = kept[0]; i = a.index("--stands"); a = a[:i] + a[i + 2:]; EV.STANDS.clear(); k = f"{d}/eave-carry-k1.json"; EC.main([a[0], k, *a[2:]], lambda s: None)

    def go(o, *more):
        EV.STANDS.clear(); log = []; MS.main([a[0], o, *a[2:], "--kept", k, *more], log.append); return open(o, "rb").read(), [re.sub(r"^\[ *\d+ s\]", "[t]", v) for v in log]
    (b0, l0), (b1, l1) = go(f"{d}/o1.json"), go(f"{d}/o2.json", "--show", f"{d}/show", "--most", "6"); new = [v for v in l1 if v.startswith(("THE PHOTOS TO BE", "PHOTOS DRAWN"))]; assert b0 == b1 and [v for v in l1 if v not in new] == l0 and len(new) >= 1 and not re.search(SAY_NOT, "".join(new)), (new, len(l0), len(l1))
    J = json.load(open(f"{d}/show/index.json")); assert len(J["photos"]) == len(os.listdir(f"{d}/show")) - 1 <= 6 and not re.search(SAY_NOT, json.dumps(J)); [say("    " + v) for v in new]
    q = dict(json.load(open(k)), edges=[]); json.dump(q, open(f"{d}/eave-carry-other.json", "w")); log = []; MS.main([a[0], f"{d}/o3.json", *a[2:], "--kept", f"{d}/eave-carry-other.json", "--show", f"{d}/not", "--most", "6"], log.append); assert any("NO PHOTO IS DRAWN" in v for v in log) and not os.path.exists(f"{d}/not"), "photos of another search are drawn"
    # a failure on the way: its class, and none of its words
    def torn(*a):
        raise FileNotFoundError("raw-1000000000001/key-0001.jpg")
    was, SH.drawn, log = SH.drawn, torn, []
    try:
        assert fails(lambda: MS.main([a[0], f"{d}/o4.json", *a[2:], "--kept", k, "--show", f"{d}/torn", "--most", "6"], log.append)) == "1" and "IT FAILED: FileNotFoundError, by lines " in log[-1] and not re.search(r"key-|raw-", "".join(log)), log[-2:]
    finally:
        SH.drawn = was
    say(f"  eave_missed.py's run with --show and without: the same file, the same words; another search's photos are not drawn; a failure says its class and its lines, and no word of it ({time.time() - t0:.0f} s)")


def selftest(what="", folder=None, say=print):
    t0 = time.time(); folder = folder or (what if what not in ("", "pack", "whole") else None)
    with tempfile.TemporaryDirectory(prefix="eave-show-") as d:
        test_pack(d, say)
        if what != "pack":
            test_picks(); test_drawing(folder or f"{d}/drawn", say)
        if what == "whole":
            os.makedirs(f"{d}/whole"); test_whole(f"{d}/whole", say)
    say(f"eave_show: ok ({time.time() - t0:.0f} s)")
