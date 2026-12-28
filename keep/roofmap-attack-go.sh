cd /tmp/claude-0/s/403355641628/scratchpad/roofmap/attack || exit 1
a() { O0=2 WALLED=1 node att.mjs plain,jog,porch,newwing 16 wrong 2 > o_w_honest.txt; O0=2 WALLED=1 FOOL=1 node att.mjs plain,jog,porch,newwing 16 wrong 2 > o_w_fool.txt; O0=2 WALLED=1 FOOL=1 WM=1 node att.mjs plain,jog,porch 16 wrong 2 > o_w_foolM.txt; }
b() { node att.mjs upper,porch,nohouse,gone,newwing,crown 16 none 2 > o_kinds.txt; WALK=24 node att.mjs plain,jog 16 none 2 > o_walk24.txt; WALK=12 node att.mjs plain,jog 16 none 2 > o_walk12.txt; SKYTOLD=.05 node att.mjs plain,jog 16 none 2 > o_dark.txt; O0=2 WALLED=1 SKYTOLD=.05 node att.mjs plain,jog 16 wrong 2 > o_darkw.txt; }
a & b & wait
for f in o_w_honest o_w_fool o_w_foolM o_kinds o_walk24 o_walk12 o_dark o_darkw; do echo "== $f"; grep -v "null" $f.txt | sed 's/sq ft wrong; worse than its lidar by 5+ at/| worse at/'; done
