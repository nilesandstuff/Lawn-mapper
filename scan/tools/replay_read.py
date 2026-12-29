#!/usr/bin/env python3
"""THE TWO VIDEO CAPTURES REPLAYED THROUGH THE APP, READ BY THEIR OWN VIDEO (core session, 2026-12-29; docs/TWIN-TUNING.md 6.92, whose numbers are frozen there: none of them is a word here). The bench alone: no map and no live step reads any of it.

A replay is a walk made of a recording the video solver has placed frame by frame. So where the phone truly was is known, moment by moment, wherever that solve is a yardstick: the only two walks there are of which it is.

  replay_read.py cams <out npz> <first capture's folder> <second capture's folder>       what the solver placed of both captures, in the twin's metres. A folder: images.bin (of the solve), c2w.npy (of the locked walk's store), fps (a number, or none: 4)
  replay_read.py read <work> <walk> <cams npz> <run> [--log <json of the walk's summary> | --finished yes|no]      (3) 1 to 4: the clock, the path, the pictures. Writes <work>/replay-<walk>-<run>.json and, for tune_depth.py, <work>/walk-<walk>-<run>.npz:
                 the walk laid in the twin by the VIDEO'S camera of each picture, by tune_place.py as it is (which else lays one by its photos' answers)
  replay_read.py word <work> <walk> <run> <depth npz of tune_depth.py> [--beside <depth npz of the six walks>] [--second]      the table of (3) and its word
  replay_read.py vp <work> <run> <graph folder> <out folder> --tie <twin-map json> <walk>...       (4) 5: the graph with the replays put in it where the video has them, for the print whose run is named vp..
  replay_read.py judge <work> <run> <what task later kept> --tie <twin-map json> [--arm plain|shape] <walk> <walk>      (4) 3: a look's placing against the video's cameras, and the one word of both
  replay_read.py --selftest

THE CLOCK. A key holds `ft`, ARCore's own time of its frame, in ms. One offset lays the keys' places on the video's path; it is looked for on the first half and on the second half of the recording apart, and they must agree to 0.1 s, else VOID.
A PICTURE'S CAMERA is the video's between its two nearest frames, 0.5 s apart at most, of those THE SOLVER placed (never one carried by the app's motion). Capture 2 is no yardstick from 6:00 to 15:00, and a weak one from 15:00 to 18:00.
TAKEN FROM THE VIDEO FOR (3) 5: each picture's place and pointing, less ONE turn between the video's picture axes and the page's (found from how both turn between moments, never from where they look). The size is found and said.
THE SAME FOOTAGE made the twin and the replay. It speaks of depth and place, never of coverage; and size is never proved by it.
THE LOG: counts, feet, inches, minutes, walk ids. Nothing of where. All the files are private.
"""
import json
import math
import mmap
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_lag as TL  # noqa: E402  (first: it holds numpy to one thread a process)
import tune_place as TP  # noqa: E402
import numpy as np  # noqa: E402
import tune_common as TC  # noqa: E402

FT, IN, VP = TC.FT, TC.IN, TC.VP
# (frozen, 6.92 (3) 3; s of the recording. first: which one's solve gave the twin its metres. lasts: 4,803 frames at 4 a second, and 24.1 min)
CAPTURES = {"1797627607573": dict(first=True, lasts=4803 / 4, no=(), weak=()), "1797887116146": dict(first=False, lasts=24.1 * 60, no=((360., 900.),), weak=((900., 1080.),))}
APART, HALVES = .5, .1                          # s: between a picture's two frames; and how far the two halves' clocks may part
STRETCH, EVERY = 15., 3.05                      # s: the path's stretches; m: spots 10 ft apart
# the table of (3), each line's HOLDS and FAILS (what lies between is BETWEEN)
BARS = dict(time=(.90, .60), pictures=(600, 300), frame=(.90, .70), path=((4., 8.), (8., 16.)), ground=((.65, .08), (.50, .15)), walls=(.30, .20)); WALL_CELLS = 2000
# (4) 3
PLACED, OFF, STOP_OFF, WITHIN, SIZE, LEAST_FT = .5, 15., 36., .95, .02, 300; ROW, ROW8 = (3., 50), (8., 20)      # in; in; the share within 3 ft; ft off and ft walked in a row
GL_CV = np.diag([1., -1., -1.])
ORDER = ("HOLDS", "BETWEEN", "FAILS")


def say(s):
    print(s[:880], flush=True)


pc = lambda a, b=1: f"{100 * a / b:.0f}%" if b else "none"  # noqa: E731
three = lambda v, k=IN: " / ".join(f"{k * x:.1f}" for x in np.percentile(v, (50, 80, 95))) if len(v) else "none"  # noqa: E731


def load(f):
    try:
        return json.load(open(f))
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- the video's cameras

def images(path):
    """COLMAP's images.bin (tune_witness.py Model reads the same and its points) -> {name: (R world to camera, centre)}"""
    out = {}
    with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as b:
        n, o = struct.unpack_from("<Q", b, 0)[0], 8
        for _ in range(n):
            r = struct.unpack_from("<I4d3dI", b, o); o += 64; e = b.find(b"\0", o); name = b[o:e].decode(); o = e + 1; o += 8 + 24 * struct.unpack_from("<Q", b, o)[0]
            R = TL.of_quat(np.array([*r[2:5], r[1]])); out[name if name.startswith("new/") else os.path.basename(name)] = R, -R.T @ np.array(r[5:8])
    return out


def lay(A, B):
    """B ~ s R A + T, least squares -> s, R, T"""
    a, b = A.mean(0), B.mean(0); U, S, V = np.linalg.svd((B - b).T @ (A - a)); D = np.array([1, 1, np.sign(np.linalg.det(U @ V))]); R = (U * D) @ V; s = float(S @ D / ((A - a) ** 2).sum()); return s, R, b - s * R @ a


def cams(out, first, second, say=say):
    """Both captures' frames in the twin's metres, as tune_locate_modal.py _references puts them there: the locked walk's solve is one to one with its kept store (c2w.npy); the second capture's solve holds the old frames too, and is laid by them"""
    num = lambda n: int(re.search(r"(\d+)\.\w+$", n).group(1)); fps = lambda d: float(open(f"{d}/fps").read()) if os.path.exists(f"{d}/fps") else 4.  # noqa: E731
    A = images(f"{first}/images.bin"); names = sorted(A); M = np.load(f"{first}/c2w.npy").astype(float); C = np.array([A[n][1] for n in names])
    if len(M) != len(names):
        raise SystemExit(f"VOID: the locked walk's store holds {len(M)} frames and its solve {len(names)}: not one to one")
    s, R, T = lay(C, M[:, :3, 3]); off = np.linalg.norm(s * C @ R.T + T - M[:, :3, 3], axis=1)
    if np.median(off) > .005:
        raise SystemExit("VOID: the store's frames are not the solve's, in their order")
    z = dict(t1=np.array([(num(n) - 1) / fps(first) for n in names]), C1=M[:, :3, 3], R1=M[:, :3, :3]); say(f"The first capture: {len(names):,} frames the solver placed, within {IN * np.median(off):.2f} in of the twin's own in the middle.")
    B = images(f"{second}/images.bin"); at = dict(zip(names, M[:, :3, 3])); both = [n for n in B if not n.startswith("new/") and n in at]
    if len(both) < 100:
        raise SystemExit(f"VOID: only {len(both)} of the locked walk's frames stand in the second solve: it cannot be laid on the twin")
    X, Y = np.array([B[n][1] for n in both]), np.array([at[n] for n in both]); s, R, T = lay(X, Y); k = np.linalg.norm(s * X @ R.T + T - Y, axis=1) < .1; s, R, T = lay(X[k], Y[k]); off = np.linalg.norm(s * X @ R.T + T - Y, axis=1)
    new = sorted((n for n in B if n.startswith("new/")), key=num); C = np.array([B[n][1] for n in new]); z.update(t2=np.array([(num(n) - 1) / fps(second) for n in new]), C2=s * C @ R.T + T, R2=np.array([R @ B[n][0].T for n in new]))
    say(f"The second: {len(new):,} frames the solver placed (none carried by the app's motion), laid on the twin by {k.sum():,} of the first's, which lie within {IN * np.median(off):.2f} in in the middle."); np.savez_compressed(out, **z); return z


class Video:
    """One capture's camera, at any time of the recording: t s, C m, R camera to twin (x right, y down, z ahead)"""

    def __init__(s, z, cap):
        s.of = CAPTURES[cap]; k = "1" if s.of["first"] else "2"; t = z["t" + k]; o = np.argsort(t); s.t, s.C, s.R, s.lasts = t[o], z["C" + k][o], z["R" + k][o], s.of["lasts"]

    def at(s, t):
        """-> C, R, whether two frames of the solver's stand about it, 0.5 s apart at most"""
        t = np.atleast_1d(np.asarray(t, float)); i = np.clip(np.searchsorted(s.t, t), 1, len(s.t) - 1); a, b = s.t[i - 1], s.t[i]; f = np.clip((t - a) / (b - a), 0, 1)
        return s.C[i - 1] * (1 - f)[:, None] + s.C[i] * f[:, None], s.R[i - 1] @ TL.turn(f[:, None] * TL.unturn(np.swapaxes(s.R[i - 1], -1, -2) @ s.R[i])), (t >= s.t[0] - 1e-6) & (t <= s.t[-1] + 1e-6) & (b - a <= APART + 1e-6)

    def _in(s, t, spans):
        return np.any([(t >= a) & (t < b) for a, b in spans], 0) if spans else np.zeros(len(t), bool)

    def yard(s, t):
        """Whether the video is a yardstick then"""
        t = np.atleast_1d(np.asarray(t, float)); return s.at(t)[2] & ~s._in(t, s.of["no"])

    def weak(s, t):
        return s._in(np.atleast_1d(np.asarray(t, float)), s.of["weak"])


# ---------------------------------------------------------------- (3) 1 and 2: the clock

def clock(ft, C, V, span=(-20., 180.)):
    """The recording's second at ft 0 (ft: s from the first key's): the offset that leaves the keys' places C nearest the video's, all laid by one turn, shift and size (video_ref.py fit_walk's way, the keys being so few that they are asked of the video and not it of them).
    -> dict(at, s, R, T, off (m) a key, on) or None"""
    n = {}

    def miss(d):
        P, _, on = V.at(ft + d); on &= V.yard(ft + d); n[d] = int(on.sum())
        if n[d] < 40:
            return None
        s, R, T = lay(C[on], P[on]); r = np.linalg.norm(s * C[on] @ R.T + T - P[on], axis=1); return float(np.sqrt(np.mean(np.sort(r)[:int(.9 * len(r))] ** 2))), s, R, T, on, P
    all_ = [(d, m) for d in np.arange(span[0], span[1], .25) if (m := miss(d))]; most = max(n.values(), default=0); all_ = [q for q in all_ if n[q[0]] >= .85 * most]      # (they must lie on one another nearly as much as they can: a loop walked twice fits itself half a loop out)
    if not all_:
        return None
    d, best = min(all_, key=lambda q: q[1][0])[0], None; g = np.floor(ft / STRETCH).astype(int); g = [np.flatnonzero(g == u) for u in np.unique(g)]

    def near(d):                                            # THE FINE STEPS, the same laying 15 s at a time: laid whole, a path that wandered or jumped pulls the clock along itself to fit better (50 ms on a made-up walk, 10 or less this way)
        m = miss(d)
        if not m:
            return None
        s, on, P, r = m[1], m[4], m[5], []
        for k in g:
            k = k[on[k]]
            if len(k) >= 8:
                r.append(np.linalg.norm(rigid(s * C[k], P[k]), axis=1))
        return (float(np.sqrt(np.mean(np.sort(np.concatenate(r))[:int(.9 * sum(map(len, r)))] ** 2))), *m[1:]) if r else None
    for step, half in ((.05, .5), (.01, .08)):
        got = [(e, m) for e in d + np.arange(-half, half + 1e-9, step) if (m := near(e))]
        if not got:
            return None
        d, best = min(got, key=lambda q: q[1][0])
    _, s, R, T, on, P = best; return dict(at=float(d), s=s, R=R, T=T, on=on, off=np.where(on, np.linalg.norm(s * C @ R.T + T - P, axis=1), np.nan))


def rigid(X, Y):
    """What is left of Y once X is laid on it by one turn and one shift"""
    x, y = X - X.mean(0), Y - Y.mean(0); U, _, Vt = np.linalg.svd(y.T @ x); return y - x @ ((U * [1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt).T


def axes(Rk, Rv, t, apart=(1.5, 12.)):
    """THE ONE TURN BETWEEN THE PAGE'S CAMERA AXES AND THE VIDEO PICTURE'S: found from how each turned from one moment to another (a = K b), so that no moment's own pointing is asked and a slow wander of the phone's compass has no say -> K (v = K' of the page's axes), what is left (deg)"""
    i, j = np.triu_indices(len(t), 1); d = t[j] - t[i]; k = (d > apart[0]) & (d < apart[1]); i, j = i[k], j[k]
    a, b = TL.unturn(np.swapaxes(Rk[i], -1, -2) @ Rk[j]), TL.unturn(np.swapaxes(Rv[i], -1, -2) @ Rv[j]); n = np.linalg.norm(a, axis=1); k = (n > .15) & (n < 2.6); a, b = a[k], b[k]; w = np.ones(len(a))
    if len(a) < 30:
        return None, None
    for _ in range(8):
        U, _, Vt = np.linalg.svd((a * w[:, None]).T @ b); K = (U * [1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt; r = np.linalg.norm(a - b @ K.T, axis=1); w = 1 / (1 + (r / max(.003, 1.5 * float(np.median(r)))) ** 2)
    return K, np.degrees(r)


def keys_of(raw):
    """The pictures that hold ARCore's own time -> the keys, ft (s from the first's), their places, their turns"""
    K = [k for k in TL.read_keys(raw)[0] if isinstance(k.get("ft"), (int, float))]; K.sort(key=lambda k: k["ft"])
    return K, np.array([k["ft"] for k in K], float) / 1000 - (K[0]["ft"] / 1000 if K else 0), np.array([k["_C"] for k in K]).reshape(-1, 3), np.array([k["_R"] for k in K]).reshape(-1, 3, 3)


def capture_of(raw):
    return str((load(os.path.join(raw, "meta.json")) or {}).get("replayOf") or "")


# ---------------------------------------------------------------- (3) 4: the path, and the pictures

def apart_of(F, C, P, t):
    """(a) what is left of the path 15 s at a time, a turn and a shift each, the size of the whole kept; m, a key"""
    X = F["s"] * C @ F["R"].T + F["T"]; out = np.full(len(t), np.nan)
    for a in np.arange(t[F["on"]].min(), t[F["on"]].max(), STRETCH):
        k = np.flatnonzero(F["on"] & (t >= a) & (t < a + STRETCH))
        if len(k) >= 8:
            out[k] = np.linalg.norm(rigid(X[k], P[k]), axis=1)
    return out


def by_the_page(raw, V):
    """The same two by video_ref.py's own compare(), the track by the page's clock: what the readings of the live walk and of the old replay were made by -> dict of (n,) m, or None"""
    import video_ref as VR
    k = V.yard(V.t); tr = VR.read_track_full(raw); c = VR.compare([(1 + 4 * t, C, R) for t, C, R in zip(V.t[k], V.C[k], V.R[k])], 4., tr) if len(tr) > 100 else None
    if c is None:
        return None
    f = lambda v: v[np.isfinite(v)] / c["F"]["s"]; return dict(local=f(c["num"]["local"]), whole=f(c["num"]["res"]))  # noqa: E731


def of_the_track(raw, lasts):
    """-> the share of the recording's time the page had a path, and the steps over 6 in out of line with those about them (tune_place.py read_path's: jumps, spells lost, and steps a little out)"""
    tr, broken, soft, _ = TP.read_path(raw); d = np.diff(tr.t); return min(1., float(d[(d < 1.) & ~broken[1:]].sum()) / lasts), int(broken.sum() + (soft > 0).sum()), len(tr.t)


def pictures_of(raw, keys):
    """-> pictures; of those with a depth grid how many; whose grids stand in their picture's own frame (the page's word, `re`); of these the raw depth's; and how many names of labels lie beside"""
    has = lambda k, e: os.path.exists(os.path.join(raw, f"{k['name'].rsplit('.', 1)[0]}.{e}")); g = [k for k in keys if has(k, "rdepth") or has(k, "sdepth") or has(k, "depth")]  # noqa: E731
    return dict(all=len(keys), grids=len(g), own=sum(k.get("re") == 1 for k in g), raw=sum(k.get("re") == 1 and has(k, "rdepth") for k in g), jpg=sum(has(k, "jpg") for k in keys))


def finished(f):
    """What the page's own log says, from the walk's summary (as wrangler answers it): True, False, or None where there is none"""
    s = open(f).read(); i = min((k for k in (s.find("["), s.find("{")) if k >= 0), default=-1)
    try:
        j = json.JSONDecoder().raw_decode(s[i:])[0] if i >= 0 else None
    except ValueError:
        return None
    j = j[0] if isinstance(j, list) and j else j; r = (j.get("results") or [None])[0] if isinstance(j, dict) and "results" in j else j; s = json.loads(r["json"]) if isinstance(r, dict) and isinstance(r.get("json"), str) else r
    return any(re.match(r"replay ended: FINISHED", str(e)) for e in s.get("errors") or []) if isinstance(s, dict) else None


def read(work, walk, V_, run, end=None, say=say):
    """(3) 1 to 4 of one replay -> what is kept of it"""
    raw = os.path.join(work, f"raw-{walk}"); cap = capture_of(raw)
    if cap not in CAPTURES:
        raise SystemExit(f"{walk}: not a replay of one of the two captures: nothing is read")
    V = Video(V_, cap); keys, ft, C, Rk = keys_of(raw); every = TL.read_keys(raw)[0]; o = dict(v=1, rule="6.92", walk=str(walk), of=cap, end=end, word=None)
    say(f"REPLAY {walk} OF THE CAPTURE {cap} ({V.lasts / 60:.1f} min). THE SAME FOOTAGE as the twin it is held to: it tells of depth and place, not of coverage, and never of size.")
    o["pictures"] = p = pictures_of(raw, every); share, jumps, poses = of_the_track(raw, V.lasts); o.update(time=share, jumps=jumps, trail=len((load(os.path.join(raw, "live.json")) or {}).get("geoTrail") or []))
    say(f"  {p['all']:,} pictures ({p['jpg']:,} files here), {p['grids']:,} with a depth grid, {p['own']:,} of them in their picture's own frame, {p['raw']:,} with raw depth; {poses:,} places of the phone, over {pc(share)} of the recording's time; {jumps} steps over 6 in out of line (jumps and losses among them). Street View readings in it: {o['trail']}.")
    if len(keys) < 80:
        o["word"] = "NOT TOLD"; say(f"  NOT TOLD: {len(keys)} pictures hold ARCore's own time: no clock can be found."); return o
    # the clock, on the whole and on each half
    F = clock(ft, C, V); half = [clock(ft[k], C[k], V, (F["at"] - 5, F["at"] + 5)) for k in (ft < ft[-1] / 2, ft >= ft[-1] / 2)] if F else [None, None]
    if F is None or None in half:
        o["word"] = "NOT TOLD"; say("  THE CLOCK COULD NOT BE FOUND on both halves: too few pictures where the video is a yardstick. NOT TOLD."); return o
    d = half[1]["at"] - half[0]["at"]; o["clock"] = dict(at=F["at"], halves=[h["at"] for h in half], keys=[int(h["on"].sum()) for h in half])
    say(f"  THE CLOCK: the first picture is of {F['at']:.2f} s of the recording; by the first half alone {half[0]['at']:.2f}, by the second {half[1]['at']:.2f} ({half[0]['on'].sum():,} and {half[1]['on'].sum():,} pictures): {abs(d):.2f} s apart, asked: {HALVES}.")
    if abs(d) > HALVES + 1e-9:
        o["word"] = "VOID"; say("  VOID: the replay's clock runs or halts. Nothing more is read until that is known."); return o
    t = ft + F["at"]; P, Rv, on = V.at(t); on &= V.yard(t); K, left = axes(Rk[on], Rv[on], t[on]); a, b = apart_of(F, C, P, t), F["off"]
    if K is None:
        o["word"] = "NOT TOLD"; say("  NOT TOLD: the phone hardly turned where the video is a yardstick."); return o
    weak = on & V.weak(t); a_ = a[np.isfinite(a)]; o["path"] = [IN * float(v) for v in np.percentile(a_, (50, 80, 95))] if len(a_) else None; o["whole"] = [IN * float(v) for v in np.percentile(b[on], (50, 80, 95))]; o["size"] = F["s"]
    say(f"  ITS CAMERAS: {on.sum():,} of {len(t):,} pictures stand between two frames of the solver's where the video is a yardstick{f', {weak.sum():,} of them where it is a weak one' if V.of['weak'] else ''}. The page's axes to the video picture's: one turn, {np.degrees(np.linalg.norm(TL.unturn(quarter(K).T @ K))):.2f} deg from an even quarter, {np.median(left):.2f} deg left in the middle.")
    say(f"  THE PATH (a) {STRETCH:.0f} s at a time, a turn and a shift each: {three(a_)} in (50 / 80 / 95%). The live path of capture 1 read 1.8 / 3.7 / 6.4, the old replay 3.6 / 7.9. (b) laid once, which judges nothing: {three(b[on])}; 8.0 / 13.3 / 24.3 live, 22.5 / 47.3 / 121.8 the old replay.")
    q = by_the_page(raw, V); o["page"] = [IN * float(v) for v in np.percentile(q["local"], (50, 80, 95))] if q and len(q["local"]) else None
    if q:
        say(f"    beside, in no word: the same by the page's own clock and all its places, as those older readings were made: (a) {three(q['local'])}; (b) {three(q['whole'])}.")
    say(f"  Size: a foot of the app's is {F['s']:.4f} of the twin's, by one laying of the whole path; no proof of either.")
    # the walk laid in the twin by the video's cameras, for the depth
    R = Rv @ K.T @ GL_CV; A = [dict(name=k["name"], all=dict(c2w=np.block([[R[i], P[i][:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).ravel().tolist(), sd_m=[.012] * 3, sd_deg=[.15] * 3, points=999, frames=9, against=0.) if on[i] else None, passes=[]) for i, k in enumerate(keys)]
    f = os.path.join(work, f"walk-{walk}-{run}.npz"); z = TP.run(dict(refs=[], walks={str(walk): A}), raw, str(walk), f, lambda s: None); o["placed"] = z is not None
    if z is not None:
        say(f"  LAID IN THE TWIN BY THEM (tune_place.py): {pc(float((z['near_s'] < 3).mean()))} of its places within 3 s of such a picture; {three(z['ph_off_m'][np.isfinite(z['ph_off_m'])])} in from the path so laid; the rest is asked nothing.")
    else:
        say("  It could not be laid in the twin by them: no depth can be read.")
    o["times"] = {k["name"]: round(float(v), 3) for k, v in zip(keys, t)}; return o


def quarter(K):
    """The even quarter turn nearest it"""
    from itertools import permutations, product
    return max((np.eye(3)[list(p)] * np.array(s)[:, None] for p in permutations(range(3)) for s in product((1, -1), repeat=3)), key=lambda Q: np.trace(Q.T @ K) if np.linalg.det(Q) > 0 else -9)


# ---------------------------------------------------------------- (3) 5 and the table

def depth_of(D, walks):
    """From tune_depth.py's kept cells, of these walks together. ground: label ground, by the phone's own distance; walls: what the ray meets, by the true distance: as the two readings of 6.14 were made, and of raw cells with a confidence of 0.3 or more, as 6.92 asks -> dict, None where nothing is there"""
    import tune_depth as TD
    i = [k for k, w in enumerate(D["names"]) if str(w) in set(map(str, walks))]
    if not i:
        return None
    R = TD.Rows(D, 20); me = np.isin(D["walk"], i); raw = me & (D["src"] == TD.RAW) & (np.nan_to_num(D["conf"], nan=-1) >= .3); own, true = D["ar"] * FT, np.nan_to_num(D["true"], nan=-1) * FT
    now = me & TD.todays_value(D["src"], D["conf"], D["rconf"]); at = lambda v, m, **k: None if (s := R.share(v, m, **k)) is None else float(s["at"])  # noqa: E731
    g, met, w = R.asked & (D["group"] == 1) & (own < 6), R.core & D["told"] & (D["kind"] == TD.EARTH) & (own < 6), R.core & D["told"] & (D["kind"] == TD.WALL); near, far = w & (true >= 6) & (true < 13), w & (true >= 13) & (true < 30)
    two = lambda m: (int(m.sum()), at(D["right"], m, own=True), at(D["gross"], m, own=True))  # noqa: E731
    return dict(ground=two(raw & g), met=two(raw & met), was=two(now & g), walls=(int((raw & near).sum()), at(D["right"], raw & near)), far=(int((raw & far).sum()), at(D["right"], raw & far)), walls_was=(int((me & near & (D["src"] != TD.SMOOTH)).sum()), at(D["right"], me & near & (D["src"] != TD.SMOOTH))))


def lines(o, d):
    """The table of (3) -> [(what, its reading, HOLDS | BETWEEN | FAILS | NOT TOLD)]"""
    def up(v, bar):                                         # more is better
        return "NOT TOLD" if v is None else "HOLDS" if v >= bar[0] else "FAILS" if v < bar[1] else "BETWEEN"
    p, t, B = o["pictures"], o.get("time"), BARS; end = {True: "the log says FINISHED", False: "THE LOG DOES NOT SAY FINISHED", None: "THE LOG COULD NOT BE READ (finished=yes or finished=no says it)"}[o.get("end")]; line = up(t, B["time"]); line = {True: line, False: "BETWEEN", None: "NOT TOLD"}[o.get("end")] if line == "HOLDS" else line
    out = [(f"{end}; share of the recording's time with a path", pc(t), line), ("pictures with raw depth in their own frame", f"{p['raw']:,}", up(p["raw"], B["pictures"])), ("of its grids, in their picture's frame", pc(p["own"], p["grids"]), up(p["own"] / p["grids"] if p["grids"] else None, B["frame"]))]
    q = o.get("path"); (a, b), (c, e) = B["path"]; out.append((f"path, {STRETCH:.0f} s at a time, 50 / 80%", f"{q[0]:.1f} / {q[1]:.1f} in" if q else "-", "NOT TOLD" if not q else "HOLDS" if q[0] <= a and q[1] <= b else "BETWEEN" if q[0] <= c and q[1] <= e else "FAILS"))
    n, r, g = d["ground"] if d else (0, None, None); (a, b), (c, e) = B["ground"]; out.append(("ground within 6 ft, right; grossly wrong", f"{pc(r)}; {pc(g)} ({n:,} cells)" if r is not None else f"{n} cells", "NOT TOLD" if r is None else "FAILS" if r < c or g > e else "HOLDS" if r >= a and g <= b else "BETWEEN"))
    n, r = d["walls"] if d else (0, None); out.append(("walls at 6 to 13 ft, right", f"{pc(r) if r is not None else '-'} ({n:,} cells)", "NOT TOLD" if r is None or n < WALL_CELLS else up(r, B["walls"]))); return out


def word_of(L):
    """The worst of its lines; NOT TOLD in the wall line alone does not lower it"""
    v = [x[2] for x in L]; told = [x for x in v if x in ORDER]
    if "FAILS" in v:
        return "FAILS"
    return "NOT TOLD" if "NOT TOLD" in v[:-1] or not told else max(told, key=ORDER.index)


def word(o, D, beside=None, second=False, say=say):
    if o.get("word") == "VOID":
        say(f"STEP A, {o['walk']}: VOID, by its clock (its own lines say why)."); return "VOID"
    # (one of which no clock was found is told by the rest of its lines: cut short, it FAILS)
    d = depth_of(D, [o["walk"]]) if D is not None else None; L = lines(o, d); w = word_of(L); say(f"STEP A, DOES THE REPLAY HOLD (6.92 (3)): {o['walk']}, of {o['of']}.")
    for what, v, r in L:
        say(f"  {what}: {v}: {r}")
    if d:
        f = lambda q: f"{pc(q[1])} right, {pc(q[2])} grossly wrong ({q[0]:,})" if q[1] is not None else f"too few ({q[0]})"; h = lambda q: f"{pc(q[1])} ({q[0]:,})" if q[1] is not None else f"too few ({q[0]})"  # noqa: E731
        say(f"  beside, in no word: the ground by what the ray meets, whatever its label: {f(d['met'])}; as today's maps take their cells: {f(d['was'])}; walls at 13 to 30 ft {h(d['far'])}, at 6 to 13 with the unsure cells too {h(d['walls_was'])}. SAME FOOTAGE; and it is snow on both sides: nothing is told of the ground under it.")
        if beside is not None:
            b = depth_of(beside, [x for x in map(str, beside["names"]) if x != o["walk"]]); say("  the kept walks by the very same readings: " + (f"ground {f(b['ground'])}, by what the ray meets {f(b['met'])}, as today's maps take them {f(b['was'])}; walls at 6 to 13 ft {h(b['walls'])}, with the unsure too {h(b['walls_was'])}, at 13 to 30 {h(b['far'])}." if b else "none there."))
    say(f"  THE WORD: {w}" + (" (THE SECOND GO: the first one failed, and this one counts)" if second else "") + {"HOLDS": ": it is read on.", "BETWEEN": ": it is read on.", "FAILS": ": " + ("this capture is left, and the other goes on alone." if second else "it is replayed ONCE more, before the look, the edges or anything else of this one is read."), "NOT TOLD": ": a line other than the walls' is not told."}[w]); o.update(word=w, depth=d, second=second); return w


# ---------------------------------------------------------------- the map

def tie_of(f):
    """The twin's placing on the map (tune_tie.py) -> (3, 4), its doubt across, m"""
    J = json.load(open(f))
    if not J.get("ok") or J.get("by") != "photos":
        raise SystemExit("VOID: that tie is not one made by the walks' photos")
    return np.array(J["M"], float).reshape(4, 4)[:3], float((J.get("sd") or {}).get("shift_m") or 0)


def placed(work, walk, run, z, M, sd, V, o, every=2.):
    """(4) 5: ONE REPLAY'S PLACING BY THE VIDEO, in an onref.json of the laying's kind (eaves.laid_at takes no other), its name VP: windows as the laying has them (2 m walked each, two at each jump), each turned, shifted and raised as one. The size is the app's own (1), as is all that lies inside a window. A window with no yardstick is NOT LAID: it says none and no sd"""
    tr = TP.TL._parts(os.path.join(work, f"raw-{walk}"), "track", "bin"); a = np.concatenate([np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in tr]).astype(float); a = a[np.isfinite(a[:, :2]).all(1)]; a = a[np.argsort(a[:, 0], kind="stable")]
    odo = np.interp(z["t"], a[:, 0], a[:, 1]); k = np.isfinite(z["ph_t"]) & np.array([n in o["times"] for n in z["ph_name"].astype(str)]); pt = z["ph_t"][k]; vt = np.array([o["times"][n] for n in z["ph_name"][k].astype(str)]); q = np.argsort(pt); when = np.interp(z["t"], pt[q], vt[q])
    ok = (z["near_s"] < 3) & ~z["doubt"].astype(bool) & np.isfinite(z["C"]).all(1) & V.yard(when); part = np.cumsum(z["broken"].astype(bool)); r5 = lambda v: round(float(v), 5); W = []; last = -1e9  # noqa: E731
    Q = M[:, :3] @ z["R"]; th = np.arctan2(Q[:, 1, 0] + Q[:, 0, 2], Q[:, 0, 0] - Q[:, 1, 2]); X = z["C"] @ M[:, :3].T + M[:, 3]
    for p in np.unique(part):
        i = np.flatnonzero(part == p); u = np.floor((odo[i] - odo[i[0]]) / every).astype(int); n = np.unique(u); at = [odo[i[u == v]].mean() for v in n]; at[-1], at[0] = odo[i[-1]], odo[i[0]]
        if len(n) == 1 and odo[i[-1]] > odo[i[0]]:
            n, at = [n[0], n[0]], [odo[i[0]], odo[i[-1]]]
        for v, c in zip(n, at):
            m = i[u == v]; g = m[ok[m]]; c = last = round(max(float(c), last + .01), 3)
            if len(g) < max(1, .5 * len(m)):
                W.append(dict(c=c, M=dict(theta=0., tx=0., ty=0., s=1.), up=0., t=round(float(z["t"][m].mean()), 2), sd=None, none=True)); continue
            t_ = math.atan2(np.sin(th[g]).mean(), np.cos(th[g]).mean()); s_, c_ = math.sin(t_), math.cos(t_); x, y, h = z["cs"][g].T
            W.append(dict(c=c, M=dict(theta=r5(t_), tx=r5((X[g, 0] - c_ * x - s_ * h).mean()), ty=r5((X[g, 1] - s_ * x + c_ * h).mean()), s=1.), up=r5((X[g, 2] - y).mean()), t=round(float(z["t"][m].mean()), 2), sd=round(math.hypot(float(z["sd_m"][g].max()), sd), 4)))
    return dict(v=1, by="the walks together", name=VP, bench=NOTE, run=run, zero=0, held=True, reachM=30, windows=W, fallback=None)


NOTE = "A BENCH PRINT (docs/TWIN-TUNING.md 6.92 (4) 5): placed by the video solve of its own capture, which no walk of the app will ever have. Never for a map, a home, a record or the reference"


def vp(work, run, graph, out, tie, V_, walks, say=say):
    if not run.startswith("vp"):
        raise SystemExit("a run of the video-placed print is named vp..")
    if TC.walks_in(walks) != len(walks):
        raise SystemExit("two replays of one capture are one walk: name the one that counts")
    os.makedirs(out, exist_ok=True); M, sd = tie_of(tie); n = 0; own = [f for f in sorted(os.listdir(graph)) if re.fullmatch(r"graph-\d+\.json", f)]
    if any(TC.video_placed(graph, f) for f in own):
        raise SystemExit("that graph holds a video-placed walk already: name the one the six stand in")
    [open(os.path.join(out, f), "wb").write(open(os.path.join(graph, f), "rb").read()) for f in own]      # (the six as they are, to the byte. Not the solve's own numbers, graph.json: they are not of this)
    for w in walks:
        o = load(os.path.join(work, f"replay-{w}.json")) or {}
        if o.get("word") not in ("HOLDS", "BETWEEN"):
            raise SystemExit(f"{w}: its step A says {o.get('word') or 'nothing yet'}: it is not read on")
        if f"graph-{w}.json" in own:
            raise SystemExit(f"{w} has a place in that graph already")
        p = placed(work, w, run, TP.load(os.path.join(work, f"walk-{w}-{o['run']}.npz")), M, sd, Video(V_, o["of"]), o); json.dump(p, open(os.path.join(out, f"graph-{w}.json"), "w"), separators=(",", ":")); n += 1; on = [x for x in p["windows"] if x["sd"] is not None]
        say(f"  {w}: {len(on):,} of {len(p['windows']):,} windows placed by the video, sure to {IN * float(np.median([x['sd'] for x in on])) if on else 0:.1f} in in the middle; the rest is NOT LAID (no yardstick, or no picture near).")
    json.dump(dict(what=VP, said=NOTE, run=run, walks=list(map(str, walks))), open(os.path.join(out, "vp.json"), "w")); say(f"VIDEO-PLACED, A BENCH PRINT: {n} replays beside the {len(own)} walks of that graph. {NOTE}."); return n


# ---------------------------------------------------------------- (4) 3: the judge

def in_a_row(m):
    best = n = 0
    for x in m:
        n = n + 1 if x else 0; best = max(best, n)
    return best


def spots(raw, plan, V, o, M):
    """Every 10 ft walked, the picture nearest: where the video has it on the map, and where the placing does. -> marks of all its walking placed (bools); and of the spots the video is a yardstick for: off (m, nan where not placed), the vectors, weak"""
    import tie_plans as PL
    keys = {k["name"]: k for k in keys_of(raw)[0] if k["name"] in o["times"]}; tr = np.concatenate([np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]).astype(float); tr = tr[np.isfinite(tr[:, :5]).all(1)]; tr = tr[np.argsort(tr[:, 0], kind="stable")]
    marks = np.arange(tr[0, 1] + 1, tr[-1, 1], EVERY); i = np.clip(np.searchsorted(tr[:, 1], marks), 0, len(tr) - 1); all_ = np.isfinite(PL.put(plan, tr[i, 1], np.c_[tr[i, 2], -tr[i, 4]])).all(1); K = sorted(keys.values(), key=lambda k: k["odo"]); od = np.array([k["odo"] for k in K])
    j = np.array([int(np.abs(od - m).argmin()) for m in marks]) if len(od) else np.zeros(0, int); near = np.abs(od[j] - marks) <= EVERY / 2 if len(od) else np.zeros(len(marks), bool); t = np.array([o["times"][K[q]["name"]] for q in j]) if len(od) else np.zeros(0); y = near & V.yard(t) if len(t) else near
    n = np.flatnonzero(y); C = np.array([K[j[q]]["_C"] for q in n]).reshape(-1, 3); true = V.at(t[n])[0] @ M[:2, :3].T + M[:2, 3] if len(n) else np.zeros((0, 2)); got = PL.put(plan, od[j[n]], np.c_[C[:, 0], -C[:, 2]]) if len(n) else np.zeros((0, 2))
    e = np.full((len(marks), 2), np.nan); e[n] = got - true; at = np.full((len(marks), 2), np.nan); at[n] = true; weak = np.zeros(len(marks), bool); weak[n] = V.weak(t[n]); return dict(all=all_, yard=y, e=e, at=at, weak=weak)


def verdict(S, says, size, skip=None):
    """The table of (4) 3 on these spots (skip: spots left out of it) -> the word, its numbers"""
    y = S["yard"] & (~skip if skip is not None else True); off = np.where(y, np.linalg.norm(S["e"], axis=1), np.nan); on = y & np.isfinite(off); v = off[on]; n = int(on.sum()); r = dict(can=int(y.sum()), n=n, share=n / max(1, int(y.sum())))
    if not n:
        return "NOT TOLD", r | dict(why=["none of it can be judged"])
    mid, within, true = float(np.median(v)) * IN, float((v <= 3 / FT).mean()), float(np.percentile(v, 95)); row = [10 * in_a_row(np.nan_to_num(off) > f / FT) for f, _ in (ROW, ROW8)]; r.update(off=v, mid=mid, within=within, true=true, row=row, size=size - 1)
    stop = [s for s, k in ((f"its middle {mid:.0f} in off", mid > STOP_OFF), (f"{row[0]} ft in a row over 3 ft", row[0] >= ROW[1]), (f"{row[1]} ft in a row over 8 ft", row[1] >= ROW8[1])) if k]
    want = [s for s, k in ((f"{pc(r['share'])} of its walking that could be judged placed, asked: half", r["share"] >= PLACED), (f"{mid:.1f} in off in the middle, asked: {OFF:.0f}", mid <= OFF), (f"{pc(within)} within 3 ft, asked: 95", within >= WITHIN), (f"it says {says * FT:.1f} ft of itself and is {true * FT:.1f}", true <= says), (f"its size {100 * r['size']:+.1f}% from the app's own, asked: 2", abs(r["size"]) <= SIZE)) if not k]
    w = "STOP" if stop else "BETWEEN" if want else "GO"; r["why"] = stop or want
    if 10 * n < LEAST_FT:
        r["why"] = [f"{10 * n} ft of walking judged, asked: {LEAST_FT} (else it would be {w}{': ' + '; '.join(r['why']) if r['why'] else ''})"]; return "NOT TOLD", r
    return w, r


def judge(raw, plan, V, o, M, say=say):
    """One replay's placing against the video's cameras -> its word"""
    p = load(os.path.join(plan, "onref.json")); S = spots(raw, plan, V, o, M); s = [w["M"].get("s") or 1. for w in p["windows"] if not w.get("none")]; a = (float(p.get("worstM") or 0), float(np.median(s)) if s else 1.); w, r = verdict(S, *a); name = o["walk"]
    if r["n"]:
        k = np.isfinite(S["e"]).all(1); A, B = S["at"][k] + S["e"][k], S["at"][k]; x, y = A - A.mean(0), B - B.mean(0); th = math.atan2((x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]).sum(), (x * y).sum()); c, q = math.cos(th), math.sin(th); left = np.linalg.norm(x @ np.array([[c, q], [-q, c]]) - y, axis=1)
        say(f"  {name}: {pc(r['share'])} of the {10 * r['can']:,} ft of its walking that could be judged is placed ({pc(float(S['all'].mean()))} of all it walked); {10 * r['n']:,} ft judged, nothing taken out: {three(r['off'])} in off (50 / 80 / 95%), {pc(r['within'])} within 3 ft, {r['row'][0]} ft in a row over 3 ft at most, {r['row'][1]} over 8. With one turn and one shift taken out: {three(left)}. "
            f"It says {a[0] * FT:.1f} ft of itself, and is {r['true'] * FT:.1f}. Its size {100 * r['size']:+.1f}% from the app's own (no proof).")
    if S["weak"].any() and w != "NOT TOLD":
        w2, r2 = verdict(S, *a, skip=S["weak"]); e = np.linalg.norm(S["e"][S["weak"]], axis=1); e = e[np.isfinite(e)]; say(f"    from 15:00 to 18:00, where the video is a weak yardstick: {10 * int(S['weak'].sum())} ft, {10 * len(e)} placed, {three(e)} in off. Without them: {w2}" + (f" ({'; '.join(r2['why'])})" if r2["why"] else "") + f"; with them: {w}.")
        both = "STOP" if w2 == "STOP" else "GO" if w == w2 == "GO" else "BETWEEN"
        if w == "STOP" and both != "STOP":
            r["why"] = ["its STOP rests on the weak spots alone"]
        elif w == "GO" and both != "GO":
            r["why"] = ["it is GO only with the weak spots"]
        w = both
    say(f"  {name}: {w}" + (f": {'; '.join(r['why'])}." if r["why"] else ".")); return w


def whole(words, others):
    """The look as a whole. words: each replay's; others: {walk of the first lot: refused | placed | not told}"""
    if "STOP" in words or "placed" in others.values():
        return "STOP"
    if not others or any(v != "refused" for v in others.values()):
        return "NOT TOLD: the same look must be asked of the first lot's walks, and refuse them" if "GO" in words else "BETWEEN" if set(words) - {"NOT FOUND", "NOT TOLD"} else "NOT TOLD"
    if set(words) == {"GO"} and len(words) > 1:
        return "GO"
    if sorted(words) == ["GO", "NOT FOUND"]:
        return "GO, ON ONE OF TWO"
    return "NOT FOUND" if set(words) == {"NOT FOUND"} else "NOT TOLD" if set(words) == {"NOT TOLD"} else "BETWEEN"


def judged(work, later, V_, tie, walks, arm="plain", say=say):
    """(4) 3 and its one word, from what S12 task later kept"""
    L = load(os.path.join(later, "said.json"))
    if not L:
        raise SystemExit("VOID: that run of later kept no word of who was refused (said.json)")
    M, sd = tie_of(tie); still = set(L["stands"]); own = {TC.own_walk(w) for w in walks}
    if "bends" not in L["new"]:
        raise SystemExit("VOID: the look was asked without the word bends")
    if set(L["new"]) != {"bends", *(["shape"] if arm == "shape" else [])}:      # (shape: 6.91's own word in later)
        raise SystemExit(f"VOID: that look was asked with the words {', '.join(L['new'])}, which is not the arm {arm.upper()}")
    if len(own) != len(walks):
        raise SystemExit("VOID: two replays of one capture are one walk: name the one that counts")
    if still & set(walks) or {TC.own_walk(w) for w in still} & own:
        raise SystemExit("VOID: a replay, or its capture, stood for the look")
    say(f"THE LOOK'S PLACING OF THE REPLAYS, BY THE VIDEO'S CAMERAS (6.92 (4) 3), ARM {arm.upper()}, bent by its ties, its Street View trail HIDDEN: {TC.walks_in(still)} walks stood. The tie's own doubt {IN * sd:.1f} in. SAME FOOTAGE made the twin; no walk that stood saw any of it."); words = []
    if arm == "shape":
        say("  (The SHAPE arm counts only if 6.91's own print came out GO before these two were opened; else PLAIN counts.)")
    for w in walks:
        o = load(os.path.join(work, f"replay-{w}.json")) or {}; raw = os.path.join(work, f"raw-{w}")
        if o.get("word") not in ("HOLDS", "BETWEEN"):
            raise SystemExit(f"{w}: its step A says {o.get('word') or 'nothing yet'}: it is not read on")
        V, got, trail = Video(V_, o["of"]), {}, o.get("trail", 0)
        for way, plan in (("its trail hidden", "plan-none"), ("no trail kept", "plan-none"), ("its trail may speak", "plan-with")):
            for name, B, end in (("bent", L["bent"], "-bent"), ("stiff", L["stiff"], "")):
                if w in B.get(way, {}):
                    got[way == "its trail may speak", name] = B[way][w], os.path.join(later, plan + end, w)
        a = got.get((False, "bent"))
        if a is None or a[0] == "not told":
            words.append("NOT TOLD"); say(f"  {w}: NOT TOLD: it was not looked for with its trail hidden" + (" (time ran out)." if w in L["void"] else "."))
        elif a[0] == "refused":
            words.append("NOT FOUND"); say(f"  {w}: REFUSED WHOLE: not found, and no STOP: reach is what is wanting.")
        else:
            words.append(judge(raw, a[1], V, o, M, say))
        for (loud, name), (state, plan) in got.items():
            if (loud, name) != (False, "bent"):
                q = []; r = "refused" if state != "placed" else judge(raw, plan, V, o, M, q.append); say(f"    beside, in no word: {name}, {'with its ' + str(trail) + ' Street View readings heard' if loud else 'its trail hidden'}: {r}." + (" " + q[0].strip().split(": ", 1)[1] if q else ""))
    far = {x: v for x, v in L["bent"].get("another lot", {}).items()}; say("  THE FIRST LOT'S WALKS, asked the same: " + (f"{sum(v == 'refused' for v in far.values())} of {len(far)} refused" + (f", {sum(v == 'placed' for v in far.values())} PLACED, a STOP" if "placed" in far.values() else "") + (f", {sum(v == 'not told' for v in far.values())} not looked for in earnest" if "not told" in far.values() else "") if far else "NOT ASKED in this run") + ".")
    w = whole(words, far); say(f"THE LOOK AS A WHOLE: {w}. ({'; '.join(f'{x} {v}' for x, v in zip(walks, words))})" + (" It opens the two captures' way into the bench's laying, and nothing more." if w == "GO, ON ONE OF TWO" else "")); return w


def main():
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        import replay_read_yard as Y
        return Y.selftest()
    def take(n, flag=False):  # noqa: E306
        if n not in a:
            return None
        i = a.index(n); v = True if flag else a[i + 1]; del a[i:i + (1 if flag else 2)]; return v
    tie, arm, log, end, beside, second = take("--tie"), take("--arm") or "plain", take("--log"), take("--finished"), take("--beside"), bool(take("--second", True))
    cams_ = lambda w: TP.load(os.path.join(w, "video-cams.npz"))  # noqa: E731
    if len(a) == 4 and a[0] == "cams":
        cams(*a[1:]); return 0
    if len(a) == 5 and a[0] == "read":
        o = read(a[1], a[2], TP.load(a[3]), a[4], finished(log) if log else {"yes": True, "no": False}.get(end)); o["run"] = a[4]; json.dump(o, open(os.path.join(a[1], f"replay-{a[2]}.json"), "w")); return 0
    if len(a) == 5 and a[0] == "word":
        f = os.path.join(a[1], f"replay-{a[2]}.json"); o = json.load(open(f)); word(o, TP.load(a[4]) if os.path.exists(a[4]) else None, TP.load(beside) if beside else None, second); json.dump(o, open(f, "w")); return 0
    if len(a) > 5 and a[0] == "vp" and tie:
        vp(a[1], a[2], a[3], a[4], tie, cams_(a[1]), a[5:]); return 0
    if len(a) > 4 and a[0] == "judge" and tie and arm in ("plain", "shape"):
        judged(a[1], a[3], cams_(a[1]), tie, a[4:], arm); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
