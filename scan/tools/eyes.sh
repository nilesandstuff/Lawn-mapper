#!/usr/bin/env bash
# THE OWNER'S EYES, the bench's part (core session, 2026-12-31; docs/SCAN-PLAN.md, the last section). S12, task=eyes, walks left empty; pack= says which lot, and lot= must agree with it.
#   show=<map on trial> was=<today's map> lot=<first|second> say=<a line of eyes-words.json> [by=squares|drawn]    the two maps beside one another in the 3D view: /together.html?lot=<lot>&trial=1 (eyes_pair.py). by=drawn: the same dots drawn otherwise (own-line; docs/TWIN-TUNING.md 6.115), the places where most go faint
#   take=yes lot=                                              those two maps taken away again; what the owner said is kept
#   ask=floor lot= maps=<today's>+<another>[+..] graph=<their laying> [most=12]      places to ask the owner about, drawn on the walks' photos: /ask.html (eyes_ask.py)
#   judge=<map>+<map>.. lot= graph=<their laying>              the maps beside what the owner answered (owner_truth.py), a print
# The log is public: counts, square feet and inches. No photo is opened by any of it.
set -euo pipefail
stop() { echo "$1"; exit 1; }
SHOW=""; WAS=""; TAKE=""; ASK=""; MAPS=""; JUDGE=""; GRAPH=""; LOT=""; KEY=""; BY=ground; MOST=12
for w in "$@"; do case "$w" in show=*) SHOW="${w#*=}" ;; was=*) WAS="${w#*=}" ;; take=yes) TAKE=yes ;; ask=floor) ASK=floor ;; maps=*) MAPS="${w#*=}" ;; judge=*) JUDGE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; lot=first|lot=second) LOT="${w#*=}" ;; say=*) KEY="${w#*=}" ;; by=ground|by=squares|by=drawn) BY="${w#*=}" ;; most=*) MOST="${w#*=}" ;; *) stop "eyes: not a word it knows: $w" ;; esac; done
for w in "${SHOW:-x}" "${WAS:-x}" "${KEY:-x}" "${GRAPH:-x}" ${MAPS//+/ } ${JUDGE//+/ }; do [[ "$w" =~ ^[a-z0-9]{1,20}$ ]] || stop "a name: small letters and figures, not $w"; done
[ "$(( ${#SHOW} > 0 )) $(( ${#TAKE} > 0 )) $(( ${#ASK} > 0 )) $(( ${#JUDGE} > 0 ))" != "0 0 0 0" ] && [ $(( (${#SHOW} > 0) + (${#TAKE} > 0) + (${#ASK} > 0) + (${#JUDGE} > 0) )) = 1 ] || stop "eyes: one of show=, take=yes, ask=floor and judge="
[[ "$MOST" =~ ^[1-9][0-9]?$ ]] || stop "most=<how many places, under 100>"; [[ "${PACK:-}" =~ ^[0-9]{13}$ ]] && [[ "${RUN:-}" =~ ^[a-z0-9]{1,20}$ ]] || stop "pack= and run= are wanted"
FIRST=1796420902873; [ -n "$LOT" ] && { [ "$LOT" = first ] && [ "$PACK" = "$FIRST" ] || { [ "$LOT" = second ] && [ "$PACK" != "$FIRST" ]; }; } || stop "lot=first goes with the first lot's pack, lot=second with the second's"

made() {      # <map> <file>..: those files of a made map, into maps-<map>/; a map of another lot is refused, or the owner is shown one lot under the other's name
  local M="$1"; shift; node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null || stop "not made yet, or it could not be fetched: $M"
  tar -xf "got/maps-$M.tar" "${@/#/maps-$M/}" "maps-$M/walks.txt" || stop "$M holds not all that is wanted of it"; rm -f "got/maps-$M.tar"; grep -qx "$PACK" "maps-$M/walks.txt" || stop "$M is not a map of the lot named: the pack's walk is not in it"; }

if [ -n "$TAKE" ]; then node scan/tools/eyes-r2.mjs drop "$LOT"; exit 0; fi

if [ -n "$SHOW" ]; then
  [ -n "$WAS" ] && [ -n "$KEY" ] || stop "show=<map> was=<today's map> lot= say=<a line of eyes-words.json>"; [ "$SHOW" != "$WAS" ] || stop "a map beside itself"
  python -I scan/tools/eyes_pair.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED: nothing made"
  made "$WAS" mapcloud.bin; made "$SHOW" mapcloud.bin
  # (what the live view shows today, so that "today" is said only of what is live; when it cannot be had that is said, and no more)
  LIVE=(); if node scan/tools/twin-r2.mjs parts "$PACK" at mapwalks.json > /dev/null 2>&1; then CW=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1])).get("cloudWalk") or "")' at/mapwalks.json 2> /dev/null || true); [[ "$CW" =~ ^[0-9]{13}$ ]] && node scan/tools/twin-r2.mjs parts "$CW" live mapcloud.bin > /dev/null 2>&1 && [ -s live/mapcloud.bin ] && LIVE=(--live live/mapcloud.bin) || true; fi
  [ ${#LIVE[@]} -gt 0 ] || echo "  The live map's own dots could not be had: whether $WAS is what is live is not checked."
  ID="$SHOW$(python3 -I -c 'import time; n = int(time.time()); s = ""
while n: s = "0123456789abcdefghijklmnopqrstuvwxyz"[n % 36] + s; n //= 36
print(s)')"
  python -I scan/tools/eyes_pair.py make "maps-$WAS/mapcloud.bin" "maps-$SHOW/mapcloud.bin" out --id "$ID" --lot "$LOT" --say "$KEY" --of "$WAS" "$SHOW" --by "$BY" "${LIVE[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s out/trial.json ] || stop "NOTHING CAME OF IT: nothing put"
  node scan/tools/eyes-r2.mjs put "$LOT" out/trial-*.bin out/trial.json; exit 0
fi

[ -n "$GRAPH" ] || stop "graph=<the laying the maps were made on>"
node scan/tools/eyes-r2.mjs get "$LOT" said answers.json     # (an answer that cannot be read is an error, and the run ends: nobody is asked twice for that)

if [ -n "$JUDGE" ]; then
  [ -s said/answers.json ] || stop "the owner has answered nothing here yet"; python -I scan/tools/owner_truth.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED"
  A=(); for M in ${JUDGE//+/ }; do made "$M" structures.json; A+=("$M=maps-$M"); done; python -I scan/tools/owner_truth.py beside said/answers.json "$GRAPH" "${A[@]}" 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
fi

[ -n "$MAPS" ] || stop "ask=floor lot= maps=<today's>+<another>.. graph="
python -I scan/tools/eyes_ask.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED: nothing asked"
ARGS=(); for M in ${MAPS//+/ }; do made "$M" structures.json surfaces-map.json; ARGS+=(--map "$M=maps-$M"); done
# which walks: those the graph itself has a place for, and that the first map named was made from; never the workflow's own list
node scan/tools/tune-r2.mjs get graph-ask "graph-$GRAPH.tar" > /dev/null || stop "the graph $GRAPH could not be had"; mapfile -t IDS < <(tar -tf "graph-ask/graph-$GRAPH.tar" | sed -n 's/.*graph-\([0-9]\{13\}\)\.json$/\1/p' | sort -u | grep -xFf "maps-${MAPS%%+*}/walks.txt"); rm -rf graph-ask; [ ${#IDS[@]} -gt 0 ] || stop "the graph $GRAPH has none of the walks the maps were made from"
node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/key-*.rdepth' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1 || true)
for N in "${IDS[@]}"; do      # (as tune-measure.sh fetches them for its own readings of the photos' depth)
  rm -rf got-raw; node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || stop "a walk could not be fetched: run it again"; ls got-raw/raw-"$N".tar.* > /dev/null 2>&1 || { echo "  $N: not packed, left out"; continue; }; cat got-raw/raw-"$N".tar.* | tar -xf -; rm -rf got-raw
  P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -z "$Y" ] || [ -f "$P/yard-kinds.json" ] || cp "$Y" "$P/"
  G="mend-$N"; if HAVE=$(node scan/tools/tune-r2.mjs get got-mend "mend-$N.tar" 2>&1); then tar -xf "got-mend/mend-$N.tar"; elif [[ "$HAVE" != *"not kept yet: mend-$N.tar"* ]]; then stop "  $N: its mended depth could not be fetched, which does not say that it has none: run it again"; else G="own-$N"; mkdir -p "$G"; find "$P" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$N"/keys-*.json "$G/"; fi; rm -rf got-mend
  ARGS+=(--walk "raw-$N" "$P" "$G")
done
bash scan/tools/tune-graph-in.sh "$GRAPH" .; [ ! -s said/answers.json ] || ARGS+=(--answers said/answers.json); echo "=============================================================="
timeout 7200 python -I -u scan/tools/eyes_ask.py ask questions.json --lot "$LOT" --run "$RUN" --graph "$GRAPH" --most "$MOST" "${ARGS[@]}" 2>&1 | sed -u -E 's/key-[0-9]{4}/a photo/g' | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s questions.json ] || stop "NOTHING CAME OF IT: nothing asked"
node scan/tools/eyes-r2.mjs put "$LOT" questions.json
