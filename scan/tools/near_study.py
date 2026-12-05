"""
ONE WALK'S GROUND NEAR THE FEET, STUDIED BY ITSELF (core session, 2026-12-04; docs/SCAN-PLAN.md 173). The near looks
(bridge 13, near-NNNN.json) are in the walk's own frame, so what they say of themselves needs no map: a walk the map
could not place (its fix lost in the dusk, 2026-12-04) can still be asked. Prints counts and inches only.

    python scan/tools/near_study.py <a walk's folder holding near-*.json>
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloud_study as CS  # noqa: E402

d = sys.argv[1]
looks = []
files = sorted(x for x in os.listdir(d) if re.fullmatch(r"near-\d{4}\.json", x))
for f in files:
    looks += (json.load(open(os.path.join(d, f))).get("looks") or [])
print(f"near-study: {len(files)} files, {len(looks):,} looks", flush=True)
# when the looks came and how much each held (seconds from the first; squares; depth pixels), and the feet records beside them
if looks:
    t0 = min(float(r[0]) for r in looks)
    print("near-study: looks at s " + ", ".join(f"{(float(r[0]) - t0) / 1000:.0f} ({len(r[4]) // 4} sq, {sum(r[4][3::4])} px)" for r in looks[:60]))
ft = []
for f in sorted(x for x in os.listdir(d) if re.fullmatch(r"feet-\d{4}\.json", x)):
    ft += (json.load(open(os.path.join(d, f))).get("feet") or [])
if ft:
    tf = sorted(float(r[0]) for r in ft)
    print(f"near-study: the feet records beside them (bridge 11, asked every second): {len(ft):,} over {(tf[-1] - tf[0]) / 60000:.1f} minutes" + (f"; the first near look came {(min(float(r[0]) for r in looks) - tf[0]) / 1000:.0f} s after the first feet record" if looks else ""))
if looks:
    ts = sorted(float(r[0]) for r in looks)
    span = (ts[-1] - ts[0]) / 60000.0
    print("STUDY " + (CS.near_said(looks) or "too few looks with a fitted ground to say anything."))
    # the walk in thirds by time: a walk that wanders (its fix lost late) shows it in the last third
    for k in range(3):
        lo, hi = ts[0] + k * (ts[-1] - ts[0]) / 3, ts[0] + (k + 1) * (ts[-1] - ts[0]) / 3
        part = [r for r in looks if lo <= float(r[0]) <= hi]
        s = CS.near_said(part)
        print(f"STUDY THE SAME, minutes {k * span / 3:.0f} to {(k + 1) * span / 3:.0f} of the walk only: " + (s.split("ONE WALK'S LOOKS IN TWO HALVES", 1)[-1] if s else "too few."))
else:
    print("near-study: this walk has no near looks (an app before 1.31, or none were sent)")
