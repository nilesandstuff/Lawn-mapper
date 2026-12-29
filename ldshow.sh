#!/bin/bash
# the dry lock, then the three runs whose photos are kept, one after another (6.88 (18)); the real lock is NOT started here
S=/tmp/claude-0/s/403355641628/scratchpad; N=1798409126535; F=1796674435810,1796846156385,1796506957481,1796332044737,1796247961444
bash $S/disp.sh undersides try1 "carry=yes locked=try" $S/try1.txt "" 1796674435810
bash $S/disp.sh undersides sh1 "carry=yes missed=ecn made=nv1 graph=ln1 clean=c2 tie=tln stands=$N show=18" $S/sh1.txt "$N,$F" $N
bash $S/disp.sh undersides sh2 "carry=yes missed=ec2 made=v12 graph=g9a clean=c2 tie=tg9a selftest=no show=9" $S/sh2.txt "$F" 1796674435810
bash $S/disp.sh undersides sh3 "carry=yes missed=ec1 made=u11 graph=ly5 lot=first selftest=no show=13" $S/sh3.txt "$(cat $S/L1)" 1796420902873
