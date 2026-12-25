#!/bin/bash
S=/tmp/claude-0/s/403355641628/scratchpad
$S/disp.sh make mk11b "graph=g9a v11:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked+asked-apply" $S/mk11b.txt "" 1796674435810
$S/disp.sh make mk11a "graph=ly5 u11:mend=yes,sky=2:15:30,study=default+asked+asked-apply" $S/mk11a.txt "" 1796420902873
for f in mk11b mk11a; do echo "== $f"; grep -E "ASKED|left-out walk|Error|Traceback|EVERY WALK TOGETHER| s$" $S/$f.txt | cut -c1-900; done
