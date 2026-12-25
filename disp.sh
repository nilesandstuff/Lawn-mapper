#!/bin/bash
# disp.sh <task> <run> <words> <log> [walks] [pack] : dispatch S12, wait, save the said lines
S=/tmp/claude-0/s/403355641628/scratchpad
R=repos/nilesandstuff/Lawn-mapper; b=claude/resume-previous-session-y94slo; t0=$(date -u -d '-20 seconds' +%Y-%m-%dT%H:%M:%SZ)
gh api -X POST $R/actions/workflows/scan-tune.yml/dispatches -f ref=$b -f "inputs[task]=$1" -f "inputs[words]=$3" -f "inputs[run]=$2" -f "inputs[walks]=$5" -f "inputs[pack]=${6:-1796674435810}"
id=""; for i in $(seq 1 20); do sleep 4; id=$(gh api "$R/actions/workflows/scan-tune.yml/runs?per_page=12&created=>=$t0" --jq "[.workflow_runs[]|select(.display_title==\"S12 $1 $2\")][0].id"); [ -n "$id" ] && [ "$id" != null ] && break; done
echo "$1 $2 = $id"; $S/w.sh $id > $4 2>&1; head -1 $4
