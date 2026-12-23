#!/usr/bin/env bash
# What S13 (.github/workflows/scan-twin-clean.yml) reads from the videos' Modal volume, a file at a time (reading costs
# nothing). Prints sizes only.
#   check                     the run's name and the words are what they should be
#   cameras <cap> <tag>       that capture's frame cameras alone, into store-<cap>/
#   depth <cap> <tag>         its depth pictures, sky and cameras into store-<cap>/, its solve into model-<cap>/
set -euo pipefail
V="${VOLUME:-lawn-scan-video}"
grab() { modal volume get "$V" "$1" "$2" > /tmp/got.txt 2>&1 || { echo "could not be read from the volume: ${1##*/}"; tail -1 /tmp/got.txt | cut -c1-200; return 1; }; }
case "$1" in
  check)
    [[ "$RUN" =~ ^[a-z0-9]{1,20}$ ]] || { echo "run: small letters and figures"; exit 1; }
    [[ "${WORDS:-}" =~ ^[a-z0-9=.\ -]*$ ]] || { echo "words: small letters, figures, = . -"; exit 1; } ;;
  cameras)
    mkdir -p "store-$2"; grab "$3/out/store/c2w.npy" "store-$2/c2w.npy" ;;
  depth)
    mkdir -p "store-$2" "model-$2"
    for f in depth_mm.npy K.npy c2w.npy sky.npy; do grab "$3/out/store/$f" "store-$2/$f"; done
    for f in about.json kept.npy go.npy; do grab "$3/out/store/$f" "store-$2/$f" || true; done
    grab "$3/best.txt" "store-$2/best"
    M=$(tr -d '\n\r ' < "store-$2/best" | sed 's#^/v/##')
    for f in cameras.bin images.bin points3D.bin; do grab "$M/$f" "model-$2/$f"; done
    grab "$3/fps-new.txt" "store-$2/fps" > /dev/null 2>&1 || rm -f "store-$2/fps"
    echo "$2: $(du -sm "store-$2" | cut -f1) MB of depth pictures, $(du -sm "model-$2" | cut -f1) MB of solve$([ -f "store-$2/fps" ] && echo ", $(tr -d '\n' < "store-$2/fps") frames a second")." ;;
esac
