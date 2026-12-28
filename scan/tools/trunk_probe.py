"""
DOES THE PHONE'S DEPTH HOLD A TREE TRUNK AT ALL? (core session, 2026-12-28; docs/TWIN-TUNING.md 6.83, whose rule is frozen: no number of it is a word here.)

A probe, not a finder: nothing is searched for. It goes to places where a trunk or a post is KNOWN to stand and asks what the raw depth of the photos that passed there says, all the
photos of a walk together: is there something AT THAT DISTANCE on the middle of the stem, and is what is seen past BOTH its edges farther away? A cell with no depth is no side.

    python -I scan/tools/trunk_probe.py run <out.json> [--walk <raw> <photos> <mended grids | ->]... [--twin <clean.npz> <twin-map.json>] [--tapped <raw> <photos> <mended grids | ->]
    python -I scan/tools/trunk_probe.py --selftest [table]          (table: the made-up woods of 6.83, line by line; about 2 minutes)

  --walk     a walk of the lot with a twin, its onref.json as a graph has it; asked at the clean twin's uprights known by two passes, lock box left out. The twin only says where.
  --tapped   the walk whose trunks the owner tapped (its own owner-trunks.json), asked in its own frame: no laying enters
  grids      the mend-<walk> folder of tune_lag.py, whose keys say which grids are in their picture's own frame. A walk without them is VOID: not asked, and never "not seen"
Reads no lidar. Makes nothing, moves nothing, and no live step reads it. The log: counts, shares and inches only. The out file holds places: private.
"""
import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import photo_ties as PT  # noqa: E402

FT, IN, NX, NY = .3048, .0254, PT.NX, PT.NY
PROOF = "1798409126535"                                  # the one walk kept for a proof: never read here
FAR, LOW, HIGH, HIDDEN = 20 * FT, 1.5 * FT, 6 * FT, 2 * FT
STEM, PAST, OUT, BEYOND = 8 * IN, 4 * IN, 14 * IN, FT     # on the stem: within 8 in of its distance; a side: 4 to 14 in past the edge, 1 ft or more farther
HALF = np.array([5, 10, 16, 24]) / 2 * IN                # half the thicknesses tried
SLIDE = np.array(sorted(((a * IN, b * IN) for a in range(-12, 13, 3) for b in range(-12, 13, 3) if math.hypot(a, b) <= 12), key=lambda s: math.hypot(*s)))
LEAST, PHOTOS, APART, AWAY, CLEAR = 4, 8, 3 * FT, 5 * FT, 2 * FT
WHY = ("no cells on the stem", "the depth goes through it", "stem there but a side runs on", "stem there but a side has no cells", "something nearer over it")
wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi  # noqa: E731
CELLS = np.stack(np.meshgrid((np.arange(NX) + .5) / NX, (np.arange(NY) + .5) / NY), -1)
say = PT.say


# ---------------------------------------------------------------- one photo, one place

def look(C, R, lens, w, h, rng, size=1., turn=0.):
    """One photo's depth in the frame the places are in. rng (NY, NX): m along each cell's ray, 0 none; C its camera there; R, turn, size: camera -> plan axes -> that frame"""
    D = PT.rays(CELLS * [w, h], lens) @ R.T; D[..., :2] = PT.spin(D[..., :2], turn); f = np.maximum(np.hypot(D[..., 0], D[..., 1]), 1e-6)
    return dict(c=C, az=np.arctan2(D[..., 0], D[..., 1]), up=D[..., 2] / f, F=rng * f * size, cell=w / NX / lens[0])


def near(G, u, g):
    """The photos that count for a place u on ground g. -> [(photo, bearings and flat distances of the cells there, how far it stands, which cells)], how many had something in the way"""
    L, hid = [], 0
    for q in G:
        v = u - q["c"][:2]; d = math.hypot(*v)
        if not .6 < d < FAR:
            continue
        x = wrap(q["az"] - math.atan2(*v)) * d; y = q["c"][2] - g + d * q["up"]; b = (y > LOW) & (y < HIGH) & (np.abs(x) < 1.1)
        if b.sum() < 12 or (b & (np.abs(x) < .5 * d * q["cell"] + .005)).sum() < 3:      # (the place's own upright line is not in the picture)
            continue
        F = q["F"][b]; t = F[(F > 0) & (np.abs(x[b]) < 12 * IN)]
        if len(t) and np.mean(t < d - HIDDEN) > .5:
            hid += 1; continue
        L.append((q, q["az"][b], F, d, b))
    return L, hid


def enough(L):
    """8 photos or more, not all from within 3 ft"""
    c = np.array([q["c"][:2] for q, *_ in L]); return len(L) >= PHOTOS and max(np.hypot(*(c - x).T).max() for x in c) > APART


def ask(L, u, slide=True):
    """The question at one place, a walk's photos together. -> dict(shown, one: with one side only, stem, sides, slide in, thick in, why)"""
    C = np.array([q["c"][:2] for q, *_ in L]); cell = np.array([q["cell"] for q, *_ in L]); n = len(L); p = np.repeat(np.arange(n), [len(q[1]) for q in L]); az = np.concatenate([q[1] for q in L]); F = np.concatenate([q[2] for q in L])
    t = F > 0; p, az, F = p[t], az[t], F[t]; rows, few = [], n; count = lambda m, w=None: np.bincount(p[m], None if w is None else w[m], n)  # noqa: E731
    for s in SLIDE if slide else SLIDE[:1]:
        v = u + s - C; d = np.hypot(*v.T); x = wrap(az - np.arctan2(*v.T)[p]) * d[p]; e = F - d[p]; far = e > BEYOND
        for r in HALF:
            on = np.abs(x) < np.maximum(.7 * r, .5 * d * cell + .005)[p]; k = count(on); ok = k >= 3; few = min(few, ok.sum()) if r == HALF[0] else few
            if ok.sum() < LEAST:
                continue
            at = np.abs(e + r) < STEM; share = (count(on, at)[ok] / k[ok]); side, some = [], []
            for m in ((x > -r - OUT) & (x < -r - PAST), (x < r + OUT) & (x > r + PAST)):
                j = count(m); q = ok & (j >= 3); some.append(q.sum() >= LEAST); side.append((count(m, far)[q] / j[q]).mean() if some[-1] else 0.)
            rows.append((min(share.mean(), *side), share.mean(), *side, all(some), math.hypot(*s) / IN, 2 * r / IN, (on & (e > BEYOND)).sum() / on.sum(), (on & (e < -HIDDEN)).sum() / on.sum()))
    if not rows:
        return dict(shown=False, one=False, stem=0., sides=[0., 0.], slide=None, thick=None, why=0)
    A = np.array(rows, float); b = A[A[:, 0].argmax()]; top = A[A[:, 1].argmax()]; held = A[A[:, 1] >= .5]; shown = bool(b[0] >= .5)
    why = None if shown else (2 if held[:, 4].any() else 3) if len(held) else 0 if few < n / 4 else 1 if top[7] >= top[8] else 4      # (no cells: somewhere within the slide stands a strip that next to no photo has cells on)
    return dict(shown=shown, one=bool((np.minimum(A[:, 1], A[:, 2:4].max(1)) >= .5).any()), stem=b[1], sides=[b[2], b[3]], slide=b[5], thick=b[6], why=why)


def ring(u, far, others):
    """The eight places so far off a place -> each, or None where another known upright stands within 2 ft of it"""
    R = [u + far * np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)]) for k in range(8)]; return [None if len(others) and np.hypot(*(others - v).T).min() < CLEAR else v for v in R]


def put(G, u, ground):
    """The question at one place, or why it cannot be put there -> that, the photos that count, how many had something in the way, the ground"""
    g = ground(u); L, hid = near(G, u, g) if g is not None else ([], 0); return "no ground" if g is None else ask(L, u) if enough(L) else "hidden" if len(L) + hid >= PHOTOS else "too few photos", L, hid, g


def aside(G, u, others, ground):
    """Is it shown 2 ft off, eight ways, clear of the others? A walk laid 2 ft beside the place is shown there, and is no smeared trunk"""
    return any(v is not None and isinstance(a := put(G, v, ground)[0], dict) and a["shown"] for v in ring(u, CLEAR, others))


def asked(G, P, known, ground, which=None):
    """Every place asked, and the same place moved 5 ft, eight ways. P (n, 2); known (m, 2): every upright known there, the first n of them P itself. -> a dict a place.
    aside, in no rule: a place not shown is asked again 2 ft off (aside)"""
    out = []
    for i in range(len(P)) if which is None else which:
        a, L, hid, g = put(G, P[i], ground); rest = np.delete(known, i, 0); o = dict(thing=int(i), at=[float(x) for x in P[i]], moved=[], lost=[0, 0, 0], ground=g, photos=len(L), hidden=hid, near=float(min((q[3] for q in L), default=np.nan))); out.append(o)
        if isinstance(a, str):
            o["why_not"] = a; continue
        o.update(a, aside=None if a["shown"] else aside(G, P[i], rest, ground), rows=[(q[3], row(q, P[i], g)) for q in sorted(L, key=lambda q: q[3])[:3]], told=[int(sum((q[2] > 0).sum() for q in L)), int(sum(len(q[2]) for q in L))], runs=np.concatenate([runs(q[0]["F"] > 0, q[4]) for q in L]))
        for v in ring(P[i], AWAY, rest):
            a = "near" if v is None else put(G, v, ground)[0]
            if isinstance(a, str):
                o["lost"][{"near": 0, "no ground": 1}.get(a, 2)] += 1
            else:
                o["moved"].append(dict(shown=a["shown"], one=a["one"], aside=None if a["shown"] else aside(G, v, known, ground)))
    return out


def runs(told, within=None):
    """How long each unbroken run of cells with no depth is, along the grid's rows"""
    a = np.where(told, 1, 0) if within is None else np.where(within, told, 1); a = np.c_[a, np.ones(len(a), int)].ravel(); s = np.diff(np.r_[1, a]); return np.flatnonzero(s == 1) - np.flatnonzero(s == -1)


def row(q, u, g):
    """One row of a photo's depth across a place, about 4 ft up, in feet from the place's own distance; . no depth, [ ] the place's own line"""
    q, d = q[0], q[3]; x = wrap(q["az"] - math.atan2(*(u - q["c"][:2]))) * d; y = q["c"][2] - g + d * q["up"]; j, i = np.unravel_index(np.argmin(np.abs(x) + np.abs(y - 3.75 * FT)), x.shape)
    k = np.flatnonzero(np.abs(x[j]) < 2.6 * FT); step = max(1, math.ceil(len(k) / 25)); k = k[(k - i) % step == 0]
    return f"{d / FT:.0f} ft, a cell {d * q['cell'] / IN:.1f} in{f', one in {step}' if step > 1 else ''}: " + " ".join(("[%s]" if m == i else "%s") % ("." if v <= 0 else f"{round((v - d) / FT):+d}" if abs(v - d) >= .5 * FT else "0") for m, v in zip(k, q["F"][j, k]))


# ---------------------------------------------------------------- the rule (6.83 (2): no number of it moves)

def votes(A):
    """One vote a thing, the mean over the walks that could ask it; of its moved places the same. -> shown, moved (nan: none could be asked), things"""
    by = {}
    for o in A:
        if "why_not" not in o:
            by.setdefault((o["lot"], o["thing"]), []).append(o)
    m = [x for v in by.values() for x in [[np.mean([a["shown"] for a in o["moved"]]) for o in v if o["moved"]]] if x]
    return float(np.mean([np.mean([o["shown"] for o in v]) for v in by.values()])) if by else 0., float(np.mean([np.mean(x) for x in m])) if m else math.nan, len(by)


def rule(S, M, n):
    """-> the word, and the word it would have had with things enough"""
    if not n or (S >= .25 and math.isnan(M)):
        return "NOT TOLD", ""
    e = 1e-9; w, need = ("GO", 6) if S >= .5 and M <= S / 3 + e else ("STOP", 8) if S < .25 or M >= S * 2 / 3 - e else ("BETWEEN", 0); return (w if n >= need else "NOT TOLD"), w


# ---------------------------------------------------------------- the files

def read(raw, photos, grids, tapped):
    """A walk's photos whose raw depth lies in the picture's own frame (and, of a walk on the map, that the laying moved). -> dict(G, ground, said), or why it is VOID"""
    import tune_lag as TL
    W = PT.read_walk(raw, photos, grids, dict(PT.KNOBS, step=0., longer=1., jobs=1)); n = len(W["t"]); of = f"{n} of its {len(PT.keys_of(raw)[0])} keys have their photo here"
    if not n or not W["grids"]:
        return "none of its photos is here" if not n else "no grid of its is in its picture's own frame (tune_lag.py's mended ones, with their keys, are wanted)"
    if tapped:
        ok = np.ones(n, bool); a = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 24 * 6].reshape(-1, 6) for p in TL._parts(raw, "cloud", "bin")]; a = np.concatenate(a).astype(float) if a else np.zeros((0, 6)); a = a[np.isfinite(a).all(1)]; low = a[np.abs(a[:, 3] - a[:, 5]) < .12]; E = [(low[:, 2], -low[:, 4], low[:, 3]), (a[:, 2], -a[:, 4], a[:, 5])]      # (the ground it saw there, as sky_open.py's own_ground has it; else where the page had the ground when it saw anything there)
    else:
        import eaves
        import sky_open
        ok = eaves.laid_at(raw, W["t"]) & np.isfinite(W["place"]).all(1); E = [sky_open.own_ground(raw) or (np.zeros(0),) * 3]
    G, got, long_, full = [], 0, [], 0
    for i in range(n):
        _, stem, left, w, h, _ = W["jobs"][i]
        if "rdepth" in left or not os.path.exists(f"{stem}.rdepth"):
            continue
        got += 1
        if not ok[i]:
            continue
        g = PT.depth_at(stem, left, np.zeros((1, 2)), w, h)[1]; c = np.fromfile(f"{stem}.rdepth", "<u2")[2 + NX * NY:]; full += bool((g > 0).any()) and bool(len(c)) and bool((c[g.ravel() > 0] == 255).all()); long_.append(runs(g > 0))
        if tapped:
            G.append(look(W["C"][i], W["R"][i], W["lens"][i], w, h, g) | dict(i=i)); continue
        f = np.r_[PT.spin(W["R"][i][:2, 2], W["turn"][i]), W["R"][i][2, 2]]; assert np.abs(f - W["way"][i]).max() < 1e-6, "the photos' way on the map is not their own turned by the walk's turn"
        G.append(look(W["place"][i], W["R"][i], W["lens"][i], w, h, g, W["size"][i], W["turn"][i]) | dict(i=i))      # (i: which photo of W it is, for trunk_blind.py)

    def ground(u, how=False):                            # (how: 0 the points it saw within 3 ft, 1 within 8 ft, 2 and 3 only the page's one level)
        D = [np.hypot(e - u[0], n_ - u[1]) for e, n_, _ in E]; return next((k if how else float(np.median(E[k // 2][2][D[k // 2] < r])) for k in range(2 * len(E)) for r in ((3 * FT, 8 * FT)[k % 2],) if (D[k // 2] < r).any()), None)
    if not G:
        return f"{of}, {got} have a raw grid in their own frame{'' if tapped else ', and none of those is laid'}"
    told = np.mean([(q["F"] > 0).mean() for q in G]); return dict(G=G, W=W, ground=ground, said=f"{of}, {got} with a raw grid in their own frame, {len(G)} asked{'' if tapped else ' (laid)'}; {100 * told:.0f}% of their cells told, the runs of cells with none {PT.cuts(np.concatenate(long_), d=0)} long (50/80/95%); in {full} every cell is as sure as can be (the smoothed depth handed over for the raw)")


def uprights(clean, on):
    """The clean twin's uprights 3.5 ft up, on the map. -> places (n, 2), which are counted, in a clump or the pole, of one pass, may judge a place; thickness in; foot m"""
    import tune_clean as TC
    j = json.load(open(on)); M = np.array(j["M"], float).reshape(4, 4); s = float(np.cbrt(np.linalg.det(M[:3, :3]))); C = TC.Clean(clean); t = C.T["t"]
    if j.get("ok") is False:
        raise SystemExit("the placing of the twin on the map says of itself that it is not to be trusted")
    assert .5 < s < 2 and M[2, 1] > .9 * s, "twin-map.json mirrors the yard, or its up is not up"
    P = (t["foot"] + t["dir"] / t["dir"][:, 1:2] * 1.07) @ M[:3, :3].T + M[:3, 3]; k = np.isin(t["prov"], (1, 2, 3)) & (t["h1"] - t["h0"] > .5) & (t["fold"] != TC.LOCK); apart = t["clump"] | t["pole"]; two = k & (t["passes"] >= 2)
    return P[:, :2], two & ~apart, two & apart, k & (t["passes"] == 1) & ~apart, two & ~apart & C.may("trunk", "trunk_place"), 2 * t["r"] * s / IN, (t["foot"] @ M[:3, :3].T + M[:3, 3])[:, 2]


def run(out, walks, twin=None, tapped=None, say=say):
    t0 = time.time(); all_ = [(w, False) for w in walks] + ([(tapped, True)] if tapped else []); A, void = [], 0
    if any(PROOF in x for w, _ in all_ for x in w):
        raise SystemExit(f"walk {PROOF} is kept for the one proof: refused")
    say("DOES THE PHONE'S DEPTH HOLD A TRUNK? Asked where one is known to stand; nothing is searched for, no lidar is read (docs/TWIN-TUNING.md 6.83).")
    if walks:
        P, two, apart, one, may, thick, foot = uprights(*twin); say(f"THE TWIN'S UPRIGHTS (trunks or posts): {two.sum()} known by two passes and counted, {may.sum()} of them may judge a place; told apart: {apart.sum()} in a clump or the tape pole, {one.sum()} seen by one pass; {len(P) - two.sum() - apart.sum() - one.sum()} left out (lock box, rubbed out, short).")
    for w, tap in all_:
        name = os.path.basename(os.path.normpath(w[0])).replace("raw-", "")
        try:
            own = json.load(open(os.path.join(w[0], "owner-trunks.json")))["trunks"] if tap else None; r = read(*w, tap)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            r = f"could not be read ({type(e).__name__}{f' of {os.path.basename(e.filename)}' if getattr(e, 'filename', None) else ''})"
        if isinstance(r, str):
            void += 1; say(f"  walk {name}: VOID, not asked: {r}."); continue
        if tap:
            Q = np.array([p for p in own if len(p) == 3], float).reshape(-1, 3); Q = np.stack([Q[:, 0], -Q[:, 2]], 1); sets = [("tapped", np.arange(len(Q)))]
        else:
            Q = P; sets = [(k, np.flatnonzero(m)) for k, m in (("twin", two), ("apart", apart), ("one pass", one))]
        how = [r["ground"](q, True) for q in Q] if tap else []; say(f"  walk {name}{f', {len(Q)} trunks tapped by the owner' if tap else ''}: {r['said']}." + (f" The ground at {sum(h in (2, 3) for h in how)} of the trunks is only the page's one level at the moment." if tap else ""))
        for k, which in sets:
            for o in asked(r["G"], Q, Q, r["ground"], which):
                A.append(o | dict(lot=k, walk=name, may=bool(not tap and may[o["thing"]]), true_in=None if tap else float(thick[o["thing"]]), rise=None if tap or o["ground"] is None else float(o["ground"] - foot[o["thing"]])))
    return tell(out, A, void, len(all_), say, t0)


def tell(out, A, void, walks, say, t0):
    main_ = [o for o in A if o["lot"] in ("twin", "tapped")]; B = [o for o in main_ if "why_not" not in o]; pc = lambda x: "none asked" if math.isnan(x) else f"{100 * x:.0f}%"  # noqa: E731

    def part(name, a):
        S, M, n = votes(a); return f"{name}: " + (f"{pc(S)} shown, moved {pc(M)}, of {n} things ({sum('why_not' not in o for o in a)} askings of {len(a)})" if n else f"none could be asked (of {len(a)} askings)")
    if B:
        r = np.concatenate([o["runs"] for o in B]); told = np.sum([o["told"] for o in B], 0)
        say(f"THE DEPTH ITSELF, at the known places: {100 * told[0] / max(1, told[1]):.0f}% of the cells there told; the runs of cells with none {PT.cuts(r, d=0)} long (50/80/95%).")
    no = [o["why_not"] for o in main_ if "why_not" in o]; say(f"A WALK AND A THING: {len(B)} askings, {PT.cuts([o['photos'] for o in B], (5, 50, 95), d=0)} photos each (5/50/95%); not asked: {no.count('too few photos')} too few photos, {no.count('hidden')} hidden behind something nearer, {no.count('no ground')} no ground of its own there.")
    if B:
        h = [o["rise"] / FT for o in B if o["rise"] is not None]; m = [x for o in B for x in o["moved"]]; lost = np.sum([o["lost"] for o in B], 0)
        if h:
            say("THE GROUND: the walks' own less the twin's foot at its uprights, {:+.1f} / {:+.1f} / {:+.1f} ft (10/50/90%). Feet out on a slope can put the asking over the stem or under it.".format(*np.percentile(h, (10, 50, 90))))
        say(f"MOVED PLACES: {len(m)} asked, of {sum(bool(o['moved']) for o in B)} of the {len(B)} askings; left out: {lost[0]} near another upright, {lost[1]} no ground, {lost[2]} too few photos or hidden.")
        say("BY LOT, one vote a thing. " + part("The twin's", [o for o in A if o["lot"] == "twin"]) + ". " + part("The owner's taps", [o for o in A if o["lot"] == "tapped"]) + ".")
        say("TOLD APART, in no rule. " + part("May judge a place", [o for o in A if o["may"]]) + ". " + part("In a clump, or the pole", [o for o in A if o["lot"] == "apart"]) + ". " + part("The twin saw by one pass", [o for o in A if o["lot"] == "one pass"]) + ".")
        say("BY HOW NEAR THE WALK CAME. " + ". ".join(part(f"{a:g} to {b:g} ft" if a else f"under {b:g} ft", [o for o in B if a * FT <= o["near"] < b * FT]) for a, b in ((0, 6.5), (6.5, 13), (13, 20))) + ".")
        one, mo = np.mean([o["one"] for o in B]), [m["one"] for o in B for m in o["moved"]]; say(f"WITH ONE SIDE ONLY: {pc(one)} of the askings, moved places {pc(np.mean(mo) if mo else math.nan)}.")
        y = [o["why"] for o in B if not o["shown"]]; say(f"NOT SHOWN, {len(y)} askings, and why: " + "; ".join(f"{w} {y.count(i)}" for i, w in enumerate(WHY)) + ".")
        z = lambda a: f"{sum(o['aside'] for o in a if not o['shown'])} of {sum(not o['shown'] for o in a)}"; say(f"IS IT THE LAYING? Asked again 2 ft off, eight ways, are shown: of the twin's not shown {z([o for o in B if o['lot'] == 'twin'])}, of the taps' {z([o for o in B if o['lot'] == 'tapped'])}; of the moved places not shown {z(m)}. A share far over the moved places' says that the walk lies beside the twin there, and a STOP is then no word on the depth.")  # noqa: E731
        s = [o for o in B if o["shown"]]; t = [o["thick"] - o["true_in"] for o in s if o["true_in"]]
        if s:
            say(f"WHERE SHOWN: slid {PT.cuts([o['slide'] for o in s], d=0)} in (50/80/95%); thickness told " + ", ".join(f"{2 * h / IN:.0f} in {sum(abs(o['thick'] - 2 * h / IN) < .1 for o in s)}" for h in HALF) + (f"; less the twin's {np.percentile(t, 10):+.0f} / {np.median(t):+.0f} / {np.percentile(t, 90):+.0f} in (10/50/90%)" if t else "") + ".")
        say("ONE ROW OF DEPTH ACROSS EACH THING, about 4 ft up, its 3 nearest photos: feet from the thing's own distance, . no depth, [ ] the middle")
        for k in sorted({(o["lot"], o["thing"]) for o in B}):
            mine = [o for o in B if (o["lot"], o["thing"]) == k]; q = sorted(x for o in mine for x in o["rows"])[:3]; say(f"  {k[0]} {sorted({o['thing'] for o in B if o['lot'] == k[0]}).index(k[1]) + 1}, shown by {sum(o['shown'] for o in mine)} of {len(mine)}: " + " | ".join(x[1] for x in q))
    S, M, n = votes(main_); word, would = ("VOID", "") if void == walks else rule(S, M, n)
    off = [f"{w} WAS NOT ASKED" for k, w in (("twin", "THE TWIN'S LOT"), ("tapped", "THE TAPPED WALK")) if not any(o["lot"] == k for o in B)]; say("--------------------------------------------------------------")
    say(f"THE RULE: {word}" + (f" ({would} by its shares, of too few things)" if word == "NOT TOLD" and would else "") + f". Shown {pc(S) if n else 'none asked'}, moved places {pc(M)}, {n} things; {walks - void} walks asked, {void} VOID. GO: 50% shown, moved a third of that at most, 6 things. STOP: under 25%, or moved two thirds of it, 8 things." + (" No finder: the owner's taps on a walk of the second lot are wanted." if word in ("BETWEEN", "NOT TOLD") else "") + (f" {off[0]}: this word is one lot's." if len(off) == 1 else ""))
    json.dump(dict(v=1, word=word, shown=S, moved=None if math.isnan(M) else M, things=n, void=void, walks=walks, asked=[{k: v for k, v in o.items() if k not in ("runs", "rows")} for o in A]), open(out, "w"), default=float); say(f"{time.time() - t0:.0f} s."); return word, S, M, n


# ---------------------------------------------------------------- the self-test: made-up woods (label-settle/ask.py's, with the phone also held 35 degrees down and up)

LENS, PIC = (447., 447., 145., 320.), (290, 640)          # the app's own picture and lens


def _yard(rng, stems=14, brush=20):
    """east, north, half thickness, top: ft -> m"""
    U = rng.uniform; st = [(U(-30, 30), U(6, 24), U(.17, .6), 99) for _ in range(stems)]; return np.array(st + [(U(-30, 30), U(4, 24), U(.5, 1.5), U(1.5, 3.5)) for _ in range(brush)]).reshape(-1, 4) * FT


def _turned(a, p):
    """The phone held to bearing a, p up (radians) -> camera to plan"""
    f = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)]); r = np.array([math.cos(a), -math.sin(a), 0]); return np.stack([r, np.cross(f, r), f], 1)


def _by(rng, step):
    for i, x in enumerate(np.arange(-32, 32, step)):
        C = np.array([x, rng.normal(0, .4), 5]) * FT; a = math.radians(25 * math.sin(i * step / 6.3) + rng.normal(0, 4)); yield C, _turned(a, math.radians({0: -35, 2: 35}.get(i % 5, rng.uniform(-22, 8))))


def _shots(rng, OB, holes=.35, fat=0., bare=0, wall=False, step=.7, cams=None, off=14, blob=1.5, glass=0., what=None):
    """A walk past it, 5 ft up. bare: of so many of the first things the depth has nothing; wall: 14 ft off, 9 ft high, windows 4 ft wide every 5. -> [(C, R, ranges m)]
    Of another walk (trunk_blind.py): cams (C, R), the wall's distance off, how big the holes' blobs are, glass: ft that its windows are seen into (0: they give no depth); what: a list, to be given what each cell is on (-1 the ground, -2 the wall, else which thing)"""
    from scipy.ndimage import gaussian_filter, minimum_filter
    out = []
    for C, R in cams or _by(rng, step):
        D = PT.rays(CELLS * PIC, LENS) @ R.T; Z = np.minimum(np.where(D[..., 2] < -1e-3, C[2] / np.maximum(-D[..., 2], 1e-3), 99), 60 * FT); q = D[..., 0] ** 2 + D[..., 1] ** 2; none = np.zeros(Z.shape, bool); on_ = np.full(Z.shape, -1)
        if wall:
            t = np.where(D[..., 1] > .05, (off * FT - C[1]) / np.maximum(D[..., 1], .05), 99); e, y = (C[0] + t * D[..., 0]) / FT, (C[2] + t * D[..., 2]) / FT; on = (np.abs(e) < 30) & (y < 9) & (t < Z); Z = np.where(on, t, Z); pane = on & (np.mod(e, 5) > .5) & (np.mod(e, 5) < 4.5) & (y > 1) & (y < 7); none |= pane & (glass == 0); Z = np.where(pane, Z + glass * FT, Z); on_[on] = -2
        for k, (ex, no, hw, top) in enumerate(OB):
            u, v = ex - C[0], no - C[1]; b = D[..., 0] * u + D[..., 1] * v; s = b * b - q * (u * u + v * v - hw * hw); t = np.where(s > 0, (b - np.sqrt(np.maximum(s, 0))) / q, 99); hit = (s > 0) & (t > 0) & (C[2] + t * D[..., 2] < top) & (t < Z); Z = np.where(hit, t, Z); none = np.where(hit, k < bare, none); on_[hit] = k
        if fat:
            Z = gaussian_filter(minimum_filter(Z, 3), fat)
        n, m = (gaussian_filter(rng.standard_normal(Z.shape), b) for b in (1.5, blob)); Z = Z * (1 + .012 * n / n.std()); out.append((C, R, np.where((Z < 9) & (m > np.quantile(m, holes)) & ~none, Z, 0))); what is None or what.append(on_)
    return out


def _off(rng, P, inch=8):
    a = rng.uniform(0, 2 * math.pi, len(P)); return P + inch * IN * np.stack([np.cos(a), np.sin(a)], 1)


def _woods(seeds, holes=.35, fat=0., brush=20, trunks=True, bare=0):
    """One line of 6.83's table: the trunks are there in truth, and in the depth or not; the places are 8 in off. -> votes over all of it"""
    A = []
    for s in range(seeds):
        rng = np.random.default_rng(s + 10); OB = _yard(rng, brush=brush); T = _off(rng, OB[:14, :2]); G = [look(C + np.r_[rng.normal(0, IN, 2), 0], R, LENS, *PIC, g) for C, R, g in _shots(rng, OB if trunks else OB[14:], holes, fat, bare)]
        A += [o | dict(lot="twin", thing=100 * s + o["thing"], walk="1", may=False, true_in=24 * OB[o["thing"], 2] / FT) for o in asked(G, T, T, lambda u: 0.)]
    return A


def _files(d, shots, turn, shift, size, rise, ground, mended=True, laid=True):
    """A walk as the phone sent it and tune_lag.py mended it, into d/raw and d/mend: session x, y up, z, written out from the map by hand (e = c x + s z + tx, n = s x - c z + ty, up = size y + rise)"""
    raw, mend = f"{d}/raw-{os.path.basename(d)}", f"{d}/mend"; os.makedirs(raw); os.makedirs(mend); c, s = math.cos(turn), math.sin(turn)
    way = lambda v: np.array([c * v[0] + s * v[1], v[2], s * v[0] - c * v[1]]); at = lambda p: way([(p[0] - shift[0]) / size, (p[1] - shift[1]) / size, 0]) + [0, (p[2] - rise) / size, 0]  # noqa: E731
    keys, tr, rng = [], [], np.random.default_rng(3); n = NX * NY; X = np.array([at(C) for C, _, _ in shots])
    for i, (C, R, g) in enumerate(shots):
        V = np.eye(4); V[:3, :3] = np.stack([way(R[:, 0]), -way(R[:, 1]), -way(R[:, 2])]); V[:3, 3] = -V[:3, :3] @ X[i]; Pr = np.zeros((4, 4)); Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2 * LENS[0] / PIC[0], 2 * LENS[1] / PIC[1], -1, -.1, -1
        k = dict(name=f"key-{i:04d}.jpg", t=10. + i, odo=.25 * i, w=PIC[0], h=PIC[1], view=V.T.ravel().tolist(), proj=Pr.T.ravel().tolist()); keys.append(k); open(f"{raw}/{k['name']}", "wb").write(b"0" * 1200)
        lost = i % 7 == 3; mm = np.where(g > 0, g / size, rng.uniform(.5, 3, g.shape)) if not lost else rng.uniform(.5, 3, g.shape); np.r_[NX, NY, np.round(1000 * mm).ravel(), np.where(g.ravel() > 0, 200, 60) if not lost else np.full(n, 200)].astype("<u2").tofile(f"{mend}/key-{i:04d}.rdepth")      # (unsure cells hold wild numbers; so does a grid that could not be put back)
        k.update({} if not mended else dict(re=0, left=["rdepth", "sdepth"]) if lost else dict(re=1)); to = X[min(i + 1, len(X) - 1)]; tr += [[10 + i + .2 * j, .25 * (i + .2 * j), *(X[i] + (to - X[i]) * .2 * j), 0, 0, 0, 1, 0] for j in range(5)]
    json.dump(keys, open(f"{mend}/keys-0000.json", "w")); json.dump([{a: b for a, b in k.items() if a not in ("re", "left")} for k in keys], open(f"{raw}/keys-0000.json", "w")); np.array(tr, "<f4").tofile(f"{raw}/track-0000.bin")
    e = np.array([at([*rng.uniform([-12, -3], [12, 10]), ground]) for _ in range(6000)]); t = rng.uniform(10, 10 + len(shots), len(e)); high = np.arange(len(e)) % 3 == 0; np.c_[t, .25 * (t - 10), e[:, 0], e[:, 1] + high * 1.5, e[:, 2], e[:, 1]].astype("<f4").tofile(f"{raw}/cloud-0000.bin")
    if laid:                                             # (its last stretch was not laid: it stands 10 ft off, and no photo of it may be asked)
        json.dump(dict(by="the walks together", windows=[dict(c=.25 * j, t=10. + j, sd=None if j > 150 else .03, up=rise, M=dict(theta=turn, tx=shift[0] + 3. * (j > 150), ty=shift[1], s=size)) for j in range(0, len(shots) + 5, 5)]), open(f"{raw}/onref.json", "w"))
    return (raw, raw, mend), at


def _twin(D, OB, rng, up):
    """The clean twin and its tie of twelve made-up uprights, each put 5 in off: the 8th rubbed out, the 9th of one pass, the 10th in a clump, the 11th the pole, the 12th in the lock box; the first two may judge a place. -> where it has them"""
    import tune_clean as TC
    M = np.eye(4); c, s = math.cos(.4), math.sin(.4); M[:3, :3] = 1.01 * np.array([[c, 0, s], [s, 0, -c], [0, 1, 0]]); M[:3, 3] = 8, -3, 197; json.dump(dict(ok=True, M=M.ravel().tolist()), open(f"{D}/twin-map.json", "w")); T = _off(rng, OB[:12, :2], 5); m = len(T)
    lean = np.tile([.05, 1, 0], (m, 1)); lean /= np.linalg.norm(lean, axis=1)[:, None]; foot = (np.c_[T, np.full(m, up + 1.07 * 1.01)] - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T - lean / lean[:, 1:2] * 1.07; j = np.arange(m)
    TC.write_clean(f"{D}/clean.npz", dict(t=dict(foot=foot, dir=lean, r=OB[:m, 2] / 1.01, passes=np.where(j == 8, 1, 3), clump=j == 9, pole=j == 10, prov=np.where(j == 7, 7, 3), h0=np.zeros(m), h1=np.full(m, 1.8), fold=np.where(j == 11, 3, 0), judges=np.where(j < 2, TC.BIT["trunk_place"], 0).astype(np.uint32))), {})
    return T


def selftest(table=False):
    import tempfile
    t0 = time.time(); line = lambda A: (lambda v: f"{100 * v[0]:.0f}% shown, moved {100 * v[1]:.0f}%, of {v[2]}: {rule(*v)[0]}")(votes(A)); why = lambda A: np.bincount([o["why"] for o in A if o.get("why") is not None], minlength=len(WHY)).tolist()  # noqa: E731
    if table:
        for name, k in (("as it is", {}), ("6 cells in 10 missing", dict(holes=.6)), ("depth smeared a little", dict(fat=1.)), ("three times the shrubs", dict(brush=60)), ("smeared a lot", dict(fat=2.)), ("no trunk in the depth", dict(trunks=False)), ("bark gives no depth", dict(bare=14))):
            A = _woods(4, **k); say(f"  {name}: {line(A)}; why not {why(A)}; thickness less true {np.percentile([o['thick'] - o['true_in'] for o in A if o.get('shown')] or [0], (10, 50, 90)).round(0).tolist()} in")
        return
    # 1. THE RULE AT ITS BARS
    for a, w in (((.5, 1 / 6, 6), "GO"), ((.5, 1 / 6, 5), "NOT TOLD"), ((.5, .17, 9), "BETWEEN"), ((.49, 0, 9), "BETWEEN"), ((.25, .16, 9), "BETWEEN"), ((.24, 0, 8), "STOP"), ((.24, 0, 7), "NOT TOLD"), ((.6, .4, 8), "STOP"), ((.6, .39, 8), "BETWEEN"), ((0, 0, 0), "NOT TOLD"), ((.9, math.nan, 9), "NOT TOLD")):
        assert rule(*a)[0] == w, (a, rule(*a))
    v = votes([dict(lot="twin", thing=1, shown=s, moved=[dict(shown=m)]) for s, m in ((1, 0), (0, 1), (1, 0), (0, 1))] + [dict(lot="tapped", thing=1, shown=1, moved=[]), dict(lot="twin", thing=2, why_not="hidden", moved=[])]); assert v == (.75, .5, 2), v
    # 2. MADE-UP WOODS: a plain yard GO, no trunk in the depth STOP, bark that gives none STOP and said so; a place 8 in off found by the slide and not without
    A, B, C = _woods(2), _woods(2, trunks=False), _woods(2, bare=14); assert rule(*votes(A))[0] == "GO" and votes(A)[0] > .8 and rule(*votes(B))[0] == "STOP" and rule(*votes(C))[0] == "STOP", (votes(A), votes(B), votes(C))
    assert np.argmax(why(B)) == 1 and np.argmax(why(C)) == 0, (why(B), why(C))
    rng = np.random.default_rng(1); OB = np.array([[0, 11, .4, 99]]) * FT; G = [look(c, R, LENS, *PIC, g) for c, R, g in _shots(rng, OB)]; u = OB[0, :2] + [8 * IN, 0]; L, _ = near(G, u, 0.); assert ask(L, u)["shown"] and not ask(L, u, slide=False)["shown"]
    # A LAYING 2.5 FT OUT is told from a depth with no trunk in it: asked 2 ft off, the one is shown and the other is not
    T = np.array([[7. * i - 21, 9 + 4 * (i % 2)] for i in range(7)]) * FT; OB = np.c_[T, np.full((7, 2), [.35 * FT, 30])]; F, N = ([o for o in asked([look(c + [2.5 * FT, 0, 0], R, LENS, *PIC, g) for c, R, g in _shots(np.random.default_rng(4), ob, step=.35)], T, T, lambda u: 0., (1, 3, 5)) if o.get("shown") is False] for ob in (OB, OB[:0]))
    assert len(F) == 3 and np.mean([o["aside"] for o in F]) > .6 and len(N) == 3 and not any(o["aside"] for o in N), [(o["thing"], o["aside"]) for o in F + N]
    # 3. A WALL BETWEEN TWO WINDOWS IS NO TRUNK (glass gives no depth); a trunk behind a shrub's whole height is hidden, not unseen
    G = [look(c, R, LENS, *PIC, g) for c, R, g in _shots(rng, OB[:0], wall=True)]; P = np.array([[5. * i, 14] for i in range(-4, 5)]) * FT; W = asked(G, P, P, lambda u: 0.); w = [o for o in W if "why_not" not in o]; assert len(w) >= 6 and not any(o["shown"] for o in w), [o.get("shown") for o in W]
    G = [look(c, R, LENS, *PIC, g) for c, R, g in _shots(rng, np.array([[0, 16, .4, 99], [0, 9, 5, 99]]) * FT)]; h = asked(G, np.array([[0, 16.]]) * FT, np.zeros((1, 2)), lambda u: 0.)[0]; assert h["hidden"] >= 5 and h["why_not"], h
    say(f"  a plain yard {line(A)}; no trunk in the depth {line(B)}; bark with no depth {line(C)}; a wall between windows: none shown of {len(w)}; laid 2.5 ft out, {sum(o['aside'] for o in F)} of {len(F)} not shown are shown 2 ft off, with no trunk {sum(o['aside'] for o in N)} of {len(N)} ({time.time() - t0:.0f} s)")
    # 4. FILES AS THE STORE LEAVES THEM: two walks laid on the map (a turn, a size, a height each), the clean twin and its tie, a tapped walk in its own frame
    with tempfile.TemporaryDirectory() as D:
        rng = np.random.default_rng(10); OB = np.r_[[[4 * i - 26, 9 + 5 * (i % 2), rng.uniform(.2, .55), 99] for i in range(14)], _yard(rng, 0, 6) / FT + [0, 12, 0, 0]] * FT; up = 200.; lift = lambda S: [(c + [0, 0, up], R, g) for c, R, g in S]  # noqa: E731
        (w1, _), (w2, _) = (_files(f"{D}/{n}", lift(_shots(rng, OB, step=.35)), th, sh, si, ri, up) for n, th, sh, si, ri in ((11, 1.1, (3., -7.), 1.02, 201.3), (12, -2.2, (-20., 4.), .97, 198.8))); w3, at = _files(f"{D}/13", lift(_shots(rng, OB, step=.35)), .7, (5., 5.), 1., 201., up, laid=False)
        taps = [at([*(p[:2] - [0, p[2]]), up + 1.2]).tolist() for p in OB[8:14]]; json.dump(dict(v=1, trunks=taps), open(f"{w3[0]}/owner-trunks.json", "w"))
        T = _twin(D, OB, rng, up)
        go = lambda *a: (lambda o: (main(["run", f"{D}/o.json", *a]), json.load(open(f"{D}/o.json")))[1])(0); two = ("--walk", *w1, "--walk", *w2, "--twin", f"{D}/clean.npz", f"{D}/twin-map.json")  # noqa: E731
        J = go(*two, "--tapped", *w3); by = {k: votes([o for o in J["asked"] if o["lot"] == k]) for k in ("twin", "tapped")}; assert J["word"] == "GO" and by["twin"][0] > .7 and by["tapped"][0] > .7 and by["twin"][2] == 7 and by["tapped"][2] >= 5, (J["word"], by)
        g = [o["at"] for o in J["asked"] if o["lot"] == "twin" and o["walk"] == "11"]; assert np.hypot(*(np.array(g) - T[:7]).T).max() < .02, "the twin's uprights are not put where they stand"
        # the same taps read inside out show nothing; walks whose grids are not in their pictures' frame, or could not be put back, are VOID and no STOP; the proof walk is refused
        json.dump(dict(v=1, trunks=[[x, y, -z] for x, y, z in taps]), open(f"{w3[0]}/owner-trunks.json", "w")); J = go("--tapped", *w3); assert J["shown"] < .4 or J["things"] < 3, J["shown"]
        K = json.load(open(f"{w3[2]}/keys-0000.json")); json.dump([k | dict(left=["rdepth"]) for k in K], open(f"{w3[2]}/keys-0000.json", "w")); assert go("--tapped", *w3)["word"] == "VOID" and go("--tapped", w3[0], w3[0], w3[0])["word"] == "VOID" and go("--tapped", w3[0], w3[0], "-")["word"] == "VOID"
        J = go(*two, "--tapped", *w3); assert J["void"] == 1 and J["word"] == "GO" and J["things"] == 7, (J["word"], J["things"])
        try:
            go("--tapped", f"{D}/raw-{PROOF}", D, "-"); raise AssertionError("the proof walk was read")
        except SystemExit:
            pass
    say(f"trunk_probe: ok ({time.time() - t0:.0f} s)")


def main(a):
    import argparse
    if a[:1] == ["--selftest"]:
        return selftest("table" in a)
    p = argparse.ArgumentParser(prog="trunk_probe.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("--walk", nargs=3, action="append", default=[]); p.add_argument("--twin", nargs=2); p.add_argument("--tapped", nargs=3); o = p.parse_args(a)
    if not (o.walk or o.tapped) or (o.walk and not o.twin):
        p.error("a --walk with its --twin, or a --tapped, is wanted")
    run(o.out, o.walk, o.twin, o.tapped)


if __name__ == "__main__":
    main(sys.argv[1:])
