#!/usr/bin/env python3
"""
A REPLAY'S PICTURES MADE AS SMALL AS THE WALKS' OWN, AND NAMED BY THE YARD LABELLER (core session, 2026-12-29; docs/TWIN-TUNING.md 6.92 (2) 2 and 5). Bench only: S12 task `names`.
A replay of a full-resolution capture keeps pictures 1080 wide; a walk's are 480. SIFT keeps the best 2,500 marks a photo and a picture over twice as wide spends them on finer grain, and the labeller was judged on the small ones.
So each picture is shrunk BY AREA to the width the walks' pictures have, kept as the app keeps its own (JPEG, 80), and named from that small file. The full one is not touched and stays beside, in raw-<walk>.
The names are what the map's update makes (ground_labels.py's yard part, the same steps; its large labellers are not wanted here and not loaded): key-NNNN.yk for each picture that has raw depth. The self-test runs the update's own code on the same pictures: the same bytes.

    python scan/tools/replay_names.py width <folder with keys-*.json> [more]             the one width of these walks' pictures, on the last line (exit 1: they are not alike)
    python scan/tools/replay_names.py like <a walk's folder out of the study pack> <labeller.onnx> <labeller.json> [n]      n of its pictures named here and held to the names it came with: is this the pack's labeller? (exit 1: no)
    python scan/tools/replay_names.py make <raw-<walk>> <small-<walk>> <labeller.onnx> <labeller.json> <width>
    python scan/tools/replay_names.py --selftest
No key is changed: every reader takes a picture's place in shares of it, or by the key's width over the picture's own (photo_ties.py look, edges.py small), so a small picture under a full key is read rightly as long as its shape is the key's.
Log: counts and shares only.
"""
import glob
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import ground_labels as GL  # noqa: E402

QUALITY = 80                # the app's own (android ArEngine.kt jpegQ)
SHAPE = .02                 # a picture may be this far from its key's shape (photo_ties.py refuses over .05)
ALIKE = .995                # of the cells of the pack's pictures, named the same here: another machine's last figures may turn a cell in a thousand; another labeller turns one in ten
LIKE = 24


def say(s):
    print(s, flush=True)


def keys(d):
    ks = []
    for p in sorted(glob.glob(os.path.join(d, "keys-*.json"))):
        ks += json.load(open(p))
    return sorted(ks, key=lambda k: k["name"])


def session(model):
    import onnxruntime as ort
    return ort.InferenceSession(model, providers=["CPUExecutionProvider"])


def names_of(net, picture, rdepth):
    """ground_labels.py's yard part for one picture: the kind at the middle of each cell of its raw depth's grid -> nx, ny, kinds"""
    from PIL import Image
    r = np.fromfile(rdepth, dtype="<u2", count=2); nx, ny = int(r[0]), int(r[1]); jj, ii = np.mgrid[0:ny, 0:nx]
    img = np.asarray(Image.open(picture).convert("RGB").resize((GL.YARD_W, GL.YARD_H), Image.BILINEAR), np.float32) / 255.0
    x = ((img - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    lab = net.run(None, {"pixels": x})[0][0].argmax(0); h, w = lab.shape
    return nx, ny, lab[np.clip(((jj + 0.5) / ny * h).astype(int), 0, h - 1), np.clip(((ii + 0.5) / nx * w).astype(int), 0, w - 1)]


def write_names(to, nx, ny, yk):
    np.concatenate([np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8), yk.ravel().astype(np.uint8)]).tofile(to)


def width(dirs, say=say):
    """The walks' pictures' one width -> it, or None"""
    n = {}
    for d in dirs:
        for k in keys(d):
            n[int(k["w"])] = n.get(int(k["w"]), 0) + 1
    say("THE WALKS' PICTURES, px wide: " + (", ".join(f"{w}: {c:,}" for w, c in sorted(n.items())) or "none") + ".")
    if len(n) != 1:
        say("NOT ONE WIDTH: which of them is a replay's to be made like?"); return None
    say(str(next(iter(n)))); return next(iter(n))


def like(d, net, kinds, n=LIKE, say=say):
    """Are the names in the pack this labeller's? n of its named pictures, evenly through the walk, named here again -> bool"""
    f = os.path.join(d, "yard-kinds.json"); was = json.load(open(f)) if os.path.exists(f) else None; was = was.get("kinds") if isinstance(was, dict) else was
    F = [p for p in sorted(glob.glob(os.path.join(d, "key-*.yk"))) if os.path.exists(p[:-3] + ".jpg") and os.path.exists(p[:-3] + ".rdepth")]
    if not F:
        say("HELD TO THE PACK: none of its pictures has names, depth and a picture: NOT TOLD whether this is its labeller."); return False
    if was is not None and list(was) != list(kinds):
        say(f"NOT THE PACK'S LABELLER: its list of kinds is another ({len(was)} kinds there, {len(kinds)} here)."); return False
    F = [F[i] for i in np.unique(np.linspace(0, len(F) - 1, min(n, len(F))).astype(int))]; same = of = whole = 0
    for p in F:
        nx, ny, yk = names_of(net, p[:-3] + ".jpg", p[:-3] + ".rdepth"); b = np.fromfile(p, np.uint8); g = np.concatenate([np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8), yk.ravel().astype(np.uint8)])
        if len(b) == len(g):
            same += int((b[4:] == g[4:]).sum()); whole += bool(np.array_equal(b, g))
        of += nx * ny
    ok = same >= ALIKE * of; say(f"HELD TO THE PACK: {len(F)} of its pictures named again: {100 * same / max(1, of):.2f}% of the cells the same, {whole} pictures to the byte{'' if was is not None else ' (no list of kinds beside them)'}. " + ("THE SAME LABELLER." if ok else f"UNDER {100 * ALIKE:.1f}%: NOT THE LABELLER THE PACK WAS NAMED BY.")); return ok


def make(raw, out, net, model_kinds, wide, say=say):
    """-> what was made (counts), written to <out>/small.json too"""
    import cv2
    cv2.setNumThreads(1); meta = json.load(open(os.path.join(raw, "meta.json"))) if os.path.exists(os.path.join(raw, "meta.json")) else {}; ident = os.path.basename(os.path.normpath(raw)).replace("raw-", "")
    if not meta.get("replayOf"):
        raise SystemExit(f"{ident}: its own record does not say that it is a replay. Only a replay is named on the bench: any other walk has the update's names")
    os.makedirs(out, exist_ok=False); N = dict(keys=0, pictures=0, shrunk=0, as_was=0, named=0, no_depth=0, missing=0, unread=0, shape=0); tally = np.zeros(len(model_kinds) + 1, np.int64); sizes = {}
    for k in keys(raw):
        N["keys"] += 1; f = os.path.join(raw, k["name"]); to = os.path.join(out, k["name"])
        if not os.path.exists(f):
            N["missing"] += 1; continue
        g = cv2.imread(f, cv2.IMREAD_COLOR)
        if g is None:
            N["unread"] += 1; continue
        h, w = g.shape[:2]; tall = round(h * wide / w)
        if abs(w / h * k["h"] / k["w"] - 1) > SHAPE:
            N["shape"] += 1; continue               # (turned or cut: its key speaks of another picture)
        if w > wide:
            cv2.imwrite(to, cv2.resize(g, (wide, tall), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, QUALITY]); N["shrunk"] += 1; sizes[wide, tall] = sizes.get((wide, tall), 0) + 1
        else:
            shutil.copy(f, to); N["as_was"] += 1; sizes[w, h] = sizes.get((w, h), 0) + 1
        N["pictures"] += 1; r = f[:-4] + ".rdepth"
        if not os.path.exists(r):
            N["no_depth"] += 1; continue            # (the update names none of these either)
        nx, ny, yk = names_of(net, to, r); write_names(to[:-4] + ".yk", nx, ny, yk); N["named"] += 1; tally += np.bincount(np.minimum(yk.ravel(), len(model_kinds)), minlength=len(tally))
    s = max(1, int(tally.sum())); say(f"  {ident}, a replay of {meta['replayOf']}: {N['keys']:,} keys, {N['pictures']:,} pictures read; {N['shrunk']:,} shrunk by area to " + (", ".join(f"{a} x {b}" for a, b in sorted(sizes)) or "-") + f", {N['as_was']:,} no wider and kept as they were; NAMED {N['named']:,}" + "".join(f"; {N[a]:,} {b}" for a, b in (("no_depth", "with no raw depth, not named (nor does the update)"), ("missing", "keys with no picture"), ("unread", "that are no picture"), ("shape", "not of their key's shape, left out")) if N[a]) + ".")
    say("  Their cells: " + ", ".join(f"{model_kinds[i] if i < len(model_kinds) else 'no kind'} {100 * tally[i] / s:.0f}%" for i in np.argsort(-tally) if 200 * tally[i] >= s) + ".")
    json.dump(dict(v=1, walk=ident, replayOf=meta["replayOf"], width=wide, **N), open(os.path.join(out, "small.json"), "w")); return N


# ---------------------------------------------------------------- self-test

class _Net:
    """A stand-in for the labeller: a kind by the colour of the middle of each 4 px square"""

    def __init__(s, *a, **k):
        s.n = 7

    def run(s, _, q):
        x = q["pixels"]; assert x.shape == (1, 3, GL.YARD_H, GL.YARD_W) and x.dtype == np.float32; v = x[0, :, 2::4, 2::4]; return [np.stack([np.cos(3 * v[0] + i) + np.sin(2 * v[1] * i) + .3 * v[2] * i for i in range(s.n)])[None]]


def _update(d, model, kinds):
    """The update's own code (ground_labels.py main, whole) on a folder, with the labeller's stand-in and none of its large ones"""
    import types
    P = types.SimpleNamespace(from_pretrained=lambda *_a, **_k: types.SimpleNamespace(eval=lambda: types.SimpleNamespace(config=types.SimpleNamespace(id2label={0: "wall"})))); had = {n: sys.modules.get(n) for n in ("torch", "transformers", "onnxruntime")}; was, env = sys.argv, dict(os.environ)
    sys.modules.update(torch=types.SimpleNamespace(set_num_threads=lambda n: None), transformers=types.SimpleNamespace(SegformerForSemanticSegmentation=P, SegformerImageProcessor=P), onnxruntime=types.SimpleNamespace(InferenceSession=_Net)); os.environ.update(YARD_MODEL=model, YARD_KINDS=kinds); sys.argv = ["ground_labels.py", d]
    try:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            assert GL.main() == 0
    finally:
        sys.argv = was; os.environ.clear(); os.environ.update(env)
        for n, m in had.items():
            if m is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = m


def selftest(say=say):
    import tempfile

    import cv2
    g = np.random.default_rng(3); quiet = []; kinds = ["other", "tree", "sky", "building", "grass", "deck", "fence"]
    with tempfile.TemporaryDirectory(prefix="names-") as d:
        raw, small = f"{d}/raw-1000000000009", f"{d}/small-1000000000009"; os.makedirs(raw); json.dump(dict(kinds=kinds), open(f"{d}/yard.json", "w")); open(f"{d}/yard.onnx", "w").write("x"); K = []
        for i in range(6):
            w, h = (1080, 2400) if i != 4 else (480, 1067); n = f"key-{i:04d}"; a = cv2.resize(g.integers(0, 255, (30, 14, 3), np.uint8), (w, h), interpolation=cv2.INTER_CUBIC); K.append(dict(name=f"{n}.jpg", w=1080, h=2400))
            if i == 3:
                a = a[: h // 2]
            if i != 5:
                cv2.imwrite(f"{raw}/{n}.jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 95])
            if i != 2:
                np.r_[np.array([72, 128], "<u2"), np.zeros(72 * 128, "<u2")].astype("<u2").tofile(f"{raw}/{n}.rdepth")
        json.dump(K[:3], open(f"{raw}/keys-0000.json", "w")); json.dump(K[3:], open(f"{raw}/keys-0001.json", "w")); before = {f: open(f"{raw}/{f}", "rb").read() for f in os.listdir(raw)}
        try:
            make(raw, small, _Net(), kinds, 480, quiet.append); raise AssertionError("a walk that says it is no replay was named")
        except SystemExit as x:
            assert "replay" in str(x) and not os.path.exists(small)
        json.dump(dict(replayOf="1000000000001"), open(f"{raw}/meta.json", "w")); N = make(raw, small, _Net(), kinds, 480, quiet.append)
        assert (N["pictures"], N["shrunk"], N["as_was"], N["named"], N["no_depth"], N["missing"], N["shape"]) == (4, 3, 1, 3, 1, 1, 1), N; assert before == {f: open(f"{raw}/{f}", "rb").read() for f in before}, "a full picture was touched"
        s, b = cv2.imread(f"{small}/key-0000.jpg"), cv2.imread(f"{raw}/key-0000.jpg"); assert s.shape == (1067, 480, 3) and np.abs(s[10:-10, 10:-10].astype(float) - cv2.resize(b, (480, 1067), interpolation=cv2.INTER_AREA)[10:-10, 10:-10]).mean() < 4; assert open(f"{small}/key-0004.jpg", "rb").read() == before["key-0004.jpg"]
        # the update's own code on the same small pictures: the same bytes, picture for picture
        up = f"{d}/update"; shutil.copytree(small, up); [os.remove(f) for f in glob.glob(f"{up}/*.yk")]; [shutil.copy(f, up) for f in glob.glob(f"{raw}/*.rdepth") + glob.glob(f"{raw}/keys-*.json")]; _update(up, f"{d}/yard.onnx", f"{d}/yard.json"); A, B = ({os.path.basename(f): open(f, "rb").read() for f in glob.glob(f"{q}/*.yk")} for q in (small, up)); assert len(A) == 3 and A == B and len({bytes(v) for v in A.values()}) == 3 and len(np.unique(np.frombuffer(A["key-0000.yk"], np.uint8)[4:])) > 2, "the names are not the update's"
        # is this the pack's labeller?
        json.dump(dict(kinds=kinds), open(f"{up}/yard-kinds.json", "w")); assert like(up, _Net(), kinds, say=quiet.append); assert not like(up, _Net(), kinds[::-1], say=quiet.append) and "list of kinds" in quiet[-1]; other = _Net(); other.n = 3; assert not like(up, other, kinds, say=quiet.append) and not like(raw, _Net(), kinds, say=quiet.append) and "NOT TOLD" in quiet[-1]
        assert width([raw], quiet.append) == 1080 and quiet[-1] == "1080"; json.dump([dict(name="key-0009.jpg", w=480, h=1067)], open(f"{raw}/keys-0002.json", "w")); assert width([raw], quiet.append) is None and width([d], quiet.append) is None
        # the readers of the pictures take a small one under a full key: the same marks' places, by photo_ties.py's own look
        import photo_ties as PT
        big, lil = (PT.look((f"{q}/key-0000.jpg", None, (), 1080, 2400, PT.KNOBS)) for q in (raw, small))
        if big is not None and lil is not None:
            assert lil[0][:, 0].max() > 600 and lil[0][:, 1].max() > 1300, "a small picture's marks are not in its key's px"
        assert not any("key-" in q or "raw-" in q for q in quiet)
    say(f"replay_names: ok{'' if big is not None and lil is not None else ' (no marks on the made-up pictures: their px not asked)'}")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if a[:1] == ["width"] and len(a) > 1:
        raise SystemExit(0 if width(a[1:]) else 1)
    if a[:1] == ["like"] and len(a) in (4, 5):
        raise SystemExit(0 if like(a[1], session(a[2]), json.load(open(a[3]))["kinds"], int(a[4]) if len(a) > 4 else LIKE) else 1)
    if a[:1] == ["make"] and len(a) == 6:
        kinds = json.load(open(a[4]))["kinds"]; make(a[1], a[2], session(a[3]), kinds, int(a[5])); shutil.copy(a[4], os.path.join(a[2], "yard-kinds.json")); return None
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
