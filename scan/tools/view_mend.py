"""A VIEW MENDED BY HAND AND LOCKED (core session, 2026-12-23).

The owner rubbed out what could be rubbed out of the second lot's filled view and then asked for one thing made up
before it is locked: "i need you to fake the top part of the pole... The little pole, that was used as one end of two
different measurements. The pole got all messed up near the top... So could you basically just copy and paste the pole
as it's visible in the lower 5 feet of it, and extend that up to the current height that the distorted pole currently
reaches (after my erases). You can do it destructively."

This works on the PAGE'S OWN FILE (reference-<made>.bin, video_ref.write_view), not on a fresh fusing: what comes out is
the very view the owner looked at, less every point they rubbed out (erased-reference-<made>.json), with the pole's top
taken out and the pole's own lower part copied up in its place. The copied points are a layer of their own that says
they are made up: a reference is a check on the AR, and nothing made up may pass for measured. The points keep the
view's middle, so the tapes (kept in the walk's frame) stay where they were.

    python -I scan/tools/view_mend.py <twin dir> <from made> <new made> [words]

    look            say what is found and write nothing
    pole=<k>        which of the places found (as numbered in the look); without it, the only thin upright, or the shortest
    top=<ft>        how high the pole is to reach above the ground at its foot; without it, as high as its points go on
    from=<ft> to=<ft>   the part that is copied is below `to` (5) and never below `from` (1: the ground's clutter)
    reach=<in>      how far from the pole's line the messed-up top is taken out (12)
    lock            the layers another walk added are named locked

Prints counts, heights and distances only: no place is printed (the log is public), and never a tape's note.
"""
import gzip
import json
import math
import os
import struct
import sys
import datetime

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT, IN = 3.28084, 39.3701
MADE_UP = "The pole's top, copied up from its own lower part (made up at the owner's word, not measured)"


def read_view(path):
    """The page's file: (header, [layer dicts], pos (n,3) int16 cm from the middle, col (n,4) uint8)."""
    b = gzip.open(path, "rb").read()
    if b[:4] != b"RFV1":
        raise ValueError("not a reference file")
    hl = struct.unpack("<I", b[4:8])[0]
    hdr = json.loads(b[8:8 + hl].decode())
    up4 = lambda n: n + ((4 - n % 4) % 4)
    n = int(hdr["n"])
    o = up4(8 + hl)
    pos = np.frombuffer(b, "<i2", n * 3, o).reshape(-1, 3).copy()
    o = up4(o + n * 6)
    col = np.frombuffer(b, np.uint8, n * 4, o).reshape(-1, 4).copy()
    return hdr, [dict(l) for l in hdr["layers"]], pos, col


def write_view(path, hdr, layers, pos, col):
    """The same file written back: the middle is kept as it is, so nothing moves."""
    assert len(pos) == len(col) == sum(l["n"] for l in layers)
    h = dict(hdr, layers=layers, n=int(len(pos)))
    hb = json.dumps(h).encode()
    pad = lambda x: x + b"\0" * ((4 - len(x) % 4) % 4)
    body = pad(b"RFV1" + struct.pack("<I", len(hb)) + hb) + pad(np.ascontiguousarray(pos, "<i2").tobytes()) + pad(np.ascontiguousarray(col, np.uint8).tobytes())
    with gzip.open(path, "wb", compresslevel=6) as f:
        f.write(body)
    return h


def layer_of(layers):
    """Each point's layer, by number."""
    return np.repeat(np.arange(len(layers)), [l["n"] for l in layers])


def shown(l):
    """What the page shows when it opens, of the video's layers (reference-view.js)."""
    return l["kind"] == "ref" and not ("taken out" in l["name"] or "matched points" in l["name"])


def key_of(c):
    c = np.asarray(c, np.int64) + 32768
    return (c[:, 0] << 34) | (c[:, 1] << 17) | c[:, 2]


def rubbed(pos, lay, layers, E_cm, mid_cm):
    """Which points are among those the owner rubbed out (E_cm: whole cm in the walk's frame). The paths are never
    rubbed out."""
    if not len(E_cm):
        return np.zeros(len(pos), bool)
    e = np.asarray(E_cm, np.int64) - np.asarray(mid_cm, np.int64)
    e = e[(np.abs(e) < 32767).all(1)]
    kind_ok = np.array([l["kind"] != "path" for l in layers])[lay]
    return np.isin(key_of(pos), np.unique(key_of(e))) & kind_ok


def tape_ends(tapes):
    """The ends of the tapes kept in the walk's frame: (ends (m,3) metres, which tape each is of)."""
    E, T = [], []
    for i, t in enumerate(tapes):
        if t.get("w") == 1 and t.get("a") and t.get("b"):
            E += [t["a"], t["b"]]
            T += [i, i]
    return np.array(E, np.float64).reshape(-1, 3), np.array(T, int)


def places(E, T, near=0.35):
    """Ends that stand at one place across the ground (within `near`, whatever their heights): [(ends' rows, tapes)]
    for every place that two tapes or more end at."""
    n = len(E)
    g = list(range(n))

    def root(i):
        while g[i] != i:
            g[i] = g[g[i]]
            i = g[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            if math.hypot(E[i, 0] - E[j, 0], E[i, 2] - E[j, 2]) <= near:
                g[root(i)] = root(j)
    out = {}
    for i in range(n):
        out.setdefault(root(i), []).append(i)
    return [(np.array(r), sorted(set(T[r].tolist()))) for r in out.values() if len(set(T[r].tolist())) >= 2]


def radial(P, c, d):
    """Each point's distance from the line through c along d, and its place along it."""
    v = P - c
    s = v @ d
    return np.linalg.norm(v - s[:, None] * d, axis=1), s


def pole_at(P, ends, lo=1.0, hi=5.0):
    """The upright at a place: P the points round it (m, y up), ends the taps there. Returns a dict: ground (the
    height of the ground at its foot), c and d (a point on the pole's line at the ground's height, and its direction,
    up), n, lean (deg), r50 and r90 (how far its points stand off the line, m), cover (how much of lo..hi ft it fills),
    thin (whether this is a thin upright)."""
    c2 = ends[:, [0, 2]].mean(0)
    h = np.hypot(P[:, 0] - c2[0], P[:, 2] - c2[1])
    ring = P[(h > 0.3) & (h < 1.0) & (P[:, 1] < ends[:, 1].min() + 0.3)]
    col = P[h < 0.2]
    if len(ring) >= 30:
        g = float(np.percentile(ring[:, 1], 20))
    elif len(col):
        g = float(col[:, 1].min())
    else:
        return None
    # the pole is the densest upright clump within a foot of the taps: where most points of lo..hi ft stand, seen from
    # above in 1 in squares (a tap is on the pole's skin, and other things may stand beside it)
    upP = P[:, 1] - g
    band = (upP >= lo / FT) & (upP <= hi / FT)
    B = P[band & (h < 0.3048)]
    d = np.array([0.0, 1.0, 0.0])
    if len(B) < 20:
        return dict(ground=g, c=np.array([c2[0], g, c2[1]]), d=d, n=int(len(B)), lean=0.0, r50=float("nan"), r90=float("nan"), cover=0.0, thin=False)
    cell = 0.0254
    ij = np.floor((B[:, [0, 2]] - c2) / cell).astype(int) + 13
    H = np.zeros((27, 27))
    np.add.at(H, (ij[:, 0].clip(0, 26), ij[:, 1].clip(0, 26)), 1.0)
    Hs = sum(np.roll(np.roll(H, a_, 0), b_, 1) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1))
    pk = np.unravel_index(int(Hs.argmax()), Hs.shape)
    p0 = c2 + (np.array(pk) - 13 + 0.5) * cell
    c = np.array([p0[0], g, p0[1]])
    lim = 0.0762
    for it in range(3):
        r, s = radial(P, c, d)
        keep = band & (r <= lim)
        if keep.sum() < 20:
            break
        Q = P[keep]
        m = Q.mean(0)
        w = np.linalg.svd(Q - m, full_matrices=False)[2][0]
        w = w if w[1] > 0 else -w
        if w[1] < 0.9:                                  # not an upright at all: keep the plumb line through the clump
            c = np.array([m[0], g, m[2]])
            break
        d = w
        c = m + d * ((g - m[1]) / d[1])
        lim = float(min(0.1016, max(0.0508, 2.5 * np.median(radial(Q, c, d)[0]))))
    r, s = radial(P, c, d)
    up = (P[:, 1] - g)
    keep = (up >= lo / FT) & (up <= hi / FT) & (r <= 0.15)
    rr = r[keep]
    slices = np.unique(np.floor(up[keep] * FT * 2).astype(int))
    cover = len(slices) / max(1, int(round((hi - lo) * 2)))
    r90 = float(np.percentile(rr, 90)) if len(rr) else float("nan")
    return dict(ground=g, c=c, d=d, n=int(keep.sum()), lean=float(np.degrees(np.arccos(min(1.0, d[1])))), r50=float(np.median(rr)) if len(rr) else float("nan"),
                r90=r90, cover=float(cover), thin=bool(len(rr) >= 40 and r90 < 0.10 and cover >= 0.7))


def profile(P, pole, top_ft=30.0):
    """Half a foot at a time up the pole's line: [(ft, n within 6 in, within 12 in, within 24 in, the middle distance
    off the line of those within 12 in (in), how far their middle stands off the line (in))]."""
    r, s = radial(P, pole["c"], pole["d"])
    up = (P[:, 1] - pole["ground"]) * FT
    rows = []
    for k in range(int(top_ft * 2)):
        m = (up >= k / 2) & (up < (k + 1) / 2)
        a, b, c = m & (r <= 0.1524), m & (r <= 0.3048), m & (r <= 0.6096)
        if b.any():
            ax = pole["c"] + pole["d"] * (((k + 0.5) / 2 / FT) / pole["d"][1])
            off = float(np.linalg.norm((P[b].mean(0) - ax)[[0, 2]])) * IN
            rows.append((k / 2, int(a.sum()), int(b.sum()), int(c.sum()), float(np.median(r[b])) * IN, off))
        else:
            rows.append((k / 2, 0, 0, int(c.sum()), float("nan"), float("nan")))
    return rows


def plumb(P, grp, pole, top_ft=30.0):
    """Half a foot at a time against the PLUMB line through the pole's foot (so a lean or a bend shows as it is), the
    points of each group apart (grp: 0 the locked layers, 1 what another walk added): [(ft, [(n within a foot, its
    middle's offset along the frame's two level axes (in), its spread about that middle (in)) for each group])]."""
    c = pole["c"]
    h = np.hypot(P[:, 0] - c[0], P[:, 2] - c[2])
    up = (P[:, 1] - pole["ground"]) * FT
    rows = []
    for k in range(int(top_ft * 2)):
        m = (up >= k / 2) & (up < (k + 1) / 2) & (h <= 0.3048)
        row = []
        for g_ in (0, 1):
            Q = P[m & (grp == g_)]
            if len(Q):
                mid = Q[:, [0, 2]].mean(0)
                row.append((len(Q), (mid[0] - c[0]) * IN, (mid[1] - c[2]) * IN, float(np.sqrt(((Q[:, [0, 2]] - mid) ** 2).sum(1).mean())) * IN))
            else:
                row.append((0, 0.0, 0.0, 0.0))
        rows.append((k / 2, row))
    return rows


def top_of(rows, hi=5.0, gap=1.0, least=3):
    """How high the pole's points go on from `hi` ft: the top of the last half-foot holding `least` points within a
    foot of the line, with no stretch emptier than `gap` ft below it."""
    top, empty = hi, 0.0
    for ft, a, b, c, r, off in rows:
        if ft < hi:
            continue
        if b >= least:
            top, empty = ft + 0.5, 0.0
        else:
            empty += 0.5
            if empty > gap:
                break
    return top


def mend_pole(pos, col, lay, layers, mid, pole, top_ft, lo=1.0, hi=5.0, reach_in=12.0):
    """The pole's top taken out and its lower part copied up. pos/col/lay: the view's points (cm from mid). Returns
    (pos, col, lay, layers, said): the points left, with the copies as one more layer before the first that is not
    the video's."""
    P = pos.astype(np.float64) / 100.0 + np.asarray(mid)
    ref = np.array([l["kind"] == "ref" for l in layers])[lay]
    see = np.array([shown(l) for l in layers])[lay]
    r, s = radial(P, pole["c"], pole["d"])
    up = (P[:, 1] - pole["ground"]) * FT
    out = ref & (up > hi) & (up <= top_ft + 0.5) & (r <= reach_in / IN)
    E = top_ft - hi
    if E <= 0.05:
        return pos, col, lay, layers, dict(removed=0, copied=0, step=0.0, copies=0, by_layer={})
    n = max(1, int(math.ceil(E / (hi - lo) - 1e-9)))
    step = E / n
    rp = float(min(0.1524, max(0.0508, 3 * pole["r50"]))) if np.isfinite(pole["r50"]) else 0.1
    src = see & (up > hi - step) & (up <= hi) & (r <= rp)
    S, Sc = P[src], col[src]
    add_p, add_c = [], []
    for k in range(1, n + 1):
        add_p.append(S + pole["d"] * ((k * step / FT) / pole["d"][1]))
        add_c.append(Sc)
    A = np.concatenate(add_p) if add_p else np.zeros((0, 3))
    Ac = np.concatenate(add_c) if add_c else np.zeros((0, 4), np.uint8)
    Ac = Ac.copy()
    Ac[:, 3] = 0
    Ai = np.round((A - np.asarray(mid)) * 100)
    ok = (np.abs(Ai) < 32767).all(1)
    Ai, Ac = Ai[ok].astype("<i2"), Ac[ok]
    by = {layers[i]["name"]: int((out & (lay == i)).sum()) for i in range(len(layers)) if (out & (lay == i)).any()}
    keep = ~out
    at = next((i for i, l in enumerate(layers) if l["kind"] != "ref"), len(layers))       # before the app's layers and the paths
    new_layers, parts_p, parts_c = [], [], []
    for i, l in enumerate(layers):
        if i == at:
            new_layers.append({"name": MADE_UP, "kind": "ref", "say": "", "n": int(len(Ai))})
            parts_p.append(Ai)
            parts_c.append(Ac)
        m = keep & (lay == i)
        new_layers.append(dict(l, n=int(m.sum())))
        parts_p.append(pos[m])
        parts_c.append(col[m])
    if at == len(layers):
        new_layers.append({"name": MADE_UP, "kind": "ref", "say": "", "n": int(len(Ai))})
        parts_p.append(Ai)
        parts_c.append(Ac)
    pos2, col2 = np.concatenate(parts_p), np.concatenate(parts_c)
    return pos2, col2, layer_of(new_layers), new_layers, dict(removed=int(out.sum()), copied=int(len(Ai)), step=step, copies=n, by_layer=by, source=int(src.sum()), rp=rp)


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        print(__doc__)
        return 2
    twin, frm, name = a[0], a[1], a[2]
    words = a[3:]
    num = lambda k, dflt: next((float(w.split("=", 1)[1]) for w in words if w.startswith(k + "=")), dflt)
    look, lock = "look" in words, "lock" in words
    lo, hi, reach = num("from", 1.0), num("to", 5.0), num("reach", 12.0)
    hdr, layers, pos, col = read_view(os.path.join(twin, f"reference-{frm}.bin"))
    mid = np.array(hdr.get("middle") or [0, 0, 0], np.float64)
    mid_cm = np.round(mid * 100).astype(np.int64)
    lay = layer_of(layers)
    print(f"THE VIEW {frm}: {len(pos):,} points in {len(layers)} layers.")
    # what the owner rubbed out, left out for good
    ep = os.path.join(twin, f"erased-reference-{frm}.json")
    if os.path.exists(ep):
        from video_ref import erased_cm
        E = np.frombuffer(erased_cm(json.load(open(ep))), "<i4").reshape(-1, 3)
        gone = rubbed(pos, lay, layers, E, mid_cm)
        print(f"  RUBBED OUT BY THE OWNER: {len(E):,} points kept in the file; found in the view and left out for good: {int(gone.sum()):,}. By layer: "
              + "; ".join(f"{l['name'][:60]} {int((gone & (lay == i)).sum()):,} of {l['n']:,}" for i, l in enumerate(layers) if (gone & (lay == i)).any()) + ".")
        pos, col, lay = pos[~gone], col[~gone], lay[~gone]
        layers = [dict(l, n=int((lay == i).sum())) for i, l in enumerate(layers)]
    else:
        print("  Nothing was rubbed out of this view.")
    # the places two tapes end at
    tapes = (json.load(open(os.path.join(twin, "tapes.json"))).get("tapes") or []) if os.path.exists(os.path.join(twin, "tapes.json")) else []
    E3, T = tape_ends(tapes)
    pl = places(E3, T) if len(E3) else []
    print(f"  THE TAPES: {len(tapes)} kept, {len(E3) // 2} in the walk's frame; places two tapes or more end at: {len(pl)}.")
    P = pos.astype(np.float64) / 100.0 + mid
    see = np.array([shown(l) for l in layers])[lay]
    found = []
    for k, (rows_, tp) in enumerate(pl, 1):
        e = E3[rows_]
        c2 = e[:, [0, 2]].mean(0)
        near = see & (np.hypot(P[:, 0] - c2[0], P[:, 2] - c2[1]) < 1.0) & (P[:, 1] > e[:, 1].min() - 3.0) & (P[:, 1] < e[:, 1].max() + 10.0)
        Q = P[near]
        po = pole_at(Q, e, lo, hi) if len(Q) else None
        if po is None:
            print(f"  place {k}: {len(tp)} tapes end here; no points round it.")
            continue
        prof = profile(Q, po)
        top = top_of(prof, hi)
        taps = ", ".join(f"{(y - po['ground']) * FT:.1f}" for y in sorted(e[:, 1]))
        print(f"  place {k}: {len(tp)} tapes end here, tapped {taps} ft up. Between {lo:g} and {hi:g} ft: {po['n']:,} points within 6 in of an upright line leaning {po['lean']:.1f} deg, "
              f"half within {po['r50'] * IN:.1f} in of it and 90% within {po['r90'] * IN:.1f} in, filling {100 * po['cover']:.0f}% of that height: "
              f"{'A THIN UPRIGHT (a pole)' if po['thin'] else 'not a thin upright'}. Its points go on to {top:.1f} ft.")
        print("    ft up: points within 6 in / 12 in / 24 in of the line; the middle distance off it; how far their middle stands off it")
        last = max((i for i, r_ in enumerate(prof) if r_[3]), default=0)
        for ft, n6, n12, n24, r_, off in prof[:min(len(prof), last + 1)]:
            print(f"    {ft:4.1f}: {n6:5d} / {n12:5d} / {n24:5d}" + (f"; {r_:4.1f} in; {off:4.1f} in" if n12 else ""))
        grp = np.array([0 if "locked" in l["name"] and "not locked" not in l["name"] else 1 for l in layers])[lay][near]
        tapoff = np.hypot(e[:, 0] - po["c"][0], e[:, 2] - po["c"][2]) * IN
        print(f"    (The taps stand {', '.join(f'{x:.1f}' for x in tapoff)} in from the clump's middle across the ground.)")
        print("    AGAINST A PLUMB LINE through the clump's foot, points within a foot of it. ft up: the locked layers (n; their middle's offset, two level axes, in; spread in) | added by the other walk (the same)")
        pr = plumb(Q, grp, po)
        lastp = max((i for i, r_ in enumerate(pr) if r_[1][0][0] or r_[1][1][0]), default=0)
        for ft, (L_, A_) in pr[:lastp + 1]:
            f_ = lambda t: f"{t[0]:5d}; {t[1]:+5.1f}, {t[2]:+5.1f}; {t[3]:4.1f}" if t[0] else "    0"
            print(f"    {ft:4.1f}: {f_(L_)} | {f_(A_)}")
        found.append((k, po, top, near))
    which = int(num("pole", 0))
    thin = [f for f in found if f[1]["thin"]]
    pick = next((f for f in found if f[0] == which), None) if which else (min(thin, key=lambda f: f[2]) if thin else None)
    if pick is None:
        print("  NO POLE CHOSEN: none of the places is a thin upright (say which with pole=<k>). Nothing written.")
        return 0 if look else 1
    k, po, top, near = pick
    top = num("top", top)
    print(f"  THE POLE: place {k}; to reach {top:.1f} ft; the part copied lies below {hi:g} ft and not below {lo:g} ft; taken out within {reach:g} in of its line above {hi:g} ft.")
    if look:
        print("  (A look only: nothing written.)")
        return 0
    pos, col, lay, layers, said = mend_pole(pos, col, lay, layers, mid, po, top, lo, hi, reach)
    print(f"  MENDED: taken out {said['removed']:,} points above {hi:g} ft (" + "; ".join(f"{n_[:60]} {c_:,}" for n_, c_ in said["by_layer"].items()) + f"); copied up {said['copied']:,} points, "
          f"{said.get('source', 0):,} from the {said['step']:.2f} ft below {hi:g} ft (within {said.get('rp', 0) * IN:.1f} in of the line), {said['copies']} time{'s' if said['copies'] != 1 else ''} over.")
    if lock:
        for l in layers:
            l["name"] = l["name"].replace("(not locked)", f"(locked with the view {name})")
    out = os.path.join(twin, "..", "out")
    os.makedirs(out, exist_ok=True)
    hdr2 = dict(hdr, made=name, at=datetime.datetime.utcnow().isoformat() + "Z", madeFrom=frm)
    h = write_view(os.path.join(out, f"reference-{name}.bin"), hdr2, layers, pos, col)
    json.dump({"walk": hdr.get("walk"), "made": name, "numbers": hdr.get("numbers"), "layers": h["layers"], "middle": h["middle"]}, open(os.path.join(out, f"reference-{name}.json"), "w"))
    print(f"  FOR THE PAGE: reference-{name}.bin, {os.path.getsize(os.path.join(out, f'reference-{name}.bin')) / 1e6:.1f} MB, " + "; ".join(f"{l['name'][:70]} {l['n']:,}" for l in h["layers"]) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
