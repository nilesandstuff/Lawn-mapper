#!/usr/bin/env bash
# THE WALKS OF A MAP LAID ON ONE ANOTHER, IN THE MAP'S UPDATE (core session, 2026-12-23; docs/TWIN-TUNING.md 6.19, 6.23). Between
# where each walk goes by itself (twin-onref.mjs --plan) and the move (--move), S4 hands all the walks here:
#
#   lay-walks.sh <work folder> <walk folder>...      (each folder ends in -<walk>, the walk as the phone sent it, its photos and grids beside it)
#
#   1. Each walk's depth frames found once (tune_lag.py), kept with the walk (lag.npz, mend-grids.tar), its old grids put back into their
#      pictures' own frames: <work>/mend-<walk>, for the move.
#   2. The walks tied by their own photos (photo_ties.py), then solved all at once (walk_graph.py), which says itself whether to believe it.
#   3. BELIEVED: each walk's onref.json is written over by the graph's (the one before beside it, onref-map.json), and <work>/laid.txt names the
#      walks. NOT BELIEVED, or anything here failing: nothing is written over, and the walks go where the map's reference has them, as before.
#
# The log: the two tools' own lines (counts, inches, shares).
set -uo pipefail
export WORK="$1"; shift; mkdir -p "$WORK"; rm -f "$WORK/laid.txt"
SEE="THE PHOTOS|UPRIGHT|, GROUND|HALVES|THE GROUND, one|LEFT OUT|BELIEVE|STIFF|Error|Traceback|OUT \\("
frames() {
  D="$1"; W="${D##*-}"; K="$WORK/k-$W"; mkdir -p "$K"
  node scan/tools/twin-r2.mjs parts "$W" "$K" lag.npz mend-grids.tar > /dev/null 2>&1
  if [ ! -f "$K/lag.npz" ] || [ ! -f "$K/mend-grids.tar" ]; then
    cp -al "$D" "$WORK/full-$W" && node scan/tools/twin-r2.mjs parts "$W" "$WORK/full-$W" 'weak-*' 'weaklabels-*' 'key-*.depth' > /dev/null 2>&1
    timeout 40m python -I scan/tools/tune_lag.py "$WORK/full-$W" "$WORK/full-$W" "$K/lag.npz" --mend "$WORK/mend-$W" > "$K/said.txt" 2>&1
    if [ -f "$K/lag.npz" ] && [ -d "$WORK/mend-$W" ]; then
      tar -cf "$K/mend-grids.tar" -C "$WORK" "mend-$W"; [ -n "${LAY_DRY:-}" ] || node scan/tools/twin-r2.mjs put "$W" "$K/lag.npz" "$K/mend-grids.tar" > /dev/null
      echo "  $W: its depth's own frames found: $(grep -c . "$K/said.txt") lines;$(grep -o "BETWEEN A PICTURE AND ITS DEPTH'S FRAME.*" "$K/said.txt" | cut -c40-200 | head -1)"
    else echo "  $W: its depth's own frames NOT found: $(grep -E "Error|exit" "$K/said.txt" | tail -1 | cut -c1-200)"; rm -rf "$WORK/mend-$W"; fi
    rm -rf "$WORK/full-$W"
  else tar -xf "$K/mend-grids.tar" -C "$WORK"; fi
}
export -f frames; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'frames {}'
P=(); G=(); IDS=()
for D in "$@"; do
  W="${D##*-}"; [ -f "$D/onref.json" ] || { echo "  $W: not on the map's reference: not laid with the others"; continue; }
  # (a walk whose grids could not be put right has no depth of its own to give: its photos are tied by the others')
  M="-"; [ -d "$WORK/mend-$W" ] && M="$WORK/mend-$W"; L="-"; [ -f "$WORK/k-$W/lag.npz" ] && L="$WORK/k-$W/lag.npz"
  R="$WORK/raw-$W"; ln -sfn "$(realpath "$D")" "$R"        # (both tools name a walk by its folder)
  P+=(--walk "$R" "$R" "$M"); G+=(--walk "$R" "$L"); [ "$L" != - ] && G+=("$R"); IDS+=("$W")
done
[ ${#IDS[@]} -ge 2 ] || { echo "THE WALKS LAID ON ONE ANOTHER: ${#IDS[@]} walk to lay; nothing done."; exit 0; }
timeout 60m python -I scan/tools/photo_ties.py "$WORK/ties.npz" "${P[@]}" 2>&1 | grep -v "^  walk" | tail -8 | cut -c1-700
[ -f "$WORK/ties.npz" ] || { echo "THE WALKS LAID ON ONE ANOTHER: no ties; left as the map's reference has them."; exit 0; }
# (the photos are what vouches for the rest: too few ties between walks, or too many that other ties of the same walks speak against, and it stands down)
python -I -c 'import sys, numpy as np; z = np.load(sys.argv[1]); n = int((z["wa"] != z["wb"]).sum()); w = float(z["wild"]) if "wild" in z else 0.
if n < 60 or w > 25: print(f"THE WALKS LAID ON ONE ANOTHER: {n} ties between walks, {w:.0f}% of those asked about found wrong: too weak; left as the map has them."); sys.exit(1)' "$WORK/ties.npz" || exit 0
# HOW STIFF THE PHONE'S PATH IS HELD, the map's own to choose (docs/TWIN-TUNING.md 6.19: what suits one lot refused itself on the other): solved
# both ways, and of those believed the one taken whose held-out photo ties, which its solve never saw, come nearest (lay-pick.mjs)
solve() { # <name> <knobs...>
  local N="$1"; shift; echo "THE PHONE'S PATH HELD $N ($*):"
  timeout 60m python -I scan/tools/walk_graph.py "$WORK/graph-$N" "${G[@]}" --ties "$WORK/ties.npz" "$@" > "$WORK/graph-$N.txt" 2>&1; grep -E "$SEE" "$WORK/graph-$N.txt" | cut -c1-700
}
solve stiff --bend 3 --wander 0.4 --turn 0.1 --votes 1
solve loose --bend 0 --wander 0.65 --turn 0.14 --votes 1
rm -rf "$WORK/graph"; node scan/tools/lay-pick.mjs "$WORK" stiff,loose "${IDS[@]}" || exit 0
for D in "$@"; do W="${D##*-}"; [ -f "$WORK/graph/graph-$W.json" ] || continue
  cp "$D/onref.json" "$D/onref-map.json"
  node -e 'const fs = require("fs"), [d, g] = process.argv.slice(1), r = (f) => JSON.parse(fs.readFileSync(f, "utf8")), o = r(`${d}/onref-map.json`); fs.writeFileSync(`${d}/onref.json`, JSON.stringify({ ...r(g), n: o.n, worstM: o.worstM, closing: o.closing ?? null }))' "$D" "$WORK/graph/graph-$W.json"
  echo "$W" >> "$WORK/laid.txt"
done
echo "THE WALKS LAID ON ONE ANOTHER: $(wc -l < "$WORK/laid.txt") walks, each where the graph has it."
