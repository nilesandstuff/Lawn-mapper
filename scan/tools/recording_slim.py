"""A LIGHTER COPY OF A CAPTURE, FOR ITS REPLAY ON THE PHONE (2026-12-31, docs/SCAN-PLAN.md 219).

  python -I scan/tools/recording_slim.py make <recording.mp4> <out.mp4> [kbit/s=2500]
  python -I scan/tools/recording_slim.py --selftest <empty dir>

ARCore's playback of a 5.4 GB capture took the phone's memory at the rate it read the file, and gave no picture. Three quarters of
such a file is the 1920x1080 picture stream, kept for the video solve; the picture ARCore tracks with is the 640x480 one beside it.
Here only that large stream is pressed smaller (each picture of it stays, at its own moment, in the same order); every other track is
copied byte for byte, the pieces lie in the order they lay, and nothing that names a track is touched, since what ARCore does with a file
that lacks a stream it expects is not known. Under 4 GB the places are written in 32 bits, as in every recording that has replayed.
THE ORIGINAL IS NEVER CHANGED: the video solve reads that one. Prints counts and sizes only.
"""
import hashlib, os, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recording_layout import boxes, disorder, index, kids, look, track   # noqa: E402

FULL = 8  # the bytes before a table's rows in a full box with a count


def box(k, body): return struct.pack(">I4s", len(body) + 8, k) + body


def rebuilt(b, a, z, change, path=()):
    """The boxes between a and z written again; change(path, body) -> [(kind, body)] in its place, or None to go on inside."""
    out = b""
    for k, x, y in boxes(b, a, z):
        p = path + (k,); c = change(p, b[x:y])
        if c is not None: out += b"".join(box(kk, bb) for kk, bb in c)
        elif k in (b"trak", b"mdia", b"minf", b"stbl"): out += box(k, rebuilt(b, x, y, change, p))
        else: out += box(k, b[x:y])
    return out


def pieces(T, b, span):
    """A track's pieces as they lie: [(place, first sample, how many)]."""
    S = kids(b, *kids(b, *kids(b, *kids(b, *span)[b"mdia"])[b"minf"])[b"stbl"])
    x = S[b"stsc"][0]; n, = struct.unpack(">I", b[x + 4:x + 8]); runs = [struct.unpack(">III", b[x + 8 + 12 * i:x + 20 + 12 * i]) for i in range(n)]
    out, s = [], 0
    for i, (first, per, _) in enumerate(runs):
        for _c in range(first, (runs[i + 1][0] if i + 1 < len(runs) else T["chunks"] + 1)):
            m = min(per, len(T["sizes"]) - s); out.append((T["where"][s] if m else 0, s, m)); s += m
    if s != len(T["sizes"]): raise SystemExit(f"track {T['id']}: {s} samples in its pieces, {len(T['sizes'])} in its sizes")
    return out


def entry_with(old, avcc):
    """The stream's description with the new decoder settings in the place of the old ones, all else kept."""
    n, = struct.unpack(">I", old[8:12]); e = old[8:8 + n]; head = e[8:86]; inner = b"".join(box(k, avcc if k == b"avcC" else e[x:y]) for k, x, y in boxes(e, 86, len(e)))
    return old[:8] + box(e[4:8], head + inner) + old[8 + n:]


def make(src, out, kbit=2500, wide=False, quick=False):
    b = index(src); spans = [(x, y) for k, x, y in boxes(b, 0, len(b)) if k == b"trak"]; Ts = [track(b, *s) for s in spans]
    vids = [i for i, T in enumerate(Ts) if T["kind"] == "vide"]
    if len(vids) < 2: raise SystemExit("one picture stream only: nothing to take out")
    big = max(vids, key=lambda i: Ts[i]["wide"][0] * Ts[i]["wide"][1]); B = Ts[big]; n = len(B["sizes"])
    keys = [i for i in range(1, len(vids) + 1) if vids[i - 1] == big][0] - 1
    SB = kids(b, *kids(b, *kids(b, *kids(b, *spans[big])[b"mdia"])[b"minf"])[b"stbl"])
    if disorder(B): raise SystemExit(f"{disorder(B)} of the large stream's {n} pictures are shown before the one read before them: not made")   # (a table of delays that shuffles nothing is kept as it is)
    x = SB[b"stss"][0] if b"stss" in SB else None; every = 30
    if x is not None:
        m, = struct.unpack(">I", b[x + 4:x + 8]); at = struct.unpack(f">{m}I", b[x + 8:x + 8 + 4 * m]); d = sorted(q - p for p, q in zip(at, at[1:])); every = d[len(d) // 2] if d else 30
    # pressed picture by picture: none dropped, none doubled, whatever the clock says
    tmp = out + ".big.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-noautorotate", "-i", src, "-map", f"0:v:{keys}", "-fps_mode", "passthrough", "-c:v", "libx264", "-preset", "ultrafast" if quick else "veryfast", "-bf", "0", "-g", str(every), "-sc_threshold", "0", "-b:v", f"{kbit}k",
                    "-maxrate", f"{kbit * 3 // 2}k", "-bufsize", f"{kbit * 3}k", "-enc_time_base", "-1", tmp], check=True)
    nb = index(tmp); ns = [(x, y) for k, x, y in boxes(nb, 0, len(nb)) if k == b"trak"][0]; N = track(nb, *ns); NS = kids(nb, *kids(nb, *kids(nb, *kids(nb, *ns)[b"mdia"])[b"minf"])[b"stbl"])
    if len(N["sizes"]) != n: raise SystemExit(f"{len(N['sizes'])} pictures pressed of {n}: not made")
    if disorder(N): raise SystemExit("the pressed pictures are out of order: not made")
    x, y = NS[b"stsd"]; e = nb[x + 8:y]; avcc = next(e[p:q] for k, p, q in boxes(e, 86, struct.unpack(">I", e[:4])[0]) if k == b"avcC")
    # the pieces in the order they lay in the file, each written again
    P = [pieces(T, b, s) for T, s in zip(Ts, spans)]; order = sorted((p[0], i, c) for i, Q in enumerate(P) for c, p in enumerate(Q))
    places = [[0] * len(Q) for Q in P]; sums = [hashlib.sha256() for _ in Ts]
    with open(src, "rb") as f, open(tmp, "rb") as g, open(out, "wb") as o:
        f.seek(0); fh = f.read(8); fl = struct.unpack(">I", fh[:4])[0]; f.seek(0); o.write(f.read(fl)); o.write(box(b"free", b""))
        head = o.tell(); o.write(struct.pack(">I4sQ", 1, b"mdat", 0) if wide else struct.pack(">I4s", 0, b"mdat"))
        for _, i, c in order:
            at, s, m = P[i][c]; places[i][c] = o.tell()
            if i == big:
                for j in range(s, s + m): g.seek(N["where"][j]); o.write(g.read(N["sizes"][j]))
            elif m: f.seek(at); d = f.read(sum(Ts[i]["sizes"][s:s + m])); sums[i].update(d); o.write(d)
        end = o.tell()
        if not wide and end >= 2 ** 32: raise SystemExit("still over 4 GB: press it harder")
        o.seek(head); o.write(struct.pack(">I4sQ", 1, b"mdat", end - head) if wide else struct.pack(">I4s", end - head, b"mdat")); o.seek(end)
        now = [-1]

        def change(p, body):
            if p == (b"trak",): now[0] += 1; return None
            i = now[0]; k = p[-1]
            if len(p) != 5: return None
            if k in (b"co64", b"stco"):
                q = places[i]; return [(b"co64", struct.pack(f">II{len(q)}Q", 0, len(q), *q))] if wide else [(b"stco", struct.pack(f">II{len(q)}I", 0, len(q), *q))]
            if i != big: return None
            if k == b"stsz": return [(k, struct.pack(f">III{n}I", 0, 0, n, *N["sizes"]))]
            if k == b"stss": x, y = NS[b"stss"]; return [(k, nb[x:y])]
            if k == b"stsd": return [(k, entry_with(body, avcc))]
            return None
        o.write(box(b"moov", rebuilt(b, 0, len(b), change)))
    os.remove(tmp)
    # READ BACK: every other track the same bytes, the same moments, the same pieces
    b2 = index(out); spans2 = [(x, y) for k, x, y in boxes(b2, 0, len(b2)) if k == b"trak"]; T2 = [track(b2, *s) for s in spans2]
    if len(T2) != len(Ts): raise SystemExit("a track is missing")
    with open(out, "rb") as f:
        for i, (T, U) in enumerate(zip(Ts, T2)):
            if any(T[k] != U[k] for k in ("id", "kind", "entry", "wide", "mime", "scale", "times", "edits", "chunks", "others", "shown")): raise SystemExit(f"track {T['id']} is not described as it was")
            if i == big: continue
            h = hashlib.sha256()
            for o_, s, m in sorted(pieces(U, b2, spans2[i])):
                if m: f.seek(o_); h.update(f.read(sum(U["sizes"][s:s + m])))
            if U["sizes"] != T["sizes"] or h.digest() != sums[i].digest(): raise SystemExit(f"track {T['id']} is not the same bytes")
    print(f"LIGHTER COPY: {os.path.getsize(src) / 1e6:,.0f} MB to {os.path.getsize(out) / 1e6:,.0f} MB; the large pictures {sum(B['sizes']) / 1e6:,.0f} to {sum(N['sizes']) / 1e6:,.0f} MB, all {n:,} of them, a whole one every {every}; the other {len(Ts) - 1} tracks the same bytes at the same moments.")
    return big


def same_moment(src, out, big_v, starts):
    """Is picture n of the pressed stream picture n of the first? The likeness (SSIM) of the same pictures, and of each to the next but five."""
    for t in starts:
        r = []
        for lag in (0, 5):
            cut = f"[0:v:{big_v}]trim=start_frame={t}:end_frame={t + 40},setpts=N,scale=480:270[a];[1:v:{big_v}]trim=start_frame={t + lag}:end_frame={t + 40 + lag},setpts=N,scale=480:270[b];[a][b]ssim"
            p = subprocess.run(["ffmpeg", "-hide_banner", "-noautorotate", "-i", src, "-noautorotate", "-i", out, "-filter_complex", cut, "-f", "null", "-"], capture_output=True, text=True)
            m = [w for w in p.stderr.split() if w.startswith("All:")]; r.append(float(m[-1][4:]) if m else float("nan"))
        print(f"  pictures {t} to {t + 40}: like the first's {r[0]:.3f}; like those 5 later {r[1]:.3f}")
        if not r[0] > r[1] - 0.002: raise SystemExit("the pressed pictures do not sit at their own moments")


def selftest(d):
    src = f"{d}/a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:d=6:r=30", "-f", "lavfi", "-i", "testsrc=s=640x480:d=6:r=30", "-f", "lavfi", "-i", "sine=d=6", "-map", "0:v", "-map", "1:v", "-map", "2:a", "-c:v", "libx264", "-bf", "0", "-c:a", "aac", "-g", "30", src], check=True)
    make(src, f"{d}/w.mp4", 900, wide=True, quick=True); make(f"{d}/w.mp4", f"{d}/s.mp4", 400, quick=True); look(f"{d}/s.mp4", "made")
    same_moment(src, f"{d}/s.mp4", 0, [0, 100])
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{d}/s.mp4", "-map", "0", "-f", "null", "-"], capture_output=True, text=True); assert not p.stderr, p.stderr
    print("self-test: fine")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]: selftest(a[1])
    elif a[:1] == ["make"]:
        big = make(a[1], a[2], int(a[3]) if len(a) > 3 else 2500); look(a[2], "lighter"); same_moment(a[1], a[2], 0, [0, 900])
    else: raise SystemExit(__doc__)
