#!/usr/bin/env python3
"""
WHY THE GROUND DRAWN AS ONE SURFACE STANDS HIGHER THAN THE DOTS (core session, 2027-01-02; the rule and what follows from each answer, frozen before any run: docs/TWIN-TUNING.md 6.128). A print: no map changes, and D4 of 6.122 and its bar stay what they are.

    python -I scan/tools/ground_sheet_level.py <what ground-sheet.mjs --level wrote> <name>=<mapcloud.bin> [..] [--twin clean.npz twin-map.json] [--leave <walk>[+<walk>..]]
    python -I scan/tools/ground_sheet_level.py --selftest

D4 is the middle of one heap of dots less the middle of another: TODAY, the dots the page draws whole (the BOLD: half or more of the other looks bear them out, or nobody else looked), against DRAWN, those and the FAINT ones on the surface. So it is taken apart here:
  1  in steps that add up to it, by the twin, with the twin's step squares out of the zero and in it
  2  without any twin: how far the usual bold dot is moved, and how much of that is the faint dots' say in the middles
  3  without any twin, TOLD and in no word: how many dots stray over the floor and under it, the bold and the faint apart. asked.py calls a dot faint from every side where it stands over another look's ground, and
     only from its own side where it lies under it; so strays as many over as under leave the bold a heap that leans low. No word: a count of lopsidedness was tried and is fooled where the walks' floors lie apart (6.128 (6))
  4  where, from place to place, the faint dots pull the floor, whether the twin's shape goes with them or stays with the bold; and, without a twin, how much of the pull is everywhere alike, of which 4 knows nothing
  5  that second surface asked all of 6.122's bars (its mend, if 4 says the faint dots pull the floor wrong)
Inches, + is up. The near looks of ground-passes.json, where they are kept beside the map, are a second witness of 4, told and in no word: they had votes on which dots are faint.
"""
import base64
import json
import os
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground_sheet_judge as GJ  # noqa: E402
import tune_dots as TD  # noqa: E402

IN, CM = .0254, 2.54
MOVED, SHARE, TIMES = .1, 2 / 3, 100               # in: a floor that moved; of D4, what makes a part its cause; drawings of whole tiles
UNREAD = "1798409126535"                           # the walk kept unread: none of its near looks, whatever --leave says
TAIL = (3, 12)                                     # 3: in off the surface; nearer than the first asked.py refuses no dot for its height, past the second the surface moves none
CLIP, LEAST, PLACES, SPLITS = 12, 1000, 20, 6      # 4: in; squares; tiles; how many ways the walks are halved
V_TWIN = {1: "THE FLOOR OF ALL DOTS IS THE NEARER", -1: "THE FLOOR OF THE BOLD IS THE NEARER", 0: "NOT TOLD"}


def middle(x):
    return float(np.median(x)) if len(x) else np.nan


class Anew:
    """Whole 12 ft tiles drawn anew, the same for everything asked of one map (all: every tile there is, where the rows come in more than one lot)"""
    BINS = np.arange(-40, 40.001, .02)      # in

    def __init__(self, tile, all_=None, seed=1):
        self.u = np.unique(tile if all_ is None else all_); self.i = np.searchsorted(self.u, tile); n = len(self.u); self.r = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), TIMES).astype(float)

    def heaps(self, x, tile=None):
        """-> x counted into BINS, a row a drawing"""
        n, i = len(self.BINS) - 1, self.i if tile is None else np.searchsorted(self.u, tile); b = np.clip(((x + 40) / .02).astype(int), 0, n - 1); return self.r @ np.bincount(i * n + b, minlength=len(self.u) * n).reshape(-1, n)

    def middles(self, x, tile=None):
        """-> the middle of x in each drawing"""
        return np.array([at_share(h, self.BINS, .5) for h in self.heaps(x, tile)])


def at_share(h, e, q):
    c = np.r_[0, np.cumsum(h)]; return float(np.interp(q * c[-1], c, e)) if c[-1] else np.nan


def ends(v):
    a, b = np.percentile(v, (5, 95), axis=0); return f"{a:+.2f} to {b:+.2f}"


def halves(sq, z, faint, who, n):
    """The walks in two halves by lot, SPLITS times over -> each time, of each half's own dots, the middle of a square's bold ones and how far its faint ones bring the middle of all of them from it; nan where a half has under 3 bold dots there.
    By WALKS, not by dots: a walk that stands high by itself is found faint for it, one that stands low is not (asked.py). Where it stands the bold are nearer, and the bold as a whole stand low all the same: that pull is no other walk's, so no half shares it with the other, and it does not speak"""
    walks, r, out = np.unique(who), np.random.default_rng(7), []
    for _ in range(SPLITS if len(walks) > 1 else 0):
        side = np.zeros(int(walks.max()) + 1, bool); side[r.permutation(walks)[:len(walks) // 2]] = True; two = []
        for h in (side[who], ~side[who]):
            m = []
            for q in (h & ~faint, h):
                i = np.flatnonzero(q); o = i[np.lexsort((z[i], sq[i]))]; c = np.bincount(sq[o], minlength=n); a = np.cumsum(c) - c; v, t = np.full(n, np.nan), c >= 3; v[t] = (z[o[a[t] + (c[t] - 1) // 2]] + z[o[a[t] + c[t] // 2]]) / 2; m.append(v)
            two.append((m[0], m[1] - m[0]))
        out.append(two)
    return out


def witness(what, sq, w, H, tile, say):
    """4: w what a witness knows of the height of the squares sq. Where, from place to place, the faint dots pull the floor one way, how much of the way does w go with them? Two thirds or more with its whole range, and the surface all make is the nearer; a third or less, the bold's.
    One height a tile is out of everything, so no zero of the witness is used and an even lift of the whole lot is NOT seen here; and each half of the walks is asked only with the other half's pull (`halves`), so neither chance nor one walk by itself speaks"""
    U, t = np.unique(tile, return_inverse=True); top, low = np.zeros((2, len(U))); many, seen = [], np.zeros(len(U), bool)
    for (b0, d0), (b1, d1) in (((a[sq], d[sq]) for a, d in two) for two in H):
        k = np.flatnonzero(np.isfinite(w + b0 + b1)); k = k[np.abs(w[k] - b0[k] - TD.middles(t[k], w[k] - b0[k])[0]) <= 3 * CLIP] if len(k) else k; k = k[np.bincount(t[k], minlength=len(U))[t[k]] >= 20]; i = t[k]; n = np.maximum(np.bincount(i, minlength=len(U)), 1); many.append(len(k)); seen[i] = True
        if len(k):
            out = lambda v: v - (np.bincount(i, v, len(U)) / n)[i]; clip = lambda v: out(np.clip(v - TD.middles(i, v)[0], -CLIP, CLIP)); e0, e1, p0, p1 = clip(w[k] - b0[k]), clip(w[k] - b1[k]), out(d0[k]), out(d1[k])  # noqa: E731
            top += np.bincount(i, (e0 * p1 + e1 * p0) / 2, len(U)); low += np.bincount(i, p0 * p1, len(U))
    n = int(np.mean(many)) if many else 0
    if n < LEAST or seen.sum() < PLACES:
        say(f"{what}: {n:,} squares that two halves of the walks know, in {seen.sum()} tiles ({LEAST:,} in {PLACES} asked): NOT TOLD."); return 0, np.nan
    r = Anew(np.flatnonzero(seen)).r; T, B = r @ top[seen], r @ low[seen]; sure = np.percentile(B, 5) > 0; lo, hi = np.percentile(T / np.where(np.abs(B) > 1e-9, B, 1e-9), (5, 95)); g = top.sum() / low.sum(); v = 0 if not sure else 1 if lo > SHARE else -1 if hi < 1 - SHARE else 0
    say(f"{what}: some {n:,} squares in {seen.sum()} tiles, the faint dots' pull that both halves of the walks see differing by {np.sqrt(max(0, low.sum() / sum(many))):.2f} in from place to place" + (f"; it goes {g:+.2f} of the way with them ({lo:+.2f} to {hi:+.2f}; 0 it stays with the bold, 1 it stands where all ground dots have the floor)" if sure else ", no more than chance") + f": {V_TWIN[v]}."); return v, g


def everywhere(H, tile, w):
    """4, no twin: of the faint dots' pull, how much is there where the OTHER half of the walks sees the least of it (in each 12 ft tile, for `witness` takes each tile's own middle out: the half of its squares where the floor of a square and its eight neighbours is pulled up least)? None, and the pull lives in places, which `witness` judges;
    all, and it is everywhere alike, of which no shape says anything. -> the share, and its two ends by whole tiles drawn anew"""
    U, t = np.unique(tile, return_inverse=True); S = np.zeros((4, len(U))); round_ = lambda v: sum(np.pad(v, 1)[1 + y:1 + y + v.shape[0], 1 + x:1 + x + w] for y in (-1, 0, 1) for x in (-1, 0, 1))  # noqa: E731
    for d0, d1 in ((two[i][1], two[1 - i][1]) for two in H for i in (0, 1)):
        k = np.flatnonzero(np.isfinite(d0 + d1)); i, e = t[k], np.clip(d0[k], -CLIP, CLIP); c = np.isfinite(d1).reshape(-1, w); near = (round_(np.clip(np.nan_to_num(d1), -CLIP, CLIP).reshape(-1, w)) / np.maximum(round_(c.astype(float)), 1)).ravel()[k]; o = np.lexsort((np.random.default_rng(3).random(len(k)), near, i)); n = np.bincount(i, minlength=len(U)); few = np.zeros(len(k)); few[o] = np.arange(len(k)) - (np.cumsum(n) - n)[i[o]] < n[i[o]] / 2
        S += [np.bincount(i, e * few, len(U)), np.bincount(i, few, len(U)), np.bincount(i, e, len(U)), np.bincount(i, minlength=len(U))]
    k = np.flatnonzero(S[3] > 0)
    if len(k) < PLACES or abs(S[2].sum() / S[3].sum()) < MOVED / 2:      # (no pull to speak of: no share of it either)
        return np.nan, np.nan, np.nan
    f = lambda a: a[0] / np.maximum(a[1], 1e-9) / np.where(np.abs(a[2]) > 1e-9, a[2], 1e-9) * a[3]; R = Anew(k).r @ S[:, k].T; lo, hi = np.percentile(f(R.T), (5, 95)) if len({*np.sign(np.percentile(R[:, 2], (5, 95)))}) == 1 else (-np.inf, np.inf); return float(f(S.sum(1))), lo, hi      # (a pull no surer than chance has no share)


def near_looks(path, leave, grid, w, h):
    """ground-passes.json's near looks -> by pass: square, height (in), a key of its own. A walk left out is passed over before anything of it is read"""
    J = json.load(open(path)); un = lambda t, k: np.frombuffer(zlib.decompress(base64.b64decode(t)), k); S, Z, K = [], [], []  # noqa: E731
    if [J[k] for k in ("w", "h", "i0", "j0")] != [w, h, grid["i0"], grid["j0"]]:
        return None
    for i, x in enumerate(J["walks"]):
        if x.get("walk", UNREAD) in (*leave, UNREAD) or "sk" not in x:
            continue
        k, z = un(x["sk"], "<i4").astype(np.int64), un(x["sz"], "<f4"); p = k // (w * h); ok = np.isfinite(z) & (~np.isin(p, np.flatnonzero(un(x["loose"], "|u1"))) if x.get("loose") else True); S.append(k[ok] % (w * h)); Z.append(z[ok] / IN); K.append(i * 10 ** 6 + p[ok])
    return tuple(np.concatenate(v) for v in (S, Z, K)) if S else None


def cause(D4, heap, say_, count, by_all, by_bold):
    """Which part makes D4, by 6.128 (4)"""
    if abs(D4) < MOVED:
        return "NONE"
    if abs(by_bold) >= MOVED and by_bold * D4 > 0 and heap / D4 >= SHARE:
        return "THE DRAWING"
    if say_ / D4 >= SHARE and (by_all - by_bold) * D4 > 0 and abs(by_all - by_bold) >= abs(say_) / 2:
        return "THE FAINT DOTS"
    if (heap + count) / D4 >= SHARE and by_all * np.sign(D4) < MOVED:
        return "TWO HEAPS"
    return "SEVERAL"


WHO = {1: ("THE SURFACE IS RIGHT", "the dots drawn whole are the ones that stand off"), -1: ("THE BOLD ARE RIGHT", "the faint dots pull the surface off"), 0: ("NOT TOLD", "the twin does not tell whose middle is the wrong one")}
ALIKE = ("NOT TOLD", "where the pull differs from place to place the twin stays with the bold, but too much of it is everywhere alike, and of that the twin's shape says nothing")


def level(nm, D, S, V, T=None, M=None, passes=None, leave=(), say=print):
    """One map. D: tune_dots `read`; S, V: what ground-sheet.mjs --level wrote of it, all ground dots making the pieces and the bold alone -> its numbers and words"""
    at = f"  {nm}: WHY"; g = S["grid"]; h, w = S["mid"].shape; own = np.round(D["P"][:, 2] * 100); use = (D["used"] == 1) & (S["sort"] != 255); faint = S["faint"] > 0; on = S["on8"] > 0; sq = S["sq"]; near = GJ.FAR * CM; assert len(own) == len(on) == len(V["on8"]), "not of this file's dots"
    tile_of = lambda q: (q // w // 12) * 100003 + q % w // 12; R = dict(name=nm)  # noqa: E731
    # 2. no twin: how far the usual bold dot is moved
    k = np.flatnonzero(use & ~faint & (S["sort"] == 1) & np.isfinite(S["at"]) & np.isfinite(V["at"])); k = k[(np.abs(S["at"][k] - own[k]) <= near) & (np.abs(V["at"][k] - own[k]) <= near)]; a, b = (S["at"][k] - own[k]) / CM, (V["at"][k] - own[k]) / CM; A = Anew(tile_of(sq[k])); x, y = middle(a), middle(b); Z = np.c_[A.middles(a), A.middles(b)]; R |= dict(by_all=x, by_bold=y)
    many = np.bincount(sq[(S["sort"] == 1) & (sq >= 0)], minlength=w * h); few = np.bincount(sq[(S["sort"] == 1) & (sq >= 0) & faint], minlength=w * h); part = (few / np.maximum(many, 1))[sq[k]]; sets = (("none", part == 0), ("under 1 in 10", (part > 0) & (part < .1)), ("1 in 10 to 1 in 4", (part >= .1) & (part < .25)), ("more", part >= .25))
    say(f"{at} 2, NO TWIN: the usual dot drawn whole is moved {x:+.2f} in by the surface ({ends(Z[:, 0])}; {len(k):,} dots); by the one the bold make alone {y:+.2f} ({ends(Z[:, 1])}), so the faint dots' say is {x - y:+.2f}. By how many of its square's ground dots are faint: " + "; ".join(f"{t} {middle(a[q]):+.2f} ({q.sum():,})" for t, q in sets if q.sum() >= 300) + ".")
    # 3. no twin: over and under
    k = np.flatnonzero((S["sort"] == 1) & np.isfinite(S["at"])); e = (own[k] - S["at"][k]) / CM; f = faint[k]; alone = np.isnan(D["share"][k]); two = lambda q: f"{((e[q] > TAIL[0]) & (e[q] <= TAIL[1])).sum():,} over, {((e[q] < -TAIL[0]) & (e[q] >= -TAIL[1])).sum():,} under"  # noqa: E731
    say(f"{at} 3, NO TWIN, in no word: ground dots {TAIL[0]} to {TAIL[1]} in off the surface: all {two(e == e)}; drawn whole and borne out {two(~f & ~alone)}; drawn whole, nobody else looked {two(alone)}; faint {two(f)}.")
    names = np.isin(D["kind"], GJ.THING) & use; say(f"{at}, TOLD: of the dots used as ground {names.sum():,} are named a thing and never move; the faint are {100 * (faint & use).sum() / max(1, use.sum()):.1f}% of them. By walk, in the file's order, faint in 100 and, of those, over to under the surface: " + "; ".join(f"{100 * f[q].mean():.0f}, {(e[q & f] > 0).sum():,} to {(e[q & f] < 0).sum():,}" for q in (who_ == n for who_ in (np.repeat(np.arange(len(D["walks"])), [n for _, n in D["walks"]])[k],) for n in np.unique(who_)) if q.sum() > 300) + ".")
    sq_ = np.arange(w * h); ta = tile_of(sq_); cb = V["centre8"].ravel() / CM; twin = 0; k = np.flatnonzero((S["sort"] == 1) & (sq >= 0) & np.isfinite(S["mid"].ravel()[np.maximum(sq, 0)])); H = halves(sq[k], own[k] / CM, faint[k], np.repeat(np.arange(len(D["walks"])), [n for _, n in D["walks"]])[k], w * h)
    if passes and os.path.exists(passes):
        P = near_looks(passes, leave, g, w, h)
        if P is None:
            say(f"{at} 4, THE NEAR LOOKS, in no word: none kept on this map's own squares.")
        else:
            witness(f"{at} 4, THE NEAR LOOKS, in no word (they had votes on which dots are faint)", P[0], P[1], H, P[2] * 10 ** 9 + ta[P[0]] % 10 ** 9, say)
    if T is not None:
        B = np.linalg.inv(M); up = TD.upright(B); P = D["P"] @ B[:3, :3].T + B[:3, 3]; rise = B[:3, 2]; lift = lambda z, r: P[r] + ((z[r] - own[r]) / 100.)[:, None] * rise  # noqa: E731
        zb = np.where(np.abs(V["at"] - own) <= near, V["at"], own); za = np.where(on, S["at"], own); bold, all_ = np.flatnonzero(use & ~faint), np.flatnonzero(use & (on | ~faint)); rows = ((own, bold), (zb, bold), (za, bold), (za, all_), (S["z8"].astype(float), all_), (V["z8"].astype(float), np.flatnonzero(use & ((V["on8"] > 0) | ~faint))))      # (the last: D4 of the surface the bold make alone)

        def zeros(steps, start=0., keep=False):
            out, off = [], []
            for z, r in rows:
                X, q = TD.level_of(T, lift(z, r), up, steps, start); out.append(q / IN)
                if keep:
                    G = T.ground_at(X); ok = G["ok"] & ~T.T["g"]["step"][np.maximum(G["id"], 0)]; off.append((G["err"][ok] / IN, tile_of(np.where(sq[r] >= 0, sq[r], 0))[ok], int(G["ok"].sum()), int((G["ok"] & ~ok).sum())))
            return np.array(out), off
        z, off = zeros(False, keep=True)
        if min(len(v[0]) for v in off) < 50:
            say(f"{at} 1, BY THE TWIN: it knows the ground under too few of the dots: NOT TOLD.")
        else:
            judged, _ = zeros(True); over, _ = zeros(True, -2 * judged[0] * IN); A = Anew(off[0][1], np.concatenate([v[1] for v in off])); Z = np.stack([q + A.middles(*v[:2]) for q, v in zip(z, off)], 1); d = np.diff(z); E = np.diff(Z, axis=1); D4 = z[4] - z[0]; R |= dict(D4=D4, heap=d[0], say=d[1], count=d[2], round=d[3], judged=judged[4] - judged[0], over=over[4] - over[0], own=z[5] - z[0], own_judged=judged[5] - judged[0])
            say(f"{at} 1, D4 IN ITS STEPS, the twin's step squares out of the zero: the bold dots laid on the surface they make alone {d[0]:+.2f} in ({ends(E[:, 0])}); the faint given a say in it {d[1]:+.2f} ({ends(E[:, 1])}); the faint counted in {d[2]:+.2f} ({ends(E[:, 2])}); whole centimetres {d[3]:+.2f}: together {D4:+.2f} ({ends(Z[:, 4] - Z[:, 0])}). As the judge has it, step squares in: {R['judged']:+.2f}; the same brought from the other side {R['over']:+.2f} (two answers for one file are the fault of 6.128 (2), no floor's). Step squares hold {off[0][3]:,} of the {off[0][2]:,} dots of today that it judges.")
            say(f"{at} 1, D4 OF THE SURFACE THE BOLD MAKE ALONE, the same way: {R['own']:+.2f} in ({ends(Z[:, 5] - Z[:, 0])}); as the judge has it {R['own_judged']:+.2f}.")
            R["cause"] = cause(D4, d[0], d[1], d[2], R["by_all"], R["by_bold"]); put = lambda v: np.c_[D["P"][:, :2], v / 100.]; own_word = (GJ.of_sets(T, M, put(S["z8"].astype(float)), all_)[2] - GJ.of_sets(T, M, D["P"], bold)[2]) / IN  # noqa: E731
            if abs(own_word - R["judged"]) > .005:
                raise SystemExit(f"{at}: VOID: the judge's own way makes D4 {own_word:+.3f} and this print {R['judged']:+.3f}: a fault of the code, and nothing above is read")
        q = np.flatnonzero(np.isfinite(cb)); X = np.c_[(q % w + .5 + g["i0"]) * g["cellM"], (q // w + .5 + g["j0"]) * g["cellM"], cb[q] * IN] @ B[:3, :3].T + B[:3, 3] - z[0] * IN * up; G = T.ground_at(X); y = np.full(w * h, np.nan); ok = G["ok"] & ~T.T["g"]["step"][np.maximum(G["id"], 0)]; y[q[ok]] = cb[q[ok]] - G["err"][ok] / IN; twin, _ = witness(f"{at} 4, THE TWIN'S SHAPE", sq_, y, H, ta, say)
    R["even"] = a, lo, hi = everywhere(H, ta, w); R["shape"] = twin; R["twin"] = 0 if twin < 0 and not hi <= 1 - SHARE else twin
    say(f"{at} 4, NO TWIN, HOW MUCH OF THE PULL IS EVERYWHERE ALIKE, and so judged by nothing here: " + (f"{100 * a:.0f} in 100 ({100 * lo:.0f} to {100 * hi:.0f})" if np.isfinite(lo) else "not told, there is hardly a pull, or none surer than chance") + f", taken where the other half of the walks sees the least of it. THE BOLD ARE RIGHT is said only where the whole range is {100 * (1 - SHARE):.0f} or less."); return R


def word(R, say=print):
    """What the table of 6.128 (5) makes of one map's numbers"""
    c = R.get("cause"); w, why = ALIKE if R["shape"] < 0 and not R["twin"] else WHO[R["twin"]]; s = f"  {R['name']}: WHY, THE WORD: "
    if c is None:
        say(s + f"no twin here, so neither D4 nor whose middle is the wrong one is told; the dots drawn whole are moved {R['by_all']:+.2f} in, {R['by_all'] - R['by_bold']:+.2f} of it by the faint ones' say."); return None, w
    t = {"NONE": "with the step squares out of the zero the floor stands within a tenth of an inch", "THE DRAWING": "the surface stands off the very dots that make it: the drawing's own fault, to be mended in ground-sheet.js", "THE FAINT DOTS": f"the say of the faint dots moves it. {w}: {why}" + (f". But {100 * R['even'][0]:.0f} in 100 of the pull is everywhere alike, and of that nothing is said" if R["twin"] > 0 else ""), "TWO HEAPS": "the usual dot is not moved: D4 is made by which dots are in the two heaps and how wide each is, and by no floor", "SEVERAL": f"no one part makes two thirds of it. By the twin's shape: {w}"}[c]
    say(s + f"{c}: {t}."); return c, w


def run(folder, maps, clean=None, tie=None, leave=(), say=print):
    """-> {name: (cause, who)}, {name: its numbers}, {name: the word of the bold's own surface}"""
    J = json.load(open(os.path.join(folder, "said.json"))); T = M = None; W, N, O = {}, {}, {}
    say("WHY THE FLOOR STANDS HIGHER OR LOWER AS ONE SURFACE (docs/TWIN-TUNING.md 6.128, frozen before this run; in, + is up; no bar of 6.122 moves and no map changes):")
    if clean:
        from tune_clean import Clean
        T, M = Clean(clean), np.array(json.load(open(tie))["M"], float).reshape(4, 4)
    for o in J["maps"]:
        nm = o["name"]
        if "bold" not in o:
            say(f"  {nm}: WHY: step 0 did not let it through, so it is not asked."); continue
        D, S, V = TD.read(maps[nm]), GJ.load(folder, o), GJ.load(folder, o["bold"]); R = N[nm] = level(nm, D, S, V, T, M, os.path.join(os.path.dirname(maps[nm]), "ground-passes.json"), leave, say); W[nm] = word(R, say); b = o["bold"]
        if b["word"] != "HOLDS":
            O[nm] = f"{b['word']} step 0"
        elif T is not None:
            O[nm], _, note = GJ.one_map(b["name"], D, V, T, M, dict(J, maps={b["name"]: b}), say); say(f"  {b['name']}: STEP 1: {O[nm]}{': ' if note else ''}{'; '.join(note)}. (Its D4 is read above, with the step squares out, and says little: its pieces are made of the very dots it is held to.)")
        else:
            O[nm] = "HOLDS step 0"
        say(f"  {nm}: WHY 5, THE SURFACE THE BOLD MAKE ALONE, by 6.122's bars: {O[nm]}. It is the mend only if the word above says THE BOLD ARE RIGHT.")
    return W, N, O


def main(a):
    clean = tie = None; leave = ()
    if "--twin" in a:
        i = a.index("--twin"); clean, tie = a[i + 1:i + 3]; del a[i:i + 3]
    if "--leave" in a:
        i = a.index("--leave"); leave = tuple(a[i + 1].split("+")); del a[i:i + 2]
    run(a[0], dict(x.split("=", 1) for x in a[1:]), clean, tie, leave)


if __name__ == "__main__":
    __import__("ground_sheet_level_yard").selftest() if "--selftest" in sys.argv else main(sys.argv[1:])
