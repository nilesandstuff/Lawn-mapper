#!/usr/bin/env python3
"""
THE GROUND OF THE 3D VIEW DRAWN AS ONE SURFACE: STEP 1, BY THE TWIN (core session, 2027-01-01; the rule, frozen before any run: docs/TWIN-TUNING.md 6.122 (4) and (6)). Bench only; the second lot only, for the first has no twin.

    python -I scan/tools/ground_sheet_judge.py clean.npz twin-map.json <what ground-sheet.mjs wrote> <name>=<mapcloud.bin> [..]
    python -I scan/tools/ground_sheet_judge.py --selftest

Which dot is ground, which is pressed and how high it is then drawn is scan/public/ground-sheet.js's to say: it comes here as ground-sheet.mjs wrote it out. Only D5 says two parts of it again, which dots are ground and how far one may move, for a check that took the code's own word could not find the code wrong. How far a dot is off the twin is tune_dots.py's
`held` (a middle taken out a 12 ft tile), what is a real step own_ground_judge.py's `steps`. Judges, never an input: no map's file is written. Printed: counts, shares, inches.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_dots as TD  # noqa: E402

IN, TILE = TD.IN, TD.TILE
D1, D2, D3_MORE, D4 = .70, .75, .05, .3                 # of TODAY at 80; of NULL at 80; points over the plain middles; in
FAR = 12                                                # D5, in: no dot is moved farther
THING, NAMED = (6, 12, 8, 10, 11), (1, 3, 4)            # D5, from the words of 6.122 (2): tree, evergreen, built, roof from under, pool; turf, porous, paved
DOTS, TILES, SQUARES, PLACES, TIMES = 3000, 30, 100, 3, 400
WHY = {"D1": "nearer", "D2": "not thinning", "D3": "real steps", "D4": "level", "D5": "nothing else moved"}


def beside(x, must, d=2, by=1):
    """A number beside its bar (at most `must`): one figure more, and again, where the figures shown would say other than the bar does"""
    s = f"{x * by:.{d}f}"
    for k in range(d, d + 6):
        s = f"{x * by:.{k}f}"
        if not np.isfinite(x) or (float(s) / by <= must + 1e-9) == (x <= must + 1e-9):
            break
    return s


def twin_on(T, M, grid, guess):
    """The twin's ground and its steps on the map's own squares (own_ground_judge.py's `twin_ground` and `steps`, as they are) -> height, lowest, highest (m, by the map's zero, the lot's own middle taken out of `guess` before), which place 8 m wide, how high the step"""
    from types import SimpleNamespace

    import own_ground_judge as OJ
    from scipy import ndimage
    i0, j0, W, H, c = (grid[k] for k in ("i0", "j0", "w", "h", "cellM")); B = np.linalg.inv(M); near = ndimage.distance_transform_edt(~np.isfinite(guess), return_distances=False, return_indices=True); g = guess[tuple(near)].ravel()      # (where the map has no piece its nearest one's height says which of the twin's levels is asked)
    at = lambda e, n: (np.floor(np.asarray(n) / c).astype(int) - j0) * W + np.floor(np.asarray(e) / c).astype(int) - i0  # noqa: E731
    tw = SimpleNamespace(g=g, square=at, C=T, box="", to_twin=lambda P: P @ B[:3, :3].T + B[:3, 3], to_map=lambda P: P @ M[:3, :3].T + M[:3, 3]); Y, lo, hi, zone = OJ.twin_ground(tw, i0, j0, W, H, c); return Y, lo, hi, zone, OJ.steps(Y)


def at_steps(mid, drawn, twin, grid):
    """Of the square feet at a real step that have a piece both ways: the share of them off by over half the step, the plain middles (of the single square foot, in both forms) and as drawn; the lot's middle is out already, and here one a 12 ft tile, the plain middles' own, out of both"""
    Y, lo, hi, zone, step = twin; one = (np.isfinite(mid) ^ np.isfinite(drawn)) & np.isfinite(Y) & (step > 0); k = np.flatnonzero((np.isfinite(mid) & np.isfinite(drawn) & np.isfinite(Y)).ravel()); r, c = np.divmod(k, grid["w"]); t = np.unique(np.floor(r * grid["cellM"] / TILE) * 100003 + np.floor(c * grid["cellM"] / TILE), return_inverse=True)[1].ravel(); off = lambda v: v.ravel()[k] - np.clip(v.ravel()[k], lo.ravel()[k], hi.ravel()[k]); a, b = off(mid), off(drawn)  # noqa: E731
    m = TD.middles(t, a)[0] if len(k) else a; s = step.ravel()[k]; q = s > 0; return [float((np.abs(x - m)[q] > s[q] / 2).mean()) if q.any() else np.nan for x in (a, b)], int(q.sum()), len(np.unique(zone.ravel()[k][q])), float(np.median(s[q]) / IN) if q.any() else np.nan, int(one.sum())


def of_sets(T, M, P, rows):
    """tune_dots.py `held` over some of the dots, all of them ground -> how far off (in), which tile, and the lot's own middle (m)"""
    H = TD.held(T, M, dict(P=P[rows], used=np.ones(len(rows), np.uint8))); at = H["at"]; return H["ground"][1], at["tile_key"][at["tile"]] if len(H["ground"][0]) else np.zeros(0, int), at["zero"]


def nearer(a, b):
    """b's dots against a's: tune_dots.py `nearer`, the same tiles drawn anew for both"""
    g = np.unique(np.r_[a[1], b[1]], return_inverse=True)[1].ravel(); e = np.r_[a[0], b[0]]; k = np.arange(len(e)) < len(a[0]); return TD.nearer(e, g, k, ~k, TIMES)


def judge(nm, D, S, T, M, join, say=print):
    """D1 to D5 of one map, its neighbours joined within `join` in -> {bar: word}. D: tune_dots `read`; S: what ground-sheet.mjs wrote of it"""
    z, null, centre = (S[f"{k}{join}"] for k in ("z", "null", "centre")); kept = S["sort"] != 255; assert len(z) == len(kept) == len(D["used"]), "what was drawn is not of this file's dots"
    on, faint = S[f"on{join}"] > 0, S["faint"] > 0; u = kept & (D["used"] == 1); own = np.round(D["P"][:, 2] * 100).astype(np.int64); W = {}; at = f"  {nm}, joined within {join} in"; p3 = lambda v: " / ".join(f"{x:.2f}" for x in v)  # noqa: E731
    put = lambda h: np.c_[D["P"][:, :2], h / 100.]; rows = dict(today=np.flatnonzero(u & ~faint), drawn=np.flatnonzero(u & (on | ~faint)), every=np.flatnonzero(u))  # noqa: E731
    E = dict(today=of_sets(T, M, D["P"], rows["today"]), drawn=of_sets(T, M, put(z), rows["drawn"]), null=of_sets(T, M, put(null), rows["drawn"]), every=of_sets(T, M, D["P"], rows["every"])); n = {k: len(v[0]) for k, v in E.items()}
    if min(n.values()) < 50:
        say(f"{at}: the twin knows the ground under {min(n.values())} of its dots: D1 to D4 NOT TOLD"); W |= dict.fromkeys(("D1", "D2", "D3", "D4"), "NOT TOLD")
    else:
        a, b, end, tiles = nearer(E["today"], E["drawn"]); enough = min(n["today"], n["drawn"]) >= DOTS and tiles >= TILES; x = b[1] / max(a[1], 1e-9); W["D1"] = TD.word(x <= D1 + 1e-9 and b[0] <= a[0] + 1e-9 and b[2] <= a[2] + 1e-9 and end < 1, enough); d = next((k for k in range(2, 7) if all((round(b[j], k) <= round(a[j], k)) == (b[j] <= a[j] + 1e-9) for j in (0, 2))), 6)
        say(f"{at}: D1 NEARER: off the twin's ground at 50 / 80 / 95, in: TODAY {' / '.join(f'{v:.{d}f}' for v in a)} ({n['today']:,} dots), DRAWN {' / '.join(f'{v:.{d}f}' for v in b)} ({n['drawn']:,}): at 80 {beside(x, D1)} of it (must: {D1:.2f} or less, not farther at 50 or 95), the bad end of {TIMES} drawings of whole tiles {beside(end, 1)} (must: under 1); {tiles} tiles ({DOTS:,} dots and {TILES} tiles asked): {W['D1']}. Every dot used as ground, the faint ones too: {p3(np.percentile(E['every'][0], (50, 80, 95)))} ({n['every']:,}).")
        c = np.percentile(E["null"][0], (50, 80, 95)); y = b[1] / max(c[1], 1e-9); W["D2"] = TD.word(y <= D2 + 1e-9, enough); say(f"{at}: D2 NOT THINNING: pieces at the height of one dot of their square, drawn by lot and joined alike: {p3(c)}; DRAWN at 80 is {beside(y, D2)} of it (must: {D2:.2f} or less): {W['D2']}.")
        zero = E["today"][2]; twin = twin_on(T, M, S["grid"], S["mid"] / 100. - zero); (p, q), m, where, usual, one = at_steps(S["mid"] / 100. - zero, centre / 100. - zero, twin, S["grid"]); W["D3"] = TD.word(q - p <= D3_MORE + 1e-9, m >= SQUARES and where >= PLACES)
        say(f"{at}: D3 REAL STEPS of 6 in or more in the twin ({m:,} square feet with a piece both ways, in {where} places 8 m wide; {SQUARES} and {PLACES} asked; the usual step {usual:.0f} in; {one:,} more with a piece one way only, not compared): off by over half the step, the plain middles of the single square foot {100 * p:.1f}%, as drawn {100 * q:.1f}%: {beside(q - p, D3_MORE, 1, 100)} points more (must: {100 * D3_MORE:.0f} or less): {W['D3']}.")
        up = (E["drawn"][2] - zero) / IN; W["D4"] = TD.word(abs(up) <= D4 + 1e-9, True); say(f"{at}: D4 LEVEL: the lot's own middle moved {'up' if up > 0 else 'down'} {beside(abs(up), D4)} in (must: {D4} or less): {W['D4']}.")
        t = np.flatnonzero(kept & (D["used"] != 1) & on); e, f = (of_sets(T, M, P, t)[0] for P in (D["P"], put(z))) if len(t) else (np.zeros(0),) * 2; say(f"{at}: in no rule: the {len(t):,} dots pressed that the map had not used (named turf, porous or paved), at 50 / 80 / 95: as they lay " + (f"{p3(np.percentile(e, (50, 80, 95)))}, as drawn {p3(np.percentile(f, (50, 80, 95)))}." if min(len(e), len(f)) >= 50 else "too few in the twin's reach."))
    ground = ((D["used"] == 1) & ~np.isin(D["kind"], THING)) | ((D["used"] == 0) & np.isin(D["kind"], NAMED)); moved = z != own; wrong = int((kept & (ground != np.isin(S["sort"], (1, 2)))).sum()); bad = int((moved & ~(ground & kept)).sum()); far = np.abs(z - own).max(initial=0) / 2.54; left = int((moved & ~on).sum()); other = int((moved & ~np.isin(D["used"], (0, 1))).sum()); W["D5"] = "HOLDS" if not wrong + bad + left + other and far <= FAR + 1e-9 else "FAILS"
    say(f"{at}: D5 NOTHING ELSE, which dots are ground read here anew from their names and uses: sorted otherwise by the drawing {wrong} (must: 0); dots that are not ground dots, or not asked, moved {bad} (0); ground dots moved that are not pressed {left} (0); dots the map used for anything but ground moved {other} (0); pressed {int(on.sum()):,}, the farthest by {beside(far, FAR, 1)} in (must: {FAR} or less): {W['D5']}."); return W


MOVED = "D5 fails: a dot sorted or moved otherwise than the rule says, a fault of the code"


def one_map(nm, D, S, T, M, said, say=print):
    """All of D, the second try within 4 in where D3 fails -> (the word, the words of each try, what is to be said beside the choice)"""
    wide, narrow = said["join"], said["narrow"]; W = judge(nm, D, S, T, M, wide, say); tries = {wide: W}; note = []
    if W["D5"] == "FAILS":
        return "VOID", tries, [MOVED]
    if W["D1"] == "FAILS":
        return "CLOSED", tries, ["D1 fails: the middle as drawn is not what the table promised"]
    if W["D3"] == "FAILS":
        V = tries[narrow] = judge(nm, D, S, T, M, narrow, say); own = said["maps"][nm][f"join{narrow}"]; say(f"  {nm}, joined within {narrow} in: S1's dots and S2 asked again of it: {100 * own['reach']:.1f}% pressed, {own['b80']:.2f} in at 80, {own['b95']:.2f} at 95, sides over 2 in apart {100 * own['cracks']:.1f}%: {'HOLDS' if own['holds'] else 'FAILS'}.")
        if V["D5"] == "FAILS":
            return "VOID", tries, [MOVED]
        if V["D3"] != "FAILS" and V["D1"] != "FAILS" and V["D4"] != "FAILS" and own["holds"]:
            W = V; note.append(f"neighbours are joined within {narrow} in, not {wide}")
        else:
            note.append('D3 fails twice: joined as before, with "small steps are smoothed" beside the choice')
    if W["D2"] == "FAILS":
        note.append("D2 fails alone: the joining does the work and not the middle")
    note += [f"{k} ({WHY[k]}) is NOT TOLD" for k, v in W.items() if v == "NOT TOLD"]
    if W["D4"] == "FAILS":
        return "WAITS", tries, ["D4 fails: the whole floor is drawn higher or lower; no page until it is known why"] + note
    return "HOLDS", tries, note


def table(words, say=print):
    """6.122 (6), as far as the second lot says it. words: {role: word}"""
    live, bundle = words.get("AS LIVE"), words.get("THE BUNDLE")
    if "VOID" in words.values():      # (of a map told alone too: the code is one)
        s = "VOID: a fault of the code. Nothing of this is read and no page is built; it is mended and run again"
    elif "WAITS" in (live, bundle):   # (either of the two: what moves a whole floor may be in the drawing, and that is one for both)
        s = f"NOTHING IS BUILT YET (as live {live}, the bundle {bundle}): the shift in height is looked into first, on whichever map it was"
    elif "HOLDS" == live:
        s = "STEPS 0 AND 1 HOLD AS LIVE: the page is built and the scan site deployed, the choice off by default, one line to the owner. For both lots if the first lot's map as live holds step 0; else for this lot alone, the other's reason written in 6.122" + ("" if bundle == "HOLDS" else f". THE BUNDLE: {bundle or 'not named'}, so a file made with the truer ground does not show the choice")
    elif bundle == "HOLDS":
        s = f"THEY HOLD FOR THE BUNDLE ONLY (as live: {live}): the page is built, and the choice shows only for a file made with the truer ground (its header says so)"
    else:
        s = f"CLOSED (as live {live}, the bundle {bundle}): no page, no row"
    say(f"THE WORD OF THE TABLE OF OUTCOMES (6.122 (6)), by this lot: {s}."); return s


def load(folder, o):
    d = os.path.join(folder, o["name"]); S = {f[:-4]: np.load(os.path.join(d, f)) for f in os.listdir(d) if f.endswith(".npy")}; S["grid"] = o["grid"]; return S


def run(clean, tie, folder, maps, say=print):
    """-> ({name: word}, {name: {join: {bar: word}}}, the table's row)"""
    from tune_clean import Clean
    J = json.load(open(os.path.join(folder, "said.json"))); said = dict(J, maps={o["name"]: o for o in J["maps"]}); assert J["rule"] == "6.122", "not what ground-sheet.mjs writes"
    if not J["ask"]:
        say("STEP 1 IS NOT PRINTED: step 0 let no map through."); return {}, {}, None
    T, M = Clean(clean), np.array(json.load(open(tie))["M"], float).reshape(4, 4); say("THE GROUND DRAWN AS ONE SURFACE, STEP 1, by the clean twin (docs/TWIN-TUNING.md 6.122 (4); the twin judges, no lidar is read, no map changes):"); O, W, R = {}, {}, {}
    for o in J["maps"]:
        nm = o["name"]; O[nm] = "FAILS step 0"; W[nm] = {}
        if o["word"] == "HOLDS":
            D = TD.read(maps[nm]); TD.mend_seen(nm, T, M, D, say); O[nm], W[nm], note = one_map(nm, D, load(folder, o), T, M, said, say); say(f"  {nm}, {o['role']}{', the second form' if o['wide'] else ''}: STEP 1: {O[nm]}{': ' if note else ''}{'; '.join(note)}."); del D
        elif o["word"] == "NOT TOLD":
            O[nm] = "NOT TOLD by step 0"
        R[o["role"]] = O[nm]
    return O, W, table(R, say)


def main():
    maps = dict(a.split("=", 1) for a in sys.argv[4:]); O, _, _ = run(*sys.argv[1:4], maps); sys.exit(1 if "VOID" in O.values() else 0)


if __name__ == "__main__":
    __import__("ground_sheet_yard").selftest() if "--selftest" in sys.argv else main()
