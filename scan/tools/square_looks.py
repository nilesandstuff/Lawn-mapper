#!/usr/bin/env python3
"""
A CEILING OF THE MAP ASKED OF THE WALKS THEMSELVES (core session, 2026-12-31; docs/TWIN-TUNING.md 6.101). ARCore's planes that face down are painted over their whole outline and believed: under the lidar's roof on one walk's word, elsewhere where
two walks' lie over each other, whatever their heights and however many others looked up there and saw nothing. Two study words of surfaces.py, both OFF, each by itself or together. They only take away, and only what a ceiling claimed: the walls it
had hidden come back, the lidar's roof stays.

  ceil-agree   OUTSIDE THE LIDAR'S ROOF two walks' ceilings count together only where their OWN LEVELS at that square lie within a foot; parted, each is one walk's ceiling, which is not taken there (as it is not today)
  ceil-asked   ANYWHERE a ceiling is let go of on the squares where more ten-second spells of looking went THROUGH its height than STOPPED at it

LEVELS: a plane is level, so ARCore's own height of it holds at every square of it; it is set in another walk's frame by the ground both walks saw round it. No middle height over sloping ground is read.
LOOKS: points at the ceiling's level are put into every laid picture's raw depth (asked.py's grids, the word asked-share); a picture's word is the majority of its points, a spell's (10 s of one walk, as asked.py's) the majority of its pictures'.
Nothing of the twin's is read; of the lidar's one thing, which squares lie under its roof or a foot off it, where today's rule takes one walk's word. ceil-agree is judged by the looks, which it does not read; ceil-asked by a walk left out.

  ceilings(...)      what surfaces.py calls; it says what each word did, or would do
  judged(...)        and what judges it, on the squares alone that stand in the map by a ceiling and by nothing else (most of what the planes cover never does: 371 of 4,805 sq ft on the second lot)
  python -I scan/tools/square_looks.py --selftest [whole]        (whole: through surfaces.py itself)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

FT = .3048
S8 = np.ones((3, 3))
# THE NUMBERS (6.101 (3) says where each comes from). None is a word of a run, and none is moved after the first one on a real lot
AGREE = 1.                                   # ft two walks' levels may part by and be one ceiling
REACH, CELLS = 16.4, 4                       # ft across the ground from the phone at most; points of a picture that must say something
STOP, PAST, RISE = 1., 1.5, 1.5             # ft: a look stopped within this of the ceiling; went this far on, and this far up over it
THROUGH, OWN_SEEN = 2, 3                     # spells through at least; a walk that alone has so many there, half of them or more stopping, keeps it
ROUND, SHARED = 15., 10                      # ft round a ceiling and squares there both walks saw the ground of, to have their heights on one zero
TOLD = (40, .75, .60, 20)                    # the judge: squares it must have at least; of what is let go of, borne out; of what is kept for its stops, borne out (asked only where there are as many of those); and squares it must have, borne out alike, when all that the greatest plane covers is left out: one plane is one thing, however many feet it covers
WALL_BY = 2                                  # ft: nearer a wall of the walks' own than this the judge is not asked: the wall stops the look whether a ceiling is there or not (a made-up phantom's first two feet: 0 and 22 in 100 gone through, its third 97)
SKY, TREE, SKY_EDGE = 1, 2, 3                # names(): what a picture's cells are called, as far as anything here reads it


def names(kinds, sky, tree):
    """The labeller's grid (ny, nx) of one picture -> 1 clear sky, its own edge off (labels blur there); 3 that edge; 2 a tree; 0 else"""
    s = kinds == sky if sky is not None else np.zeros(kinds.shape, bool); e = s.copy(); e[1:] &= s[:-1]; e[:-1] &= s[1:]; e[:, 1:] &= s[:, :-1]; e[:, :-1] &= s[:, 1:]
    return np.where(e, SKY, np.where(s, SKY_EDGE, np.where(np.isin(kinds, list(tree)), TREE, 0))).astype(np.uint8)


def into(k, P):
    """Points (n, 3) on the map -> which cell of this picture each falls in (-1 none), and how far off it is, m"""
    p = P - k["V"][:3, 3]; d = np.sqrt((p * p).sum(1)); z = p @ k["V"][:3, :3]; M = k["M"]; w = z @ M[:3, :3].T + M[:3, 3]; q = z @ M[3, :3] + M[3, 3]; ok = (q > 1e-6) & (d > .3); q = np.where(ok, q, 1.)
    x, y = w[:, 0] / q, w[:, 1] / q; ok &= (np.abs(x) < 1) & (np.abs(y) < 1); x, y = np.where(ok, x, 0), np.where(ok, y, 0); return np.where(ok, np.minimum(((1 - y) / 2 * k["ny"]).astype(np.int64), k["ny"] - 1) * k["nx"] + np.minimum(((x + 1) / 2 * k["nx"]).astype(np.int64), k["nx"] - 1), -1), d


def heard(walks):
    """The walks that may speak: in place, with depth grids -> their numbers"""
    return [q for q, w in enumerate(walks) if w.get("ask") and w.get("built", True) and not w.get("out") and len(w["e"])]


def grounds(walks, i0, j0, W, H, cell):
    """Each walk's own ground by square, m in its own frame (as sight_lines has it) -> [(H, W), nan where it has none]"""
    out = []
    for w in walks:
        c, r = np.floor(w["e"] / cell).astype(np.int64) - i0, np.floor(w["n"] / cell).astype(np.int64) - j0; k = (c >= 0) & (r >= 0) & (c < W) & (r < H); at = r[k] * W + c[k]; n = np.bincount(at, minlength=H * W)
        with np.errstate(all="ignore"):
            out.append((np.bincount(at, w["gy"][k], H * W) / n).reshape(H, W) * w.get("asc", 1.))
    return out


def near_filled(g):
    """A walk's ground, the nearest where it has none"""
    j = ndimage.distance_transform_edt(~np.isfinite(g), return_indices=True)[1]; return g[j[0], j[1]]


def spells(rows, n, nw, cols):
    """[(row, walk, spell, a count for each word)] of pictures -> by row, walk and word: how many spells said it. A spell is what most of its pictures' points said, a picture's share counted once however many points it had"""
    out = np.zeros((cols, n, nw), np.int32)
    if rows:
        r, w, s = (np.concatenate([x[i] for x in rows]) for i in range(3)); v = np.concatenate([x[3] for x in rows]).astype(float); v /= v.sum(1)[:, None]; u, i = np.unique(np.c_[r, w, s], axis=0, return_inverse=True); i = i.ravel(); m = np.stack([np.bincount(i, v[:, c]) for c in range(cols)], 1) / np.bincount(i)[:, None]
        for c in range(cols):
            np.add.at(out[c], (u[:, 0], u[:, 1]), m[:, c] > .5)
        rest = ~(m > .5).any(1); np.add.at(out[-1], (u[rest, 0], u[rest, 1]), 1)      # (no word has the majority: it goes with the last, which speaks for leaving things as they are)
    return out


pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"  # noqa: E731


# ---------------------------------------------------------------- the ceilings

def go(T, S):
    """By row: spells through and spells stopped, by walk -> is the ceiling let go of there"""
    return (T.sum(1) >= THROUGH) & (T.sum(1) > S.sum(1)) & ~((T + S >= OWN_SEEN) & (2 * S >= T + S)).any(1)


def rows_of(walks, planes, asked, i0, j0, W, H, cell):
    """planes: by walk [(its squares, its level in that walk's frame, m)]; asked: the squares that are roofed by a ceiling alone -> a row for every ceiling over every such square: at its square, who drew it, of which plane, up its height over that walk's own ground
    there, ft (told, in no rule), lev (row, walk) its level in each walk's frame, m (nan: the two share no ground)"""
    G = grounds(walks, i0, j0, W, H, cell); fill = [near_filled(g) if np.isfinite(g).any() else None for g in G]; at, who, up, lev, of = [], [], [], [], []; r_ = max(1, int(round(ROUND * FT / cell)))
    for q, P in enumerate(planes):
        for m, y in P:
            s = np.flatnonzero(m & asked)
            if not len(s):
                continue
            y0, x0 = np.array(np.unravel_index(s, (H, W))).min(1); y1, x1 = np.array(np.unravel_index(s, (H, W))).max(1); b = np.s_[max(0, y0 - r_):y1 + r_ + 1, max(0, x0 - r_):x1 + r_ + 1]; z = np.full(len(walks), np.nan); y = y * walks[q].get("asc", 1.); z[q] = y
            for p in range(len(walks)):
                for w in (b, np.s_[:, :]) if p != q else ():
                    d = (G[p][w] - G[q][w]).ravel(); d = d[np.isfinite(d)]
                    if len(d) >= SHARED:
                        z[p] = y + np.median(d); break
            of.append(np.full(len(s), len(of))); at.append(s); who.append(np.full(len(s), q)); up.append((y - fill[q].ravel()[s]) / FT if fill[q] is not None else np.full(len(s), np.nan)); lev.append(np.tile(z, (len(s), 1)))
    z = np.zeros(0, int); return dict(at=z, who=z, of=z, up=z * 1., lev=np.zeros((0, len(walks)))) if not at else dict(zip(("at", "who", "of", "up", "lev"), (np.concatenate(x) for x in (at, who, of, up, lev))))


def ask_ceilings(walks, R, i0, j0, W, H, cell):
    """-> T, S (row, walk): spells that went through each ceiling at each square, and that stopped at it; and of the pictures' words "through" how many there are, and how many rest on the name sky alone (a pale soffit with no depth, called sky, would be such a one)"""
    at, lev = R["at"], R["lev"]; E = np.c_[at % W + i0 + .5, at // W + j0 + .5] * cell; o = (np.arange(3) + .5) / 3 - .5; o = np.stack([v.ravel() for v in np.meshgrid(o, o)], 1) * cell; rows = []; sky = [0, 0]
    for p in heard(walks) if len(at) else ():
        k0 = np.flatnonzero(np.isfinite(lev[:, p]))
        for k, nm in zip(walks[p]["ask"], walks[p].get("names") or [None] * len(walks[p]["ask"])):
            k_ = k0[np.hypot(*(E[k0] - k["V"][:2, 3]).T) < REACH * FT]; k_ = k_[lev[k_, p] > k["V"][2, 3]]
            if not len(k_):
                continue
            P = np.empty((len(k_), 9, 3)); P[..., :2] = E[k_, None] + o; P[..., 2] = lev[k_, p][:, None]; c, d = into(k, P.reshape(-1, 3)); in_ = c >= 0; r = np.where(in_, k["r"].ravel()[c], 0.); n = np.where(in_, nm.ravel()[c], 0) if nm is not None else np.zeros(len(c), np.uint8); has = r > 0
            rise = (r - d) * (P.reshape(-1, 3)[:, 2] - k["V"][2, 3]) / d; stop = has & (np.abs(r - d) <= STOP * FT) & (n == 0); up = in_ & ~has & (n == SKY); thr = (has & (r - d >= PAST * FT) & (rise >= RISE * FT) & ~np.isin(n, (SKY, SKY_EDGE))) | up
            a, b = thr.reshape(-1, 9).sum(1), stop.reshape(-1, 9).sum(1); w = np.flatnonzero(a + b >= CELLS)
            if len(w):
                q = a[w] > b[w]; sky[0] += int(q.sum()); sky[1] += int((q & (2 * up.reshape(-1, 9).sum(1)[w] > a[w])).sum())
                rows.append((k_[w], np.full(len(w), p), np.full(len(w), int(k["t"] // 10)), np.c_[a[w], b[w]]))
    return (*spells(rows, len(at), len(walks), 2), sky)


def agree(R, n):
    """By square: have two walks a ceiling there; how far apart in level the two nearest of different walks are, ft (inf: none of them can be set against another); is there a pair that cannot be set (they share no ground: as today, it counts)"""
    at, who, lev = R["at"], R["who"], R["lev"]; o = np.lexsort((who, at)); a, w = at[o], who[o]; two, dark = np.zeros(n, bool), np.zeros(n, bool); d = np.full(n, np.inf)
    for k in range(1, int(np.bincount(a).max()) if len(a) else 0):
        i = np.flatnonzero((a[k:] == a[:-k]) & (w[k:] != w[:-k])); x, y = o[i], o[i + k]; two[a[i]] = True
        with np.errstate(all="ignore"):
            z = np.stack([lev[x, who[x]] - lev[y, who[x]], lev[x, who[y]] - lev[y, who[y]]]); ok = np.isfinite(z); v = np.abs(np.where(ok, z, 0).sum(0) / np.maximum(ok.sum(0), 1)) / FT      # (in the one's frame and in the other's: the ground round each is not the same patch)
        dark[a[i][~ok.any(0)]] = True; np.minimum.at(d, a[i], np.where(ok.any(0), v, np.inf))
    return two, d, dark


def by_square(at, v, how, n):
    """A word of every ceiling's row -> of the square: how = all must hold, or any"""
    out = np.full(n, how == "all"); (np.logical_and if how == "all" else np.logical_or).at(out, at, v); return out


def word(gone, kept=(0, 0, 0), rest=None):
    """(squares, right, askings) of what is let go of, of what is kept for its stops, and of the first with all its greatest plane covers left out -> the judge's word"""
    n, a, b, m = TOLD; rest = gone if rest is None else rest; return "FAILS" if gone[0] >= n and (gone[1] < a * gone[2] or (kept[0] >= n and kept[1] < b * kept[2]) or (rest[0] >= m and rest[1] < a * rest[2])) else "NOT TOLD" if gone[0] < n or rest[0] < m else "HOLDS"


def greatest(m, at, of):
    """Of these squares, those the plane that covers the most of them covers; and how many planes cover any. of: by row, which plane"""
    k = m[at]; z = np.bincount(of[k]) if k.any() else np.zeros(1, int); g = np.zeros_like(m); g[at[k & (of == z.argmax())]] = True; return g, int((z > 0).sum())


def ceilings(walks, planes, asked, own_wall, lidar_roof, i0, j0, W, H, cell, acts=("ceil-asked",), say=print):
    """acts: the words that act; lidar_roof: the squares under the lidar's roof or a foot off it, None where no lidar was read (one walk's ceiling is then enough everywhere, so there is nothing for ceil-agree to ask). -> the squares let go of (the map is
    then as if no ceiling had been drawn there, and no more: a look at a ceiling's height says nothing of a shed under it), what judged() asks for, and what is kept for the bench's dump"""
    n = H * W; sq = (cell / FT) ** 2; f = lambda m: f"{m.sum() * sq:,.0f}"; sh = lambda m: m.reshape(H, W)  # noqa: E731
    R = rows_of(walks, planes, asked, i0, j0, W, H, cell); T, S, sky = ask_ceilings(walks, R, i0, j0, W, H, cell); at = R["at"]; has = np.zeros(n, bool); has[at] = True; l = np.zeros(n, bool) if lidar_roof is None else np.asarray(lidar_roof).ravel(); hidden = own_wall.ravel(); far = np.ones(n, bool) if not hidden.any() else ndimage.distance_transform_edt(~sh(hidden)).ravel() * cell / FT > WALL_BY
    a, b = T.sum(1), S.sum(1); saw = by_square(at, go(T, S), "all", n) & has; quiet = by_square(at, a + b == 0, "all", n) & has; once = by_square(at, a + b <= 1, "all", n) & has & ~quiet; stops = by_square(at, (b >= 2) & (b >= a), "any", n) & has; more = by_square(at, (a > b) | (a + b == 0), "all", n) & has & ~quiet
    two, d, dark = agree(R, n); out = has & two & ~l; part = out & (d > AGREE) & ~dark & (lidar_roof is not None); one = out & ~part; doing = lambda w: "let go of" if w in acts else "would let go of"  # noqa: E731
    say(f"  TWO WALKS' CEILINGS ASKED TO BE OF ONE HEIGHT (ceil-agree{'' if 'ceil-agree' in acts else ', told only'}; the looks that SAW THROUGH them are its judge, below): " + (f"of {f(has & ~l)} sq ft of ceiling outside the lidar's roofs and a foot off them, {f(out)} where two walks' lie, which is what is taken today; their own levels within {AGREE:.0f} ft on {f(one)}{f' ({f(out & dark)} of it could not be set against each other, and stays)' if (out & dark).any() else ''}, farther apart on {f(part)}, {doing('ceil-agree')}: "
        + ", ".join(f"{z} {f(part & (d > x) & (d <= y))}" for z, x, y in (("1 to 2 ft", 1, 2), ("2 to 3", 2, 3), ("over 3", 3, np.inf))) + f"; the walks' own walls hidden under it {f(part & hidden)}." if lidar_roof is not None else "not asked where no lidar was read: one walk's ceiling is enough there."))
    keep = stops & ~saw; g = saw; lab, k = ndimage.label(sh(g), S8); z = np.bincount(lab.ravel())[1:]; h = np.zeros(n); np.maximum.at(h, at, np.nan_to_num(R["up"]))
    say(f"  THE CEILINGS THE WALKS SAW THROUGH (ceil-asked{'' if 'ceil-asked' in acts else ', told only'}): of {f(has)} sq ft roofed by ARCore's planes from under and by nothing else, {doing('ceil-asked')} {f(g)} ({f(g & l)} by the lidar's roofs or a foot off them, where that roof stays), kept because looks stopped there {f(keep)} ({f(keep & ndimage.binary_dilation(sh(hidden), S8).ravel())} of it on or beside a wall of the walks' own, which may be what stopped them), nobody looked at {f(quiet)} ({f(quiet & ~l)} off the lidar's roofs), one spell alone {f(once)}, "
        f"the rest not agreed {f(has & ~g & ~keep & ~quiet & ~once)}; the walks' own walls hidden under it {f(g & hidden)}; {k} pieces, {int((z <= 2).sum())} of one or two squares; {len(heard(walks))} walks heard; of the pictures that went through {pc(sky[1], sky[0])} did by the name sky more than by depth.")
    gone = np.zeros(n, bool); gone |= part if "ceil-agree" in acts else gone; gone |= saw if "ceil-asked" in acts else gone; c, e = np.zeros(n), np.zeros(n); np.maximum.at(c, at, a); np.maximum.at(e, at, b)
    say(f"     TOGETHER the two words name {f(part | saw)} sq ft: by both {f(part & saw)}, by their heights alone {f(part & ~saw)}, by the looks alone {f(saw & ~part)}. LET GO OF IN THIS MAP: {f(gone)} (ceil-asked, ceil-agree; SAW THROUGH).")
    return sh(gone), dict(at=at, of=R["of"], T=T, S=S, n=n, far=far, has=has, part=part, one=one, more=more, quiet=quiet, stops=stops, lidar=lidar_roof is not None, sq=sq, shape=(H, W)), dict(ceil_gone=sh(gone), ceil_part=sh(part), ceil_saw=sh(saw), ceil_two=sh(out), ceil_stops=sh(stops), ceil_quiet=sh(quiet), ceil_asked=sh(has), ceil_up=sh(h).astype(np.float32), ceil_apart=np.where(np.isfinite(d), d, 0).reshape(H, W).astype(np.float32), ceil_thru=sh(c).astype(np.int16), ceil_stop=sh(e).astype(np.int16), ceil_acts=np.array("+".join(sorted(acts))))


def judged(J, stands, say=print):
    """THE JUDGE OF BOTH WORDS (6.101 R1), whichever acted. stands: the squares that are solid by a ceiling and by nothing else in the map as it is made today; what the planes cover besides changes nothing and proves nothing, however plainly it was seen through -> what is kept of it"""
    at, n, far, more, quiet, stops = (J[k] for k in ("at", "n", "far", "more", "quiet", "stops")); on = J["has"] & np.asarray(stands).ravel(); ask = on & far; g = J["part"] & ask & ~quiet; k = J["one"] & ask & ~quiet; f = lambda m: f"{m.sum() * J['sq']:,.0f}"; big, pieces = greatest(g, at, J["of"]); r = g & ~big; of = lambda m: (int(m.sum()), int((m & more).sum()), int(m.sum())); A, R = of(g), of(r); wa = word(A, rest=R) if J["lidar"] else "NOT TOLD"  # noqa: E731
    say(f"  WHAT JUDGES THEM, on the {f(on)} sq ft that stand in the map by a ceiling and by nothing else, {f(ask)} of it over {WALL_BY} ft from a wall of the walks' own (a wall stops the look by itself); {TOLD[0]} squares and {100 * TOLD[1]:.0f}% asked, and {TOLD[3]} and as much with the greatest plane left out (SAW THROUGH).")
    if J["lidar"]:
        say(f"     ceil-agree, 6.101 R1, by the looks, which it did not read (SAW THROUGH): {wa}. Of the {A[0]:,} squares it lets go of that anybody looked up at, more went through than stopped at every ceiling there on {pc(*A[1:])}; without the greatest of {pieces} planes {pc(*R[1:])} of {R[0]:,}. Beside it, where two walks' heights agree: {pc(int((k & more).sum()), int(k.sum()))} of {int(k.sum()):,} (as many there, and the height is no sign by itself). Of what it lets go of looks stopped, twice and as often or more, on {f(J['part'] & on & stops & far)} so far off and {f(J['part'] & on & stops & ~far)} by a wall; nobody looked at {f(J['part'] & on & quiet)}.")
    Q = left_out(at, J["T"], J["S"], n, ask, J["of"]); wb = word(Q["gone"], Q["kept"], Q["rest"])
    say(f"     ceil-asked, 6.101 R1, a walk left out, what it SAW THROUGH itself: {wb}. Of the {Q['gone'][0]:,} squares the others let go of, it went through more than it stopped on {pc(*Q['gone'][1:])} of {Q['gone'][2]:,} askings; without the greatest of {Q['pieces']} planes {pc(*Q['rest'][1:])} of {Q['rest'][2]:,} on {Q['rest'][0]:,}; on all it looked at there, let go of or not, {pc(*Q['all'][1:])} of {Q['all'][2]:,}. Of the {Q['kept'][0]:,} they keep by looks that stopped, it stopped as much or more on {pc(*Q['kept'][1:])} of {Q['kept'][2]:,} ({100 * TOLD[2]:.0f} asked, where {TOLD[0]} squares are). By walk, right of asked, let go / kept: " + "; ".join(f"{q + 1} {x[0]}/{x[1]} and {x[2]}/{x[3]}" for q, x in enumerate(Q["by"]) if x[1] or x[3]) + ".")
    return dict(ceil_stands=on.reshape(J["shape"]), ceil_word=np.array(wb), ceil_word_agree=np.array(wa))


def left_out(at, T, S, n, far, plane):
    """Each walk in turn: the rule by the others, the walk itself the judge, on the squares `far` -> of what they let go of (and of it without what the greatest plane covers), of what they keep by stops and of all the walk looked at: (squares, askings it bears out, askings)"""
    M = {k: [] for k in ("gone", "kept", "all")}; has = np.zeros(n, bool); has[at] = True
    for x in range(T.shape[1]):
        o = np.arange(T.shape[1]) != x; t, s = T[:, x], S[:, x]; said = np.zeros(n, bool); np.logical_or.at(said, at, t + s > 0); said &= far; g = by_square(at, go(T[:, o], S[:, o]), "all", n) & has; a, b = T[:, o].sum(1), S[:, o].sum(1); k = by_square(at, (b >= 2) & (b >= a), "any", n) & has & ~g; more = by_square(at, (t > s) | (t + s == 0), "all", n)
        for nm, m, right in (("gone", g & said, more), ("kept", k & said, ~more), ("all", has & said, more)):
            M[nm].append((m, m & right))
    of = lambda L, off=None: tuple(int(v) for v in (np.any([m & ~off for m, _ in L], 0).sum(), sum((r & ~off).sum() for _, r in L), sum((m & ~off).sum() for m, _ in L)))  # noqa: E731
    no = np.zeros(n, bool); big, pieces = greatest(np.any([m for m, _ in M["gone"]] or [no], 0), at, plane)
    return dict({k: of(L, no) if L else (0, 0, 0) for k, L in M.items()}, rest=of(M["gone"], big) if M["gone"] else (0, 0, 0), pieces=pieces, by=[[int(r.sum()), int(m.sum()), int(q.sum()), int(k.sum())] for (m, r), (k, q) in zip(M["gone"], M["kept"])])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]:
        Y = __import__("square_looks_yard")      # (the bench alone: not among what the live update must read)
        Y.selftest(*sys.argv[2:])
    else:
        raise SystemExit(__doc__)
