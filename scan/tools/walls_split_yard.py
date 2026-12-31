"""Made-up yards for walls_split.py's self-test (docs/TWIN-TUNING.md 6.100 (6)): the house of walls_why_yard.py, its twin and its photos, with things planted before its walls by hand, each by a step of the drawing that is known, so that what the print says of each can be held against what was put there. No real lot is in it. Feet inside; what is handed on is metres on the map."""
import base64
import json
import os
import zlib

import numpy as np
from scipy import ndimage

import walls_split as WS
import walls_why_yard as WY

FT = .3048
IDS = ("1796247961444", "1796674435810", "1798666624082")      # two of early December, one of its end (made-up walks; the numbers are only days)
# name: side of the house, u0, v0, u1, v1, the step, whose cells (or planes), in the old map, in the new, top ft
PLANTED = dict(
    eave=(-24, -12, -22, -2, "ceil", (0, 2), False, True, 0), phantom=(9, 14, 19, 18, "ceil", (1, 2), False, True, 9), block=(10, 19, 18, 21, "own", (0, 1), True, True, 6), smear=(-6, -16, 2, -14, "own", (0, 1), True, True, 7),
    bin=(-9, 14, -3, 16.5, "own", (2,), False, True, 4), drawn=(22, -11, 24, -2, "fill", (), False, True, 9), moved=(-22.1, -16, -17, -14, "shape", (), True, True, 9), turned=(-24, 2, -22, 10, "turn", (0, 2), True, True, 8), unit=(8, -15.5, 11, -13, "own", (0, 1), True, True, 3))


def mask(u0, v0, u1, v1):
    """The squares whose middle lies in this patch of the house's own feet"""
    y, x = np.indices((WY.S, WY.S)) + .5; h = np.stack([x, y], -1) - WY.MID; u, v = h @ WY.T0, h @ WY.N0; return (u > min(u0, u1)) & (u < max(u0, u1)) & (v > min(v0, v1)) & (v < max(v0, v1))


def made(d, new, dump="new", planted=PLANTED, walks=None):
    """A made map's folder. new: the later map, all three walks in; dump: new | old (from before the dump told of ceilings) | none"""
    os.makedirs(d); right = WY.touched(WY.POLY); own, shape, fill, ceil, under = right.copy(), *(np.zeros_like(right) for _ in range(4)); top = np.where(right, 9., 0.); walks = walks or (IDS if new else IDS[:2]); who = {i: right.copy() for i in range(3)}; planes = {i: np.zeros(right.shape) for i in range(3)}; who[2] &= new
    for *p, how, by, a, b, t in planted.values():
        if not (b if new else a):
            continue
        m = mask(*p) & ~right; under |= m & (how == "turn" and new); how = how if how != "turn" else "ceil" if new else "own"; top[m] = t; own |= m & (how == "own"); shape |= m & (how == "shape"); fill |= m & (how == "fill"); ceil |= m & (how == "ceil")
        for w in by:
            if how == "ceil":
                planes[w][m] = 2.6
            elif w < len(walks):
                who[w] |= m
    sol = own | shape | fill | ceil; h, w = sol.shape; g = dict(cellM=FT, i0=0, j0=0, w=w, h=h); T = np.round(top * FT * 10); json.dump(dict(g, kinds=WY.pack(np.where(sol, 4, 0)), tops=WY.pack(T)), open(f"{d}/structures.json", "w")); json.dump(dict(g, kinds=WY.pack(np.where(ceil, 7, np.where(sol, 4, 1)))), open(f"{d}/surfaces-map.json", "w")); json.dump(dict(g, kinds=WY.pack(right), ground=WY.pack(sol * 0, "<i2"), groundBaseM=0.), open(f"{d}/lidar-built.json", "w")); open(f"{d}/walks.txt", "w").write("\n".join(walks))
    if dump != "none":
        at = np.flatnonzero(sol & (T > 0)); ca = np.flatnonzero(ceil); low = np.stack([planes[i].ravel()[ca] for i in range(len(walks))], 1); D = dict(grid=np.array([0, 0, w, h]), cell=FT, at=at, kind=np.full(len(at), 4), top=T.ravel()[at], way=np.where(ceil, 8, 3).ravel()[at], walks=np.stack([20 * who[i].ravel()[at] for i in range(len(walks))], 1), all_solid=sol, all_own=own, all_shape=shape, all_plane=sol & False, all_fill=fill, all_walls=own | under)
        if dump == "new":
            D.update(ceil_at=ca, ceil_low=low, ceil_high=low, ceil_far=np.where(low > 0, .5, 99.), ceil_lidar=ndimage.binary_dilation(right, np.ones((3, 3))).ravel()[ca], all_hot=sol & False, all_taken=sol & False)
        np.savez_compressed(f"{d}/square-tops.npz", **D)
    return d


def twin(d, moved=0.):
    """The house's twin, with the real eave put into its evidence and nothing at the other. moved: ft it is laid off to the side"""
    at = (lambda u, v: WY.plan(u, v) + [moved, 0]); c, on, g, ev = WY.twin(d, at=at); G = json.load(open(f"{g}/grid.json")); V = np.fromfile(f"{ev}/ev-verdict.u8", np.uint8).reshape(-1, G["nz"]); e, n = (np.fromfile(f"{g}/grid-{k}.f32", "<f4") / FT for k in ("east", "north")); E, N = np.meshgrid(e, n); h = np.c_[E.ravel(), N.ravel()] - WY.MID - [moved, 0]; u, v = h @ WY.T0, h @ WY.N0; k = (u > -24.3) & (u < -22) & (v > -12.3) & (v < 10.3); up = np.arange(G["nz"]) - .5; V[np.ix_(k, (up > 2) & (up < 3))] = 2; V.tofile(f"{ev}/ev-verdict.u8"); j = json.load(open(on)); j["M"][3] += moved * FT; json.dump(j, open(on, "w")); return c, on, g, ev


def photos(seed=0):
    """The three walks' photos; the last one's have the bin standing there"""
    was = WY.things

    def more():
        R = was(); u0, v0, u1, v1 = PLANTED["bin"][:4]; return R + [(*a, *b, 0, 4., 1., "unit", -1) for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0)))]
    G = WY.shoot(seed, walks=2, apart=2.)
    try:
        WY.things = more; G += [dict(p, walk=2) for p in WY.shoot(seed + 1, walks=1, photos=110, apart=2.)]
    finally:
        WY.things = was
    return G


def clean_log(log):
    out = [y for x in log for y in WS.folded(x)]; WY.clean_log(out); return "\n".join(out)


def rules(say):
    """The words of 6.100 (4), by hand, on both sides of every number"""
    m = lambda **k: dict(dict(dump=True, map=dict(else_=dict(all=100., ceilings=90.), rest=[60, 0, 40, 5, 0, 0]), pair=dict(old=190., new_=285., without={"the ceilings": [163., 186.]}), ceilings=dict(elsewhere=dict(built=60, empty=20), under=dict(built=0, empty=9)), looks=dict(tell=(.5, .05, 100), tell_on=(.1, .5, 100))), **k); w = lambda **k: WS.words(m(**k)); e = lambda a, c: dict(else_=dict(all=a, ceilings=c), rest=[1, 0, 0, 0, 0, 0])  # noqa: E731
    assert w() == {"1": "YES", "2": "CEILINGS", "3": "REAL", "3 under": "NOT TOLD", "4": "THE MEASURE STANDS", "5": "CAN"}
    assert [w(map=e(100., c))["1"] for c in (80, 79, 50, 49)] == ["YES", "PARTLY", "PARTLY", "NO"] and w(dump=False)["1"] == "NOT TOLD" == w(map=e(0., 0.))["1"]
    assert [w(pair=dict(old=100., new_=200., without={"the ceilings": [80., x]}))["2"] for x in (119, 121, 149, 151)] == ["CEILINGS", "BOTH", "BOTH", "WALLS"] and w(pair=dict(old=100., new_=119., without={"the ceilings": [1., 1.]}))["2"] == "NO GROWTH" and "2" not in WS.words({k: v for k, v in m().items() if k not in ("pair", "looks")})
    assert [w(ceilings=dict(elsewhere=dict(built=b, empty=x), under=dict(built=99, empty=0)))["3"] for b, x in ((60, 40), (59, 41), (30, 70), (15, 4))] == ["REAL", "MIXED", "PHANTOM", "NOT TOLD"] and [w(map=dict(else_=dict(all=1., ceilings=1.), rest=r))["4"] for r in ([70, 5, 5, 0, 20, 0], [60, 0, 0, 20, 0, 20], [0] * 6)] == ["MEND THE MEASURE FIRST", "THE MEASURE STANDS", "NOT TOLD"]
    assert [w(looks=dict(tell=a, tell_on=b))["5"] for a, b in (((.4, .2, 20), (0, 0, 20)), ((.3, .1, 99), (.1, .1, 99)), ((.1, .1, 99), (.9, .31, 99)), ((.9, .05, 19), (.9, .05, 19)))] == ["CAN", "BETWEEN", "CANNOT", "NOT TOLD"]
    assert [n for n, _ in WS.days_of(IDS)] == ["Dec 2 to Dec 7", "Dec 30"] and max(map(len, WS.folded("a word; " * 700))) < 890 and "".join(WS.folded("abc; " * 700)).replace(" ", "") == "abc;" * 700
    say("  the words on both sides of each of their numbers; the days; long lines cut: as written")


def eyes(say):
    """One photo by hand: a square 10 ft off, what stops in it, what goes through it, what ends too close behind it to say; and a ceiling over it"""
    els = np.radians(np.arange(-30, 60, 1.)); az = np.radians(np.arange(-20, 20, 1.)); E = np.array([[0., 10.]]) * FT; low = np.zeros(1); N = np.array([[0., -1.]]); p = lambda far, w=0, t=0., l=0: dict(C=np.array([0, 0, 4.5 * FT]), az=az, els=els, f=np.broadcast_to(far * FT / np.cos(els), (len(az), len(els))).astype(np.float32), l=np.full((len(az), len(els)), l, np.uint8), walk=w, t=t); one = lambda G, **k: [v[0].tolist() for v in WS.looks(G, E, low, N, 2, **k)]  # noqa: E731
    assert one([p(10.)]) == [[0, 0], [1, 0]] and one([p(14.)]) == [[1, 0], [0, 0]] and one([p(11.5)]) == [[0, 0], [0, 0]] == one([p(8.)]) and one([p(14.), p(14., t=5.), p(14., t=11.), p(10., 1)]) == [[2, 0], [0, 1]] and one([p(14.)], square_on=True) == [[1, 0], [0, 0]] and [v[0].tolist() for v in WS.looks([p(14.)], E, low, np.array([[1., 0.]]), 2, True)] == [[0, 0], [0, 0]]
    q = p(1.); s = (8.5 - 4.5) * FT / np.maximum(np.sin(els), 1e-3); up = lambda k, l=0: [v[0].tolist() for v in WS.over([dict(q, f=np.broadcast_to((s * k).astype(np.float32), q["f"].shape), l=np.full(q["l"].shape, l, np.uint8))], E, low, np.array([8.5 * FT]), 2)]; assert up(1.) == [[0, 0], [1, 0]] and up(1.5) == [[1, 0], [0, 0]] == up(0., 4) and up(.5) == [[0, 0], [0, 0]] == up(0.)  # noqa: E731
    say("  a look that stops, goes through, ends too close behind or before; ten seconds one word; a ceiling stopped at, gone through, sky: as they are")


def yard(d, say):
    """The pair, planted"""
    a, b = made(f"{d}/maps-old", False), made(f"{d}/maps-new", True); T = twin(f"{d}/twin"); X = twin(f"{d}/off", .8); G = photos(); log = []; flat = lambda p: np.zeros(len(p)); O = WS.told(b, a, T[:2], T[2:], (X[1], *X[2:]), G, flat, list(IDS), log.append); s = clean_log(log); S = O["map"]["steps"]; P = O["pair"]; get = lambda k, x="sqft": S.get(WS.STEPS[k], {}).get(x, 0.)  # noqa: E731
    if "loud" in os.environ.get("WALLS_SPLIT", ""):
        say(s)
    size = {k: (v[2] - v[0]) * (v[3] - v[1]) for k, v in PLANTED.items()}; near = lambda x, y, k=.4: abs(x - y) <= k * y + 2  # noqa: E731
    ceil, own = get(WS.CEIL_OUT) + get(WS.CEIL_IN), get(WS.OWNC); assert get(WS.CEIL_IN) > 5 and get(WS.CEIL_OUT) > 5; assert near(ceil, size["eave"] + size["phantom"] + size["turned"]) and near(get(WS.FILL), size["drawn"]) and near(get(WS.PASTR), size["moved"]) and near(own, size["block"] + size["smear"] + size["bin"] + size["unit"]), S
    say(f"  what was planted and what is told, sq ft: ceilings {size['eave'] + size['phantom'] + size['turned']:.0f} and {ceil:.0f}, filled {size['drawn']:.0f} and {get(WS.FILL):.0f}, the shape past its roof {size['moved']:.0f} and {get(WS.PASTR):.0f}, own cells {size['block'] + size['smear'] + size['bin'] + size['unit']:.0f} and {own:.0f}")
    w = dict(zip(WS.WORDS, np.add(*(S[WS.STEPS[x]]["words"] for x in WS.CEILS)))); assert near(w[WS.WORDS[WS.AIR]] + w[WS.WORDS[WS.RULE]], size["phantom"], .4) and w[WS.WORDS[WS.EAVE]] + w[WS.WORDS[WS.EAVE_IN]] > .5 * (size["eave"] + size["turned"]) and S[WS.STEPS[WS.OWNC]]["words"][WS.THING] > .4, w
    # what is joined through the phantom ceiling: the block stood before and was not joined to the wall
    hang = O["map"]["total"] - O["map"]["bare"] - ceil + O["map"]["stood"]; assert near(O["map"]["stood"], size["turned"], .5) and P["without"]["the ceilings"][1] > P["old"] + 5; j = P["steps"][WS.STEPS[WS.OWNC]]; assert near(hang, size["block"], .4) and near(j["joined"], size["block"], .4), (hang, j); say(f"     a block of {size['block']:.0f} sq ft that stood off the wall in both maps and is joined to it by a ceiling: {hang:.0f} hang on the ceilings, {j['joined']:.0f} stood before")
    assert near(P["gone"] + sum(v["gone"] for v in P["steps"].values()), 2 * P["gone"], .01) and "from [the walks' own cells alone] to [A CEILING" in s and abs(P["new_"] - O["map"]["total"]) < .1 and P["without"]["the ceilings"][1] - P["without"]["the ceilings"][0] < .5 * (P["new_"] - P["old"])
    c, r = P["brought"]["ceilings"], P["brought"]["the rest"]; assert c[1] > .9 * sum(c) and r[0] > .6 * size["bin"] and r[3] > .6 * size["drawn"] and r[2] > .5 * size["block"], (c, r); say(f"     who brought the new: ceilings over another walk's {c[1]:.0f} of {sum(c):.0f}; the added walk's own cells alone {r[0]:.0f} (a bin of {size['bin']:.0f}), nobody's {r[3]:.0f} (filled {size['drawn']:.0f}), others' alone {r[2]:.0f} (the block)")
    L = O["looks"]; sq = {tuple(q["at"]): q for q in L["squares"]}; pick = lambda n: [sq[k] for k in ((int(x), int(y)) for y, x in zip(*np.nonzero(mask(*PLANTED[n][:4])))) if k in sq]; by = lambda n: [sum(sum(q[x][:2]) for q in pick(n)) for x in ("through", "stopped")] + [sum(q[x][2] for q in pick(n)) for x in ("through", "stopped")]; B, M = by("bin"), by("smear"); assert B[0] > 3 * B[1] and B[3] > B[2] and M[0] > M[1] and L["later"] > .15 * size["bin"], (B, M, L["later"])      # noqa: E731
    say(f"     the looks: at the bin the early walks {B[0]} through and {B[1]} stopped, the late one {B[2]} and {B[3]}, and {L['later']:.0f} sq ft told as come between; at the smear {M[0] + M[2]} through, {M[1] + M[3]} stopped; more through than stopped on {100 * L['tell'][0]:.0f}% of the false and {100 * L['tell'][1]:.0f}% of the right squares")
    o = O["other"]; assert abs(o["maps-new".replace("maps-", "")][0] - o["new"][1]) > .03 and abs(o["lidar"][0] - o["lidar"][1]) > .1, o; say(f"     the same map by a twin laid 10 in off: {o['new'][0]:.2f} and {o['new'][1]:.2f} a foot, the lidar alone {o['lidar'][0]:.2f} and {o['lidar'][1]:.2f}: told"); W = O["words"]; assert W["1"] == "YES" and W["2"] in ("BOTH", "CEILINGS") and W["4"] == "THE MEASURE STANDS" and O["ceilings"]["under"]["built"] > 15 and O["ceilings"]["elsewhere"]["empty"] > 20 and W["3"] == "PHANTOM" and W["3 under"] in ("REAL", "MIXED"), (W, O["ceilings"])
    c = O["ceilings"]; assert c["all"] == sum(sum(c[x].values()) for x in ("under", "elsewhere")); say(f"     the ceilings of the lot, built / empty: under the lidar's roof {c['under']['built']} / {c['under']['empty']}, elsewhere {c['elsewhere']['built']} / {c['elsewhere']['empty']}; every square of {c['all']} told once; the words {W}")
    # the walls the walks have no drawing fault at: nothing but the unit; and that is the measure's own
    u = {k: v for k, v in PLANTED.items() if k == "unit"}; e = made(f"{d}/maps-unit", True, planted=u); log = []; O = WS.told(e, None, T[:2], T[2:], None, None, None, list(IDS), log.append); clean_log(log); assert O["words"]["4"] == "MEND THE MEASURE FIRST" and O["words"]["1"] == "NOT TOLD", O["words"]; say(f"  a right map with an outdoor unit where one stands: {O['map']['total']:.0f} sq ft called false; {O['words']['4']}")
    # a pair of the same map; made without the word; made before the dump told of ceilings; of another making
    log = []; O = WS.told(b, b, T[:2], T[2:], None, None, None, list(IDS), log.append); assert O["pair"]["new"] == O["pair"]["gone"] == 0 and O["words"]["2"] == "NO GROWTH"; log = []; O = WS.told(made(f"{d}/maps-bare", True, "none"), made(f"{d}/maps-bareold", False, "none"), T[:2], T[2:], None, None, None, list(IDS), log.append); s = clean_log(log); S = O["map"]["steps"]; assert abs(sum(S[WS.STEPS[x]]["sqft"] for x in WS.CEILS) - ceil) < .1 and WS.STEPS[WS.UNTOLD] in S and O["words"]["1"] == "NOT TOLD" and O["words"]["2"] == W["2"] and "BY WHOSE CELLS: not told" in s, (S, ceil, O["words"], W)
    log = []; O = WS.told(made(f"{d}/maps-before", True, "old"), None, T[:2], T[2:], None, None, None, list(IDS), log.append); s = clean_log(log); assert O["words"]["1"] == "YES" and "WHOSE CEILINGS: not told" in s and abs(O["map"]["else_"]["ceilings"] - ceil) < .1; q = dict(np.load(f"{b}/square-tops.npz")); q["all_solid"] = np.roll(q["all_solid"], 1); os.makedirs(f"{d}/maps-wrong"); [open(f"{d}/maps-wrong/{f}", "w").write(open(f"{b}/{f}").read()) for f in ("structures.json", "surfaces-map.json", "lidar-built.json", "walks.txt")]; np.savez(f"{d}/maps-wrong/square-tops.npz", **q); log = []; O = WS.told(f"{d}/maps-wrong", None, T[:2], T[2:], None, None, None, list(IDS), log.append); assert "is not of this map" in clean_log(log) and O["words"]["1"] == "NOT TOLD"
    # with the layer of roofs over open air (6.102): the total as ever, and beside it what is left with those squares not counted; one laid off the ceilings is said
    j = json.load(open(f"{b}/structures.json")); K = WS.un(json.load(open(f"{b}/surfaces-map.json")), "kinds"); r = {}
    for nm, on in (("air", K == 7), ("airoff", K == 4)):
        os.makedirs(f"{d}/maps-{nm}"); [open(f"{d}/maps-{nm}/{f}", "wb").write(open(f"{b}/{f}", "rb").read()) for f in ("square-tops.npz", "surfaces-map.json", "lidar-built.json", "walks.txt")]; json.dump(dict(j, roofUnder=WY.pack(np.where(on, 24, 0))), open(f"{d}/maps-{nm}/structures.json", "w")); log = []; r[nm] = WS.told(f"{d}/maps-{nm}", b, T[:2], T[2:], None, None, None, list(IDS), log.append); r[nm + "s"] = clean_log(log)
    x, y = r["air"], r["airoff"]; assert abs(x["map"]["total"] - P["new_"]) < .01 and x["pair"]["new"] == x["pair"]["gone"] == 0 and x["map"]["air_off"] == 0 and x["map"]["air"] <= x["map"]["bare"] + .01 and x["map"]["bare"] - x["map"]["air"] <= x["map"]["stood"] + .01 and "all of it lies on ceilings" in r["airs"] and y["map"]["air_off"] > 9 and "NO ceiling handed on" in r["airoffs"] and "air" not in O["map"], (x["map"], y["map"]["air_off"]); say(f"  the same map with the layer of roofs over open air: {x['map']['total']:.0f} sq ft as ever, {x['map']['air']:.0f} with those not counted as wall; a layer laid off the ceilings is said")
    say("  a map against itself: nothing new; one made without the word: its ceilings told all the same, its other steps not; one of before the ceilings were kept: told, but not whose; a dump of another map: not read")


def levels(d, nm, kind, stands=None):
    """kind(u, v) of the house's own feet: 0 only ground, else how many ft up a deck's boards lie; stands(u, v, up m): the evidence built there"""
    import tune_clean as TC
    c, on_, g, ev = WY.twin(f"{d}/{nm}"); M = np.array(json.load(open(on_))["M"]).reshape(4, 4); I = np.linalg.inv(M); q = np.stack(np.meshgrid(np.arange(-5, WY.S + 5, .5), np.arange(-5, WY.S + 5, .5)), -1).reshape(-1, 2) * FT; t = np.c_[q, 0 * q[:, 0], np.ones(len(q))] @ I.T; ix, iz = np.unique(np.floor(t[:, [0, 2]] / TC.SQ).astype(int), axis=0).T; m = np.c_[(ix + .5) * TC.SQ, 0 * ix, (iz + .5) * TC.SQ, np.ones(len(ix))] @ M.T; h = m[:, :2] / FT - WY.MID; up = kind(h @ WY.T0, h @ WY.N0); y = np.where(up > 0, up, 0.) * FT; T = np.c_[m[:, :2], y, np.ones(len(ix))] @ I.T
    z = dict(np.load(c)); f = TC.fold_of(T[:, 0], T[:, 2])[1]; z.update(g_ix=ix, g_iz=iz, g_y=T[:, 1], g_kind=np.where(up > 0, stands.kind if hasattr(stands, "kind") else 1, 0).astype(np.uint8), g_fold=f, g_judges=np.full(len(ix), TC.BIT["level_height"], np.uint32), g_prov=np.full(len(ix), 3)); np.savez_compressed(c, **z)
    if stands is not None:
        G = json.load(open(f"{g}/grid.json")); V = np.fromfile(f"{ev}/ev-verdict.u8", np.uint8).reshape(-1, G["nz"]); e, n = (np.fromfile(f"{g}/grid-{k}.f32", "<f4") / FT for k in ("east", "north")); E, N = np.meshgrid(e, n); h = np.c_[E.ravel(), N.ravel()] - WY.MID; V[stands(h @ WY.T0, h @ WY.N0)[:, None] & (np.arange(G["nz"])[None] == stands.layer)] = 2; V.tofile(f"{ev}/ev-verdict.u8")
    return c, on_, g, ev


def own_decks(d, say):
    """The open decks by who made them (6.106): 5 planes over 100 sq ft of ground alone, two boards of a true deck, and the words on both sides of their numbers"""
    import deck_own as DO
    os.makedirs(d); b = made(f"{d}/was", True); J, K = (json.load(open(f"{b}/{f}.json")) for f in ("structures", "surfaces-map")); s0, g0 = WS.un(J, "kinds"), WS.un(K, "kinds"); strips = [mask(-24 + 10 * i, 16, -18 + 10 * i, 21) & (s0 == 0) for i in range(5)]; true = mask(-24, 23.5, -18, 27) & (s0 == 0); low = mask(-14, 23.5, -8, 27) & (s0 == 0); D = dict(np.load(f"{b}/square-tops.npz")); lie = sum(strips) > 0; n = int(lie.sum()); assert n > 100, n

    def lay(nm, deck, let=lie & False, acts=False, why=True, by=lie & False, sure=DO.PLANE, **k):
        os.makedirs(f"{d}/{nm}"); [open(f"{d}/{nm}/{f}", "wb").write(open(f"{b}/{f}", "rb").read()) for f in ("lidar-built.json", "walks.txt")]; json.dump(dict(J, kinds=WY.pack(np.where(deck, 5, s0)), tops=WY.pack(np.where(deck, 6, WS.un(J, "tops"))), **k), open(f"{d}/{nm}/structures.json", "w")); json.dump(dict(K, kinds=WY.pack(np.where(deck, 5, g0))), open(f"{d}/{nm}/surfaces-map.json", "w")); plane = np.full(s0.shape, -1, np.int16)
        for i, m in enumerate(strips):
            plane[m] = i
        plane[true] = 0; every = lie | true | low; W_ = {} if not why else dict(why_acts=np.array("deck-own" if acts else "deck-why"), why_made=np.where(low, DO.NAME, np.where(true, sure, np.where(every, DO.PLANE, 0))).astype(np.uint8), why_state=np.where(deck, DO.IN_MAP, np.where(let, DO.LET, 0)).astype(np.uint8), why_let=lie, why_plane=plane, why_rise=np.where(every, .6, np.nan).astype(np.float32), why_flags=np.where(true | low | by, 7 | DO.HOLDS, np.where(lie, 1, 0)).astype(np.uint8), why_cells=np.where(true | low, 9, 0).astype(np.uint16), why_high=np.where(every, .6, 0).astype(np.float32)); np.savez_compressed(f"{d}/{nm}/square-tops.npz", **D, **W_); return f"{d}/{nm}"

    def ask(a, m, T, lockbox=False):
        log = []; O = WS.told(m, a, T[:2], T[2:], None, None, None, list(IDS), log.append, lockbox); return O.get("own_decks"), clean_log(log)
    T = levels(d, "t-own", lambda u, v: np.where(v > 22.5, 2., 0.)); every = lie | true | low; plain, why, own = lay("plain", every, why=False), lay("why", every), lay("own", every & ~lie, let=lie, acts=True)
    W, s = ask(plain, why, T); assert (W["SAME"], W["C1"], W["C2"], W["C3"]) == ("YES", *["HOLDS"] * 3) and "O1" not in W and "THEIR NAME, in the map" in s and "WHERE THE TWIN HAS A DECK" in s, (W, s[-2500:]); assert ask(None, plain, T)[0] is None
    W, s = ask(why, own, T); assert (W["O0"], W["O1"], W["O2"]) == ("HOLDS",) * 3 and "shut" in s and W["C1"] == "HOLDS", (W, s[-2500:]); W, s = ask(why, own, T, True); assert W["O5"] in ("HOLDS", "NOT TOLD") and "opened, FRESH" in s, (W, s[-900:]); n0 = int(s.split("told false ")[1].split()[0])
    W, _ = ask(why, lay("few", every & ~strips[0], let=strips[0], acts=True), T, True); assert W["O1"] == "FAILS" and W["O5"] == "NOT OPENED", W; W, _ = ask(why, lay("lost", every & ~lie & ~true, let=lie | true, acts=True), T); assert W["O2"] == "FAILS" and W["O1"] == "HOLDS", W; W, s = ask(why, lay("astray", every & ~lie & ~low, let=lie, acts=True), T); assert W["O0"] == "FAILS" and "not let go of" in s, W
    W, _ = ask(plain, lay("borne", every, by=lie), T); assert W["C2"] == "FAILS", "squares that one plane holds for are not those the cells do not bear"; W, s = ask(plain, lay("moved", every & ~low), T); assert W["SAME"] == "NO" and "STOP" in s; W, _ = ask(why, own, levels(d, "t-deck", lambda u, v: np.full(len(u), 2.))); assert W["O2"] == "FAILS" and W["O1"] == W["C1"] == "NOT TOLD", W
    W, s = ask(why, own, levels(d, "t-high", lambda u, v: np.where(v > 22.5, 2., 5.))); assert W["O1"] == "HOLDS" and W["O2"] == "FAILS", ("a deck's boards at another height go", W, s[-1500:]); W, s = ask(why, lay("named", every & ~lie, let=lie, acts=True, sure=DO.SHAPE), T, True); assert W["O1"] == "HOLDS" and W["O2"] == "NOT TOLD" and "opened, FRESH" in s, ("no true board that a plane alone made: nothing of them was at stake", W)
    say(f"  the open decks by who made them: {n0} false boards on five planes and true ones beside them; the causes, O0, O1 and O2 hold; one plane alone let go of, true boards lost, a square gone that was not let go of, a layer moved, a deck of the twin's let go of that the map had at another height: each fails by its own word; no true board that the word could have taken, or too few told: not told; the lock box stays shut till the others hold")


def tilted(d, say):
    """The open decks that step-tilt lets go of (6.107): planes over ground alone and a true deck beside them, and the rows on maps by hand"""
    import deck_own as DO
    import step_tilt as ST
    os.makedirs(d); b = made(f"{d}/was", True); J, K = (json.load(open(f"{b}/{f}.json")) for f in ("structures", "surfaces-map")); s0, g0 = WS.un(J, "kinds"), WS.un(K, "kinds"); strips = [mask(-24 + 10 * i, 16, -18 + 10 * i, 21) & (s0 == 0) for i in range(5)]; true = mask(-24, 23.5, -18, 27) & (s0 == 0); lie = sum(strips) > 0; every = lie | true; D = dict(np.load(f"{b}/square-tops.npz")); no = lie & False; sheet = sum(i * q for i, q in enumerate(strips))

    def lay(nm, deck, free=None, m="HOLDS", new=no, one=None):
        os.makedirs(f"{d}/{nm}"); [open(f"{d}/{nm}/{f}", "wb").write(open(f"{b}/{f}", "rb").read()) for f in ("lidar-built.json", "walks.txt")]; json.dump(dict(J, kinds=WY.pack(np.where(deck, 5, s0)), tops=WY.pack(np.where(deck, 6, WS.un(J, "tops")))), open(f"{d}/{nm}/structures.json", "w")); json.dump(dict(K, kinds=WY.pack(np.where(deck, 5, g0))), open(f"{d}/{nm}/surfaces-map.json", "w")); f = lambda a: a.astype(np.float32)  # noqa: E731
        W = {} if free is None else dict(tilt_free=free, tilt_reach=every, tilt_seen=every, tilt_new=new, tilt_borne=no, tilt_word=np.where(every, np.where(free, ST.NONE, ST.UNSURE), 0).astype(np.uint8), tilt_made=np.where(every, DO.PLANE, 0).astype(np.uint8), tilt_plane=np.where(every, sheet if one is None else one, -1).astype(np.int16), tilt_up=f(every * 2.), tilt_m=np.array(m), tilt_table=np.array([(300, 90, 60), (300, 200, 3), (300, 200, 1), (300, 200, 9), (300, 200, 5)])); np.savez_compressed(f"{d}/{nm}/square-tops.npz", **D, **W); return f"{d}/{nm}"

    def ask(a, m, T, lockbox=False):
        log = []; O = WS.told(m, a, T[:2], T[2:], None, None, None, list(IDS), log.append, lockbox); return O.get("tilt"), clean_log(log)
    T = levels(d, "t-tilt", lambda u, v: np.where(v > 22.5, 2., 0.)); was, new = lay("plain", every), lay("tilt", true, lie); W, s = ask(was, new, T); assert (W["O0"], W["O1"], W["O2"], W["M"]) == ("HOLDS",) * 4 and "O5" not in W and "shut" in s, (W, s[-2500:]); W, s = ask(was, new, T, True); assert W["O5"] in ("HOLDS", "NOT TOLD") and "opened, FRESH" in s, W; n0 = int(s.split("Of all of today's, false ")[1].split()[0])
    assert ask(None, was, T)[0] is None and ask(None, new, T)[0]["O1"] == "NOT TOLD"; W, _ = ask(was, lay("few", every & ~strips[0], strips[0]), T, True); assert W["O1"] == "FAILS" and W["O5"] == "NOT OPENED", W; W, s = ask(was, lay("lost", no, every), T); assert W["O2"] == "FAILS" and W["O1"] == "HOLDS", W; W, s = ask(was, lay("astray", true & ~mask(-24, 23.5, -22, 27), lie), T); assert W["O0"] == "FAILS" and "not let go of" in s, W
    W, s = ask(was, lay("one-plane", true, lie, one=0), T, True); assert W["O1"] == "FAILS" and W["O5"] == "NOT OPENED", W; W, s = ask(was, lay("kept", every, lie), T); assert W["O0"] == "FAILS" and "open all the same" in s, W
    W, _ = ask(was, lay("made-up", true, lie, m="FAILS"), T, True); assert W["M"] == "FAILS" and W["O5"] == "NOT OPENED"; W, s = ask(was, lay("anew", true, lie, new=true), T); assert "calls a step; the twin has there a deck's boards" in s; W, s = ask(was, new, levels(d, "t-tall", lambda u, v: np.where(v > 22.5, 2., 5.))); assert W["O2"] == "FAILS", W
    say(f"  the open decks that step-tilt lets go of: {n0} false squares and a true deck beside them; O0, O1, O2 and M hold; one plane's squares alone let go of, true boards lost, a square gone that was not let go of, squares said to be let go of and open all the same, boards at another height, the made-up boards' own word: each fails by its own; the lock box stays shut till the others hold")


def grounds(d, say):
    """The four grounds of ground-why by the twin (6.108): a lot that falls 20% with a step of 2 ft across it, under a map whose walks have a number a metre there, that grid shifted, and two that follow the ground"""
    import own_ground_judge as GJ
    import tune_clean as TC
    os.makedirs(d); land = lambda e, n: .2 * e + 2. * (n > 7) * FT; over = lambda u, v: v > 20; over.layer = 6; T = levels(d, "t-ground", lambda u, v: 0 * u, over); M = np.array(json.load(open(T[1]))["M"]).reshape(4, 4); I = np.linalg.inv(M); z = dict(np.load(T[0])); ix, iz = z["g_ix"], z["g_iz"]; at = lambda y, a=.5, b=.5: np.c_[(ix + a) * TC.SQ, y, (iz + b) * TC.SQ, np.ones(len(ix))] @ M.T; m = at(0 * ix); tall = lambda h: (np.c_[m[:, :2], h, np.ones(len(ix))] @ I.T)[:, 1]; edge = np.abs(m[:, 1] - 7) < .2; h = land(*m[:, :2].T)  # noqa: E731
    z.update(g_y=tall(h), g_gx=np.full(len(ix), .2 * M[0, 0] / M[2, 1]), g_gz=np.full(len(ix), .2 * M[0, 2] / M[2, 1]), g_e_rand=0. * h, g_e_shared=0. * h, g_zone=TC.fold_of((ix + .5) * TC.SQ, (iz + .5) * TC.SQ)[0], g_step=edge, g_lo=tall(land(m[:, 0], m[:, 1] * 0)), g_hi=tall(land(m[:, 0], m[:, 1] * 0 + 9)), g_judges=np.full(len(ix), TC.BIT["ground_height"] | TC.BIT["level_height"], np.uint32)); np.savez_compressed(T[0], **z)
    b = made(f"{d}/was", True); D = dict(np.load(f"{b}/square-tops.npz")); i0, j0, w, h = D["grid"]; E, N = np.meshgrid((np.arange(w) + i0 + .5) * FT, (np.arange(h) + j0 + .5) * FT); r = np.random.default_rng(5); step = lambda by: land(np.floor(E - by) + .5 + by, np.where(np.abs(N - 7) < 1, N, np.floor(N - by) + .5 + by)); G = [step(0), step(.5), land(E, N) + r.normal(0, .02, E.shape), land(E, N) + r.normal(0, .006, E.shape)]; far = np.hypot(E - E.mean(), N - N.mean()) > 99

    def lay(nm, G, arm=None, told=("HOLDS", "HOLDS", "HOLDS")):
        os.makedirs(f"{d}/{nm}"); [open(f"{d}/{nm}/{f}", "wb").write(open(f"{b}/{f}", "rb").read()) for f in ("lidar-built.json", "walks.txt", "structures.json", "surfaces-map.json")]; w3 = {r_: dict(half="FAILS", own="FAILS", sheet=x) for r_, x in zip(("W2", "W3"), told)}; W = dict(gund_arm=np.array(arm), gund_done=np.ones(3, bool)) if arm else dict(gwhy_g=np.stack([np.stack([np.where(far, np.nan, g) + q * .3 for g in G]) for q in range(3)]).astype(np.float32), gwhy_told=np.array(json.dumps(dict(w3, W7=dict(half="HOLDS", own="HOLDS", sheet=told[2]), S2=dict(half=1., own=.7, sheet=.3), S3=dict(half=1., own=.7, sheet=.3))))); np.savez_compressed(f"{d}/{nm}/square-tops.npz", **D, **W); return f"{d}/{nm}"

    def ask(a, m, lockbox=False):
        log = []; O = WS.told(m, a, T[:2], T[2:], None, None, None, list(IDS), log.append, lockbox); return O.get("own_ground"), clean_log(log)
    a = lay("why", G); W, s = ask(b, a); assert W["W1"] == "YES" and [W[r_]["sheet"] for r_ in ("W4", "W5", "W6")] == ["HOLDS"] * 3 and W["W5"]["half"] == "FAILS" and W["GOES ON"] == "sheet" and "shut" in s, (W, s[-3000:]); W, s2 = ask(b, a, True); assert W["LOCK"] in ("HOLDS", "NOT TOLD") and "opened, FRESH" in s2, W; W, _ = ask(None, a, True); assert W["W1"] == "NOT TOLD" and W["GOES ON"] == "NONE" and W["LOCK"] == "NOT OPENED", W
    W, _ = ask(b, lay("smooth", [G[0], G[1], G[2], np.where(np.abs(N - 7) < 1.5, land(E, N * 0) + FT * np.clip((N - 5.5) / 1.5, 0, 2), G[3])])); assert W["W4"]["sheet"] == "FAILS" and W["GOES ON"] != "sheet", W; W, _ = ask(b, lay("null-as-good", [G[0], G[3], G[2], G[3]])); assert W["GOES ON"] == "NONE", W; W, _ = ask(b, lay("afar", G, told=("HOLDS", "FAILS", "HOLDS"))); assert W["GOES ON"] == "NONE", W
    x = lay("moved", G); J = json.load(open(f"{x}/structures.json")); J["tops"] = J["kinds"]; json.dump(J, open(f"{x}/structures.json", "w")); W, t = ask(b, x); assert W["W1"] == "NO" and W["GOES ON"] == "NONE" and "NOT THE SAME: structures tops" in t, (W, t[-900:]); W, t = ask(b, lay("on-it", G, "sheet")); assert (W["M0"], W["M4"]) == ("NOT TOLD", "HOLDS") and "ground-under=sheet" in t, (W, t[-1500:]); assert ask(b, b)[0] is None; [say("    | " + y.strip()) for y in s.splitlines() if " W4," in y or " W5," in y or " W6," in y]; W, _ = ask(b, lay("shrubs", [*G[:3], G[3] + .15 * (mask(-99, 20, 99, 99) & (N > 20))])); assert W["W6"]["sheet"] == "FAILS", W; assert max(map(len, s.splitlines())) < 890
    say("  the ground under a walk's own points: a step smoothed away fails W4, a null as good stops it, ground held up by shrubs fails W6, a walk's own word is heard, a file that moved is told, the lock box opens after the rest alone")


def decks(d, say):
    """A deck's boards under ceilings (6.104): the words on both sides of every number; then a ceiling of 104 sq ft with boards 2 ft up in the layer, by the cells on one half and by a plane alone on the other, against a twin whose levels and cells say it, and say it not"""
    import tune_clean as TC
    import tune_common as TU
    w = WS.deck_words; assert [w(*x, (0, 0), 0, 0, 20)[0] for x in ((12, 8), (11, 8), (11, 9))] == ["HOLDS", "NOT TOLD", "FAILS"] and [w(14, 6, t, 0, 0, 20)[0] for t in ((17, 3), (18, 2), (17, 2))] == ["HOLDS", "FAILS", "HOLDS"] and [w(0, 0, (0, 0), b, e, 20)[1] for b, e in ((4, 16), (5, 16), (4, 15), (0, 20))] == ["HOLDS", "FAILS", "NOT TOLD", "HOLDS"] and w(6, 4, (0, 0), 2, 8, 10) == ("HOLDS", "HOLDS")
    n0 = 104; kw = dict(planted=dict(porch=(9, 14, 22, 22, "ceil", (0, 1), True, True, 9))); b = made(f"{d}/deck-was", True, **kw); J, K = (json.load(open(f"{b}/{f}.json")) for f in ("structures", "surfaces-map")); on = WS.un(K, "kinds") == 7; free = mask(-22, 14, -10, 22) & (WS.un(J, "kinds") == 0); J["kinds"] = WY.pack(np.where(free, 5, WS.un(J, "kinds"))); J["tops"] = WY.pack(np.where(free, 6, WS.un(J, "tops"))); json.dump(J, open(f"{b}/structures.json", "w")); D = dict(np.load(f"{b}/square-tops.npz")); half = mask(9, 14, 22, 18); assert abs(on.sum() - n0) < 9

    def deck(nm, where=on, up=6, **k):
        os.makedirs(f"{d}/{nm}"); [open(f"{d}/{nm}/{f}", "wb").write(open(f"{b}/{f}", "rb").read()) for f in ("surfaces-map.json", "lidar-built.json", "walks.txt")]; json.dump(dict(J, deckUnder=WY.pack(np.where(where, up, 0)), deckRoof=WY.pack(np.where(where, 26, 0)), **k), open(f"{d}/{nm}/structures.json", "w")); np.savez_compressed(f"{d}/{nm}/square-tops.npz", **D, deck_by=np.where(where, np.where(half, 1, 2), 0).astype(np.uint8)); return f"{d}/{nm}"

    reference = lambda nm, kind, stands=None: levels(d, nm, kind, stands)  # noqa: E731

    def ask(a, m, T, lockbox=False):
        log = []; O = WS.told(m, a, T[:2], T[2:], None, None, None, list(IDS), log.append, lockbox); s = clean_log(log); return O.get("decks"), s
    new = deck("deck-new"); yes = lambda u, v: np.full(len(u), 2.); T = reference("t-yes", yes); W, s = ask(b, new, T, True); assert W["D0"] == W["D1"] == W["D2"] == W["D1 cells"] == W["D1 plane"] == "HOLDS" and "all on ceilings" in s, (W, s[-3000:]); six = {k: v for k, v in W.items() if k.startswith("D6")}; assert len(six) == 6 and set(six.values()) <= {"HOLDS", "NOT TOLD"}, six; W, s2 = ask(None, b, T); assert W is None and "6.104" not in s2; fr = WS.frame_of([b, new]); m = WS.Made(new, fr); tw = WS.Lines(fr, T[:2], T[2:], m.roof, lambda *_: None).tw; W = WS.decks(WS.Made(b, fr), m, tw, tw, lambda *_: None); assert W["D6 D1"] == W["D6 D2"] == "HOLDS", W
    say(f"  a deck under a ceiling, {int(on.sum())} sq ft of boards, half by the cells: the twin's boards there, D0, D1, D2 hold, the lock box opened {sorted(set(six.values()))}; a map without the layer: not a word of it"); W, s2 = ask(None, new, T); assert W["D0"] == "NOT TOLD" and W["D1"] == "HOLDS"
    W, _ = ask(b, new, reference("t-half", lambda u, v: np.where(v < 18, 2., 0.))); assert (W["D1 cells"], W["D1 plane"]) == ("HOLDS", "FAILS"), W; W, s = ask(b, new, reference("t-off", lambda u, v: np.full(len(u), 3.5))); assert W["D1"] == "FAILS" and "a deck at another height on 0 " not in s.split("ALL OF THEM")[1][:600]; W, _ = ask(b, deck("deck-few", mask(9, 14, 13, 18) & on), T); assert W["D1"] == W["D2"] == "NOT TOLD" and W["D0"] == "HOLDS", W
    f = lambda u, v: (u > 8) & (u < 23) & (v > 14) & (v < 23); f.layer = 2; f.kind = 2; W, s = ask(b, new, reference("t-block", yes, f)); assert W["D2"] == "FAILS" and W["D1"] == "HOLDS" and "of the built only where" in s and "(a raised one and no deck on 0 of" not in s.split("ALL OF THEM")[1][:400], W; assert "(a raised one and no deck on 0 of" in s2.split("ALL OF THEM")[1][:400]; f.layer = 3; W, s = ask(b, new, reference("t-roof", yes, f)); x = s.split("ALL OF THEM")[1].split("BY THE CELLS")[0]; q = [int(x.split(k)[1].split()[0].strip(";,:.")) for k in ("up to the old top built ",)]; assert f"{q[0]} of the built only where the ceiling itself stays" in x, x      # noqa: E731
    W, s = ask(b, deck("deck-roofs", roofUnder=WY.pack(on * 24)), T); assert W["D0"] == "FAILS" and "NOT THE SAME: roofUnder" in s, W; x = {**J, "tops": base64.b64encode(zlib.compress(zlib.decompress(base64.b64decode(J["tops"])), 1)).decode()}; assert x["tops"] != J["tops"] and WS.differ(x, J, "tops") == [] and WS.differ({"k": WY.pack(on)}, {"k": WY.pack(~on)}, "k") == [f"k ({on.size} bytes)"] and WS.differ({}, J, "kinds") == ["kinds"] and WS.differ({"w": 1}, {"w": 2}, "w") == ["w"]; W, s = ask(b, deck("deck-astray", ndimage.binary_dilation(on)), T); assert W["D0"] == "FAILS" and "on NO ceiling" in s
    say("     half of them over ground alone: the plane's half fails by itself; boards at another height count against them; too few: not told; built over them fails, and what is so only in the ceiling's own layer is told; another layer moved, or one laid off the ceilings: D0 fails")


def fronts(say):
    """The print of 6.101 on walls drawn right and drawn too thick, asked of the drawn photos: windows, a glass door, a bin, an inside nobody saw into, walks that lie apart"""
    right = WY.touched(WY.POLY); S8 = np.ones((3, 3)); first = ndimage.binary_dilation(right, S8); flat = lambda p: np.zeros(len(p)); fr = (0, 0, WY.S, WY.S); go = lambda G, sol, n=5, spare=None: WS.before_the_wall(G, sol, sol & False if spare is None else spare, np.where(sol, 9.5, 0.), flat, fr, n); out = []  # noqa: E731
    for nm, kw in (("walks 5 in apart", {}), ("8 in apart", dict(apart=8.)), ("every built cell read 10 in too far", dict(deep=10 / 12))):
        G = WY.shoot(0, **kw); K = go(G, right); assert not K["gone"].any() and K["shut"].any(), nm; r = []
        for ft in (1., 2., 3.):
            sol = WY.drawing(ft)[0]; g = go(G, sol)["gone"]; far = sol & ~first; r.append(f"{ft:.0f} ft too thick {int((g & ~right).sum())} of {int((sol & ~right).sum())}" + (f" ({int(far.sum())} of them over a foot before the wall)" if far.any() else "")); assert not (g & right & ~first).any() and (g & right).sum() <= 2 and (ft < 3 or (g & ~right).sum() > .4 * far.sum()), (nm, ft, int((g & right).sum()))
        out.append(f"{nm}: " + ", ".join(r))
    say("  walls drawn right, with windows and a glass door: nothing goes; drawn too thick, sq ft that would go: " + "; ".join(out) + ". What is within a foot of its wall no look can tell")
    # a bin that stands there, one walk's day; a thing with nothing behind it; no walk's looks; and the walks' own walls, never asked
    G = photos(); bin_ = mask(*PLANTED["bin"][:4]) & ~right; b = go(G, right | bin_, 3); alone = [p for p in G if p["walk"] == 2]; a = go([dict(p, walk=0) for p in alone], right | bin_, 1); post = right & False; post[2:6, 2:6] = True; c = go(G, right | post, 3); n = go([], right | bin_, 3); sol = WY.drawing(3.)[0]; e = go(WY.shoot(0), sol, spare=sol & ~right); assert not a["gone"].any() and not (c["gone"] & post).any() and not n["gone"].any() and not (e["gone"] & ~right).any() and not (b["gone"] & right).any()
    say(f"     a bin before a wall: seen by the walk of its day alone 0 of {int(bin_.sum())} go, by the two of before it was put there as well {int(b['gone'].sum())} (the stops of its own day hold it); a thing on the lawn with nothing behind it, nobody looking, the walks' own walls: 0")
    # its number and its word, by hand
    V = np.zeros((2, 3, 1, 3), int); one = lambda lo, hi: [bool(x[0]) for x in WS.thick([np.array([[q] for q in lo]), np.array([[q] for q in hi])])]; assert one([[2, 1, 0], [0] * 3, [0] * 3], [[0] * 3] * 3) == [True, False] and one([[2, 0, 0], [0] * 3, [0] * 3], [[0] * 3] * 3)[0] is False and one([[3, 0, 0], [0] * 3, [0] * 3], [[0] * 3] * 3)[0] is False and one([[1, 1, 0], [1, 1, 0], [0] * 3], [[1, 0, 0], [0] * 3, [0] * 3]) == [False, False] and one([[1, 1, 0], [1, 2, 0], [0] * 3], [[1, 0, 0], [0] * 3, [0] * 3])[1] and V.sum() == 0
    T = {"a": (1, 20), "b": (0, 9)}; w = lambda sq, ratio, t=T, out=(), left=0.: WS.thick_word(sq, ratio, t, out, left); assert [w(10, 4), w(9.9, 9), w(5, 2), w(4.9, 9), w(99, 1.9), w(99, 3.9)] == ["GO", "BETWEEN", "BETWEEN", "STOP", "STOP", "BETWEEN"] and w(99, 9, {"a": (3, 10), "b": (0, 90)}) == "BETWEEN" == w(99, 9, {"a": (0, 9)}) and w(99, 9, T, [3], 9.) == "CLOSED"  # noqa: E731


def cured(d, say):
    """The rules of 6.101 on maps by hand: what is let go of is planted, right and wrong; and whose ceilings are seen through"""
    lawn = dict({k: v for k, v in PLANTED.items() if k != "drawn"}, lawn=(-16, -30, -6, -24, "ceil", (0, 1), False, True, 0)); T = twin(f"{d}/ctwin"); a = made(f"{d}/maps-plain", True, planted=lawn); right = WY.touched(WY.POLY); flat = lambda p: np.zeros(len(p)); no = right & False  # noqa: E731

    def asked(name, gone, **k):
        """gone: whose squares the words let go of, by their heights and by the looks"""
        m = made(f"{d}/maps-{name}", True, planted={k: v for k, v in lawn.items() if k not in sum(gone.values(), ())}); f = f"{m}/square-tops.npz"; q = dict(np.load(f)); A = {x: np.any([no] + [mask(*lawn[n][:4]) for n in v], 0) & ~right for x, v in gone.items()}; k.update(ceil_part=A.get("agree", no), ceil_saw=A.get("asked", no), ceil_gone=np.any(list(A.values()), 0), ceil_acts=np.array("+".join(f"ceil-{x}" for x in sorted(gone)))); q.update({f"asked_{x}": v for x, v in k.items()}); np.savez_compressed(f, **q); return m

    def words(m, a=a, **k):
        log = []; O = WS.told(m, a, T[:2], T[2:], None, None, None, list(IDS), log.append, **k); return O.get("cure"), clean_log(log)
    H, F = np.array("HOLDS"), np.array("FAILS"); one, s = words(asked("ceil", dict(asked=("phantom", "lawn")), ceil_word=H, ceil_word_agree=F)); assert one["R1"] == one["R2"] == one["R4"] == "HOLDS" and "R3" not in one and "shut (lockbox=yes" in s, (one, s)
    w, s = words(asked("ceil2", dict(agree=("eave",)), ceil_word=H, ceil_word_agree=np.array("NOT TOLD")), lockbox=True); assert w["R4"] == "FAILS" and w["R2"] == "NOT TOLD" == w["R1"] and "R3" in w, (w, s)
    two, s = words(asked("ceil3", dict(agree=("lawn",), asked=("phantom", "lawn")), ceil_word=H, ceil_word_agree=F)); assert two["R1"] == "FAILS" and two["R2"] == "HOLDS" and "named by their heights alone" in s, (two, s); x, s = words(f"{d}/maps-ceil3", None); assert x is None and "not judged" in s
    say(f"  the rules of 6.101 on two phantom ceilings let go of: {one}; on a real eave: {w}; by both words, one of which its judge does not bear out: {two}")
    # whose ceilings are seen through: three walks' photos, a real eave drawn by two, a phantom drawn by two of them a part of a foot and 2 ft apart
    m = asked("whose", {}); f = f"{m}/square-tops.npz"; q = dict(np.load(f)); r = q["ceil_low"]; r[:, 2] = np.where((r[:, 1] > 0) & (r[:, 2] > 0), r[:, 2] - .7, r[:, 2]); q["ceil_low"] = q["ceil_high"] = r; np.savez_compressed(f, **q); log = []; O = WS.told(m, None, T[:2], T[2:], None, photos(), flat, list(IDS), log.append, why=True); s = clean_log(log); w, p = O["whose"], O["thick"]; far = w["elsewhere, over 2 ft apart"]
    assert far["n"] > 5 and far["empty"] > far["built"] and sum(v["n"] for v in w.values()) <= O["ceilings"]["all"] and p["word"] in ("STOP", "BETWEEN") and "THE PRINT SAYS" in s and len([x for x in s.splitlines() if "WHOSE CEILINGS ARE SEEN THROUGH" in x]) == 1, (w, p); m0 = made(f"{d}/maps-why0", True, "none", planted=lawn); log = []; WS.told(m0, None, T[:2], T[2:], None, photos()[:20], flat, list(IDS), log.append, why=True); s0 = clean_log(log); assert "WHOSE CEILINGS ARE SEEN THROUGH: not told" in s0 and "WALLS DRAWN TOO THICK: not told" in s0
    say(f"     whose are seen through, by how far two walks' are apart: {({k: (v['n'], v['built'], v['empty']) for k, v in w.items()})} (sq ft, built, empty in the twin); the print of thick walls there: {p['word']}, {p['sqft']:.1f} sq ft, {p['false']} false to {p['right']} right")
    if "loud" in os.environ.get("WALLS_SPLIT", ""):
        say(s)


def squares(d, say):
    """surfaces.py's own dump, three walks each with a soffit at the house and a ceiling of its own out over the lawn"""
    import tune_tops as TT
    os.makedirs(d); at = (-14., -9., 8.)      # (where the ceiling over the lawn begins: the first two lie over each other, the third alone)
    for q in range(3):
        TT._walk(f"{d}/m1-{q}", q % 2, 30 + q); P = [[1, 2, 0, [3, 0, -8.8, 16, 0, -8.8, 16, 4.9, -8.8, 3, 4.9, -8.8]]]
        for a, b, lo, hi, h in ((-20, 20, 9., 10.6, 2.6), (at[q], at[q] + 10, 5.2, 7., 2.6 + .5 * (q == 1))):
            P.append([2, 1, 0, [a, h, -lo, b, h, -lo, b, h, -hi, a, h, -hi]])
        json.dump(dict(v=1, planes=P), open(f"{d}/m1-{q}/planes.json", "w"))
    TT._lidar(f"{d}/l.json"); a, b = TT._made(d, "default", "plain", walks=3), TT._made(d, "default tops", "tops", walks=3); same = TT._same(a, b); assert len(same) >= 4 and all(x[1] for x in same), same
    for m in (a, b):
        open(f"{m}/walks.txt", "w").write("\n".join(IDS)); json.dump(json.load(open(f"{d}/l.json")), open(f"{m}/lidar-built.json", "w"))
    M, N = (WS.Made(x, WS.frame_of([a, b])) for x in (b, a)); c = np.flatnonzero(M.ceil); e = (c % M.W + M.frame[0] + .5) * FT; n = (c // M.W + M.frame[1] + .5) * FT; lawn = n < 7.3; k = M.planes["low"][M.crow.ravel()[c]]; assert (M.ceil == N.ceil).all() and M.dump and not N.dump and lawn.sum() > 20 and ((k[lawn] > 0).sum(1) >= 2).all() and (e[lawn] > -9.4).all() and (e[lawn] < -3.6).all(), (lawn.sum(), e[lawn].min(), e[lawn].max()); two = k[lawn & (e > -8.5) & (e < -4.5)]; assert (two[:, 0] > 2).all() and (two[:, 1] > two[:, 0] + .4).all() and (two[:, 2] == 0).all() and (M.step.ravel()[c[lawn]] == WS.CEIL_OUT).all() and (M.step.ravel()[c[~lawn]] == WS.CEIL_IN).any(), two[:3]; f = np.where(k > 0, M.planes["far"][M.crow.ravel()[c]], np.inf).min(1); assert np.median(f[lawn]) > 4, np.median(f[lawn])
    say(f"  surfaces.py's own: with the word and without the same files ({', '.join(x[0] for x in same)}); {len(c)} squares of ceiling, {lawn.sum()} out over the lawn where two walks' lie, told as such, 1.6 ft apart in height, {np.median(f[lawn]):.0f} ft from anything built that was seen at that height")


def hidden(d, say):
    """What a map would have with no ceiling in it, against what the print takes for it: surfaces.py on the same three walks, with a ceiling 3 ft wide all along the house and with none"""
    import tune_tops as TT
    M = []
    for nm, more in (("with", [[2, 1, 0, [-32, 2.6, -7.5, 33, 2.6, -7.5, 33, 2.6, -10.6, -32, 2.6, -10.6]]]), ("without", [])):
        e = f"{d}/{nm}"; os.makedirs(e); [TT._walk(f"{e}/m1-{q}", q % 2, 30 + q) for q in range(3)]; [json.dump(dict(v=1, planes=[[1, 2, 0, [3, 0, -8.8, 16, 0, -8.8, 16, 4.9, -8.8, 3, 4.9, -8.8]], *more]), open(f"{e}/m1-{q}/planes.json", "w")) for q in range(3)]; TT._lidar(f"{e}/l.json"); m = TT._made(e, "default tops", "tops", walks=3); open(f"{m}/walks.txt", "w").write("\n".join(IDS)); json.dump(json.load(open(f"{e}/l.json")), open(f"{m}/lidar-built.json", "w")); M.append(m)
    A, B = (WS.Made(m, WS.frame_of(M)) for m in M); lost = lambda x: int((B.solid & ~x).sum()); a, b, c = lost(A.solid & ~A.ceil), lost(A.open()), lost(A.open(B)); assert not B.ceil.any() and a > 100 and b < a and c == 0 and (A.open(B) & ~B.solid).sum() < 20, (a, b, c)
    say(f"  the walls a ceiling hides: of {B.solid.sum()} squares solid with no ceiling, {a} are lost when the ceilings are simply taken out, {b} when what the walks' own wall cells stand on is left, {c} when what the other map has is left too")


def files(d, say):
    """The whole of `run` on files as the store leaves them (as walls_why_yard.py files: a walk laid, one the reference put)"""
    import shutil

    import eave_edges as EE
    import eaves as EV
    import edges_yard as EY
    os.makedirs(d); Y = EE.yard(5); up = 200.; made_ = EY.made_map(f"{d}/map", ground=up); W = []
    for k, (name, at, ref, zero) in enumerate((("1000000000001", (.8, 4., -9., 1.03, 1.7), False, 0.), ("1000000000002", (-2.1, -6., 3., .97, 0.), True, .9))):
        G = EE.walked(Y, 105 + 400 * k, n=150, tour=.95); raw = EY.on_disk(d, name, [dict(im=np.full((640, 288), 90, np.uint8), lab=p["L"], C=(p["C"] + [0, 0, up]) / FT, R=p["R"].T, t=p["t"]) for p in G], (0., 0., 7.6 + up / FT, -20., 20.), at, zero, ref, up); mend = f"{d}/mend-{name}"; os.makedirs(mend); ks = json.load(open(f"{raw}/keys-0000.json"))
        for q, p in zip(ks, G):
            f = q["name"][:-4]; np.r_[72, 128, np.round(1000 * p["F"] / at[3]).ravel(), np.where(p["F"] > 0, 200, 60).ravel()].astype("<u2").tofile(f"{mend}/{f}.rdepth"); shutil.copy(f"{raw}/{f}.sem", mend); np.r_[np.array([72, 0, 128, 0], np.uint8), np.array([0, 3, 1, 0, 2, 4], np.uint8)[p["L"]].ravel()].tofile(f"{raw}/{f}.yk")
        json.dump(ks, open(f"{mend}/keys-0000.json", "w")); [q.pop("re") for q in ks]; json.dump(ks, open(f"{raw}/keys-0000.json", "w")); json.dump(dict(kinds=["other", "tree", "sky", "building", "grass", "deck"]), open(f"{raw}/yard-kinds.json", "w")); W.append((raw, raw, mend))
    V = np.array([[-20, 0], [20, 0], [20, 28], [-20, 28]], float); T = WY.twin(f"{d}/twin", V, lambda u, v: np.array([u, v], float), (), (-18., -14., 18., 22.), up); j = json.load(open(f"{made_}/structures.json")); y, x = np.indices((j["h"], j["w"])); x, y = x + j["i0"], y + j["j0"]; right = (x >= -20) & (x < 20) & (y >= 0) & (y < 28); sol = (x >= -20) & (x < 20) & (y >= -3) & (y < 28); g = dict(cellM=FT, i0=j["i0"], j0=j["j0"], w=j["w"], h=j["h"]); b = json.load(open(f"{made_}/lidar-built.json")); b["kinds"] = WY.pack(right); log = []
    for nm, s in (("maps-one", right), ("maps-two", sol)):
        m = f"{d}/{nm}"; os.makedirs(m); json.dump(dict(g, kinds=WY.pack(s * 4), tops=WY.pack(s * 29)), open(f"{m}/structures.json", "w")); json.dump(dict(g, kinds=WY.pack(s * 4)), open(f"{m}/surfaces-map.json", "w")); json.dump(b, open(f"{m}/lidar-built.json", "w")); open(f"{m}/walks.txt", "w").write("1000000000001 1000000000002")
    EV.STANDS.clear(); w = WS.main(["run", f"{d}/o.json", f"{d}/maps-two", "--beside", f"{d}/maps-one", "--twin", *T[:2], "--evidence", *T[2:], *[q for x_ in W for q in ("--walk", *x_)], "--stands", "1000000000002"], log.append); s = clean_log(log); O = json.load(open(f"{d}/o.json")); L = O["looks"]; q = [z for z in L["squares"] if z["step"] == WS.UNTOLD and not z["right"]]; T_, S_ = (sum(sum(z[k]) for z in q) for k in ("through", "stopped")); assert O["words"] == w and w["2"] == "WALLS" and 60 < O["map"]["total"] < 125 and T_ > 2 * S_ and L["tell"][1] < .2, (w, O["map"]["total"], T_, S_, L["tell"])
    say(f"  on files, a wall of 40 ft drawn 3 ft out: {O['map']['total']:.0f} sq ft; {T_} looks of ten seconds went through it and {S_} stopped; more through than stopped on {100 * L['tell'][0]:.0f}% of it and {100 * L['tell'][1]:.0f}% of the right squares")


def selftest(what="", say=print):
    import tempfile
    import time
    t0 = time.time(); rules(say); eyes(say); fronts(say)
    with tempfile.TemporaryDirectory(prefix="walls-split-") as d:
        yard(d, say); cured(d, say); decks(d, say); own_decks(f"{d}/own-decks", say); tilted(f"{d}/tilted", say); grounds(f"{d}/grounds", say)
        if what == "whole":
            squares(f"{d}/squares", say); hidden(f"{d}/hidden", say); files(f"{d}/files", say)
    say(f"walls_split: ok ({time.time() - t0:.0f} s)")
