#!/bin/bash
S=/tmp/claude-0/s/403355641628/scratchpad; L1="$(cat $S/L1)"
$S/disp.sh lay lw1 "plans=qf1 new=bothsay" $S/lw1.txt "$L1" 1796420902873
$S/disp.sh plans nw1 "ties=l2 graph=lw1 from=qf1" $S/nw1.txt "$L1" 1796420902873
grep -E "LAID ON" $S/lw1.txt | cut -c1-300; sed 's/^[0-9TZ:.-]* //' $S/nw1.txt | grep -E "places|both moved|one moved|neither|laid against" | grep -v "36;1m" | cut -c1-300
