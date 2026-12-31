#!/usr/bin/env python3
"""
SMALL SOLIDS THE WALKS ALONE HOLD (core session, 2026-12-31; docs/TWIN-TUNING.md 6.110). Two study words of surfaces.py, both OFF:

  small-why    a print: every piece under WALK_ONLY_SQFT the walks alone hold, how well it was seen, why it stands or falls, and what each arm of 6.110 (2) says of it. The map is the same to the byte
  small-seen   such a piece stands also when TWO WALKS or more have three built cells each on it and at most a fifth of what the walks call the things standing there is a plant. seen_well's own yes (small-by-look) stays a yes

No lidar, no height, no size, no angle in the rule, and nothing that stands today is taken away. Both want small-by-look (in the default), the walks' cells kept (--cloud) and a lidar file: with none there is no bar under which a piece of the walks' would fall.

  python scan/tools/small_seen.py --selftest
  python scan/tools/small_seen.py against <a map's folder> <another's, made with a word of 6.110 or 6.111>     rules S0 and D0
"""
import json
import os
import re
import sys
import time

import numpy as np
from scipy import ndimage

FT, S8 = .3048, np.ones((3, 3), bool)
WALKS, PLANT, LEAST = 2, .2, 3                     # the rule: walks, the most of the names that may be a plant, built cells each walk must have on the piece
UP, PLANTS = (.3, 4.), (2, 6)                      # m over the ground in which the names are counted; the kinds that are a plant (cloud_study.py)
KEPT = 99999                                       # surfaces.py's number for a walk's kept points, which are of no picture
ARMS = ("today", "size 8", "size 4", "no bar", "seen_well 0.45 m", "0.45 m and two walks", "two walks", "two walks and no plant", "that or one walk from 45 degrees")
OLD, RULE = 0, 7                                   # their places in ARMS
BAR = 16.                                          # today's bar, sq ft (surfaces.py WALK_ONLY_SQFT)
ASKED, KEEPS, TAKES, ANYHOW = 1, 2, 4, 8           # small_state, bits: in a piece under the bar; today keeps it; the rule takes it; it stands by something else as well


def own_walks(names):
    """By walk of the map: a number, the same for a walk and its replay (tune_common.REPLAY_OF): a replay is the same walk again and no second one"""
    from tune_common import own_walk
    n = [own_walk((re.findall(r"\d{13}", str(x)) or [str(x)])[0]) for x in names]; return np.array([n.index(x) for x in n], np.int64)


def names_at(walks, i0, j0, W, H, cell):
    """By square: how many of the walks' kept points stand UP over it, and how many of those are called a plant"""
    a, p = np.zeros(H * W), np.zeros(H * W)
    for w in walks:
        if not len(w["e"]):
            continue
        c, r = np.floor(w["e"] / cell).astype(np.int64) - i0, np.floor(w["n"] / cell).astype(np.int64) - j0; k = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (w["h"] > UP[0]) & (w["h"] < UP[1]) & (w["q"] >= 1) & (w["used"] != 4); at = r[k] * W + c[k]
        a += np.bincount(at, minlength=H * W); p += np.bincount(at, np.isin(w["kind"][k], PLANTS), H * W)
    return a, p


class Small:
    """What surfaces.py asks of its pieces under the bar. ok(m) stands in small_ok's place and answers as it does, or more; everything it was asked is kept for the print"""

    def __init__(self, walks, nwalks, key, src, h, cams, seen_well, grid, sq, acts):
        self.t = time.time(); self.key, self.src, self.h, self.cams, self.well, self.grid, self.sq, self.acts = key, src, h, cams, seen_well, grid, sq, bool(acts); _, _, W, H, _ = grid; self.shape = (H, W)
        self.ready = len(walks) == nwalks and any(len(w["e"]) for w in walks); self.arms = np.zeros((H, W), np.uint16); self.asked = np.zeros((H, W), bool); self.t = time.time() - self.t
        if self.ready:
            t = time.time(); self.own = own_walks([w.get("name", q) for q, w in enumerate(walks)]); self.names = names_at(walks, *grid); self.t += time.time() - t

    def looks(self, m):
        """Of each piece of m: its label, and a column a number"""
        lab, n = ndimage.label(m, S8); of = lab.ravel()[self.key]; on = np.flatnonzero(of > 0); on = on[np.argsort(of[on], kind="stable")]; end = np.searchsorted(of[on], np.arange(1, n + 2)); mid = ndimage.center_of_mass(m, lab, np.arange(1, n + 1)) if n else []
        T = {k: np.zeros(n) for k in ("squares", "cells", "walks", "pictures", "degrees", "span", "top", "sources")}; T["squares"] = np.bincount(lab.ravel(), minlength=n + 1)[1:].astype(float); T["names"], T["plant"] = (np.bincount(lab.ravel(), x, n + 1)[1:] for x in self.names)
        for p in range(n):
            i = on[end[p]:end[p + 1]]
            if not len(i):
                continue
            s, c = np.unique(self.src[i], return_counts=True); w = self.own[s // 100000]; good = s[c >= LEAST] if (c >= LEAST).any() else s; pic = [x for x in good if x % 100000 != KEPT]
            a = np.sort([np.arctan2(self.cams[x][1] - mid[p][0], self.cams[x][0] - mid[p][1]) for x in pic if x in self.cams]); lo, hi, top = np.percentile(self.h[i], (5, 95, 90))
            T["cells"][p], T["walks"][p], T["pictures"][p], T["sources"][p], T["span"][p], T["top"][p] = len(i), (np.bincount(w, c) >= LEAST).sum(), len(pic), len(good), hi - lo, top
            T["degrees"][p] = np.degrees(2 * np.pi - np.diff(np.r_[a, a[0] + 2 * np.pi]).max()) if len(a) >= 2 else 0
        T["share"] = T["plant"] / np.maximum(T["names"], 1); return lab, T

    def ok(self, m):
        old = self.well(m, self.key, self.src, self.h, self.cams)
        if not self.ready:
            return old
        t = time.time(); lab, T = self.looks(m); on = lambda x: np.r_[False, x][lab]  # noqa: E731
        two, dry = T["walks"] >= WALKS, T["share"] <= PLANT; low = self.well(m, self.key, self.src, self.h, self.cams, min_h=.45); size = T["squares"] * self.sq
        A = (old, old | on(size >= 8), old | on(size >= 4), m, old | low, old | low & on(two), old | on(two), old | on(two & dry), old | on((two | (T["degrees"] >= 45) & (T["walks"] >= 1)) & dry))
        self.asked |= m
        for i, x in enumerate(A):
            self.arms |= (x & m).astype(np.uint16) << i
        self.t += time.time() - t; return A[RULE] & m if self.acts else old

    def added(self):
        """The squares the word has put in so far that today's rule does not keep: none in a print"""
        return (self.arms >> RULE & 1).astype(bool) & ~(self.arms >> OLD & 1).astype(bool) if self.acts else np.zeros(self.shape, bool)

    def end(self, S, say=print):
        """When surfaces.py has put its solids together (S: its names): what stands anyhow, and the print"""
        f = lambda m: f"{int(m.sum()) * self.sq:,.0f}"; tag = "small-seen" if self.acts else "small-why"; head = f"  THE WALKS' OWN SMALL SOLIDS BY THEIR LOOKS ({tag}; built things for the fused model; 6.110)"  # noqa: E731
        if not self.ready:
            say(f"{head}: NOT DONE, the walks' cells are not kept in this making (--cloud): the map is as without the word."); return
        t = time.time(); no = np.zeros(self.shape, bool); big = lambda b, l: np.asarray(S[b])[S[l]] if S.get(b) is not None and S.get(l) is not None and S[l].max() < len(S[b]) else no  # noqa: E731
        self.anyhow = S["l_solid"] & ~S["l_deck"] | big("bigw", "lab_w") & S["w_solid"] | big("bigo", "lab_o") & S.get("own_s", no) | S.get("fill_", no) & S["solid_sq"]; U = self.asked & ~self.anyhow; self.lab, self.T = lab, T = self.looks(U); arm = lambda i: (self.arms >> i & 1).astype(bool) & U; old, rule = arm(OLD), arm(RULE)  # noqa: E731
        self.low = S["bstat"].get("_lone_low", no) & ~S["solid_sq"]; own = S["own_solid_sq"] & ~S["solid_sq"] & ~self.asked; new = rule & ~old; gone = U & ~rule; on = lambda x: np.r_[False, x][lab] & gone; dead = U & ~old  # noqa: E731
        one, bush, bare = on(T["walks"] == 1), on((T["walks"] >= WALKS) & (T["share"] > PLANT)), on(T["walks"] < 1); short = np.r_[False, T["span"] < .9][lab] & dead; three = np.r_[False, T["walks"] >= 3][lab] & rule; k = lambda m: ndimage.label(m, S8)[1]  # noqa: E731
        say(f"{head}: {f(U)} sq ft in {k(U)} pieces under {S['WALK_ONLY_SQFT']:.0f} that nothing else holds. Today keeps {f(old)}; two walks and no plant keep {f(rule)}: {f(new)} more in {k(new)} pieces, {'PUT IN' if self.acts else 'counted only'}. Today drops {f(dead)}: {f(short)} for a height under 3 ft in the cells, {f(dead & ~short)} for the looks. "
            f"Still dropped {f(gone)}: seen by one walk alone {f(one)}, by two but over a fifth called a plant {f(bush)}, with too few cells of any (a wall by a plane alone) {f(bare)}. Kept with any one walk left out, that is by three: {f(three)}. Not asked at all: low and lone, gone before any look (cut a.) {f(self.low)}, not dense enough or on boards {f(own)}. {self.t + time.time() - t:.1f} s.")
        say(f"     THE WALKS' OWN SMALL SOLIDS, EACH ARM of 6.110 (2), sq ft kept ({tag}): " + "; ".join(f"{nm} {f(arm(i))}" for i, nm in enumerate(ARMS)) + ".")
        d = dead; q = [np.r_[0., T[c]][lab][d] for c in ("walks", "pictures", "degrees", "span", "share")] if d.any() else None
        if q:
            u = lambda v, p, x=1.: "/".join(f"{y * x:{p}}" for y in np.percentile(v, (20, 50, 80)))  # noqa: E731
            say(f"     THE WALKS' OWN SMALL SOLIDS that today drops, by the square foot, 20/50/80% ({tag}, 6.110): walks {u(q[0], '.0f')}, pictures {u(q[1], '.0f')}, degrees round {u(q[2], '.0f')}, height in the cells {u(q[3], '.1f', 1 / FT)} ft, called a plant {u(q[4], '.0f', 100)}%.")

    def dump(self, sk, bar):
        """The keys small_* of square-tops.npz, or none"""
        if not self.ready or not hasattr(self, "lab"):
            return {}
        bit = lambda i: (self.arms >> i & 1).astype(np.uint8); st = self.asked * ASKED + bit(OLD) * KEEPS + bit(RULE) * TAKES + self.anyhow * ANYHOW  # noqa: E731
        return dict(small_acts=self.acts, small_bar=float(bar), small_piece=self.lab.astype(np.int32), small_state=st.astype(np.uint8), small_arms=self.arms, small_low=self.low, **{f"small_t_{k}": v.astype(np.float32) for k, v in self.T.items()})


# ---------------------------------------------------------------- one map beside another: S0 of 6.110, D0 of 6.111

MINE = ("small_", "lvl_")                          # the dump's keys that these words add


def said_in(d):
    """What a map's own dump says it was made with -> (small: None, 'why' or 'seen'; the arm of deck-level or None; the draw or arm of ground-under; the bar of its small pieces, sq ft: today's where it does not say)"""
    f = os.path.join(d, "square-tops.npz"); D = np.load(f) if os.path.exists(f) else {}
    return ("seen" if bool(D["small_acts"]) else "why") if "small_acts" in D else None, str(D["lvl_arm"]) if "lvl_arm" in D else None, str(D["gund_arm"]) if "gund_arm" in D else "", float(D["small_bar"]) if "small_bar" in D else BAR


def against(a, b):
    """S0 and D0 -> (word, the line), or None where b has neither word, or the two stand on different grids (6.109's draws: a pair of those is read from b's own dump)"""
    import own_ground_judge as OJ
    import walls_split as WS
    (sa, la, ga, ra), (sb, lb, gb, rb) = said_in(a), said_in(b)
    if not (sb or lb) or ga != gb:
        return None
    here = f"{'small-seen' if sb == 'seen' else 'small-why' if sb else ''}{' and ' if sb and lb else ''}{'deck-level' + ('' if lb == 'level' else '=' + lb) if lb else ''}"; bad = [x for x in OJ.same(a, b) if not (x.startswith("square-tops ") and x.endswith(" in one alone") and x.split()[1].startswith(MINE))]
    head = f"S0 of 6.110 and D0 of 6.111 ({here}; built things for the fused model): "
    if ra != rb:
        return "NOT TOLD", head + f"the two maps were made with bars of {ra:.0f} and {rb:.0f} sq ft (new=walkonly=, the rival of S4): S0 is not asked of such a pair: NOT TOLD."
    if sa == "seen" or la not in (None, "why"):
        return "NOT TOLD", head + "the first map was itself made with a word that acts: NOT TOLD."
    if sb != "seen" and lb in (None, "why"):
        return "HOLDS" if not bad else "VOID", head + (f"beside the run's first map every layer of its files is the same to the byte ({OJ.held_files(a, b)}): HOLDS." if not bad else "NOT THE SAME: " + ", ".join(bad)[:400] + ": VOID.")
    J = lambda d, f: json.load(open(os.path.join(d, f))); A, B, P, Q = J(a, "structures.json"), J(b, "structures.json"), J(a, "surfaces-map.json"), J(b, "surfaces-map.json"); box = [A.get(k) for k in ("i0", "j0", "w", "h")]  # noqa: E731
    if box != [B.get(k) for k in ("i0", "j0", "w", "h")]:
        return "VOID", head + "the two maps are not on the same squares: VOID."
    un = lambda X, k: WS.un(X, k); x, y, tx, ty, gx, gy = un(A, "kinds"), un(B, "kinds"), un(A, "tops"), un(B, "tops"), un(P, "kinds"), un(Q, "kinds"); D = np.load(os.path.join(b, "square-tops.npz")); n = lambda m: f"{int(m.sum()):,}"; wrong, out = [], []; new = (y == 4) & (x != 4); no = np.zeros(x.shape, bool)  # noqa: E731
    lvl = D["lvl_wrote"].astype(bool) if lb and "lvl_wrote" in D else no; seen = [un(X, "seenTops") if X.get("seenTops") else tx * 0 for X in (A, B)]
    if sb == "seen":
        st = D["small_state"] if "small_state" in D else no.astype(np.uint8); mine = (st & TAKES > 0) & (st & (KEEPS | ANYHOW) == 0); lost = (x == 4) & (y != 4); moved = (x == 4) & (y == 4) & ((tx != ty) | (seen[0] != seen[1])); far = ndimage.binary_dilation(new, S8, iterations=3)
        wrong += [f"{n(lost)} sq ft solid lost"] * bool(lost.any()) + [f"{n(moved)} tops of kept squares moved"] * bool(moved.any()) + ["it says in the dump that it did not act"] * ("small_state" not in D) + [f"{n(new & ~mine)} sq ft newly solid that no piece holds"] * bool((new & ~mine).any())
        out.append(f"solid {n(x == 4)} -> {n(y == 4)} sq ft, {n(lost)} lost; {n(new)} new, {n(new & mine)} of them the pieces' own ({n(mine & ~new)} of the pieces' not solid in it or solid already); NEW ON WHAT WAS A DECK {n(new & (x == 5))}. In the ground map {n((gx != gy) & ~new)} squares beside them change kind, {n((gx != gy) & ~new & far)} within 3 ft")
    if lb not in (None, "why"):
        both = (x == 5) & (y == 5); off = ((tx != ty) | (seen[0] != seen[1])) & ~lvl & ~new & ((x == y) if sb == "seen" else True); wrong += [f"{n(off)} heights moved off the planes' squares"] * bool(off.any()); m = both & (tx != ty); d = (ty.astype(float) - tx)[m] / 10 / FT * 12
        out.append(f"open deck {n(x == 5)} -> {n(y == 5)} sq ft; {n(both & lvl)} by a floor plane with its ground on four sides, {n(m)} of them at another height, 10/50/90% " + ("/".join(f"{v:+.0f}" for v in np.percentile(d, (10, 50, 90))) if len(d) else "-") + " in")
        if sb != "seen":
            rest = [q for q in bad if q not in ("structures tops", "structures seenTops", "square-tops top") and not q.startswith(("structures tops ", "structures seenTops "))]; wrong += [", ".join(rest)[:300]] * bool(rest)
    elif sb == "seen" and ((x == 5) & (y == 5) & (tx != ty)).any():
        wrong.append("a deck's height moved")
    w = "VOID" if wrong else "HOLDS"; return w, head + "; ".join(out) + f". {'Nothing else moved' if not wrong else '; '.join(wrong)}: {w}."


# ---------------------------------------------------------------- self-test

def selftest(say=print):
    import surfaces as SF
    assert own_walks(["m1-1797457489763", "w0", "1796674435810", "w0"]).tolist() == [0, 1, 0, 1], "a replay is its own walk"
    H, W, cell = 30, 40, FT; r = np.random.default_rng(0); K, SRC, HH = [], [], []; cams = {q * 100000 + p: (-20. + 15 * p, -30. - q) for q in range(3) for p in range(4)}; walks = [dict(name=f"w{q}", e=[], n=[], h=[], q=[], used=[], kind=[]) for q in range(3)]

    def put(box, who, tall, plant=0., each=6, pics=(0, 1)):
        m = np.zeros((H, W), bool); m[box[2]:box[3], box[0]:box[1]] = True; y, x = np.nonzero(m)
        for q in who:
            for p in pics:
                for y_, x_ in zip(y, x):
                    h = np.linspace(.2, tall, each); K.extend([y_ * W + x_] * each); SRC.extend([q * 100000 + p] * each); HH.extend(h); w = walks[q]; w["e"] += [(x_ + .5) * cell] * each; w["n"] += [(y_ + .5) * cell] * each; w["h"] += list(h); w["q"] += [2] * each; w["used"] += [2] * each; w["kind"] += list(np.where(r.random(each) < plant, 6, 8))
        return m
    low2, low1, bush, tall, post = put((2, 9, 2, 3), (0, 1), .8), put((2, 9, 6, 7), (0,), .8), put((2, 5, 10, 13), (0, 1, 2), .9, .5), put((2, 9, 16, 17), (0, 1), 1.4), put((2, 9, 20, 21), (0, 2), .8, each=1)
    for w in walks:
        w.update({k: np.array(v) for k, v in w.items() if k != "name"})
    key, src, h = np.array(K), np.array(SRC), np.array(HH); m = low2 | low1 | bush | tall | post; g = (0, 0, W, H, cell); mk = lambda acts, ws=walks, nw=3: Small(ws, nw, key, src, h, cams, SF.seen_well, g, 1., acts)  # noqa: E731
    a, b, c = mk(False), mk(True), mk(True, [], 3); old = SF.seen_well(m, key, src, h, cams); assert np.array_equal(old, tall) and np.array_equal(a.ok(m), old) and np.array_equal(c.ok(m), old), "the print and a making without cells answer as today"
    # (post: seven squares, a cell a picture on each: 14 cells a walk on the PIECE, which is what is asked; walks 0 and 2)
    assert np.array_equal(b.ok(m), tall | low2 | post), "two walks keep a low wall; one walk does not; a bush by its names does not"
    lab, T = b.looks(m); i = lambda q: int(lab[q].max()) - 1; assert T["walks"][i(low1)] == 1 and T["walks"][i(bush)] == 3 and .3 < T["share"][i(bush)] < .7 and T["span"][i(low2)] < .9 < T["span"][i(tall)] and T["squares"][i(bush)] == 9 and T["degrees"][i(tall)] > 10  # noqa: E731
    # the numbers, both sides: a fifth of the names; three cells
    d = np.zeros((H, W), bool); d[2, 2:9] = True
    for bad, word in ((16, True), (17, False)):
        w = [dict(x) for x in walks]; kk = [np.where(np.isin(np.arange(len(x["kind"])), np.flatnonzero((x["n"] < 3 * cell) & (x["h"] > UP[0]))[:bad // 2 + (q < bad % 2)]), 6, 8) for q, x in enumerate(w[:2])]; [x.update(kind=k) for x, k in zip(w, kk)]; q = mk(True, w); q.ok(d); n = q.looks(d)[1]; tot = n["names"][0]; q.names = (q.names[0] * 0, q.names[1] * 0); q.names[0][2 * W + 2], q.names[1][2 * W + 2] = 80, bad; assert q.ok(d).any() == word and tot > 0, (bad, word)
    for few, word in ((3, True), (2, False)):
        s = np.r_[np.arange(12), np.flatnonzero(src // 100000 == 1)[:few]]; q = Small(walks, 3, key[s], src[s], h[s], cams, SF.seen_well, g, 1., True); assert q.ok(d).any() == word, (few, word)
    # the print and the dump
    out = []; z = np.zeros((H, W), bool); S = dict(l_solid=z, l_deck=z, w_solid=z, solid_sq=old, own_solid_sq=m, bstat={"_lone_low": z}, WALK_ONLY_SQFT=16., fill_=z); a.end(S, out.append); c.end(S, out.append); assert len(out) == 4 and "NOT DONE" in out[3] and "counted only" in out[0] and all(len(x) < 890 and "OWN SMALL SOLIDS" in x for x in out), out
    e = a.dump(None, 16); assert not e["small_acts"] and (e["small_state"][low2] == ASKED | TAKES).all() and (e["small_state"][tall] == ASKED | KEEPS | TAKES).all() and (e["small_state"][bush] == ASKED).all() and c.dump(None, 16) == {} and e["small_piece"].max() == 5 and len(e["small_t_walks"]) == 5
    say(f"  {out[0].strip()}\n  small_seen selftest OK")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif sys.argv[1:2] == ["against"] and len(sys.argv) == 4:
        print((against(*sys.argv[2:]) or ("", "the second map was made with no word of 6.110 or 6.111, or on another grid"))[1])
    else:
        raise SystemExit(__doc__)
