#!/usr/bin/env python3
"""
THE MADE-UP LOT OF fill= (docs/TWIN-TUNING.md 6.119 (7), (14); fill_learnt.py): three walks past one wall, on files as the pack, the raw walks, the mender and the nets leave them, put through tune-make.sh WHOLE, then the twin's split. It proves the code, and no number of a lot.
  python -I scan/tools/fill_learnt_yard.py                 about a minute on two cores
  BESIDE=<another checkout>   and that one's tune-make.sh and files against this one's with no fill=, every file to the byte but for the hour written in the 3D file
"""
import gzip
import hashlib
import json
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from multiprocessing.pool import ThreadPool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT = .3048
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUNDLE = "mend={},new=plantfar=33,far=25:-1:never,sky=2:15:30,study=default+asked-share+tops+ground-under=sheet+step-tilt+ceil-agree+ceil-asked+roof-open+built-on-map-plants+tree-green+box-shapes+small-seen+own-heights"      # (the words of the bench's maps nj4, mend=yes, and nj10, mend=newhush)
IDS = ("1798666624082", "1796674435810", "1796247961444")      # (the newest, one of the five in order, one whose own marks say no: names the rule knows, on made-up walks)
LAID = ((.7, 12., -7., .96, 1.5 * FT), (-.4, 12.3, -6.8, 1.03, 1.2 * FT), (2.1, 11.8, -7.1, 1., 1.6 * FT))      # (each walk in a frame of its own, and of its own size)


def lot(d):
    """The folder a map is made in -> {walk: its photos}"""
    import wall_marks as WM
    import wall_marks_yard as MY
    with mp.get_context("fork").Pool(2) as X:
        G = X.map(MY.taken, [("windows", Z, yaw, 1, 1., 2.2, t, 15) for Z, yaw, t in ((14, 0, 0.), (9.5, 0, 30.), (14, 20, 0.), (17, 0, 30.), (15, 0, 0.), (19, -15, 30.))], chunksize=1)
    at = os.path.join(d, "at"); os.makedirs(at); out = {}
    for q, i in enumerate(IDS):
        s = os.path.join(d, f"s{q}"); os.makedirs(s); raw, made, tw = MY.on_files(s, [g[0] for g in G[2 * q:2 * q + 2]], laid=LAID[q]); ph = [p for g in G[2 * q:2 * q + 2] for p in g[0]]; to = f"{at}/raw-{i}"; n = os.path.getsize(f"{raw}/cloud-0000.bin") // 24; l_ = np.zeros((n, 4), np.uint8); l_[:, 0] = 7; l_.tofile(f"{raw}/labels-0000.bin"); json.dump(dict(marks=[]), open(f"{raw}/live.json", "w"))
        K = json.load(open(f"{raw}/keys-0000.json")); [k["proj"].__setitem__(slice(10, 15, 4), [-101 / 99, -200 / 99]) for k in K]; json.dump(K, open(f"{raw}/keys-0000.json", "w"))      # (a lens with an end to its far side, 1 to 100 m, as the phone's: the yard's own has none, and surfaces.py asks it)
        for k, p in enumerate(ph):      # (ARCore's own labels too, and the second labeller's: what surfaces.py reads of a built cell)
            b = np.fromfile(f"{raw}/key-{k:04d}.sem", np.uint8); b = b[:4 + 72 * 128]; on = p["lab"].ravel() == 1; sky = p["lab"].ravel() == 4; np.r_[b[:4], np.where(on, 2, np.where(sky, 0, 6)).astype(np.uint8), np.where(sky, 0, 255).astype(np.uint8)].tofile(f"{raw}/key-{k:04d}.sem"); np.r_[b[:4], np.where(on, 8, np.where(sky, 0, 1)).astype(np.uint8)].tofile(f"{raw}/key-{k:04d}.ade")
        shutil.copytree(raw, f"{at}/m1-{i}"); os.makedirs(f"{at}/mend2-{i}"); ways = {}
        for k in range(len(ph)):      # (the mender: the same grids; the last photo's filled one and the one before's raw one lie on no moment near their own; the first three's filled ones were not put back into their pictures, so the bars did not ask those photos)
            for e in ("rdepth", "sdepth", "sem"):
                shutil.copy(f"{raw}/key-{k:04d}.{e}", f"{at}/mend2-{i}/")
            ways[f"key-{k:04d}.jpg"] = dict(rdepth="its own", sdepth="its own") | (dict(sdepth="unlike every moment") if k == len(ph) - 1 else dict(rdepth="unlike every moment", sdepth="unlike every moment") if k == len(ph) - 2 else {})
        K = json.load(open(f"{raw}/keys-0000.json")); [k.update(left=["sdepth"]) for k in K[:3]]; json.dump(K, open(f"{at}/mend2-{i}/keys-0000.json", "w")); json.dump(ways, open(f"{at}/mend2-{i}/ways.json", "w")); shutil.copytree(f"{at}/mend2-{i}", f"{at}/mend-{i}")
        shutil.move(raw, to); [os.remove(f"{to}/{f}") for f in os.listdir(to) if re.search(r"\.(jpg|sem|ade|yk|rdepth|sdepth)$", f)]      # (the raw parts are kept without the photos, which the pack has)
        r = np.random.default_rng(q); net = f"{at}/learnt-{i}"; os.makedirs(net)
        for k, p in enumerate(ph[:-3] if q else ph):      # (the net's: the wall where it is, 2% off a photo, where photos near in time bear it out: the left two thirds; three photos have no file)
            z = np.where((p["lab"] == 1) & (np.arange(72) < 48) & (p["sm"] < 30), p["true"] * np.exp(r.normal(0, .02)), 0.) * FT / LAID[q][3] * 1000; np.r_[np.array([72, 128], "<u2"), np.clip(np.nan_to_num(z), 0, 65000).astype("<u2").ravel()].astype("<u2").tofile(f"{net}/key-{k:04d}.mnear")
        json.dump(dict(v=1, walk=i, dry=None, sum=WM.LEARNT["sum"], commit=WM.LEARNT["code"] + "0" * 33, stop=None, knobs=dict(close=q > 0), photos=[f"key-{k:04d}" for k in range(len(ph))]), open(f"{net}/learnt.json", "w")); out[i] = ph
    json.dump(dict(run="lt1", asked=""), open(f"{at}/learnt-ran-{IDS[0]}.json", "w")); json.dump(dict(verdict="CLOSED"), open(f"{at}/learnt-word-{IDS[0]}.json", "w")); [json.dump(dict(run="fn1", word="IN ORDER"), open(f"{at}/five-ran-{i}.json", "w")) for i in IDS[1:]]; kept(at)
    shutil.copy(f"{made}/lidar-built.json", f"{at}/m1-lidar.json"); json.dump({}, open(f"{at}/m1-{IDS[0]}/meta.json", "w")); json.dump({}, open(f"{at}/m1-edits.json", "w")); open(f"{at}/m1-dirs.txt", "w").write(" " + " ".join(f"m1-{i}" for i in IDS) + "\n"); return at, tw, out


def twin(tw):
    """wall_marks_yard's clean twin, one wall, with the flat ground under it that the dots' judge asks for, sorted by its squares as a true one is"""
    import tune_clean as TC
    T = TC.Clean(tw[0]); c = np.floor(np.median(T.T["f"]["centre"], 0) / TC.SQ).astype(int); x, z_ = (v.ravel() for v in np.meshgrid(np.arange(c[0] - 60, c[0] + 60), np.arange(c[2] - 60, c[2] + 60), indexing="ij")); k = len(x); z = np.zeros(k); y = z - json.load(open(tw[1]))["M"][11]; zone = lambda n: np.zeros((n, 2), np.int64)  # noqa: E731
    F = dict(T.T["f"], zone=zone(len(T.T["f"]["fold"]))); C = {q: T.T["c"][q] for q in ("face", "state", "lo", "hi")}; TC.write_clean(tw[0], dict(f=F, c=C, g=dict(ix=x, iz=z_, y=y, gx=z, gz=z, lo=y, hi=y, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=np.zeros(k, "u1"), zone=zone(k))), dict(v=1))


def kept(at, word="THE MAPS", **more):
    """The judge's kept file"""
    import wall_marks as WM
    e = {i: dict(cells=9000, trusted=5000, dead=False, K2=dict(ratio=.7, pairs=40, walls=8), K3=dict(ratio=.5, marks=900), out=[]) for i in WM.OLDER}; e[IDS[2]] |= dict(K3=dict(ratio=.91, marks=400), out=["its own K3 0.91"]); json.dump(dict(dict(v=1, word=word, each=e, out=[IDS[2]]), **more), open(f"{at}/five-word.json", "w")); return e


def pythons(d):
    """python and python3 as the maps' steps call them: this very one, its packages with it"""
    b = os.path.join(d, "bin"); os.makedirs(b)
    for p in ("python", "python3"):
        open(f"{b}/{p}", "w").write(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'); os.chmod(f"{b}/{p}", 0o755)


def make(d, at, name, words, tree=HERE, ids=IDS):
    """One map by tree's tune-make.sh in a fresh copy of the folder, as the workflow does -> (its exit, its log, its files, the walks' folders)"""
    w = os.path.join(d, name); shutil.copytree(at, w); [os.symlink(f"{tree}/{f}", f"{w}/{f}") for f in ("scan", "public")]; b = os.path.join(d, "bin")
    q = subprocess.run(["bash", "scan/tools/tune-make.sh", ids[0], "maps-x", *words.replace(",", " ").split()], cwd=w, env=dict(os.environ, PATH=f"{b}:{os.environ['PATH']}", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", NUMBA_NUM_THREADS="2"), capture_output=True, text=True); return q.returncode, q.stdout + q.stderr, f"{w}/maps-x", w


def sums(m):
    """{a map's file: its sum}; the 3D file's without the hour it was written at"""
    O = {}
    for f in sorted(os.listdir(m)):
        b = open(f"{m}/{f}", "rb").read()
        if f == "mapcloud.bin":
            b = re.sub(rb'"at": "[^"]*"', b'"at": ""', gzip.decompress(b), count=1)
        if f.endswith(".npz"):
            with np.load(f"{m}/{f}") as z:
                b = b"".join(k.encode() + np.ascontiguousarray(z[k]).tobytes() for k in sorted(z.files))
        O[f] = hashlib.sha256(b).hexdigest()
    return O


def grids(w, i, end):
    return {f: open(f"{w}/m1-{i}/{f}", "rb").read() for f in sorted(os.listdir(f"{w}/m1-{i}")) if f.endswith(end)}


def main(say=print):
    import eaves  # noqa: F401
    import fill_learnt as FL
    t0 = time.time(); d = tempfile.mkdtemp(prefix="fill-"); W = BUNDLE.format("newhush")
    try:
        at, tw, ph = lot(d); pythons(d); say(f"[{time.time() - t0:3.0f} s] the lot is laid out: {', '.join(str(len(v)) for v in ph.values())} photos")
        some = os.path.join(d, "some"); shutil.copytree(at, some); [os.remove(f"{some}/{f}-{i}/key-0005.{e}") for i in IDS[:2] for f in ("m1", "mend2") for e in ("rdepth", "sdepth", "sem")]      # (the same lot, a photo of two walks' own without its grids: asked below)
        with ThreadPool(2) as X:      # (five maps, two at a time)
            Q = X.map(lambda q: make(d, *q), ((at, "a", W + "+dot-from"), (at, "a0", W), (at, "b", W + "+dot-from,fill=fn1+lt1"), (at, "c", W + "+dot-from,fill=fn1+part"), (some, "new", W.replace("newhush", "new") + ",fill=fn1+lt1")), chunksize=1)
        c, log, A, wa = Q[0]; assert c == 0 and os.path.exists(f"{A}/mapcloud.bin"), log[-3000:]
        c, log0, A0, w0 = Q[1]; assert c == 0, log0[-2000:]; x, y = sums(A), sums(A0); assert x.pop("dot-from.npz") and x == y, [k for k in y if x.get(k) != y[k]]; say(f"[{time.time() - t0:3.0f} s] dot-from: one file more, the other {len(y)} the same to the byte")
        c, logb, B, wb = Q[2]; assert c == 0, logb[-3000:]; [say("    " + l_) for l_ in logb.splitlines() if "fill" in l_ or re.match(r"  \d{13}: \d+ photos|  \d{13}: no new", l_) or "WHICH PHOTO" in l_]
        # what was put, cell by cell: the net's where the map reads a filled value on a building, and nothing else anywhere
        n = 0
        for q, i in enumerate(IDS):
            assert grids(wa, i, ".rdepth") == grids(wb, i, ".rdepth") and grids(wa, i, ".sem") == grids(wb, i, ".sem"); S, Z = grids(wa, i, ".sdepth"), grids(wb, i, ".sdepth"); assert set(S) == set(Z)
            for f in S:
                a, b = (np.frombuffer(v, "<u2") for v in (S[f], Z[f])); p = ph[i][int(f[4:8])]; net = f"{at}/learnt-{i}/{f[:-7]}.mnear"; m = np.fromfile(net, "<u2") if os.path.exists(net) else np.zeros_like(a); z = a[2:] / 1000 * LAID[q][3]; raw = np.frombuffer(grids(wa, i, f[:-7] + ".rdepth")[f[:-7] + ".rdepth"], "<u2")[2:]; hole = ~((raw[:72 * 128] / 1000 * LAID[q][3] > .4) & (raw[72 * 128:] / 255 >= .3)); want = (m[2:] > 0) & (z > .4) & (z < 30 * FT) & (z <= 12) & hole & (p["lab"].ravel() == 1) & (q < 2); assert (b == np.r_[a[:2], np.where(want, m[2:], a[2:])]).all(), (i, f); n += int(want.sum())
            k = len(ph[i]) - 1; assert not np.frombuffer(Z[f"key-{k:04d}.sdepth"], "<u2")[2:].any(), "a grid the mender left out is filled"
        J = json.load(open(f"{B}/fill-said.json")); assert n == sum(w["put"] for w in J["walks"]) > 5000 and J["word"] == "THE MAPS" and not J["trial"] and list(J["none"]) == [IDS[2]] and not os.path.exists(f"{A}/fill-said.json"), (n, J["walks"]); assert not [l_ for l_ in logb.splitlines() if "fill=" in l_ and len(l_) > 889] and not re.search(r"key-\d|/tmp", "\n".join(l_ for l_ in logb.splitlines() if "fill" in l_)); say(f"[{time.time() - t0:3.0f} s] {n:,} cells are the net's, each where it must be; every other cell, every raw grid and every label the same to the byte")
        assert not any(w["bare"] or w["strange"] for w in J["walks"]), J["walks"]
        # a photo of a walk's own whose grids were never kept has nothing to fill, though the net has an answer for it; nor has one that mend=new left without its labels; and the map with the newest walk's new depth left out
        r = Q[4]; assert r[0] == 0 and [w["bare"] for w in json.load(open(f"{r[2]}/fill-said.json"))["walks"]] == [2, 1], r[1][-1500:]; shutil.rmtree(r[3]); shutil.rmtree(some)
        c, logc, C, wc = Q[3]; assert c == 0 and FL.PARTLY in logc and FL.PARTLY not in logb and grids(wc, IDS[0], ".sdepth") == grids(wa, IDS[0], ".sdepth") and grids(wc, IDS[1], ".sdepth") == grids(wb, IDS[1], ".sdepth"), logc[-1500:]; say(f"[{time.time() - t0:3.0f} s] with mend=new too; and +part: the newest walk's grids the phone's, the other's the net's")
        # whose haze, by walk and by sort; the parts add up
        from tune_clean import Clean
        twin(tw); T, M, L = Clean(tw[0]), np.array(json.load(open(tw[1]))["M"]).reshape(4, 4), []; O = FL.split(T, M, [("a", A), ("b", B), ("a0", A0), ("c", C)], lambda s: (L.append(s), say("    " + s))); import tune_dots as TD; tot = [int(TD.haze_of(T, M, D, TD.held(T, M, D))["haze"].sum()) for D in (TD.read(f"{m}/mapcloud.bin") for m in (A, B, C))]
        assert all(len(s) < 890 for s in L) and [sum(v[j] for v in O["walks"].values()) for j in (0, 1)] == tot[:2] and [sum(v[j] for v in O["sorts"].values()) for j in (0, 1)] == tot[:2] and O["whose"] == (tot[0], tot[2], tot[1]) and tot[0] > tot[2] > tot[1] and all(O["walks"][i][1] < .4 * O["walks"][i][0] for i in IDS[:2]) and set(O["sorts"]) == {"0", "1"} and O["moved"]["both"] > 1000 and not O["moved"]["side"], (O, tot)
        # the table reads these very lines: the dots' judge's own print and the split's
        S = []; H = [(n, D, TD.held(T, M, D)) for n, D in (("a", TD.read(f"{A}/mapcloud.bin")), ("b", TD.read(f"{B}/mapcloud.bin")))]; TD.haze(H, T, M, S.append); G, bad, _, made = FL.heard(["== a\n" + log + "\n== b\n" + logb, "\n".join(S + L)], "b", "a"); assert len(H[0][2]["ground"][0]) > 1000 and abs(G["haze"][0] - tot[1] / tot[0]) < 1e-6 and {"end", "far", "ground", "cover", "moved"} <= set(G) and made["six"] is False and not made["part"] and made["with a"] == made["with b"] and made["fill b"] == "fn1+lt1" and not [v for v in bad.values() if "agree" in v or "twice" in v], (G, bad, made)
        S = []; FL.split(T, M, [("a", A), ("b", B)], S.append); assert any("WHOSE THE GAIN IS: NOT TOLD" in s_ for s_ in S)
        # refused, each in one plain line, and nothing made
        no = lambda c, log, m, s: c and s in log and ("REFUSED" in log or "NO MAP" in log) and not os.path.exists(f"{m}/mapcloud.bin") and "Traceback" not in log  # noqa: E731
        for k, word in enumerate(("THE END", "CLOSED", "A ROW", "THE NET IS NOT NEEDED")):
            kept(at, word); word != "THE END" or json.dump(dict(word=word), open(f"{at}/five-word.json", "w")); r = make(d, at, f"r{k}", W + ",fill=fn1+lt1"); assert no(*r[:3], f"the judge of the five says {word}"), r[1]; shutil.rmtree(r[3])
        kept(at); os.rename(f"{at}/five-word.json", f"{at}/x"); r = make(d, at, "r9", W + ",fill=fn1+lt1"); assert no(*r[:3], "has no word kept"), r[1]; os.rename(f"{at}/x", f"{at}/five-word.json"); shutil.rmtree(r[3])
        for k, (words, s) in enumerate(((W + ",fill=fn1", "which fill= does not name"), (W + ",fill=fn1+lt1+fn9", "gives no walk"), (W.replace("newhush", "yes") + ",fill=fn1+lt1", "wants mend=newhush"), (W.replace("newhush", "newall") + ",fill=fn1+lt1", "wants mend=newhush"), (W + ",frozen=yes,fill=fn1+lt1", "wants mend=newhush"), (W + ",fil=fn1+lt1", "does not know the word fil=fn1+lt1"), (W + ",dot-from", "does not know the word dot-from"), (W.replace("newhush", "newhsh"), "mend= wants"), (W + f",only={IDS[2]},fill=fn1", "gives no walk"), (W + ",fill=fn1+lt1+part", "every run of this map is named"), (W + f",only={IDS[0]}+1796674435811", "no walk of this pack"), (W + ",old=castscal", "old=castscal: no such word"), (W.replace("plantfar", "plantfr"), "new=plantfr=33: no such word"), (W + "+dot-form", "study=dot-form: no such word"))):
            r = make(d, at, f"q{k}", words); assert no(*r[:3], s), (words, r[1]); shutil.rmtree(r[3])
        f = f"{at}/learnt-{IDS[1]}/learnt.json"; J = json.load(open(f))
        for more, s in ((dict(walk=IDS[0]), "another walk's"), (dict(sum="0"), "weights"), (dict(knobs={}), "--five"), (dict(dry="truth"), "dry run"), (dict(stop="x"), "stopped early")):
            json.dump(J | more, open(f, "w")); r = make(d, at, "v", W + ",fill=fn1+lt1"); assert no(*r[:3], s), r[1]; shutil.rmtree(r[3])
        json.dump(J, open(f, "w")); net = os.path.dirname(f); shutil.copytree(net, f"{d}/net")
        for j, s in (("strange", "are not this walk's here"), ("unit", "which is no walk's own depth")):      # (files under photos the walk has not; depth in another unit)
            [os.rename(f"{net}/{x}", f"{net}/key-9{x[5:]}") if j == "strange" else (np.fromfile(f"{net}/{x}", "<u2") // np.r_[np.ones(2, int), np.full(72 * 128, 3)]).astype("<u2").tofile(f"{net}/{x}") for x in sorted(os.listdir(net)) if x.endswith(".mnear")]; r = make(d, at, "v", W + ",fill=fn1+lt1"); assert no(*r[:3], s), r[1]; shutil.rmtree(r[3]); shutil.rmtree(net); shutil.copytree(f"{d}/net", net)
        kept(at, "A TRIAL VIEW, NOT PASSED"); L = []; FL.may("fn1+lt1", [f"m1-{i}" for i in IDS], at, L.append); assert FL.TRIAL in L[-1] and "NOT THE SIX" in L[-1]
        say(f"[{time.time() - t0:3.0f} s] refused, each with its one line: every word of the judge but two, no word, a run not named or of no use, grids not mended, a word not known, or one inside old=, new=, study= or only=, a net of another walk, files of other photos, another unit, other weights, not the five's rule, a dry or a stopped run")
        if tree := os.environ.get("BESIDE"):
            still = os.path.join(d, "still"); shutil.copytree(at, still); [(shutil.rmtree(f"{still}/m1-{i}"), shutil.copytree(f"{w0}/m1-{i}", f"{still}/m1-{i}")) for i in IDS]      # (a pack as the map's update leaves it, its walks on the map already)
            for words in (W, BUNDLE.format("yes"), "mend=yes,study=default", "mend=new", "", "mend=drop,study=none,lidar=judged", "mend=newall,old=castscale", "frozen=yes", f"mend=no,only={IDS[1]},new=plantfar=33,far=25:-1:never"):
                a, b = (make(d, still if "frozen" in words else at, f"z{j}", words, t) for j, t in enumerate((tree, HERE))); assert a[0] == b[0] == 0 and len(os.listdir(a[2])) > 7, (words, a[1][-900:], b[1][-900:]); x, y = sums(a[2]), sums(b[2]); tell = lambda s: re.sub(r"\d+ s\b|\d+\.\d+ s", "", s); assert x == y and tell(a[1]) == tell(b[1]), (words, [k for k in x | y if x.get(k) != y.get(k)], [l_ for l_ in zip(tell(a[1]).splitlines(), tell(b[1]).splitlines()) if l_[0] != l_[1]][:3]); say(f"    against the other commit, words [{words}]: {len(x)} files and the log the same to the byte"); [shutil.rmtree(v[3]) for v in (a, b)]
        say(f"fill_learnt_yard OK ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True) if not os.environ.get("KEEP") else say(d)


if __name__ == "__main__":
    main()
