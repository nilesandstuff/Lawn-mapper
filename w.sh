#!/bin/bash
# w.sh <run id>: wait for a run, print each job's log without the runner's own noise
R=repos/nilesandstuff/Lawn-mapper; id=$1
while :; do st=$(gh api $R/actions/runs/$id --jq .status 2>/dev/null); [ "$st" = completed ] && break; sleep 30; done
gh api "$R/actions/runs/$id/jobs?per_page=50" --jq '.jobs[]|[.id,.name,.conclusion,.started_at,.completed_at]|@tsv' | while IFS=$'\t' read -r j n c a z; do
  echo "#### $n: $c $a $z"
  [ "$c" = skipped ] && continue
  gh api $R/actions/jobs/$j/logs 2>/dev/null | sed -E 's/^\xEF\xBB\xBF//; s/^[0-9T:.-]+Z //' | grep -vE '^##\[(group|endgroup|debug)|^\s*$|^\[command\]|^shell: |^env:|^  [A-Z][A-Z0-9]*_[A-Z0-9_]*: |^(Requirement already|Collecting|Downloading|Installing|Using cached|Successfully|remote:|Receiving|Resolving| \* \[new)'
done
echo DONE
