"""
WHAT EVERY MEASURE OF THE TUNING SHARES (core session, 2026-12-23; docs/TWIN-TUNING.md 5): which part of the lot is the lock
box, what counts as one piece of evidence, and how sure a number is. One home, so no measure has a rule of its own.

THE LOCK BOX: fold 3 of 4 (tune_clean.fold_of). `open_only(x, z)` is the mask a measure must take before it counts anything.
A PIECE OF EVIDENCE is (walk, 10 s stretch, 8 m zone), never a cell or a picture. A replay counts as the walk it replays.
HOW SURE: `sure(...)` draws stretches and zones again and again, both at once, each with its own weights (a cell's weight is
its stretch's times its zone's), so an error that all of one stretch or all of one zone shares is not taken for many. With
one walk's five stretches in two zones the answer is wide, as it should be.

    python -I scan/tools/tune_common.py --selftest
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT, IN = 3.28084, 39.3701
STRETCH_S = 10.0
LOCK_BOX = 3
REPLAY_OF = {"1797457489763": "1796674435810"}   # a replay is the same walk again: never counted as another
# (REPLAYS=<replay>:<its walk>,..: more of them for one run, from what each replay's own meta.json says (replayOf). How the two video captures' replays come in, docs/TWIN-TUNING.md 6.92)
REPLAY_OF.update(q.split(":") for q in os.environ.get("REPLAYS", "").split(",") if re.fullmatch(r"\d{13}:\d{13}", q))
CAPTURES = ("1797627607573", "1797887116146")     # the two video captures the twin was made of: two walks nobody placed but the video itself (6.92)
VP = "video-placed"                               # the name in an onref.json of the laying's kind where the video's own solve put the walk: a bench print, refused by all that lays, moves or makes a map (6.92 (4) 5)


def own_walk(walk):
    """The walk it is, or the walk it replays"""
    return REPLAY_OF.get(str(walk), str(walk))


def walks_in(walks):
    """How many walks these are: a replay beside its own walk, or two replays of one, are one"""
    return len({own_walk(w) for w in walks})


def by_the_replays_alone(walks):
    """Whether two walks or more agree here and all of them are replays of the two video captures: they share one frame's error, so that a thing is there and not where (6.92 (1), (5) 4). Such a foot is counted apart"""
    own = {own_walk(w) for w in walks}; return len(own) > 1 and own <= set(CAPTURES)


def video_placed(folder, name="onref.json"):
    """Whether the walk in this folder stands where the video's solve put it"""
    try:
        return VP in json.load(open(os.path.join(folder, name))).values()
    except (OSError, ValueError, AttributeError):
        return False


def fold(x, z):
    """-> (tile (n, 2), fold (n,)) of places in the twin's frame"""
    from tune_clean import fold_of
    return fold_of(np.asarray(x, np.float64), np.asarray(z, np.float64))


def open_only(x, z, box=""):
    """The mask of what may be counted: everything outside the lock box (or the lock box alone, box="lock box")."""
    f = fold(x, z)[1]
    return f == LOCK_BOX if box == "lock box" else f != LOCK_BOX


def units(walk, t, x, z):
    """-> (stretch code, zone code), ints, for one walk's cells. walk: its id; t seconds; x, z twin metres."""
    tile = fold(x, z)[0]
    w = int(REPLAY_OF.get(str(walk), str(walk))) % 10_000_000_000
    s = np.floor(np.asarray(t, np.float64) / STRETCH_S).astype(np.int64)
    return w * 10_000 + s, (tile[:, 0].astype(np.int64) + 5000) * 10_000 + tile[:, 1].astype(np.int64) + 5000


def quantile(v, w, q):
    """The weighted quantile(s) of v."""
    v, w = np.asarray(v, np.float64), np.asarray(w, np.float64)
    o = np.argsort(v); v, w = v[o], w[o]; c = np.cumsum(w) - 0.5 * w
    if not len(v) or c[-1] <= 0:
        return np.full(np.shape(q), np.nan)
    return np.interp(np.asarray(q, np.float64) * w.sum(), c, v)


def middle(v, w):
    return float(quantile(v, w, 0.5))


def share(v, w):
    """v a mask (or 0..1): its weighted share"""
    s = float(np.sum(w)); return float(np.sum(np.asarray(v, np.float64) * w) / s) if s > 0 else float("nan")


def sure(stat, stretch, zone, w=None, n=300, seed=1, level=0.95):
    """HOW SURE. stat(w) -> number (or a 1-D array) from the cells' weights. Stretches and zones are both drawn with
    replacement at once. -> dict(at: the number itself, lo, hi: the level's bounds, stretches, zones, thin: True when under
    8 (stretch, zone) pairs or 3 zones speak, which is "cannot say")"""
    s_, s = np.unique(np.asarray(stretch), return_inverse=True); z_, z = np.unique(np.asarray(zone), return_inverse=True)
    w = np.ones(len(s)) if w is None else np.asarray(w, np.float64)
    pairs = len(np.unique(s.astype(np.int64) * (len(z_) + 1) + z))
    at = np.asarray(stat(w), np.float64)
    out = {"at": at, "stretches": len(s_), "zones": len(z_), "pairs": pairs, "thin": bool(pairs < 8 or len(z_) < 3)}
    if len(s_) < 2 and len(z_) < 2:
        return {**out, "lo": np.full(at.shape, -np.inf), "hi": np.full(at.shape, np.inf)}
    r = np.random.default_rng(seed); got = []
    for _ in range(n):
        ws = r.multinomial(len(s_), np.full(len(s_), 1 / len(s_)))[s]; wz = r.multinomial(len(z_), np.full(len(z_), 1 / len(z_)))[z]
        ww = w * ws * wz
        if ww.sum() > 0:
            got.append(np.asarray(stat(ww), np.float64))
    got = np.array(got); a = (1 - level) / 2 * 100
    if len(got) < n // 2:
        return {**out, "lo": np.full(at.shape, -np.inf), "hi": np.full(at.shape, np.inf)}
    return {**out, "lo": np.nanpercentile(got, a, axis=0), "hi": np.nanpercentile(got, 100 - a, axis=0)}


def even(stretch, zone, area=None):
    """The weights that make each (stretch, zone) count alike whatever its number of cells (area: each cell's own size)."""
    k = np.asarray(stretch, np.int64) * 1_000_003 + np.asarray(zone, np.int64)
    a = np.ones(len(k)) if area is None else np.asarray(area, np.float64)
    _, i = np.unique(k, return_inverse=True); tot = np.bincount(i, a)
    return a / np.maximum(tot[i], 1e-12)


def said(s, unit="in", scale=IN, d=1):
    """A `sure` answer as text: "2.1 in (1.4 to 3.0; 41 stretches, 9 zones)"; THIN when it cannot say."""
    at, lo, hi = (float(np.asarray(s[k]).ravel()[0]) * scale for k in ("at", "lo", "hi"))
    return f"{at:.{d}f} {unit} ({lo:.{d}f} to {hi:.{d}f}; {s['stretches']} stretches, {s['zones']} zones{'; THIN: cannot say' if s['thin'] else ''})"


def spread_in(v, w=None, d=1):
    """50 / 80 / 95% of |v| (metres) in inches, as text"""
    v = np.abs(np.asarray(v, np.float64)); w = np.ones(len(v)) if w is None else w
    return " / ".join(f"{q * IN:.{d}f}" for q in np.atleast_1d(quantile(v, w, [0.5, 0.8, 0.95]))) + " in" if len(v) else "none"


def selftest():
    r = np.random.default_rng(3); miss = near = 0; T = 120
    for k in range(T):          # an error shared by a zone and one by a stretch: the bounds must hold the truth (0) about as often as they say
        S, Z = 40, 12; s = np.repeat(np.arange(S), 60); z = r.integers(0, Z, len(s))
        v = r.normal(0, 1, S)[s] * .5 + r.normal(0, 1, Z)[z] * .5 + r.normal(0, 1, len(s))
        a = sure(lambda w: np.sum(v * w) / w.sum(), s, z, n=120, seed=k); miss += not (a["lo"] <= 0 <= a["hi"]); near += abs(float(a["at"])) > 2 * v.std() / np.sqrt(len(v))
    assert miss <= 0.13 * T, miss          # cells taken as separate would miss far more often:
    assert near >= 0.4 * T, near
    assert abs(middle([1, 2, 3, 100], [1, 1, 1, 1]) - 2.5) < 1e-9 and abs(share([1, 0, 1, 1], [1, 1, 1, 1]) - .75) < 1e-9
    w = even([1, 1, 1, 2], [5, 5, 5, 5]); assert np.allclose(w, [1 / 3, 1 / 3, 1 / 3, 1])
    x, z = r.uniform(-60, 60, 4000), r.uniform(-60, 60, 4000); m = open_only(x, z); assert .6 < m.mean() < .9 and (open_only(x, z, "lock box") == ~m).all()
    import zlib
    t, f = fold(x[:50], z[:50]); assert all(int(f[i]) == zlib.crc32(f"tt1:{int(np.floor(x[i] / 8))}:{int(np.floor(z[i] / 8))}".encode()) % 4 for i in range(50))
    a, b = units("1797457489763", [5., 15.], [0., 20.], [0., 20.]); c, _ = units("1796674435810", [5., 15.], [0., 20.], [0., 20.]); assert (a == c).all() and b[0] != b[1]
    assert sure(lambda w: 1., [1, 1], [1, 1])["thin"]
    # a replay is no second walk; two of the captures' are two, and agreeing alone they are counted apart
    was = dict(REPLAY_OF); REPLAY_OF.update({"1798000000001": CAPTURES[0], "1798000000002": CAPTURES[1], "1798000000003": CAPTURES[0]}); A, B, C, S = "1798000000001", "1798000000002", "1798000000003", "1796674435810"
    assert walks_in([S, "1797457489763"]) == 1 and walks_in([A, C]) == 1 and walks_in([A, B]) == 2 and walks_in([A, S]) == 2
    assert by_the_replays_alone([A, B]) and not any(map(by_the_replays_alone, ([A, B, S], [A, S], [A, C], [A], [S, "1796846156385"], [])))
    REPLAY_OF.clear(); REPLAY_OF.update(was)
    print(f"tune_common: ok (bounds missed the truth {miss} times in {T}; cells taken one by one would have, {near})")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else print(__doc__)
