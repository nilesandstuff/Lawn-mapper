"""
THE NET'S NUMBERS FOR THE TAUGHT OUTLINE (core session, 2026-12-30; docs/TWIN-TUNING.md 6.98 (2) 1): got once, held to their sums, kept in the private bucket. BENCH ONLY.

    python -I scan/tools/trunk_weights.py <where to put them, a .safetensors>        run from a checkout's root (it asks scan/tools/tune-r2.mjs)

WHOSE THEY ARE. SegFormer-B2 taught on GOOSE's pictures, as roboticslaburjc-org put it on Hugging Face (repository cross-dataset-visual-offroad-segmentation, "goose-original-light_aug"). Its page says Apache-2.0, but the net began from
NVIDIA's SegFormer weights, whose terms are research and evaluation only. So: RESEARCH ONLY, BENCH ONLY. It is never copied to a site, a Worker, the app or a public place, nor handed on from a workflow, and no layer of the live map may come from it (6.98 (8)).

WHERE THEY COME FROM, in this order:
  1. the file asked for, if it is there already
  2. the private bucket, study/twin-tune/trunknet-<first 8 of its sum>.safetensors, by the bench's own tune-r2.mjs
  3. the original, at ONE revision of that repository, held to its size and its sum BEFORE anything opens it; then opened, written out as plain numbers and put into the bucket, so the next run stops at 2
Whichever way it came, the file counts only if its sha256 is the one trunk_paint.py is frozen to. A bucket that does not answer stops nothing: it is said, and 3 is gone to.

THE ORIGINAL IS A WHOLE MODEL IN A PICKLE, and a pickle can run code when it is opened. So it is opened by torch's own guarded reader (weights_only), and every class it names outside torch's safe list is met with an INERT STAND-IN, made here: it takes what
it is handed and does nothing. No code of the file's makers runs, none of their packages is wanted, and a name from any other package than the five known ones ends it.

THE FILE'S BYTES HANG ON NO PACKAGE'S VERSION. The frozen sum was taken of a file the package safetensors wrote: whole numbers first, then the others, each by name. That order is written out below by hand, so the package is not wanted here, and a newer one cannot change
the sum. Tried 2026-12-30 with the torch the bench pins (2.7.1, CPU): byte for byte the frozen file.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

REPO, AT = "roboticslaburjc-org/cross-dataset-visual-offroad-segmentation", "3d6b190bbf2445deec9731d8bcc8e56494843410"
FILE = "goose-original-light_aug/segformer_mit-b2_8xb1-160k_cityscapes-1024x1024-epoch=epoch=55-step=step=64736-val_miou=val_miou=0.36.pt"
SIZE, SHA = 99229462, "d206da27ab8b5e32f444c7c4f5826da0e8d4efa79b21bb20691aa26743264638"
FROM = ("torch", "mmseg", "mmcv", "mmdet", "mmengine")     # the only packages whose names may stand in the original
KINDS = {"int64": "I64", "float32": "F32"}                 # the only kinds of number in it, in the order they are written


def say(s):
    print(s[:880], flush=True)


def wanted():
    """The sum trunk_paint.py is frozen to: said there, and nowhere else"""
    import trunk_paint
    return trunk_paint.NUM["sha256"]


def sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as r:
        for b in iter(lambda: r.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def right(f, want):
    return os.path.isfile(f) and sha(f) == want


# ---------------------------------------------------------------- the private bucket

def bucket(do, *a):
    """tune-r2.mjs asked -> did it do it. Without the bucket's key it is not asked at all"""
    if not os.environ.get("CLOUDFLARE_API_TOKEN"):
        return False
    try:
        return subprocess.run(["node", "scan/tools/tune-r2.mjs", do, *a], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


# ---------------------------------------------------------------- the original

def fetch(f):
    """The original, at its one revision -> f. An error if five askings do not bring the very file"""
    url, why = f"https://huggingface.co/{REPO}/resolve/{AT}/{urllib.parse.quote(FILE)}", ""
    for go in range(5):
        try:
            time.sleep(15 * go)
            with urllib.request.urlopen(url, timeout=120) as r, open(f, "wb") as o:
                n = 0
                while n <= SIZE and (b := r.read(1 << 20)):
                    o.write(b); n += len(b)
            if n == SIZE and sha(f) == SHA:
                return
            why = f"it is not the file that was meant ({n} bytes)"
        except (OSError, ValueError) as e:
            why = type(e).__name__
    raise SystemExit(f"the net's original could not be had: {why}. Nothing is painted")


def _stand_in(name):
    """A class of that name that takes everything and does nothing"""
    class S(dict):
        def __init__(s, *a, **k):
            pass

        def __hash__(s):
            return id(s)

        def __setstate__(s, x):
            s.__dict__.update(x if isinstance(x, dict) else {"_x": x})

        def __setitem__(s, k, v):
            pass

        def __call__(s, *a, **k):
            return None
    S.__module__, _, S.__name__ = name.rpartition("."); S.__qualname__ = S.__name__; return S


def opened(f):
    """The original, held to its sum first -> its outermost stand-in, with torch's own tensors in it"""
    import torch
    if not right(f, SHA):
        raise SystemExit("the net's original is not the file that was meant: not opened")
    names = torch.serialization.get_unsafe_globals_in_checkpoint(f); odd = [n for n in names if n.split(".")[0] not in FROM]
    if odd:
        raise SystemExit(f"the net's original names {odd[0][:80]}, of a package that has no business in it: not opened")
    with torch.serialization.safe_globals([(_stand_in(n), n) for n in names]):
        return torch.load(f, map_location="cpu", weights_only=True)


def numbers(m, at=""):
    """A stand-in for a module -> {name: tensor}, as torch's state_dict would name them (what a module says it does not keep is left out)"""
    out, d = {}, m.__dict__
    for k in ("_parameters", "_buffers"):
        out.update({at + n: t.detach() for n, t in (d.get(k) or {}).items() if t is not None and n not in (d.get("_non_persistent_buffers_set") or ())})
    for n, c in (d.get("_modules") or {}).items():
        if c is not None:
            out.update(numbers(c, at + n + "."))
    return out


def plain(T, f):
    """{name: tensor} -> a safetensors file: eight bytes with the head's length, the head (what each is, how large, where), then the numbers. The order and the spaces at the head's end are the package safetensors' own, so the same numbers always give the same bytes"""
    kinds = list(KINDS); kind = lambda t: str(t.dtype).replace("torch.", "")  # noqa: E731
    names = sorted(T, key=lambda n: (kinds.index(kind(T[n])), n)); H, n = {}, 0
    for k in names:
        b = T[k].numel() * T[k].element_size(); H[k] = dict(dtype=KINDS[kind(T[k])], shape=list(T[k].shape), data_offsets=[n, n + b]); n += b
    h = json.dumps(H, separators=(",", ":"), ensure_ascii=False).encode(); h += b" " * (-len(h) % 8)
    with open(f, "wb") as o:
        o.write(len(h).to_bytes(8, "little")); o.write(h)
        for k in names:
            o.write(T[k].contiguous().numpy().tobytes())


# ---------------------------------------------------------------- all of it

def main(a):
    if len(a) != 1 or not a[0].endswith(".safetensors"):
        raise SystemExit("trunk_weights.py <where to put them, a .safetensors>")
    out, want = a[0], wanted(); kept = f"trunknet-{want[:8]}.safetensors"
    if right(out, want):
        say("the net's weights: here already, and the very file 6.98 names."); return
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as d:
        f = os.path.join(d, kept)
        if bucket("get", d, kept):
            if right(f, want):
                os.replace(f, out); say("the net's weights: from the private bucket, the very file 6.98 names."); return
            say("the net's weights: what the bucket holds is NOT the file 6.98 names; made afresh.")
        o = os.path.join(d, "original.pt"); fetch(o); plain(numbers(opened(o)), f)
        if not right(f, want):
            raise SystemExit(f"the net's weights, written out as plain numbers, are not the file 6.98 names (sha256 {sha(f)[:12]}, wanted {want[:12]}): nothing is painted")
        put = bucket("put", f); os.replace(f, out)
    say(f"the net's weights: from their makers' page at revision {AT[:8]}, held to their sum, opened with none of their code run, written out as plain numbers: the very file 6.98 names. " + ("Kept in the private bucket for the next run." if put else "NOT kept in the bucket (no key here, or it did not answer): the next run fetches them again."))


if __name__ == "__main__":
    main(sys.argv[1:])
