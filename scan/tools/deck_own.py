#!/usr/bin/env python3
"""
AN OPEN DECK THAT ONLY AN OUTLINE OF ARCORE'S MADE, ASKED OF THE WALKS' OWN CELLS (core session, 2026-12-31; docs/TWIN-TUNING.md 6.106). Most of the map's open decks are a level plane ARCore found, painted 3 ft round a scrap of evidence and never held
against that evidence's height. Two study words of surfaces.py, both OFF. Nothing of the lidar's and nothing of the twin's is read here.

  deck-why   a print: who made each open deck square, and what the walks' own cells and ground say of it. No file of the map changes. With `tops` the squares go into square-tops.npz (why_*)
  deck-own   a square that is boards by a plane ALONE (no cells of its own lie flat there or are named a floor's by today's rules) stays only
               where a plane over it lies 1 ft or more over ITS OWN walk's ground (or that walk saw no ground within 3 ft), and is BORNE within 3 ft;
               or where the walks' ground itself stands a deck's height over the yard (they took the boards for their ground).
             Else it is a weak look, and the square is let go of: no deck, and nothing solid in its place

RISE   a plane is level, so ARCore's own height of it holds at every square of it: its rise is that less its own walk's ground there, not the middle of its outline
BORNE  3 cells or more within 6 in of the plane's rise, from two pictures or more of any walk, half as many as the ground cells there or more; cells named a floor's, or any built ones where the square lies flat by its shape. A wall's cells cross every height, and bear no
       plane. Each cell's height is over its own walk's ground, so walks that part in height are not set against each other

  ask(S, acts)      what surfaces.py calls: S its names as they stand when the walks' own boards are made -> what is kept of it, `let` the squares let go of
  told(S, J)        what tune_tops.py calls when the map is made -> the arrays of the dump; it prints who made what
  true_deck(let, m) O3b: what it would do to a deck known to be one
  against(a, b)     O0 of the pass rules, and O3: two made maps' folders, the second with the word -> (word, word, line)
  python -I scan/tools/deck_own_yard.py             the self-test, through surfaces.py
"""
import base64
import json
import os
import sys
import time
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage  # noqa: E402

FT = .3048
S8 = np.ones((3, 3))
# THE NUMBERS (6.106). None is a word of a run, and none is moved after the first one on a real lot. The least rise is surfaces.py's own for cells (DECK_M, 0.3 m), the reach round the evidence its own too (FLOOR_FILL_FT, 3 ft)
CELLS, PICS, WITHIN = 3, 2, .5                                     # cells that bear a plane, from so many pictures, within so many ft of it
GROUND_BY = 3.                                                     # ft: how near a plane's own walk must have seen the ground to say how high the plane lies over it
MADE = ("none", "their own cells' shape", "their name", "an ARCore floor plane alone", "a shape of the lidar's")
SHAPE, NAME, PLANE, LIDAR = 1, 2, 3, 4
IN_MAP, LET, CUT, ELSE = 1, 2, 3, 4                                # why_state: an open deck of the map; let go of by deck-own; taken off because the ground was seen through it; boards the map has as something else (solid, under a roof, on a lidar shape)
RISE_KNOWN, BORNE, BORNE_BY, UP, HOLDS = 1, 2, 4, 8, 16             # why_flags (HOLDS: ONE plane there is borne within 3 ft and lies 1 ft up or over ground not seen; two planes may not lend each other a half)
TRUE_TOLD, TRUE_LOST = 40, .25                                     # (O3b, written before any run) the first lot's own deck as a check: squares there that a plane alone tells, and the share of them deck-own may let go of
GROUNDS = (0, 1, 2, 3, 9, 10)                                      # the ground map's kinds that are ground, or none
TAG = "deck-why, deck-own; built things for the fused model"

at_ = lambda v, f="{:.1f}": "/".join(f.format(x) for x in np.percentile(v, (20, 50, 80))) if len(v) else "-"  # noqa: E731
pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"  # noqa: E731
un = lambda j, k: np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8).reshape(j["h"], j["w"])  # noqa: E731


def by_middle(key, v, n):
    """The middle value of each square's cells; nan where it has none"""
    out = np.full(n, np.nan)
    if len(key):
        o = np.lexsort((v, key)); k, v = key[o], v[o]; b = np.flatnonzero(np.r_[True, np.diff(k) != 0]); c = np.diff(np.r_[b, len(k)]); out[k[b]] = (v[b + (c - 1) // 2] + v[b + c // 2]) / 2
    return out


def pictures(key, src, n):
    """How many different sources each square's cells come from"""
    return np.bincount(np.unique(key.astype(np.int64) * 10 ** 10 + src) // 10 ** 10, minlength=n) if len(key) else np.zeros(n, int)


def seen_ground(w, i0, j0, W, H, cell, low=.15, kinds=(1, 3, 4, 5)):
    """The ground this walk SAW, by square, m (its own frame, its own size); nan where it saw none (what cloud_study.ground_step takes for ground, three cells or more). square_looks.py grounds() has a height under every cell, a wall's too: the nearest ground's, from however far"""
    m = np.isin(w["kind"], kinds) & (np.abs(w["h"]) <= low) & (w["q"] >= 1) & (w["used"] != 4); c, r = np.floor(w["e"][m] / cell).astype(np.int64) - i0, np.floor(w["n"][m] / cell).astype(np.int64) - j0; k = (c >= 0) & (r >= 0) & (c < W) & (r < H); at = r[k] * W + c[k]; n = np.bincount(at, minlength=H * W)
    with np.errstate(all="ignore"):
        g = np.bincount(at, w["gy"][m][k], H * W) / n
    return np.where(n >= 3, g, np.nan).reshape(H, W)


def true_deck(let, m):
    """O3b: of the squares (m) of a deck known to be one that only a plane tells, how many the rule lets go of -> (squares, let go of, word)"""
    n, x = int(m.sum()), int((let & m).sum()); return n, x, "NOT TOLD" if n < TRUE_TOLD else "HOLDS" if x <= TRUE_LOST * n else "FAILS"


def lean(z, m, cell):
    """How much a sheet of heights leans over these squares, rise over run in %; nan where it is known on fewer than 12"""
    y, x = np.nonzero(m & np.isfinite(z))
    if len(y) < 12:
        return np.nan
    a = np.linalg.lstsq(np.c_[x * cell, y * cell, np.ones(len(x))], z[y, x], rcond=None)[0]; return 100 * float(np.hypot(*a[:2]))


def ask(S, acts=False, say=print):
    """S: surfaces.py's names when the walks' own boards are made (built_of done, no lidar yet). -> None where no cells are kept, else what told() wants, with `let`: the squares deck-own lets go of, or would"""
    t0 = time.time(); H, W, i0, j0, cell = int(S["H"]), int(S["W"]), int(S["i0"]), int(S["j0"]), float(S["CELL"]); n = H * W; sq = (cell / FT) ** 2; walks = S["CLOUD_MAP"]; bst = S["bstat"]; boards, flat, floors = bst["_boards"], bst["_flat"], bst["_floors"]
    if len(walks) != len(S["Ps"]) or not any(len(w["e"]) for w in walks):
        say(f"  AN OPEN DECK BY A PLANE ALONE ({TAG}): not asked, no cells are kept (no --cloud): the map as it was."); return None
    import cloud_study as CS
    import square_looks as SQLK
    f = lambda m: f"{int(m.sum()) * sq:,.0f}"; alone = boards & ~flat; ring = max(1, int(round(S["FLOOR_FILL_FT"] / (cell / FT)))); wide = lambda m: ndimage.binary_dilation(m, S8, iterations=ring) if m.any() else m  # noqa: E731
    key, BH, BK, BS = (np.asarray(S[k]) for k in ("bkey", "BH", "BK", "BS")); mine = S["bok"] & np.isin(BK, (8, 9)) & (BH > .15) & (BH <= S["STRUCT_TOP_M"]) & S["bin_"]; covers = np.zeros((H, W), bool)
    for _q, _k, m in floors:
        covers |= m
    k = np.flatnonzero(mine & wide(covers).ravel()[key]); key, BH, BS, floor = key[k], BH[k], BS[k], BK[k] == 9; lies = floor | bst["_flat0"].ravel()[key]; ground_all = np.asarray(S["ground_all"]).ravel(); G = SQLK.grounds(walks, i0, j0, W, H, cell)
    high = np.where(np.isfinite(e_ := by_middle(key[floor], BH[floor], n)), e_, by_middle(key, BH, n)).reshape(H, W)      # (the evidence's own height: the cells named a floor's, else all that are built)
    borne, by, known, low, holds, last, level = *(np.zeros((H, W), bool) for _ in range(3)), np.full((H, W), np.nan), np.zeros((H, W), bool), np.full((H, W), -1, np.int16), []
    seen, near, fill = {}, {}, {}
    for i, (q, j, on) in enumerate(floors):
        m, _hm = S["PM"][q][1][j]; y, tilt = S["FLOOR_OF"][q][j]; asc = walks[q].get("asc", 1.)
        if q not in seen:
            g = seen_ground(walks[q], i0, j0, W, H, cell) * asc; d, at = ndimage.distance_transform_edt(~np.isfinite(g), return_indices=True) if np.isfinite(g).any() else (np.full((H, W), 1e9), np.zeros((2, H, W), int)); seen[q], near[q], fill[q] = g, d * cell / FT <= GROUND_BY + 1e-9, (g[at[0], at[1]], SQLK.near_filled(G[q]) if np.isfinite(G[q]).any() else np.full((H, W), np.nan))
        rise = y * asc - fill[q][0]; own = y - fill[q][1] / asc      # (rise: over the ground its walk saw. own: over what that walk's cells there are counted from, m of its own, as the cells' heights are)
        k = np.flatnonzero(m.ravel()[key] & lies & (np.abs(BH - own.ravel()[key]) <= WITHIN * FT)); c = np.bincount(key[k], minlength=n); b = (m.ravel() & (c >= CELLS) & (pictures(key[k], BS[k], n) >= PICS) & (2 * c >= ground_all)).reshape(H, W); w_ = on & wide(b); r_ok = near[q] & on; good = w_ & (~near[q] | (rise >= S["DECK_M"][0] - 1e-9)); borne |= b & on; by |= w_; holds |= good; last[on] = i; low = np.where(on, np.where(near[q], rise, np.nan), low); known = np.where(on, near[q], known)
        ev = m & bst["_ev"]; cy, cx = np.array(np.nonzero(m)).mean(1); w = walks[q]; far = float(np.min(np.hypot(w["ce"] / cell - i0 - .5 - cx, w["cn"] / cell - j0 - .5 - cy)) * cell / FT) if "ce" in w and len(w["e"]) else np.nan; gap = (high - own)[ev & np.isfinite(high)]
        level.append(dict(walk=q, size=int(m.sum()) * sq, painted=int((on & boards).sum()) * sq, alone=int((on & alone).sum()) * sq, seen=ev.sum() / m.sum(), borne=(b & m).sum() / m.sum(), known=(near[q] & m).sum() / m.sum(), rise=np.percentile(rise[near[q] & m], (20, 50, 80)) / FT if (near[q] & m).any() else np.full(3, np.nan), gap=float(np.median(gap)) / FT if len(gap) else np.nan, lean=tilt, ground=lean(seen[q], m, cell), far=far))
    h = np.where(S["plane_floor"] > 0, S["plane_floor"], S["sq_stats"](mine)[2]); st = CS.ground_step(walks, i0, j0, W, H, cell, S["deck_sq"] | S["solid_sq"]) if alone.any() else np.full((H, W), np.nan); up = np.isfinite(st) & (st >= np.maximum(.2, .5 * h)); let = alone & ~holds & ~up
    word = "let go of" if acts else "would let go of"; a = alone & S["deck_sq"]; x = a & ~by; y_ = a & by & ~holds
    say(f"  AN OPEN DECK BY A PLANE ALONE ({TAG}): the walks' own boards {f(boards)} sq ft (under ceilings and on the lidar's shapes among them), {f(alone)} by an ARCore floor plane alone, {len(floors)} planes. Of the {f(a)} under no ceiling {word} {f(let & a)}: no cells within {S['FLOOR_FILL_FT']:.0f} ft bear the plane on {f(x & let)}, borne but under 1 ft over its own walk's ground on {f(y_ & let)}. "
        f"Stay {f(a & ~let)}: borne and 1 ft up or its ground not seen {f(a & holds)}, else because the walks' ground itself stands a deck's height over the yard {f(a & up & ~holds)}. {time.time() - t0:.1f} s.")
    P = sorted(range(len(level)), key=lambda i: -level[i]["alone"]); one = lambda i, p: f"{i + 1} w{p['walk'] + 1} {p['size']:.0f}/{p['alone']:.0f} {100 * p['seen']:.0f}/{100 * p['borne']:.0f}% {'/'.join(f'{v:.1f}' for v in p['rise'])} {p['gap']:+.1f} {p['lean']:.0f}/{p['ground']:.0f}% {p['far']:.0f}"  # noqa: E731
    if P:
        say(f"     THE PLANES, the {min(8, len(P))} that make most squares alone, of {len(P)} ({TAG}): number, walk, sq ft of it / alone; share with evidence / borne; rise over its own walk's ground at 20/50/80%, ft; its evidence's height less that; its lean / the ground's under it; ft from its middle to the walker. " + "; ".join(one(i, level[i]) for i in P[:8]) + ".")
        z = [np.array([p[k] for p in level], float) for k in ("gap", "ground", "far")]; r = np.array([p["rise"][1] for p in level]); u = lambda v: at_(v[np.isfinite(v)])  # noqa: E731
        say(f"     ALL {len(P)} PLANES, 20/50/80% of them ({TAG}): rise {u(r)} ft; the evidence less the rise {u(z[0])} ft; the ground's lean {u(z[1])}%; ft to the walker {u(z[2])}; borne nowhere {sum(p['borne'] == 0 for p in level)}; under 1 ft over their own walk's ground in the middle {int((r < S['DECK_M'][0] / FT).sum())}.")
    return dict(let=let, acts=bool(acts), alone=alone, boards=boards, borne=borne, by=by, known=known, rise=low, up=up, holds=holds, last=last, planes=level, st=st)


def told(S, J, say=print):
    """S: the same when structures.json is written. -> the dump's arrays, why_*, a byte or so a square of the whole map; and it says who made the open decks, and what of it was taken off"""
    H, W, i0, j0, cell = int(S["H"]), int(S["W"]), int(S["i0"]), int(S["j0"]), float(S["CELL"]); n = H * W; sq = (cell / FT) ** 2; f = lambda m: f"{int(m.sum()) * sq:,.0f}"; no = np.zeros((H, W), bool); bst = S["bstat"]; get = lambda k: S[k] if S.get(k) is not None else no  # noqa: E731
    deck = S["sk_"] == 5; flat, ld, l_deck = bst["_flat"], bst["_ld"], get("l_deck") if S.get("lidar_b") is not None else no; cut = bst.get("_cut", no); let = bst.get("_let", no) & ~deck if J["acts"] else no; every = J["boards"] | l_deck | deck | cut
    made = np.select([l_deck, flat & ld, flat, J["boards"]], (LIDAR, NAME, SHAPE, PLANE), 0).astype(np.uint8); state = np.select([deck, let, cut, every], (IN_MAP, LET, CUT, ELSE), 0).astype(np.uint8)
    key, BH, BK, BS, BW = (np.asarray(S[k]) for k in ("bkey", "BH", "BK", "BS", "BW")); k = np.flatnonzero(S["bok"] & np.isin(BK, (8, 9)) & (BH > .15) & (BH <= S["STRUCT_TOP_M"]) & S["bin_"]); cells, named = (np.bincount(key[q], minlength=n).reshape(H, W) for q in (k, k[BK[k] == 9])); walks = pictures(key[k], BW[k].astype(np.int64), n).reshape(H, W)
    src, of = np.unique(BS[k], return_inverse=True); sp = np.array([int(s // 100000) * 10 ** 7 + 1 + S["CLOUD_MAP"][int(s // 100000)].get("spell", {}).get(int(s % 100000), -1) for s in src], np.int64); spells = pictures(key[k], sp[of.ravel()], n).reshape(H, W) if len(k) else np.zeros((H, W), int)      # (a walk's kept points, of no picture, are one spell)
    gl = S.get("gl_")
    if gl is None or gl.shape[1:] != (H, W):
        import cloud_study as CS
        gl = CS.ground_through(S["CLOUD_MAP"], i0, j0, W, H, cell)[0]
    lines = np.take_along_axis(gl, np.clip(np.round((S["top_deck"] - .3) / .15), 0, gl.shape[0] - 1).astype(int)[None], 0)[0]; split = lambda m: ", ".join(f"{MADE[v]} {f(m & (made == v))}" for v in (PLANE, NAME, SHAPE, LIDAR))  # noqa: E731
    small = deck & flat & ~bst["_lay"] & ~l_deck; roof = J["boards"] & bst["_roofed"] & ~deck
    say(f"     WHO MADE THE OPEN DECKS ({TAG}): of {f(deck)} sq ft open in the map: {split(deck)} (of those by name {f(deck & (made == NAME) & bst['_flat0s'])} lie flat by their shape as well; {f(small)} with cells of their own in pieces under 16 sq ft, which only a plane joined). Taken off because the ground was seen through their height: {split(cut)}." + (f" LET GO OF by deck-own: {split(let)}." if J["acts"] else "") + f" Boards the map has as something else {f(state == ELSE)}, {f(roof)} of them under a ceiling.")
    for nm, m in (("IN THE MAP BY A PLANE ALONE", deck & (made == PLANE)), ("IN THE MAP BY CELLS", deck & np.isin(made, (SHAPE, NAME)))) + ((("LET GO OF", let),) if J["acts"] else ()):
        r = J["rise"][m & J["known"]] / FT; say(f"     {nm} ({TAG}): {f(m)} sq ft. Rise over the plane's own walk's ground {at_(r)} ft at 20/50/80%, known on {f(m & J['known'])}, under 1 ft on {int((r < S['DECK_M'][0] / FT).sum()) * sq:,.0f}; borne there {f(m & J['borne'])}, within 3 ft {f(m & J['by'])}" + (f"; deck-own would let go of {f(m & J['let'])}" if not J["acts"] and "ALONE" in nm else "") + f"; the walks' ground a deck's height up on {f(m & J['up'])}; the height the map gives {at_(S['top_deck'][m] / FT)} ft. No built cell on {f(m & (cells == 0))}, one walk's on {f(m & (walks == 1))}, one spell's on {f(m & (spells == 1))}. "
                                                              f"Lines to the ground through their height: none on {f(m & (lines == 0))}, {S['DECK_SEEN']} or more on {f(m & (lines >= S['DECK_SEEN']))}.")
    n_, x_, w_ = true_deck(J["let"], l_deck & J["alone"])
    say(f"     A DECK KNOWN TO BE ONE ({TAG}): where the lidar's shape is a deck's and the walks' own cells bore that out, an ARCore floor plane alone tells {n_ * sq:,.0f} sq ft; deck-own's answer there is to let go of {x_ * sq:,.0f}, {pc(x_, n_)} ({100 * TRUE_LOST:.0f}% at most, of {TRUE_TOLD} or more). 6.106 O3b, asked of the first lot: {w_}. They stay decks whatever it says: the lidar judges here and is not asked by the word.")
    L = J["planes"]; b = lambda v, t: np.minimum(v, np.iinfo(t).max).astype(t)  # noqa: E731
    return dict(why_acts=np.array("deck-own" if J["acts"] else "deck-why"), why_made=made, why_state=state, why_let=J["let"], why_plane=J["last"], why_rise=J["rise"].astype(np.float32), why_flags=(J["known"] * RISE_KNOWN | J["borne"] * BORNE | J["by"] * BORNE_BY | J["up"] * UP | J["holds"] * HOLDS).astype(np.uint8), why_cells=b(cells, np.uint16), why_named=b(named, np.uint16), why_walks=b(walks, np.uint8), why_spells=b(spells, np.uint8), why_lines=b(lines, np.uint16),
                why_high=np.where(every, S["top_deck"], 0).astype(np.float32), **{f"why_p_{k}": np.array([p[k] for p in L], np.float32) for k in ("walk", "size", "painted", "alone", "seen", "borne", "known", "rise", "gap", "lean", "ground", "far")})


O3_MOST = 6                                                        # (O3, written before any run) sq ft of open deck the first lot may lose. By the logs the walks alone have 6 there: it can hardly fail, and O3b is the one that asks


def parts(a, b, let, made, keep=(SHAPE, NAME, LIDAR)):
    """O0's own work, step_tilt.py's too (6.107): two maps' folders, the squares the second let go of, who made them, and whose may never go -> what differs, and `bad`, what should not; None where the maps are not on the same squares"""
    (A, KA), (B, KB) = ([json.load(open(os.path.join(d, x))) for x in ("structures.json", "surfaces-map.json")] for d in (a, b)); size = ("i0", "j0", "w", "h")
    if any(X[k] != A[k] for X in (B, KA, KB) for k in size):
        return None
    x, y, p, q = un(A, "kinds"), un(B, "kinds"), un(KA, "kinds"), un(KB, "kinds"); bad = []; n = lambda m: int(m.sum())  # noqa: E731
    lost = (x == 5) & (y != 5); away = lost & ~let; other = (x != y) & ~lost; tops = (un(A, "tops") != un(B, "tops")) & ~lost; own = lost & np.isin(made, keep); turned = lost & ~np.isin(y, (0, 6, 255))
    more = [k for k in sorted(set(A) | set(B)) if k not in (*size, "kinds", "tops", "seenTops", "what", "enc", "unitDm", "cellM", "notSeen") and A.get(k) != B.get(k)] + [k for k in sorted(set(KA) | set(KB)) if k not in ("kinds", "detail") and KA.get(k) != KB.get(k)]
    if "seenTops" in A and "seenTops" in B and ((un(A, "seenTops") != un(B, "seenTops")) & ~lost).any():
        more.append("seenTops")
    ch = p != q; hard = ch & ~((p == 5) & (q != 5) & np.isin(q, (*GROUNDS,))) & ~(np.isin(p, GROUNDS) & np.isin(q, GROUNDS)); hard |= ch & (p == 5) & ~let; near = ndimage.binary_dilation(let, S8, iterations=10) if let.any() else let; gap = np.isin(p, (0, 9, 10)) | np.isin(q, (0, 9, 10)) | let; lab, _ = ndimage.label(gap, S8); tied = near | np.isin(lab, np.unique(lab[let])) & (lab > 0); stray = ch & ~let & ~tied
    for nm, m in (("open decks gone that were not let go of", away), ("squares turned into something else than none", turned), ("other squares changed", other), ("other tops", tops), ("boards with cells of their own, or the lidar's, lost", own), ("squares of the ground map changed that are no ground", hard), ("its ground changed over 10 ft off and in no gap beside", stray)):
        if m.any():
            bad.append(f"{nm} {n(m)}")
    bad += [f"another layer: {k}" for k in more]
    return dict(x=x, y=y, lost=lost, own=own, bad=bad, ground=lambda k: n((p == 5) & ch & np.isin(q, k)), beside=ch & (p != 5))


def against(a, b):
    """O0: is the map made with deck-own (its folder, b) the one made without it (a) but for the squares let go of? And O3, what was lost of it -> (O0's word, O3's word, the line), or None where b was not made with the word"""
    f = os.path.join(b, "square-tops.npz"); D = np.load(f) if os.path.exists(f) else {}
    if "why_acts" not in D or str(D["why_acts"]) != "deck-own":
        return None
    P = parts(a, b, D["why_state"] == LET, D["why_made"])
    if P is None:
        return "FAILS", "NOT TOLD", "O0: the two maps are not on the same squares: FAILS."
    x, y, lost, own, bad, g, near = (P[k] for k in ("x", "y", "lost", "own", "bad", "ground", "beside")); let = D["why_state"] == LET; n = lambda m: int(m.sum()); w0 = "FAILS" if bad else "HOLDS"; w3 = "HOLDS" if n(lost) <= O3_MOST and not own.any() else "FAILS"  # noqa: E731
    return w0, w3, (f"DECK-OWN BESIDE THE MAP WITHOUT IT (6.106 O0, built things for the fused model): solid {n(x == 4)} -> {n(y == 4)} sq ft, open {n(x == 5)} -> {n(y == 5)}: {n(lost)} let go of ({n(lost & (y == 255))} never looked at, {n(lost & (y == 6))} where the lidar's thing was seen not to be), {n((y == 5) & (x != 5))} new. In the ground map they are now turf {g((1, 9))}, paving {g((2, 10))}, porous {g((3,))}, nothing {g((0,))}; "
                    f"ground kinds changed beside them {n(near)}, {n(near & ndimage.binary_dilation(let, S8, iterations=3))} within 3 ft. O0: " + ("nothing else moved, HOLDS" if not bad else "FAILS, " + "; ".join(bad)[:260]) + f". O3, of the first lot alone: {n(lost)} lost ({O3_MOST} at most), {n(own)} with cells of their own (none): {w3}.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["against"] and len(sys.argv) == 4:
        print((against(*sys.argv[2:]) or ("", "", "the second map was not made with deck-own"))[2])
    else:
        raise SystemExit(__doc__)
