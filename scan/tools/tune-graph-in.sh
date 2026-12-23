#!/usr/bin/env bash
# The walks placed as walk_graph.py has them, on trial: each raw-<walk>/onref.json in a folder is written over with that run's
# (S12's tie, make and ground, word graph=<run>). What it writes over is this machine's copy only.
#   tune-graph-in.sh <graph run> <folder holding raw-<walk> folders>
set -euo pipefail
[[ "$1" =~ ^[a-z0-9]{1,20}$ ]] || { echo "graph=<run>"; exit 1; }
rm -rf graph-got; node scan/tools/tune-r2.mjs get graph-got "graph-$1.tar" > /dev/null; tar -xf "graph-got/graph-$1.tar" -C graph-got
n=0; for D in "$2"/raw-*; do [ -d "$D" ] || continue; W="${D##*raw-}"; [ -f "graph-got/graph/graph-$W.json" ] && { cp "graph-got/graph/graph-$W.json" "$D/onref.json"; n=$((n+1)); }; done
rm -rf graph-got; echo "THE WALKS PLACED AS THE GRAPH $1 HAS THEM: $n walks."; [ "$n" -gt 0 ]
