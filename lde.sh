#!/bin/bash
S=/tmp/claude-0/s/403355641628/scratchpad; L1="$(cat $S/L1)"
for k in 1 2; do
  $S/disp.sh lay lu1$k "plans=qf1 keepback=$k" $S/lu1$k.txt "$L1" 1796420902873
  $S/disp.sh lay lv1$k "plans=qf1 keepback=$k new=bothsay" $S/lv1$k.txt "$L1" 1796420902873
  for a in u v; do $S/disp.sh plans n${a}1$k "ties=l2 graph=l${a}1$k from=qf1" $S/n${a}1$k.txt "$L1" 1796420902873; done
done
for k in 0 1; do
  $S/disp.sh lay lu2$k "plans=qf2 keepback=$k" $S/lu2$k.txt
  $S/disp.sh lay lv2$k "plans=qf2 keepback=$k new=bothsay" $S/lv2$k.txt
  for a in u v; do $S/disp.sh plans n${a}2$k "ties=p4 graph=l${a}2$k from=qf2" $S/n${a}2$k.txt; done
done
