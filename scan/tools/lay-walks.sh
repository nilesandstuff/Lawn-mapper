#!/usr/bin/env bash
# THE WALKS OF A MAP LAID ON ONE ANOTHER, IN THE MAP'S UPDATE (core session, 2026-12-23; docs/TWIN-TUNING.md 6.19, 6.23). Between
# where each walk goes by itself (twin-onref.mjs --plan) and the move (--move), S4 hands ALL the walks of the map here:
#
#   lay-walks.sh <work folder> <walk folder>...      (each folder ends in -<walk>, the walk as the phone sent it, its photos and grids beside it)
#
#   1. Each walk's depth frames found once (tune_lag.py), kept with the walk (lag-N.npz, mend-grids-N.tar), its old grids put back into
#      their pictures' own frames: <work>/mend-<walk>, for the move. Never kept from half a walk.
#   2. The walks tied by their own photos (photo_ties.py), then solved all at once, two ways (walk_graph.py); each says itself whether to
#      believe it, and lay-pick.mjs takes one or none.
#   3. BELIEVED: the onref.json of each walk the graph places is written over by the graph's (the reference's own beside it, onref-map.json) and
#      kept with the walk under a name nothing else writes, onref-laid.json; every later night starts from it.
#      NOT BELIEVED, or anything here failing: each walk goes where an earlier night laid it, else where the map's reference has it, as before.
#      (With the word apart: a stretch nothing tied that the other walks say no to is marked in onref.json as one with no place, apart.mjs; never in onref-laid.json.)
#   4. <work>/laid.txt names the walks that stand by this step's placing, tonight's or an earlier night's, over ONE height (ground-fix.mjs --laid),
#      and <work>/ref.bin is the phone's reference made from them (reference-laid.mjs), sent by S4 once the maps are kept.
#
# LAY_DRY=1: nothing is read from an earlier night or kept (the bench; its start=live puts the earlier night's file itself where step 1 below looks for it, <work>/was-<walk>/onref-laid.json). LAY_FRESH=yes: an earlier night's placing is not started from.
# The log: the tools' own lines (counts, inches, shares).
set -uo pipefail
export WORK="$1"; shift; mkdir -p "$WORK"; rm -f "$WORK/laid.txt" "$WORK/ref.bin"; ALL=("$@")
# (docs/TWIN-TUNING.md 6.92 (4) 5: a walk the video's own solve placed is a bench print. Where one is found, as handed here or as an earlier night's file, nothing is laid)
no_print() { local F; for F in "$@"; do if grep -q '"video-placed"' "$F" 2> /dev/null; then echo "$(basename "$(dirname "$F")"): placed by its own video, a bench print: REFUSED. NOTHING IS LAID."; rm -f "$WORK/laid.txt"; exit 1; fi; done; }
for D in "$@"; do no_print "$D/onref.json" "$D/onref-laid.json" "$WORK/was-${D##*-}/onref-laid.json"; done
# the way tune_lag.py finds a walk's depth frames: count it up when that changes, and every walk is done again
export LAG=lag-1.npz MENDED=mend-grids-1.tar
SEE="THE PHOTOS|UPRIGHT|, GROUND|HALVES|THE GROUND, one|LEFT OUT|KEEPS TODAY|EARLIER NIGHT LAID|LAID ON THEM|LAID BESIDE THEM|BELIEVE|STARTED BY THE PHOTOS|Error|Traceback|OUT \\("

frames() {
  D="$1"; W="${D##*-}"; K="$WORK/k-$W"; mkdir -p "$K"
  ls "$D"/cloud-*.bin > /dev/null 2>&1 || { echo "  $W: no points of its own (a recording for the video twin): not laid"; return; }
  [ -n "${LAY_DRY:-}" ] || node scan/tools/twin-r2.mjs parts "$W" "$K" "$LAG" "$MENDED" > /dev/null 2>&1
  # made when only part of the walk had been sent (a phone that died and sent the rest later): made again
  if [ -f "$K/$MENDED" ] && [ "$(tar -tf "$K/$MENDED" | grep -c '/keys-')" -lt "$(find "$D/" -name 'keys-*' | wc -l)" ]; then rm -f "$K/$LAG"; fi
  if [ ! -f "$K/$LAG" ] || [ ! -f "$K/$MENDED" ]; then
    rm -f "$K/$LAG" "$K/$MENDED"; PART=""
    cp -al "$D" "$WORK/full-$W" && rm -f "$WORK/full-$W/refused.txt"
    node scan/tools/twin-r2.mjs parts "$W" "$WORK/full-$W" 'weak-*' 'weaklabels-*' 'key-*.depth' > "$K/read.txt" 2>&1
    # some of its parts refused by the store tonight, here or when S4 read it: what is found serves tonight and is not kept
    if [ -f "$WORK/full-$W/refused.txt" ] || [ -f "$D/refused.txt" ] || grep -q "would not list" "$K/read.txt"; then PART=yes; fi
    [ -n "${LAY_DRY:-}" ] || node scan/tools/twin-r2.mjs pack "$W" "$WORK/full-$W" 2>&1 | grep -v "its pack stands"      # (all of what the phone sent is here: kept as one file for the next time)
    timeout 40m python -I scan/tools/tune_lag.py "$WORK/full-$W" "$WORK/full-$W" "$K/$LAG" --mend "$WORK/mend-$W" > "$K/said.txt" 2>&1 || rm -f "$K/$LAG"
    if [ -f "$K/$LAG" ] && [ -d "$WORK/mend-$W" ]; then
      tar -cf "$K/$MENDED" -C "$WORK" "mend-$W"
      [ -n "${LAY_DRY:-}$PART" ] || node scan/tools/twin-r2.mjs put "$W" "$K/$LAG" "$K/$MENDED" | grep -v ": kept"
      echo "  $W: its depth's own frames found: $(grep -c . "$K/said.txt") lines;$(grep -o "BETWEEN A PICTURE AND ITS DEPTH'S FRAME.*" "$K/said.txt" | cut -c40-200 | head -1)${PART:+ (the store refused some of its parts: for tonight only)}"
    else echo "  $W: its depth's own frames NOT found: $(grep -E "Error|exit" "$K/said.txt" | tail -1 | cut -c1-200)"; rm -rf "$WORK/mend-$W"; fi
    rm -rf "$WORK/full-$W"
  else tar -xf "$K/$MENDED" -C "$WORK"; fi
}

# THE PHONE'S OWN REFERENCE, made from the walks where they stand tonight (docs/TWIN-TUNING.md 6.24), whichever way this ends: a night that failed to
# send it is made good by the next. Only MADE here, where the walks are not moved yet; S4 sends it when the maps are kept, so that the phone and its
# maps change together. TONIGHT: a walk that is not laid then goes by this one, not by the bent one it replaces; where it cannot be matched, as it was
TONIGHT=""
reference() {
  [ "${LAY_REF:-}" = yes ] && [ -s "$WORK/laid.txt" ] || return 0
  local LD=() D W; for D in "${ALL[@]}"; do grep -qx "${D##*-}" "$WORK/laid.txt" && LD+=("$D"); done
  [ ${#LD[@]} -ge 2 ] || return 0
  node --max-old-space-size=6000 scan/tools/reference-laid.mjs make "$WORK/ref.bin" "${LD[@]}" 2>&1 | cut -c1-400
  if [ -z "$TONIGHT" ] || [ ! -f "$WORK/ref.bin" ]; then return 0; fi
  for D in "${ALL[@]}"; do W="${D##*-}"; grep -qx "$W" "$WORK/laid.txt" && continue; grep -q '"by":"the reference"' "$D/onref.json" 2>/dev/null || continue
    echo "  $W: not laid; placed again by the reference as it now is:"; mv "$D/onref.json" "$D/onref-was.json"
    node scan/tools/twin-onref.mjs --plan "$D" "$WORK/ref.bin"; [ -f "$D/onref.json" ] || mv "$D/onref-was.json" "$D/onref.json"; done
}
# (word photoplace, docs/TWIN-TUNING.md 6.75) A PLACE GIVEN BY THE PHOTOS IS THERE FOR THE LAYING AND FOR NOTHING ELSE: a walk that came by one and is not laid when this ends has none again, however this ends. Else nobody would find out one put 6 ft
# wrong, and the sky and the light, the ground and the page would read it where the photos alone had it. The name is photo_place.py's BY; kept beside the walk as onref-photos.json, on this machine only
unlaid() { local D; for D in "${ALL[@]}"; do grep -q '"by":"its photos, on the walks that stand"' "$D/onref.json" 2> /dev/null || continue
  mv "$D/onref.json" "$D/onref-photos.json"; echo "  ${D##*-}: found by its photos and NOT LAID, for $([ -n "$TONIGHT" ] && echo "the laying does not bear that place out" || echo "the laying took nothing tonight"): no place, as before."; done; }
# (word apart, 2026-12-29, docs/TWIN-TUNING.md 6.94) A STRETCH NO PHOTO TIED AND THE OTHER WALKS SAY NO TO HAS NO PLACE TONIGHT: asked of the walks as they stand when this ends, laid tonight or on an earlier night, before the reference is made of them
# and before S4 moves them. The mark is on the onref.json the move reads and never on the one kept for the next night (onref-laid.json), which therefore starts from the place it had. Not asked for want of anything: every stretch stands as it was.
# Off: TUNE_NEW=apart asks for it, TUNE_OLD=apart turns it back; to make it live, APART=yes in the next line
APART=""; [[ " ${TUNE_NEW:-} " =~ [,\ ]apart[,\ ] ]] && APART=yes; [[ " ${TUNE_OLD:-} " =~ [,\ ]apart[,\ ] ]] && APART=""
apart() { [ -n "$APART" ] && [ -s "$WORK/laid.txt" ] || return 0
  local LD=() D; for D in "${ALL[@]}"; do grep -qx "${D##*-}" "$WORK/laid.txt" && LD+=("$D"); done; [ ${#LD[@]} -ge 2 ] || return 0
  timeout 20m node --max-old-space-size=6000 scan/tools/apart.mjs --write "${LD[@]}" 2>&1 | cut -c1-400; [ "${PIPESTATUS[0]}" = 0 ] || echo "  THE STRETCHES NO PHOTO TIED COULD NOT BE ASKED: each stands as the laying left it."; }
trap 'unlaid; apart; reference' EXIT

# WHERE EACH WALK STARTS: an earlier night's own placing by this very step, when the walk has one, before the map's reference: a map already
# good then stays where it is, and only what is new moves (walk_graph.py knows its own files)
for D in "$@"; do W="${D##*-}"; mkdir -p "$WORK/was-$W"
  [ -n "${LAY_DRY:-}${LAY_FRESH:-}" ] || node scan/tools/twin-r2.mjs parts "$W" "$WORK/was-$W" onref-laid.json > /dev/null 2>&1
  no_print "$WORK/was-$W/onref-laid.json"
  # (the bench's start=live puts the live maps' own file there, and that one may be marked: apart.mjs. It starts from the place it had)
  if grep -q '"apart":' "$WORK/was-$W/onref-laid.json" 2> /dev/null; then node scan/tools/apart.mjs --lift "$WORK/was-$W/onref-laid.json" || echo "  $W: the marks of an earlier night could not be taken off: a stretch the other walks said no to starts with no place"; fi
  [ -f "$WORK/was-$W/refused.txt" ] && echo "::warning::$W: where an earlier update laid it COULD NOT BE READ: tonight it starts from the map's reference"
  if grep -q '"by":"the walks together"' "$WORK/was-$W/onref-laid.json" 2>/dev/null; then [ -f "$D/onref.json" ] && cp "$D/onref.json" "$D/onref-map.json"; cp "$WORK/was-$W/onref-laid.json" "$D/onref.json"; echo "$W" >> "$WORK/laid.txt"; echo "  $W: starts where an earlier update laid it"; fi
done
[ -s "$WORK/laid.txt" ] || touch "$WORK/first.txt"        # (no walk of this map was laid before tonight)
# (of those, the ones whose heights are over ONE zero, the most of them: a walk left out on some night kept the zero of an earlier one)
[ -s "$WORK/laid.txt" ] && node scan/tools/lay-pick.mjs --one-zero "$WORK/laid.txt" "$@"

export -f frames; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'frames {}'
# (A WALK LEFT WITH NO PLACE, 2026-12-26, docs/TWIN-TUNING.md 6.75: looked for by its photos among those of the walks that stand, which stay where they are; found, or refused with its reason (photo_place.py). One found is laid
# with the rest below, or has no place after all (unlaid, above). One that has a place, by the reference or its own corners, is not asked. Off: TUNE_NEW=photoplace asks for it, TUNE_OLD=photoplace turns it back)
BY_PHOTOS=""; [[ " ${TUNE_NEW:-} " =~ [,\ ]photoplace[,\ ] ]] && BY_PHOTOS=yes; [[ " ${TUNE_OLD:-} " =~ [,\ ]photoplace[,\ ] ]] && BY_PHOTOS=""
if [ -n "$BY_PHOTOS" ]; then
  A=(); B=(); for D in "$@"; do W="${D##*-}"; R="$WORK/raw-$W"; M="-"; [ -d "$WORK/mend-$W" ] && M="$WORK/mend-$W"
    if [ -f "$D/onref.json" ]; then ln -sfn "$(realpath "$D")" "$R"; A+=(--stands "$R" "$R" "$M"); elif SAID="$(node scan/tools/twin-onref.mjs --noplace "$D" 2> /dev/null)"; then ln -sfn "$(realpath "$D")" "$R"; B+=(--lost "$R" "$R" "$M"); elif [ -n "$SAID" ]; then echo "  $W: $SAID"; else echo "  $W: whether it has a place could not be asked: not looked for by its photos"; fi; done
  if [ ${#B[@]} -eq 0 ]; then echo "WALKS WITH NO PLACE, TO BE LOOKED FOR BY THEIR PHOTOS: none."
  else timeout 60m python -I scan/tools/photo_place.py place "$WORK/place" ${A[@]+"${A[@]}"} "${B[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || echo "  THE LOOK BY PHOTOS DID NOT FINISH: a walk it had not placed has no place, as before."; rm -rf "$WORK/place"; fi
fi
P=(); G=(); IDS=()
for D in "$@"; do
  W="${D##*-}"; [ -f "$D/onref.json" ] || { echo "  $W: not on the map's reference: not laid with the others"; continue; }
  # (a walk whose grids could not be put right has no depth of its own to give: its photos are tied by the others')
  M="-"; [ -d "$WORK/mend-$W" ] && M="$WORK/mend-$W"; L="-"; [ -f "$WORK/k-$W/$LAG" ] && L="$WORK/k-$W/$LAG"
  R="$WORK/raw-$W"; ln -sfn "$(realpath "$D")" "$R"        # (both tools name a walk by its folder)
  P+=(--walk "$R" "$R" "$M"); G+=(--walk "$R" "$L"); [ "$L" != - ] && G+=("$R"); IDS+=("$W")
done
[ ${#IDS[@]} -ge 2 ] || { echo "THE WALKS LAID ON ONE ANOTHER: ${#IDS[@]} walk to lay; nothing done."; exit 0; }
# (A WALK THE MAP HAS 8 TO 16 ft OUT, 2026-12-25, docs/LIDAR-GATES.md row 20: its ties are asked again and not thrown out, photo_ties.py's `again`. Off until the
# bench has judged it: FAR_TIES=yes in the next line makes it live; before that TUNE_NEW=farties asks for it, and after it TUNE_OLD=farties turns it back)
FAR_TIES=""; [[ " ${TUNE_NEW:-} " =~ [,\ ]farties[,\ ] ]] && FAR_TIES=yes; [[ " ${TUNE_OLD:-} " =~ [,\ ]farties[,\ ] ]] && FAR_TIES=""
timeout 60m python -I scan/tools/photo_ties.py "$WORK/ties.npz" "${P[@]}" ${FAR_TIES:+--again 1} 2>&1 | grep -v "^  walk" | tail -8 | cut -c1-700
[ -f "$WORK/ties.npz" ] || { echo "THE WALKS LAID ON ONE ANOTHER: no ties; left as the map has them."; exit 0; }
# (KEEP_BACK=<0 to 3>, the bench: a quarter of the ties between walks taken out before anything is solved, to judge the whole by; ties_back.py)
if [ -n "${KEEP_BACK:-}" ] && [ -n "${LAY_DRY:-}" ]; then BD=(); for W in "${IDS[@]}"; do BD+=("$WORK/raw-$W"); done; python -I scan/tools/ties_back.py "$WORK/ties.npz" "$WORK/back.npz" "$KEEP_BACK" "${BD[@]}" || exit 0; fi
# (and the bench's trial with no corner marked, tune-measure.sh lay new=bytrail: the walks stand here where ties over a far reach put them, some of the tiles kept back among them: placed again without those)
if [ -n "${TRAIL_TIES:-}" ] && [ -n "${KEEP_BACK:-}" ] && [ -n "${LAY_DRY:-}" ]; then
  # (not done: the walks still stand by ties the judge was to be kept, so neither the laying nor the judging goes on)
  python -I scan/tools/trail_start.py keptback "$WORK/ties.npz" "$WORK/back.npz" "$TRAIL_PLACED" "$TRAIL_STARTS" "$TRAIL_TIES" "${TRAIL_LIKE:--}" "${BD[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { rm -f "$WORK/back.npz"; touch "$WORK/not-kept-back"; echo "THE TIES KEPT BACK COULD NOT BE KEPT BACK: nothing laid."; exit 0; }
fi
# (the photos are what vouches for the rest: too few ties between walks, or too many that other ties of the same walks speak against, and it stands down)
python -I -c 'import sys, numpy as np; z = np.load(sys.argv[1]); n = int((z["wa"] != z["wb"]).sum()); w = float(z["wild"]) if "wild" in z else 0.
if n < 60 or w > 25: print(f"THE WALKS LAID ON ONE ANOTHER: {n} ties between walks, {w:.0f}% of those asked about found wrong: too weak; left as the map has them."); sys.exit(1)' "$WORK/ties.npz" || exit 0
# HOW STIFF THE PHONE'S PATH IS HELD, the map's own to choose (docs/TWIN-TUNING.md 6.19: what suits one lot refused itself on the other): solved
# both ways, and of those believed the one taken that leaves the map's walks nearest one another by photo ties its solve never saw (lay-pick.mjs)
solve() { # <name> <knobs...>
  local N="$1"; shift; echo "THE PHONE'S PATH HELD $N ($*):"
  timeout 60m python -I scan/tools/walk_graph.py "$WORK/graph-$N" "${G[@]}" --ties "$WORK/ties.npz" "$@" > "$WORK/graph-$N.txt" 2>&1; grep -E "$SEE" "$WORK/graph-$N.txt" | cut -c1-700
}
# (TUNE_NEW=join, off, 2026-12-25, docs/TWIN-TUNING.md 6.70: what an earlier night laid and its ties still bear out stands, and the rest is laid on it. A walk all of which stands says "out" in its file: it keeps
# its onref.json as it is and is still counted among the laid, lay-pick.mjs --take. And the phone's reference takes nothing from a stretch the laying left where it was, reference-laid.mjs)
# (TUNE_NEW=secondlook, off, 2026-12-26, docs/TWIN-TUNING.md 6.72 b: where every walk starts by the photos' vote, trail_start.py, the solve is judged against that vote fairly, walk_graph.py by_vote, and a walk not sure is put down with the rest but not on the list of the laid)
# (--today: a moment far from any tie is held loosely to where the map has it, 15 in; without it the first lot refused itself, 6.23)
solve stiff --bend 3 --wander 0.4 --turn 0.1 --votes 1 --today 15
solve loose --bend 0 --wander 0.65 --turn 0.14 --votes 1 --today 15
rm -rf "$WORK/graph"; node scan/tools/lay-pick.mjs "$WORK" stiff,loose "${IDS[@]}" || exit 0
rm -f "$WORK/laid.txt"; TONIGHT=yes
for D in "$@"; do W="${D##*-}"; [ -f "$WORK/graph/graph-$W.json" ] || continue
  node scan/tools/lay-pick.mjs --take "$D" "$WORK/graph" "$W" || continue
  echo "$W" >> "$WORK/laid.txt"; cp "$D/onref.json" "$D/onref-laid.json"; [ -n "${LAY_DRY:-}" ] || node scan/tools/twin-r2.mjs put "$W" "$D/onref-laid.json" | grep -v ": kept"
done
touch "$WORK/laid.txt"; echo "THE WALKS LAID ON ONE ANOTHER: $(grep -c . "$WORK/laid.txt") of ${#IDS[@]} walks stand where the graph has them, the rest where the map had them."
exit 0
