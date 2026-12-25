#!/bin/bash
S=/tmp/claude-0/s/403355641628/scratchpad
$S/disp.sh make mk12b "graph=g9a v12:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share" $S/mk12b.txt "" 1796674435810
$S/disp.sh dots dt2 "made=v10+v12 clean=c2 tie=tg9a" $S/dt2.txt
grep -E "ASKED|Traceback|[0-9]+ s$" $S/mk12b.txt | cut -c1-900; grep -E "off the twin|Error|could not" $S/dt2.txt | cut -c1-900
