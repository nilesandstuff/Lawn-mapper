#!/usr/bin/env bash
# WHAT fill= NEEDS, FETCHED INTO THE FOLDER THE PACK LIES IN (core session, 2027-01-01; docs/TWIN-TUNING.md 6.119 (7), (14); the bench's task `make`). The judge's kept word is asked first: a word that makes no map stops the run before a walk's depth is fetched.
#   fill-get.sh <folder> "<all the run's words>"        nothing where no map of them has fill=; else five-word.json, five-ran-<walk>.json, learnt-ran- and learnt-word-<newest>.json, and of each walk's kept net depth the near-borne files alone (key-NNNN.mnear) with learnt.json
set -uo pipefail
TO="$1"; NEW=1798666624082; GET="node scan/tools/tune-r2.mjs get"
F="$(grep -oE '(^|[:, ])fill=[^, ]*' <<< "$2" | sed 's/.*fill=//' | sort -u)"; grep -qE '(^|[:, ])fill=' <<< "$2" || exit 0
# (several maps of a run may name different ones, as fill=fn1+lt1 and fill=fn1+part: what any of them names is fetched, and fill_learnt.py asks each map's own)
while read -r f; do [[ "$f" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20})*$ ]] || { echo "fill=<the runs whose nets' depth is kept, by +>, as fill=fn1+lt1: NO MAP IS MADE"; exit 1; }; done <<< "$F"; F="$(paste -sd+ <<< "$F")"
$GET got-fill five-word.json > /dev/null || { echo "fill=: the judge of the five has no word kept (five=net, then five=judge, docs/TWIN-TUNING.md 6.119 (6)): REFUSED, no map is made"; exit 1; }
WORD="$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1]))["word"])' got-fill/five-word.json)" || exit 1
case "$WORD" in "THE MAPS" | "A TRIAL VIEW, NOT PASSED") ;; *) echo "fill=: the judge of the five says $WORD, and maps are made only where it says THE MAPS or A TRIAL VIEW, NOT PASSED: REFUSED, no map is made"; exit 1 ;; esac
cp got-fill/five-word.json "$TO/"
# (a walk the judge leaves out, twice VOID or poor by its own numbers, has nothing fetched; fill_learnt.py asks that again by itself)
OUT=" $(python3 -I -c 'import json, sys; print(*json.load(open(sys.argv[1])).get("out") or [])' got-fill/five-word.json) " || exit 1
for D in $(cat "$TO/m1-dirs.txt"); do W="${D#m1-}"
  case "$W" in "$NEW") R="learnt-ran-$W.json"; $GET got-fill "$R" "learnt-word-$W.json" > /dev/null && cp "got-fill/$R" "got-fill/learnt-word-$W.json" "$TO/" || { echo "fill=: the net of the newest walk has no run or no word kept: REFUSED"; exit 1; } ;;
    1796846156385 | 1796674435810 | 1796506957481 | 1796332044737 | 1796247961444) R="five-ran-$W.json"; $GET got-fill "$R" > /dev/null && cp "got-fill/$R" "$TO/" || { echo "fill=: what walk $W's net ran under is not kept: REFUSED"; exit 1; } ;;
    *) continue ;; esac      # (any other walk: fill_learnt.py refuses a map that has it)
  [[ "$OUT" != *" $W "* ]] || continue
  N="$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1]))["run"])' "got-fill/$R")" || exit 1; [[ "$N" =~ ^[a-z0-9]{1,20}$ ]] || { echo "fill=: what walk $W's net ran as is no name: REFUSED"; exit 1; }
  [[ "+$F+" == *"+$N+"* ]] || { [[ "+$F+" != *"+part+"* ]] || continue; echo "fill=: walk $W's net ran as $N, which fill= does not name: REFUSED"; exit 1; }
  [ "$W" = "$NEW" ] && T="learnt-$N.tar" || T="learnt-$N-$W.tar"
  $GET got-fill "$T" > /dev/null && tar -xf "got-fill/$T" -C "$TO" --wildcards "learnt-$W/learnt.json" "learnt-$W/key-*.mnear" && [ -s "$TO/learnt-$W/learnt.json" ] || { echo "fill=: walk $W's kept depth ($T) could not be had whole: run it again"; exit 1; }; rm -f "got-fill/$T"
done
rm -rf got-fill; echo "fill=: the judge of the five says $WORD; the near-borne depth of $(ls -d "$TO"/learnt-1* 2> /dev/null | wc -l) walks is here."
