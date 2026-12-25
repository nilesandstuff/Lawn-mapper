#!/bin/bash
S=/tmp/claude-0/s/403355641628/scratchpad; L1="$(cat $S/L1)"
for k in 0 1; do
  $S/disp.sh lay ld1$k "plans=qf1 keepback=$k" $S/ld1$k.txt "$L1" 1796420902873
  $S/disp.sh lay le1$k "plans=qf1 keepback=$k new=bothsay" $S/le1$k.txt "$L1" 1796420902873
  for a in d e; do $S/disp.sh plans n${a}1$k "ties=l2 graph=l${a}1$k from=qf1" $S/n${a}1$k.txt "$L1" 1796420902873; done
done
for k in 0 1; do
  $S/disp.sh lay ld2$k "plans=qf2 keepback=$k" $S/ld2$k.txt
  $S/disp.sh lay le2$k "plans=qf2 keepback=$k new=bothsay" $S/le2$k.txt
  for a in d e; do $S/disp.sh plans n${a}2$k "ties=p4 graph=l${a}2$k from=qf2" $S/n${a}2$k.txt; done
done
