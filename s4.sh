#!/bin/bash
# s4.sh <walks> <log> <lay> <sky> [study: never sent] [solve]
S=/tmp/claude-0/s/403355641628/scratchpad
R=repos/nilesandstuff/Lawn-mapper; b=claude/resume-previous-session-y94slo; t0=$(date -u -d '-15 seconds' +%Y-%m-%dT%H:%M:%SZ)
gh api -X POST $R/actions/workflows/scan-after-walk.yml/dispatches -f ref=$b -f "inputs[walks]=$1" -f "inputs[lay]=$3" -f "inputs[sky]=$4" -f "inputs[study]=" -f "inputs[solve]=${6:-}"
id=""; for i in $(seq 1 20); do sleep 4; id=$(gh api "$R/actions/workflows/scan-after-walk.yml/runs?per_page=5&event=workflow_dispatch&created=>=$t0" --jq '.workflow_runs[0].id'); [ -n "$id" ] && [ "$id" != null ] && break; done
echo "S4 = $id"; $S/w.sh $id > $2 2>&1; head -1 $2
