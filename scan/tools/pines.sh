#!/usr/bin/env bash
# S12's task `pines` (docs/TWIN-TUNING.md 6.123): where the evergreens of the second lot are lost between the walks' photos and the map. Six walks named afresh by the labeller the map's update uses, one map made of them by the bench's own steps, and the print
# (pine_trail.py). Leave `walks` and `pack` alone: the walks are written here. Nothing live changes; no agent or person opens a photo; no Modal. Kept, private: study/twin-tune/pines-<run>.json.
#   pines.sh [graph=cu1m] [before=yard-labeller-v3|no] [live=no]      before: the labeller the maps used until 2026-12-05, asked beside today's. live=no: not held to the live update of 2026-12-31 (then the print is of this map and of no other)
#   pines.sh told=<run>                                               the crowns the owner has told of (pines-told-<run>.json, kept beside), followed to where they were lost; a minute
# THE WALK KEPT UNREAD (docs/TWIN-TUNING.md 6.118 (8)): every asking of the store goes through ask(), which stops the run where that walk is named, and where a made map or a study pack is asked for (both hold it). scan/test/pines.test.js holds it to that.
# Log: counts, shares, distances, kinds and walk ids.
set -euo pipefail
stop() { echo "$1"; exit 1; }
KEPT=1798409126535; SIX="1798666624082 1796846156385 1796674435810 1796506957481 1796332044737 1796247961444"; FIRST=1798666624082; MAP=1796674435810
ask() { local a; for a in "$@"; do case "$a" in *"$KEPT"*) stop "the walk kept unread is asked for: NOTHING IS READ" ;; maps-* | *study-r2*) stop "made maps and study packs hold the walk kept unread: neither is fetched here" ;; esac; done; node "$@"; }
case "${ASKED:-} ${RUN:-} ${PACK:-} $*" in *"$KEPT"*) stop "the walk kept unread is named: NOTHING IS READ" ;; esac
[[ "${RUN:-}" =~ ^[a-z0-9]{1,20}$ ]] || stop "run= wants a name of small letters and figures"; [ -z "${ASKED:-}" ] || stop "pines: leave walks empty, they are written in pines.sh"
GRAPH=cu1m; BEFORE=yard-labeller-v3; LIVE=--live; TOLD=""
for w in "$@"; do case "$w" in graph=*) GRAPH="${w#*=}" ;; before=*) BEFORE="${w#*=}" ;; live=no) LIVE="" ;; told=*) TOLD="${w#*=}" ;; *) stop "pines: not a word it knows: $w" ;; esac; done
[[ "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$BEFORE" =~ ^(no|[a-z0-9.-]{1,60})$ && "$TOLD" =~ ^[a-z0-9]{0,20}$ ]] || stop "graph=<run> before=<labeller>|no told=<run>"
run() { "$@" 2>&1 | cut -c1-890; return "${PIPESTATUS[0]}"; }

run python -I scan/tools/pine_trail.py --selftest $([ -n "$TOLD" ] || echo whole) || stop "THE SELF-TEST FAILED: nothing read"
if [ -n "$TOLD" ]; then ask scan/tools/tune-r2.mjs get got "pines-$TOLD.json" "pines-told-$TOLD.json" > /dev/null || stop "that run, or what the owner told of it, is not kept"; run python -I scan/tools/pine_trail.py told "got/pines-$TOLD.json" "got/pines-told-$TOLD.json"; exit $?; fi

# (the update's own word for which labeller: read where the update has it, so that the two cannot part)
L=$(sed -nE 's/^ *YARD_LABELLER: *([a-z0-9.-]{1,60}) *$/\1/p' .github/workflows/scan-after-walk.yml | sort -u); [ -n "$L" ] && [ "$(wc -l <<< "$L")" = 1 ] || stop "which labeller the update uses could not be read"
ask scan/tools/model-get.mjs "$L.onnx" yard.onnx && ask scan/tools/model-get.mjs "$L.json" yard.json || stop "the labeller could not be had"; echo "THE LABELLER: $L."
# (both asked for an answer to one blank picture before any walk is fetched: a file that is there and will not load is found here)
run python -I scan/tools/pine_trail.py answers yard.onnx yard.json || stop "THE LABELLER GIVES NO ANSWER: nothing read"
OLD=(); if [ "$BEFORE" != no ]; then if ask scan/tools/model-get.mjs "$BEFORE.onnx" before.onnx && ask scan/tools/model-get.mjs "$BEFORE.json" before.json && run python -I scan/tools/pine_trail.py answers before.onnx before.json; then OLD=(--before before.onnx before.json); echo "ASKED BESIDE IT: $BEFORE."; else echo "$BEFORE is not to be had, or gives no answer: today's alone."; fi; fi

npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true
rm -rf base got; mkdir base; ln -s "$PWD/scan" base/scan; ln -s "$PWD/public" base/public; : > base/m1-dirs.txt
for W in $SIX; do
  # (the parts the map's update reads, as the phone sent them)
  ask scan/tools/twin-r2.mjs parts "$W" "base/m1-$W" 'cloud-*' 'labels-*' view-kind.bin view-rgb.bin view.json start.json owner-trunks.json live.json meta.json 'track-*' 'keys-*' 'key-*.sem' 'key-*.rdepth' 'key-*.sdepth' 'key-*.jpg' planes.json 'feet-*' 'pts-*' 'near-*' yard-labels.npz | tail -1
  [ ! -f "base/m1-$W/refused.txt" ] && [ -s "base/m1-$W/meta.json" ] && ls "base/m1-$W"/key-*.jpg "base/m1-$W"/key-*.rdepth > /dev/null 2>&1 || stop "$W: the store did not give all of it: run it again"
  # (the bench wants each walk twice: as sent, and the one it moves onto the map)
  mkdir "base/raw-$W"; find "base/m1-$W" -maxdepth 1 -type f ! -name 'key-*' -exec cp -t "base/raw-$W" {} +
  ask scan/tools/tune-r2.mjs get got "mend-$W.tar" > /dev/null && tar -xf "got/mend-$W.tar" -C base || stop "$W: its mended depth could not be had"; rm -rf got
  echo -n " m1-$W" >> base/m1-dirs.txt
done
ask scan/tools/tune-r2.mjs get got "graph-$GRAPH.tar" > /dev/null || stop "that graph is not kept"; IN=$(tar -tf "got/graph-$GRAPH.tar") || stop "that graph could not be read"; [[ "$IN" != *"$KEPT"* ]] || stop "the graph $GRAPH was laid with the walk kept unread: another is wanted"; rm -rf got
ask scan/tools/after-walk.mjs edits "base/m1-$FIRST" base/m1-edits.json | tail -1; [ -s base/m1-edits.json ] || stop "what the owner erased on the map could not be read"
ask scan/tools/lidar-built.mjs "base/m1-$FIRST" base/m1-lidar.json | cut -c1-300; [ -s base/m1-lidar.json ] || stop "the lidar's file could not be read"
bash scan/tools/tune-graph-in.sh "$GRAPH" base; for W in $SIX; do [ -s "base/raw-$W/onref.json" ] || stop "$W has no place in the graph $GRAPH"; done

start=$(date +%s); D=(); for W in $SIX; do D+=("base/m1-$W"); done
run python -I scan/tools/pine_trail.py name yard.onnx yard.json ${OLD[@]+"${OLD[@]}"} "${D[@]}" || stop "NOT NAMED: no map is made"; echo "  $(( $(date +%s) - start )) s to name them"
for W in $SIX; do [ "$(ls "base/m1-$W" | grep -c '\.ade$')" = "$(ls "base/m1-$W" | grep -c '\.yk$')" ] && ls "base/m1-$W"/key-*.ade > /dev/null 2>&1 || stop "$W: photos without names"; done

start=$(date +%s); (cd base && bash scan/tools/tune-make.sh "$MAP" maps-pines mend=yes far=25:1:never sky=2:15:30 study=default+pines) 2>&1 | cut -c1-890 | tee made.txt
echo "  $(( $(date +%s) - start )) s to make the map"
! grep -qE "left as the pack has it|no mended grids here|NO MAP IS MADE|Traceback" made.txt && [ "$(grep -c "put on the map again by its" made.txt)" = 6 ] || stop "NOT EVERY WALK WAS MOVED ONTO THE MAP WITH ITS MENDED DEPTH: nothing is told"
[ -s "base/m1-$FIRST/pines.npz" ] || stop "THE MAP WAS NOT MADE: nothing is told"
start=$(date +%s); run python -I scan/tools/pine_trail.py read "base/m1-$FIRST/pines.npz" base/m1-lidar.json "pines-$RUN.json" $LIVE || stop "NOTHING IS TOLD"
echo "  $(( $(date +%s) - start )) s to read it"; ask scan/tools/tune-r2.mjs put "pines-$RUN.json"
