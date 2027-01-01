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


# ---------------------------------------------------------------- pictures

def scene(kind, seed, L=44, high=12):
    """A wall along x at y 0 that faces +y, the lawn before it, bare trees behind. kind: windows, siding (rows of boards and nothing else), brick; hedge: windows with low hedges 7 ft before it; pickets: a fence of pickets all alike before a far wall; glass: the windows show what stands 9 ft behind the wall, as a mirror does of a thing 9 ft before it"""
    r = np.random.default_rng(seed); ex, ey, ez = np.eye(3); res = 24; h = high; x0 = -L / 2
    if kind == "brick":
        T = np.full((h * res, L * res), 115., np.float32); z, x = np.mgrid[:h * res, :L * res] / res; row = (z / .222).astype(int); col = ((x + .333 * (row % 2)) / .667).astype(int); T += r.normal(0, 13, (row.max() + 1, col.max() + 1))[row, col]; T[((z / .222) % 1) < .17] = 150; T[(((x + .333 * (row % 2)) / .667) % 1) < .06] = 150; T = (T + Y.noise(r, h * res, L * res, 2, 4)).astype(np.float32)
    else:
        T = Y.siding(r, L, h, res, r.uniform(110, 160), r.uniform(10, 22), win=kind != "siding")
        if kind == "siding":
            T[:, -int(1.3 * res):] = T[:, :int(1.3 * res)]                # (no downspout)
    Q = []
    if kind == "glass":
        import cv2
        hole = cv2.erode((cv2.GaussianBlur(T, (0, 0), 3) < 85).astype(np.float32), np.ones((5, 5))); Q.append(Y.Quad((x0, 0, 0), ex, ez, T, res, 1, "wall", 1. - hole)); m = np.full((16 * 12, 70 * 12), 90., np.float32) + Y.noise(r, 16 * 12, 70 * 12, 4, 35) + Y.noise(r, 16 * 12, 70 * 12, 16, 30); Q.append(Y.Quad((-35, -9, 0), ex, ez, m, 12, 1, "mirror"))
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
    """One made-up look at a scene -> its photos: picture, where the phone says it stood and did, its true and its filled depth"""
    kind, Z, yaw, seed, long, step, t0, span = a; r = np.random.default_rng(seed * 13 + 5); Q, T = scene(kind, seed); yr = math.radians(yaw); x = np.arange(-span / 2, span / 2 + .01, step) - Z * math.tan(yr); P = [(np.array([v + r.normal(0, .05), Z + r.normal(0, .15), 5 + r.normal(0, .1)]), yr + r.normal(0, .05), r.normal(0, .05), r.normal(0, .03), t0 + i * step / 2.2) for i, v in enumerate(x)]; ea, ep = Y.errors([p[4] for p in P], r); out = []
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
