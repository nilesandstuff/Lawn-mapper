#!/usr/bin/env python3
"""
THE MADE-UP YARD OF THE STUDY WORDS deck-under AND deck-under-cells (docs/TWIN-TUNING.md 6.104): a house front with, before it, a deck 2 ft up under a ceiling that is not there, its floor plane drawn 3 ft past its boards over the lawn, a low wall beside it; a covered porch's deck with a real roof and posts; a deck under a real eave 2 ft deep, half of it named a roof by the labeller and half a wall; an eave named a FLOOR over bare ground;
and a room whose floor and ceiling are seen through a glass door. Drawn by square_looks_yard.py, put through surfaces.py whole, with a lidar and without.
  python -I scan/tools/deck_under_yard.py           the words off and on, and the rule of the looks over the boards by hand (a minute)
  BESIDE=<another commit's scan/tools/surfaces.py>  and that one's files and log against this one's with the words off, to the byte
"""
import base64
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import roof_open_yard as RO  # noqa: E402
import square_looks_yard as YD  # noqa: E402
import tune_tops as TT  # noqa: E402

FT, B, sheet = YD.FT, YD.BUILT, RO.sheet
OPEN, PORCH, EAVE, WALL, PAST, ROOM, SOFFIT = (0, 6, -4, 0), (8, 14, -4, 0), (16, 22, -2, 0), (0, 3, -5, -4), (0, 6, -8, -5), (23, 29, 0, 6), (23, 29, -2, 0)      # e, e, n, n, ft
UP = 2.                                                        # the boards, ft over the ground
FILES = ("surfaces-map.json", "mapcloud.bin", "square-tops.npz")


def rule(say):
    """D3's rule, by hand: from a foot over the boards to a foot under the ceiling"""
    n = 40; thr, end = np.zeros((n, TT.NB), int), np.zeros((n, TT.NB), int); u, low = np.full(n, 8 * FT), np.full(n, 3.); end[:, 2] = 99; thr[:, 3:7] = 5
    assert TT.looks_under(u, thr, end, low) == (40, 40, 200, 0, "HOLDS"), "what ends on the boards is not asked"; end[:11, 3] = 5; assert TT.looks_under(u, thr, end, low)[1::3] == (29, "FAILS"); end[10, 3] = 4; assert TT.looks_under(u, thr, end, low)[1::3] == (30, "HOLDS"); end[:, 7] = 99; assert TT.looks_under(u, thr, end, low)[4] == "HOLDS", "nor the foot under the ceiling"
    assert TT.looks_under(u, thr, end)[4] == "FAILS", "without `low` from 1 ft up, as 6.102 asks it"; say("  the looks over the boards: the foot over them and the foot under the ceiling not asked; as written on both sides of its number")


def yard(d, yk):
    r = lambda q, a, z: (*q, a, z, B)  # noqa: E731
    G = YD.shoot(12, [(0, 23, 0, 16, 0, 18, B), (29, 30, 0, 16, 0, 18, B), (23, 29, 6, 16, 0, 18, B), (23, 29, 0, 6, 8.5, 18, B), r(ROOM, 0, UP), r(OPEN, UP - .4, UP), r(PORCH, UP - .4, UP), (16, 22, -4, 0, UP - .4, UP, B), (0, 3, -4.8, -4.2, 0, 5., B), r(PORCH, 8.5, 9.2), r(EAVE, 8, 8.7), r(SOFFIT, 8, 8.7), (8.1, 8.8, -3.9, -3.2, 0, 8.5, B), (13.2, 13.9, -3.9, -3.2, 0, 8.5, B)], walks=4, photos=60, apart=1, east=(-2, 32), off=(6, 11), pitch=(-38, 18), scale=.01, bump=.01)
    flat = lambda k, q, z: (k, [(q[0], q[2], z), (q[1], q[2], z), (q[1], q[3], z), (q[0], q[3], z)])  # noqa: E731
    for q, w in enumerate(G):
        YD.files(f"{d}/w{q}", w, [flat(0, (0, 6, -8, 0), UP), flat(1, (0, 6, -8, 0), 8.5), flat(1, PORCH, 8.5), flat(1, EAVE, 8.), flat(1, SOFFIT, 8.), flat(1, ROOM, 8.5)] if q < 2 else [], yk)
        for i, k in enumerate(w["ask"]):      # (files() names all that is built a wall: here what lies flat at the boards' height is named a floor, not the low wall's face, the porch's and the room's ceiling and half the eave's a roof; the other half of the eave's is left a wall)
            f = f"{d}/w{q}/key-{i:04d}.ade"; a = np.fromfile(f, np.uint8); P = k["V"][:3, 3] + k["r"].reshape(-1, 1) * (YD.RAYS @ k["V"][:3, :3].T); e, n, z = P[:, 0] / FT, P[:, 1] / FT, P[:, 2] / FT - w["zero"]; b = a[4:] == 8; a[4:][b & (np.abs(z - UP) < .5) & ~((e < 3.3) & (n < -4))] = 9; a[4:][b & (z > 7.6) & (z < 9.4) & ((n < -.4) & (e < 19) | (n > .5) & (n < 5.5) & (e > 23.5) & (e < 28.5))] = 10; a[4:][b & (z > 7.6) & (z < 9.4) & (n < -.1) & (e > 22.8)] = 9; a.tofile(f)


def main(say=print):
    t0 = time.time(); rule(say); here = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp(prefix="deck-under-")
    try:
        yard(d, ["other", "building", "turf", "tree", "sky"]); i0, j0, w, h = -40, -30, 110, 60; e, n = i0 + np.arange(w) + .5, j0 + np.arange(h) + .5; k = ((e > 0) & (e < 30))[None] & ((n > 0) & (n < 16))[:, None]; enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode()  # noqa: E731
        json.dump(dict(v=1, cellM=FT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 55)), open(f"{d}/l.json", "w"))

        def make(name, study, lidar, py=f"{here}/surfaces.py"):
            out = f"{d}/{name}{lidar}"; os.makedirs(out); p = subprocess.run([sys.executable, py, *[f"{d}/w{q}" for q in range(4)], "--reach", "12", "--ade", "--deck-label", *(["--lidar", f"{d}/l.json"] if lidar else []), "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"})
            assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-2500:]; return out, RO.plain(p.stdout + p.stderr, out)
        raw = lambda p: re.sub(rb'"at": "20[^"]*Z"', b"", gzip.open(p).read(), count=1) if p.endswith(".bin") else open(p, "rb").read()  # noqa: E731
        for lidar in (True, False):
            nm = "with a lidar" if lidar else "without"; base = "default asked-share tops roof-open" + ("" if lidar else " roof-by-look"); off, said = make("off", base, lidar); S = {}
            for word in ("deck-under", "deck-under-cells") if lidar else ("deck-under",):
                on, told = make(word, base + " " + word, lidar); a, b = (json.load(open(f"{x}/structures.json")) for x in (off, on)); U, R = sheet(b, "deckUnder"), sheet(b, "deckRoof"); what = b.pop("what"); b.pop("deckUnder"), b.pop("deckRoof"); aw = a.pop("what"); assert "deckUnder" not in a and a == b and what.startswith(aw) and all(raw(f"{off}/{f}") == raw(f"{on}/{f}") for f in FILES[:2]), "the word adds two layers and changes nothing"
                x, y = (dict(np.load(f"{q}/square-tops.npz")) for q in (off, on)); by, walks = y.pop("deck_by"), y.pop("deck_walks"); y.pop("deck_under"), y.pop("deck_roof"); assert x.keys() == y.keys() and all(np.array_equal(x[q], y[q], equal_nan=x[q].dtype.kind == "f") for q in x); by, walks = (sheet({**b, "z": enc(v)}, "z") for v in (by, walks))
                new = [q for q in told.splitlines() if q not in said.splitlines()]; assert 4 <= len(new) <= 5 and all(len(q) < 890 and "built things for the fused model" in q.lower() for q in new), [(len(q), q) for q in new]; S[word] = dict(U=U, R=R, by=by, walks=walks, K=sheet(b, "kinds"), new=new); assert (S[word]["K"][U > 0] == 4).all() and not (R[U == 0] > 0).any() and ((by > 0) == (U > 0)).all()
            s = S["deck-under"]; [say("    | " + q.strip()) for q in s["new"][:4]]; U, R, K = s["U"], s["R"], s["K"]; at = dict(open=OPEN, porch=PORCH, eave_named=(16, 19, -2, 0), eave_wall=(19, 22, -2, 0), wall=WALL, past=PAST, room=ROOM, soffit=SOFFIT, house=(0, 22, 1, 16)); c = {q: (int((K == 4)[YD.box(r)].sum()), int((U[YD.box(r)] > 0).sum())) for q, r in at.items()}
            say(f"  {nm}: solid as made, and of it a deck under a ceiling: " + ", ".join(f"{q} {x_} and {y_}" for q, (x_, y_) in c.items())); K5 = int((K == 5)[YD.box(OPEN)].sum()); assert (c["open"][1] >= 12 if lidar else K5 >= 12 and c["open"][1] == 0) and c["porch"][1] >= 8 and c["eave_named"][1] >= 2 and c["eave_wall"][1] <= 2 and c["wall"][1] <= 1 and c["house"][1] == c["soffit"][1] == 0, c; high = [int(x_) for x_ in re.findall(r"height; (\d+) let go, the ceiling's own face", s["new"][0])]; assert c["soffit"][0] >= 3 and high[0] >= 1, (c["soffit"], high)
            m = (U > 0) & (YD.box(OPEN) | YD.box(PORCH) | YD.box(EAVE)); say(f"    the boards {np.median(U[m]) / 10 / FT:.1f} ft up (drawn at {UP:.0f}), the ceilings {', '.join(f'{q} {np.median(R[YD.box(at[q]) & (R > 0)]) / 10 / FT:.1f}' for q in ('open', 'porch', 'eave_named') if (R[YD.box(at[q])] > 0).any())} ft (8.5, 8.5, 8); past the boards, where the ground was seen, {c['past'][1]} of {c['past'][0]}; the floor behind the glass {c['room'][1]} of {c['room'][0]}" + ("" if lidar else f" (with no lidar and no wall drawn before it nothing says that it is inside); the ceiling that is not there is refused by its looks, and the open deck is one as ever: {K5}"))
            assert abs(np.median(U[m]) / 10 / FT - UP) < .4 and c["past"][1] <= .2 * max(1, c["past"][0]) and (not lidar or c["room"][1] == 0) and set(np.unique(s["walks"][U > 0])) <= {0, 1, 2, 3, 4}, c
            if lidar:
                q = S["deck-under-cells"]; assert np.array_equal(q["U"] > 0, s["by"] == 1) and np.array_equal(q["U"], np.where(s["by"] == 1, U, 0)) and np.array_equal(q["R"], np.where(s["by"] == 1, R, 0)), "by cells alone: the same less those of a plane alone"; say(f"    by the walks' own cells {int((s['by'] == 1).sum())}, by a floor plane alone {int((s['by'] == 2).sum())}; deck-under-cells is the first of the two, to the byte")
            if os.environ.get("BESIDE"):
                was, w_said = make("was", base, lidar, os.environ["BESIDE"]); assert w_said == said and all(raw(f"{was}/{f}") == raw(f"{off}/{f}") for f in (*FILES, "structures.json")), "off is not the commit's"; say(f"  {nm}: off (roof-open on), against the other commit's surfaces.py: {len(FILES) + 1} files and the log ({len(said.splitlines())} lines) the same to the byte")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)
    say(f"deck-under selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
