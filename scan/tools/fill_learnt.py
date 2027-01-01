#!/usr/bin/env python3
"""
THE NET'S DEPTH IN THE PLACE OF THE PHONE'S FILLED ONE, IN A MAP OF THE BENCH (core session, 2027-01-01; docs/TWIN-TUNING.md 6.119 (7), (8) 4 and (14)). Step 4 of 6.119: bench only, never in the live maps.

  python -I scan/tools/fill_learnt.py may <runs by +> <walk folder m1-..> ...            whether such a map may be made at all: the kept word of the judge of the five, each walk's kept depth, which walks get none. Needs no photo
  python -I scan/tools/fill_learnt.py lay <runs by +> <out folder> <walk folder m1-..> ...  the filled grids (key-NNNN.sdepth) of the walks' folders rewritten, which is all a map reads of them; what was done is kept as fill-said.json beside the map
      both run in the folder a map is made in (tune-make.sh fill=): five-word.json, five-ran-<walk>.json, learnt-ran-<walk>.json, learnt-word-<walk>.json and learnt-<walk>/ lie there (fill-get.sh fetches them)
  python -I scan/tools/fill_learnt.py split <clean.npz> <twin-map.json> <A>=<folder> <B>=<folder> [<C>=<folder> ..]   the haze of B beside A by walk, and by the two sorts of photo; whose new depth the gain hangs on, where a C is B without the newest walk's (+part); whether a raw dot moved (tune-measure.sh dots fill=yes)
  python -I scan/tools/fill_learnt.py table <B> <A> <file> ...                            6.118 (7)'s table for B over A, line by line, out of the kept logs of make, score, dots, dots hang=yes and shapes why=split, and the judge's kept file
  python -I scan/tools/fill_learnt.py --selftest                                         (its yard, whole, is fill_learnt_yard.py beside it)

WHAT IS PUT: on a cell the yard labeller names a building, where the map reads the FILLED depth (the raw has nothing there; over 0.4 m, under 30 ft), the net's depth that photos within 20 s bear out by themselves (key-NNNN.mnear).
Empty stays empty: a grid the mender left out is not filled again. The raw depth is not touched, and that is summed before and after. No lidar and no twin is read by may and lay; the twin judges in split.
The logs hold counts, shares and inches alone.
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, IN = .3048, 39.37
LEAST, NEAREST_FT, REACH, CONF = .4, 30., 12., .3      # m a cell must be over, as surfaces.py has it; the filled value under so many feet (wall_marks.KNOBS); m, tune-make.sh's --reach; surfaces.py CAST_CONF
NEW = "1798666624082"                                 # the newest walk, whose net has no run written in five-ran (wall_marks.COULD's)
PART, PARTLY = "part", "A PART OF IT LEFT OUT ON PURPOSE: no map to judge by its table, but one that tells whose the gain is"      # (the word beside the runs, as fill=fn1+part)
TRIAL = "THE SAME CHECK HAS FAILED TWICE: this map is a TRIAL VIEW, for the owner's eyes only. Nothing of it goes live by 6.119"
STRANGE, WRONG = .05, .5                              # two guards against the wrong files, in no rule: the share of the net's photos that may be none of the walk's; how far off the phone's the net's depth may be in the middle
ASKED, REST, UNKNOWN = 1, 0, 2                        # a photo the bars asked (both grids in its own frame, a raw one, named, laid), one they did not, one of which it is not known
SORTS = {ASKED: "the photos the bars asked", REST: "the rest", UNKNOWN: "photos of which it is not known"}
walk_of = lambda d: re.search(r"(\d{13})/?$", d).group(1)      # noqa: E731
pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "none"      # noqa: E731


def say(s):
    print(s, flush=True)


class Refused(SystemExit):
    def __init__(s, why):
        say(f"fill=: {why}: REFUSED, no map is made"); super().__init__(1)


def had(path, what):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        raise Refused(f"{what} is not here") from None


# ---------------------------------------------------------------- may it be made

def may(spec, dirs, at=".", say=say):
    """-> (the judge's word, {walk: (its folder of net depth, the run)}, {walk: why it gets none}). Anything not as 6.119 (6) and (7) have it: Refused"""
    import wall_five as WF
    import wall_marks as WM
    if not re.fullmatch(r"[a-z0-9]{1,20}([+][a-z0-9]{1,20})*", spec or ""):
        raise Refused("fill=<the runs whose nets' depth is kept, by +>, as fill=fn1+lt1")
    names, ids = [n for n in spec.split("+") if n != PART], [walk_of(d) for d in dirs]; some = PART in spec.split("+"); f = lambda n: os.path.join(at, n)  # noqa: E731
    if WM.COULD["kept"] in ids:
        raise Refused("the walk kept unread is in this map; only= names the six (docs/TWIN-TUNING.md 6.119 (7))")
    if more := [i for i in ids if i != NEW and i not in WM.OLDER]:
        raise Refused(f"{len(more)} of the map's walks is none of the six of 6.119 (7); only= names them")
    A = had(f("five-word.json"), "the judge of the five has no word kept (five-word.json): five=net, then five=judge. That word"); word = A.get("word")
    if word not in (WF.MAPS, WF.VIEW):
        raise Refused(f"the judge of the five says {word}, and maps are made only where it says {WF.MAPS} or {WF.VIEW}")
    each = A.get("each") or {}
    if set(each) != set(WM.OLDER):
        raise Refused("the judge's kept file does not hold the five walks")
    # which walks get none: by the judge's own file, and asked again here by the same limits, so that neither alone can let one in
    none = {}; k3, marks, k2, pairs, walls = WF.FIVE["own"]; over = lambda q, bar, *n: q.get("ratio") is not None and q["ratio"] > bar and all(q.get(k, 0) >= v for k, v in n)  # noqa: E731
    for i, e in each.items():
        if e.get("dead"):
            none[i] = "twice VOID"
        elif over(e.get("K3") or {}, k3, ("marks", marks)):
            none[i] = f"its own K3 is {e['K3']['ratio']:.2f}"
        elif over(e.get("K2") or {}, k2, ("pairs", pairs), ("walls", walls)):
            none[i] = f"its own K2 is {e['K2']['ratio']:.2f}"
        elif i in (A.get("out") or []):
            none[i] = "the judge's file leaves it out"
    if odd := [i for i in none if i not in (A.get("out") or [])]:
        say(f"  fill=: {', '.join(odd)}: over its own limits here, and not named in the judge's file: it gets no new depth")
    # whose net ran under which name, that it is in order, and that the folder is that run's
    given, used = {}, set()
    for i in ids:
        if i in none:
            continue
        R = had(f(f"learnt-ran-{i}.json" if i == NEW else f"five-ran-{i}.json"), f"what walk {i}'s net ran under")
        if i == NEW:
            had(f(f"learnt-word-{i}.json"), f"the word on walk {i}'s net")
        elif R.get("word") != "IN ORDER":
            raise Refused(f"walk {i}'s net is {R.get('word') or 'not asked whether it is in order'}")
        if R.get("run") not in names:
            if some:
                none[i] = f"its run {R.get('run')} is not named, on purpose"; continue
            raise Refused(f"walk {i}'s net ran as {R.get('run')}, which fill= does not name (a part on purpose: +{PART})")
        d = f(f"learnt-{i}"); J = had(os.path.join(d, "learnt.json"), f"walk {i}'s kept depth (learnt-{i}/learnt.json)")
        bad = [w for w, b in (("it is another walk's", J.get("walk") != i), ("a dry run, no net was asked", bool(J.get("dry"))), ("the sum of its weights is not the rule's", J.get("sum") != WM.LEARNT["sum"]), ("the net's code is not of the commit the rule names", not str(J.get("commit") or "").startswith(WM.LEARNT["code"])),
                              ("it was stopped early", bool(J.get("stop"))), ("its net was not run by the five's rule (--five)", i != NEW and not (J.get("knobs") or {}).get("close")), ("no file of its near-borne depth is there", not any(n.endswith(".mnear") for n in os.listdir(d)))) if b]
        if bad:
            raise Refused(f"walk {i}'s kept depth: {'; '.join(bad)}")
        given[i] = (d, R["run"]); used.add(R["run"])
    if extra := [n for n in names if n not in used]:
        raise Refused(f"run {', '.join(extra)} gives no walk of this map its depth")
    if some and not any("on purpose" in v for v in none.values()):
        raise Refused(f"+{PART} is there to leave a net's run out, and every run of this map is named")
    if not given:
        raise Refused("no walk of this map gets any new depth: the map would be the one without the word")
    say(f"fill=: THE JUDGE OF THE FIVE SAYS {word}. New depth for {len(given)} of the map's {len(ids)} walks" + (f"; none for {', '.join(f'{i} ({none[i]})' for i in ids if i in none)}" if any(i in none for i in ids) else "") + ("" if len(ids) == 6 else ". NOT THE SIX WALKS OF 6.119 (7): no map to judge by its table") + (f". {PARTLY}" if some else "") + ("." if word == WF.MAPS else f". {TRIAL}."))
    return word, given, {i: none[i] for i in ids if i in none}


# ---------------------------------------------------------------- what the map reads, and what is put there

def grid(path, n):
    """A grid of the phone's as it lies on disk -> (the file's whole array, nx, ny), or None where it is short or not there"""
    if not os.path.exists(path):
        return None
    a = np.fromfile(path, "<u2"); m = int(a[0]) * int(a[1]) if len(a) >= 2 else 0; return (a, int(a[0]), int(a[1])) if m and len(a) >= 2 + n * m else None


def filled(stem, scale, reach):
    """The cells of one photo whose FILLED depth the map reads, by surfaces.py's own rule (cast_pictures) -> (the sdepth file's array, which cells, nx, ny), or None where it reads no photo or no filled grid"""
    r, s = grid(stem + ".rdepth", 2), grid(stem + ".sdepth", 1)
    if r is None or s is None or not os.path.exists(stem + ".sem"):
        return None
    a, nx, ny = r; m = nx * ny; b = np.fromfile(stem + ".sem", np.uint8)
    if s[1:] != (nx, ny) or len(b) < 4 + m or (int(b[0]) | int(b[1]) << 8) != nx:
        return None
    raw, conf, lab = a[2:2 + m] / 1000. * scale, a[2 + m:2 + 2 * m] / 255., b[4:4 + m]; sure = b[4 + m:4 + 2 * m] >= 128 if len(b) >= 4 + 2 * m else np.ones(m, bool); z = s[0][2:2 + m] / 1000. * scale
    return s[0], ~((raw > LEAST) & (conf >= CONF)) & (z > LEAST) & (z <= reach) & (lab < 12) & sure, nx, ny


def sorts_of(d, at="."):
    """{a photo's stem: ASKED or REST} of one walk's folder by the judge's own reading of its photos (wall_marks.load), kept beside the walk so that it is asked once; None: it could not be read"""
    i = walk_of(d); to = os.path.join(d, "asked-photos.json")
    if os.path.exists(to):
        return json.load(open(to))
    import eaves as EV
    import wall_marks as WM
    raw = os.path.join(at, f"raw-{i}"); g = next((p for p in (os.path.join(at, f"mend2-{i}"), os.path.join(at, f"mend-{i}")) if os.path.isdir(p)), "-"); was = set(EV.STANDS)
    try:
        EV.STANDS.add(i); S, P, _ = WM.load(raw, d, g, 0.); on = {p["row"] for p in P if p["laid"]}; out = {os.path.splitext(os.path.basename(n))[0]: ASKED if q in on else REST for q, n in enumerate(S["files"])}
    except (Exception, SystemExit) as e_:  # noqa: BLE001      (no photos in the folder, or none of them placed: it is said, and nothing else hangs on it)
        say(f"  {i}: which of its photos the bars asked is not known ({type(e_).__name__})"); return None
    finally:
        EV.STANDS.clear(); EV.STANDS.update(was)
    json.dump(out, open(to, "w")); return out


def summed(d, end):
    """One sum over all of a walk's grids of one kind: their names, and every byte"""
    h = hashlib.sha256(); n = 0
    for f in sorted(os.listdir(d)):
        if f.endswith(end):
            h.update(f.encode()); h.update(open(os.path.join(d, f), "rb").read()); n += 1
    return h.hexdigest(), n


def into(d, net, reach, at="."):
    """One walk's filled grids, rewritten in its folder -> what was done, in numbers"""
    import eave_edges as EE
    import eaves as EV
    kinds = had(os.path.join(d, "yard-kinds.json"), f"walk {walk_of(d)}'s names of what its photos show"); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds; group = EE.group_of(kinds)
    try:
        scale = float(json.load(open(os.path.join(d, "fit.json"))).get("castScale") or 1.)      # (the phone's metres to the map's, as surfaces.py takes it)
    except (OSError, ValueError):
        scale = 1.
    of = sorts_of(d, at); raw = summed(d, ".rdepth"); stems = sorted(f[:-4] for f in os.listdir(d) if re.fullmatch(r"key-\d+\.sem", f)); have = {f[:-6] for f in os.listdir(net) if f.endswith(".mnear")}; mine = {os.path.splitext(k["name"])[0] for f in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", f) for k in json.load(open(os.path.join(d, f)))}
    # (a photo of this walk's with no grids or no labels here, its raw depth left out or never kept, has nothing to fill: passed over and counted. Until 2027-01-01 such photos were taken for another walk's, and a twentieth of them stopped the map)
    if (lone := len(have - mine)) > STRANGE * len(have):
        raise Refused(f"walk {walk_of(d)}: {lone:,} of the net's {len(have):,} photos are not this walk's here")
    N = {k: dict(photos=0, read=0, may=0, put=0, touched=0, silent=0, shape=0) for k in SORTS}; J, out = [], 0
    for s in stems:
        g = filled(os.path.join(d, s), scale, reach)
        if g is None or not g[1].any():
            continue
        a, on, nx, ny = g; n = N[UNKNOWN if of is None else of.get(s, REST)]; n["photos"] += 1; n["read"] += int(on.sum()); z = a[2:2 + nx * ny] / 1000. * scale; L = EV.names_in(os.path.join(d, s), kinds, group, None)
        if L is None:
            continue
        L = L[((np.arange(ny) + .5) / ny * L.shape[0]).astype(int)][:, ((np.arange(nx) + .5) / nx * L.shape[1]).astype(int)].ravel(); on = on & (L == 1) & (z < NEAREST_FT * FT); n["may"] += int(on.sum())
        if s not in have:
            n["silent"] += bool(on.any()); continue
        q = grid(os.path.join(net, s + ".mnear"), 1)
        if q is None or q[1:] != (nx, ny):
            n["shape"] += 1; continue
        v = q[0][2:2 + nx * ny]; on &= v / 1000. * scale > LEAST      # (nought: no photo near in time bears the cell out)
        if not on.any():
            continue
        w = v[on] / 1000. * scale; J.append(np.stack([(w - z[on]) * IN, w / z[on]])); out += int((w > reach).sum()); n["put"] += int(on.sum()); n["touched"] += 1; b = a.copy(); b[2:2 + nx * ny][on] = v[on]; b.tofile(os.path.join(d, s + ".sdepth"))
    if summed(d, ".rdepth") != raw:
        raise Refused(f"walk {walk_of(d)}: its raw depth is not what it was")
    J = np.concatenate(J, 1) if J else np.zeros((2, 0)); m = np.abs(J[0])
    if len(m) and np.median(np.abs(J[1] - 1)) > WRONG:      # (the phone's filled depth is some tenths off, never by half in the middle: another unit, or another walk's photos)
        raise Refused(f"walk {walk_of(d)}: the net's depth is {100 * np.median(np.abs(J[1] - 1)):.0f}% off the phone's in the middle, which is no walk's own depth")
    return dict(walk=walk_of(d), scale=scale, photos=len(stems), net=len(have), bare=len((have & mine) - set(stems)), strange=lone, raw=raw[1], sorts={SORTS[k]: v for k, v in N.items() if v["photos"]}, put=int(len(m)), moved=[float(np.percentile(m, p)) for p in (50, 80)] if len(m) else None, share=[float(np.percentile(np.abs(J[1] - 1), p)) for p in (50, 80)] if len(m) else None, farther=float((J[0] > 0).mean()) if len(m) else None, past=out)


def lay(spec, folder, dirs, at=".", say=say):
    """Every walk of the map; the word of the judge goes with the map"""
    from tune_new import FILL_M
    word, given, none = may(spec, dirs, at, say=lambda s: None); reach = min(REACH, FILL_M); A = []; n1 = lambda v: f"{v[0]:.1f} / {v[1]:.1f}"  # noqa: E731
    for d in dirs:
        if (i := walk_of(d)) not in given:
            say(f"  {i}: no new depth ({none.get(i)}): its filled depth is the phone's"); continue
        o = into(d, given[i][0], reach, at); o["run"] = given[i][1]; A.append(o); t = {k: sum(v[k] for v in o["sorts"].values()) for k in ("photos", "read", "may", "put", "touched", "silent", "shape")}; o["all"] = t
        say(f"  {i}: {t['photos']:,} photos whose filled depth the map reads, {t['read']:,} such cells; named a building and under {NEAREST_FT:.0f} ft {t['may']:,}, OF THEM THE NET'S NOW {t['put']:,} ({pc(t['put'], t['may'])}) in {t['touched']:,} photos" + (f", {n1(o['moved'])} in from the phone's at 50 / 80 of 100 ({100 * o['share'][0]:.1f} / {100 * o['share'][1]:.1f}% of its distance), farther off in {100 * o['farther']:.0f}%" if t["put"] else "") + (f"; {o['past']:,} now past the {reach / FT:.0f} ft the map reads, so gone from it" if o["past"] else "")
            + ". By sort of photo: " + "; ".join(f"{k} {v['put']:,} of {v['may']:,} ({v['photos']:,} photos)" for k, v in o["sorts"].items()) + f". {t['silent']:,} photos with such cells have no file of the net's; {o['bare']:,} of its files are of photos with no depth or no labels here" + (f", {t['shape']:,} one of another shape" if t["shape"] else "") + f". Raw depth: {o['raw']:,} grids, the same to the byte.")
    if not sum(o["put"] for o in A):
        raise Refused("not one cell was filled: the map would be the one without the word")
    s = {k: sum(o["all"][k] for o in A) for k in ("read", "may", "put")}; n = {k: sum(o["sorts"].get(k, {}).get("put", 0) for o in A) for k in SORTS.values()}; new = sum(o["put"] for o in A if o["walk"] == NEW)
    say(f"fill=: {s['put']:,} filled cells are the net's, {pc(s['put'], s['may'])} of those on buildings under {NEAREST_FT:.0f} ft and {pc(s['put'], s['read'])} of all the filled ones the map reads; {pc(new, s['put'])} of them the newest walk's; " + ", ".join(f"{pc(v, s['put'])} in {k}" for k, v in n.items() if v) + ". Nothing empty was filled." + (f" {TRIAL}." if word != "THE MAPS" else ""))
    os.makedirs(folder, exist_ok=True); json.dump(dict(v=1, word=word, trial=word != "THE MAPS", fill=spec, part=PART in spec.split("+"), given=sorted(given), walks=A, none=none), open(os.path.join(folder, "fill-said.json"), "w"), sort_keys=True); return A


# ---------------------------------------------------------------- each dot's photo, kept beside a map (surfaces.py, the study word dot-from)

FROM = ("sort", "fill", "pic", "rng", "de", "dn")


def dots_from(path, walks, used, say, at="."):
    """What surfaces.py's write_cloud calls with the word dot-from: dot-from.npz beside the 3D file, a row a dot in its order. Reads the dots, changes nothing of them. Of the raw ones a wall or the ground used: the photo, and where the dot stood from its camera (mm along the sight line, east, north), so that the same cell is known again in another map"""
    to = os.path.join(os.path.dirname(os.path.abspath(path)), "dot-from.npz")
    if os.path.exists(to):
        os.remove(to)
    import segment_study as SS
    R = {k: [] for k in FROM}; ids = []; lost = 0
    for w in walks:
        ids.append(str(w["name"])); n = len(w["e"]); sort = np.full(n, UNKNOWN, np.uint8); d = os.path.join(at, f"m1-{w['name']}")
        if n:
            of = sorts_of(d, at) if re.fullmatch(r"\d{13}", str(w["name"])) and os.path.isdir(d) else None
            if of is not None:      # (the photos' numbers are their places in the list as surfaces.py reads it: pose_keys takes those without a pose out)
                keys = []
                for f in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
                    keys += json.load(open(os.path.join(d, f)))
                b = SS.BAD_KEYS[0]; SS.pose_keys(keys, SS.read_track(d)); SS.BAD_KEYS[0] = b; lut = np.array([of.get(os.path.splitext(k["name"])[0], REST) for k in keys] + [UNKNOWN], np.uint8); sort = lut[np.minimum(np.asarray(w["pic"]).astype(np.int64), len(keys))]
            else:
                lost += 1
        mm = lambda v, t, lo, hi: np.clip(np.round(np.asarray(v, float) * 1000), lo, hi).astype(t)  # noqa: E731
        R["sort"].append(sort); R["fill"].append((np.asarray(w["fill"]) > 0).astype(np.uint8)); R["pic"].append(np.asarray(w["pic"]).astype(np.uint32)); R["rng"].append(mm(w["rng"], "<u2", 0, 65535)); z = np.zeros(0)
        R["de"].append(mm(np.asarray(w["e"]) - w["ce"] if n else z, "<i2", -32767, 32767)); R["dn"].append(mm(np.asarray(w["n"]) - w["cn"] if n else z, "<i2", -32767, 32767))
    R = {k: np.concatenate(v) if v else np.zeros(0) for k, v in R.items()}; assert len(R["pic"]) == len(used), "the dots are not the walks'"; idle = ~(np.isin(used, (1, 2, 3)) & (R["fill"] == 0))
    for k in ("pic", "rng", "de", "dn"):
        R[k][idle] = 0
    np.savez_compressed(to, walks=np.array(ids), **R); b = np.isin(used, (2, 3)); say(f"WHICH PHOTO EACH DOT IS FROM: kept beside the map for {len(used):,} dots; of the {int(b.sum()):,} of walls " + ", ".join(f"{pc(int((R['sort'][b] == k).sum()), int(b.sum()))} are of {v}" for k, v in SORTS.items() if (R["sort"][b] == k).any()) + f", {pc(int(R['fill'][b].sum()), int(b.sum()))} filled" + (f"; {lost} walks' photos could not be sorted" if lost else "") + ". Nothing in the map is changed.")


# ---------------------------------------------------------------- whose haze it was

FULL = (("haze", "haze"), ("end", "its bad end"), ("far", "36 to 60 in"), ("ground", "ground at 80"), ("cover", "cover, %,"))      # (what split prints with five figures, and the table reads)


def part(O, k):
    """One map's haze count over some of its dots alone: the walls, the middles and the bands stay those of the whole map, so the parts add up to it"""
    import tune_dots as TD
    e, w = np.abs(O["left"])[k], O["who"][k]; f = lambda a, b: np.bincount(np.searchsorted(O["walls"], w[(e > a) & (e <= b)]), minlength=len(O["walls"]))  # noqa: E731
    return dict(walls=O["walls"], haze=f(TD.HAZE[0], TD.HAZE[1]), far=f(TD.HAZE[1], TD.HAZE[2]))


def split(T, M, maps, say=say):
    """maps: [(name, folder)], A then B, then any others: of those the one made with +part and without the newest walk's new depth tells whose the gain is -> {"walks": {walk: (A's haze, B's)}, "sorts": ..., "moved": ...}"""
    import tune_dots as TD
    K, H = [], []; told = lambda d: json.load(open(os.path.join(d, "fill-said.json"))) if os.path.exists(os.path.join(d, "fill-said.json")) else {}  # noqa: E731
    for nm, d in maps[:2]:
        D = TD.read(os.path.join(d, "mapcloud.bin")); H.append((nm, D, TD.held(T, M, D)))
    U = TD.haze(H, T, M, say=lambda s: None)      # (the very counts the lines above have, with every figure of theirs)
    for (nm, d), (_, D, _), O in zip(maps[:2], H, U.values()):
        r = np.flatnonzero((D["used"] == 2) | (D["used"] == 3))[O["rest"]]; w = np.repeat([re.sub(r"^m1-", "", i) for i, _ in D["walks"]], [n for _, n in D["walks"]]); f = os.path.join(d, "dot-from.npz"); K.append((nm, D, O, r, w, dict(np.load(f)) if os.path.exists(f) else None))
    g = [float(np.percentile(h["ground"][1], 80)) if len(h["ground"][1]) else np.nan for _, _, h in H]; u, v = U.values(); full = dict(haze=v["ratio"]["ratio"], end=v["ratio"]["high"], far=v["far_ratio"]["ratio"], ground=g[1] / g[0] if g[0] else np.nan, cover=100 * v["kept"])
    (a, DA, A, ra, wa, fa), (b, DB, B, rb, wb, fb) = K; sum_ = lambda O: int(O["haze"].sum()); fell = sum_(A) - sum_(B); out = dict(walks={}, sorts={}, how={}, moved=None)  # noqa: E731
    say(f"WHOSE HAZE IT WAS (docs/TWIN-TUNING.md 6.119 (7); told, in no rule): wall dots 6 to 36 in off, the whole map's walls and middles kept, so the parts add up. {a} {sum_(A):,} -> {b} {sum_(B):,}, {abs(fell):,} {'less' if fell >= 0 else 'MORE'}" + (f" ({sum_(B) / sum_(A):.3f})" if sum_(A) else "") + ".")

    out["full"] = full; say(f"  IN FULL, {b} beside {a}, so that no bar is met by rounding: " + ", ".join(f"{n_} {full[k]:.5f}" for k, n_ in FULL) + "." + (" A count under what one may lean on, or VOID, is so here too." if np.isfinite(list(full.values())).all() else " (nan: none to count)"))

    def lines(kinds, ka, kb, where):
        got = []
        for nm, k in kinds:
            x, y = part(A, ka == k), part(B, kb == k); q = TD.haze_ratio(x, y); got.append(sum_(x) - sum_(y)); out[where][str(k)] = (sum_(x), sum_(y))
            say(f"  {nm}: {sum_(x):,} -> {sum_(y):,}" + (f", {q['ratio']:.3f} (90% of 400 draws of the walls {q['low']:.3f} to {q['high']:.3f})" if q["of"] else "") + (f"; {100 * got[-1] / fell:.0f}% of the fall" if fell > 0 else ""))
        return got
    ids = list(dict.fromkeys([*wa.tolist(), *wb.tolist()])); ids = sorted(ids, key=lambda i: i != NEW); g = lines([(f"walk {i}" + (", THE NEWEST" if i == NEW else ""), i) for i in ids], wa[ra], wb[rb], "walks")
    if NEW in ids:
        new, five = g[ids.index(NEW)], fell - g[ids.index(NEW)]; say(f"  BY WHOSE DOTS, and that is NOT whose depth took it away: the newest walk's dots {-new:+,}, the others' {-five:+,}. The map chooses its dots among all its walks together, one a small cube, and leaves out weak ones by how the others bear them out: so a walk's own count can rise or fall though none of its depth was changed.")
        # the one thing that tells whose the gain is: the same map with the newest walk's new depth left out
        J = told(maps[1][1]); C = [(n_, d_) for n_, d_ in maps[2:] if (c := told(d_)).get("part") and NEW not in c.get("given", ()) and NEW in J.get("given", ()) and sorted(c["given"]) == sorted(set(J["given"]) - {NEW})]; out["whose"] = None
        if not C:
            say(f"  WHOSE THE GAIN IS: NOT TOLD by these maps. It wants a third, as {b} with fill=<the five's run>+{PART}, named after {a}+{b}.")
        else:
            n_, d_ = C[0]; D = TD.read(os.path.join(d_, "mapcloud.bin")); c = sum_(TD.haze_of(T, M, D, TD.held(T, M, D))); out["whose"] = (sum_(A), c, sum_(B))
            say(f"  WHOSE THE GAIN IS: with the newest walk's new depth left out and all else the same ({n_}) the haze is {c:,}. So the others' new depth alone takes it from {sum_(A):,} to {c:,} ({c - sum_(A):+,}), and the newest walk's, the one that failed one of six checks, on to {sum_(B):,} ({sum_(B) - c:+,})" + (f": {100 * (c - sum_(B)) / fell:.0f}% of the haze taken away hangs on that walk" if fell > 0 else ": as a whole none was taken away, so there is no share") + ".")
    if fa is None or fb is None:
        say(f"  BY SORT OF PHOTO: NOT TOLD: {' and '.join(n for n, f in ((a, fa), (b, fb)) if f is None)} was made without the study word dot-from."); say(f"  NO RAW DOT MOVED, {b} beside {a}: NOT TOLD (the same word)."); return out
    for f, D in ((fa, DA), (fb, DB)):
        assert len(f["sort"]) == len(D["used"]), "dot-from.npz is not this map's"
    lines([(v, k) for k, v in SORTS.items() if (fa["sort"][ra] == k).any() or (fb["sort"][rb] == k).any()], fa["sort"][ra], fb["sort"][rb], "sorts")
    lines([("dots of filled depth", 1), ("dots of raw depth", 0)], fa["fill"][ra], fb["fill"][rb], "how")
    # the same raw cell in both files: its walk, its photo, and where it stood from its camera. Each file keeps one dot a small cube, so a dot that is not in the other was not moved but not chosen
    row = lambda D, f: np.flatnonzero(np.isin(D["used"], (1, 2, 3)) & (f["fill"] == 0))  # noqa: E731
    ua, ub = row(DA, fa), row(DB, fb); at = {i: n for n, i in enumerate(ids)}; key = lambda f, w, u: np.rec.fromarrays([np.array([at[i] for i in w[u].tolist()], np.int64), *(f[k][u].astype(np.int64) for k in ("pic", "rng", "de", "dn"))])  # noqa: E731
    qa, qb = key(fa, wa, ua), key(fb, wb, ub); (_, ia, na), (_, ib, nb) = (np.unique(q, return_index=True, return_counts=True) for q in (qa, qb)); ia, ib = ia[na == 1], ib[nb == 1]; _, i, j = np.intersect1d(qa[ia], qb[ib], return_indices=True); d = DB["P"][ub[ib[j]]] - DA["P"][ua[ia[i]]]; e = np.abs(d).max(1) if len(d) else np.zeros(0); m = e > .5 / IN; side = int((np.abs(d[:, :2]).max(1) > .5 / IN).sum()) if len(d) else 0      # (the file holds whole centimetres, and its middle is its own: under half an inch is that alone)
    cause = ""
    if m.any():      # (what own-heights does is a slow sheet a walk, up and down alone: near dots of one walk then move alike. Asked of these very dots, a yard square a walk, and still no proof)
        x = DA["P"][ua[ia[i]]]; q_ = np.unique(np.c_[qa[ia[i]]["f0"], np.floor(x[:, :2] / .9144)].astype(np.int64), axis=0, return_inverse=True)[1].ravel(); o = np.argsort(q_, kind="stable"); cut = np.split(d[o, 2], np.flatnonzero(np.diff(q_[o])) + 1); like = np.concatenate([np.abs(c_ - np.median(c_)) <= .5 / IN + 1e-6 for c_ in cut if len(c_) >= 3] or [np.zeros(0, bool)]); word = [bool(D.get("heights")) for D in (DA, DB)]; out["alike"] = float(like.mean()) if len(like) else None
        cause = ("LIKELY own-heights, in the 3D file alone, which sets each walk's slow height by all its dots: both maps have that word, no dot moved sideways, and the dots of one walk in one square yard moved alike, to half an inch, in " + f"{100 * like.mean():.0f}%. Likely, not proved: both maps made without that word would prove it" if all(word) and not side and len(like) and like.mean() >= .9 else "THE CAUSE IS NOT KNOWN: " + "; ".join([*(["own-heights, which moves dots up and down alone, is not in both maps"] if not all(word) else []), *([f"{side:,} moved sideways, and own-heights moves none so"] if side else []), *(["the dots of one walk in one square yard " + (f"moved alike in {100 * like.mean():.0f}% only" if len(like) else "are too few to ask")] if not len(like) or like.mean() < .9 else [])]))
    off = np.median(d, 0) if len(d) else np.zeros(3); out["moved"] = dict(raw=[len(ua), len(ub)], both=len(d), moved=int(m.sum()), side=side, most=float(e.max()) if len(e) else 0.); v = "NOT TOLD" if len(d) < 1000 else "FAILS" if m.any() else "HOLDS"; z = np.linalg.norm(d[m], axis=1) * IN
    say(f"  NO RAW DOT MOVED, {b} beside {a}: {v}. {len(ua):,} raw dots of ground and walls in {a}, {len(ub):,} in {b} (the map keeps one dot a small cube for all its walks together, so another dot may hold a raw one's place); the same cell in both {len(d):,}, moved by more than half an inch {int(m.sum()):,}" + (f" ({side:,} of them sideways, the rest up or down alone), by {np.percentile(z, 50):.1f} / {np.percentile(z, 95):.1f} in at 50 / 95 of 100; all of them together {' / '.join(f'{x * IN:+.1f}' for x in off)} in east / north / up. The raw grids themselves are not touched by fill= (it sums them). {cause}" if m.any() else "") + "."); return out


# ---------------------------------------------------------------- 6.118 (7)'s table, line by line

BARS = dict(haze=(.80, .90), far=1.05, ground=1.02, right=40, false=28, wall=3, cover=.97, thin=.97, things=300)      # docs/TWIN-TUNING.md 6.118 (7), as 6.119 (7) takes it over: no number moved
WORDS = ("HOLDS", "FAILS", "NOT TOLD")
num = lambda s: float(s.replace(",", ""))      # noqa: E731


def heard(texts, B, A):
    """What the logs say of B beside A -> ({line: the least and the most it can be as printed, and how it is told}, {line: why it is not told though it is there}, what else is to be said, {what B is as a map}). Only what is there; what two logs tell differently is not told"""
    import own_heights_judge as OJ
    G, bad, odd, made = {}, {}, [], {}; N, F = r"([\d,]+)", r"([\d.]+)"; HAZE = ("haze", "end", "far")
    spoil = lambda ks, why: [bad.setdefault(k, why) for k in ks]  # noqa: E731

    def one(k, v, *ks):
        if k in G and G[k] != v:
            spoil(ks or (k,), "the logs tell it twice, and not the same")
        G.setdefault(k, v)
    for t in texts:
        sec = beside = who = None
        for l_ in t.splitlines():
            l_ = re.sub(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l_)
            if m := re.match(r"== ([a-z0-9]{1,20})$", l_):
                sec = who = m[1]; beside = None
            elif m := re.search(r": ([a-z0-9]{1,20}), set against ([a-z0-9]{1,20})\.", l_):
                beside = m.groups(); who = m[1]
            elif m := re.match(rf"\s+({A}|{B}): THE HAZE COUNT {N} dots .*?; over 36 to 60 in off {N};", l_):
                one(f"counts {m[1]}", (num(m[2]), num(m[3])), *HAZE)
                if "VOID" in l_:
                    spoil((*HAZE, "cover"), f"the haze count of {m[1]} is VOID by its own line")
                if m[1] == B and (q := re.search(rf"\. OF {A}'s: the haze {F} \(90% of the draws {F} to {F};(.*?)the 36 to 60 {F} (.*?)\. In no rule", l_)):
                    one("printed", tuple(map(float, (q[1], q[3], q[5]))), *HAZE)
                    if "TOO FEW" in q[4]:
                        spoil(("haze", "end"), "TOO FEW to lean on, by its own line")
                    if "TOO FEW" in q[6]:
                        spoil(("far",), "TOO FEW to lean on, by its own line")
                    if "FALL ON EITHER SIDE" in l_ and not odd:
                        odd.append("the two ways of taking the walls' middles fall on either side of a bar, by the haze count's own line")
            elif m := re.match(rf"\s+{B}, COVER: .*?KEPT, 6\.118 \(7\)'s side count.*?of {A}'s {N} {F}% keep one", l_):
                one("kept", (num(m[1]), float(m[2])), "cover")
            elif m := re.match(rf"\s+IN FULL, {B} beside {A}, .*?: " + ", ".join(rf"{re.escape(n)} {F}" for _, n in FULL) + r"\.", l_):
                one("full", tuple(map(float, m.groups())), *(k for k, _ in FULL))
            elif (m := re.match(rf"\s+({A}|{B}): 6\.109, in at", l_)) and (q := re.search(r"every ground dot " + OJ.N3, l_)):
                one(f"ground {m[1]}", float(q[2]), "ground")
            elif (m := re.search(OJ.LINES[0][1], l_)) and who in (A, B):
                one(f"right {who}", num(m[1]), "right"); one(f"false {who}", num(m[2]), "false")
            elif m := re.match(rf"\s+{B} beside {A}: thin things of the twin .*? there, {N}, and still here {N} ", l_):
                one("thin", (num(m[1]), num(m[2])))
            elif m := re.match(rf"\s+NO RAW DOT MOVED, {B} beside {A}: (HOLDS|FAILS|NOT TOLD)\. .*?the same cell in both {N}, moved by more than half an inch {N}(?: \(([\d,]+) of them sideways)?", l_):
                one("moved", (m[1], num(m[2]), num(m[3]), num(m[4] or "0")))
            elif (m := re.search(rf"M4, THE WALLS: .*? solid {N} -> {N} \(", l_)) and beside == (B, A):      # (shapes why=split prints one map beside one; its line of the walls holds both numbers)
                one("wall", (num(m[1]), num(m[2])))
            elif re.match(r"\s+WHOSE THE GAIN IS: ", l_) and l_.strip() not in odd:
                odd.append(l_.strip().rstrip("."))
            elif (m := re.match(r"MADE WITH: (.*?)(?:, filled depth on buildings from \[(.*)\])?$", l_)) and sec in (A, B):      # (the words in any order)
                made[f"with {sec}"] = re.sub(r"\[(.*?)\]", lambda q: f"[{' '.join(sorted(q[1].split()))}]", m[1]); made[f"fill {sec}"] = m[2]
            elif (m := re.match(r"fill=: THE JUDGE OF THE FIVE SAYS (.*?)\. New", l_)) and sec == B:
                made.update(word=m[1], six="NOT THE SIX WALKS" not in l_, part=PARTLY in l_)
    # each line as the least and the most it can be: whole counts first, then five figures, then the rounded ones; all that are there must agree
    H, r = {}, lambda v, h: (v - h, v + h); V, (ca, cb), (ga, gb), (ra, rb), (fa, fb) = {k: [] for k in ("haze", "end", "far", "ground", "cover")}, *((G.get(f"{k} {A}"), G.get(f"{k} {B}")) for k in ("counts", "ground", "right", "false"))
    if ca and cb:
        [V[k].append(r(cb[q] / ca[q], 1e-12)) for q, k in enumerate(("haze", "far")) if ca[q]]
    [V[k].append(r(v / (100 if k == "cover" else 1), (5.1e-8 if k == "cover" else 5.1e-6))) for (k, _), v in zip(FULL, G.get("full", ()))]; [V[k].append(r(v, 5.1e-4)) for k, v in zip(HAZE, G.get("printed", ()))]
    if ga is not None and gb is not None:
        V["ground"].append(((gb - .0051) / max(ga + .0051, 1e-9), (gb + .0051) / max(ga - .0051, 1e-9)))
    if "kept" in G:
        V["cover"].append(r(G["kept"][1] / 100, 5.1e-5))
    for k, v in V.items():
        if v and max(x for x, _ in v) > min(y for _, y in v) + 1e-9:
            spoil((k,), "the figures of these logs do not agree with each other")
        if v:
            H[k] = (*v[0], f"{100 * sum(v[0]) / 2:.3f}% of {G['kept'][0]:,.0f}" if k == "cover" and "kept" in G else f"{100 * sum(v[0]) / 2:.3f}%" if k == "cover" else f"{sum(v[0]) / 2:.5f}" if v[0][1] - v[0][0] < 1e-4 else f"{sum(v[0]) / 2:.3f}")
    if "ground" in H and ga is not None and gb is not None:
        H["ground"] = (*H["ground"][:2], f"{ga:.2f} -> {gb:.2f} in, {H['ground'][2]}")
    for k, a, b, d in (("right", ra, rb, 1), ("false", fa, fb, -1)):
        if a is not None and b is not None:
            H[k] = (d * (a - b),) * 2 + (f"{a:,.0f} -> {b:,.0f}, {b - a:+,.0f}",)
    if "wall" in G:
        a, b = G["wall"]; H["wall"] = (a - b, a - b, f"{a:,.0f} -> {b:,.0f} squares, {b - a:+,.0f}")
    if "thin" in G:
        a, b = G["thin"]; H["thin"] = (b / max(a, 1),) * 2 + (f"{b:,.0f} of {a:,.0f}, {100 * b / max(a, 1):.3f}%",); a >= BARS["things"] or spoil(("thin",), f"{a:,.0f} thin things, and {BARS['things']} are wanted")
    if "moved" in G:
        H["moved"] = G["moved"]
    return H, bad, odd, made


def table(B, A, texts, judge=None, say=say):
    """-> the line of the table it comes to"""
    import wall_five as WF
    H, spoilt, odd, made = heard(texts, B, A); got = {}; K = BARS
    say(f"6.118 (7)'s TABLE, {B} OVER {A} (docs/TWIN-TUNING.md; taken over whole by 6.119 (7), no number moved). Out of the logs; what is not in them is not told, and never filled in.")

    def line(k, what, ok, where):
        v = H.get(k); a, b = (ok(v[0]), ok(v[1])) if v else (0, 0); w = got[k] = WORDS[2] if not v or k in spoilt or a != b else WORDS[0] if a else WORDS[1]
        say(f"  {w:8s} {what}: " + (f"in none of these logs; it is told by {where}" if not v else v[2] + (f"; {spoilt[k]}" if k in spoilt else "; on the bar itself, to the last figure these logs print (dots fill=yes prints five)" if a != b else "")))
    line("haze", f"the haze, {K['haze'][0]:.2f} or less", lambda x: x <= K["haze"][0] + 1e-9, "dots"); line("end", "its bad end over 400 draws of the walls, under 1", lambda x: x < 1, "dots"); line("far", f"36 to 60 in off, {K['far']} or less", lambda x: x <= K["far"] + 1e-9, "dots")
    say("  the side counts (40, 28 and 3 were set for seven walks; what chance does with six is not known to be the same):")
    line("ground", f"ground at 80, {K['ground']} or less", lambda x: x <= K["ground"] + 1e-9, "dots"); line("right", f"fused right down by {K['right']} at most", lambda x: x <= K["right"], "score"); line("false", f"fused false up by {K['false']} at most", lambda x: x <= K["false"], "score"); line("wall", f"true wall down by {K['wall']} at most", lambda x: x <= K["wall"], f"shapes why=split made={B} beside={A}")
    line("cover", "97% of the twin's wall squares with a dot within 6 in keep one", lambda x: x >= K["cover"] - 1e-9, "dots"); line("thin", "97% of the thin things kept", lambda x: x >= K["thin"] - 1e-9, "dots hang=yes")
    v = H.get("moved"); got["moved"] = v[0] if v and "moved" not in spoilt else WORDS[2]; say(f"  {got['moved']:8s} no raw dot moved: " + (f"{v[2]:,.0f} moved of {v[1]:,.0f} seen in both" + (f", {v[3]:,.0f} of them sideways" if v[2] else "") + (f"; {spoilt['moved']}" if "moved" in spoilt else "") if v else "in none of these logs; it is told by dots fill=yes, both maps made with the study word dot-from"))
    names = dict(end="the haze's bad end", far="36 to 60 in", ground="ground", right="fused right", false="fused false", wall="true wall", cover="wall squares", thin="thin things", moved="raw dots"); bad, lost = ([names[k] for k in names if got[k] == w] for w in (WORDS[1], WORDS[2])); h = H.get("haze"); far = h and (h[0] > K["haze"][1] + 1e-9, h[1] > K["haze"][1] + 1e-9)
    w = (judge or {}).get("word") or made.get("word"); lost += [] if "word" in made else [f"that {B} is a map of the six walks with new depth in it (the log of its making)"]
    # what makes it no map for this table, whatever its numbers
    no = [x for x, b in ((f"the judge of the five says {w}, and no map was to be made", bool(w) and w not in (WF.MAPS, WF.VIEW)), (f"the judge's file says {w} and the map was made on {made.get('word')}", bool(made.get("word")) and w != made["word"]), (f"{B} is not of the six walks of 6.119 (7)", made.get("six") is False), (f"{B} has a part of the new depth left out on purpose", bool(made.get("part"))),
                         (f"{B} and {A} were not made with the same words", f"with {A}" in made and f"with {B}" in made and made[f"with {A}"] != made[f"with {B}"]), (f"{A} has new depth in it too", bool(made.get(f"fill {A}")))) if b]
    if no:
        word, why = "NOT TOLD", f"this table decides nothing here: {'; '.join(no)}"
    elif h is None or "haze" in spoilt or got["haze"] == WORDS[2] or far[0] != far[1]:
        word, why = "NOT TOLD", "the haze is not told: " + ("it is not in these logs" if h is None else spoilt.get("haze") or "it is on a bar itself, and rounded")
    elif far[0]:
        word, why = "CLOSED", f"over {K['haze'][1]:.2f}"
    elif got["haze"] == WORDS[1]:
        word, why = "A ROW", f"over {K['haze'][0]:.2f} up to {K['haze'][1]:.2f}: docs/SMALL-GAINS.md, for the next joint map"
    elif bad:
        word, why = "THE CAUSE FIRST", f"{K['haze'][0]:.2f} or less, but missed: {', '.join(bad)}. Not closed and not live: is it real, is it chance; then it is shown with that said" + (f"; not told yet: {', '.join(lost)}" if lost else "")
    elif lost:
        word, why = "NOT TOLD", f"{K['haze'][0]:.2f} or less and nothing missed so far, but not told yet: {', '.join(lost)}"
    else:
        word, why = "SHOWN", "all of the first line holds: the owner's look at both views"
    for s in odd:
        say(f"  BESIDE IT: {s}.")
    say(f"THE LINE OF THE TABLE: {word}: {why}." + (f" {TRIAL}." if w == WF.VIEW and word != "CLOSED" else "") + (" The judge of the five's file was not given: whether this is a map or a trial view is not told." if not w else "") + " Nothing goes live without the owner's yes."); return word, got


# ---------------------------------------------------------------- self-test of the pieces; the yard is fill_learnt_yard.py

def selftest(say=say):
    """The table on made-up logs: each of its lines once, each missed by itself, a hair past its bar, VOID, too few, told twice; a map that is no map for it"""
    def haze(b=7800, hi=.9, far=1010, a=10000, fa=1000, void="", few="", ffew="", own=True, full=True, g=5.09, c=97.5):
        L = [f"  a1: THE HAZE COUNT {a:,} dots over 6 to 36 in off, on 20 walls; over 36 to 60 in off {fa:,}; 6 in off at most 900."] * own; L.append(f"  b1: THE HAZE COUNT {b:,} dots over 6 to 36 in off, on 20 walls; over 36 to 60 in off {far:,}; 6 in off at most 900{void}. OF a1's: the haze {b / a:.3f} (90% of the draws 0.700 to {hi:.3f}; under 1 in 99.0%){few}; the 36 to 60 {far / fa:.3f} (90% of the draws 0.900 to 1.100; under 1 in 40.0%){ffew}. In no rule: each wall counted once.")
        return "\n".join(L + [f"  IN FULL, b1 beside a1, so that no bar is met by rounding: haze {b / a:.5f}, its bad end {hi:.5f}, 36 to 60 in {far / fa:.5f}, ground at 80 {g / 5:.5f}, cover, %, {c:.5f}."] * full)
    cover = lambda p=97.5: f"  b1, COVER: of the twin's 2,299 seen square feet on 21 walls 82% have one. KEPT, 6.118 (7)'s side count, the dots as they stand, nothing taken out: of a1's 1,759 {p:.2f}% keep one; walls"  # noqa: E731
    at = lambda m, g: f"  {m}: 6.109, in at 50 / 80 / 95 of 100: every ground dot 2.00 / {g:.2f} / 9.00 (300,000); every wall dot 9.00 / 20.00 / 30.00 (100,000); THE MIDDLE A SQUARE FOOT of ground, 5 dots or more in it 1.00 / 2.00 / 5.00 (6,000 squares)"  # noqa: E731
    fused = lambda m, r, f: f"== {m}\n  THE FUSED MODEL, everything it holds but roofs: 523,068 cells, 1.1% seen by the twin (in 47 zones): right {r:,}, FALSE {f:,} = 11%"  # noqa: E731
    wall = lambda a, b: f"WHAT MADE THE FALSE SOLID (docs): b1, set against a1.\n   M4, THE WALLS: false solid past them 212 -> 203 sq ft (5 more at the most); of the squares the twin's walls stand on, solid {a} -> {b} (2% lost at the most): HOLDS."  # noqa: E731
    thin = lambda a, b: f"  b1 beside a1: thin things of the twin (4 in boxes) with a bold dot within 6 in there, {a:,}, and still here {b:,} (97% of 300): M2's second half HOLDS."  # noqa: E731
    moved = lambda w="HOLDS", n=0: f"  NO RAW DOT MOVED, b1 beside a1: {w}. 9,000 raw dots of ground and walls in a1, 9,100 in b1 (x); the same cell in both 8,000, moved by more than half an inch {n}."  # noqa: E731
    with_ = lambda x="default tops": f"MADE WITH: turned back [nothing], on trial [nothing], grids mended [newhush], study words [{x}], 6 walks"  # noqa: E731
    MADE = "== a1\n" + with_("tops default") + "\n== b1\nfill=: THE JUDGE OF THE FIVE SAYS {}. New depth for 6 of the map's 6 walks{}.\n" + with_("default{}") + ", filled depth on buildings from [fn1+lt1]\n== c1\nfill=: THE JUDGE OF THE FIVE SAYS {}. New depth for 5 of the map's 6 walks. " + PARTLY + "."

    def log(h=None, c=97.5, g=(5., 5.09), r=(4983, 4943), f=(590, 618), w=(119, 116), t=(2911, 2824), m=moved(), word="THE MAPS", six="", study=" tops", **k):
        L = [MADE.format(word, six, study, word), "\n".join((at("a1", g[0]), at("b1", g[1]), h or haze(g=g[1], c=c, **k), cover(c), m)), fused("a1", r[0], f[0]) + "\n" + fused("b1", r[1], f[1]), wall(*w), thin(*t)]; return [re.sub(r"(?m)^", "2027-01-01T07:00:00.1234567Z ", v) for v in L]
    J = dict(word="THE MAPS"); q = lambda L, j=J: table("b1", "a1", L, j, say=lambda s: None)  # noqa: E731
    w, got = table("b1", "a1", log(), J, say); assert w == "SHOWN" and set(got.values()) == {"HOLDS"}, (w, got)
    assert q(log(b=8500))[0] == "A ROW" and q(log(b=9500, hi=1.02))[0] == "CLOSED" and q(log(b=9000))[0] == "A ROW"
    for k, kw in (("end", dict(hi=1.002)), ("far", dict(far=1060)), ("ground", dict(g=(5., 5.11))), ("right", dict(r=(4983, 4942))), ("false", dict(f=(590, 619))), ("wall", dict(w=(119, 115))), ("cover", dict(c=96.99)), ("thin", dict(t=(2911, 2823))), ("moved", dict(m=moved("FAILS", 4)))):
        w, got = q(log(**kw)); assert w == "THE CAUSE FIRST" and [a for a, b in got.items() if b == "FAILS"] == [k], (k, w, got)
    # a hair past a bar: by the counts and the five figures it fails; where there are only rounded ones it is not told, and never holds
    f_ = lambda L: {a for a, b in L[1].items() if b == "FAILS"}; n_ = lambda L: {a for a, b in L[1].items() if b == "NOT TOLD"}; A = dict(b=80040, a=100000)  # noqa: E731
    x = q(log(**A)); assert f_(x) == {"haze"} and x[0] == "A ROW"; x = q(log(**A, own=False)); assert f_(x) == {"haze"}; x = q(log(**A, own=False, full=False)); assert n_(x) >= {"haze"} and x[0] == "NOT TOLD"; x = q(log(b=90040, a=100000, own=False, full=False)); assert x[0] == "NOT TOLD"
    x = q(log(far=10504, fa=10000)); assert f_(x) == {"far"} and x[0] == "THE CAUSE FIRST"; x = q(log(hi=.99996, full=False)); assert n_(x) == {"end", "ground"} and x[0] == "NOT TOLD"; x = q(log(c=96.996)); assert f_(x) == {"cover"}; x = q(log(c=96.996, full=False)); assert "cover" in n_(x)
    # VOID, too few, and two logs that tell it differently, in either order
    for kw, lost in ((dict(void=". VOID: the dots within 36 in are NOT the ones the lines above had"), {"haze", "end", "far", "cover"}), (dict(few=", TOO FEW to lean on (50 dots, 10 walls)"), {"haze", "end"}), (dict(ffew=", TOO FEW to lean on (50 dots, 10 walls)"), {"far"})):
        x = q(log(**kw)); assert x[0] == "NOT TOLD" and n_(x) == lost, (kw, x)
    for kw, lost in ((dict(b=9500), {"haze"}), (dict(r=(4983, 4000)), {"right"}), (dict(f=(590, 700)), {"false"}), (dict(w=(119, 90)), {"wall"}), (dict(t=(2911, 2000)), {"thin"}), (dict(m=moved("FAILS", 9)), {"moved"}), (dict(g=(5., 5.5)), {"ground"})):
        for L in (log() + log(**kw), log(**kw) + log()):
            x = q(L); assert x[0] == "NOT TOLD" and lost <= n_(x) and not f_(x), (kw, x)
    assert q(log() + log())[0] == "SHOWN"
    for n, lost in ((1, {"haze", "end", "far", "ground", "cover", "moved"}), (2, {"right", "false"}), (3, {"wall"}), (4, {"thin"})):
        L = log(); del L[n]; x = q(L); assert x[0] == "NOT TOLD" and n_(x) == lost, (n, x)
    assert n_(q(log(t=(200, 200)))) == {"thin"} and n_(q([v.replace("set against a1", "set against c1") for v in log()])) == {"wall"} and q(log()[1:])[0] == "NOT TOLD"
    # no map for this table, whatever its numbers
    for L, j, why in ((log(), dict(word="CLOSED"), "the judge of the five says CLOSED"), (log(six=". NOT THE SIX WALKS OF 6.119 (7): no map to judge by its table"), J, "not of the six walks"), (log(six=". " + PARTLY), J, "left out on purpose"), (log(study=" tops own-heights"), J, "not made with the same words")):
        S = []; assert table("b1", "a1", L, j, S.append)[0] == "NOT TOLD" and why in S[-1], (why, S[-1])
    V = "A TRIAL VIEW, NOT PASSED"; S = []; assert table("b1", "a1", log(word=V), dict(word=V), S.append)[0] == "SHOWN" and TRIAL in S[-1] and all(len(s) < 890 for s in S), S; S = []; table("b1", "a1", log()[1:], None, S.append); assert "not given" in S[-1]
    # what make_words.py knows and does not
    import make_words as MW; K = MW.known(); assert not MW.odd(dict(old="castscale+pool+smallseen+treeagree", new="plantfar=33+neverasked+skyroofs+terrace+bytime+walkonly=8+thinwall=.7+lens=1.02", study="default+asked-share+tops+ground-under=sheet+step-tilt+ceil-agree+ceil-asked+roof-open+built-on-map-plants+tree-green+box-shapes+small-seen+own-heights+dot-from+tree-agree=4+own-line+surface+deck-level=why"), K); x = dict(old="castscal+small-seen", new="nosuch+plantfr=33", study="dot-form+own-height+step-tlt"); assert len(MW.odd(x, K)) == 7, MW.odd(x, K)
    # the numbers here are the files' they are taken from
    T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "surfaces.py")).read(); import wall_marks as WM; assert f"CAST_CONF = {CONF} " in T and "hole = ~((dist > 0.4) & (conf >= CAST_CONF)) & (sdist > 0.4) & (sdist <= min(reach, FILL_M)) & (lab < 12) & sure" in T and NEW == WM.COULD["newest"] and WM.KNOBS["least"] == LEAST and WM.KNOBS["sure"] == CONF and len(WM.OLDER) == 5, "surfaces.py or the judge reads a filled cell another way now"
    say("fill_learnt selftest OK: the table's lines, each missed by itself and by a hair, VOID, too few, told twice, what is wanting, no map for it; the words of a map")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if a[:1] == ["may"] and len(a) > 2:
        return may(a[1], a[2:])
    if a[:1] == ["lay"] and len(a) > 3:
        return lay(a[1], a[2], a[3:])
    if a[:1] == ["split"] and len(a) >= 5:
        from tune_clean import Clean
        return split(Clean(a[1]), np.array(json.load(open(a[2]))["M"], float).reshape(4, 4), [tuple(v.split("=", 1)) for v in a[3:]])
    if a[:1] == ["table"] and len(a) > 3:
        J, L = None, []
        for f in a[3:]:
            s = open(f, errors="replace").read()
            try:
                d = json.loads(s); J = d if isinstance(d, dict) and "word" in d else J
            except ValueError:
                L.append(s)
        return table(a[1], a[2], L, J)
    say(__doc__); raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
