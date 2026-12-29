#!/usr/bin/env bash
# What S12's task `replays step=cameras` reads from the videos' Modal volume (docs/TWIN-TUNING.md 6.92 (2) 4): where the kept solves of the two captures put their frames. Files are read and nothing is run there; nothing is solved again.
# Into cam-1 and cam-2: images.bin, c2w.npy (the locked walk's kept store, the twin's own frame), fps. Sizes only are printed.
set -euo pipefail
V="${VOLUME:-lawn-scan-video}"
grab() { modal volume get "$V" "$1" "$2" > got.txt 2>&1 || { echo "could not be read from the volume: ${1##*/}"; rm -f got.txt; return 1; }; rm -f got.txt; }
for q in 1:1797627607573-mended2:fps.txt 2:1797887116146-reg:fps-new.txt; do IFS=: read -r N T F <<< "$q"
  rm -rf "cam-$N"; mkdir "cam-$N"; grab "$T/best.txt" "cam-$N/best"; M=$(tr -d '\n\r ' < "cam-$N/best" | sed 's#^/v/##'); grab "$M/images.bin" "cam-$N/images.bin"; grab "$T/$F" "cam-$N/fps" || { rm -f "cam-$N/fps"; echo "  (its frame rate is not kept: 4 a second)"; }
  [ "$N" = 2 ] || grab "$T/out/store/c2w.npy" "cam-$N/c2w.npy"; echo "capture $N: $(du -sm "cam-$N" | cut -f1) MB of its solve."
done
