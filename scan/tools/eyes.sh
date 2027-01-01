#!/usr/bin/env bash
# THE OWNER'S EYES, the bench's part (core session, 2026-12-31; docs/SCAN-PLAN.md, the last section). S12, task=eyes, walks left empty; pack= says which lot, and lot= must agree with it.
#   show=<map on trial> was=<today's map> lot=<first|second> say=<a line of eyes-words.json> [by=squares|drawn]    the two maps beside one another in the 3D view: /together.html?lot=<lot>&trial=1 (eyes_pair.py). by=drawn: the same dots drawn otherwise (own-line; docs/TWIN-TUNING.md 6.115), the places where most go faint
#   take=yes lot=                                              those two maps taken away again; what the owner said is kept
#   ask=floor lot= maps=<today's>+<another>[+..] graph=<their laying> [most=12]      places to ask the owner about, drawn on the walks' photos: /ask.html (eyes_ask.py)
#   ask=eaves lot= from=<run>:<its laying>:<its made map>[+..] [most=8]      lines along a roof's edge that the walks' own distances found and nothing else has (kept as eave-pooled-<run>.json; docs/TWIN-TUNING.md 6.89), asked about on the same page, eight at most on both lots together, none that the map shows today (eyes_eaves.py; the rule of what becomes of the answers: 6.120)
#   judge=eaves lot= (either)                                  what the owner answered of those, and the word it gives once both lots have been asked and every place has an answer (owner_eaves.py), a print
#   ask=lines lot= made=<a made map of that lot, for its one zero of the heights> [now=yes]      the lines along roofs' edges that the live map shows today: four places a lot, drawn by lot, one of them put wrong on purpose (eyes_lines.py; docs/TWIN-TUNING.md 6.121). Refused while a question asked earlier has no answer, but with now=yes
#   judge=lines lot= (either)                                  what the owner answered of those, the words, and how many feet of this lot's map would stop being drawn (owner_lines.py, roof-no.mjs), a print
#   judge=<map>+<map>.. lot= graph=<their laying>              the maps beside what the owner answered (owner_truth.py), a print
# The log is public: counts, square feet and inches. No photo is opened by any of it.
set -euo pipefail
stop() { echo "$1"; exit 1; }
SHOW=""; WAS=""; TAKE=""; ASK=""; MAPS=""; JUDGE=""; GRAPH=""; FROM=""; MADE=""; NOW=""; LOT=""; KEY=""; BY=ground; MOST=12
for w in "$@"; do case "$w" in show=*) SHOW="${w#*=}" ;; was=*) WAS="${w#*=}" ;; take=yes) TAKE=yes ;; ask=floor|ask=eaves|ask=lines) ASK="${w#*=}" ;; made=*) MADE="${w#*=}" ;; now=yes) NOW=yes ;; from=*) FROM="${w#*=}" ;; maps=*) MAPS="${w#*=}" ;; judge=*) JUDGE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; lot=first|lot=second) LOT="${w#*=}" ;; say=*) KEY="${w#*=}" ;; by=ground|by=squares|by=drawn) BY="${w#*=}" ;; most=*) MOST="${w#*=}" ;; *) stop "eyes: not a word it knows: $w" ;; esac; done
for w in "${SHOW:-x}" "${WAS:-x}" "${KEY:-x}" "${GRAPH:-x}" "${MADE:-x}" ${MAPS//+/ } ${JUDGE//+/ } ${FROM//[+:]/ }; do [[ "$w" =~ ^[a-z0-9]{1,20}$ ]] || stop "a name: small letters and figures, not $w"; done
[ "$(( ${#SHOW} > 0 )) $(( ${#TAKE} > 0 )) $(( ${#ASK} > 0 )) $(( ${#JUDGE} > 0 ))" != "0 0 0 0" ] && [ $(( (${#SHOW} > 0) + (${#TAKE} > 0) + (${#ASK} > 0) + (${#JUDGE} > 0) )) = 1 ] || stop "eyes: one of show=, take=yes, ask= and judge="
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

need() {      # <walk>: its photos, its points and its mended depth, into raw-, pics/ and mend- (as tune-measure.sh fetches them for its own readings of the photos' depth) -> W=(raw photos grids), empty for a walk that is not packed
  local N="$1" P G HAVE; W=(); rm -rf got-raw; node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || stop "a walk could not be fetched: run it again"; ls got-raw/raw-"$N".tar.* > /dev/null 2>&1 || { echo "  $N: not packed, left out"; return 0; }; cat got-raw/raw-"$N".tar.* | tar -xf -; rm -rf got-raw
  P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -z "$Y" ] || [ -f "$P/yard-kinds.json" ] || cp "$Y" "$P/"
  G="mend-$N"; if HAVE=$(node scan/tools/tune-r2.mjs get got-mend "mend-$N.tar" 2>&1); then tar -xf "got-mend/mend-$N.tar"; elif [[ "$HAVE" != *"not kept yet: mend-$N.tar"* ]]; then stop "  $N: its mended depth could not be fetched, which does not say that it has none: run it again"; else G="own-$N"; mkdir -p "$G"; find "$P" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$N"/keys-*.json "$G/"; fi; rm -rf got-mend
  W=("raw-$N" "$P" "$G"); }
KEPT=1798409126535      # the one walk kept unread (docs/TWIN-TUNING.md 6.118 (8)): ask=eaves and ask=lines do not fetch it. Its pictures lie in the newest walks' pack, which is fetched whole: they are not unpacked, and not read
pics() {      # [what of the pack to leave in it]
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics ${1:+--exclude "*$1*"} --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/key-*.rdepth' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1 || true); }

if [ "$JUDGE" = eaves ]; then
  python -I scan/tools/owner_eaves.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED"
  for l in second first; do node scan/tools/eyes-r2.mjs get "$l" "eaves-$l" eaves.json eaves-said.json; done; python -I scan/tools/owner_eaves.py word eaves-second eaves-first 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
fi

edges() {     # the roof edges the map shows today, as its last update put them beside its newest walk -> live/roof-edges.json, and at/mapwalks.json: the walks of that map
  node scan/tools/twin-r2.mjs parts "$PACK" at mapwalks.json > /dev/null 2>&1 || true; local EW; EW=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1])).get("edgesWalk") or "")' at/mapwalks.json 2> /dev/null || true)
  [[ "$EW" =~ ^[0-9]{13}$ ]] && node scan/tools/twin-r2.mjs parts "$EW" live roof-edges.json > /dev/null 2>&1 && [ -s live/roof-edges.json ]; }
if [ "$JUDGE" = lines ]; then
  python -I scan/tools/owner_lines.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED"
  for l in second first; do node scan/tools/eyes-r2.mjs get "$l" "lines-$l" lines.json lines-said.json; done; python -I scan/tools/owner_lines.py word lines-second lines-first 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
  if edges; then echo "WHAT WOULD STOP BEING DRAWN ON THE $LOT LOT'S MAP OF TODAY:"; node scan/tools/roof-no.mjs told live/roof-edges.json lines-second lines-first; else echo "The map's lines of today could not be had: how many feet would go is not told."; fi; exit 0
fi

if [ "$ASK" = lines ]; then
  [ -n "$MADE" ] || stop "ask=lines lot= made=<a made map of that lot>"; python -I scan/tools/eyes_lines.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED: nothing asked"
  for l in second first; do node scan/tools/eyes-r2.mjs get "$l" "said-$l" questions.json answers.json eaves.json eaves-said.json lines.json lines-said.json; done; OTHER=$([ "$LOT" = first ] && echo second || echo first)
  [ -n "$NOW" ] || python -I scan/tools/eyes_lines.py left said-second said-first || stop "NOTHING ASKED."
  edges || stop "the map's roof edges of today could not be had: nothing asked. Run it again"; made "$MADE" lidar-built.json; pics "$KEPT"; A=()
  for I in $(python3 -I -c 'import json, sys; print(*json.load(open(sys.argv[1]))["walks"])' at/mapwalks.json); do [[ "$I" =~ ^[0-9]{13}$ ]] || stop "the map's own list of its walks could not be read"; [ "$I" != "$KEPT" ] || { echo "  One walk of the map is kept unread: it is not fetched, and its lines are not asked about."; continue; }
    need "$I"; [ ${#W[@]} -gt 0 ] || continue
    # (each walk where the map has it TODAY: the onref.json its last update kept with it, as tune-measure.sh has it for start=live. None: the map has no place for that walk. The store does not answer: nothing is asked)
    rm -f "raw-$I/onref.json"; SAID="$(node scan/tools/twin-r2.mjs parts "$I" "live-$I" onref.json 2>&1)" || true; if [ -f "live-$I/refused.txt" ] || { [ ! -s "live-$I/onref.json" ] && [[ "$SAID" != *"none of the parts asked for is there"* ]]; }; then stop "$I: where the live map has it could not be read: nothing asked"; fi
    [ -s "live-$I/onref.json" ] && cp "live-$I/onref.json" "raw-$I/onref.json" || { echo "  $I: the live map kept no place of it: left out"; continue; }; A+=(--walk "${W[@]}"); done; [ ${#A[@]} -gt 0 ] || stop "none of the map's walks could be had"; echo "=============================================================="
  timeout 3600 python -I -u scan/tools/eyes_lines.py ask lines.json --lot "$LOT" --run "$RUN" --live live/roof-edges.json --made "maps-$MADE" --there "said-$LOT/lines.json" --answers "said-$LOT/lines-said.json" --elsewhere "said-$OTHER/lines-said.json" "${A[@]}" 2>&1 | sed -u -E 's/key-[0-9]{4}/a photo/g' | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s lines.json ] || stop "NOTHING CAME OF IT: nothing asked"
  node scan/tools/eyes-r2.mjs put "$LOT" lines.json; exit 0
fi

if [ "$ASK" = eaves ]; then
  [ -n "$FROM" ] || stop "ask=eaves lot= from=<run>:<its laying>:<its made map>[+..]"; for F in ${FROM//+/ }; do [[ "$F" =~ ^[a-z0-9]+:[a-z0-9]+:[a-z0-9]+$ ]] || stop "from=<run>:<its laying>:<its made map>, and not $F"; done
  [ "$MOST" -le 8 ] || MOST=8; python -I scan/tools/eyes_eaves.py --selftest 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || stop "THE SELF-TEST FAILED: nothing asked"
  OTHER=$([ "$LOT" = first ] && echo second || echo first); node scan/tools/eyes-r2.mjs get "$LOT" said eaves.json eaves-said.json; node scan/tools/eyes-r2.mjs get "$OTHER" other eaves.json eaves-said.json
  # the roof edges the map shows today, and the lines of every run named: a place by one of them is no news. They cannot be had: nothing is asked
  edges || stop "the map's roof edges of today could not be had, and without them a place may be asked that is no news: nothing asked. Run it again"
  ALSO=(); for F in ${FROM//+/ }; do R="${F%%:*}"
    node scan/tools/tune-r2.mjs get kept "eave-pooled-$R.json" > /dev/null || stop "not kept, or it could not be fetched: eave-pooled-$R.json"; OF=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1]))["of"])' "kept/eave-pooled-$R.json"); [[ "$OF" =~ ^[a-z0-9]{1,20}$ ]] || stop "$R does not say which lines it stands on"
    node scan/tools/tune-r2.mjs get kept "eave-carry-$OF.json" > /dev/null || stop "not kept, or it could not be fetched: eave-carry-$OF.json"; ALSO+=(--also "kept/eave-carry-$OF.json"); done
  pics "$KEPT"; declare -A HAD=(); FOUND=()
  for F in ${FROM//+/ }; do IFS=: read -r R GR M <<< "$F"; read -r OF IDS < <(python3 -I -c 'import json, sys; J = json.load(open(sys.argv[1])); print(J["of"], *J["walks"])' "kept/eave-pooled-$R.json"); [[ "$OF" =~ ^[a-z0-9]{1,20}$ ]] && [[ "$IDS" =~ ^[0-9\ ]+$ ]] || stop "$R does not say which walks it read"
    rm -rf "maps-$M"; node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null || stop "not made yet, or it could not be fetched: $M"; tar -xf "got/maps-$M.tar" "maps-$M/lidar-built.json" "maps-$M/walks.txt" || stop "$M holds not all that is wanted of it"; rm -f "got/maps-$M.tar"
    A=(); HERE=""; for I in $IDS; do grep -qx "$I" "maps-$M/walks.txt" || stop "$M is not the map $R was read on: a walk of it is not in it"; [ "$I" != "$KEPT" ] || { echo "  $R: one of its walks is kept unread; its places are asked on the other walks' photos alone"; continue; }
      HERE="$HERE $I"; if [ -z "${HAD[$I]+x}" ]; then need "$I"; HAD[$I]="${W[*]-}"; fi; [ -z "${HAD[$I]}" ] || { read -ra W <<< "${HAD[$I]}"; A+=(--walk "${W[@]}"); }; done
    [[ " $HERE " == *" $PACK "* ]] || [ "$LOT" = second ] || stop "$R is not of the lot named"; [ ${#A[@]} -gt 0 ] || stop "$R: none of its walks could be had"; bash scan/tools/tune-graph-in.sh "$GR" .
    timeout 3600 python -I -u scan/tools/eyes_eaves.py find "found-$R.json" --kept "kept/eave-pooled-$R.json" --lines "kept/eave-carry-$OF.json" "${ALSO[@]}" --live live/roof-edges.json --made "maps-$M" --graph "$GR" "${A[@]}" 2>&1 | sed -u -E 's/key-[0-9]{4}/a photo/g' | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "found-$R.json" ] || stop "NOTHING CAME OF $R: nothing asked"; FOUND+=("found-$R.json")
  done; echo "=============================================================="
  python -I scan/tools/eyes_eaves.py ask eaves.json --lot "$LOT" --run "$RUN" --most "$MOST" --there said/eaves.json --answers said/eaves-said.json --other other/eaves.json --elsewhere other/eaves-said.json "${FOUND[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s eaves.json ] || stop "NOTHING CAME OF IT: nothing asked"
  node scan/tools/eyes-r2.mjs put "$LOT" eaves.json; exit 0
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
pics; for N in "${IDS[@]}"; do need "$N"; [ ${#W[@]} -eq 0 ] || ARGS+=(--walk "${W[@]}"); done
bash scan/tools/tune-graph-in.sh "$GRAPH" .; [ ! -s said/answers.json ] || ARGS+=(--answers said/answers.json); echo "=============================================================="
timeout 7200 python -I -u scan/tools/eyes_ask.py ask questions.json --lot "$LOT" --run "$RUN" --graph "$GRAPH" --most "$MOST" "${ARGS[@]}" 2>&1 | sed -u -E 's/key-[0-9]{4}/a photo/g' | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s questions.json ] || stop "NOTHING CAME OF IT: nothing asked"
node scan/tools/eyes-r2.mjs put "$LOT" questions.json
