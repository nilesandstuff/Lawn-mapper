#!/usr/bin/env python3
"""
THE INSIDE OF A HOUSE BY ITS WALLS, WHATEVER ITS WIDTH (core session, 2026-12-25; docs/TWIN-TUNING.md 6.72 (a); the study word `inside-by-walls` of surfaces.py, OFF).

A yard walk sees a house's walls and never its inside. The live rule (surfaces.py, THE WALKS' WALLS FIRST) fills what lies between walls only as far as a disc 8 ft in radius closes: made up,
20 x 24 ft fills 23%, 28 x 40 ft 9%. So a house the lidar has not stands in the maps as a ring of walls with open sky in it. Here a place NOBODY SAW INTO, closed in, or nearly, by the walks' own
walls, is filled at any width, and marked: built, not seen.

HOW. Every square of a wall that stands higher than a fence is a point; the points are joined into triangles (Delaunay), so every way across from one wall to another is an edge of some triangle.
An edge that lies along a wall is cheap, one across a gap costs its length, one across a place somebody SAW INTO cannot be a wall and costs without end. For each triangle the cheapest line round it
that shuts it off from the outside is found (a least cut: a flow from the triangle outwards); that line is the house's outline as far as anybody can say, the walls where they were seen and a straight
line over each gap. No rule of angle, straightness or width is in it. Then the outline is asked:
  gap      of its length no more than GAP of it lies on no wall (one side of a house never walked is 21 to 33% of it; two sides next to each other are 41% or more, and are not bridged)
  own      half of it or more is the WALKS' own wall. What is left may be a building already solid (an addition on a house the lidar knows)
  piece    what is filled is not open to a place looked into (PATCH_FT or more across) along more than GAP of its own edge
  open     no more than OPEN of what it shuts in was looked into (a yard somebody walked in, with high walls round it)
  outer    no more than INNER of its walls was seen from their INNER side (NEAR_FT before the wall, the line of sight was inside the outline)
How each thing that is no house is told:
  a yard inside a fence     its fence is no point: nothing under FACE_M high is, nor what the labellers call a fence. Seen over the fence, its air is looked into besides
  a yard inside a hedge     a hedge is no wall of the walks' at all
  a gate by a house         it stands in a line with the house's wall, and its neighbours' height was once given to it. It is no wall where somebody looked OVER it (low_things), and then no outline crosses it,
                            so that a side yard behind gates is not bridged as a gap in one long wall either
  a courtyard that was seen its edges cost without end, so it is open whatever stands round it, and so is the corner of it behind a planter; the house round it fills. Where its middle alone was seen, its
                            walls were seen from their inner side
  a covered porch           its boards, the ground under it or the air between its posts was seen, and a roof seen from under is never filled
  the strip between two     a look into its mouth keeps the outline from crossing there; where its walls were seen, they were seen from inside it
WHAT IT CANNOT TELL, and fills:
  a garden with walls of its own over FACE_M high that nobody ever looked into, over them or through its gate: by everything a walk can see it is a house (one with an open garage)
  a strip or side yard between two houses, none of its walls seen, whose mouths nobody looked into, or shut by a gate that nobody looked over (its top was past the edge of every picture)
WHAT IT LEAVES OPEN though it is a house: two sides never walked; walls never seen to stand FACE_M high; a wall seen to end under that right in the outline's way (under a long window with the glass seen through)
(The first version also emptied a filled place for a never-seen rest beside it, "half a room". It emptied houses for the cracks among their own scattered wall squares, 5 to 12 of 12 made-up ones; what it was to
catch, a court of which only the middle was seen, is told by the side its walls were seen from.)

    python scan/tools/inside_walls.py --selftest
"""
import sys

import numpy as np

FT = 3.28084
FACE_M = 2.3          # m (7 ft 6 in): a wall seen to stand this high somewhere within RUN_FT along it is a house's; a yard fence ends at 6 ft, and read a foot too high at 7
RUN_FT = 6
HIGH_SHARE = 0.25     # of the wall squares within 2 ft this share stands that high, or it is one reading too tall in a fence
END_M = 0.6           # what is asked whether it ends lower is asked up to this much over FACE_M
MIN_LOOKS, MIN_PICS = 3, 2     # lines, and pictures they are from, that make a look
RIM = 1               # squares: how far in from its edge a place counts as looked across (mesh)
PATCH_FT = 4          # a patch of ground looked into, or left open, is a place of its own from this size up; less is a stray of depth, or the crack between two scattered wall squares
GAP = 0.35            # the share of the outline that may lie on no wall
OWN = 0.5             # the least share of it on the walks' own walls
OPEN = 1 / 3          # the most of what it shuts in that may have been looked into
INNER = 1 / 3         # the most of its walls seen from their inner side
NEAR_FT = 4
ALONG = (0.25, 0.08, 0.02)     # what a foot along a wall costs beside a foot over a gap, each asked in turn: dear, a house is shut by itself and not by way of its neighbour's far side; cheap, a big
                               # house is shut by all its walls and not by a line across its middle. Every outline found is a candidate, the shortest is judged first
ON_WALL = 0.7         # an edge with less of it on a wall crosses a gap with its whole length (both its ends stand on walls, so a short one cutting a corner would pass for wall)
SEEN_FT, SEEN_SHARE = 1.5, 0.2       # an edge is looked through where more than this of it, and more than this share, crosses squares seen into (one stray square is no look)
REACH_M, SKY_M, THING_M = 12.0, 15.0, 6.0       # how far a line to the ground, to the sky, to a thing is heard as a look into a place


def tall(m, top, fence):
    """The squares of m seen to stand as high as a house's wall, not one by itself among lower ones: (a fence 6 ft tall read a foot and a half too high on one square in twelve is a fence)"""
    from scipy import ndimage
    up = m & ~fence & (top >= FACE_M); n = lambda q: ndimage.uniform_filter(q.astype(float), 5, mode="constant")  # noqa: E731
    return up & (n(up) >= HIGH_SHARE * n(m) - 1e-9)


def low_things(own, top, fence, over):
    """GATES AND FENCES: the walks' own things that END lower than a house's wall, seen to (over: squares where lines of sight went by over them, under FACE_M + END_M), or lower by all that was seen of them and FENCE by the
    labellers' name (the name alone would open a house for a patch of its siding called fence). Not within 2 ft of a wall that stands higher (its window sill, the planter in front of it). A thing nobody looked over is none of these: it may be the foot of a wall. A house's outline does not cross one"""
    from scipy import ndimage
    return own & (over | (fence & (top < FACE_M))) & ~ndimage.binary_dilation(tall(own, top, fence), structure=np.ones((5, 5)))


def faces(own, solid, top, fence, cell, low=None):
    """-> (the walks' own walls that stand as high as a house's, the same of everything solid): squares. fence: squares the labellers call a fence; low: low_things()"""
    from scipy import ndimage
    r = max(1, int(round(RUN_FT / (cell * FT)))); no = fence if low is None else fence | low
    high = lambda m: m & ~no & ndimage.binary_dilation(tall(m, top, no), structure=np.ones((2 * r + 1, 2 * r + 1)))  # noqa: E731
    return high(own), high(solid | own)


def _samples(P, Q, step=0.5):
    """points along each edge: (edge number, row, column), the ends among them"""
    L = np.hypot(*(Q - P).T); n = np.maximum(2, np.ceil(L / step).astype(int) + 1); e = np.repeat(np.arange(len(P)), n)
    t = (np.arange(len(e)) - np.repeat(np.r_[0, np.cumsum(n)[:-1]], n)) / (n[e] - 1); X = P[e] + t[:, None] * (Q - P)[e]
    return e, np.round(X[:, 0]).astype(int), np.round(X[:, 1]).astype(int), n, L


def mesh(own, solid, seen, cell, low=None):
    """The triangles between the walls and what each edge between them is. own, solid: faces(); seen: squares looked into; low: low_things(). None where there are too few walls."""
    from scipy import ndimage
    from scipy.spatial import Delaunay, QhullError
    rim = solid & ~ndimage.binary_erosion(solid, structure=np.ones((3, 3)), border_value=1)      # (a solid building's own inside is no wall)
    V = np.argwhere(rim | own).astype(float)
    if len(V) < 8:
        return None
    try:
        D = Delaunay(V)
    except QhullError:
        return None
    T, N = D.simplices, D.neighbors; k = len(T); a = np.repeat(np.arange(k), 3); s = np.tile(np.arange(3), k); b = N[a, s]; use = (b < 0) | (a < b)
    a, s, b = a[use], s[use], np.where(b[use] < 0, k, b[use]); u, v = T[a, (s + 1) % 3], T[a, (s + 2) % 3]
    e, r, c, n, L = _samples(V[u], V[v]); thick = lambda m: ndimage.binary_dilation(m, structure=np.ones((3, 3)))  # noqa: E731
    share = lambda m: np.bincount(e, weights=m[r, c], minlength=len(a)) / n  # noqa: E731
    # (where a place seen into ends is known to a foot at best, so its rim, one square, is not asked: a line along the rim of the strip between two houses is a wall's, and 4% of depth error laid it in the strip)
    deep = ndimage.binary_erosion(ndimage.binary_closing(np.pad(seen, 1), structure=np.ones((3, 3)))[1:-1, 1:-1] & ~thick(solid | own), structure=np.ones((3, 3)), iterations=RIM)
    wall, mine, look = share(thick(solid | own)), share(thick(own)), share(deep)
    L = L * cell * FT; shut = (look * L > SEEN_FT) & (look > SEEN_SHARE)
    if low is not None and low.any():          # across a gate or along a fence: something stands there and it is no house's wall
        look = share(thick(low)); shut |= (look * L > SEEN_FT) & (look > SEEN_SHARE)
    return dict(D=D, V=V, k=k, a=a, b=b, L=L, gap=np.where(wall < ON_WALL, L, L * (1 - wall)), own=L * np.minimum(mine, wall), shut=shut, ends=(V[u], V[v]))


def outline(M, t, along):
    """The cheapest line that shuts triangle t off from the outside -> the triangles inside it, or None when somebody looked across every such line"""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import breadth_first_order, maximum_flow
    k = M["k"]; big = 10 ** 8; name = ("net", along)
    if name not in M:
        w = np.where(M["shut"], big, np.maximum(1, np.round(100 * (M["gap"] + along * (M["L"] - M["gap"]))))).astype(np.int32)
        M[name] = csr_matrix((np.r_[w, w], (np.r_[M["a"], M["b"]], np.r_[M["b"], M["a"]])), shape=(k + 1, k + 1), dtype=np.int32)
    f = maximum_flow(M[name], int(t), k)
    if f.flow_value >= big:
        return None
    left = M[name] - f.flow; left.data = np.where(left.data > 0, left.data, 0); left.eliminate_zeros()
    got = np.zeros(k + 1, bool); got[breadth_first_order(left, int(t), return_predecessors=False)] = True
    return None if got[k] else got[:k]


def looked(walks, i0, j0, W, H, top, wall_top, sight, cell):
    """-> (THE SQUARES SOMEBODY SAW INTO, under the height the walls round them have (top: m, 0 not asked): crossed by the line to a thing within THING_M, to the ground within REACH_M or to the sky, by
    MIN_LOOKS lines from MIN_PICS pictures or more; a line ends at a wall the walks saw (wall_top); the squares of wall_top some line passed over, under top: what stands there ends). sight: surfaces.sight_lines"""
    if not walks or not (top > 0).any():
        return np.zeros((H, W), bool), np.zeros((H, W), bool)
    s = sight(walks, i0, j0, W, H, top, wall_top, reach=REACH_M, sky_reach=SKY_M, low_to=99.0, things=THING_M); ok = lambda k: (s[k][0] >= MIN_LOOKS) & (s[k][1] >= MIN_PICS)  # noqa: E731
    return ok("low"), ok("over")


def fill(own, solid, seen, keep_off, cell, cams=None, say=None, low=None):
    """The squares to be filled. own, solid: faces(); seen: looked into, or something low, a plant, a deck, the ground; keep_off: never filled (solid already, erased by the owner); low: low_things(), which no outline crosses.
    cams: (row, column of the wall square, row, column of the camera that saw it), whole arrays -> (squares newly filled, [(its squares, the outline's wall squares, what was measured)], refused by reason)"""
    from scipy import ndimage
    H, W = own.shape; out = np.zeros((H, W), bool); rings, no = [], {}
    M = mesh(own, solid, seen, cell, low)
    if M is None:
        return out, rings, no
    D, k = M["D"], M["k"]; rr, cc = np.mgrid[0:H, 0:W]; of = D.find_simplex(np.c_[rr.ravel(), cc.ravel()].astype(float)).reshape(H, W)
    here = of >= 0; free = here & ~seen & ~keep_off & ~solid & ~own; look = here & seen & ~solid & ~own
    size = lambda m: np.bincount(of[m], minlength=k)  # noqa: E731
    nf, ns = size(free), size(look)
    # a triangle somebody looked across is open: not filled, not even the corner of it nobody saw
    op = np.zeros(k, bool); sa, sb = M["a"][M["shut"]], M["b"][M["shut"]]; op[sa] = True; op[sb[sb < k]] = True; op |= ns > 0.25 * (nf + ns)
    inner = None
    if cams is not None and len(cams[0]):
        # (asked NEAR_FT before the wall, not where the camera stood: somebody in the seen middle of a court stands outside the outline of its unseen end, and saw that end's walls from inside all the same)
        d_ = np.c_[cams[2] - cams[0], cams[3] - cams[1]]; d_ = d_ * np.minimum(1, NEAR_FT / (cell * FT) / np.maximum(np.hypot(*d_.T), 1e-9))[:, None]
        inner = (cams[0] * W + cams[1], D.find_simplex(np.c_[cams[0], cams[1]] + d_))
    got = {}
    for along in ALONG:
        done = np.zeros(k, bool)
        for t in np.argsort(-nf, kind="stable"):
            if nf[t] < 4:
                break
            if op[t] or done[t]:
                continue
            z = outline(M, t, along)
            if z is None:
                no["looked into"] = no.get("looked into", 0) + (int(nf[t]) if along == ALONG[0] else 0); continue
            got.setdefault(z.tobytes(), (z, []))[1].append(int(t))
            if along < ALONG[0]:
                done |= z                       # (cheap: a triangle inside an outline found already is not asked again)
    z1 = lambda z: np.r_[z, False]  # noqa: E731
    todo = []
    for z, ts in got.values():
        e = z1(z)[M["a"]] != z1(z)[M["b"]]; todo.append((float(M["L"][e].sum()), z, e, ts))
    patch = lambda m, n=PATCH_FT: ndimage.binary_opening(m, structure=np.ones((n, n)))  # noqa: E731
    P, Q = M["ends"]; near_ = ndimage.binary_dilation(solid | own, structure=np.ones((3, 3)))
    for L, z, e, ts in sorted(todo, key=lambda x: (x[0], x[3])):         # the shortest outline first: a house before the two houses and what lies between them
        gap, mine = M["gap"][e].sum() / L, M["own"][e].sum() / L; asked = int(nf[ts].sum())
        new = whole = free & ~out & (z & ~op)[np.where(here, of, 0)] & here
        lab, m_ = ndimage.label(new | out)                                # a piece of it (with what is filled already beside it) that is open to what was seen, or to what is not filled, along more than GAP of its own edge is the unseen corner of a seen place
        for q in range(1, m_ + 1):
            w_ = lab == q
            if not (w_ & new).any():
                continue
            rim_ = ndimage.binary_dilation(w_) & ~w_
            if (rim_ & patch(seen | (free & ~out & ~w_))).sum() > GAP * rim_.sum():
                new &= ~w_
        _e, r, c, _n, _l = _samples(P[e], Q[e]); line = np.zeros((H, W), bool); line[r, c] = True
        seen_in = ns[z].sum() / max(1, (nf + ns)[z].sum()); ring = ndimage.binary_dilation(line, structure=np.ones((3, 3))) & (solid | own); within = 0.0
        if inner is not None:
            q = (ring & own).ravel()[inner[0]]; n_ = np.bincount(inner[0][q], minlength=H * W); i_ = np.bincount(inner[0][q], weights=z1(z)[inner[1][q]], minlength=H * W); within = float((2 * i_ > n_).sum() / max(1, (n_ > 0).sum()))
        why = "too much of the outline is on no wall" if gap > GAP else "too little of it is the walks' own" if mine < OWN else "looked into" if seen_in > OPEN else "its walls were seen from inside" if within > INNER else "open to a place looked into" if new.sum() < 4 <= whole.sum() else "nothing left to fill" if new.sum() < 4 else None
        if say is not None:
            say.append(dict(feet=L, gap=gap, own=mine, seen=seen_in, inner=within, new=int(new.sum()), why=why))
        if why:
            no[why] = no.get(why, 0) + asked; continue
        new = new | (line & free & ~out)                                 # the line over a gap is wall nobody saw
        full = np.pad(new | solid | own | keep_off, 1); new |= free & ~out & full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:]      # the outline cuts a corner short by one square: that square, shut in on all four sides
        out |= new; rings.append((new, ring, dict(feet=L, gap=gap, own=mine)))
    return out, rings, no


# ---------------------------------------------------------------- made-up outlines

def _box(m, r0, r1, c0, c1, sides="nswe", t=1):
    if "s" in sides: m[r0:r0 + t, c0:c1] = True
    if "n" in sides: m[r1 - t:r1, c0:c1] = True
    if "w" in sides: m[r0:r1, c0:c0 + t] = True
    if "e" in sides: m[r0:r1, c1 - t:c1] = True


def selftest():
    from scipy import ndimage
    c = 0.3048; new = lambda: np.zeros((140, 160), bool)  # noqa: E731
    share = lambda f, r0, r1, c0, c1: f[r0:r1, c0:c1].mean()  # noqa: E731

    def run(own, seen=None, solid=None, **k):
        say = []; f, rings, no = fill(own, own if solid is None else solid | own, new() if seen is None else seen, new() if solid is None else solid, c, say=say, **k)
        return f, rings, no, say
    # whole rings at any width; the eight-foot closing gives 15 and 9% of the last two
    for h, w in ((14, 20), (24, 30), (28, 40), (40, 100)):
        m = new(); _box(m, 30, 30 + h, 20, 20 + w); f, rings, *_ = run(m)
        assert share(f, 31, 29 + h, 21, 19 + w) > .99 and f.sum() <= (h - 2) * (w - 2), (h, w, share(f, 31, 29 + h, 21, 19 + w), f.sum())
    # one side never walked: filled up to a straight line; two sides: not. An L of wings: filled, and nothing in its corner though nobody looked there
    m = new(); _box(m, 30, 58, 20, 60, "nsw"); f, rings, *_ = run(m); assert share(f, 31, 57, 21, 58) > .98 and f[:, 61:].sum() == 0 and all(0 < g_["gap"] <= GAP for _n, _w, g_ in rings), (share(f, 31, 57, 21, 58), rings[0][2])
    m = new(); _box(m, 30, 58, 20, 60, "sw"); f, _r, no, _s = run(m); assert f.sum() == 0 and "too much of the outline is on no wall" in no, no
    m = new(); _box(m, 30, 58, 20, 60, "ns"); assert run(m)[0].sum() == 0, "two walls and both ends open"
    m = new(); _box(m, 30, 50, 20, 80); _box(m, 30, 80, 20, 40); m[31:49, 21:39] = m[49:50, 21:39] = m[31:49, 39:40] = False; f, *_ = run(m)
    assert share(f, 31, 49, 21, 79) > .98 and share(f, 51, 79, 21, 39) > .98 and share(f, 54, 80, 44, 80) == 0, "an L"
    # walls thick, ragged and with holes of 1 to 5 ft in them, as the walks' are
    r = np.random.default_rng(4); m = new(); _box(m, 29, 59, 19, 61, t=3); m &= r.random(m.shape) < .6
    for a in range(20, 60, 11): m[27:34, a:a + 4] = False
    f, *_ = run(m); assert (f | m)[33:55, 23:57].mean() > .97, (f | m)[33:55, 23:57].mean()
    # a courtyard seen (all but a corner of it behind a planter): the house round it fills, the court does not, the corner neither
    m = new(); _box(m, 20, 80, 20, 80); _box(m, 40, 60, 40, 60); s = new(); s[41:59, 41:59] = True; s[41:46, 41:46] = False; f, *_ = run(m, s)
    assert share(f, 41, 59, 41, 59) == 0 and share(f, 21, 39, 21, 79) > .97 and share(f, 61, 79, 21, 79) > .97, share(f, 21, 39, 21, 79)
    # WHAT IT CANNOT TELL, held here so that nobody forgets it: a garden inside walls of its own as high as a house's, never looked into, is filled; and so is what lies beside a band of it glimpsed through a gate
    m = new(); _box(m, 30, 58, 20, 60); m[30, 36:42] = False; s = new(); assert run(m, s)[0].sum() > 900; s[30:58, 36:42] = True; s &= ~m; f, *_ = run(m, s); assert f.sum() > 0 and f[:, 36:42].sum() == 0
    # strays of depth in a house walked all round: filled
    m = new(); _box(m, 30, 58, 20, 60); s = (r.random(m.shape) < .04) & ~m; f, *_ = run(m, s); assert share(f, 31, 57, 21, 59) > .9, ("strays of depth in a house", share(f, 31, 57, 21, 59))
    # its walls seen by somebody standing inside, though the squares there were kept by nobody: not a house
    q = np.argwhere(m & (np.add.outer(np.arange(140), 0 * np.arange(160)) < 21)); m2 = new(); _box(m2, 20, 50, 20, 60); q = np.argwhere(m2); mid = (np.full(len(q), 35.), np.full(len(q), 40.)); far = (np.select([q[:, 0] == 20, q[:, 0] == 49], [8., 61.], q[:, 0]).astype(float), np.where((q[:, 0] > 20) & (q[:, 0] < 49), np.where(q[:, 1] < 40, 8., 71.), q[:, 1]).astype(float))
    assert run(m2, cams=(q[:, 0], q[:, 1], *mid))[0].sum() == 0 and run(m2, cams=(q[:, 0], q[:, 1], *far))[0].sum() > 900, "walls seen from inside, and from outside"
    # a court whose middle alone was seen, 4 and 10 ft of its 40, by somebody in it or at its gate: both its unseen ends stay open, by the side their walls were seen from (asked where the camera stood, they filled)
    for a, b in ((38, 42), (36, 46)):
        m = new(); _box(m, 30, 58, 20, 60); m[30, a:b] = False; s = new(); s[20:58, a:b] = True; q = np.argwhere(m); lo = q[:, 0] < 31
        for cr in (45., 30.): f = run(m, s & ~m, cams=(q[:, 0], q[:, 1], np.where(lo, 15., cr), np.where(lo, q[:, 1], 41.).astype(float)))[0]; assert f.sum() == 0, ("a court seen in its middle", a, b, cr, f.sum())
    # two houses 6 ft apart, neither with a wall seen on the strip and somebody looking into its mouths; then with those walls seen by somebody in it: the houses fill, the strip never
    m = new(); _box(m, 30, 58, 20, 60, "nsw"); _box(m, 30, 58, 66, 106, "nse"); s = new(); s[29:33, 61:65] = s[55:59, 61:65] = True; f, *_ = run(m, s)
    assert share(f, 31, 57, 21, 58) > .97 and share(f, 31, 57, 68, 105) > .97 and share(f, 30, 58, 61, 65) == 0, ("the strip, its mouths looked into", share(f, 31, 57, 21, 58), share(f, 31, 57, 68, 105), share(f, 30, 58, 61, 65))
    m = new(); _box(m, 30, 58, 20, 60); _box(m, 30, 58, 66, 106); q = np.argwhere(m); west = q[:, 1] < 63; end = np.isin(q[:, 0], (30, 57)) & ~np.isin(q[:, 1], (59, 66)); cc_ = np.where(end, q[:, 1], np.where(np.isin(q[:, 1], (59, 66)), 62.5, np.where(west, 5., 125.)))
    f, *_ = run(m, cams=(q[:, 0], q[:, 1], np.where(end, np.where(q[:, 0] < 40, 8., 80.), np.where(q[:, 0] < 40, 32., 55.)), cc_)); assert share(f, 31, 57, 21, 58) > .97 and share(f, 30, 58, 61, 65) == 0, ("the strip, its walls seen from in it", share(f, 31, 57, 21, 58), share(f, 30, 58, 61, 65))
    # a side yard between two houses, shut by a gate at both ends, nobody ever over it: with the gates seen to END the houses fill and it does not, 8 to 24 ft wide; with the gates taken for a gap in a wall it does
    for w in (8, 12, 20, 24):
        m = new(); _box(m, 30, 58, 10, 50, "nsw"); _box(m, 30, 58, 50 + w, 90 + w, "nse"); low = new(); low[30, 52:48 + w] = low[57, 52:48 + w] = True; f, *_ = run(m, low=low); g = run(m)[0]
        assert share(f, 31, 57, 11, 48) > .97 and share(f, 31, 57, 52 + w, 88 + w) > .97 and share(f, 30, 58, 51, 49 + w) == 0 and share(g, 31, 57, 51, 49 + w) > .9, ("a side yard behind gates", w, share(f, 31, 57, 11, 48), share(f, 31, 57, 52 + w, 88 + w), share(f, 30, 58, 51, 49 + w))
    # one house alone, its walls scattered as depth scatters them and the ground SEEN right up to them or to 2 ft off, a stray of depth here and there inside: filled every time (the first version emptied 5 to 12 of 12)
    for h, w in ((26, 40), (30, 50)):
        for sd, dens in ((.5, 1.5), (1.5, 4), (2.5, 6)):
            for band in (0, 2):
                for k in range(4):
                    r = np.random.default_rng(100 + k); m = new(); ins = new(); ins[35:35 + h, 35:35 + w] = True
                    for n_, q in ((int(w * dens), lambda n: (35 + r.normal(0, sd, n), r.uniform(35, 35 + w, n))), (int(w * dens), lambda n: (35 + h + r.normal(0, sd, n), r.uniform(35, 35 + w, n))),
                                  (int(h * dens), lambda n: (r.uniform(35, 35 + h, n), 35 + r.normal(0, sd, n))), (int(h * dens), lambda n: (r.uniform(35, 35 + h, n), 35 + w + r.normal(0, sd, n)))):
                        a_, b_ = q(n_); m[np.round(a_).astype(int), np.round(b_).astype(int)] = True
                    s = (ndimage.distance_transform_edt(~ins) > band) & (r.random(m.shape) < .95) | (ins & (r.random(m.shape) < .03)); f, _r, no, _s = run(m, s & ~m)
                    assert (f | m)[39:31 + h, 39:31 + w].mean() > .8, ("a house of scattered walls", h, w, sd, band, k, (f | m)[39:31 + h, 39:31 + w].mean(), no)
    # an addition of three walls on a building already solid; the same three walls on a fence (no point): nothing
    m = new(); _box(m, 58, 78, 30, 60, "nwe"); sol = new(); sol[30:58, 20:70] = True; f, *_ = run(m, solid=sol); assert share(f, 58, 77, 31, 59) > .95, share(f, 58, 77, 31, 59)
    m = new(); _box(m, 58, 78, 30, 45, "n"); assert run(m, solid=sol)[0].sum() == 0, "one wall over against a building"
    # what is a face: a fence of 6 ft, one of 8 by its name, a wall seen to 6 ft here and 9 ft there
    m = new(); _box(m, 30, 58, 20, 60); no_ = new(); t = np.where(m, 1.9, 0.); assert not faces(m, m, t, no_, c)[0].any(); t = np.where(m, 2.6, 0.); assert faces(m, m, t, no_, c)[0].sum() == m.sum() and not faces(m, m, t, m, c)[0].any()
    q = np.add.outer(np.arange(140), np.arange(160)) % 12 < 3; t = np.where(m, np.where(q, 2.8, 1.9), 0.); assert faces(m, m, t, no_, c)[0].sum() > .9 * m.sum(), "a wall seen to 9 ft for 3 ft in every 12, to 6 between"
    # a fence of 6 ft read a foot and a half too high on one square in twelve is a fence still; a gate 12 ft wide between two house corners is a wall by its neighbours alone, and a gate once somebody looked over it, but for the 2 ft next to them
    m = new(); m[30, 20:70] = True; t = np.where(m, 1.8, 0.); t[30, 23:70:12] = 2.4; assert not faces(m, m, t, no_, c)[0].any()
    t = np.where(m, 2.7, 0.); t[30, 40:52] = 1.8; assert faces(m, m, t, no_, c)[0][30, 40:52].all(); over = m & (t < 2); low = low_things(m, t, no_, over); f_ = faces(m, m, t, no_, c, low)[0]; assert low[30, 42:50].all() and low.sum() == 8 and not f_[30, 42:50].any() and f_[30, 20:42].all()
    q = new(); q[30, 40:52] = True; assert (low_things(m, t, q, no_) == low).all() and not low_things(m, np.where(m, 2.7, 0.), q, no_).any(), "named fence: low, a gate; as high as the wall beside it, no word against the house"
    assert run(new())[0].sum() == 0
    print("inside_walls selftest, made-up outlines: ok (rings to 40 x 100 ft, a side never walked, two, an L, ragged walls, a courtyard, strays of depth, scattered walls with the ground seen up to them, a strip between houses, side yards behind gates, a court seen in its middle, an addition, fences)")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
