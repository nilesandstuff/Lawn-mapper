#!/usr/bin/env bash
# S12's task `names` (docs/TWIN-TUNING.md 6.92 (2) 2 and 5): each replay's pictures shrunk by area to the width the walks' own have, and named by the yard labeller the map's update uses, on this free runner; kept as
# study/twin-tune/small-<replay>.tar (its own folder: pictures, .yk, yard-kinds.json). The full pictures stay in raw-<replay>.tar.*, not touched. Reads only private files; the live update has no part in it, and no walk's own names are written over.
#   replay-names.sh <replay>[,<replay>] [width=<px>]      PACK: the lot's study pack, whose names say whether the labeller here is the one that made them
# Log: counts and shares, walks by id.
set -euo pipefail
WALKS="${1:-}"; WIDE=""; shift || true; for w in "$@"; do case "$w" in width=*) WIDE="${w#*=}" ;; *) echo "names: not a word it knows: $w"; exit 1 ;; esac; done
[[ "$WALKS" =~ ^[0-9]{13}(,[0-9]{13})*$ && "$WIDE" =~ ^([1-9][0-9]{2,3})?$ && "${PACK:-}" =~ ^[0-9]{13}$ ]] || { echo "names wants the replays by name (walks), and at most width=<px>"; exit 1; }
# (the update's own word for which labeller: read where the update has it, so that the two cannot part)
L=$(sed -nE 's/^ *YARD_LABELLER: *([a-z0-9.-]{1,60}) *$/\1/p' .github/workflows/scan-after-walk.yml | sort -u); [ -n "$L" ] && [ "$(wc -l <<< "$L")" = 1 ] || { echo "which labeller the update uses could not be read"; exit 1; }
python scan/tools/replay_names.py --selftest > self.txt 2>&1 || { tail -3 self.txt | cut -c1-300; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; cut -c1-300 self.txt
node scan/tools/model-get.mjs "$L.onnx" yard.onnx && node scan/tools/model-get.mjs "$L.json" yard.json || { echo "the labeller could not be had"; exit 1; }
rm -rf pack pics; node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.yk' '*/key-*.rdepth' '*/keys-*' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack
Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1); N=0
for D in pics/m*-*; do [ -d "$D" ] || continue; [ -z "$Y" ] || [ -f "$D/yard-kinds.json" ] || cp "$Y" "$D/"; ls "$D"/key-*.yk > /dev/null 2>&1 || continue
  python scan/tools/replay_names.py like "$D" yard.onnx yard.json 8 2>&1 | cut -c1-300; [ "${PIPESTATUS[0]}" = 0 ] || { echo "THE PACK'S NAMES ARE NOT THIS LABELLER'S ($L): nothing is named"; exit 1; }; N=$((N + 1)); done
[ "$N" -gt 0 ] || { echo "the pack holds no walk with names: nothing to hold the labeller to, nothing is named"; exit 1; }
if [ -z "$WIDE" ]; then python scan/tools/replay_names.py width pics/m*-* > wide.txt 2>&1 || { cut -c1-300 wide.txt; echo "say width=<px>"; exit 1; }; head -1 wide.txt | cut -c1-300; WIDE=$(tail -1 wide.txt); fi
rm -rf pics
for W in ${WALKS//,/ }; do
  rm -rf got "raw-$W" "small-$W"; node scan/tools/tune-r2.mjs get got "raw-$W.tar.*" > /dev/null; ls got/raw-"$W".tar.* > /dev/null 2>&1 || { echo "$W: not packed yet (task pack)"; exit 1; }; cat got/raw-"$W".tar.* | tar -xf -; rm -rf got
  python scan/tools/replay_names.py make "raw-$W" "small-$W" yard.onnx yard.json "$WIDE" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && ls "small-$W"/key-*.yk > /dev/null 2>&1 || { echo "$W: NOTHING NAMED, nothing kept"; exit 1; }
  tar -cf "small-$W.tar" "small-$W"; node scan/tools/tune-r2.mjs put "small-$W.tar"; rm -rf "raw-$W" "small-$W" "small-$W.tar"
done
