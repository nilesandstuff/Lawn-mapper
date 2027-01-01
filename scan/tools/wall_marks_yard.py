"""MADE-UP WALLS FOR wall_marks.py (core session, 2027-01-01; docs/TWIN-TUNING.md 6.116 (6)): read by its --selftest and --big alone.

Three kinds. NUMBERS: walls, looks, depth and told marks without a picture, one fault planted at a time, to see that every mark and every null of the rule can come out both ways. PICTURES: walls photographed as the
phone keeps photos (edges_yard.py), through the finding, matching, mending and telling of marks: windows, bare siding, a picket fence, a shrub in front, glass, a lens 2% off. FILES: one walk on disk through `run`.
WHAT NO YARD HERE HAS: real light, mirrors, trim that stands out, walls that are not flat, names that are wrong at an edge, a path that jumps. Real walls will do worse.
"""
import json
import math
import multiprocessing as mp
import os
import resource
import shutil
import sys
import tempfile
import time

import numpy as np

import edges_yard as Y
import wall_marks as WM

FT, NX, NY = WM.FT, WM.NX, WM.NY
LENS = np.array([Y.F, Y.F, Y.W / 2, Y.H / 2, Y.BEND])


def smooth(r, h, w, n=4):
    import cv2
    return cv2.resize(r.normal(0, 1, (n + 2, n)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)


# ---------------------------------------------------------------- numbers

def twin_of(d, walls):
    """A clean twin of these walls in a frame of its own -> the two files"""
    import tune_clean as TC
    M = np.array([[.8, 0, -.6, 3.], [-.6, 0, -.8, -2.], [0, 1., 0, .4], [0, 0, 0, 1]]); I = np.linalg.inv(M); at = lambda p: p @ I[:3, :3].T + I[:3, 3]; n = len(walls); hl = np.array([w["L"] / 2 for w in walls]) * TC.SQ; top = np.array([w["top"].max() for w in walls]); nn = np.array([[*w["n"], 0] for w in walls]) @ I[:3, :3].T      # noqa: E731
    F = dict(centre=at(np.array([[*(w["q0"] + w["a"] * w["L"] / 2), t / 2] for w, t in zip(walls, top)]) / FT), normal=nn, along=np.array([TC.frame_of(v)[1] for v in nn]), up=np.tile([0., 1, 0], (n, 1)), half_l=hl, half_h=top / 2 * TC.SQ, nu=np.array([round(w["L"]) for w in walls]), nv=np.round(top).astype(int), mark=np.zeros(n, "u1"), fold=np.zeros(n, "u1"), e_shared=np.full(n, .01), judges=np.full(n, TC.BIT["wall_place"], np.uint32)); face = np.repeat(np.arange(n), F["nu"] * F["nv"])
    TC.write_clean(os.path.join(d, "clean.npz"), dict(f=F, c=dict(face=face, state=np.full(len(face), TC.FACE, "u1"), lo=np.zeros(len(face)), hi=np.zeros(len(face)))), dict(v=1)); json.dump(dict(M=M.ravel().tolist(), ok=True), open(os.path.join(d, "twin-map.json"), "w")); return os.path.join(d, "clean.npz"), os.path.join(d, "twin-map.json")


def numbers(d, seed=0, walls=9, spells=3, photos=3, far=(8, 22), field=.10, photo=.12, always=0., rough=0., marks=260, mark=.015, eye=0., lens=0., bare=0., reach_x=1., name=1):
    """Walls 24 ft long and 12 high in a row, each looked at so many times, 40 s apart. The filled depth is out by a number a photo (photo), by a slow field of its own (field), by one number for the whole walk (always), by rough, which turns within a part of the picture. Marks are strewn on the walls (so many a photo that shows it whole), each out by `mark`, each photo's
    by one number (eye: a camera in the wrong place), all by one (lens); bare: that share of the walls has none; reach_x: only on this share of a wall's length. name: what the labeller calls the walls. The near raw cells are true"""
    r = np.random.default_rng(seed); W = []; P = []; t = 0.
    for w in range(walls):
        W.append(dict(q0=np.array([w * 60., 0.]), a=np.array([1., 0]), n=np.array([0, 1.]), L=24., x=np.arange(24) + .5, low=np.zeros(24), top=np.full(24, 12.)))
    K = WM.KNOBS; x, y = np.meshgrid((np.arange(NX) + .5) / NX * Y.W, (np.arange(NY) + .5) / NY * Y.H); g = WM.rays(np.stack([x, y], -1), LENS[:4]); who = 0; blank = set(r.permutation(walls)[: int(round(bare * walls))].tolist())
    for s in range(spells):
        for w in range(walls):
            Z = r.uniform(*far); x0 = w * 60 + r.uniform(8, 16); XM = []
            for k in range(photos):
                C = np.array([x0 + 2.3 * (k - photos / 2), Z + r.normal(0, .2), 5.]); R = Y.cam(np.clip((w * 60 + 12 - C[0]) / Z, -.5, .5) + r.normal(0, .05), r.normal(.03, .04)); u = g @ R
                with np.errstate(all="ignore"):
                    z = np.where(u[..., 1] < 0, C[1] / -u[..., 1], np.inf); q = C + z[..., None] * u; on = (z < 60) & (q[..., 0] > w * 60) & (q[..., 0] < w * 60 + 24) & (q[..., 2] > 0) & (q[..., 2] < 12); gr = np.where(u[..., 2] < 0, -C[2] / u[..., 2], np.inf)
                true = np.where(on, z, np.minimum(gr, 40)); ph = r.normal(0, photo) if photo else 0.; e = np.clip(always + ph + (field * smooth(r, NY, NX) if field else 0) + (rough * smooth(r, NY, NX, 22) if rough else 0), -.33, .28); sm = (true * np.exp(e)).astype(np.float32); near = (true < 10) & (r.random((NY, NX)) < .7); i, j = r.integers(0, NX, marks), r.integers(0, NY, marks); okm = on[j, i] & (true[j, i] < 28) & ((q[j, i, 0] - w * 60) < 24 * reach_x)
                if w in blank:
                    okm[:] = False
                i, j = i[okm], j[okm]; n = len(i); ey = r.normal(0, eye) if eye else 0.; uv = np.stack([(i + .5) / NX * Y.W, (j + .5) / NY * Y.H], 1); far_ = true[j, i] * np.exp(np.clip(r.normal(0, mark, n), -.3, .3) + ey + lens) if n else np.zeros(0); P.append(dict(row=len(P), t=t, part=0, C=C, R=R, wide=Y.W, lens=LENS[:4], wh=(Y.W, Y.H), sm=sm, raw=np.where(near, true, 0).astype(np.float32), hole=~near, lab=np.where(on, name, 5).astype(np.uint8), laid=True, size=1., Cm=C, Rm=R.T, marks=dict(uv=uv, far=far_, who=np.arange(who, who + n), half=r.random(n) < .5, asis=far_ * 1., C=C, R=R))); who += n; t += .7
            t += 40. / walls
        t += 12
    return P, W, twin_of(d, W)


CASES = (      # name, what the yard is given, the words it must come to, what is said of the marks
    ("all of it good", {}, dict(K1="GOES ON", K2="GOES ON", K3="GOES ON", K4="GOES ON", verdict="STEP 2"), {}),
    ("marks on a quarter of the walls", dict(bare=.75), dict(K1="KILLS"), {}),
    ("marks on a tenth of each wall", dict(reach_x=.1), dict(K1="KILLS"), {}),
    ("marks on a third of each wall", dict(reach_x=.37, marks=500, near=True), dict(K1="BETWEEN", verdict="THE SECOND WALK, ONCE"), {}),
    ("every camera in the wrong place", dict(eye=.13, photo=.1, field=.03, near=True), dict(K2="KILLS", verdict="CLOSED TOGETHER"), {}),
    ("cameras somewhat wrong", dict(eye=.07, photo=.07, field=.05), dict(K2="BETWEEN"), {}),
    ("depth that is out foot by foot", dict(rough=.1, field=0, photo=.0, marks=900), dict(K3="KILLS", verdict="STEP 3, ONCE"), {}),
    ("marks that are poor one by one", dict(mark=.07, photo=.08, field=.05), dict(K3="BETWEEN"), {}),
    ("all marks too far by one number", dict(lens=.13, photo=.07, field=.06, far=(12, 22), near=True), dict(K4="KILLS", verdict="NOTHING IS BUILT"), {}),
    ("the depth out by one number for the walk", dict(always=-.2, photo=.015, field=.015), dict(K4="GOES ON", verdict="CLOSED"), {}),
    ("the near raw cells tell it too", dict(photo=.13, field=0), dict(K4="GOES ON", verdict="STEP 2, WITHOUT PHOTOS"), {}),
    ("chance told as marks", {}, dict(verdict="AS VOID"), dict(null=.3)),
    ("the grids turned left for right", dict(near=True), dict(verdict="VOID"), dict(turn=True)),
    ("a tool out by a twentieth", dict(lens=.05), dict(verdict="VOID"), {}),
    ("one look a wall", dict(spells=1, photos=8), dict(K2="NOT TOLD", verdict="CLOSED FOR REACH"), {}),
    ("a fence, not a wall", dict(name=3), dict(K1="NOT TOLD", K2="NOT TOLD", K3="NOT TOLD", K4="NOT TOLD"), {}),
    ("no twin", {}, dict(K4="NOT TOLD", verdict="CLOSED FOR REACH"), dict(twin=False)))


def case(a):
    """One yard of numbers -> what was printed of it, and whether the words came out as they must"""
    name, k, want, more = a; lines = []; k = dict(k); near = k.pop("near", False)
    with tempfile.TemporaryDirectory() as d:
        P, W, tw = numbers(d, **k); was = dict(WM.BARS); WM.BARS.update(photos=60, **(dict(raw=(99., 0)) if near else {})); n = sum(len(p["marks"]["far"]) for p in P)
        if more.get("turn"):
            [p.update({q: np.ascontiguousarray(p[q][:, ::-1]) for q in ("sm", "raw", "hole")}) for p in P]
        try:
            A = WM.judge(P, W, dict(three=n, told=n, null=int(more.get("null", .01) * n), null_astray=int(more.get("null", .01) * n), untouched=n, two_on=4.), tw if more.get("twin", True) else None, 1, say=lines.append)
        finally:
            WM.BARS.clear(); WM.BARS.update(was)
        assert any("turned over" in v for v in A["void"]) == bool(more.get("turn")), (name, A["void"], A["lie"])
    s = {q: A[q]["word"] for q in ("K1", "K2", "K3", "K4")} | dict(verdict=A["verdict"]); g = lambda q, v: f"{100 * A[q].get(v, math.nan):.0f}"  # noqa: E731
    return name, f"  {name}: K1 {100 * A['K1']['share']:.0f}% {s['K1']}, K2 {A['K2']['ratio']:.2f} {s['K2']}, K3 {A['K3']['ratio']:.2f} {s['K3']}, K4 {A['K4'].get('ratio', math.nan):.2f} {s['K4']}; own spots {A['own']['ratio']:.2f}; of the gain N2 {g('N_K2', 'other')} / {g('N_K4', 'other')}%, N3 {g('N_K2', 'one')} / {g('N_K4', 'one')}%, N4 {g('N_K2', 'near')} / {g('N_K4', 'near')}% -> {s['verdict']}", [(q, v, s[q]) for q, v in want.items() if s[q] != v], max(map(len, lines)), A


# ---------------------------------------------------------------- step 0 of 6.118

def walk_of(P):
    """A yard of numbers as the whole walk step 0 reads -> S, and each photo's marks"""
    return dict(t=np.array([p["t"] for p in P]), C=np.array([p["C"] for p in P]), R=np.array([p["R"] for p in P]), L=np.tile(LENS, (len(P), 1)), wide=np.full(len(P), Y.W), part=np.array([p["part"] for p in P]), seen=np.ones(len(P), bool)), {p["row"]: p["marks"] for p in P}


def one_by_one(P, by, S, Q):
    """Which cells could be asked, by the words of 6.118 (4) b, a cell, a window and a photo at a time"""
    W = []
    for s in sorted(set(S["part"])):
        k = [i for i in range(len(S["t"])) if S["part"][i] == s]; W += [k[i:i + 4] for i in range(0, len(k), 2) if len(k[i:i + 4]) == 4]
    fine = []
    for n, w in enumerate(W):
        c = [sum(bool(h) == (n % 4 < 2) and f == f for h, f in zip(by[q]["half"], by[q]["far"])) for q in w]; fine.append(sum(c) >= 10 and sum(x > 0 for x in c) >= 2)
    out = []
    for i, x, y, a, b in zip(Q["photo"], *Q["at"].T, Q["a"], Q["b"]):
        X = P[i]["C"] + WM.rays(np.array([(x + .5) / NX * Y.W, (y + .5) / NY * Y.H]), LENS[:4]) @ P[i]["R"] * (a / b); got = False
        for n, w in enumerate(W):
            for m, u in enumerate(W):
                if not got and fine[n] and fine[m] and P[i]["row"] in w and not set(u) & set(w) and (n % 4 < 2) != (m % 4 < 2) and S["part"][u[0]] == S["part"][w[0]]:
                    for q in u:
                        c = S["R"][q] @ (X - S["C"][q]); p = WM.project(c[None], LENS[None])[0]; got = got or bool(c[2] > 1 and 0 < p[0] < Y.W and 0 < p[1] < Y.H)
        out.append(got)
    return np.array(out, bool)


def could(say=print, jobs=1):
    """The windows, the reach, the haze count, its words and the pool, each with something planted"""
    import re
    # the windows: none over a break, an odd last photo in none, two by two a half, and the next but one always of the other half with no photo shared
    S = dict(t=np.arange(20.), part=np.r_[np.zeros(9, int), np.ones(3, int), np.full(8, 2)], seen=np.ones(20, bool)); W = WM.windows4(S); assert [w.tolist() for w in W] == [[i, i + 1, i + 2, i + 3] for i in (0, 2, 4, 12, 14, 16)], W; h = np.arange(6) // 2 % 2; assert h.tolist() == [0, 0, 1, 1, 0, 0] and all(h[i] != h[i + 2] for i in range(4)); S["seen"][1] = False; assert WM.windows4(S)[0].tolist() == [0, 2, 3, 4]
    # the count: a wall 5 in off as a whole is no haze; its strays are, near and far apart; a middle given is used
    e = np.r_[np.full(50, 5.), 5 + 6.1, 5 - 20., 5 + 37, 5 - 59, 5 + 70, np.full(9, -3.), 20.]; g = np.r_[np.zeros(55, int), np.full(10, 2)]; B, m, _ = WM.haze(e, g, 3); assert B.tolist() == [[54, 0, 10], [2, 0, 1], [2, 0, 0]] and m.tolist() == [5, 0, -3], (B, m); assert WM.haze(e, g, 3, np.array([-5., 0, -3]))[0][1].tolist() == [52, 0, 1]
    import tune_dots as TD
    assert TD.HAZE == WM.COULD["haze"], "the bands of the count are not one"; was = dict(WM.COULD); got = {}; WM.COULD.update(draws=4)
    try:
        with tempfile.TemporaryDirectory() as d:
            K = dict(walls=4, spells=2, photos=8, marks=60, far=(8, 16))
            def step(name, edit=None, lift=0., lacks=0, **k):  # noqa: E306
                P, W_, tw = numbers(d, **{**K, **k}); tw = twin_of(d, [dict(w, q0=w["q0"] - [12, 14], L=48.) if i < lacks else w for i, w in enumerate(W_)]) if lacks else tw; S, by = (lambda e: e or walk_of(P))(edit(P) if edit else None); lines = []
                if lift:
                    J = json.load(open(tw[1])); M = np.array(J["M"]).reshape(4, 4); M[1, 3] += lift / 12 / FT; J["M"] = M.ravel().tolist(); json.dump(J, open(tw[1], "w"))      # (the twin laid so many in to one side: a walk whose place is off)
                A = WM.step0(P, by, S, W_, tw, "1", jobs, say=lines.append); assert max(map(len, lines)) < 890 and not re.search(r"\d\.\d{4}", " ".join(lines)), [len(v) for v in lines]; got[name] = A; q = A["buy"]["ratio"]; v = lambda k: "-" if k not in q else f"{q[k]['haze']:.2f}"  # noqa: E731
                say(f"  {name}: {100 * A['reach']['share']:.0f}% could be asked; haze likely {v('likely')}, best {v('best')}, at 0 to 8% {' '.join(v(k) for k in ('e0', 'e2', 'e4', 'e6', 'e8'))}, null {v('null')}, dealt anew {v('dealt')}, today's middles {v('fixed')}, on the walk's own wall {v('own')}, cells of other walls set there too {v('others')} -> {A['word']}"); return A, P, lines
            A, P, L = step("looks of 8 photos"); q = A["buy"]["ratio"]; S, by = walk_of(P); O = WM.answers(P, _walls(), 1)[1]["cells"]; y, R = WM.could(P, by, S, _walls(), O, 1, lambda *_: None); r = np.random.default_rng(1).permutation(len(y))[:160]; assert (y[r] == one_by_one(P, by, S, {k: O[k][r] for k in ("photo", "at", "a", "b")})).all() and 20 < y[r].sum() < 160, "the reach is not what its words say"
            assert [v for v in L if v.startswith("STEP 0 WORD")][0].startswith("STEP 0 WORD, REACH: GOES ON") and A["word"] == "GOES ON" and q["best"]["haze"] < q["likely"]["haze"] < .8 and q["e0"]["haze"] <= q["likely"]["haze"] < q["e4"]["haze"] < q["e8"]["haze"] and abs(q["null"]["haze"] - 1) < .05 and not A["buy"]["order"] and sum(v[0] for v in R["bands"].values()) == R["cells"] == len(y), q
            # nothing to scale by, one half of the marks alone, each photo a stretch of its own, looks of 4: no reach, each for its own reason
            def marks_out(k):  # noqa: E306
                return lambda P: [p["marks"].update(far=np.where(k(p), p["marks"]["far"], np.nan)) for p in P] and None
            B = [step(nm, f, **k)[0] for nm, f, k in (("no marks", marks_out(lambda p: False), {}), ("one half of the marks alone", marks_out(lambda p: p["marks"]["half"]), {}), ("every photo lost again", lambda P: [p.update(part=i) for i, p in enumerate(P)] and None, {}), ("a break after every 4", lambda P: [p.update(part=i // 4) for i, p in enumerate(P)] and None, {}))]; assert all(b["reach"]["could"] == 0 and b["words"] == dict(reach="CLOSED", haze="CLOSED") and b["word"] == "CLOSED" and b["buy"]["moved"] == 0 and b["buy"]["ratio"]["likely"]["haze"] == b["buy"]["ratio"]["best"]["haze"] == 1 for b in B) and B[0]["reach"]["scaled"] == B[2]["reach"]["windows"] == 0 < B[1]["reach"]["scaled"] and B[3]["reach"]["no_witness"] > 0 == B[3]["reach"]["no_scale"], [b["reach"] for b in B]
            # a walk 9 in off the twin as a whole: no haze of its own, and its own middle follows the dots; the cells set on the walk's own wall are as good as before
            C = step("the walk 9 in off the twin", lift=9., field=.03, photo=.03)[0]; D = step("the same walk, not off", field=.03, photo=.03)[0]; assert 7 < C["buy"]["middles"][0] < 11 and abs(C["buy"]["today"]["haze"] / D["buy"]["today"]["haze"] - 1) < .15 and C["buy"]["ratio"]["likely"]["haze"] > D["buy"]["ratio"]["likely"]["haze"] + .1 and abs(C["buy"]["ratio"]["own"]["haze"] - D["buy"]["ratio"]["own"]["haze"]) < .15, (C["buy"], D["buy"])
            # half the walls are not in the twin, and another clean wall stands 14 ft behind each: their cells are no cells of that one. Set on it they would be new haze round it, and close the trial for what the twin lacks
            X = step("two walls the twin lacks, another 14 ft behind", lacks=2)[0]["buy"]; assert X["other"] > .2 * X["cells"] and X["moved"] + X["other"] > .9 * X["cells"] and abs(X["ratio"]["likely"]["haze"] - q["likely"]["haze"]) < .08 and X["ratio"]["others"]["haze"] > WM.COULD["buy"] > X["ratio"]["likely"]["haze"] and A["buy"]["other"] == 0 and q["others"] == q["likely"], (X, A["buy"])
            # depth that is good already: nothing to buy, and worse depth counts more
            E = step("depth that is good already", field=.01, photo=.01)[0]; assert E["words"]["haze"] == "CLOSED" and E["word"] == "CLOSED" and E["buy"]["ratio"]["e8"]["haze"] > 2
            new = was["newest"]; F, G = dict(A, walk=new), dict(A, walk=new, again=was["again"]); assert WM.word0(F) == ("VOID", True) and "do not come out again" in F["void"][0] and WM.word0(G) == ("GOES ON", True) and not G["void"] and A["void"] == []
            # the pool: haze dots in one count, and every line of the table
            def pool(*a):  # noqa: E306
                f = [os.path.join(d, f"c{i}.json") for i in range(len(a))]; [json.dump(WM.plain(x), open(p, "w")) for x, p in zip(a, f)]; return WM.pool0(f, got.setdefault("lines", []).append)
            old = [dict(A, walk=str(i)) for i in range(5)]; bad = [dict(E, walk=str(i)) for i in range(5)]; O = pool(G, *old); assert O["word"] == "THE TRIAL, ONCE" and abs(O["together"] - q["likely"]["haze"]) < .01 and abs(O["weighed"] - O["together"]) < .02, O; assert pool(G, *bad)["word"] == "NO MAP, THE PRINT ONCE" and pool(G, *old[:4])["word"] == pool(*old, dict(A, walk="9"))["word"] == "NOT TOLD" and pool(F, *old)["word"] == "VOID" and pool(dict(E, walk=new), *old)["word"] == "CLOSED"; N = pool(G, *old[:4], dict(B[0], walk="5")); assert N["word"] == "THE TRIAL, ONCE" and O["together"] + .05 < N["together"] < .7, N      # (a walk with nothing to ask keeps its haze, and counts so)
            assert all(len(v) < 890 for v in got["lines"]); [say("  " + v) for v in got["lines"][:8]]
            for w in ([G, G], [G, dict(A, walk=was["kept"])]):
                try:
                    pool(*w); raise RuntimeError("a walk twice, or the one kept unread, is pooled")
                except AssertionError:
                    pass
            # a count that does not fall as the depth gets better is no judge
            H = dict(A, buy=dict(A["buy"], order=["2% counts more haze than 4%"], order_fixed=["0% counts more haze than 2%"])); assert WM.word0(H)[0] == "VOID"; H = dict(A, buy=dict(A["buy"], order=["2% counts more haze than 4%"], order_fixed=[])); assert WM.word0(H)[0] != "VOID" and H["read"] == "fixed"
    finally:
        WM.COULD.clear(); WM.COULD.update(was)


def _walls(n=4):
    return [dict(q0=np.array([w * 60., 0.]), a=np.array([1., 0]), n=np.array([0, 1.]), L=24., x=np.arange(24) + .5, low=np.zeros(24), top=np.full(24, 12.)) for w in range(n)]


# ---------------------------------------------------------------- pictures

def scene(kind, seed, L=44, high=12):
    """A wall along x at y 0 that faces +y, the lawn before it, bare trees behind. kind: windows, siding (rows of boards and nothing else), brick; hedge: windows with low hedges 7 ft before it; pickets: a fence of pickets all alike before a far wall; glass: the windows show what stands 9 ft behind the wall, as a mirror does of a thing 9 ft before it
    And for 6.118 (learnt_depth.py alone asks them): trim: windows whose casings, and the boards at the wall's corners and along its top, stand 3 in out of it; door: windows, and two doors set back 2 ft in their openings"""
    r = np.random.default_rng(seed); ex, ey, ez = np.eye(3); res = 24; h = high; x0 = -L / 2
    if kind == "brick":
        T = np.full((h * res, L * res), 115., np.float32); z, x = np.mgrid[:h * res, :L * res] / res; row = (z / .222).astype(int); col = ((x + .333 * (row % 2)) / .667).astype(int); T += r.normal(0, 13, (row.max() + 1, col.max() + 1))[row, col]; T[((z / .222) % 1) < .17] = 150; T[(((x + .333 * (row % 2)) / .667) % 1) < .06] = 150; T = (T + Y.noise(r, h * res, L * res, 2, 4)).astype(np.float32)
    elif kind in ("trim", "door"):
        base = r.uniform(110, 160); con = r.uniform(10, 22); T = Y.siding(r, L, h, res, base, con, win=kind == "door")
    else:
        T = Y.siding(r, L, h, res, r.uniform(110, 160), r.uniform(10, 22), win=kind != "siding")
        if kind == "siding":
            T[:, -int(1.3 * res):] = T[:, :int(1.3 * res)]                # (no downspout)
    Q = []
    if kind == "glass":
        import cv2
        hole = cv2.erode((cv2.GaussianBlur(T, (0, 0), 3) < 85).astype(np.float32), np.ones((5, 5))); Q.append(Y.Quad((x0, 0, 0), ex, ez, T, res, 1, "wall", 1. - hole)); m = np.full((16 * 12, 70 * 12), 90., np.float32) + Y.noise(r, 16 * 12, 70 * 12, 4, 35) + Y.noise(r, 16 * 12, 70 * 12, 16, 30); Q.append(Y.Quad((-35, -9, 0), ex, ez, m, 12, 1, "mirror"))
    elif kind == "trim":
        B = []; x = x0 + r.uniform(3, 5)
        while x + 4 < x0 + L:      # (panes in the wall's own plane, a casing 4 in wide round each)
            T[int(3.5 * res):int(7.5 * res), int((x - x0) * res):int((x + 3 - x0) * res)] = base * .35 + Y.noise(r, int(7.5 * res) - int(3.5 * res), int((x + 3 - x0) * res) - int((x - x0) * res), res * .6, 12); B += [(x - .33, 3.17, .33, 4.66), (x + 3, 3.17, .33, 4.66), (x, 3.17, 3, .33), (x, 7.5, 3, .33)]; x += r.uniform(6, 10)
        Q.append(Y.Quad((x0, 0, 0), ex, ez, T, res, 1, "wall")); Q += [Y.Quad((x, .25, z), ex, ez, Y.flat(r, w_, t_, 48, min(235, base + 45), 3), 48, 1, "trim") for x, z, w_, t_ in (*B, (x0, 0, .45, h), (x0 + L - .45, 0, .45, h), (x0 + .45, h - .6, L - .9, .6))]
    elif kind == "door":
        a = np.ones_like(T); D = []
        for x in (x0 + L * .3 + r.uniform(-2, 2), x0 + L * .62 + r.uniform(-2, 2)):      # (each 3.5 ft wide and 7 high, with its sides, its floor and what is over it)
            a[:int(7 * res), int(round((x - x0) * res)):int(round((x - x0 + 3.5) * res))] = 0; t = Y.flat(r, 3.5, 7, 40, base * .6, 3); t[40:120, 20:120] = t[150:260, 20:120] = base * .45; g = lambda w_, t_, b: Y.flat(r, w_, t_, 30, b, 3); D += [Y.Quad((x, -2, 0), ex, ez, t, 40, 1, "door"), Y.Quad((x, -2, 0), ey, ez, g(2, 7, base + 25), 30, 1, "jamb"), Y.Quad((x + 3.5, -2, 0), ey, ez, g(2, 7, base + 25), 30, 1, "jamb"), Y.Quad((x, -2, 0), ex, ey, g(3.5, 2, 110), 30, 1, "sill"), Y.Quad((x, -2, 7), ex, ey, g(3.5, 2, base), 30, 1, "head")]      # noqa: E731
        Q.append(Y.Quad((x0, 0, 0), ex, ez, T, res, 1, "wall", a)); Q += D
    else:
        Q.append(Y.Quad((x0, 0 if kind != "pickets" else -14, 0), ex, ez, T, res, 1, "wall"))
    Q.append(Y.Quad((-60, 60, 0), ex, -ey, Y.flat(r, 120, 90, 8, 95, 8), 8, 3, "lawn")); t, a = Y.branches(r, 100, 36, 8); Q.append(Y.Quad((-50, -30, 0), ex, ez, t, 8, 2, "tree", a))
    if kind == "hedge":
        for x in np.arange(-15, 15, 6.):
            Q.append(Y.Quad((x + r.uniform(-1, 1), 7, 0), ex, ez, 90 + Y.noise(r, 4 * 24, 3 * 24, 3, 25) + Y.noise(r, 4 * 24, 3 * 24, 8, 20), 24, 2, "hedge"))
    if kind == "pickets":
        z, x = np.mgrid[:5 * 40, :L * 40] / 40; gap = ((x / .46) % 1) > .68; t = np.full(x.shape, 200., np.float32); t[((z > .8) & (z < 1.1)) | ((z > 3.8) & (z < 4.1))] = 170; Q.append(Y.Quad((x0, 0, 0), ex, ez, t, 40, 1, "fence", 1. - (gap & ~(((z > .8) & (z < 1.1)) | ((z > 3.8) & (z < 4.1)))).astype(np.float32)))
    return Q, dict(sky=(r.uniform(150, 215), 0, Y.noise(r, 90, 90, 25, 3)))


def far_at(Q, C, R, uv, long=1.):
    """How far along the true sight lines of these px the first thing stands (ft; 60 none), and which piece it is (-1 none)"""
    import cv2
    L = LENS * [long, long, 1, 1, 1]; d = (WM.rays(uv, L) @ R).reshape(-1, 3); best, who = np.full(len(d), 60.), np.full(len(d), -1)
    for k, q in enumerate(Q):
        with np.errstate(all="ignore"):
            t = float((q.o - C) @ q.n) / (d @ q.n)
        t = np.where(np.isfinite(t) & (t > .5), t, 1e6); P = C + d * t[:, None] - q.o; u, v = (P @ q.u) * q.res, (P @ q.v) * q.res; ok = (t < best) & (u >= 0) & (v >= 0) & (u < q.tex.shape[1]) & (v < q.tex.shape[0])
        if q.a is not None:
            ok &= cv2.remap(q.a.astype(np.float32), u.astype(np.float32)[:, None], v.astype(np.float32)[:, None], cv2.INTER_NEAREST)[:, 0] > .4
        best[ok], who[ok] = t[ok], k
    return best.reshape(uv.shape[:-1]), who.reshape(uv.shape[:-1])


CELLS = np.stack(np.meshgrid((np.arange(NX) + .5) / NX * Y.W, (np.arange(NY) + .5) / NY * Y.H), -1)


def taken(a):
    """One made-up look at a scene -> its photos: picture, where the phone says it stood and did, its true and its filled depth. A kind with "toward" before it: walked straight at the wall, `span` ft farther off at first and Z at last"""
    kind, Z, yaw, seed, long, step, t0, span = a; toward = kind.startswith("toward "); kind = kind[7:] if toward else kind; r = np.random.default_rng(seed * 13 + 5); Q, T = scene(kind, seed); yr = math.radians(yaw); x = np.arange(-span / 2, span / 2 + .01, step) - Z * math.tan(yr); P = [(np.array([v + r.normal(0, .05), Z + r.normal(0, .15), 5 + r.normal(0, .1)]), yr + r.normal(0, .05), r.normal(0, .05), r.normal(0, .03), t0 + i * step / 2.2) for i, v in enumerate(x)]; P = [(np.array([x.mean() + p[0][0] - x[i], p[0][1] + span / 2 - (x[i] - x.mean()), p[0][2]]), *p[1:]) for i, p in enumerate(P)] if toward else P; ea, ep = Y.errors([p[4] for p in P], r); out = []
    for i, p in enumerate(P):
        R = Y.cam(*p[1:4]); w = Y.F * math.radians(math.exp(r.normal(math.log(10), .6))) * r.uniform(6, 16) / 1000; an = r.uniform(0, math.pi); im, _ = Y.shot(Q, T, p[0], R, r, ss=1, shake=(w * math.cos(an), w * math.sin(an)), dull=.8, long=long); far, who = far_at(Q, p[0], R, CELLS, long)
        deep = np.where(who == [q.name for q in Q].index("mirror"), far_at(Q[:1] and [Y.Quad(Q[0].o, Q[0].u, Q[0].v, Q[0].tex, Q[0].res, 1, "wall")], p[0], R, CELLS, long)[0], far) if kind == "glass" else np.where(who >= 0, far * np.where(np.array([q.name == "hedge" for q in Q] + [False])[who], .8, 1.), far)      # (the phone's depth has the wall where a window mirrors; and it sets the hedges a fifth too near)
        sm = deep * np.exp(np.clip(r.normal(0, .1) + .07 * smooth(r, NY, NX), -.3, .28)); out.append(dict(im=Y.shrunk(Y.kept(im)), C=p[0] + ep[i], R=Y.turned(R, ea[i]), C0=p[0], R0=R, t=p[4], true=far, who=who, sm=sm.astype(np.float32)))
    return out, Q, long


LOOKS = [("windows", 15, 0, 1, 1., 2.2), ("windows", 15, 40, 2, 1., 2.2), ("windows", 24, 20, 3, 1., 2.2), ("brick", 15, 0, 4, 1., 2.2), ("siding", 15, 0, 6, 1., 2.2), ("siding", 24, 20, 7, 1., 2.2), ("hedge", 17, 0, 8, 1., 2.2), ("pickets", 15, 0, 10, 1., 2.2), ("glass", 16, 0, 11, 1., 2.2), ("windows", 15, 0, 1, 1.02, 2.2), ("windows", 15, 40, 2, 1.02, 2.2), ("windows", 24, 20, 3, 1.02, 2.2)]


def pictures(log, jobs=4, which=None, span=11, own=False):
    """The looks, each a stretch of its own, through crossed() -> by scene: told marks a photo, how far off each stands (share of its distance), the null (own: each photo is given its own camera for it, and it must fail), the wall's cells held and how far off they were and are"""
    L = [LOOKS[i] for i in which] if which else LOOKS
    with mp.get_context("fork").Pool(jobs) as X:
        G = X.map(taken, [(*q, 1000. * i, span) for i, q in enumerate(L)], chunksize=1)
    ph = [(p, i) for i, g in enumerate(G) for p in g[0]]; n = len(ph); S = dict(t=np.array([p["t"] for p, _ in ph]), C=np.array([p["C"] for p, _ in ph]), R=np.array([p["R"] for p, _ in ph]), L=np.tile(LENS, (n, 1)), wide=np.full(n, Y.W), part=np.array([i for _, i in ph]), files=[p["im"] for p, _ in ph]) | (dict(two=np.arange(n)) if own else {}); WM._G["S"] = S; by, N = WM.crossed(S, jobs, lambda: "", lambda *_: None); out = {}
    for i, q in enumerate(L):
        name = q[0] + (", lens 2% off" if q[4] != 1 else ""); O = out.setdefault(name, dict(far=[], n=[], told=0, null=0, elsewhere=0, held=[], was=[], now=[], behind=[], at=q[0])); c = np.array([v[1:] for v in N["by"] if S["part"][v[0]] == i]).reshape(-1, 5).sum(0); O["told"] += int(c[0]); O["null"] += int(c[1]); O["elsewhere"] += int(c[4])
        for j in np.flatnonzero(S["part"] == i):
            p, Q = ph[j][0], G[i][1]; m = by.get(j); wall = (p["who"] >= 0) & (np.array([v.name == "wall" for v in Q] + [False])[p["who"]]) & (p["true"] < 30); O["n"].append(0 if m is None else int(np.isfinite(m["far"]).sum()))
            if m is None or not np.isfinite(m["far"]).any():
                O["held"] += [0.] if wall.sum() > 200 else []; continue
            k = np.isfinite(m["far"]); uv, far = m["uv"][k], m["far"][k]; true, who = far_at(Q, p["C0"], p["R0"], uv, q[4]); on = np.array([v.name for v in Q] + [""])[who]; here = on == dict(pickets="fence", glass="mirror").get(q[0], "wall"); O["far"] += (far / true - 1)[here].tolist(); f = dict(sm=p["sm"], wide=Y.W); ok, one, lz, lr, ci, cj = WM.speaks(f, uv, far); s = WM.hold(f, uv[ok], lz[ok], lr[ok]); O["behind"] += (lr[one & (on[...] == "mirror")] > math.log(1.35)).tolist()
            if wall.sum() > 200:
                h = wall & np.isfinite(s); O["held"].append(h.sum() / wall.sum()); e = lambda g: np.abs(p["sm"] * np.exp(g) / p["true"] - 1)[h].tolist(); O["was"] += e(0.); O["now"] += e(s)      # noqa: E731
    q = lambda v: "-" if not len(v) else " / ".join(f"{100 * x:.1f}" for x in np.percentile(np.abs(v), (50, 80)))  # noqa: E731
    for name, O in out.items():
        log(f"  {name}: {np.median(O['n']):.0f} told marks a photo, each off its true distance by {q(O['far'])}% at 50 / 80 (middle {100 * np.median(O['far']) if O['far'] else math.nan:+.1f}%); null {O['null']} for {O['told']} ({O['elsewhere']} over 10% from where the right cameras have them); wall cells held {100 * np.mean(O['held'] or [0]):.0f}%, off {q(O['was'])}% -> {q(O['now'])}%" + (f"; of the marks in the mirror {100 * np.mean(O['behind'] or [0]):.0f}% dropped as too far behind" if name == "glass" else ""))
    return out


# ---------------------------------------------------------------- one walk on files

def on_files(d, G, laid=(0.7, 12., -7., .96, 1.5 / FT), high=12., across=44.):
    """Looks at one wall -> a walk as the phone sends it and the map's update leaves it, its own frame turned, moved, 4% larger and 1.5 ft under the map's; both grids; the yard labeller's names; a made map without a solid square; a clean twin -> (raw, made, clean, where)"""
    ph = [p for g in G for p in g]; code = np.array([1, 5, 2, 0], np.uint8)
    for p in ph:
        p["lab"] = np.where(p["who"] < 0, 4, code[np.minimum(p["who"], 3)]).astype(np.uint8)
    raw = Y.on_disk(d, "1000000000001", ph, (0., 0., high, -across / 2, across / 2), laid); kinds = ["other", "building", "grass", "tree", "sky"]; json.dump(dict(kinds=kinds), open(os.path.join(raw, "yard-kinds.json"), "w")); head = np.array([NX, NY], "<u2")
    for i, p in enumerate(ph):
        f = os.path.join(raw, f"key-{i:04d}"); mm = lambda a: np.clip(a / FT / laid[3] * 1000, 0, 65000).astype("<u2").ravel(); near = (p["true"] < 10) & (p["who"] >= 0); np.r_[head, mm(np.where(near, p["true"], 0)), np.where(near, 200, 0).astype("<u2").ravel()].astype("<u2").tofile(f + ".rdepth"); np.r_[head, mm(p["sm"])].astype("<u2").tofile(f + ".sdepth"); np.r_[np.array([NX, 0, NY, 0], np.uint8), np.array([0, 1, 3, 0, 4, 2], np.uint8)[p["lab"]].ravel()].tofile(f + ".yk")      # noqa: E731
    W = [dict(q0=np.array([-across / 2, 0.]), a=np.array([1., 0]), n=np.array([0, 1.]), L=across, top=np.array([high]))]; return raw, Y.made_map(os.path.join(d, "map")), twin_of(d, W)


def files(log, jobs=4):
    import re
    import subprocess
    d = tempfile.mkdtemp(prefix="marks-")
    try:
        with mp.get_context("fork").Pool(jobs) as X:
            G = X.map(taken, [("windows", Z, yaw, 1, 1., 2.2, t, 15) for Z, yaw, t in ((14, 0, 0.), (18, 0, 30.), (8.5, 0, 60.), (15, 25, 90.))], chunksize=1)
        raw, made, tw = on_files(d, [g[0] for g in G]); out = os.path.join(d, "out.json"); q = subprocess.run([sys.executable, "-I", WM.__file__, "run", out, made, "--walk", raw, raw, raw, "--twin", *tw, "--jobs", str(jobs)], capture_output=True, text=True); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:])
        L = q.stdout.splitlines(); A = json.load(open(out)); [log("    " + v) for v in L]; assert all(len(v) < 890 for v in L) and not re.search(r"raw-|key-|/tmp|\d\.\d{4}", q.stdout), "a line too long, or with what the log may not hold"; assert next(i for i, v in enumerate(L) if "BEFORE THE TWIN" in v) < next(i for i, v in enumerate(L) if v.startswith("K4")) and max(i for i, v in enumerate(L) if v.startswith(("K1", "K2", "K3"))) < next(i for i, v in enumerate(L) if "BEFORE THE TWIN" in v), "the twin is read before the walk's own word is out"
        assert A["verdict"] == "VOID" and "too few photos with sound grids" in A["void"] and not any("too few raw cells" in v for v in A["void"]) and A["V2"] == sum(len(g[0]) for g in G), (A["verdict"], A["void"]); assert A["K1"]["share"] > .35 and A["K2"]["ratio"] < .65 and A["K3"]["ratio"] < .6 and A["K4"]["ratio"] < .75 and A["N1"] < .1, {k: A[k] for k in ("K1", "K2", "K3", "K4", "N1")}
        # step 0 of 6.118 on the same files: its lines and its words, nothing of 6.116's, no place in the file it keeps; the twin after the reach; the walk kept unread is refused
        q = subprocess.run([sys.executable, "-I", WM.__file__, "run", out, made, "--walk", raw, raw, raw, "--twin", *tw, "--jobs", str(jobs), "--could"], capture_output=True, text=True); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:]); L = q.stdout.splitlines(); [log("    " + v) for v in L]; B = json.load(open(out)); at = lambda w: next(i for i, v in enumerate(L) if w in v)  # noqa: E731
        assert all(len(v) < 890 for v in L) and not re.search(r"raw-|key-|/tmp|\d\.\d{4}", q.stdout) and not any(v.startswith(("K1", "K2", "K3", "K4", "THE WORD")) for v in L), "a line too long, or one that is not step 0's"; assert at("STEP 0 b, REACH") < at("THE TWIN IS OPENED") < at("STEP 0 c, TODAY") < at("STEP 0 WORD, REACH") < at("STEP 0 WORD, HAZE") < at("STEP 0 WORD, WALK 1000000000001"); assert B["walk"] == "1000000000001" and B["reach"]["cells"] == A["K1"]["cells"] and B["reach"]["share"] > .5 and B["buy"]["ratio"]["best"]["haze"] < .6 and set(B) == {"v", "knobs", "walk", "photos", "laid", "again", "reach", "buy", "void", "words", "word", "read"}, (B["reach"], B["buy"]["ratio"], sorted(B))
        os.symlink(raw, os.path.join(d, f"raw-{WM.COULD['kept']}")); k = os.path.join(d, f"raw-{WM.COULD['kept']}"); q = subprocess.run([sys.executable, "-I", WM.__file__, "run", out + "2", made, "--walk", k, raw, raw, "--twin", *tw, "--could"], capture_output=True, text=True); assert q.returncode and "REFUSED" in q.stdout and not os.path.exists(out + "2"), "the walk kept unread is counted"
        # no grids: said, by class and line alone
        for f in os.listdir(raw):
            if f.endswith(".sdepth"):
                os.remove(os.path.join(raw, f))
        q = subprocess.run([sys.executable, "-I", WM.__file__, "run", out, made, "--walk", raw, raw, raw, "--jobs", str(jobs)], capture_output=True, text=True); assert q.returncode and "1000000000001" not in q.stdout + q.stderr, "a walk without grids is read"; return A
    finally:
        shutil.rmtree(d, ignore_errors=True)


def units():
    """The small pieces by themselves"""
    r = np.random.default_rng(3); uv = np.stack([r.uniform(0, Y.W, 50), r.uniform(0, Y.H, 50)], 1); L = np.tile(LENS, (50, 1)); assert np.abs(WM.project(WM.rays(uv, L) * 7, L) - uv).max() < .01, "a sight line and its place in the picture"
    v = np.array([[.02, -.01, .03]]); assert np.allclose(WM.turn(v)[0], Y.turned(np.eye(3), -v[0]).T.T, atol=1e-6) or np.allclose(WM.turn(v)[0], Y.turned(np.eye(3), v[0]).T, atol=1e-6), "a turn"
    # a bush 9 ft away fills the left half, the wall 17 ft away the right: the bush's marks (a quarter farther than the depth has it) must not move the wall; were a mark to speak for any depth they would
    sm = np.full((NY, NX), 17., np.float32); sm[:, :NX // 2] = 9; x = np.r_[r.uniform(5, Y.W / 2 - 15, 400), r.uniform(Y.W / 2 + 15, Y.W - 5, 120)]; m = np.stack([x, r.uniform(5, Y.H - 5, 520)], 1); far = np.r_[np.full(400, 9 * 1.25), np.full(120, 17.)]; p = dict(sm=sm, wide=Y.W); ok, _, lz, lr, *_ = WM.speaks(p, m, far); e = [np.nanmax(np.abs(WM.hold(p, m[ok], lz[ok], lr[ok], dict(WM.KNOBS, like=k))[:, NX // 2:])) for k in (WM.KNOBS["like"], .9)]; assert e[0] < 1e-6 and e[1] > .1, e
    # a mark half again as far as the depth round it, and one at a depth's step, say nothing; two marks hold nothing, three do
    ok, one, *_ = WM.speaks(p, np.array([[60., 300], [Y.W / 2 + .5, 300], [250, 300]]), np.array([14., 17, 17])); assert ok.tolist() == [False, False, True] and one.tolist() == [True, False, True]; f = lambda n: np.isfinite(WM.hold(dict(sm=np.full((NY, NX), 15., np.float32), wide=Y.W), np.full((n, 2), 140.), np.full(n, math.log(15)), np.full(n, .1)))  # noqa: E731
    assert not f(2).any() and .03 < f(3).mean() < .12, f(3).mean()
    # a wall before another: the first met is asked; from behind it is seen too, on its other side; past its end, over its top, or along it, it is not
    W = [dict(q0=np.array([0., y]), a=np.array([1., 0]), n=np.array([0, 1.]), L=10., x=np.arange(10) + .5, low=np.zeros(10), top=np.full(10, 9.)) for y in (0., 5.)]; C = np.array([5., 20, 5]); d = np.array([[0, -1, 0], [.6, -.8, 0], [0, -.9, .436], [1, -.05, 0]]); d = d / np.linalg.norm(d, axis=1)[:, None]; w, u, side, a, b = WM.meet(C, d, W); assert w.tolist() == [1, -1, -1, -1] and abs(u[0] - 5) < 1e-9 and a[0] == 15 and side[0] == 1 and WM.meet(np.array([5., -9, 5]), -d[:1], W)[0][0] == 0 and WM.meet(np.array([5., -9, 5]), -d[:1], W)[2][0] == -1


def words():
    """Every line of the plan's table, by itself"""
    K = lambda *w: {k: dict(word=v) for k, v in zip(("K1", "K2", "K3", "K4"), w)}; G, B, X, N = WM.GO, WM.BETWEEN, WM.KILLS, WM.NONE; base = dict(void=[], N1=.02, own=dict(ratio=.5), N_K2=dict(other=.1, one=.1, near=.3), N_K4=dict(other=.1, one=.1, near=.3))  # noqa: E731
    for w, more, want in ((K(G, G, G, G), {}, "STEP 2"), (K(G, B, G, G), {}, "THE SECOND WALK, ONCE"), (K(G, B, B, G), {}, "CLOSED"), (K(G, X, G, G), dict(own=dict(ratio=.9)), "CLOSED TOGETHER"), (K(G, G, X, G), {}, "STEP 3, ONCE"), (K(X, G, G, G), {}, "CLOSED FOR REACH"), (K(G, G, G, X), {}, "NOTHING IS BUILT"), (K(G, N, G, G), {}, "CLOSED FOR REACH"), (K(G, G, G, G), dict(N1=.2), "AS VOID"), (K(G, G, G, G), dict(void=["x"]), "VOID"),
                          (K(G, G, G, G), dict(N_K2=dict(other=.4, one=.1, near=.3)), "CLOSED"), (K(G, G, G, G), dict(N_K4=dict(other=.1, one=.7, near=.3)), "CLOSED"), (K(G, G, G, G), dict(N_K2=dict(other=.1, one=.1, near=.95), N_K4=dict(other=.1, one=.1, near=.95)), "STEP 2, WITHOUT PHOTOS")):
        assert WM.verdict({**base, **w, **more})[0] == want, (w, more, want, WM.verdict({**base, **w, **more}))


def at_random(ij, real=WM.same):
    """Two photos' marks that are one mark, dealt out anew among themselves"""
    a, b = real(ij); return a, np.random.default_rng(ij[0] * 1000 + ij[1]).permutation(b)


def selftest(say=print, jobs=None):
    import tune_clean  # noqa: F401
    t0 = time.time(); jobs = jobs or min(4, os.cpu_count() or 1); WM.kernels(); units(); words(); say("NUMBERS: one fault planted at a time; the word each must come to:"); seen = {k: set() for k in ("K1", "K2", "K3", "K4", "N1", "N2", "N3", "N4")}
    with mp.get_context("fork").Pool(jobs) as X:
        for name, s, wrong, long, A in X.imap(case, CASES):
            say(s); assert not wrong, (name, wrong); assert long < 890, (name, long); [seen[k].add(A[k]["word"]) for k in ("K1", "K2", "K3", "K4")]; seen["N1"].add(A["N1"] <= WM.BARS["N1"]); [seen[n].add(bool(x >= bar)) for n, v, bar in (("N2", "other", 1 / 3), ("N3", "one", 2 / 3), ("N4", "near", .9)) for x in (A["N_K2"].get(v, math.nan),) if np.isfinite(x)]
    assert all({WM.GO, WM.BETWEEN, WM.KILLS, WM.NONE} <= seen[k] for k in ("K1", "K2", "K3")) and {WM.GO, WM.KILLS, WM.NONE} <= seen["K4"] and all(len(seen[k]) == 2 for k in ("N1", "N2", "N3", "N4")), seen
    say(f"[{time.time() - t0:3.0f} s] STEP 0 OF 6.118, what a learned depth could reach and buy, on yards of numbers:"); could(say, jobs)
    say(f"[{time.time() - t0:3.0f} s] PICTURES, as the phone keeps them, through the finding, matching, mending and telling:"); O = pictures(say, jobs); e = lambda k: np.percentile(np.abs(O[k]["far"]), 80)  # noqa: E731
    assert all(max(o["null"], o["elsewhere"]) <= .1 * o["told"] for o in O.values() if o["told"] > 20), "chance told as marks"; assert np.median(O["windows"]["n"]) >= 20 and e("windows") < .05 and e("brick") < .05 and np.mean(O["windows"]["held"]) > .35, "windows or brick"; assert np.mean(O["siding"]["held"]) < .2, "bare siding is held: by what?"; assert all(np.percentile(O[k]["now"], 80) < .65 * np.percentile(O[k]["was"], 80) for k in ("windows", "brick", "hedge", "pickets", "glass")), "the hold"; assert np.mean(O["glass"]["behind"]) > .5, "a window's mirror is taken for the wall"; lean = np.median(O["windows, lens 2% off"]["far"]) - np.median(O["windows"]["far"]); assert -.03 < lean < -.01, lean
    say("  the null by itself: each photo given its OWN camera, then a told rule that lets anything through, then marks paired at random (the right cameras):"); own = pictures(say, jobs, [0], own=True)["windows"]; assert own["null"] == own["told"] > 20 and own["elsewhere"] == 0, "the null does not see its own camera"; was = dict(WM.KNOBS); real = WM.same
    try:
        WM.KNOBS.update(fit=200., doubt=(1e9, 1e9)); lax = pictures(say, jobs, [0])["windows"]; WM.KNOBS.update(was); WM.same = at_random; luck = pictures(say, jobs, [0, 3]); assert lax["elsewhere"] > .2 * lax["told"] > 10, "the null cannot fail"; assert sum(o["told"] for o in luck.values()) < 10, "marks paired at random are told"
    finally:
        WM.KNOBS.update(was); WM.same = real
    say(f"[{time.time() - t0:3.0f} s] ONE WALK ON FILES, its frame turned, moved, 4% larger and 1.5 ft lower than the map's (too few photos: VOID, as it must be):"); files(say, jobs); say(f"wall_marks selftest OK ({time.time() - t0:.0f} s)")


def big(n=800, say=print, jobs=None):
    """How long and how much memory: a made-up walk of n photos on files, twenty walls, through `run`; what its picture-making takes is not in it"""
    import subprocess
    d = tempfile.mkdtemp(prefix="marks-"); jobs = jobs or os.cpu_count() or 1
    try:
        per = 11; k = math.ceil(n / per); J = [("brick" if i % 5 == 4 else "siding" if i % 5 == 3 else "windows", 9 + 13 * ((i * 7) % 11) / 10, (-25, 0, 25)[i % 3], i % 20, 1., 2.2, 24. * i, 22) for i in range(k)]
        with mp.get_context("fork").Pool(jobs) as X:
            G = [g[0] for g in X.map(taken, J, chunksize=1)]
        for i, g in enumerate(G):
            for p in g:
                p["C"], p["C0"] = p["C"] + [60. * (i % 20), 0, 0], p["C0"] + [60. * (i % 20), 0, 0]
        raw, made, _ = on_files(d, G, (0., 0., 0., 1., 0.)); W = [dict(q0=np.array([60. * i - 22, 0.]), a=np.array([1., 0]), n=np.array([0, 1.]), L=44., top=np.array([12.])) for i in range(20)]; tw = twin_of(d, W); json.dump(dict(planes=[[0, 2, 1, [float(v) for v in (np.array([[x, 0, z] for x, z in ((60. * i - 22, -.5), (60. * i + 22, -.5), (60. * i + 22, 12), (60. * i - 22, 12))]) / FT @ Y.AX).ravel()]] for i in range(20)]), open(os.path.join(raw, "planes.json"), "w"))
        shutil.rmtree(made); Y.made_map(os.path.join(d, "map"), (-60, -60, 420, 60)); t = time.time(); q = subprocess.run([sys.executable, "-I", WM.__file__, "run", os.path.join(d, "o.json"), made, "--walk", raw, raw, raw, "--twin", *tw, "--jobs", str(jobs)], capture_output=True, text=True); say(q.stdout + q.stderr[-1500:]); say(f"{sum(map(len, G))} photos, {jobs} processes: {time.time() - t:.0f} s; the largest process {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e6:.1f} GB"); return q.returncode
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- the judge of 6.118 (6), on files a net did not write

def true_of(p):
    """How far the wall truly stands along each cell's sight line, on a yard of numbers (nan: no wall there)"""
    u = WM.grid_rays(p) @ p["R"]
    with np.errstate(all="ignore"):
        return np.where(p["lab"] == 1, p["C"][1] / -u[..., 1], np.nan)


def beside_marks(p, n=2):
    c = np.zeros((NY, NX), bool)
    for u, v in p["marks"]["uv"]:
        i, j = int(u / p["wide"] * NX), int(v / Y.H * NY); c[max(0, j - n):j + n + 1, max(0, i - n):i + n + 1] = True
    return c


def write_learnt(d, P, by, S, net, rivals, trust=.8, k3=True, seed=5, **more):
    """A walk's folder as learnt_depth.py leaves it, with planted answers. net(p, r), rivals {way: f(p, r)}: a grid in ft; trust: the share of a photo's wall cells trusted, in one piece; k3: the marks not given are there; more: into learnt.json"""
    os.makedirs(d, exist_ok=True); r = np.random.default_rng(seed); W = WM.windows4(S); J = dict(windows=[], rules=dict(net=dict(named=1000, scale=950, alike=920, near=900, seen=800, borne=700)), sum=WM.LEARNT["sum"], commit=WM.LEARNT["code"] + "0" * 33, seconds=3., witness=dict(many=[1, 3, 9], one=.25, near=650), photos=[f"key-{i:04d}" for i in range(len(P))], stop=None); rows = []
    for n, w in enumerate(W):
        c = [int((np.isfinite(by[q]["far"]) & (by[q]["half"] == (n % 4 < 2))).sum()) for q in w.tolist()]; ok = sum(c) >= 10 and sum(v > 0 for v in c) >= 2; J["windows"].append(dict(window=n, half=n // 2 % 2, photos=w.tolist(), scale=1.02 if ok else None, alone=1. if ok else None, marks=sum(c), why="" if ok else "few marks", s=3.))
    J |= more; json.dump(J, open(os.path.join(d, "learnt.json"), "w")); every = dict(learnt=net, **rivals); put = lambda p, end, g: np.r_[np.array([NX, NY], "<u2"), np.clip(np.nan_to_num(g) / FT * 1000, 0, 65000).astype("<u2").ravel()].astype("<u2").tofile(os.path.join(d, f"key-{p['row']:04d}.{end}"))  # noqa: E731
    for p in P:
        on = (p["lab"] == 1) & (smooth(r, NY, NX) < np.quantile(smooth(r, NY, NX), trust)) if trust else np.zeros((NY, NX), bool); g = {v: np.where(on, f(p, r), 0) for v, f in every.items()}; [put(p, WM.WAYS[v], a) for v, a in g.items()]; put(p, "mall", net(p, r)); put(p, "mnear", np.where(np.arange(NX) % 2 == 0, g["learnt"], 0)); m = by[p["row"]]; i, j = (m["uv"][:, 0] / p["wide"] * NX).astype(int), (m["uv"][:, 1] / Y.H * NY).astype(int)
        for n in (n for n, w in enumerate(W) if p["row"] in w):
            k = np.isfinite(m["far"]) & (m["half"] == (n % 4 >= 2)); a = [np.where(g[v][j, i] > 0, g[v][j, i], np.nan) if v in g and J["windows"][n]["scale"] else np.full(len(i), np.nan) for v in WM.WAYS]; rows.append(np.c_[np.full(len(i), n), np.full(len(i), p["row"]), m["who"], i, j, m["far"], np.stack(a, 1)][k])
    R = np.concatenate(rows); k3 and np.savez(os.path.join(d, "learnt-left.npz"), rows=R.astype(np.float32), track=R[:, 2].astype(np.int64), columns=np.array(WM.LEFT)); return d


off_by = lambda e: lambda p, r: true_of(p) * (1 + e * np.random.default_rng(p["row"]).normal(0, 1, (NY, NX)))  # noqa: E731      (the same error in both windows of a photo: their middle would halve it)
poor = dict(sheet=lambda p, r: p["sm"] * 1.02, one=lambda p, r: p["sm"] * 1., stretch=lambda p, r: p["sm"] * math.exp(np.nanmedian(np.log(true_of(p) / p["sm"]))) * (1 + .09 * smooth(r, NY, NX)))


def only_on_marks(p, r):
    """Right where a told mark lies, and as rough as the phone everywhere else"""
    return np.where(beside_marks(p), true_of(p), p["sm"] * np.exp(.12 * smooth(r, NY, NX)))



def thrown(p, r):
    """2% off, and 15 in 100 of it at twice its distance: where no count of dots within 60 in of a wall sees it"""
    return off_by(.02)(p, r) * np.where(np.random.default_rng(p["row"] + 900).random((NY, NX)) < .15, 2, 1)


PLANTED = (      # what the net's files say, more, the words each bar must come to, the word of the table
    ("the true depth", dict(net=off_by(0)), dict(K1="HOLDS", K2="HOLDS", K3="HOLDS", K4="HOLDS", K6="HOLDS", K5="HOLDS"), "THE MAP"),
    ("2% off", dict(net=off_by(.02)), dict(K1="HOLDS", K2="HOLDS", K3="HOLDS", K4="HOLDS", K6="HOLDS", K5="HOLDS"), "THE MAP"),
    ("6% off", dict(net=off_by(.06)), dict(K1="HOLDS", K2="HOLDS", K3="HOLDS", K6="FAILS"), "CLOSED"),
    ("a sheet as good as the net", dict(net=off_by(.02), rivals=dict(poor, sheet=off_by(.02))), dict(K1="HOLDS", K2="HOLDS", K3="HOLDS", K4="HOLDS", K6="HOLDS", K5="FAILS"), "THE NET IS NOT NEEDED"),
    ("right on the marks, wrong between them", dict(net=only_on_marks), dict(K1="HOLDS", K3="HOLDS", K4="FAILS", K6="FAILS"), "CLOSED"),
    ("15 in 100 thrown past the count", dict(net=thrown), dict(K1="HOLDS", K4="HOLDS", K6="HOLDS"), "THE MAP"),      # (by the bars it passes: it is told, and seen there)
    ("nothing trusted", dict(net=off_by(0), trust=0), dict(K1="FAILS", K2="NOT TOLD", K3="NOT TOLD", K4="NOT TOLD", K6="FAILS", K5="FAILS"), "CLOSED"),
    ("a fifth trusted", dict(net=off_by(0), trust=.2), dict(K1="FAILS"), "CLOSED"),
    ("the marks not given not written", dict(net=off_by(0), k3=False), dict(K1="HOLDS", K3="NOT TOLD", K4="NOT TOLD"), "VOID"),
    ("a rival not written", dict(net=off_by(0), rivals={k: v for k, v in poor.items() if k != "one"}), dict(K6="HOLDS", K5="NOT TOLD"), "CLOSED"),
    ("no twin", dict(net=off_by(0), twin=False), dict(K1="HOLDS", K2="HOLDS", K3="HOLDS", K4="NOT TOLD", K6="NOT TOLD", K5="NOT TOLD"), "CLOSED"),
    ("other weights", dict(net=off_by(0), sum="0" * 64), dict(K1="HOLDS", K4="NOT TOLD"), "VOID"),
    ("one window in ten not written", dict(net=off_by(0), lose=10), dict(K4="NOT TOLD"), "VOID"),
    ("the halves the other way round", dict(net=off_by(0), swap=True), dict(K4="NOT TOLD"), "VOID"),
    ("stopped early", dict(net=off_by(0), lose=2, stop="under 40% of 80 windows have a scale"), {}, "CLOSED"))


def planted(a):
    """One yard, one set of planted files -> what was printed, and whether every word came out as it must"""
    nm, k, want, word = PLANTED[a]; k = dict(k); twin, lose, swap = k.pop("twin", True), k.pop("lose", 0), k.pop("swap", False); rivals = k.pop("rivals", poor); lines = []
    with tempfile.TemporaryDirectory() as d:
        P, W, tw = numbers(d, walls=9, spells=3, photos=4, marks=110, far=(8, 16)); S, by = walk_of(P); [p["sm"][50:70, 24:48].__imul__(2.1) for p in P[::4] if nm == "the true depth"]; f = write_learnt(os.path.join(d, "net"), P, by, S, rivals=rivals, **k); was = dict(WM.BARS), dict(WM.COULD); WM.BARS.update(photos=60); WM.COULD.update(draws=4)
        if lose or swap:
            J = json.load(open(os.path.join(f, "learnt.json"))); J["windows"] = [w for w in J["windows"] if not lose or w["window"] % lose]; json.dump(J, open(os.path.join(f, "learnt.json"), "w")); swap and [m.update(half=~m["half"]) for m in by.values()]
        try:
            names = [f"key-{i:04d}" for i in range(len(P))]; X = WM.read_learnt(f, names, S, P); X["wrong"] = [(0, by[0], Y.W, P[0]["sm"])]; n = sum(len(p["marks"]["far"]) for p in P); A = WM.judge6(P, by, S, W, dict(three=n, told=n, null=9, null_astray=9, untouched=n, two_on=4.), X, tw if twin else None, "1", None, 1, say=lines.append)
            if nm == "2% off":      # held to what there was: K4 by 6.116's own judge, K2 by its gains, K6's today by step 0, each on the same cells; and the other reading of the middles
                T, O, _ = WM.answers(P, W, 1); Q = O["cells"]; x, y = Q["at"].T.astype(int); m = X["M"]["learnt"][Q["photo"], y, x]
                with np.errstate(all="ignore"):
                    Q["held"] = np.where(m > 0, np.log(m / Q["z"]), np.nan)
                B = {}; B["N_K2"] = {}; WM.by_the_twin(P, O, tw, B, lambda *_: None); assert np.allclose(B["K4"]["was"] + B["K4"]["now"], A["K4"]["was"] + A["K4"]["now"], atol=.02) and B["K4"]["cells"] == A["K4"]["cells"], (B["K4"], A["K4"]); g = WM.gains(T, Q, m > 0, WM.KNOBS["cells"], dict(WM.KNOBS, apart=40.))["held"]; assert abs(g["was"] - A["K2"]["was"]) < .01 and abs(g["now"] - A["K2"]["now"]) < .01 and g["pairs"] == A["K2"]["pairs"], (g["was"], g["now"], A["K2"])
                C = WM.what_if(P, O, np.ones(len(m), bool), tw, 1, lambda *_: None); assert C["today"] == A["today"] and A["rule3"] == 200 / 900 and A["windows"]["scale"][2] == 1.02, (C["today"], A["today"]); X["void"] = []; Z = WM.judge6(P, by, S, W, dict(three=n, told=n, null=9, null_astray=9, untouched=n, two_on=4.), X, tw, "1", dict(read="fixed", buy=C), 1, say=lambda *_: None); assert Z["K6"]["read"] == "fixed" and abs(Z["K6"]["haze"] - A["other_middles"][0]) < 1e-9 and abs(Z["other_middles"][0] - A["K6"]["haze"]) < 1e-9 and abs(Z["planted"]["e2"] - Z["K6"]["haze"]) < .08, (Z["K6"], A["K6"], A["other_middles"], Z["planted"])
        finally:
            [(b.clear(), b.update(w)) for b, w in zip((WM.BARS, WM.COULD), was)]
    got = {q: A.get(q, {}).get("word") for q in ("K1", "K2", "K3", "K4", "K6", "K5")}; v = lambda q, e: WM.r1(A.get(q, {}).get(e, math.nan), 2)  # noqa: E731
    return nm, f"  {nm}: K1 {v('K1', 'share')} {got['K1']}, K2 {v('K2', 'ratio')} {got['K2']}, K3 {v('K3', 'ratio')} {got['K3']}, K4 {v('K4', 'ratio')} {got['K4']}, K6 {v('K6', 'haze')} {got['K6']}, K5 {v('K5', 'times')} {got['K5']} -> {A['verdict']}", [(q, w, got[q]) for q, w in want.items() if got[q] != w] + ([] if A["verdict"] == word else [(word, A["verdict"])]), lines, A


def learnt(say=print, jobs=1):
    """The judge of 6.118 (6): the word of every line of its table; whole marks; planted files; one walk on files through `run --learnt`"""
    import re
    H, F, N = WM.HOLDS, WM.FAILS, WM.NONE; K = lambda *w: {k: dict(word=v, best="sheet") for k, v in zip(("K1", "K2", "K3", "K4", "K6", "K5"), w)} | dict(void=[])  # noqa: E731
    assert [WM.verdict6(a)[0] for a in (K(*[H] * 6), K(H, H, H, H, H, F), K(H, H, H, H, H, N), K(H, H, F, H, H, H), K(H, H, H, N, H, H), K(H, H, H, H, F, F), K(*[H] * 6) | dict(void=["x"]), K(*[H] * 6) | dict(stopped="x"))] == ["THE MAP", "THE NET IS NOT NEEDED", "CLOSED", "CLOSED", "CLOSED", "CLOSED", "VOID", "CLOSED"]; assert WM.of(.85, .85) == H and WM.of(.851, .85) == F and WM.of(math.nan, 1) == WM.of(.1, 1, False) == N and WM.part_(0, 0) == 1 and WM.part_(2, 0) == math.inf and WM.part_(1, 4) == .25; assert [WM.to(*a) for a in ((.8, .8), (.8049, .8), (34.96, 35, 1, "%"), (.851, .85), (.79, .8), (math.nan, .8))] == ["0.80", "0.805 (over the bar)", "34.96% (under the bar)", "0.851 (over the bar)", "0.79", "-"]
    # one real mark seen in photos 0 to 5, over the border of two windows that each numbered it for themselves: one half, whatever each had drawn; a mark of its own may have the other
    uv = [np.array([[10. * i + j, j] for j in range(3)]) for i in range(6)]; T = WM.tracks(dict(uv=uv), [((i, i + 1), (np.array([0, 1]), np.array([1, 0]))) for i in range(5)] + [((0, 1), (np.zeros(0, int),) * 2)]); assert len(np.unique(np.concatenate(T))) == 2 + 6 and len({int(T[i][i % 2]) for i in range(6)}) == 1, T; by = {i: dict(track=T[i], half=np.array([i < 3] * 3)) for i in range(6)}; n = WM.whole(by); h = {}; [h.setdefault(int(t), set()).add(bool(v)) for m in by.values() for t, v in zip(m["track"], m["half"])]; assert all(len(v) == 1 for v in h.values()) and sum(n) == 8 and min(n) > 0, (h, n)
    with mp.get_context("fork").Pool(jobs) as X:
        for nm, s, wrong, L, A in X.imap(planted, range(len(PLANTED))):
            say(s); assert not wrong, (nm, wrong, L); assert all(len(v) < 890 for v in L) and not re.search(r"\d\.\d{4}|nan|inf\b", " ".join(L)), [v for v in L if len(v) >= 890 or re.search(r"\d\.\d{4}|nan|inf\b", v)]; at = lambda w: next((i for i, v in enumerate(L) if v.startswith(w)), None); o = [at(f"{k}, ") for k in ("K1", "K2", "K3")]  # noqa: E731
            if nm == "2% off":
                [say("    " + v) for v in L]; i = [*o, next(i for i, v in enumerate(L) if "BEFORE THE TWIN WAS OPENED" in v), *(at(f"{k}, ") for k in ("K4", "K6", "K5"))]; assert i == sorted(i) and A["marks_beside"]["away"][2] < .5 * A["marks_beside"]["away"][1], i
            if "K3_held" in A and A["K3"]["marks"] and A["K1"]["word"] == H:
                assert A["K3"]["marks"] > A["K3_held"][1] > 0 and A["K2_near"]["pairs"] >= 30, (A["K3"], A["K3_held"], A["K2_near"])
            if nm == "15 in 100 thrown past the count":
                b = A["beyond"]; assert abs(b["learnt"][2] / b["learnt"][0] - .15) < .01 and b["learnt"][1] < .01 * b["learnt"][0] and b["one"][2] < .01 * b["one"][0], b
            if nm == "the true depth":      # (pieces of wall the phone has over 8 ft off are no wall cells today; those the net brings back are told)
                assert A["outside"][0] > 2000 and A["outside"][1] < .5, A["outside"]
            if nm == "right on the marks, wrong between them":
                b = A["marks_beside"]; assert b["by"][2] < .1 * b["by"][1] and b["away"][2] > b["away"][1], b
            if nm in ("other weights", "no twin", "stopped early"):
                assert not any("clean walls" in v or "BEFORE THE TWIN WAS" in v for v in L) and (o[0] is None) == (nm == "stopped early"), (nm, L)
    learnt_files(say, jobs)


def learnt_files(say=print, jobs=1):
    """One made-up walk on disk, the truth (2% off) in the net's place through learnt_depth.py's own run, and what that wrote through `run --learnt`: the two sides' marks, halves, windows and files are one"""
    import re
    import subprocess
    d = tempfile.mkdtemp(prefix="marks-")
    try:
        with mp.get_context("fork").Pool(jobs) as X:
            G = X.map(taken, [("windows", Z, yaw, 1, 1., 2.2, t, 46) for Z, yaw, t in ((14, 0, 0.), (8.5, 0, 70.))], chunksize=1)
        laid = (0.7, 12., -7., .96, 1.5 / FT); raw, made, tw = on_files(d, [g[0] for g in G], laid); S, P, _ = WM.load(raw, raw, raw, 0.); S.pop("W"); WM._G["S"] = S; by, _ = WM.crossed(S, jobs, lambda: "", lambda *_: None); old = {i: m["half"].copy() for i, m in by.items()}; both = {}; [both.setdefault(int(t), set()).add(bool(v)) for i, m in by.items() for t, v in zip(m["track"], m["half"])]; WM.whole(by); now = {}; [now.setdefault(int(t), set()).add(bool(v)) for m in by.values() for t, v in zip(m["track"], m["half"])]; assert any(len(v) == 2 for v in both.values()) and all(len(v) == 1 for v in now.values()) and any((old[i] != by[i]["half"]).any() for i in by), "no mark crosses a border of two windows, or one is of both halves still"
        ph = [p for g in G for p in g[0]]; true, f = os.path.join(d, "true"), os.path.join(d, "net"); os.makedirs(true); r = np.random.default_rng(3); [np.r_[np.array([NX, NY], "<u2"), np.clip(p["true"] / FT / laid[3] * 1000 * (1 + .02 * r.normal(0, 1, (NY, NX))), 0, 65000).astype("<u2").ravel()].astype("<u2").tofile(os.path.join(true, f"key-{i:04d}.mtrue")) for i, p in enumerate(ph)]; out = os.path.join(d, "learnt-judge-t1.json"); py = lambda *a: subprocess.run([sys.executable, "-I", *a], capture_output=True, text=True); q = py(os.path.join(os.path.dirname(WM.__file__), "learnt_depth.py"), "run", f, "--walk", raw, raw, raw, "--dry", true, "--jobs", str(jobs)); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:]); go = lambda w, *m: py(WM.__file__, "run", out, made, "--walk", w, raw, raw, "--twin", *tw, "--jobs", str(jobs), "--learnt", f, *m)  # noqa: E731
        q = go(raw); assert q.returncode == 0 and "a dry run, no net was asked" in q.stdout and json.load(open(out))["verdict"] == "VOID", (q.stdout[-1500:], q.stderr[-1500:]); J = json.load(open(os.path.join(f, "learnt.json"))); json.dump(dict(J, dry=None, sum=WM.LEARNT["sum"]), open(os.path.join(f, "learnt.json"), "w")); q = go(raw); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-1500:])
        L = q.stdout.splitlines(); A = json.load(open(out)); [say("    " + v) for v in L]; assert A["verdict"] == "VOID" and A["void"] == ["too few photos with sound grids"] and not any(v.startswith(("K4,  ", "THE MARKS", "STEP 0")) for v in L), (A["verdict"], A["void"]); assert all(len(v) < 890 for v in L) and not re.search(r"raw-|key-|/tmp|\d\.\d{4}", q.stdout) and not re.search(r"raw-|key-|/tmp", open(out).read()), "a line too long, or with what the log or the kept file may not hold"; assert A["K3"]["ratio"] < .6 and A["K1"]["share"] > .3 and A["halves"][0] > 20 < A["halves"][1], (A["K1"], A["K3"], A["halves"])
        # enough photos: the twin is opened, and the truth put in stands on the clean wall, though the walk's own frame is turned, moved and 4% larger than the map's
        was = dict(WM.BARS), dict(WM.COULD); WM.BARS.update(photos=20); WM.COULD.update(draws=4)
        try:
            B = WM.run(out, made, (raw, raw, raw), tw, jobs, lambda *_: None, learnt=f)
        finally:
            [(b.clear(), b.update(w)) for b, w in zip((WM.BARS, WM.COULD), was)]
        assert not B["void"] and B["K4"]["ratio"] < .5 and B["K6"]["haze"] < .8 and B["verdict"] == "CLOSED" and B["K1"]["word"] == "FAILS" and B["rule3"] == B["rule3"], {k: B[k] for k in ("void", "K1", "K4", "K6", "verdict")}; say(f"  the same with enough photos asked for: K1 {B['K1']['share']:.2f}, K3 {B['K3']['ratio']:.2f}, K4 {B['K4']['ratio']:.2f}, K6 {B['K6']['haze']:.2f} -> {B['verdict']} (one wall, where eight are asked)")
        os.symlink(raw, os.path.join(d, f"raw-{WM.COULD['kept']}")); os.remove(out); q = go(os.path.join(d, f"raw-{WM.COULD['kept']}")); assert q.returncode and "REFUSED" in q.stdout and not os.path.exists(out); json.dump(dict(walk="1000000000001", word="CLOSED"), open(out + "0", "w")); q = go(raw, "--step0", out + "0"); assert q.returncode and "REFUSED" in q.stdout and not os.path.exists(out), "what step 0 closed is judged"
    finally:
        shutil.rmtree(d, ignore_errors=True)
