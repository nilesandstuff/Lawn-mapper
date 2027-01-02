#!/usr/bin/env bash
# THE BENCH (core session, 2026-12-23; docs/TWIN-TUNING.md 5b): everything the maps are given, made again from the second
# lot's packed walks with one thing changed, and nothing sent to the maps. The steps and their order are S4's
# (scan-after-walk.yml); the labels are the pack's. Run in a folder holding the pack (m1-*, m1-dirs.txt...), raw-<walk>
# folders, and mend-<walk> folders when asked for.
#   tune-make.sh <map's first walk> <out folder> [old=words+joined+so] [new=words+joined] [mend=no|yes|drop|new|newall|newhush] [study=words+joined] [only=walk+walk] [frozen=yes|no] [sky=2:15:30] [far=<m>:<feet>[:never]] [lidar=judged|none|nohouses] [fill=<run>+<run>]
# (a word that is none of these stops the map, and so does one inside old=, new=, study= or only= that nothing reads (make_words.py, 6.119 (14)): until 2027-01-01 they were passed over in silence, and a map came out that was not the one asked for)
# far=12:1: each walk's plants read once more with the photos' depth taken to 12 m; a run of them is kept only when two walks have plant there or within 1 ft (plants-pool.mjs --far). The far reading leaves out no far point (a word given first wins), so new=plantfar=33,far=4:-1:never is: the plant seen from within 33 ft as ever, what was seen from farther only where no photo ever sees clear sky
# new=<words>, what the lidar may not decide alone (docs/LIDAR-GATES.md; the same words in S4's `new` input): neverasked (far plant and sky where the lidar has no ground or no file; wants sky= and far=, and goes on with no lidar file at all), skyroofs (the sky two walks saw through a lidar roof; wants sky=, and
#   fuse.js SKY_OPENS_ROOFS to be read), terrace (raised ground is asked whether it is a deck), groundalone (the walks' ground where the lidar has none), bytime (the walks held by their own crossings; wants surfaces.py's `ss`). As new=neverasked+terrace
# mend=new: the grids as tune_lag.py puts them back now (mend2-<walk>, task lag new=yes; docs/TWIN-TUNING.md 6.117), those that lie on the walk's own sure points from no moment near their own left out (a raw one with its picture, a filled one alone); newall: none left out; newhush: as new, by empty grids, which is how the live map has it
# fill=<runs, as fn1+lt1; fn1+part: the newest walk, whose run is then not named, keeps the phone's, to tell whose the gain is>: a learned depth in the place of the FILLED one on cells named a building, where photos within 20 s bear it out (docs/TWIN-TUNING.md 6.119 (7), (14); fill_learnt.py; BENCH ONLY). Wants mend=newhush or new, and only= with the six walks. Refused
#   unless the judge of the five has said THE MAPS or A TRIAL VIEW. Empty stays empty, the raw depth is not touched, no lidar is read. study=..+dot-from, in both maps: the same map to the byte, and beside it dot-from.npz, which photo each dot is from, for tune-measure.sh dots fill=yes
# study: surfaces.py's words. The live rules (default) unless said, and words beside them; study=none for none of them.
# (study=default+tops: the same maps, and beside them how each solid square was made, square-tops.npz, for tune_tops.py)
# (study=default+asked-share+tops+ceil-agree, +ceil-asked, or both: ARCore's ceilings asked of the walks themselves, square_looks.py; docs/TWIN-TUNING.md 6.101. ceil-asked wants asked-share's grids; tops keeps which word let go of what)
# (study=default+asked-share+tops+roof-open: the same map, and in structures.json one layer more, which solid squares are a roof over open air and how high its underside is; the score's set=roof_over_air=1,itself=1 has fuse.js read it. docs/TWIN-TUNING.md 6.102)
# (study=default+asked-share+tops+roof-open+deck-under: and two layers more, which solid squares have a deck's boards under a ceiling, how high those lie and how high the ceiling is; deck-under-cells: only boards the walks' own cells show, not an ARCore floor plane alone. The score's set=deck_under_roof=1,itself=1 has fuse.js read them. docs/TWIN-TUNING.md 6.104)
# (study=default+asked-share+tops+asked-far: the same map to the byte, and in the log, lines ASKED-FAR, what each walk left out says of every point of the others: something there, clear for 2 ft round, or neither. A print; docs/TWIN-TUNING.md 6.103)
# (study=default+asked-share+tops+deck-why: the same map to the byte, and in the log who made each open deck square and what the walks' own cells say of it; +deck-own beside or in its place: the squares that only an ARCore floor plane made, and no cells bear, are no deck. deck_own.py; docs/TWIN-TUNING.md 6.106)
# (study=default+asked-share+tops+surface: the same map to the byte, beside it one file more, surface.npz (where three spells of walking or more saw the same ground or wall, one surface of their raw depth), and in the log lines ONE SURFACE with rule T8. Judged by tune-measure.sh dots surface=yes; docs/TWIN-TUNING.md 6.105)
# (study=default+asked-share+tops+step-tilt: an open deck that the ground was seen through is no more spared because plain ground beside a house on a slope stands over the MIDDLE of the yard; the yard as it slopes is asked. Put it beside a map without it in one run: the last line is 6.107's O0 and O3. step_tilt.py; docs/TWIN-TUNING.md 6.107)
# (study=default+asked-share+tops+ground-why: the same map to the byte, and in the log lines GROUND-WHY W2, W3 and W7: four ways of telling the ground under a walk's own points, held against its own near looks and the other walks'; the twin's part by task shapes why=split. Put it beside a map without it in one run: the last line is 6.108's W1.
#   +ground-under=sheet in its place: every height is told over one smooth sheet of the walk's own near ground, not one number a metre; =own and =half are its rivals. The last line is then M0, that the walks' BELIEVED ground did not move. own_ground.py; docs/TWIN-TUNING.md 6.108)
# (study=default+asked-share+tops+ground-under=at13: A DRAW of today's map, its metre grid moved by 1/8 and 3/8 of a metre and nothing else; the eight of 6.109, at00 13 26 31 44 57 62 75, tell how much of a map is chance: own_heights_judge.py table <the runs' logs>.
#   +own-heights: the same map to the byte but for how high the 3D file's dots and ARCore's outlines stand: at what their own walk measured, its slow difference from the other walks taken off; =one and =against are its rival and its null.
#   Put it beside a map without it in one run: the last line is 6.109's B0. Judged by tune-measure.sh dots with the eight draws in the same run. own_heights.py; docs/TWIN-TUNING.md 6.109)
# (study=default+asked-share+tops+small-why+deck-level=why: the same map to the byte, and in the log and in square-tops.npz every solid piece under 16 sq ft that the walks alone hold, how well it was seen and why it stands or falls, and for every open deck an ARCore floor plane holds the heights each
#   arm would write. +small-seen in place of small-why: such a piece stands also on two walks' word; +deck-level in place of deck-level=why: that deck is written at its own level over the ground its walk saw, not at one height; =one is its rival, =against its null; new=walkonly=8 is small-seen's rival.
#   Put it beside a map without it in one run: the last line is S0 of 6.110 and D0 of 6.111. Judged by tune-measure.sh shapes why=split; small_judge.py table <the runs' logs>. small_seen.py, deck_level.py; docs/TWIN-TUNING.md 6.110, 6.111)
# (study=default+asked-share+tops+own-line: the same map to the byte but for the 3D file's last part, a byte a dot, how each dot of ground or built stands on its own line of sight, and in the log a line ITS OWN LINE. The page draws it small and faint where a better place stands on that line.
#   Judged before anything is made, on a map made with the word surface: tune-measure.sh dots surface=yes, the lines OWN LINE. own_line.py; docs/TWIN-TUNING.md 6.115)
# (study=default+asked-share+tops+ground-even: the same map to the byte but for which ground dots of the 3D file are doubted, and so which one of a 3 in cube is kept: one under another look's ground is doubted from every side, as one over it always was. +even-why beside it or without it: a print, each walk
#   left out says whether the dots so doubted are really low. Put it beside a map without it in one run: the last line is 6.129's E0. Judged by tune-measure.sh dots even=yes. ground_even.py; docs/TWIN-TUNING.md 6.129)
# (study=default+pines: the same maps to the byte, and beside the 3D file pines.npz, what became of every cell of a plant on its way to the squares and to the dots. Only pines.sh makes and reads it; pine_trail.py; docs/TWIN-TUNING.md 6.123)
# (Until 2026-12-23 3 pm UTC the bench passed an empty one, which surfaces.py reads as NONE: the runs of before then
# made walls and ground without the live rules. docs/TWIN-TUNING.md 6.12.)
# lidar=none: the maps made as if the lot had no lidar at all (neverasked is put with the new words, or no plant and no sky could be made). lidar=nohouses: as if the flight were from before the houses
# (its buildings taken out, its ground, plants and low structures kept). The true file then only JUDGES (inside-judge.mjs: of the lidar's houses how much is solid, and what is solid outside them), and
# is what lidar-built.json in the out folder still is. lidar=judged: the maps as ever, with the same line, to hold the others against. (The walks stand where the lidar once helped to put them.)
# frozen=yes: the walks as the pack has them (not moved again): what the code of that day did to them stays.
# study=..+wall-looks (docs/TWIN-TUNING.md 6.124): the same map to the byte, and beside it wall-looks.npz, every cell the walks took for built before one a cube is kept, and where each was lost on the way to the 3D file; only= must leave the walk kept unread out. For tune-measure.sh shapes why=looks
set -uo pipefail
MAP="$1"; OUT="$2"; shift 2
OLD=""; NEW=""; MEND=no; ONLY=""; STUDY=default; FROZEN=no; SKY=""; FAR=""; LID=""; FILL=""
for w in "$@"; do case "$w" in old=*) OLD="${w#old=}" ;; new=*) NEW="${w#new=}" ;; mend=*) MEND="${w#mend=}" ;; study=*) STUDY="${w#study=}" ;; only=*) ONLY="${w#only=}" ;; frozen=*) FROZEN="${w#frozen=}" ;; sky=*) SKY="${w#sky=}" ;; far=*) FAR="${w#far=}" ;; lidar=*) LID="${w#lidar=}" ;; fill=*) FILL="${w#fill=}"; [ -n "$FILL" ] || { echo "fill= wants the runs whose nets' depth is kept, as fill=fn1+lt1"; exit 1; } ;;
  *) echo "tune-make.sh does not know the word $w: NO MAP IS MADE (old= new= mend= study= only= frozen= sky= far= lidar= fill=)"; exit 1 ;; esac; done
case "$MEND" in no|yes|drop|new|newall|newhush) ;; *) echo "mend= wants no, yes, drop, new, newall or newhush, not $MEND: NO MAP IS MADE"; exit 1 ;; esac
case "$FROZEN" in yes|no) ;; *) echo "frozen= wants yes or no, not $FROZEN: NO MAP IS MADE"; exit 1 ;; esac
python -I scan/tools/make_words.py "old=$OLD" "new=$NEW" "study=$STUDY" || exit 1      # (and a word inside these that no tool reads, 6.119 (14))
case "$LID" in ""|judged|none|nohouses) ;; *) echo "lidar= wants judged, none or nohouses"; exit 1 ;; esac
[ "$LID" = none ] && case "+$NEW+" in *+neverasked+*) ;; *) NEW="${NEW:+$NEW+}neverasked" ;; esac
[ "$STUDY" = none ] && STUDY=""
export TUNE_OLD="${OLD//+/ }" TUNE_NEW="${NEW//+/ }" SURF_STUDY="${STUDY//+/ }"
mkdir -p "$OUT"
DIRS=$(xargs < m1-dirs.txt)      # (S4 writes a space before the first)
if [ -n "$ONLY" ]; then K=""; for D in $DIRS; do case "+$ONLY+" in *"+${D#m1-}+"*) K="$K $D" ;; esac; done; DIRS=${K# }; fi
[ -n "$DIRS" ] || { echo "none of those walks is in the pack"; exit 1; }
for W in ${ONLY//+/ }; do case " $DIRS " in *" m1-$W "*) ;; *) echo "only= names $W, which is no walk of this pack: NO MAP IS MADE"; exit 1 ;; esac; done      # (one wrong figure made a map of five walks for one of six)
if [[ "+$STUDY+" =~ [+](ground-even|even-why)[+] ]]; then      # (nor is this one, 6.129, while it is on the bench)
  case " $DIRS " in *" m1-1798409126535 "*) echo "ground-even, and the walk kept unread is among the walks: name the others by only=. NO MAP IS MADE"; exit 1 ;; esac; rm -rf m1-1798409126535 raw-1798409126535 mend-1798409126535 mend2-1798409126535
fi
if [[ "+$STUDY+" == *+wall-looks+* ]]; then      # (that print is never made with the walk kept unread, docs/TWIN-TUNING.md 6.118 (8): out of the list by only=, and out of the folder)
  case " $DIRS " in *" m1-1798409126535 "*) echo "wall-looks, and the walk kept unread is among the walks: name the others by only=. NO MAP IS MADE"; exit 1 ;; esac; rm -rf m1-1798409126535 raw-1798409126535 mend-1798409126535 mend2-1798409126535
fi
F=${DIRS%% *}
[ -f "m1-$MAP/yard-kinds.json" ] && [ ! -f "$F/yard-kinds.json" ] && cp "m1-$MAP/yard-kinds.json" "$F/"
[ -f "m1-$MAP/meta.json" ] || { echo "no map beside the pack"; exit 1; }
if [ -f "$F/yard-kinds.json" ]; then for D in $DIRS; do [ -f "$D/yard-kinds.json" ] || cp "$F/yard-kinds.json" "$D/"; done; fi
if [ -n "$FILL" ]; then
  { [ "$MEND" = new ] || [ "$MEND" = newhush ]; } && [ "$FROZEN" = no ] || { echo "fill= wants mend=newhush (or new) and the walks moved again: a grid the mender left out stays out. NO MAP IS MADE"; exit 1; }
  python -I scan/tools/fill_learnt.py may "$FILL" $DIRS || exit 1
fi
echo "MADE WITH: turned back [${TUNE_OLD:-nothing}], on trial [${TUNE_NEW:-nothing}], grids mended [$MEND], study words [${SURF_STUDY:-none}], $(echo $DIRS | wc -w) walks$([ "$FROZEN" = yes ] && echo ", as the pack has them")$([ -z "$FILL" ] || echo ", filled depth on buildings from [$FILL]")"
if [ "$FROZEN" != yes ]; then
  for D in $DIRS; do
    W="${D#m1-}"; M=""
    if [[ "$MEND" == new* ]]; then
      [ "$MEND" != newhush ] || [ ! -d "mend2-$W" ] || python -I scan/tools/tune_lag.py --hush "mend2-$W" || exit 1      # (as new, by empty grids, which is how the live map would have it)
      [ -d "mend2-$W" ] && M="--mend mend2-$W" || { echo "  $W: no mend2 here"; exit 1; }
    elif [ "$MEND" != no ]; then [ -d "mend-$W" ] && M="--mend mend-$W" || echo "  $W: no mended grids here"; [ "$MEND" = drop ] && M="$M --drop"; fi
    echo -n "$W"; node scan/tools/tune-move.mjs "$D" "raw-$W" $M || { echo "  $W: left as the pack has it"; [[ "$MEND" != new* ]] || exit 1; }
    [ "$MEND" != new ] || node -e 'const f = require("fs"), [d, w] = process.argv.slice(1), W = JSON.parse(f.readFileSync(`${w}/ways.json`)), NO = "unlike every moment"; let a = 0, b = 0; for (const [n, k] of Object.entries(W)) { const s = `${d}/${n.replace(/\.[^.]+$/, "")}`, raw = k.rdepth === NO; if (raw) a++; else if (k.sdepth === NO) b++; for (const e of raw ? ["rdepth", "sdepth", "sem", "depth"] : k.sdepth === NO ? ["sdepth"] : []) f.rmSync(`${s}.${e}`, { force: true }); } console.log(`    unlike every moment: ${a} pictures whose raw depth is left out, ${b} more without their filled depth, of ${Object.keys(W).length}`);' "$D" "mend2-$W"
  done
  # (the one place a map's grids are laid out: what the net says goes over the mended ones here, or nowhere)
  if [ -n "$FILL" ]; then python -I scan/tools/fill_learnt.py lay "$FILL" "$OUT" $DIRS || exit 1; fi
fi
# (the lidar's built things as the PACK has them. This line had asked for them afresh, and until 2026-12-25 that call did nothing, being run through a linked folder: every map of this bench was made on the pack's own file, the same for all it is held against. Said now, and kept so)
if [ -s m1-lidar.json ]; then echo "  THE LIDAR'S BUILT THINGS: as the pack has them."; else node scan/tools/lidar-built.mjs "m1-$MAP" m1-lidar.json | cut -c1-500; fi
export LF=m1-lidar.json; BUILTF=m1-lidar.json; case " $TUNE_NEW " in *" neverasked "*) [ -f "$LF" ] || LF="-" ;; esac      # (no lidar: the walks' own ground)
case "$LID" in none) LF="-"; BUILTF="-"; echo "  PRETENDED: this lot has no lidar; the true file only judges." ;;
  nohouses) node scan/tools/lidar-built.mjs --without-houses m1-lidar.json m1-lidar-nohouses.json || exit 1; LF=m1-lidar-nohouses.json; BUILTF="$LF" ;; esac
one() {
  D="$1"; rm -f "$D/plants-map.json" "$D/plants-alone.json"; { python scan/tools/cast_plants.py "$D"; python scan/tools/plants.py "$D" "$D/plants.json" --lidar "$LF"; python scan/tools/cast_plants.py "$D" --undo; } 2>&1 | grep -E "ON THE MAP|Nothing kept|neither|THE GROUND UNDER|The pictures' plants|Error" | cut -c1-890 > "$D/said-plants.txt"
  [ -f "$D/plants-map.json" ] && cp "$D/plants-map.json" "$D/plants-alone.json"   # (the pool is written over the first walk's)
  [ -n "$FAR" ] || return 0; rm -f "$D/plants-far.json"; { export TUNE_NEW="castreach=${FAR%%:*} plantfar=9999 $TUNE_NEW"; python scan/tools/cast_plants.py "$D"; python scan/tools/plants.py "$D" "$D/plants-farther.json" --lidar "$LF"; python scan/tools/cast_plants.py "$D" --undo; } > /dev/null 2>&1
  [ -f "$D/plants-map.json" ] && mv "$D/plants-map.json" "$D/plants-far.json"; [ -f "$D/plants-alone.json" ] && cp "$D/plants-alone.json" "$D/plants-map.json"; return 0
}
rm -f m1-inside.npz "$F/surface.npz" "$F/dot-from.npz" "$F/wall-looks.npz"; [ -n "$LID" ] && export INSIDE_DUMP=m1-inside.npz
export FAR; export -f one; printf '%s\n' $DIRS | xargs -P 3 -I{} bash -c 'one {}'
for D in $DIRS; do echo "${D#m1-}"; cat "$D/said-plants.txt"; done
# sky=<places>:<cm bare>:<cm in leaf>: the walks' plants and the lidar's crowns shaved by what the photos see straight through to the sky (sky_open.py layer), as S4 does
SK=(); if [ -n "$SKY" ]; then A=(); for D in $DIRS; do [ -d "raw-${D#m1-}" ] && A+=(--walk "raw-${D#m1-}" "$D"); [ -f "$F/yard-kinds.json" ] && [ ! -f "$D/yard-kinds.json" ] && cp "$F/yard-kinds.json" "$D/"; done; IFS=: read -r SP SB SL <<< "$SKY"
  python -I scan/tools/sky_open.py layer m1-sky.json "$LF" "${A[@]}" --places "$SP" --wide "$(python3 -c "print($SB/100)")" --leaf "$(python3 -c "print($SL/100)")" 2>&1 | cut -c1-890; [ -s m1-sky.json ] || { echo "THE SKY WAS ASKED FOR AND NOT MADE: no map"; exit 1; }; SK=(--sky m1-sky.json); fi
FR=(); [ -n "$FAR" ] && FR=(--far "plants-far.json:${FAR#*:}")
node scan/tools/plants-pool.mjs "$F" $DIRS --edits m1-edits.json "${SK[@]}" "${FR[@]}" | cut -c1-890
ADE="--ade"; [ -f "$F/yard-kinds.json" ] && ADE="--ade --deck-label"
python scan/tools/surfaces.py $DIRS --colour --reach 12 --smooth $ADE --lidar "$BUILTF" --plants "$F/plants-map.json" --edits m1-edits.json --keep "$F/surfaces-map.json" --cloud "$F/mapcloud.bin" 2>&1 | grep -E "EVERY WALK TOGETHER|BUILT THINGS:|built things for the fused model|GROUND'S OWN HEIGHT|WALKS' WALLS FIRST|SHAPES MADE AGAIN|SHAPES, CHECKED BY|AGAINST EACH OTHER|SAW THROUGH|WALKS OUT OF PLACE|BY WHAT WAS SEEN OF IT|OWN SMALL SOLIDS|HIGH AS IT WAS SEEN|INSIDE OF A HOUSE BY ITS WALLS|GROUND BY ITS NAME|CALLS NOTHING BUILT|THE FENCES|POINTS ASKED OF|left-out walk|ASKED-FAR|ONE SURFACE|ITS OWN LINE|WHICH PHOTO EACH DOT|POINT BY POINT|Error|Traceback" | cut -c1-890
# (the walks the graph laid, as lay-walks.sh names them for the map's update: those share one height on the lidar)
rm -f m1-laid.txt; for D in $DIRS; do grep -qE '"by": ?"the walks together"' "raw-${D#m1-}/onref.json" 2>/dev/null && ! grep -qE '"(refused|out)": ?true' "raw-${D#m1-}/onref.json" && echo "${D#m1-}" >> m1-laid.txt; done
node scan/tools/ground-fix.mjs "$F/surfaces-map.json" "$BUILTF" --laid m1-laid.txt | cut -c1-890
[ -z "$LID" ] || node scan/tools/inside-judge.mjs "$F/structures.json" m1-lidar.json "$LID" | cut -c1-890
[ -n "$LID" ] && [ -s m1-inside.npz ] && { python scan/tools/inside_why.py m1-inside.npz m1-lidar.json 2>&1 | cut -c1-890; cp m1-inside.npz "$OUT/"; }      # (why a house stays open)
for f in plants-map.json surfaces-map.json structures.json ground-passes.json mapcloud.bin square-tops.npz surface.npz dot-from.npz wall-looks.npz; do [ -f "$F/$f" ] && cp "$F/$f" "$OUT/"; done
cp m1-lidar.json "$OUT/lidar-built.json" || true; for D in $DIRS; do [ -f "$D/plants-alone.json" ] && cp "$D/plants-alone.json" "$OUT/plants-${D#m1-}.json"; done
echo "$DIRS" | tr ' ' '\n' | sed 's/^m1-//' > "$OUT/walks.txt"
ls "$OUT" | wc -l | sed 's/$/ files made./'
