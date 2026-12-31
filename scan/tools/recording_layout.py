"""HOW A WALK'S RECORDING IS LAID OUT INSIDE (2026-12-31, docs/SCAN-PLAN.md 219), and a lighter copy of it for a replay.

  python -I scan/tools/recording_layout.py look <recording.mp4>...

A replay of a 5.4 GB capture took all of the phone's memory in 40 s and gave no picture. This reads the file's own index
(never a picture) and says, track by track: what it holds, how many samples and bytes, from when to when, and in what
order its pieces lie, so that a file that replays and one that does not can be laid side by side.
PRINTS KINDS, COUNTS, SIZES AND SECONDS ONLY: no picture, no reading and no text of a track is opened or printed.
"""
import os, struct, sys

HOLDS = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"edts", b"dinf", b"udta"}


def boxes(b, a, z):
    """(kind, where its inside begins, its end) of each box between a and z of the bytes b."""
    while a + 8 <= z:
        n, k = struct.unpack(">I4s", b[a:a + 8]); h = 8
        if n == 1: n = struct.unpack(">Q", b[a + 8:a + 16])[0]; h = 16
        elif n == 0: n = z - a
        if n < h or a + n > z: raise ValueError(f"a box of {n} bytes does not fit")
        yield k, a + h, a + n
        a += n


def top(path):
    """The file's outer boxes: [(kind, start, header, size)]."""
    out, size, a = [], os.path.getsize(path), 0
    with open(path, "rb") as f:
        while a + 8 <= size:
            f.seek(a); h = f.read(16); n, k = struct.unpack(">I4s", h[:8]); hl = 8
            if n == 1: n = struct.unpack(">Q", h[8:16])[0]; hl = 16
            elif n == 0: n = size - a
            out.append((k, a, hl, n)); a += max(n, hl)
    return out


def index(path):
    for k, a, h, n in top(path):
        if k == b"moov":
            with open(path, "rb") as f: f.seek(a + h); return f.read(n - h)
    raise SystemExit("no index in the file")


def kids(b, a, z): return {k: (x, y) for k, x, y in boxes(b, a, z)}


def track(b, a, z):
    """One track's index as plain lists: its samples' times (s), sizes and places."""
    T = kids(b, a, z); M = kids(b, *T[b"mdia"]); S = kids(b, *kids(b, *M[b"minf"])[b"stbl"])
    x = T[b"tkhd"][0]; v = b[x]; tid = struct.unpack(">I", b[x + (20 if v else 12):][:4])[0]; e = T[b"tkhd"][1]
    x = M[b"mdhd"][0]; scale, = struct.unpack(">I", b[x + (20 if b[x] else 12):][:4])
    x = M[b"hdlr"][0]; kind = b[x + 8:x + 12]
    x = S[b"stsd"][0]; entry = b[x + 12:x + 16]; el = struct.unpack(">I", b[x + 8:x + 12])[0]
    wide = struct.unpack(">HH", b[x + 8 + 32:x + 8 + 36]) if kind == b"vide" else None
    mime = b""
    if entry == b"mett": mime = b[x + 8 + 16:x + 8 + el].strip(b"\0").split(b"\0")[0]
    x = S[b"stts"][0]; n, = struct.unpack(">I", b[x + 4:x + 8]); times, t = [], 0; waits = []
    for i in range(n):
        c, d = struct.unpack(">II", b[x + 8 + 8 * i:x + 16 + 8 * i])
        for _ in range(c): times.append(t / scale); t += d; waits.append(d / scale)
    x = S[b"stsz"][0]; one, n = struct.unpack(">II", b[x + 4:x + 12])
    sizes = [one] * n if one else list(struct.unpack(f">{n}I", b[x + 12:x + 12 + 4 * n]))
    if b"co64" in S: x = S[b"co64"][0]; n, = struct.unpack(">I", b[x + 4:x + 8]); at = struct.unpack(f">{n}Q", b[x + 8:x + 8 + 8 * n])
    else: x = S[b"stco"][0]; n, = struct.unpack(">I", b[x + 4:x + 8]); at = struct.unpack(f">{n}I", b[x + 8:x + 8 + 4 * n])
    x = S[b"stsc"][0]; n, = struct.unpack(">I", b[x + 4:x + 8]); runs = [struct.unpack(">III", b[x + 8 + 12 * i:x + 20 + 12 * i]) for i in range(n)]
    where, s = [], 0
    for i, (first, per, _) in enumerate(runs):
        last = runs[i + 1][0] - 1 if i + 1 < len(runs) else len(at)
        for c in range(first - 1, last):
            o = at[c]
            for _ in range(per):
                if s >= len(sizes): break
                where.append(o); o += sizes[s]; s += 1
    # how far each picture is shown after it is read (ticks; a negative one is written as such by some recorders whatever the box's version)
    shown = None
    if b"ctts" in S:
        x = S[b"ctts"][0]; m, = struct.unpack(">I", b[x + 4:x + 8]); shown = []
        for i in range(m): c, d = struct.unpack(">Ii", b[x + 8 + 8 * i:x + 16 + 8 * i]); shown += [d] * c
    edits = []
    if b"edts" in T:
        x = kids(b, *T[b"edts"]).get(b"elst")
        if x:
            x = x[0]; n, = struct.unpack(">I", b[x + 4:x + 8]); f, w = (">Qq", 20) if b[x] else (">Ii", 12)
            for i in range(n): edits.append(struct.unpack(f, b[x + 8 + w * i:x + 8 + w * i + struct.calcsize(f)]))
    return {"id": tid, "kind": kind.decode("latin1"), "entry": entry.decode("latin1"), "wide": wide, "mime": mime.decode("latin1"), "scale": scale, "times": times, "waits": waits,
            "sizes": sizes, "where": where, "chunks": len(at), "co64": b"co64" in S, "edits": edits, "shown": shown, "others": sorted(k.decode("latin1") for k in T if k not in (b"tkhd", b"mdia", b"edts"))}


def disorder(T):
    """How many pictures are shown before the one read before them (0: read in the order they are shown)."""
    if not T["shown"]: return 0
    at = [round(t * T["scale"]) + d for t, d in zip(T["times"], T["shown"])]; return sum(q <= p for p, q in zip(at, at[1:]))


def look(path, name):
    b = index(path); size = os.path.getsize(path)
    print(f"\nRECORDING {name}: {size / 1e6:,.0f} MB; outside: " + " ".join(f"{k.decode('latin1')}({n / 1e6:.1f} MB, begins {a / 1e6:.1f})" for k, a, h, n in top(path)))
    inside = list(boxes(b, 0, len(b))); print("  in the index: " + ", ".join(f"{k.decode('latin1')} {y - x:,} B" for k, x, y in inside if k != b"trak"))
    Ts = [track(b, x, y) for k, x, y in inside if k == b"trak"]
    for T in Ts:
        n, tot = len(T["sizes"]), sum(T["sizes"]); W = T["waits"][:-1] or [0]
        safe = "".join(c if c.isalnum() or c in "/.+-_" else "?" for c in T["mime"])[:60]
        print(f"  track {T['id']} {T['kind']}/{T['entry']}{' %dx%d' % T['wide'] if T['wide'] else ''}{' ' + safe if safe else ''}: {n:,} samples in {T['chunks']:,} pieces, {tot / 1e6:,.1f} MB, {T['times'][0] if n else 0:.3f} to {T['times'][-1] if n else 0:.3f} s,"
              f" longest wait {max(W):.3f} s, edits {T['edits'][:3]}, places {'64' if T['co64'] else '32'} bit, last {max(T['where'], default=0) / 1e6:,.1f} MB{', shown later by %.4f to %.4f s, %d of them before the one read before' % (min(T['shown']) / T['scale'], max(T['shown']) / T['scale'], disorder(T)) if T['shown'] else ''}{', past the end' if n and max(o + s for o, s in zip(T['where'], T['sizes'])) > size else ''}{', also ' + ' '.join(T['others']) if T['others'] else ''}")
    # HOW FAR ONE MUST READ to have every track up to a moment, and how much of it is each picture stream's
    end = max((T["times"][-1] for T in Ts if T["times"]), default=0)
    for s in [0, 0.1, 1, 5, 30, 60, end / 4, end / 2, end]:
        if s > end: continue
        r = []
        for T in Ts:
            i = next((i for i, t in enumerate(T["times"]) if t >= s), None)
            r.append("-" if i is None else f"{T['where'][i] / 1e6:,.2f}")
        print(f"  at {s:8.1f} s the tracks stand at MB: " + " | ".join(r))
    order = sorted((o, T["id"], t) for T in Ts for o, t in zip(T["where"], T["times"]))[:60]
    print("  the first pieces in the file (track@s): " + " ".join(f"{i}@{t:.2f}" for _, i, t in order))
    late, worst = 0.0, 0.0
    for _, _, t in sorted((o, T["id"], t) for T in Ts for o, t in zip(T["where"], T["times"])):
        late = max(late, t); worst = max(worst, late - t)
    print(f"  the most a piece lies behind one of a later moment: {worst:.2f} s")


def main():
    a = sys.argv[1:]
    if a[:1] != ["look"]: raise SystemExit(__doc__)
    for p in a[1:]: look(p, os.path.basename(os.path.dirname(p)))


if __name__ == "__main__": main()
