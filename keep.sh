#!/bin/bash
# keep.sh: the helper scripts and NOW.md to the branch core-scratch (public: a file that looks to hold a place, a key or an address is left out and named)
S=/tmp/claude-0/s/403355641628/scratchpad; cd /home/user/Lawn-mapper || exit 1; X=$(mktemp -d); export GIT_INDEX_FILE=$X/i; n=0
git fetch -q origin core-scratch 2>/dev/null; P=$(git rev-parse -q --verify origin/core-scratch); git read-tree --empty
put() { git update-index --add --cacheinfo "100644,$(git hash-object -w "$1"),$2"; n=$((n+1)); }
for f in $S/{NOW.md,w.sh,disp.sh,s4.sh,keep.sh,L1} $S/ld*.sh $S/selft/*.py $S/keep/*; do [ -f "$f" ] || continue
  if sed 's/39\.370[0-9]*/IN_A_METRE/g' "$f" | grep -qE -- '-?[0-9]{2,3}\.[0-9]{4,}|(KEY|TOKEN|SECRET|PASS)[A-Z_]*=[^$" ]|@[a-z]+\.com|hf_[A-Za-z0-9]{8}|gh[ps]_[A-Za-z0-9]{8}' && [ "$f" != $S/keep.sh ]; then echo "left out: $(basename "$f")"; continue; fi
  put "$f" "${f#$S/}"; done
T=$(git write-tree); [ -n "$P" ] && [ "$T" = "$(git rev-parse "$P^{tree}")" ] && { echo "nothing new"; exit 0; }
C=$(printf 'Core session scratch, saved %s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01519HHSjjGhMD9bXE9m36Zn\n' "$(date -u +%FT%RZ)" | git commit-tree "$T" ${P:+-p $P})
git push -q origin "$C:refs/heads/core-scratch" && echo "kept $n files $(date -u +%H:%M)"
