#!/usr/bin/env bash
# The walks placed as walk_graph.py has them, on trial: each raw-<walk>/onref.json in a folder is written over with that run's
# (S12's tie, make and ground, word graph=<run>). What it writes over is this machine's copy only.
#   tune-graph-in.sh <graph run> <folder holding raw-<walk> folders> [<folder>: what its solve said (graph.json) and each walk as it was asked are put there, when the run kept them; eave_carry.py live --graph reads it, docs/TWIN-TUNING.md 6.87 (18)]
set -euo pipefail
[[ "$1" =~ ^[a-z0-9]{1,20}$ ]] || { echo "graph=<run>"; exit 1; }
rm -rf graph-got; node scan/tools/tune-r2.mjs get graph-got "graph-$1.tar" > /dev/null; tar -xf "graph-got/graph-$1.tar" -C graph-got
# (a graph with a walk its own video placed, docs/TWIN-TUNING.md 6.92 (4) 5: for a run named vp.. of undersides, edges or eaves and for nothing else; tune-measure.sh says VP_BENCH=yes there alone)
if grep -l '"video-placed"' graph-got/graph/*.json > /dev/null 2>&1 || [ -f graph-got/graph/vp.json ]; then [ "${VP_BENCH:-}" = yes ] && echo "A BENCH PRINT: the graph $1 holds walks their own video placed. Its lines go to no map, home, record or reference." || { echo "the graph $1 holds a walk its own video placed, a bench print: REFUSED here"; rm -rf graph-got; exit 1; }; fi
n=0; for D in "$2"/raw-*; do [ -d "$D" ] || continue; W="${D##*raw-}"; [ -f "graph-got/graph/graph-$W.json" ] && { cp "graph-got/graph/graph-$W.json" "$D/onref.json"; n=$((n+1)); }; done
if [ -n "${3:-}" ]; then if [ -s graph-got/graph/graph.json ]; then mkdir "$3"; cp graph-got/graph/*.json "$3/"; else echo "The graph $1 holds no solve's own numbers (graph.json): made with no laying run, or not kept."; fi; fi
rm -rf graph-got; echo "THE WALKS PLACED AS THE GRAPH $1 HAS THEM: $n walks."; [ "$n" -gt 0 ]
